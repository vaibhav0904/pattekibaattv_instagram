# How every message to the founder is written

Last updated: 24 Dec 2026 · how a proposal with no film or PR is answered (review 18) · 23 Dec 2026 · first version (founder: the messages were too short to understand or decide from) · owner: the founder

Every email or WhatsApp message to the founder follows this page: the scripts' fixed texts, and everything the agent writes (nightly update, weekly summary, change notices, replies, notes). The founder reads them on his phone, often days later, with nothing else open. A message he cannot act on from the message alone has failed.

## The five rules

1. **It stands alone.** Someone who has forgotten everything about the system can understand it without opening a file. Never point to a page instead of saying what it says.
2. **Plain words, short sentences.** No word from the system's insides (the list below). Write as if telling a friend over the phone.
3. **Every reel by its number, its title and when it was posted:** "S182 · *Salary aayi, gayi kahan?* (posted Mon 21 Dec, noon)". A number alone means nothing to him.
4. **Every number with what it is compared to, in words:** "4,599 views in 2 days, about 3 times what a normal reel of ours gets in a whole week (about 1,500)". Not "3x usual".
5. **It ends with what he must do,** in one of two ways:
   - **"Nothing for you to do. This is for your information."**, or
   - **"Your decision is needed"**: what the choices are, what each one leads to, what Claude recommends and why, the deadline, what happens if he does nothing, and exactly how to answer (below).

## The shape of a message

Each message that is not the nightly update or weekly summary has these four short parts, with these headings:

- **What happened**: one or two sentences.
- **Why it matters**: what it means for the page or for followers. If it does not matter much, say so.
- **What it is based on**: the numbers, in words, with their comparison.
- **What you need to do**: rule 5.

The subject line says the same as "what happened", in under 10 words, and starts with "Needs your decision:" when it does.

## How he answers

A yes or no is given only on his computer, never by replying to a message (a reply does nothing). Every message that needs a decision says, word for word:

> To answer: on your computer, open PowerShell in the Patte Ki Baat folder, run `python -I _tools/desk.py`, and type `<the exact line, for example YES PR1>`, then `DONE`. Replying to this email does nothing.

A proposal that names no film and no pull request (the viewer, the bio, a slot move that waits) cannot be answered there: "Tell Claude in the project chat yes or no, and which change you mean; Claude writes your answer down and makes it. Replying to this email does nothing."

## Words never used, and what to say instead

| Never | Say |
|---|---|
| the desk | the approval screen on your computer |
| outbox, outbox row, ledger, sent.csv, event | (nothing: these are the system's insides) |
| 48-hour read / early read | the check 2 days after posting |
| 7-day verdict | the check 7 days after posting |
| 28-day check | the check 4 weeks after posting |
| usual reel / 3x usual | a normal reel of ours (about N views in its first week) / about 3 times a normal reel |
| belief, P-07, backed, proven | a lesson we are testing ("short hooks hold more viewers"), and how sure we are, in words |
| make request, follow-up | a new reel on the same subject, because the first one did well |
| shelf, approved shelf | finished reels waiting to be posted / reels you have said yes to |
| slot | a posting time (noon or 6 PM on a date) |
| kind (money, ambition, now) | the subject group, named once with what it means: "money (his salary and savings)" |
| PR1, pull request | the full name of the change and what it does, then "(its number is PR1)" |
| skip rate | the share of people who swiped away in the first seconds |
| the old folder | the old reel system on your computer, which still posts by itself |
| a file path | what the page holds, in words; the path only at the very end, in brackets, if at all |

## Length

A short message is still complete: four parts of one or two sentences each is enough. The nightly update fits on one phone screen per part; the reel numbers come in their own morning email (`_tools/reel_report.py`).
