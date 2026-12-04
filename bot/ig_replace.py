"""이미 올린 편 하나를 새 파일로 교체: 그 편의 인스타 게시물만 삭제하고 같은 편을 다시 올림.
사용: python3 bot/ig_replace.py <편 이름>   (워크플로 입력 post=replace:<편 이름>)
log.json 에 media_id 가 있는 편만 지움 — 다른 게시물은 건드리지 않음."""
import sys, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import ig_publish as P

name = sys.argv[1].strip()
env = P.load_env()
post = P.pick_post(P.find_posts(env), name)
name = post["name"]
log = P.load_log()
ent = log.get(name, {})
mid = ent.get("media_id")
if ent.get("state") != "published" or not mid:
    sys.exit(f"✗ {name}: 게시 기록(media_id)이 없어 교체하지 않아요. {ent}")
cards, caption = P.open_post(post)
probs = P.check_post(cards, caption)
if probs:
    sys.exit("✗ 새 파일 검사 실패, 삭제하지 않음: " + "; ".join(probs))
ig = P.IG(env)
print("삭제", mid, ent.get("permalink", ""), P.http("DELETE", ig._u(mid), params={"access_token": ig.token}, token=ig.token))
log.pop(name); P.save_log(log)
time.sleep(20)
P.publish_one(env, post, True)
print("새 기록:", P.load_log().get(name))
