import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cardkit
from cardkit import *
ACC = "@springrock · 봄돌"
SRC = "출처: 국민건강보험공단 노인장기요양보험 「인정절차」\n(longtermcare.or.kr) · 기준일 2026-12-03"
NOTE = "일반 정보이며 전문가 상담을 대신하지 않아요."
OUT = "out_spring"; os.makedirs(OUT, exist_ok=True)
DT = {
    "V1_화이트":   (dict(bg="#FFFFFF", ink="#111827", sub="#6B7280", line="#E5E7EB", acc="#1D4ED8", soft="#EFF6FF", gray="#CBD5E1", top=None), 1.0),
    "V2_크림그린": (dict(bg="#FBF8F1", ink="#1F2937", sub="#78716C", line="#E7E5E4", acc="#15803D", soft="#ECFDF5", gray="#D6D3D1", top=None), 1.0),
    "V3_큰글씨":   (dict(bg="#FFFFFF", ink="#0F172A", sub="#475569", line="#E2E8F0", acc="#1D4ED8", soft="#EFF6FF", gray="#CBD5E1", top="band"), 1.18),
    "V4_신문":     (dict(bg="#F7F3EA", ink="#1C1917", sub="#78716C", line="#D6D3D1", acc="#0F766E", soft="#ECE7DC", gray="#A8A29E", top="rule"), 1.0),
}
STEPS = [("신청서 내기", "공단 지사 방문·우편·팩스·인터넷·앱"),
         ("방문조사", "공단 직원이 집으로 와서 몸·인지 상태 확인"),
         ("의사소견서 제출", "공단이 준 발급의뢰서를 들고 병원에"),
         ("인정점수 계산", "조사 결과 52개 항목으로 점수 산정"),
         ("등급판정위원회", "신청일부터 30일 이내 판정이 원칙"),
         ("인정서 받기", "등급·유효기간 확인 후 기관과 계약")]

def build(th):
    T, k = DT[th]
    s = lambda v: int(v * k)
    p = []
    def sv(c, n):
        f = f"{OUT}/{th}_{n:02d}.jpg"; c.save(f); p.append(f)
    # 1 표지
    c = Card(T, 1, 7, ACC)
    c.kicker("장기요양 · 2026년 12월 기준", 170)
    y = c.text((M, 260), "부모님 장기요양\n등급 신청,\n순서 6단계", s(100), width=W - 2 * M)
    c.text((M, y + 30), "신청서부터 인정서 받기까지", s(44), "sub", False)
    for i in range(6):
        x = M + i * 150
        c.d.ellipse([x, 1040, x + 104, 1144], fill=T["acc"] if i == 0 else T["soft"])
        c.d.text((x + 52, 1092), str(i + 1), font=font(48), fill="#FFFFFF" if i == 0 else T["acc"], anchor="mm")
    sv(c, 1)
    # 2 핵심
    c = Card(T, 2, 7, ACC)
    c.kicker("먼저 알아둘 것")
    y = c.text((M, 270), "신청하면 공단 직원이\n집으로 와요.\n판정은 30일 이내가 원칙.", s(68), width=W - 2 * M)
    c.d.rounded_rectangle([M, y + 50, W - M, y + 50 + s(330)], radius=24, fill=T["soft"])
    c.text((M + 40, y + 90), "이럴 땐 미리 전화로 물어보세요", s(38), "acc")
    c.text((M + 40, y + 90 + s(64)), "최근 6개월 안에 입원·수술·골절이 있었다면\n상태 예측이 어려워 심의가 보류되거나\n기각될 수 있어요.", s(34), "ink", False, spacing=1.45)
    sv(c, 2)
    # 3 누가
    c = Card(T, 3, 7, ACC)
    c.kicker("누가 신청할 수 있나")
    y = c.text((M, 260), "만 65세 이상이면 누구나", s(64), width=W - 2 * M)
    y = c.text((M, y + 10), "65세 미만은 치매·뇌혈관질환·파킨슨병 등\n노인성 질병이 있을 때", s(38), "sub", False, spacing=1.45)
    c.d.line([M, y + 40, W - M, y + 40], fill=T["line"], width=3)
    y = c.text((M, y + 90), "자녀가 대신 신청해도 돼요", s(56), width=W - 2 * M)
    c.text((M, y + 10), "대리인: 가족·친족·이해관계인, 사회복지전담공무원,\n치매안심센터장(치매인 경우), 시장·군수·구청장이\n지정한 사람", s(34), "sub", False, spacing=1.5)
    sv(c, 3)
    # 4 6단계
    c = Card(T, 4, 7, ACC)
    c.kicker("신청부터 인정서까지")
    y = 250
    rh = s(140)
    for i, (a, b) in enumerate(STEPS):
        c.d.ellipse([M, y, M + 76, y + 76], fill=T["acc"])
        c.d.text((M + 38, y + 38), str(i + 1), font=font(40), fill="#FFFFFF", anchor="mm")
        c.text((M + 110, y - 2), a, s(44))
        c.text((M + 110, y + s(56)), b, s(31), "sub", False)
        if i < 5:
            c.d.line([M + 38, y + 84, M + 38, y + rh - 8], fill=T["gray"], width=4)
        y += rh
    sv(c, 4)
    # 5 등급표
    c = Card(T, 5, 7, ACC)
    c.kicker("점수로 등급이 정해져요")
    rows = [("1등급", "95점 이상"), ("2등급", "75~95점 미만"), ("3등급", "60~75점 미만"), ("4등급", "51~60점 미만"),
            ("5등급", "45~51점 미만 + 치매"), ("인지지원등급", "45점 미만 + 치매")]
    y = 270
    for i, (g, v) in enumerate(rows):
        c.d.rounded_rectangle([M, y, W - M, y + s(118)], radius=20, fill=T["soft"] if i % 2 == 0 else T["bg"])
        c.text((M + 36, y + s(34)), g, s(42), "acc")
        c.text((W - M - 36, y + s(36)), v, s(38), "ink", False, anchor="ra")
        y += s(128)
    c.text((M, y + 30), "점수 = 방문조사 결과로 계산한 '도움이 필요한 정도'", s(30), "sub", False)
    sv(c, 5)
    # 6 체크리스트
    c = Card(T, 6, 7, ACC)
    c.kicker("캡처해두기 · 준비 체크리스트")
    items = ["장기요양인정신청서 (공단 홈페이지 서식자료실)", "신분증 (우편·팩스면 사본)",
             "대리 신청이면 대리인 신분증", "의사소견서: 발급의뢰서 받은 뒤 병원에서",
             "방문조사 날짜·장소 공단과 맞추기", "모르면 공단 1577-1000"]
    y = 260
    for it in items:
        c.d.rounded_rectangle([M, y, M + 56, y + 56], radius=10, outline=T["acc"], width=5)
        c.text((M + 84, y + 6), it, s(36), "ink", False)
        y += s(108)
    c.d.line([M, y + 10, W - M, y + 10], fill=T["line"], width=3)
    y = c.text((M, y + 40), SRC, 28, "sub", False, spacing=1.45)
    c.text((M, y + 6), NOTE, 28, "sub", False)
    sv(c, 6)
    # 7 행동
    c = Card(T, 7, 7, ACC)
    c.text((M, 400), "형제·자매랑 나눠서\n준비해 보세요", s(84), width=W - 2 * M)
    c.d.rounded_rectangle([M, 780, W - M, 920], radius=70, fill=T["acc"])
    c.d.text((W // 2, 850), "가족 단톡방에 보내기", font=font(s(50)), fill="#FFFFFF", anchor="mm")
    c.text((M, 1000), "월·수·금 밤 9시, 부모님 돌봄을 체크리스트 한 장으로", 34, "sub", False)
    sv(c, 7)
    return p

allp, labels = [], []
for th in DT:
    allp += build(th); labels.append(th)
sheet(allp, "시안비교_봄돌.jpg", 7, labels, thumb=300)
print("done")
