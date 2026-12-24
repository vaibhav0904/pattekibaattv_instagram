"""Give each made-up T reel a bank topic and its seven score lines (review 7, R7-13; case U-I3, story I3).

Run:  python -X utf8 -I tests/fixtures/_build/make_topic_lines.py
Writes tests/fixtures/topic_lines.csv: film, topic_id and the seven line scores (topics/RULES.md), adding up to the
reel's topic_score in reels_truth.csv. Trending reels and follow-ups (topic_score 0) have no bank topic. Planted:
  - line 4 (a named person) tracks follows: 5 for the reels at or above the median 7-day follows, 3 below;
  - line 6 (why now) does not: 5 or 3 by the film number's parity, whatever the follows (5 where a 32 or 33
    leaves no room for less);
  - line 1 (in his month) is 5 for all but the three lowest-scored reels, so its low side is "not enough yet".
The other four lines share what is left: they start at 5 and what is short comes off line 2 first. Always the same file. The sandbox gives each reel's ledger row its
topic_id and keeps the made topics in a "## Made" table of topics/BANK.md (tests/agent_sandbox.py).
"""
import csv
import os

FIX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
truth = [t for t in csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8"))
         if t["film"].startswith("T") and int(t["topic_score"] or 0) > 0]
follows = sorted(int(t["follows_7d_true"]) for t in truth if t["removed"] == "no")
median = follows[len(follows) // 2]
low_line1 = {t["film"] for t in sorted(truth, key=lambda t: (int(t["topic_score"]), t["film"]))[:3]}
out = []
for t in truth:
    n = int(t["film"][1:])
    l1 = 3 if t["film"] in low_line1 else 5
    l4 = 5 if int(t["follows_7d_true"]) >= median else 3
    l6 = 5 if n % 2 else 3
    if int(t["topic_score"]) - l1 - l4 - l6 > 20:
        l6 = 5  # a 32 or 33 leaves no room for a 3 on both lines 4 and 6
    rest = int(t["topic_score"]) - l1 - l4 - l6
    assert 4 <= rest <= 20, (t["film"], rest)
    four, short = [5, 5, 5, 5], 20 - rest  # lines 2, 3, 5, 7 start at 5; what is short comes off line 2 first
    for i in range(4):
        cut = min(short, 4)
        four[i] -= cut
        short -= cut
    l2, l3, l5, l7 = four
    out.append([t["film"], f"TB-{100 + n}", l1, l2, l3, l4, l5, l6, l7])
    assert sum([l1, l2, l3, l4, l5, l6, l7]) == int(t["topic_score"])
with open(os.path.join(FIX, "topic_lines.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["film", "topic_id", "line1", "line2", "line3", "line4", "line5", "line6", "line7"])
    w.writerows(out)
print(f"topic_lines.csv: {len(out)} reels; median 7-day follows {median}")
