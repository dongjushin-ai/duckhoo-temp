import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardkit import *
ACC = "@chart.korea · 차트로 보는 한국"
YRS = list(range(2015, 2026))
TFR = [1.24, 1.17, 1.05, 0.98, 0.92, 0.84, 0.81, 0.78, 0.72, 0.75, 0.80]
SRC = "출처: 국가데이터처 「2025년 출생 통계」(2026-08-26),\ne-나라지표 「합계출산율」 · 기준일 2026-12-03"
OUT = "out_chart"; os.makedirs(OUT, exist_ok=True)

def build(th):
    p = []
    def sv(c, n):
        f = f"{OUT}/{th}_{n:02d}.jpg"; c.save(f); p.append(f)
    T = THEMES[th]
    # 1 표지
    c = Card(th, 1, 7, ACC)
    if th == "V4_빅넘버":
        c.kicker("인구 · 2025년 확정치", 170)
        c.d.text((M - 8, 300), "0.80", font=font(330), fill=T["acc"])
        c.text((M, 680), "합계출산율,\n2년 연속 올랐다", 92, width=W - 2 * M)
        c.text((M, 950), "바닥이었던 2023년 0.72명에서 반등", 40, "sub", False)
    else:
        c.kicker("인구 · 2025년 확정치", 170)
        y = c.text((M, 250), "출산율 0.72 → 0.80\n2년 연속 올랐다", 96, width=W - 2 * M)
        c.text((M, y + 30), "그래도 10년 전의 65% 수준", 44, "sub", False)
        line_chart(c, (M + 20, 780, W - M - 20, 1120), YRS, TFR, labels=[0, 8, 10], hi=(8, 9, 10), ymin=0.6, ymax=1.3)
    sv(c, 1)
    # 2 핵심
    c = Card(th, 2, 7, ACC)
    c.kicker("한 줄 결론")
    y = c.text((M, 280), "2025년 합계출산율은\n0.80명이에요.", 80, width=W - 2 * M)
    y = c.text((M, y + 40), "2023년 0.72명으로 바닥을 찍은 뒤 2024년 0.75명, 2025년 0.80명으로 2년 연속 올랐어요. 다만 2015년(1.24명)과 비교하면 아직 65% 수준이에요.", 44, "sub", False, width=W - 2 * M, spacing=1.5)
    c.d.rounded_rectangle([M, 1000, W - M, 1160], radius=24, fill=T["soft"])
    c.text((M + 40, 1050), "합계출산율 = 여성 1명이 평생 낳을 것으로\n예상되는 평균 아이 수", 36, "ink", False)
    sv(c, 2)
    # 3 추이
    c = Card(th, 3, 7, ACC)
    c.kicker("2015~2025 합계출산율 (명)")
    c.text((M, 230), "8년 내리 떨어지다\n2024년부터 반등", 72, width=W - 2 * M)
    line_chart(c, (M + 20, 560, W - M - 20, 1100), YRS, TFR, hi=(8, 9, 10), ymin=0.6, ymax=1.3)
    sv(c, 3)
    # 4 지역
    c = Card(th, 4, 7, ACC)
    c.kicker("2025년 시도별 합계출산율 (명)")
    c.text((M, 230), "전남은 1명 넘고\n서울은 0.63명", 72, width=W - 2 * M)
    hbar_chart(c, (M, 560, W - M, 1100), [("전남", 1.09), ("세종", 1.06), ("전국", 0.80), ("부산", 0.74), ("서울", 0.63)], hi=("전국",), vmax=1.2)
    c.text((M, 1130), "가장 높은 2곳과 낮은 2곳만 표시", 30, "sub", False)
    sv(c, 4)
    # 5 숫자 2개
    c = Card(th, 5, 7, ACC)
    c.kicker("같이 보면 좋은 숫자")
    for i, (big, lab, note) in enumerate([("25만 4,300명", "2025년 출생아 수", "전년보다 1만 6천 명(6.7%) 늘었어요"),
                                         ("33.8세", "엄마의 평균 출산 연령", "전년보다 0.2세 올랐어요")]):
        y0 = 300 + i * 400
        c.d.rounded_rectangle([M, y0, W - M, y0 + 340], radius=28, fill=T["soft"])
        c.text((M + 48, y0 + 50), lab, 38, "sub", False)
        c.text((M + 48, y0 + 115), big, 100, "acc")
        c.text((M + 48, y0 + 250), note, 36, "ink", False)
    sv(c, 5)
    # 6 캡처용 요약
    c = Card(th, 6, 7, ACC)
    c.kicker("캡처해두기 · 한 장 요약")
    rows = [("2025년 합계출산율", "0.80명"), ("바닥 (2023년)", "0.72명"), ("10년 전 (2015년)", "1.24명"),
            ("2025년 출생아 수", "25만 4,300명"), ("가장 높은 곳 / 낮은 곳", "전남 1.09 / 서울 0.63")]
    y = 280
    for k, v in rows:
        c.d.line([M, y, W - M, y], fill=T["line"], width=3)
        c.text((M, y + 40), k, 40, "sub", False)
        c.text((W - M, y + 36), v, 46, "ink", anchor="ra")
        y += 140
    c.d.line([M, y, W - M, y], fill=T["line"], width=3)
    c.text((M, y + 50), SRC, 28, "sub", False, spacing=1.45)
    sv(c, 6)
    # 7 행동
    c = Card(th, 7, 7, ACC)
    c.text((M, 420), "뉴스에 출산율 나오면\n이 장 꺼내 보세요", 80, width=W - 2 * M)
    c.d.rounded_rectangle([M, 760, W - M, 900], radius=70, fill=T["acc"])
    c.d.text((W // 2, 830), "저장해두기", font=font(52), fill="#FFFFFF" if th != "V2_다크" else "#0B1220", anchor="mm")
    c.text((M, 980), "평일 12시, 공공 통계를 차트 한 장으로", 36, "sub", False)
    sv(c, 7)
    return p

allp, labels = [], []
for th in THEMES:
    allp += build(th); labels.append(th)
sheet(allp, "시안비교_차트코리아.jpg", 7, labels, thumb=300)
print("done")
