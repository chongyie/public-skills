[繁體中文](README.md) | **English**

# public-skills

Welcome.

This is a public collection of practical AI agent skills, workflows, and multi-agent experience, shared freely under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE). Read it, adapt it, quote it, and pass it on.

What lives here is what actually gets used day to day: which job goes to which AI, how to keep token quota in reserve, and reusable skill modules an assistant can read directly.

[`personal-bookkeeping`](skills/personal-bookkeeping/README.en.md) is the one project here that counts as a system. It demonstrates **public design**: instead of only publishing code, publish the concept, the design thinking and a reference design, so each person's AI agent can build a version that fits them. The other skills are prompt sharing.

## Contents

| Path | What it covers | 繁體中文 | English |
| --- | --- | --- | --- |
| [`guides/multi-agent-resource-allocation/`](guides/multi-agent-resource-allocation/README.en.md) | A practical introduction to splitting work across AI assistants and saving tokens. One primary assistant is the window; heavy work goes to the tool that is good at it, and six habits keep the quota. | [閱讀](guides/multi-agent-resource-allocation/README.md) | [Read](guides/multi-agent-resource-allocation/README.en.md) |
| [`guides/ai-assisted-malware-defense/`](guides/ai-assisted-malware-defense/README.en.md) | How a small company defends against trojans with AI. The staff notice and design rationale after a disguised LINE trojan: standard accounts for key departments, and suspicious files go to AI first. | [閱讀](guides/ai-assisted-malware-defense/README.md) | [Read](guides/ai-assisted-malware-defense/README.en.md) |
| [`skills/biz-card-scanner/`](skills/biz-card-scanner/README.en.md) | Scan business-card photos, pair front and back, prefer an electronic-card QR code, write bilingual details and E.164 phone numbers into the user's Google Contacts, and back up the original images to Google Drive. | [閱讀](skills/biz-card-scanner/README.md) · [SKILL.md](skills/biz-card-scanner/SKILL.md) | [Read](skills/biz-card-scanner/README.en.md) · [SKILL.en.md](skills/biz-card-scanner/SKILL.en.md) |
| [`skills/calendar-assistant/`](skills/calendar-assistant/README.en.md) | Parse a meeting or event from a screenshot, a poster, a letter, or a pasted invitation, and create it on the Google Calendar account the user names. Includes a verified write with a loud failure warning, date, duration, and all-day rules, plus guest filtering and a two-step invite confirmation. | [閱讀](skills/calendar-assistant/README.md) · [SKILL.md](skills/calendar-assistant/SKILL.md) | [Read](skills/calendar-assistant/README.en.md) · [SKILL.en.md](skills/calendar-assistant/SKILL.en.md) |
| [`skills/chinese-to-english-translator/`](skills/chinese-to-english-translator/README.en.md) | Turn Chinese words, phrases, sentences, or paragraphs into natural English. A word or phrase gets a vocabulary deep dive (Mode A). A sentence or paragraph gets business-formal, conversational, and concise versions, plus a structural analysis (Mode B). | [閱讀](skills/chinese-to-english-translator/README.md) · [SKILL.md](skills/chinese-to-english-translator/SKILL.md) | [Read](skills/chinese-to-english-translator/README.en.md) · [SKILL.en.md](skills/chinese-to-english-translator/SKILL.en.md) |
| [`skills/email-security-monitor/`](skills/email-security-monitor/README.en.md) | An email-inspection agent developed specifically for the Grok Bot architecture. Checks Gmail every 1 to 2 hours for disguised attachments, spoofed senders, and phishing; labels mail and notifies only about new suspicious messages. | [閱讀](skills/email-security-monitor/README.md) · [SKILL.md](skills/email-security-monitor/SKILL.md) | [Read](skills/email-security-monitor/README.en.md) · [SKILL.en.md](skills/email-security-monitor/SKILL.en.md) |
| [`skills/english-improvement-consultant/`](skills/english-improvement-consultant/README.en.md) | An English improvement consultant. It corrects grammar, spelling, and punctuation, and offers casual, professional-business, and concise rewrites, plus the nuances of idiomatic alternatives. It triggers only when the user explicitly asks for a correction, a polish, or another style. An English word or paragraph pasted with no edit request goes to english-to-chinese-and-english-dictionary. | [閱讀](skills/english-improvement-consultant/README.md) · [SKILL.md](skills/english-improvement-consultant/SKILL.md) | [Read](skills/english-improvement-consultant/README.en.md) · [SKILL.en.md](skills/english-improvement-consultant/SKILL.en.md) |
| [`skills/english-to-chinese-and-english-dictionary/`](skills/english-to-chinese-and-english-dictionary/README.en.md) | Turn English words, phrases, idioms, sentences, or paragraphs into Traditional Chinese, with an English definition. A word or phrase gets a deep dive (Mode A: KK phonetics, a Cambridge- or Oxford-style definition, roots, and collocations). A sentence or paragraph gets a fluent translation, a grammatical breakdown, and the key vocabulary (Mode B). | [閱讀](skills/english-to-chinese-and-english-dictionary/README.md) · [SKILL.md](skills/english-to-chinese-and-english-dictionary/SKILL.md) | [Read](skills/english-to-chinese-and-english-dictionary/README.en.md) · [SKILL.en.md](skills/english-to-chinese-and-english-dictionary/SKILL.en.md) |
| [`skills/personal-bookkeeping/`](skills/personal-bookkeeping/README.en.md) | BookKeeping personal finance. Daytime text or receipt entries go to a staging inbox; a daily 01:00 run writes them into a Google Sheets annual ledger and produces fixed-template weekly, monthly, and yearly reports. Each row carries a Source ID, so nothing is booked twice. The data stays in the user's own Google account. | [閱讀](skills/personal-bookkeeping/README.md) · [SKILL.md](skills/personal-bookkeeping/SKILL.md) | [Read](skills/personal-bookkeeping/README.en.md) · [SKILL.en.md](skills/personal-bookkeeping/SKILL.en.md) |

## Install with Claude Code

This repository is also a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`). Each skill is its own plugin, so you can install only what you need. In Claude Code, type:

```
/plugin marketplace add chongyie/public-skills
/plugin install personal-bookkeeping@chongyie-skills
```

Swap the name in the second line for any other skill in the table. A plugin installs the Traditional Chinese `SKILL.md`; for English, use the `SKILL.en.md` in each folder directly. For the bookkeeping skill, also run its Setup Prompt once, as its README describes, to create the ledger and the Environment sheet in Google Drive. If you already use an older bookkeeping version, follow "Upgrading from an older version" in the bookkeeping README after updating.

## Repository layout

- `guides/` holds practical playbooks and experience sharing. Each piece is a way of working you can follow, including the tradeoffs.
- `skills/` holds reusable `SKILL.md` modules. An assistant can read a module and carry out that specific job.
- `tools/` holds small maintenance scripts. `sync_skill.py` regenerates the bookkeeping skill's `SKILL.md` from its Skill Definitions (see that skill's README).
- `.claude-plugin/marketplace.json` is the Claude Code plugin list; each skill is one plugin.
