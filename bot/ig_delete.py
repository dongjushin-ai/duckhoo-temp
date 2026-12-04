"""계정 리셋용: 인스타 게시물 전체 목록 보기(list) / 전부 삭제(delete).
사용: python3 bot/ig_delete.py list|delete  (사용자 승인 2026-12-03)"""
import sys, json, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import ig_publish as P

mode = (sys.argv[1] if len(sys.argv) > 1 else "list").strip()
env = P.load_env()
ig = P.IG(env)
items, after = [], None
while True:
    q = dict(fields="id,media_type,timestamp,permalink,caption", limit=100)
    if after: q["after"] = after
    r = ig.get(f"{ig.uid}/media", **q)
    items += r.get("data", [])
    after = r.get("paging", {}).get("cursors", {}).get("after")
    if not r.get("paging", {}).get("next"): break
print(f"게시물 {len(items)}개")
rows = []
for m in items:
    cap = (m.get("caption") or "").split("\n")[0][:40]
    line = f"{m['timestamp'][:16]} {m['media_type']} {m['id']} {m.get('permalink','')} {cap}"
    print(line); rows.append(line)
ok = fail = 0
if mode == "delete":
    for m in items:
        try:
            r = P.http("DELETE", ig._u(m["id"]), params={"access_token": ig.token}, token=ig.token)
            print("삭제", m["id"], r); ok += 1
        except P.Fail as e:
            print("실패", m["id"], e); fail += 1
        time.sleep(1)
    print(f"삭제 {ok} / 실패 {fail}")
    left = ig.get(f"{ig.uid}/media", fields="id", limit=100).get("data", [])
    print(f"남은 게시물 {len(left)}개")
