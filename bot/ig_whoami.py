"""토큰 점검: 권한 목록과 이 토큰으로 닿는 페이지·인스타 계정(아이디·IG_USER_ID)을 보여줌. 토큰 값은 출력하지 않음."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import ig_publish as P

env = P.load_env()
env["IG_USER_ID"] = env.get("IG_USER_ID") or "-"
ig = P.IG(env)
for path, q in [("me", dict(fields="id,name")),
                ("me/permissions", {}),
                ("me/accounts", dict(fields="name,instagram_business_account{id,username,name}", limit=50))]:
    try:
        print(path, "→", ig.get(path, **q))
    except P.Fail as e:
        print(path, "실패:", e)
if ig.uid != "-":
    try: print("설정된 IG_USER_ID →", ig.get(ig.uid, fields="username,name,media_count"))
    except P.Fail as e: print("IG_USER_ID 확인 실패:", e)
