**繁體中文** | [English](README.en.md)

# public-skills

歡迎。

這是一份公開的收藏，用來免費分享可以拿去用的 AI 助理技能、工作流程，以及多個助理一起工作的實戰經驗。內容以 [MIT + NO CLAUDE License（MITNC-1.0）](LICENSE) 釋出，歡迎閱讀、改寫、引用與再分享。

這裡放的是日常真的在用的做法：哪件事交給哪一個 AI、怎麼把 token 額度留下來，以及讓助理可以直接讀取的技能模組。

其中 [`personal-bookkeeping`](skills/personal-bookkeeping/README.md) 是唯一稱得上系統的專案，用來示範**公開設計**：不只公開原始碼，而是公開概念、設計想法和參考設計，讓每個人的 AI agent 做出適合自己的版本。其他技能都是提示詞分享。

## 目錄

| 路徑 | 內容 | 繁體中文 | English |
| --- | --- | --- | --- |
| [`guides/multi-agent-resource-allocation/`](guides/multi-agent-resource-allocation/README.md) | 多 AI 助理資源分配與省 Token 實戰簡介。用一個主助理當窗口，把重活分給擅長的工具，並用六個心法把額度留下來。 | [閱讀](guides/multi-agent-resource-allocation/README.md) | [Read](guides/multi-agent-resource-allocation/README.en.md) |
| [`guides/ai-assisted-malware-defense/`](guides/ai-assisted-malware-defense/README.md) | 用 AI 自保的小公司木馬防護做法。LINE 偽裝木馬事件後的公告與設計理由：關鍵部門用一般帳號、可疑檔案先交給 AI 檢查。 | [閱讀](guides/ai-assisted-malware-defense/README.md) | [Read](guides/ai-assisted-malware-defense/README.en.md) |
| [`skills/biz-card-scanner/`](skills/biz-card-scanner/README.md) | 掃描名片照片，配對正反面，優先讀電子名片 QR Code，將中英文資料與國際格式電話寫入使用者的 Google Contacts，並把原圖備份到 Google Drive。 | [閱讀](skills/biz-card-scanner/README.md) · [SKILL.md](skills/biz-card-scanner/SKILL.md) | [Read](skills/biz-card-scanner/README.en.md) · [SKILL.en.md](skills/biz-card-scanner/SKILL.en.md) |
| [`skills/calendar-assistant/`](skills/calendar-assistant/README.md) | 根據截圖、海報、信件或邀約文字解析會議與活動，寫入使用者指定的 Google Calendar。含寫入驗證與失敗警告、日期／時長／全天規則，以及受邀人過濾與兩段式邀請確認。 | [閱讀](skills/calendar-assistant/README.md) · [SKILL.md](skills/calendar-assistant/SKILL.md) | [Read](skills/calendar-assistant/README.en.md) · [SKILL.en.md](skills/calendar-assistant/SKILL.en.md) |
| [`skills/chinese-to-english-translator/`](skills/chinese-to-english-translator/README.md) | 將中文單字、片語、句子或段落翻譯成自然道地的英文。單字或片語做詞彙深度解析（模式 A）；句子或段落提供商務正式、日常自然與精簡俐落等風格的譯文與句構解析（模式 B）。 | [閱讀](skills/chinese-to-english-translator/README.md) · [SKILL.md](skills/chinese-to-english-translator/SKILL.md) | [Read](skills/chinese-to-english-translator/README.en.md) · [SKILL.en.md](skills/chinese-to-english-translator/SKILL.en.md) |
| [`skills/email-security-monitor/`](skills/email-security-monitor/README.md) | 特別針對 Grok Bot 架構開發的信件檢查代理程式。每 1 至 2 小時批次檢查 Gmail 的偽裝附件、偽冒寄件者與釣魚信，以標籤記錄，只通知新發現的可疑郵件。 | [閱讀](skills/email-security-monitor/README.md) · [SKILL.md](skills/email-security-monitor/SKILL.md) | [Read](skills/email-security-monitor/README.en.md) · [SKILL.en.md](skills/email-security-monitor/SKILL.en.md) |
| [`skills/english-improvement-consultant/`](skills/english-improvement-consultant/README.md) | 英文改善顧問。修正文法、拼字與標點，並提供日常會話、專業商務與精簡三種改寫，以及地道替換詞的語義差異。僅在使用者明確要求修正、潤飾或不同風格版本時觸發；只貼上英文單字或段落而未要求修改時，交由 english-to-chinese-and-english-dictionary 處理。 | [閱讀](skills/english-improvement-consultant/README.md) · [SKILL.md](skills/english-improvement-consultant/SKILL.md) | [Read](skills/english-improvement-consultant/README.en.md) · [SKILL.en.md](skills/english-improvement-consultant/SKILL.en.md) |
| [`skills/english-to-chinese-and-english-dictionary/`](skills/english-to-chinese-and-english-dictionary/README.md) | 將英文單字、片語、慣用語、句子或段落翻譯成繁體中文，並附英英釋義。單字或片語做深度解析（模式 A，含 KK 音標、劍橋／牛津風格定義、字根與搭配詞）；句子或段落提供流暢譯文、文法結構拆解與核心詞彙（模式 B）。 | [閱讀](skills/english-to-chinese-and-english-dictionary/README.md) · [SKILL.md](skills/english-to-chinese-and-english-dictionary/SKILL.md) | [Read](skills/english-to-chinese-and-english-dictionary/README.en.md) · [SKILL.en.md](skills/english-to-chinese-and-english-dictionary/SKILL.en.md) |
| [`skills/personal-bookkeeping/`](skills/personal-bookkeeping/README.md) | BookKeeping 個人記帳。白天把文字或收據寫進暫存區，每日 01:00 批次寫入 Google Sheets 年度帳本，並產出固定範本的週報、月報、年報。每筆帶來源編號，不會重複入帳。資料留在使用者自己的 Google 帳號。 | [閱讀](skills/personal-bookkeeping/README.md) · [SKILL.md](skills/personal-bookkeeping/SKILL.md) | [Read](skills/personal-bookkeeping/README.en.md) · [SKILL.en.md](skills/personal-bookkeeping/SKILL.en.md) |

## 用 Claude Code 安裝

這個倉庫也是 Claude Code 的外掛清單（`.claude-plugin/marketplace.json`），每個 skill 是一個外掛，可以只裝需要的。在 Claude Code 輸入：

```
/plugin marketplace add chongyie/public-skills
/plugin install personal-bookkeeping@chongyie-skills
```

第二行換成目錄表裡的其他 skill 名稱就能裝別的。外掛裝的是繁中版 `SKILL.md`；要英文版請直接用各資料夾的 `SKILL.en.md`。記帳 skill 裝好後，還要先照它的 README 跑一次安裝提示詞，建好 Google Drive 裡的帳本與環境檔。已在用舊版記帳的人，更新後照記帳 README 的「從舊版升級」做。

## 倉庫結構

- `guides/`：實戰手冊與經驗分享。每一篇都是可以照著做的做法與取捨。
- `skills/`：可重用的 `SKILL.md` 模組。助理可以直接讀取這些模組來做特定的事。
- `tools/`：維護用的小程式。`sync_skill.py` 由記帳技能的 Skill 定義檔重新產生 `SKILL.md`（用法見該技能的 README）。
- `.claude-plugin/marketplace.json`：Claude Code 外掛清單，每個技能是一個外掛。
