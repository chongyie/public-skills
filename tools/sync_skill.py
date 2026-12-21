#!/usr/bin/env python3
"""由 Skill 定義檔產生 Claude Code 外掛用的 SKILL.md／SKILL.en.md。
Generate the plugin's SKILL.md / SKILL.en.md from the newest skill definition files.

定義檔是唯一來源：改 Skill 只改定義檔，再執行本程式，不要直接改 SKILL.md 的內文。
開頭的 name／description 保留 SKILL.md 原本的（中文版用中文描述）。
The definition files are the single source for the body: edit them, then run this script.
The name/description frontmatter already in SKILL.md is kept.

用法 Usage（在 repo 根目錄 / from the repo root）：
    python3 tools/sync_skill.py            # 產生 / write
    python3 tools/sync_skill.py --check    # 只檢查是否一致 / only check, exit 1 if out of date
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(ROOT, "skills", "personal-bookkeeping")


def normalize(text):
    """清除 Google Docs Markdown 匯出多餘的跳脫，保留 fenced code 原文。
    Remove presentation-only Google Docs escapes, leaving fenced code untouched."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append(line.rstrip())
        else:
            out.append((line if fenced else re.sub(r"\\([`*_{}\[\]()#+\-.!_>~|:=])", r"\1", line)).rstrip())
    return "\n".join(out)


# 每種語言：定義檔路徑樣式、輸出檔、內容標題、熱參數佔位字、舊版外掛補充設定。
# English 2612211335+ has the same structure as zh-TW (full SKILL.md in a fenced block); 2612210100 used Overview.
JOBS = [
    {
        "glob": os.path.join(SKILL_DIR, "zh-TW", "BookKeeping[_ ]Skill[_ ]*_*.md"),  # 2612210100 起改英文檔名 BookKeeping_Skill_Definition_
        "out": os.path.join(SKILL_DIR, "SKILL.md"),
        "heading": "SKILL.md 完整內容",
        "mode": "full",
        "placeholders": ("{{環境檔ID}}", "{{暫存試算表ID}}", "{{憑證收件匣ID}}"),
        "plugin_marker": "外掛版",
        "placeholder": "{{環境檔ID}}",
        "id_line": "- 環境檔 ID：",
        "note": (
            "- 外掛版補充（以 Claude Code 外掛安裝時才會用到）：上面的環境檔 ID 還是 {{環境檔ID}} 時，"
            "先在 Google Drive 搜尋記帳根目錄底下、檔名就是「環境」（英文版叫 Environment，不是 old_ 開頭）的試算表；"
            "只找到一份就用它的 ID，並在第一次回覆說明是用搜尋找到的。找不到或不只一份，"
            "請使用者先跑 Design 裡最新的 初始化安裝提示詞。"
        ),
    },
    {
        "glob": os.path.join(SKILL_DIR, "en", "BookKeeping_Skill_Definition_*.md"),
        "out": os.path.join(SKILL_DIR, "SKILL.en.md"),
        "heading": "Complete `SKILL.md` Content",  # 2612211335 起與中文版同結構（frontmatter + 內文放在 code block）
        "legacy_heading": "Overview",
        "mode": "full",
        "placeholders": ("{{ENV_SHEET_ID}}", "{{STAGING_SHEET_ID}}", "{{RECEIPT_INBOX_ID}}"),
        "plugin_marker": "Claude Code plugin",
        "placeholder": "{{ENV_SHEET_ID}}",
        "id_line": "- Environment Sheet ID:",
        "note": (
            "- Plugin note (only used when installed as a Claude Code plugin): if the Environment Sheet ID above "
            "is still `{{ENV_SHEET_ID}}`, first search Google Drive for a spreadsheet named exactly `Environment` "
            "(not starting with `old_`) under the bookkeeping root. If exactly one is found, use its ID and say in "
            "the first reply that it was found by search. If none or more than one is found, ask the user to run "
            "the newest Setup Prompt in Design first."
        ),
    },
]


def newest(pattern):
    files = [f for f in glob.glob(pattern) if not os.path.basename(f).startswith("old_")]
    files = [f for f in files if re.search(r"_(\d{10})\.md$", f)]
    if not files:
        sys.exit("找不到定義檔 / no definition file: " + pattern)
    return max(files, key=lambda f: re.search(r"_(\d{10})\.md$", f).group(1))


def build(text, job):
    text = normalize(text)
    all_lines = text.splitlines()
    plain = lambda l: l.strip().lstrip("#").strip().strip("*").strip()
    headings = [job["heading"]]
    if job.get("legacy_heading"):
        headings.append(job["legacy_heading"])
    idx = next((i for i, l in enumerate(all_lines)
                if l.lstrip().startswith("#") and plain(l) in headings), None)
    if idx is None:
        sys.exit("找不到標題 / heading not found: " + " / ".join(headings))
    lines = all_lines[idx + 1:]

    if job["mode"] == "full":
        start = next((i for i, l in enumerate(lines) if l.strip() == "---"), None)
        if start is None:
            sys.exit("找不到 frontmatter / frontmatter not found")
        lines = lines[start:]
        end = next((i for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), None)
        if end is None:
            sys.exit("frontmatter 未結束 / unterminated frontmatter")
        rest = lines[end + 1:]
        if rest and rest[0].strip().startswith("```"):
            rest = rest[1:]
        while rest and (rest[-1].strip() == "" or re.fullmatch(r"`{3,}", rest[-1].strip())):  # ``` 或 ````
            rest.pop()
        out = lines[: end + 1] + rest
    else:
        # 新版英文定義檔把 Metadata 與內文分開；內文由 Overview 起，
        # repo frontmatter 沿用現有 SKILL.en.md，標題下降一層作為 SKILL 章節。
        while lines and not lines[0].strip():
            lines.pop(0)
        body = ["# personal-bookkeeping", ""]
        for line in lines:
            m = re.match(r"^(#{1,5})\s+\*\*(.*?)\*\*\s*$", line)
            if m:
                line = "#" + m.group(1) + " " + m.group(2)
            elif line.startswith("* "):
                line = "- " + line[2:]
            body.append(line)
        out = body

    body = "\n".join(out)
    for placeholder in job["placeholders"]:
        if placeholder not in body:
            sys.exit("定義檔裡沒有 %s，可能填了真的 ID，請換回佔位字再發行 / real ID found, restore the placeholder"
                     % placeholder)
    # 新版已內建外掛搜尋 Environment 的規則；只有舊定義檔缺少時才補。
    if not any(job["plugin_marker"] in l for l in out):
        for i, l in enumerate(out):
            if l.startswith(job["id_line"]) and job["placeholder"] in l:
                out.insert(i + 1, job["note"])
                break
        else:
            sys.exit("找不到環境檔 ID 那一行 / ID line not found: " + job["id_line"])
    return "\n".join(out).rstrip() + "\n"


def frontmatter_split(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines
    end = next((i for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), None)
    if end is None:
        return None, lines
    return lines[: end + 1], lines[end + 1:]


def keep_frontmatter(result, current):
    """SKILL.md 開頭的 name／description 由 repo 自己決定（例如中文版用中文描述），只換內文。
    Keep the repo's own frontmatter (name/description) and replace only the body."""
    if not current:
        return result
    old_fm, _ = frontmatter_split(current)
    new_fm, body = frontmatter_split(result)
    if not old_fm:
        return result
    if not new_fm:
        return "\n".join(old_fm + [""] + body).rstrip() + "\n"
    return "\n".join(old_fm + body).rstrip() + "\n"


def main():
    check = "--check" in sys.argv[1:]
    stale = False
    for job in JOBS:
        src = newest(job["glob"])
        result = build(open(src, encoding="utf-8").read(), job)
        rel_out = os.path.relpath(job["out"], ROOT)
        current = open(job["out"], encoding="utf-8").read() if os.path.exists(job["out"]) else None
        result = keep_frontmatter(result, current)
        if check:
            if current != result:
                stale = True
                print("過期 / out of date: %s（來源 %s）" % (rel_out, os.path.basename(src)))
            else:
                print("一致 / up to date: " + rel_out)
            continue
        open(job["out"], "w", encoding="utf-8").write(result)
        print("已由 %s 產生 %s / generated" % (os.path.basename(src), rel_out))
    sys.exit(1 if stale else 0)


if __name__ == "__main__":
    main()
