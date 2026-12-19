[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# Multi-AI Assistants: A Practical Guide to Splitting the Work and Saving Tokens

*This is a translation of the [Traditional Chinese original](README.md). The examples, the numbers, and the six habits follow that text.*

## Summary

This article shares how to split work across several AI assistants so the token quota lasts longer. The core approach is to use Grok Bot as the main window (it understands the request, breaks it down, and coordinates) and to hand the heavy work to tools that are good at it, such as Gemini and Claude. Six habits do the saving: let each AI do what it is good at, pass along only the conclusion and the file location, and reroute automatically when quota is being watched. That keeps any single AI from running dry. These are the author's personal notes from real use. Readers can adjust them to their own subscriptions and needs.

## The article

Several AI assistants are growing quickly in the market, and I use them for work and for everyday life. Each one comes with its own subscription quota. Think of it as "how much work you can do this month." And they are not equally good at the same things. A job GEMINI can do cheaply can cost a fortune if you give it to Grok. If every task goes to the same AI, the quota hits the bottom fast.

So I want to share how I let each AI do what it is good at, and how I try to avoid spending the extra quota I bought on top.

## 1. The core idea: pick one main window, then send the work out

It comes down to one sentence: the primary assistant does the thinking and the managing, and the heavy work goes to the AI best suited for it.

The primary assistant is like a company's PM. It listens until it understands the request, breaks the task down, assigns the work, and checks the result at the end.

I use Grok Bot. On work it is not good at, it burns quota very fast. So I keep Grok Bot for conversation and judgment. It does not have to do every job itself.

The other AIs (Gemini, Claude, Kimi, Muse, and others) already come with their own subscriptions. Let each one do its job and they cover for one another, which saves a lot of quota. The Bot can connect to them and use the quota included with each subscription. One warning from my own experience: if the dispatch setup is off, you can end up spending even more.

## 2. How the roles are split

![Multi-AI division of work: a primary assistant dispatches to Gemini, Claude, Kimi, and Muse](images/diagram1_architecture.png)

*The primary assistant sits at the top and handles overall coordination and dispatch. Under it: Gemini (search and organizing), Claude (deep thinking and long documents), Kimi (sharing the load and discussion), and Muse (web operations). The line at the bottom reads: each does its own job, and they cover for one another.*

- **Primary assistant, Grok Bot (PM):** Day-to-day conversation, understanding what I want, breaking tasks down, coordinating everyone, plus light work and the final wrap-up. Note: if ordinary Grok can finish the same job, I do it myself in Grok by hand, and I do not use Grok Bot. Both can get the work done, but the Bot burns far more of the usage quota. Grok Bot is an excellent assistant, but it is not the best at every specialty. Let it do the dispatching and the assistant work. I also try to keep only one primary assistant, so my attention does not scatter.
- **Gemini (search and bulk organizing):** Looking things up online, sorting and summarizing large piles of documents and mail, deep research, and writing small automation tools. Once a tool is written, the primary assistant only has to try whether it works. It does not need to review the code line by line. This is what Gemini is best at. When I need to find information, or handle something that uses a GOOGLE service, GEMINI costs much less. I reach Gemini through Antigravity (a command-line connection tool) running on the Bot's cloud. Besides looking things up online, work that invites repeated trial and error, such as filling in PDF forms, laying out fonts, and cutting out and compositing signatures, now goes to Gemini as well, written up as the "PDF and image compositing goes to agy" skill. Also, when Claude Code (Claude Pro subscription) runs out of quota, coding work is covered by Gemini (agy) instead.
- **Claude (deep thinking and long documents):** Deep reasoning, a last check on key conclusions, polishing prose, and reading or rewriting longer documents (for example, more than about 5,000 characters, or over 10 pages). Take the same job of condensing a document. Grok Bot can read it over and over and still not finish it. Claude finishes it in one pass, and it costs less. I reach Claude through the Claude CLI (a command-line connection tool) running on the Bot's cloud. Coding and changing a whole repo now go to Claude Code (Claude Pro subscription) first, and Gemini (agy) steps in when Claude runs out of quota. As for uploading prepared files to GitHub and opening a PR, sending them directly with local git + gh in one go is the cheapest. There is no need to start a Cloud Agent or route through agy.
- **Kimi (sharing the load and multi-party discussion):** Quota is plentiful. Good for sharing text-processing work, and it joins cross-discussion among several AIs. It has trouble with Google Drive and cannot edit files there. Watch out for that.
- **Muse (operating web pages for me):** Anything that means actually opening a browser and operating a page. That takes the most time and the most quota. I assign the work by email, and it emails back on its own when the job is done. Its tokens are the cheapest, but I do not trust META, so I have not granted it any GOOGLE permissions at all.
- **Other small helpers:** Graphic design, bookkeeping, cleaning up meeting recordings, and the like. I call them in when I need them.

## 3. Six field habits for saving tokens

("Token" is the unit an AI uses to count work. The more you use, the faster the quota goes.)

![Six habits for saving tokens, labeled 1 through 6](images/diagram2_token_saving.png)

*① Give each AI the work it is good at — pick the right AI, and the result is both better and cheaper. ② Pass only the conclusion and where the file lives — don't paste the full text back and forth, and you keep the quota. ③ At 85% of quota, reroute automatically — heavy reading and analysis go to Gemini. ④ Check on a schedule and look less often; let a program do it — filter first, and wake the assistant at most once a day. ⑤ Log in a batch first, then process when you are free — in the car, save into the Swap file and run it once. ⑥ Use a dedicated program for multi-AI discussion — the group chat only makes the final call, and only the result comes back.*

### ① Let each AI do what it is good at

The same job can cost wildly different amounts of quota depending on which AI you give it to. Looking things up, sorting a large amount of mail, or using a native Google service: Gemini is fast and cheap. Give that same work to Grok Bot and the price can be much higher. So I wrote a few simple rules that send each job to the AI that is good at it. The AI that is good at the job usually does it better, and it usually spends the least quota.

### ② Pass only the conclusion and the file location. Don't paste the full text back and forth.

The full result from another AI is always saved as a file. Never send back the chain of thought or anything else that burns resources. When they report to the primary assistant, they say only the conclusion that matters and where the file is, so long text does not occupy quota again and again. This matters a great deal when several AIs work together.

### ③ At 85% of quota, reroute automatically

Before a heavy task, the primary assistant checks its own weekly quota. Once usage is at 85% or above, bulk reading, analysis, and organizing go to Gemini. It keeps only planning and light work for itself. That alone is not enough. The moment the Bot has to open a web page, it burns quota hard. I once asked it only to find sightseeing information for Christmas Eve on Ishigaki Island, and the Bot used 20% of the quota. From then on I send every research job to Gemini. Later, this "check the quota before heavy work" rule became a skill that triggers on its own: before any heavy job that takes more than two steps, reads many files, organizes or analyzes, writes scripts, or needs repeated fine-tuning, the weekly quota is checked once, so it is not skipped because the assistant forgot. Note that at 85% of quota or above, specialized roles such as Claude and Muse keep running as usual. The only change is to the primary assistant itself: heavy reading, analysis, and organizing that the primary assistant could carry are all reassigned to Gemini (agy), and the primary assistant keeps only planning and replying.

### ④ Check on a schedule: look less often, and let a program compare

Take waiting for a reply. Set the filter first, and check at most once a day. Mail that does not match never wakes the assistant, so it costs no quota.

When I am watching a page for changes, I let a program do the comparison, and I get a notice only when something actually changed. I also stretch routine background checks, for example to once every two days.

### ⑤ Write it down first, then handle it in one pass when you have time

When I am driving or busy, I can turn on "batch-log mode." Things I say out loud are written into a document one by one, and nothing runs right away. When I have time, I handle them together. That saves a lot of fragmented back-and-forth. This is extremely important when I use the Bot in the car. I once tried, in a Tesla, to have the Bot revise my Ishigaki travel plan. Because it had to read my travel-planning document every time, a drive of 40 minutes each way burned 50% of my usage. I got smarter after that. When I talk to the Bot in the car, I give it a Google Drive folder named Swap. Every assignment from the car is written first into that day's Swap file, and only later processed as a batch. That saves a huge number of tokens.

### ⑥ Multi-AI discussion goes through a dedicated program. The group is only for the final call.

If several AIs talk at length in a group, each one spends quota all over again. So the conversation is finished first in a dedicated discussion program (the Bot wrote this program itself). The group is only for the final confirmation. And each AI returns only the result, not the reasoning in between. Using a program instead of an LLM cuts consumption by a lot.

## 4. Practical design considerations: why design it this way?

### Why make "check usage first" a skill that triggers on its own?

Once an LLM is absorbed in solving a problem, or a conversation runs long, it easily forgets background rules like "check the quota first," and it can quietly burn into purchased extra quota. Making it a skill that triggers before heavy work starts is what actually holds this line.

### Why split it into 5 single-purpose skills instead of one big rule?

Packing every rule into one bundle not only costs tokens each time it loads, it also blurs when each rule should apply. Splitting them into 5 small skills, "check quota before heavy work," "web research goes to agy," "PDF and image compositing goes to agy," "large documents go to Claude," and "batch-log mode," lets each do its own job and trigger precisely only when needed. That is the most economical.

### Separate the writing from the heavy execution

Public-facing guides are always written by the primary assistant (Grok Bot) itself, so they stay concise, easy to read, and free of filler. Heavy work such as drawing flowcharts goes to Gemini (agy). Coding and changing a whole repo go to Claude Code first, with Gemini stepping in when Claude runs out of quota. Uploading prepared files to GitHub and opening a PR is sent directly with local git + gh. This keeps both quality and cost in check.

### The 85% threshold applies to the primary assistant, not to the specialized roles

Weekly usage at 85% or above does not mean every job moves to Gemini. Specialized roles such as Claude and Muse keep running as usual, because they draw on their own subscription quotas. What actually changes is the primary assistant: heavy reading, analysis, and organizing that the primary assistant could carry itself are all reassigned to Gemini (agy), and the primary assistant keeps only planning, dispatching, and replying.

![Decision flow before heavy work: check the quota first, then dispatch](images/diagram3_decision_flow.png)

*When a task arrives, first decide whether it is heavy work. Light conversation and simple lookups are handled directly by the primary assistant, Grok Bot. Heavy work triggers "check the weekly quota before heavy work." The flow then splits into two zones. First, "Specialized division of work keeps running (whatever the quota)": Gemini (agy) handles web research, PDF and image compositing, and drawing flowcharts; Claude Code handles coding, changing a whole repo, long documents (>5,000 characters), and deep review (Gemini steps in when Claude's quota runs out); Muse (assigned by email) handles actually operating web pages in a browser; local git + gh handles uploading prepared files to GitHub and opening a PR (no Cloud Agent). Second, "The 85% weekly quota threshold (decides whether the primary assistant takes on general heavy work)": below 85%, the primary assistant, Grok Bot, handles communication and coordination, writes concise guides, and can take on light-to-medium reading and organizing; at 85% or above, the primary assistant switches to power-saving mode, and heavy reading, analysis, and organizing that the primary assistant could otherwise carry are all reassigned to Gemini (agy), leaving the primary assistant only planning, dispatching, and replying (with a note added).*

For the landmines we hit while trying to save tokens, see [Lessons from Trying to Save Tokens](lessons-learned.en.md).

## Closing

Bot-style AI agents are genuinely powerful, but if you are not careful and go past what the subscription includes, the bill can jump in an instant. Ten-plus US dollars for a single question is normal.

So the conclusion is this. Right now, one AI cannot carry every job. The cost is not worth it. Subscribing to several AIs to do different jobs is likely to be the normal setup, which is why the work has to be split among different AIs. Which jobs I choose to send to which kind of AI is my own choice for now. Adjust it for yourself.

I am sharing my experience here. It may not be right, but I hope it helps.

## Changelog

- **v1.1 revision (2026-12-20):** Corrected the logic of Diagram 3: at 85% of quota or above, the specialized roles (Claude, Muse, Gemini) keep running, and the 85% threshold only decides whether the primary assistant takes on general heavy work itself. Also updated the split for coding and GitHub (coding and changing a whole repo go to Claude Code first, with Gemini stepping in when Claude runs out of quota; uploading prepared files to GitHub and opening a PR is done directly with local git + gh). Updated the notes in sections 2, 3, and 4 to match. Also added the bilingual [Lessons from Trying to Save Tokens](lessons-learned.en.md) and linked it from section 4.
- **v1.1 (2026-12-20):** Updated the recent dispatch changes. "Check quota before heavy work" became a skill that triggers on its own; added the "PDF and image compositing goes to agy" skill; authorized the GitHub CLI (gh) to Gemini (agy). Added "4. Practical design considerations: why design it this way?" and Diagram 3, "Decision flow before heavy work." The existing text and Diagrams 1 and 2 are unchanged.
- **v1.0 (2026-12-18):** First public release. Covers the core idea, how the AI roles are split, the six token-saving habits, and the two diagrams (the division of work, and the six habits). Later revisions will be added above this entry.
