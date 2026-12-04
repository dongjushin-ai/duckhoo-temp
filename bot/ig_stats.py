"""최근 게시물 반응 조회: 좋아요·댓글 + (권한이 있으면) 도달·조회·저장·공유. accounts/<계정>/stats.json 에 저장. 토큰 값은 출력하지 않음."""
import sys, json, os
from datetime import datetime, timezone, timedelta
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import ig_publish as P

env = P.load_env(); ig = P.IG(env)
out = {"at": datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="minutes"), "account": {}, "media": [], "insights_error": None}
try:
    out["account"] = ig.get(ig.uid, fields="username,followers_count,media_count")
except P.Fail as e:
    out["account"] = {"error": str(e)[:200]}
media = ig.get(f"{ig.uid}/media", fields="id,caption,timestamp,permalink,like_count,comments_count,media_type", limit=15).get("data", [])
for m in media:
    row = {k: m.get(k) for k in ("id", "timestamp", "permalink", "like_count", "comments_count", "media_type")}
    row["title"] = (m.get("caption") or "").split("\n")[0][:40]
    for metric in ("reach", "views", "saved", "shares", "total_interactions"):
        try:
            r = ig.get(f"{m['id']}/insights", metric=metric).get("data", [])
            if r: row[metric] = r[0].get("values", [{}])[0].get("value", r[0].get("total_value", {}).get("value"))
        except P.Fail as e:
            out["insights_error"] = out["insights_error"] or f"{metric}: {str(e)[:200]}"
    out["media"].append(row)
acct = env.get("ACCOUNT") or os.environ.get("ACCOUNT", "chart")
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "accounts", acct, "stats.json")
json.dump(out, open(path, "w"), ensure_ascii=False, indent=1)
a = out["account"]
print(f"팔로워 {a.get('followers_count')} · 게시물 {a.get('media_count')}")
for r in out["media"]:
    print(r["timestamp"][:16], r["title"], "| 좋아요", r.get("like_count"), "댓글", r.get("comments_count"),
          "도달", r.get("reach"), "조회", r.get("views"), "저장", r.get("saved"), "공유", r.get("shares"))
if out["insights_error"]: print("인사이트 오류:", out["insights_error"])
