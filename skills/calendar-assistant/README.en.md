[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# calendar-assistant

A calendar assistant. It parses a meeting or event from a screenshot, a poster, a letter, or a text message, and writes it to the Google Calendar account the user names.

The skill is not tied to any personal account. Create and update always use the Google Calendar the user names.

## What it does

- **Image or text parsing.** Pulls the time, the place, and the extra details out of a screenshot, a poster, a letter, or pasted invitation text, and turns them into a short title, a location, and a description.
- **Verified write, with a loud failure warning.** It must call the Google Calendar tool and create an Event on the target account the user names. If the write does not succeed — not authorized, the connection failed, the target calendar cannot be found, or any other reason — the reply opens with a prominent warning, states the cause, and includes the organized event details so the user can add it by hand or retry after authorizing again.
- **Date, duration, and all-day rules.** The default timezone is the user's local timezone (for example `Asia/Taipei, UTC+8`), unless the content names another one. A month and day alone resolve to the nearest future date from the current system time. A start time with no length defaults to 1 hour. A date with no specific time at all is an all-day event.
- **Guest filtering and a two-step confirmation.** Restaurant, hotel, and venue contact or reservation addresses are left out, as are automated or support addresses such as `noreply@`, `service@`, and `info@`. The event is created without sending invitations. After a successful create, the valid addresses that were detected are listed, and they are added and notified only after the user clearly agrees.

## Prerequisites

- A Google Calendar connector (MCP tool) connected, so an event can be created on the account the user names, and so guests can be updated and notified after confirmation.

## How to use

Give the assistant [`SKILL.en.md`](SKILL.en.md) in this directory. Upload a schedule screenshot, a poster, or a letter, paste invitation text, or ask to add it to the calendar or to create an event, and the assistant follows that skill.

You can customize the skill for yourself: set the target Google Calendar account and the default timezone to the ones you use. If you leave them unset, the timezone is the user's local timezone (for example `Asia/Taipei, UTC+8`).

The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). The Traditional Chinese overview is [README.md](README.md).

## Changelog

### v1.0 (2026-12-18)

- Initial release. Parse a meeting or event from a screenshot, a poster, a letter, or a pasted invitation, and create it on the Google Calendar account the user names. Includes a verified write with a loud failure warning, date, duration, and all-day rules, title, location, and description cleanup, and guest filtering with a two-step invite confirmation. The default timezone is the user's local timezone (for example `Asia/Taipei, UTC+8`). No account is hard-coded.
