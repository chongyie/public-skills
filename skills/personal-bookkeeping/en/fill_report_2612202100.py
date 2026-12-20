#!/usr/bin/env python3
"""BookKeeping report data filler (Python standard library only).
Slices the required rows from an exported ledger .xlsx and embeds them verbatim
into the bk-data JSON block of the fixed HTML report template.
Performs zero aggregation and never modifies a single character outside bk-data.

Usage (use the actual fill_report_YYMMDDhhmm.py filename):
  python3 -I fill_report.py --kind week --period 2026-03-01 --ledger ledger.xlsx [--prev prev_ledger.xlsx --prev-name Ledger_2025_X] --template template_weekly_report_X.html --out weekly_report.html --by schedule --name Ledger_2026_X [--analysis a.json] [--at "2026-03-08 01:05"]
  --kind month --period 2026-03 ; --kind year --period 2026
analysis.json: {"reasonable":["one-line verdict","point","point"],"breakeven":[...],"cancel":[...]} (first item is the verdict, the rest are bullet points; a plain string still works)
"""
import argparse, json, re, sys, zipfile, datetime as dt
import xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
START,END='<!--BK-DATA-START-->','<!--BK-DATA-END-->'

def col_idx(ref):
    n=0
    for ch in re.match(r'[A-Z]+',ref).group(0): n=n*26+ord(ch)-64
    return n-1

def read_xlsx(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%NS['m'])))
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    rmap={r.get('Id'):r.get('Target') for r in rels}
    sheets={}
    for s in wb.find('m:sheets',NS):
        tgt=rmap[s.get('{%s}id'%NS['r'])].lstrip('/')
        if not tgt.startswith('xl/'): tgt='xl/'+tgt
        sheets[s.get('name')]=tgt
    def load(name):
        root=ET.fromstring(z.read(sheets[name]))
        grid=[]
        for row in root.iter('{%s}row'%NS['m']):
            r=int(row.get('r'))-1
            while len(grid)<=r: grid.append([])
            for c in row.findall('m:c',NS):
                i=col_idx(c.get('r')); t=c.get('t'); v=c.find('m:v',NS)
                if t=='inlineStr':
                    val=''.join(x.text or '' for x in c.iter('{%s}t'%NS['m']))
                elif v is None: val=''
                elif t=='s': val=ss[int(v.text)]
                elif t in ('str','e'): val=v.text or ''
                elif t=='b': val=v.text=='1'
                else:
                    f=float(v.text); val=int(f) if f.is_integer() else round(f,10)
                rowv=grid[r]
                while len(rowv)<=i: rowv.append('')
                rowv[i]=val
        return grid
    return load

def cell(g,r,c):
    return g[r][c] if r<len(g) and c<len(g[r]) else ''

def rng(g,r0,r1,c0,c1):
    return [[cell(g,r,c) for c in range(c0,c1+1)] for r in range(r0,r1+1)]

def ds(v):
    if isinstance(v,(int,float)) and not isinstance(v,bool):
        return (dt.date(1899,12,30)+dt.timedelta(days=int(v))).isoformat()
    m=re.match(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})',str(v).strip())
    return f'{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}' if m else str(v).strip()

def tx_rows(T,lo,hi):
    out=[]
    for r in range(1,len(T)):
        d=ds(cell(T,r,1))
        if not d and cell(T,r,4)=='': continue
        if lo<=d<=hi:
            out.append([d,cell(T,r,2),cell(T,r,3),cell(T,r,4),cell(T,r,8),cell(T,r,13),cell(T,r,11)])
    return out

def week_slice(load,start,end):
    W=load('WeeklySummary'); Dd=load('DailySummary'); T=load('Transactions')
    y=str(cell(load('Summary'),0,11)).strip()[:4]
    lo,hi=(max(start,y+'-01-01'),min(end,y+'-12-31')) if y.isdigit() else (start,end)
    row=None
    for r in range(1,len(W)):
        if ds(cell(W,r,0))==start:
            row=[cell(W,r,c) for c in range(12)]; row[0]=ds(row[0]); row[1]=ds(row[1]); break
    days=[[ds(cell(Dd,r,0))]+[cell(Dd,r,c) for c in (1,2,3)] for r in range(1,len(Dd)) if start<=ds(cell(Dd,r,0))<=end]
    return row,days,tx_rows(T,lo,hi) # Only rows within the ledger year; wrong-year rows are excluded (matching ledger formulas)

def main():
    a=argparse.ArgumentParser(); a.add_argument('--kind',required=True,choices=['week','month','year'])
    for k in ('period','ledger','template','out','by','name'): a.add_argument('--'+k,required=True)
    a.add_argument('--prev'); a.add_argument('--prev-name',default=''); a.add_argument('--analysis'); a.add_argument('--at')
    o=a.parse_args()
    load=read_xlsx(o.ledger); S=load('Summary')
    data={'schema':'bk-report-1','kind':o.kind,'generatedAt':o.at or dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).replace(microsecond=0).strftime('%Y-%m-%d %H:%M'),
          'generatedBy':o.by,'ledger':o.name,'check':[cell(S,r,11) for r in range(2,6)]}
    if o.kind=='week':
        start=dt.date.fromisoformat(o.period); end=start+dt.timedelta(days=6)
        data['period']={'start':start.isoformat(),'end':end.isoformat()}
        row,days,tx=week_slice(load,start.isoformat(),end.isoformat())
        if row is None: sys.exit('Week not found in WeeklySummary: '+start.isoformat())
        data.update(week=row,days=days,tx=tx)
        if o.prev:
            prow,pdays,ptx=week_slice(read_xlsx(o.prev),start.isoformat(),end.isoformat())
            data['prev']={'ledger':o.prev_name,'week':prow,'days':pdays,'tx':ptx}
    elif o.kind=='month':
        y,m=map(int,o.period.split('-')); first=dt.date(y,m,1); last=(dt.date(y+(m==12),m%12+1,1)-dt.timedelta(days=1))
        W=load('WeeklySummary'); T=load('Transactions')
        weeks=[]
        for r in range(1,len(W)):
            a0,b0=ds(cell(W,r,0)),ds(cell(W,r,1))
            if a0 and a0<=last.isoformat() and b0>=first.isoformat():
                w=[cell(W,r,c) for c in range(12)]; w[0]=a0; w[1]=b0; weeks.append(w)
        data['period']={'month':o.period}
        data['month']={'row':rng(S,m,m,0,6)[0],'cat':rng(S,16+m,16+m,0,9)[0],'budget':rng(S,31,32,1,8),'trend':rng(S,1,12,0,3),'weeks':weeks}
        data['tx']=tx_rows(T,first.isoformat(),last.isoformat())
    else:
        # The yearly report carries no per-transaction rows: item ranking, subscriptions and pending fixes come from the AnnualRollup sheet (computed by ledger formulas).
        R=load('AnnualRollup')
        def block(c0,c1):
            out=[]
            for r in range(1,len(R)):
                row=[cell(R,r,c) for c in range(c0,c1+1)]
                if all(v=='' for v in row): continue
                out.append(row)
            return out
        bad=block(8,11)
        for b in bad: b[0]=ds(b[0])
        data['period']={'year':o.period}
        data['year']={'summary':rng(S,1,13,0,6),'cat':rng(S,17,29,0,9),'top':block(0,2)[:10],'subs':block(4,6),'bad':bad}
    if o.analysis:
        with open(o.analysis,encoding='utf-8') as f: data['analysis']=json.load(f)
    else:
        data['analysis']={}
    js=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    with open(o.template,encoding='utf-8') as f: html=f.read()
    i,j=html.index(START),html.index(END)
    block=START+'<script id="bk-data" type="application/json">'+js+'</script>'
    out=html[:i]+block+html[j:]
    with open(o.out,'w',encoding='utf-8') as f: f.write(out)
    print(json.dumps({'out':o.out,'tx':len(data.get('tx',[])),'bytes':len(out.encode('utf-8'))},ensure_ascii=False))

if __name__=='__main__':
    main()
