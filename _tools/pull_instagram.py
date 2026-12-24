"""The daily Instagram pull: every reel's numbers and the account's followers, into data/pulls/<date>/.

Adapted from the old folder's common/tools/api/meta_analytics.py (Graph API v22.0). Read-only: it only
reads insights. It never posts, replies or changes anything.

Secrets come ONLY from environment variables, never from a file in this folder:
  IG_ACCESS_TOKEN   the Instagram Graph API token
  IG_USER_ID        the Instagram business account ID

Usage:
  python -I _tools/pull_instagram.py                    pull now (needs the two variables)
  python -I _tools/pull_instagram.py --replay <folder>  tests: copy a saved pull instead of calling Instagram
  python -I _tools/pull_instagram.py --root <sandbox>   write into a sandbox copy
  python -I _tools/pull_instagram.py --replay-error <json>  tests: Instagram answers with this API error

After a pull it adds the day's followers to data/followers_history.csv. A failed pull writes
data/pulls/FAILED-<date>.txt with the reason (never the token), so the nightly update can say so.
"""
import argparse
import csv
import datetime as dt
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request

GRAPH = "https://graph.facebook.com/v22.0"
EXPECTED_USERNAME = "pattekibaattv"
MEDIA_FIELDS = "id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count"
REEL_METRICS = ["views", "reach", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time",
                "reels_skip_rate", "likes", "comments", "shares", "saved", "reposts", "total_interactions"]
COLUMNS = ["ig_id", "type", "posted_ist", "weekday", "caption", "permalink"] + REEL_METRICS
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def get(path, params, token):
    q = dict(params, access_token=token)
    url = f"{GRAPH}/{path}?{urllib.parse.urlencode(q)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
        except ValueError:
            body = {}
        raise RuntimeError(api_error(body) or f"HTTP {e.code}") from None


def api_error(body):
    """The plain reason for an API error answer (cases R66, R67): an expired token says so, and how to renew it."""
    err = (body or {}).get("error") or {}
    if not err:
        return ""
    if err.get("code") == 190:
        return ("token expired or not valid (Instagram error 190: " + str(err.get("message", ""))[:120] +
                "). Renew it in the host's private settings")
    return f"Instagram error {err.get('code')}: {str(err.get('message', ''))[:160]}"


def check_columns(folder):
    """A saved pull must carry every metric column; a renamed one (for example "plays" for "views") fails the pull,
    and its file is kept for a look (case R67)."""
    with open(os.path.join(folder, "instagram_media.csv"), encoding="utf-8-sig", newline="") as f:
        head = next(csv.reader(f), [])
    missing = [c for c in ["ig_id", "posted_ist"] + REEL_METRICS if c not in head]
    if missing:
        extra = [c for c in head if c not in COLUMNS]
        raise RuntimeError("the API answer has no " + ", ".join(f'"{c}"' for c in missing) + " column" +
                           (f" (it has {', '.join(repr(c) for c in extra)}: a renamed metric?)" if extra else "") +
                           "; nothing is filled from it, and the file is kept for a look")


def scrub(msg, token):
    return str(msg).replace(token, "<token>") if token else str(msg)


def pull(root, now):
    token, user = os.environ.get("IG_ACCESS_TOKEN"), os.environ.get("IG_USER_ID")
    if not token or not user:
        raise RuntimeError("IG_ACCESS_TOKEN and IG_USER_ID must be set in the environment")
    try:
        acct = get(user, {"fields": "username,followers_count,media_count,biography"}, token)
        if acct.get("username") != EXPECTED_USERNAME:
            raise RuntimeError(f"token is for {acct.get('username')!r}, not {EXPECTED_USERNAME!r}")
        media, after = [], None
        while True:
            p = {"fields": MEDIA_FIELDS, "limit": 50}
            if after:
                p["after"] = after
            page = get(f"{user}/media", p, token)
            media += page.get("data", [])
            after = page.get("paging", {}).get("cursors", {}).get("after")
            if not after or not page.get("paging", {}).get("next"):
                break
        rows = []
        for m in media:
            if m.get("media_product_type") != "REELS":
                continue
            ins = {}
            try:
                data = get(f"{m['id']}/insights", {"metric": ",".join(REEL_METRICS)}, token).get("data", [])
                ins = {d["name"]: d.get("values", [{}])[0].get("value", d.get("total_value", {}).get("value", ""))
                       for d in data}
            except Exception as e:  # one reel's insights failing must not lose the rest
                ins = {"views": "", "_error": scrub(e, token)}
            t = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(IST)
            rows.append({"ig_id": m["id"], "type": "REEL", "posted_ist": t.strftime("%Y-%m-%d %H:%M"),
                         "weekday": t.strftime("%a"), "caption": (m.get("caption") or "").replace("\n", " ")[:200],
                         "permalink": m.get("permalink", ""), **{k: ins.get(k, "") for k in REEL_METRICS}})
    except Exception as e:
        raise RuntimeError(scrub(e, token))
    folder = os.path.join(root, "data", "pulls", now.strftime("%Y-%m-%d"))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "instagram_media.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    json.dump({"username": acct["username"], "followers": acct.get("followers_count"),
               "media": acct.get("media_count"), "bio": acct.get("biography", "")},
              open(os.path.join(folder, "account.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return folder


def replay(root, src, now):
    folder = os.path.join(root, "data", "pulls", now.strftime("%Y-%m-%d"))
    shutil.copytree(src, folder, dirs_exist_ok=True)
    return folder


def finish(root, folder, now, source):
    check_columns(folder)
    json.dump({"pulled_at": now.strftime("%Y-%m-%d %H:%M"), "source": source},
              open(os.path.join(folder, "pull.json"), "w", encoding="utf-8"), indent=1)
    acct = json.load(open(os.path.join(folder, "account.json"), encoding="utf-8"))
    hist = os.path.join(root, "data", "followers_history.csv")
    day = now.strftime("%Y-%m-%d")
    rows = list(csv.DictReader(open(hist, encoding="utf-8"))) if os.path.exists(hist) else []
    rows = [r for r in rows if r["date"] != day] + [{"date": day, "followers": acct["followers"]}]
    with open(hist, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "followers"], lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["date"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--replay", help="a saved pull folder to copy instead of calling Instagram (tests)")
    ap.add_argument("--now", help="pretend time, YYYY-MM-DD HH:MM (tests)")
    ap.add_argument("--replay-error", help="a saved API error answer (JSON) to stand for Instagram's reply (tests)")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(IST).replace(tzinfo=None)
    try:
        if a.replay_error:
            raise RuntimeError(api_error(json.load(open(a.replay_error, encoding="utf-8"))) or "API error")
        if a.replay:
            folder, source = replay(a.root, a.replay, now), "replay of " + os.path.basename(a.replay.rstrip("/\\"))
        else:
            folder, source = pull(a.root, now), "Instagram Graph API v22.0"
        finish(a.root, folder, now, source)
        print("pulled into", folder)
    except Exception as e:
        os.makedirs(os.path.join(a.root, "data", "pulls"), exist_ok=True)
        open(os.path.join(a.root, "data", "pulls", f"FAILED-{now:%Y-%m-%d}.txt"), "w", encoding="utf-8").write(
            f"{now:%Y-%m-%d %H:%M} pull failed: {e}\n")
        print("pull failed:", e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
