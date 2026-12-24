# How a belief's status moves

Last updated: 22 Dec 2026 · under 500 views counts against a views belief (founder, 22 Dec)

Changed only by a pull request approved by the founder at the desk (`agent/SYNC.md`).

## The rules

- **A reel counts** for or against a belief only if the belief is in its `tests_beliefs` tag (written at making), by the belief's own test in `PLAYBOOK.md`, once the numbers that test needs exist (a follows test waits for the first reading 7 days or more after posting).
- **Under 500 views at day 7** (founder, 22 Dec 2026): for a belief judged on views, the reel counts as against; for a belief judged on follows, skip, saves, shares or the graph, it is listed but does not count (with so few viewers those numbers are noise).
- **"Its last 4 counted reels"** means all of them when it has fewer than 4.
- **Up one step** (guess → backed → proven):
  - guess → backed: 3 of its last 4 counted reels are for it;
  - backed → proven: 6 counted reels for it in all, and at most 1 against among its last 6.
- **Down one step** (proven → backed → guess → dropped): 2 or more of its last 4 counted reels are against it.
- **A dropped belief reopens as a guess** only when 3 of its last 4 counted reels are for it.
- **So one reel never moves a belief two steps,** and one hit alone never moves it at all.
- **Outside findings start as a guess** and move only on our own reels (`topics/RULES.md`, inside and outside).
- Every status move sends a change notice.
