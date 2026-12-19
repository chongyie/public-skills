[繁體中文](lessons-learned.md) | **English**

[← Back to Multi-AI Guide](README.en.md)

# Multi-AI Assistants: Lessons from Trying to Save Tokens and Hitting Landmines

*This is a translation of the [Traditional Chinese original](lessons-learned.md).*

This is a living record of the landmines we actually hit while trying to save tokens: we meant to save, and ended up paying more. We wrote them down so you don't have to pay the same tuition. For the main guide, see [Multi-AI Assistants: A Practical Guide to Splitting the Work and Saving Tokens](README.en.md).

Each lesson has three parts: **What we meant to save → The landmine we hit → How we changed it**.

## 1. Routing work elsewhere to save quota, only to spend more on coordination and retries

- **What we meant to save**: Hand a finished document to Gemini (agy) to push to GitHub and open a PR, to save the primary assistant's quota.
- **The landmine we hit**: agy's headless mode blocked `gh pr create`. The retries back and forth cost more quota than running one line of `git + gh` locally. Also, waking another Bot (such as a dedicated assistant) for a small task burns the primary assistant's quota just on waking it and coordinating back and forth.
- **How we changed it**: For uploading prepared files to GitHub, send them directly with local `git + gh` in one go. Coding or changing a whole repo goes to Claude Code, with Gemini stepping in when Claude runs out of quota. Small scripts call the command-line tool directly, without waking other Bots for no reason.

## 2. A rule kept only in memory, not made into a skill that triggers on its own

- **What we meant to save**: Set a rule to reroute once quota reaches 85%, so we wouldn't burn into purchased extra quota.
- **The landmine we hit**: The rule lived only as a background principle. Once an LLM is absorbed in solving a problem, or a conversation runs long, it forgets to check the quota first and quietly burns into purchased extra quota.
- **How we changed it**: We made it the "check quota before heavy work" skill, which forces one quota check before any heavy job of more than two steps. The dispatch rules were also split into 5 single-purpose skills that trigger precisely only when needed.

## 3. Handing work to an AI that isn't good at it, or has a pitfall, means wasted runs and costly rework

- **What we meant to save**: Send work to an AI with plenty of quota, or one that seemed like a good fit.
- **The landmine we hit**: We asked Kimi to edit a Google Drive document, but it couldn't edit it, so the run was wasted. We had Grok Bot read and revise a long document over and over, or repeatedly tweak PDF font layout and signature background removal by trial and error. Several rounds burned a lot of quota.
- **How we changed it**: Long documents (over 5,000 characters) and coding go to Claude from the start. PDF filling, layout, and background removal and compositing became a skill that goes to Gemini (agy).

## 4. Tweaking the same document bit by bit by voice while driving

- **What we meant to save**: We thought adjusting a travel document out loud while driving would be efficient.
- **The landmine we hit**: In a Tesla, over a 40-minute drive, every exchange reread the whole document, and it burned 50% of the quota.
- **How we changed it**: We set up a `Swap` folder in Google Drive and designed "batch-log mode." While driving, things are only written down, not carried out, and handled together in one batch when there is time.

## 5. Letting the primary assistant browse the web for research, or letting several AIs chat in a group

- **What we meant to save**: Ask the primary assistant directly to look things up online, or have several AIs discuss together in a group.
- **The landmine we hit**: Just finding sightseeing information for Christmas Eve on Ishigaki Island burned 20% of the quota. When several AIs chat at length in a group, each AI rereads the whole context again.
- **How we changed it**: Web research goes to Gemini (agy). When a browser actually has to be operated, the work is assigned to Muse by email. Multi-AI discussion goes through a dedicated program, and the group is only for the final call. They pass only the conclusion and the file path, never the full text or the reasoning.

## 6. Background monitoring and schedules that wake the assistant too often

- **What we meant to save**: Have the assistant watch mail, scan recordings, and check competitor news automatically, saving the time of checking by hand.
- **The landmine we hit**: At first, every email woke the assistant right away, and recordings and competitor news were scanned every day. Unrelated messages kept waking the assistant and burning quota for nothing.
- **How we changed it**: Reply monitoring got filter conditions and wakes the assistant at most once a day. Recording scans moved to once every two days. Scheduled searches that aren't necessary were paused. Watching pages for changes is now done by a program that compares them and notifies only when something changed.

## Changelog

- **v1.0 (2026-12-20):** First write-up, with 6 real lessons. New lessons will be added over time.
