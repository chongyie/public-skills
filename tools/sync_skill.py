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

# 每種語言：定義檔路徑樣式、輸出檔、SKILL 內容所在的標題、環境檔 ID 佔位字、環境檔那一行開頭、外掛版補充
JOBS = [
    {
        "glob": os.path.join(SKILL_DIR, "zh-TW", "BookKeeping Skill 定義檔_*.md"),
        "out": os.path.join(SKILL_DIR, "SKILL.md"),
        "heading": "SKILL.md 完整內容",
        "placeholder": "{{環境檔ID}}",
        "id_line": "- 環境檔 ID：",
        "note_start": "- 外掛版補充",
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
        "heading": "Full `SKILL.md` Content",
        "placeholder": "{{ENV_SHEET_ID}}",
        "id_line": "- Environment Sheet ID:",
        "note_start": "- Plugin note",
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
    # 標題的 # 層級或粗體可能隨匯出方式不同，只比對文字 / match the heading text, ignoring # level and bold
    all_lines = text.splitlines()
    plain = lambda l: l.strip().lstrip("#").strip().strip("*").strip()
    idx = next((i for i, l in enumerate(all_lines)
                if l.lstrip().startswith("#") and plain(l) == job["heading"]), None)
    if idx is None:
        sys.exit("找不到標題 / heading not found: " + job["heading"])
    lines = all_lines[idx + 1:]
    start = next(i for i, l in enumerate(lines) if l.strip() == "---")
    lines = lines[start:]
    # 去掉包住 SKILL 內容的 ``` 圍欄 / drop the code fence around the SKILL content
    end = next(i for i, l in enumerate(lines[1:], 1) if l.strip() == "---")
    rest = lines[end + 1:]
    if rest and rest[0].strip().startswith("```"):
        rest = rest[1:]
    while rest and rest[-1].strip() in ("", "```"):
        rest.pop()
    out = lines[: end + 1] + rest
    body = "\n".join(out)
    if job["placeholder"] not in body:
        sys.exit("定義檔裡沒有 %s，可能填了真的環境檔 ID，請換回佔位字再發行 / real ID found, restore the placeholder"
                 % job["placeholder"])
    # 定義檔還沒有外掛版補充時，加在環境檔 ID 那一行後面 / add the plugin note if missing
    if not any(l.startswith(job["note_start"]) for l in out):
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
    if not old_fm or not new_fm:
        return result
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
