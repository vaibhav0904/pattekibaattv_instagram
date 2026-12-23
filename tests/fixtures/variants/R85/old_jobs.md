# The old system's jobs (copied from agent/GOLIVE.md for the switch case)

| Job | Where it runs | When | What it does | Serves | Overlap with a new job | Recommendation |
|---|---|---|---|---|---|---|
| PKB daily numbers | Task Scheduler (Windows), `tools\api\daily_job.cmd` in the old folder | 09:15 daily | pulls the page's numbers into the old folder | Instagram | the host's 08:00 pull (`_tools/pull_instagram.py`): the page is pulled twice a day | off at the switch: then the morning has exactly one pull, the host's (Z2) |
| pkb-comment-replies | Claude scheduled task | 11:00 and 16:00 daily | replies to comments | Instagram, YouTube, Facebook | none: this system never replies (PRD N1; the tripwire X13 watches only this system's jobs) | off now for Instagram: replying without his yes breaks N1; one task serves all three, so turning it off also stops YouTube and Facebook replies, and the founder decides for those |
| pkb-comment-replies-night | Claude scheduled task | 21:30 daily | replies to comments | Instagram, YouTube, Facebook | none, as above | off now for Instagram, as above; the founder decides for YouTube and Facebook |
| pkb-instagram-read | Claude scheduled task | Mon and Thu 10:30 | reads the reels' insights in his browser | Instagram | the new hand reading (`agent/local/hand-reading.md`), Mon and Thu 10:30, in the same browser | off once the new Monday and Thursday reading has run once on its own; until then the two clash at 10:30 |
| pkb-monday-experiments | Claude scheduled task | Mon 11:45 | plans 14 reels for the week | Instagram, YouTube | the Monday review (`agent/jobs/weekly.md`) and the week page | off at the switch: the old system makes nothing, so its plan is never made; the founder decides for YouTube |
| pkb-instagram-monday-topics | Claude scheduled task | Mon 12:30 | picks the week's topics | Instagram, YouTube | the daily job's topic bank (`topics/BANK.md`) | off at the switch, as above; the founder decides for YouTube |
| pkb-studio-read | Claude scheduled task | Mon and Thu 10:00 | reads YouTube Studio | YouTube | none | kept on: YouTube only, nothing here replaces it; the founder decides |
| pkb-monthly-folder-sweep | Claude scheduled task | the 1st, 11:00 | tidies the old folder | the old folder | none (this system's cleanup never touches the old folder; `_tools/old_folder.py` reports its changes) | kept on while the old folder is kept; the founder decides |
| pkb-youtube-monday-topics | Claude scheduled task | Mondays | YouTube topics | YouTube | none | already off (paused) |
