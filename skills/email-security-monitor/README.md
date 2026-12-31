**繁體中文** | [English](README.en.md)

[← 返回首頁](../../README.md)

# email-security-monitor

> **本 skill 是特別針對 Grok Bot 架構（routines、connectors、Gmail labels）設計的信件檢查代理程式；其他平台需自行改寫。**

> **本 skill 只處理電子郵件。** LINE 等通訊軟體傳來的檔案不在檢查範圍，請參考本 repo 的 [用 AI 自保：小公司的木馬防護做法](../../guides/ai-assisted-malware-defense/README.md)。
>
> **建議每 1 到 2 小時掃描一次。** Bot 掃描郵件非常消耗 token，太頻繁不划算。

## 背景

2026 年 12 月，我們公司透過 LINE 收到偽裝成文件的 ValleyRAT（銀狐）木馬：一個 `.img` 映像檔裡放著有合法簽章的程式和隱藏的惡意 DLL。這個代理負責電子郵件這個管道，及早找出類似的偽裝附件和釣魚信，讓收到信的人先停下來確認。員工端的防護做法見 [用 AI 自保](../../guides/ai-assisted-malware-defense/README.md)。

## 這個技能做什麼

- 透過 Gmail 觸發器收集新信，每 1 至 2 小時批次檢查（預設 2 小時），並搜尋最近 2 天尚未檢查的收件匣郵件補漏。
- 檢查異常附件、雙副檔名、偽冒寄件者、釣魚話術和可疑連結。
- 只對可疑附件在雲端電腦做靜態分析；可選用 VirusTotal 查詢 SHA-256，不上傳檔案。
- 所有檢查過的郵件加上「已檢查」標籤，可疑郵件再加紅色的「可疑郵件」標籤。標籤存在 Gmail 裡，所以代理不需要另外維護已處理清單。
- 只在 Grok Bot 聊天中通知新的可疑郵件；不回覆、不轉寄、不刪除、不移動郵件。

## 檢查過會長這樣

檢查過的郵件在 Gmail 會掛上「資安Bot/已檢查」標籤（手機版 Gmail 實際畫面）：

<img src="images/gmail-checked-label.jpg" alt="Gmail 收件匣中每封信都掛上「資安Bot/已檢查」標籤" width="360">

## 事前準備

- Grok Bot，以及支援搜尋、讀信和標籤操作的 Gmail connector。可以監控一個或多個信箱。
- 可選：雲端電腦上的靜態分析工具與自己的 VirusTotal API 金鑰。

## 怎麼用

把 [`SKILL.md`](SKILL.md) 交給 Grok Bot，說「幫我建立可疑郵件監控」。它會詢問信箱、巡檢間隔和需要留意的網域，建立標籤與每 2 小時的 routine，並先檢查最近 7 天的郵件。

Gmail 與防毒軟體仍需保持啟用。這個代理只看指定的 Gmail 收件匣，不涵蓋 LINE 等其他管道，也無法保證找出所有惡意郵件。

英文流程見 [`SKILL.en.md`](SKILL.en.md)。

## 修訂紀錄

### v1.0 (2026-12-31)

- 初版。依實際使用中的資安郵件監控 Grok Bot 整理成通用範本。
