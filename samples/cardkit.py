"""두 계정 공용 카드 렌더러 (1080x1350). 그림(일러스트)은 넣지 않음 — 그림은 Gemini/Grok 담당."""
from PIL import Image, ImageDraw, ImageFont
F = "/mnt/project-files/channel/fonts/"
W, H = 1080, 1350
M = 96  # 좌우 여백

def font(size, bold=True):
    return ImageFont.truetype(F + ("Pretendard-Bold.otf" if bold else "Pretendard-Regular.otf"), size)

THEMES = {
    "V1_리포트": dict(bg="#FFFFFF", ink="#111827", sub="#6B7280", line="#E5E7EB", acc="#2563EB", soft="#DBEAFE", gray="#CBD5E1", top=None),
    "V2_다크":   dict(bg="#0B1220", ink="#F8FAFC", sub="#94A3B8", line="#1E293B", acc="#60A5FA", soft="#172554", gray="#334155", top=None),
    "V3_신문":   dict(bg="#F7F3EA", ink="#1C1917", sub="#78716C", line="#D6D3D1", acc="#1D4ED8", soft="#E7E5E4", gray="#A8A29E", top="rule"),
    "V4_빅넘버": dict(bg="#FFFFFF", ink="#0F172A", sub="#64748B", line="#E2E8F0", acc="#2563EB", soft="#EFF6FF", gray="#CBD5E1", top="band"),
}

class Card:
    def __init__(self, th, page, total, account):
        self.t = THEMES[th] if isinstance(th, str) else th
        self.im = Image.new("RGB", (W, H), self.t["bg"])
        self.d = ImageDraw.Draw(self.im)
        self.page, self.total, self.account = page, total, account
        if self.t["top"] == "band":
            self.d.rectangle([0, 0, W, 28], fill=self.t["acc"])
        if self.t["top"] == "rule":
            self.d.rectangle([M, 70, W - M, 78], fill=self.t["ink"])
            self.d.rectangle([M, 86, W - M, 88], fill=self.t["ink"])
        self.d.text((W - M, 110), f"{page}/{total}", font=font(30, False), fill=self.t["sub"], anchor="ra")
        self.d.text((M, H - 80), account, font=font(28), fill=self.t["sub"], anchor="ls")

    def text(self, xy, s, size, color="ink", bold=True, anchor="la", spacing=1.25, width=None):
        f = font(size, bold)
        lines = []
        for para in s.split("\n"):
            if width:
                cur = ""
                for ch in para:
                    if self.d.textlength(cur + ch, font=f) > width and cur:
                        # 단어 단위로 끊기
                        if " " in cur:
                            head, tail = cur.rsplit(" ", 1); lines.append(head); cur = tail + ch
                        else:
                            lines.append(cur); cur = ch
                    else:
                        cur += ch
                lines.append(cur)
            else:
                lines.append(para)
        x, y = xy
        for ln in lines:
            self.d.text((x, y), ln, font=f, fill=self.t.get(color, color), anchor=anchor)
            y += int(size * spacing)
        return y

    def kicker(self, s, y=150):
        self.d.text((M, y), s, font=font(34), fill=self.t["acc"])
        return y + 60

    def save(self, path):
        self.im.save(path, quality=95)

def line_chart(c, box, xs, ys, labels=None, hi=(), ymin=None, ymax=None, fmt="{:.2f}"):
    x0, y0, x1, y1 = box
    t = c.t
    ymin = min(ys) if ymin is None else ymin
    ymax = max(ys) if ymax is None else ymax
    def px(i): return x0 + (x1 - x0) * i / (len(xs) - 1)
    def py(v): return y1 - (y1 - y0) * (v - ymin) / (ymax - ymin)
    for g in range(5):
        gy = y0 + (y1 - y0) * g / 4
        c.d.line([x0, gy, x1, gy], fill=t["line"], width=2)
    pts = [(px(i), py(v)) for i, v in enumerate(ys)]
    c.d.line(pts, fill=t["gray"], width=8, joint="curve")
    # 강조 구간: hi 에 든 마지막 점들 사이를 강조색으로
    if hi:
        a = min(hi); b = max(hi)
        c.d.line(pts[a:b + 1], fill=t["acc"], width=10, joint="curve")
    for i, (x, y) in enumerate(pts):
        on = i in hi
        r = 13 if on else 8
        c.d.ellipse([x - r, y - r, x + r, y + r], fill=t["acc"] if on else t["gray"])
        if labels is None or i in labels:
            c.d.text((x, y - 28), fmt.format(ys[i]), font=font(32 if on else 26, on),
                     fill=t["acc"] if on else t["sub"], anchor="ms")
    for i, xv in enumerate(xs):
        if i in (0, len(xs) - 1) or i % 2 == 0:
            c.d.text((px(i), y1 + 46), str(xv), font=font(26, False), fill=t["sub"], anchor="ms")

def hbar_chart(c, box, items, hi=(), vmax=None, fmt="{:.2f}"):
    x0, y0, x1, y1 = box
    t = c.t
    vmax = vmax or max(v for _, v in items)
    n = len(items)
    rowh = (y1 - y0) / n
    lw = 170
    for i, (name, v) in enumerate(items):
        y = y0 + rowh * i + rowh * 0.2
        h = rowh * 0.55
        on = name in hi
        c.d.text((x0, y + h / 2), name, font=font(36, on), fill=t["ink"], anchor="lm")
        bw = (x1 - x0 - lw - 150) * v / vmax
        c.d.rounded_rectangle([x0 + lw, y, x0 + lw + bw, y + h], radius=10, fill=t["acc"] if on else t["gray"])
        c.d.text((x0 + lw + bw + 20, y + h / 2), fmt.format(v), font=font(36, True), fill=t["acc"] if on else t["ink"], anchor="lm")

def sheet(paths, out, cols, labels=None, thumb=360):
    rows = (len(paths) + cols - 1) // cols
    th = int(thumb * 1350 / 1080)
    pad, lab = 16, 44 if labels else 0
    S = Image.new("RGB", (cols * (thumb + pad) + pad, rows * (th + pad + lab) + pad), "#E5E7EB")
    d = ImageDraw.Draw(S)
    for i, p in enumerate(paths):
        r, cc = divmod(i, cols)
        x, y = pad + cc * (thumb + pad), pad + r * (th + pad + lab)
        if labels and cc == 0:
            d.text((x, y + 4), labels[r], font=font(30), fill="#111827")
        S.paste(Image.open(p).resize((thumb, th)), (x, y + lab))
    S.save(out, quality=90)
