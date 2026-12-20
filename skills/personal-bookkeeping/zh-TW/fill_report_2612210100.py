#!/usr/bin/env python3
"""記帳報表填資料（只用 Python 標準函式庫）。
把帳本匯出的 .xlsx 切出報表要的列，原樣放進範本的 bk-data 資料區（格式 bk-report-2）。
不做任何加總，不改範本其他任何一個字。
用法（檔名以實際的 fill_report_YYMMDDhhmm.py 為準）：
  python3 -I fill_report.py --kind week  --period 2026-03-01 --ledger 帳本.xlsx [--prev 去年帳本.xlsx --prev-name 帳本_2025_X] --template Template_Weekly_Report_X.html --out 週報.html --by 排程 --name 帳本_2026_X [--analysis a.json] [--at "2026-03-08 01:05"]
  --kind month --period 2026-03 ； --kind year --period 2026
--prev 有去年帳本就一律帶上：週報用在跨年週與前 4 週不夠時，月報用在 1、2 月的前兩個月，年報用在和去年比較。沒有去年帳本就不帶，報表會少比較的部分，不會出錯。
analysis.json（每題第一項是一行結論，其餘最多三點條列）：
  週報 {"where":[…],"compare":[…],"next":[…]}
  月報 {"top":[…],"compare":[…],"cut":[…]}
  年報 {"where":[…],"saving":[…],"next":[…]}
"""
import argparse, json, re, sys, zipfile, datetime as dt
import xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
START,END='<!--BK-DATA-START-->','<!--BK-DATA-END-->'
SHEET={'week':'週彙總','day':'日彙總','tx':'Transactions','sum':'Summary','roll':'年報彙整'}
HIST_WEEKS=4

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
    cache={}
    def load(name):
        if name in cache: return cache[name]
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
        cache[name]=grid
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

def week_rows(load):
    W=load(SHEET['week']); out=[]
    for r in range(1,len(W)):
        a0=ds(cell(W,r,0))
        if not re.match(r'\d{4}-\d{2}-\d{2}$',a0): continue
        w=[cell(W,r,c) for c in range(12)]; w[0]=a0; w[1]=ds(w[1]); out.append(w)
    return out

def sunday(d):
    d=dt.date.fromisoformat(d); return (d-dt.timedelta(days=(d.weekday()+1)%7)).isoformat()

def merge_weeks(rows):
    """跨年週在兩本帳本各有一段，依所屬的週日合併成一整週（只把兩段的數字相加，不重算）。"""
    m={}
    for w in rows:
        k=sunday(w[0])
        if k not in m:
            m[k]=list(w); m[k][0]=k; m[k][1]=(dt.date.fromisoformat(k)+dt.timedelta(days=6)).isoformat()
        else:
            for c in range(2,12):
                if isinstance(w[c],(int,float)) and isinstance(m[k][c],(int,float)): m[k][c]+=w[c]
    return [m[k] for k in sorted(m)]

def week_slice(load,start,end):
    Dd=load(SHEET['day']); T=load(SHEET['tx'])
    y=str(cell(load(SHEET['sum']),0,11)).strip()[:4]
    lo,hi=(max(start,y+'-01-01'),min(end,y+'-12-31')) if y.isdigit() else (start,end)
    row=next((w for w in week_rows(load) if sunday(w[0])==start),None)
    days=[[ds(cell(Dd,r,0))]+[cell(Dd,r,c) for c in (1,2,3)] for r in range(1,len(Dd)) if start<=ds(cell(Dd,r,0))<=end]
    return row,days,tx_rows(T,lo,hi)  # 只取帳本年度內的明細，錯年列不算（與帳本公式一致）

def month_rows(S,m):
    return rng(S,m,m,0,6)[0],rng(S,16+m,16+m,0,9)[0]

def main():
    a=argparse.ArgumentParser(); a.add_argument('--kind',required=True,choices=['week','month','year'])
    for k in ('period','ledger','template','out','by','name'): a.add_argument('--'+k,required=True)
    a.add_argument('--prev'); a.add_argument('--prev-name',default=''); a.add_argument('--analysis'); a.add_argument('--at')
    o=a.parse_args()
    load=read_xlsx(o.ledger); S=load(SHEET['sum'])
    pload=read_xlsx(o.prev) if o.prev else None
    data={'schema':'bk-report-2','kind':o.kind,'generatedAt':o.at or dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).replace(microsecond=0).strftime('%Y-%m-%d %H:%M'),
          'generatedBy':o.by,'ledger':o.name,'check':[cell(S,r,11) for r in range(2,6)]}
    if o.kind=='week':
        start=dt.date.fromisoformat(o.period); end=start+dt.timedelta(days=6)
        if start.weekday()!=6: sys.exit('週報的 --period 要給週日：'+o.period)
        data['period']={'start':start.isoformat(),'end':end.isoformat()}
        row,days,tx=week_slice(load,start.isoformat(),end.isoformat())
        prow=None
        if pload:
            prow,pdays,ptx=week_slice(pload,start.isoformat(),end.isoformat())
            if prow: data['prev']={'ledger':o.prev_name,'week':prow,'days':pdays,'tx':ptx}
        if row is None and prow is None: sys.exit('週彙總找不到這週：'+start.isoformat())
        if row is None: row=[start.isoformat(),end.isoformat()]+[0]*10
        allw=week_rows(load)+(week_rows(pload) if pload else [])
        data.update(week=row,days=days,tx=tx,hist=[w for w in merge_weeks(allw) if w[0]<start.isoformat()][-HIST_WEEKS:])
    elif o.kind=='month':
        y,m=map(int,o.period.split('-')); first=dt.date(y,m,1); last=(dt.date(y+(m==12),m%12+1,1)-dt.timedelta(days=1))
        T=load(SHEET['tx'])
        weeks=[w for w in week_rows(load) if w[0]<=last.isoformat() and w[1]>=first.isoformat()]
        hist=[]
        for k in (2,1):  # 前兩個月，舊的在前；1、2 月的去年月份讀去年帳本，沒有就少帶
            pm,py=m-k,y
            if pm<1: pm,py=pm+12,y-1
            if py==y: r,c=month_rows(S,pm)
            elif pload: r,c=month_rows(pload(SHEET['sum']),pm)
            else: continue
            hist.append({'label':f'{py}-{pm:02d}','row':r,'cat':c})
        row,cat=month_rows(S,m)
        data['period']={'month':o.period}
        data['month']={'row':row,'cat':cat,'hist':hist,'trend':rng(S,1,12,0,3),'weeks':weeks}
        data['tx']=tx_rows(T,first.isoformat(),last.isoformat())
    else:
        # 年報不帶逐筆明細：品項排行、訂閱、待修清單、單筆最大 10 筆讀分頁「年報彙整」（帳本公式算好的）。
        R=load(SHEET['roll'])
        def block(c0,c1):
            out=[]
            for r in range(1,len(R)):
                row=[cell(R,r,c) for c in range(c0,c1+1)]
                if all(v=='' for v in row): continue
                out.append(row)
            return out
        bad=block(8,11)
        for b in bad: b[0]=ds(b[0])
        big=block(13,16)[:10]
        for b in big: b[0]=ds(b[0])
        data['period']={'year':o.period}
        data['year']={'summary':rng(S,1,13,0,6),'cat':rng(S,17,29,0,9),'top':block(0,2)[:10],'subs':block(4,6),'bad':bad,'big':big}
        if pload:
            PS=pload(SHEET['sum'])
            data['prev']={'ledger':o.prev_name,'summary':rng(PS,1,13,0,6),'cat':rng(PS,17,29,0,9)}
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
    print(json.dumps({'out':o.out,'tx':len(data.get('tx',[])),'hist':len(data.get('hist',data.get('month',{}).get('hist',[]))),'prev':bool(data.get('prev')),'bytes':len(out.encode('utf-8'))},ensure_ascii=False))
if __name__=='__main__':
    main()
