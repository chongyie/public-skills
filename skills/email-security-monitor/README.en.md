[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# email-security-monitor

> **This skill is an email-inspection agent designed specifically for the Grok Bot architecture (routines, connectors, Gmail labels). Other platforms need to adapt it themselves.**

> **This skill covers email only.** Files arriving through messaging apps such as LINE are out of scope; see [Defending with AI: How a Small Company Handles Trojans](../../guides/ai-assisted-malware-defense/README.en.md) in this repo.
>
> **Scan every 1 to 2 hours.** Email scanning by a bot uses a lot of tokens, so scanning more often is rarely worth it.

## Background

In December 2026, our company received a ValleyRAT (Silver Fox) trojan disguised as a document through LINE: an `.img` disk image containing a legitimately signed program and a hidden malicious DLL. This agent covers email, finding similar disguised attachments and phishing early so that recipients stop and verify before acting. For the practices employees follow, see [Defending against trojans with AI](../../guides/ai-assisted-malware-defense/README.en.md).

## What it does

- Collects new mail through a Gmail trigger, checks it in batches every 1 to 2 hours (default: 2 hours), and searches the last 2 days of the inbox for any unchecked mail that was missed.
- Looks for unusual attachments, double extensions, spoofed senders, phishing language, and suspicious links.
- Runs static analysis on the cloud computer only for suspicious attachments. Optionally looks up SHA-256 on VirusTotal without uploading files.
- Adds a checked label to all checked mail and a red suspicious label to suspicious mail. Because the labels live in Gmail, the agent does not need a separate list of processed messages.
- Notifies the user in Grok Bot chat only about new suspicious mail. It does not reply to, forward, delete, or move mail.

## What checked mail looks like

Checked mail gets the `資安Bot/已檢查` ("Security Bot/Checked") label in Gmail (actual screenshot from the Gmail mobile app):

<img src="images/gmail-checked-label.jpg" alt="Gmail inbox where every message carries the 資安Bot/已檢查 label" width="360">

## Prerequisites

- Grok Bot and a Gmail connector that supports searching, reading, and labeling mail. It can monitor one or more mailboxes.
- Optional: static analysis tools on the cloud computer and your own VirusTotal API key.

## How to use

Give Grok Bot [`SKILL.en.md`](SKILL.en.md) and say "Set up suspicious email monitoring for me." It asks which mailboxes to monitor, the interval, and which domains to watch, creates the labels and a routine that runs every 2 hours, and first checks the last 7 days of mail.

Keep Gmail's protection and antivirus software enabled. This agent only checks the inboxes of the specified Gmail accounts. It does not cover other channels such as LINE and cannot guarantee that it finds every malicious email.

The Traditional Chinese files use the original label names `資安Bot/已檢查` and `資安Bot/可疑郵件`. The Traditional Chinese procedure is [`SKILL.md`](SKILL.md).

## Changelog

### v1.0 (2026-12-31)

- Initial release. A generic template based on an email security monitoring Grok Bot in actual use.
