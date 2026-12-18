#!/usr/bin/env python3
"""Goodnotes 6 向けのハイパーリンク付きデジタルプランナー PDF を生成する。"""
import argparse
import calendar
import datetime as dt
import sys

from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

SIZES = {
    "ipad-landscape": (1024, 768),
    "ipad-portrait": (768, 1024),
    "a4": (595.27, 841.89),
    "a4-landscape": (841.89, 595.27),
    "a5": (419.53, 595.27),
}

INK = HexColor("#333333")
MUTED = HexColor("#888888")
FAINT = HexColor("#C8C8C8")
LINE = HexColor("#D9D9D9")
TAB_BG = HexColor("#EEF2F8")

LABELS = {
    "ja": {
        "weekdays": ["月", "火", "水", "木", "金", "土", "日"],
        "months": [f"{m}月" for m in range(1, 13)],
        "year_tab": "年", "notes_tab": "メモ",
        "year_title": "{y}年", "month_title": "{y}年 {m}月",
        "week_title": "第{n}週  {s.month}/{s.day} – {e.month}/{e.day}",
        "day_title": "{d.year}年{d.month}月{d.day}日 ({wd})",
        "schedule": "スケジュール", "notes": "メモ", "week": "週",
        "weekly": "ウィークリー", "daily": "デイリー", "open": "開く →",
    },
    "en": {
        "weekdays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "months": list(calendar.month_abbr)[1:],
        "year_tab": "Y", "notes_tab": "N",
        "year_title": "{y}", "month_title": "{name} {y}",
        "week_title": "Week {n}  {s.month}/{s.day} – {e.month}/{e.day}",
        "day_title": "{wd}, {name} {d.day}, {d.year}",
        "schedule": "Schedule", "notes": "Notes", "week": "Week",
        "weekly": "Weekly", "daily": "Daily", "open": "Open →",
    },
}


def key_month(m): return f"m{m:02d}"
def key_week(d): return f"w{d.isoformat()}"
def key_day(d): return f"d{d.isoformat()}"
def key_notes(i): return f"n{i}"


def week_start(d, first):
    return d - dt.timedelta(days=(d.weekday() - first) % 7)


class Planner:
    def __init__(self, a):
        self.a = a
        self.y = a.year
        self.W, self.H = SIZES[a.size]
        self.L = LABELS[a.lang]
        self.first = 6 if a.week_start == "sun" else 0
        self.order = [(self.first + i) % 7 for i in range(7)]
        self.cal = calendar.Calendar(self.first)
        self.accent = HexColor(a.accent)
        self.font = self._register_font(a.font, a.lang)

        start = week_start(dt.date(self.y, 1, 1), self.first)
        self.weeks = []
        while start <= dt.date(self.y, 12, 31):
            self.weeks.append(start)
            start += dt.timedelta(days=7)
        self.week_set = set(self.weeks)

        self.M, self.TAB = 24, 44
        self.x0, self.x1 = self.M, self.W - self.TAB - self.M
        self.top, self.bottom = self.H - self.M, self.M

        self.c = canvas.Canvas(a.output, pagesize=(self.W, self.H))
        self.c.setTitle(f"{self.y} Planner")
        self.c.setCreator("goodnotes6-planner-template")

    @staticmethod
    def _register_font(path, lang):
        if path:
            pdfmetrics.registerFont(TTFont("PlannerFont", path))
            return "PlannerFont"
        if lang == "ja":
            print("info: 日本語は非埋め込みフォントで出力します（表示は閲覧側のフォントに依存）。",
                  file=sys.stderr)
            pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
            return "HeiseiKakuGo-W5"
        return "Helvetica"

    # ---- primitives ----
    def link(self, key, x, y, w, h):
        self.c.linkAbsolute("", key, Rect=(x, y, x + w, y + h), thickness=0)

    def text(self, s, x, y, size, color=INK, center=False):
        self.c.setFont(self.font, size)
        self.c.setFillColor(color)
        (self.c.drawCentredString if center else self.c.drawString)(x, y, s)

    def ruled(self, xa, ytop, xb, ybot, step):
        self.c.setStrokeColor(LINE)
        self.c.setLineWidth(0.5)
        y = ytop
        while y > ybot:
            self.c.line(xa, y, xb, y)
            y -= step

    def start_page(self, key, tab, outlines):
        self.c.bookmarkPage(key, fit="Fit")
        for title, level, closed in outlines:
            self.c.addOutlineEntry(title, key, level=level, closed=closed)
        self.draw_tabs(tab)

    def draw_tabs(self, active):
        items = [("year", self.L["year_tab"])]
        items += [(key_month(m), str(m)) for m in range(1, 13)]
        items += [(key_notes(1), self.L["notes_tab"])]
        x = self.W - self.TAB
        h = (self.H - 2 * self.M) / len(items)
        for i, (k, label) in enumerate(items):
            y = self.H - self.M - (i + 1) * h
            on = k == active
            self.c.setFillColor(self.accent if on else TAB_BG)
            self.c.roundRect(x + 4, y + 2, self.TAB - 8, h - 4, 6, stroke=0, fill=1)
            self.text(label, x + self.TAB / 2, y + h / 2 - 4, 11, white if on else INK, center=True)
            self.link(k, x, y, self.TAB, h)

    def title(self, s, nav=()):
        self.text(s, self.x0, self.top - 22, 22)
        x = self.x1
        for label, key in reversed(nav):
            w = pdfmetrics.stringWidth(label, self.font, 11) + 20
            x -= w + 6
            self.c.setStrokeColor(self.accent)
            self.c.setLineWidth(1)
            self.c.roundRect(x, self.top - 24, w, 22, 5, stroke=1, fill=0)
            self.text(label, x + w / 2, self.top - 17, 11, self.accent, center=True)
            self.link(key, x, self.top - 24, w, 22)
        self.c.setStrokeColor(LINE)
        self.c.line(self.x0, self.top - 32, self.x1, self.top - 32)
        return self.top - 44

    def link_day(self, d, x, y, w, h):
        if d.year != self.y:
            return
        key = key_day(d) if self.a.daily else key_week(week_start(d, self.first))
        self.link(key, x, y, w, h)

    # ---- pages ----
    def cover(self):
        self.start_page("cover", None, [("Cover", 0, None)])
        cx = (self.x0 + self.x1) / 2
        self.text(str(self.y), cx, self.H / 2 + 10, 72, self.accent, center=True)
        self.text("PLANNER", cx, self.H / 2 - 30, 20, MUTED, center=True)
        bw = 140
        self.c.setFillColor(self.accent)
        self.c.roundRect(cx - bw / 2, self.H / 2 - 90, bw, 36, 8, stroke=0, fill=1)
        self.text(self.L["open"], cx, self.H / 2 - 77, 14, white, center=True)
        self.link("year", cx - bw / 2, self.H / 2 - 90, bw, 36)
        self.c.showPage()

    def year_page(self):
        self.start_page("year", "year", [(self.L["year_title"].format(y=self.y), 0, None)])
        ytop = self.title(self.L["year_title"].format(y=self.y))
        cols, rows = (4, 3) if self.W > self.H else (3, 4)
        gw, gh = (self.x1 - self.x0) / cols, (ytop - self.bottom) / rows
        for m in range(1, 13):
            i = m - 1
            self.mini_month(m, self.x0 + (i % cols) * gw + 6, ytop - (i // cols) * gh, gw - 12, gh - 8)
        self.c.showPage()

    def mini_month(self, m, x, top, w, h):
        self.text(self.L["months"][m - 1], x, top - 14, 13, self.accent)
        self.link(key_month(m), x, top - 18, w, 18)
        cw, rh = w / 7, (h - 36) / 6
        for j, wd in enumerate(self.order):
            self.text(self.L["weekdays"][wd][:2], x + cw * j + cw / 2, top - 30, 8, MUTED, center=True)
        for r, week in enumerate(self.cal.monthdatescalendar(self.y, m)):
            for j, d in enumerate(week):
                if d.month != m:
                    continue
                cx, cy = x + cw * j, top - 36 - (r + 1) * rh
                self.text(str(d.day), cx + cw / 2, cy + rh / 2 - 3, 9, center=True)
                self.link_day(d, cx, cy, cw, rh)

    def month_page(self, m):
        key = key_month(m)
        name = self.L["months"][m - 1]
        self.start_page(key, key, [(name, 0, None)])
        ytop = self.title(self.L["month_title"].format(y=self.y, m=m, name=name),
                          [(self.L["year_tab"], "year")])
        weeks = self.cal.monthdatescalendar(self.y, m)
        wcol = 28
        x = self.x0 + wcol
        cw = (self.x1 - x) / 7
        for j, wd in enumerate(self.order):
            self.text(self.L["weekdays"][wd], x + cw * j + cw / 2, ytop - 14, 11, MUTED, center=True)
        gtop = ytop - 20
        rh = (gtop - self.bottom) / len(weeks)
        self.c.setLineWidth(0.5)
        for r, week in enumerate(weeks):
            ry = gtop - (r + 1) * rh
            if week[0] in self.week_set:
                self.c.setFillColor(TAB_BG)
                self.c.roundRect(self.x0, ry + 4, wcol - 6, rh - 8, 4, stroke=0, fill=1)
                self.text("W", self.x0 + (wcol - 6) / 2, ry + rh / 2 - 3, 9, self.accent, center=True)
                self.link(key_week(week[0]), self.x0, ry + 4, wcol - 6, rh - 8)
            for j, d in enumerate(week):
                cx = x + cw * j
                self.c.setStrokeColor(LINE)
                self.c.rect(cx, ry, cw, rh, stroke=1, fill=0)
                self.text(str(d.day), cx + 5, ry + rh - 14, 11, INK if d.month == m else FAINT)
                if d.month == m:
                    self.link_day(d, cx, ry, cw, rh)
        self.c.showPage()

    def week_page(self, ws, idx):
        days = [ws + dt.timedelta(days=i) for i in range(7)]
        mid = days[3]
        tab_m = mid.month if mid.year == self.y else (1 if mid.year < self.y else 12)
        outlines = [(self.L["weekly"], 0, True)] if idx == 0 else []
        outlines.append((f"W{idx + 1}  {ws.month}/{ws.day}", 1, None))
        self.start_page(key_week(ws), key_month(tab_m), outlines)
        months = sorted({d.month for d in days if d.year == self.y})
        ytop = self.title(self.L["week_title"].format(n=idx + 1, s=days[0], e=days[6]),
                          [(self.L["months"][mm - 1], key_month(mm)) for mm in months])
        cols, rows = (4, 2) if self.W > self.H else (2, 4)
        bw, bh = (self.x1 - self.x0) / cols, (ytop - self.bottom) / rows
        for i in range(8):
            bx = self.x0 + (i % cols) * bw
            by = ytop - (i // cols + 1) * bh
            self.c.setStrokeColor(LINE)
            self.c.setLineWidth(0.8)
            self.c.roundRect(bx + 3, by + 3, bw - 6, bh - 6, 6, stroke=1, fill=0)
            if i < 7:
                d = days[i]
                label = f"{d.month}/{d.day} {self.L['weekdays'][d.weekday()]}"
                self.text(label, bx + 12, by + bh - 22, 12, INK if d.year == self.y else FAINT)
                if self.a.daily and d.year == self.y:
                    self.link(key_day(d), bx + 3, by + bh - 30, bw - 6, 27)
            else:
                self.text(self.L["notes"], bx + 12, by + bh - 22, 12, MUTED)
            self.ruled(bx + 12, by + bh - 36, bx + bw - 12, by + 10, 22)
        self.c.showPage()

    def day_page(self, d):
        name = self.L["months"][d.month - 1]
        outlines = []
        if d.month == 1 and d.day == 1:
            outlines.append((self.L["daily"], 0, True))
        if d.day == 1:
            outlines.append((name, 1, True))
        outlines.append((f"{d.month}/{d.day}", 2, None))
        self.start_page(key_day(d), key_month(d.month), outlines)
        wd = self.L["weekdays"][d.weekday()]
        ytop = self.title(self.L["day_title"].format(d=d, wd=wd, name=name),
                          [(name, key_month(d.month)),
                           (self.L["week"], key_week(week_start(d, self.first)))])
        mid = self.x0 + (self.x1 - self.x0) * 0.45

        self.text(self.L["schedule"], self.x0, ytop - 14, 12, self.accent)
        hours = range(6, 24)
        top = ytop - 26
        step = (top - self.bottom) / len(hours)
        self.c.setLineWidth(0.5)
        for i, h in enumerate(hours):
            yy = top - i * step
            self.c.setStrokeColor(LINE)
            self.c.line(self.x0, yy, mid - 12, yy)
            self.text(f"{h:02d}", self.x0, yy - 12, 9, MUTED)

        right = mid + 12
        self.text("TODO", right, ytop - 14, 12, self.accent)
        ty = ytop - 26
        for i in range(8):
            yy = ty - (i + 1) * 24
            self.c.setStrokeColor(MUTED)
            self.c.rect(right, yy + 4, 11, 11, stroke=1, fill=0)
            self.c.setStrokeColor(LINE)
            self.c.line(right + 18, yy, self.x1, yy)
        ntop = ty - 8 * 24 - 28
        self.text(self.L["notes"], right, ntop, 12, self.accent)
        self.ruled(right, ntop - 14, self.x1, self.bottom, 24)
        self.c.showPage()

    def notes_page(self, i):
        outlines = [(self.L["notes"], 0, True)] if i == 1 else []
        outlines.append((f"{self.L['notes']} {i}", 1, None))
        self.start_page(key_notes(i), key_notes(1), outlines)
        ytop = self.title(f"{self.L['notes']} {i}")
        self.ruled(self.x0, ytop - 10, self.x1, self.bottom, 26)
        self.c.showPage()

    def build(self):
        self.cover()
        self.year_page()
        for m in range(1, 13):
            self.month_page(m)
        for i, ws in enumerate(self.weeks):
            self.week_page(ws, i)
        if self.a.daily:
            d = dt.date(self.y, 1, 1)
            while d.year == self.y:
                self.day_page(d)
                d += dt.timedelta(days=1)
        for i in range(1, self.a.notes + 1):
            self.notes_page(i)
        self.c.showOutline()
        self.c.save()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--year", type=int, default=dt.date.today().year)
    p.add_argument("--size", choices=SIZES, default="ipad-landscape")
    p.add_argument("--week-start", choices=["mon", "sun"], default="mon")
    p.add_argument("--lang", choices=LABELS, default="ja")
    p.add_argument("--no-daily", dest="daily", action="store_false", help="デイリーページを生成しない")
    p.add_argument("--notes", type=int, default=10, help="メモページ数 (1以上)")
    p.add_argument("--font", help="埋め込む TrueType フォント (.ttf) のパス")
    p.add_argument("--accent", default="#5B7DB1", help="アクセントカラー (#RRGGBB)")
    p.add_argument("-o", "--output")
    a = p.parse_args()
    if a.notes < 1:
        p.error("--notes は 1 以上を指定してください")
    a.output = a.output or f"planner-{a.year}.pdf"
    Planner(a).build()
    print(a.output)


if __name__ == "__main__":
    main()
