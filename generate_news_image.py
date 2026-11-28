#!/usr/bin/env python3
"""Render the 27 November 2026 world-news front page as a single image.

One-page newspaper: masthead, two lead stories, six region sections
(four stories each), an "also" strip and a footer. Deterministic output:
same input always renders the same bytes.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1500
MARGIN = 36
CW = W - 2 * MARGIN            # 952 content width
INK = (0, 0, 0)
PAPER = (255, 255, 255)
GREY = (90, 90, 90)
RED = (155, 28, 28)
RULE = (0, 0, 0)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
SERIF_B = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, max_w, max_lines):
    """Greedy word wrap to at most max_lines; truncate the last line with an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    # Only truncate when words were actually left unplaced.
    placed = sum(len(l.split()) for l in lines)
    if len(lines) == max_lines and placed < len(words):
        last = lines[-1]
        while last and fnt.getlength(last + " …") > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = (last + " …").strip()
    return lines


def draw_lines(dr, lines, x, y, fnt, fill, leading):
    for ln in lines:
        dr.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# Each story: (region, headline, summary). The first story of a region is
# its most important one; the two overall leads are flagged below.
STORIES = [
    # NORTH AMERICA
    ("NORTH AMERICA",
     "Thanksgiving storm knocks out power for 800,000",
     "A major storm battered the US East Coast on Thanksgiving, cutting power to more "
     "than 800,000 customers, grounding flights and forcing New York to postpone the "
     "Macy's parade."),
    ("NORTH AMERICA",
     "Hackers breach US Air Force cloud platform",
     "Hackers broke into the Air Force's flagship Cloud One computing platform, putting "
     "military data at risk. An unclassified CIA system was also breached in a second "
     "incident."),
    ("NORTH AMERICA",
     "Trump calls GDP figures \u2018fake\u2019",
     "President Trump called revised pre-election GDP figures \u2018fake\u2019 and demanded "
     "an investigation of his own Commerce Department, linking the update to "
     "Republican midterm losses."),
    ("NORTH AMERICA",
     "Stocks post best week since April",
     "US stocks rose in a shortened session: the S&P 500 gained 1.6% to 7,297 and the "
     "Nasdaq 2.3%, capping the best week since April 2025 as Black Friday spending "
     "held up."),
    # EUROPE
    ("EUROPE",
     "EU summit fails on \u20ac45bn Ukraine loan",
     "After 12 hours of talks, EU leaders left Brussels without a deal on the 2028\u201334 "
     "budget or a \u20ac45bn loan for Ukraine in 2027. Twenty-four of 27 states backed it; "
     "Czechia, Hungary and Slovakia held out."),
    ("EUROPE",
     "Russia passes record defence budget",
     "Russia approved a record $609bn defence budget, its largest since the Soviet era, "
     "with military spending possibly topping $1.3tn under a broader definition."),
    ("EUROPE",
     "Spain votes Sunday as housing crisis bites",
     "Spain heads to a snap election on Sunday after a campaign dominated by housing "
     "costs. PM Pedro S\u00e1nchez called the vote amid protests over rents."),
    ("EUROPE",
     "Italy bans burqas in schools",
     "Italy passed a law banning face coverings such as burqas and niqabs in schools "
     "and capping foreign pupils at 30% of first-year classes."),
    # MIDDLE EAST
    ("MIDDLE EAST",
     "Gulf on edge as tankers burn and drones strike",
     "Two oil tankers exploded after hitting mines in the Strait of Hormuz. Houthi "
     "drones hit Saudi Aramco's Ras Tanura terminal, and an Iranian-made drone killed "
     "two Italian technicians in Kuwait. Brent crude neared $98 a barrel."),
    ("MIDDLE EAST",
     "Israeli strikes kill 10 in Gaza",
     "Israeli strikes killed 10 Palestinians across Gaza, including senior Hamas "
     "official Khaled Abu Nada. The defence minister threatened to displace a million "
     "Gazans if Hamas does not disarm."),
    ("MIDDLE EAST",
     "Saudi and Houthi strikes escalate",
     "Saudi-led strikes hit Sanaa after Houthi attacks toward Riyadh. The Houthis "
     "accused Riyadh of 104 air and missile attacks on Yemen in a single day."),
    ("MIDDLE EAST",
     "Turkey completes Mecca defence pact",
     "President Erdogan formally approved Turkey's ratification of the Mecca Joint "
     "Defence Agreement with Pakistan and Saudi Arabia. The three states reviewed "
     "progress on collective defence."),
    # ASIA-PACIFIC
    ("ASIA-PACIFIC",
     "China protests to Japan over Diaoyu waters",
     "China lodged a protest after Japanese vessels entered waters around the Diaoyu "
     "Islands. Chinese coast guard ships have been near the Senkaku islands for a "
     "33rd straight day."),
    ("ASIA-PACIFIC",
     "Nvidia halts AI server shipments in SE Asia",
     "Nvidia told partners to stop shipping AI servers to Malaysia, Singapore, "
     "Thailand and Indonesia under a US export-licence rule in force since 19 "
     "November."),
    ("ASIA-PACIFIC",
     "New Zealand parliament deadlocked",
     "New Zealand's final election count left the ruling coalition one seat short of "
     "a majority, 65 of 130, forcing PM Christopher Luxon to seek a deal with the "
     "centrist Opportunity Party."),
    ("ASIA-PACIFIC",
     "China pledges market support; Nikkei jumps",
     "China's cabinet pledged stronger support for capital markets, lifting chip "
     "shares. Japan's Nikkei closed 2.1% higher at 58,711."),
    # AFRICA
    ("AFRICA",
     "Congo Ebola cases pass 12,000",
     "Congo's Ebola outbreak passed 12,000 confirmed cases with 5,904 deaths, as "
     "fighting in Ituri forced responders to pull out."),
    ("AFRICA",
     "DRC halts cobalt exports again",
     "DR Congo suspended all cobalt exports as prices slid, citing weak consumption, "
     "rising inventories and speculation."),
    ("AFRICA",
     "Ethiopia seeks 12% haircut to end default",
     "Ethiopia asked holders of its defaulted $1bn Eurobond to swap it for $880m of "
     "new notes due 2029, in a bid to end its default."),
    ("AFRICA",
     "UN names 16 hunger hotspots",
     "The United Nations identified 16 hunger hotspots where food insecurity is "
     "expected to worsen in the coming months."),
    # LATIN AMERICA
    ("LATIN AMERICA",
     "Venezuela weighs lifting opposition bans",
     "Venezuela is considering removing restrictions on opposition politicians, while "
     "negotiating bridge loans with the US Treasury and Qatar to clear $4.16bn in "
     "arrears."),
    ("LATIN AMERICA",
     "Argentina approves central bank overhaul",
     "Argentina's congress unanimously approved a central bank overhaul banning "
     "Treasury advances and primary-market debt purchases, narrowing its mission to "
     "preserving the currency's value."),
    ("LATIN AMERICA",
     "Puerto Rico rallies over power bills",
     "Thousands rallied in Puerto Rico against soaring electricity bills and rising "
     "living costs."),
    ("LATIN AMERICA",
     "All hostages freed in Colombia siege",
     "All hostages were freed after a 16-hour supermarket siege in Colombia. The WHO "
     "chief pledged health support on his first visit to Venezuela."),
]

# The two leads are the top story of the Middle East and of Europe.
LEADS = [STORIES[8], STORIES[4]]

ALSO = [
    "Norse Atlantic suspends all flights and moves to file for bankruptcy as Europe's airline shutdowns spread.",
    "Binance says withdrawal recovery is complete after a $6.3bn crypto heist.",
    "England seal the T20 series lead in Australia as Overton tears through the hosts in a rain-hit match.",
    "Senegal reinstated as Africa Cup of Nations winners over Morocco.",
]

REGIONS = ["NORTH AMERICA", "EUROPE", "MIDDLE EAST",
           "ASIA-PACIFIC", "AFRICA", "LATIN AMERICA"]


def region_stories(region):
    return [s for s in STORIES if s[0] == region]


def render():
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    y = 26
    title_f = font(SERIF_B, 56)
    title = "THE WORLD IN ONE PAGE"
    tw = title_f.getlength(title)
    dr.text(((W - tw) / 2, y), title, font=title_f, fill=INK)
    y += 72
    date_f = font(SANS, 19)
    dateline = "FRIDAY, 27 NOVEMBER 2026  ·  24 STORIES FROM SIX REGIONS"
    dw = date_f.getlength(dateline)
    dr.text(((W - dw) / 2, y), dateline, font=date_f, fill=GREY)
    y += 34
    dr.rectangle([MARGIN, y, W - MARGIN, y + 3], fill=RULE)
    y += 9
    dr.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=RULE)
    y += 12

    # ---- leads ---------------------------------------------------------
    lead_h = 240
    col_w = (CW - 20) // 2
    for i, (region, head, summ) in enumerate(LEADS):
        x = MARGIN + i * (col_w + 20)
        ly = y
        kick_f = font(SANS_B, 16)
        dr.text((x, ly), "LEAD  ·  " + region, font=kick_f, fill=RED)
        ly += 26
        head_f = font(SERIF_B, 30)
        lines = wrap(head, head_f, col_w, 3)
        ly = draw_lines(dr, lines, x, ly, head_f, INK, 36)
        ly += 6
        summ_f = font(SANS, 18)
        # Five summary lines fit when the headline took at most two.
        lines = wrap(summ, summ_f, col_w, 5 if len(lines) <= 2 else 4)
        draw_lines(dr, lines, x, ly, summ_f, INK, 23)
        # vertical divider between the two leads
        if i == 0:
            dr.rectangle([MARGIN + col_w + 10, y + 4,
                          MARGIN + col_w + 10, y + lead_h - 8], fill=(200, 200, 200))
    y += lead_h + 8
    dr.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=RULE)
    y += 14

    # ---- region grid: 3 columns x 2 rows -------------------------------
    grid_top = y
    block_w = (CW - 2 * 16) // 3          # 306
    block_h = 444
    row_gap = 14
    for idx, region in enumerate(REGIONS):
        r, c = divmod(idx, 3)
        x = MARGIN + c * (block_w + 16)
        by = grid_top + r * (block_h + row_gap)
        # header bar
        dr.rectangle([x, by, x + block_w, by + 30], fill=INK)
        hdr_f = font(SANS_B, 18)
        dr.text((x + 10, by + 5), region, font=hdr_f, fill=PAPER)
        sy = by + 40
        slot_h = (block_h - 40) // 4      # 101
        for j, (_, head, summ) in enumerate(region_stories(region)):
            syy = sy + j * slot_h
            hf = font(SERIF_B, 19)
            lines = wrap(head, hf, block_w, 2)
            head_n = len(lines)
            syy = draw_lines(dr, lines, x, syy, hf, INK, 23)
            syy += 3
            sf = font(SANS, 15)
            # A one-line headline leaves room for a third summary line.
            lines = wrap(summ, sf, block_w, 3 if head_n <= 1 else 2)
            draw_lines(dr, lines, x, syy, sf, INK, 19)
            if j < 3:
                dr.rectangle([x, sy + (j + 1) * slot_h - 9,
                              x + block_w, sy + (j + 1) * slot_h - 8],
                             fill=(220, 220, 220))
    y = grid_top + 2 * block_h + row_gap + 10

    # ---- also strip ----------------------------------------------------
    dr.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=RULE)
    y += 8
    also_f = font(SANS_B, 16)
    dr.text((MARGIN, y), "ALSO IN THE NEWS", font=also_f, fill=RED)
    y += 26
    cell_w = (CW - 20) // 2
    af = font(SANS, 14)
    for i, item in enumerate(ALSO):
        r, c = divmod(i, 2)
        ax = MARGIN + c * (cell_w + 20)
        ay = y + r * 36
        lines = wrap("\u2022  " + item, af, cell_w, 2)
        draw_lines(dr, lines, ax, ay, af, INK, 18)
    y += 74

    # ---- footer --------------------------------------------------------
    dr.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=RULE)
    y += 8
    foot_f = font(SANS, 14)
    foot = "Compiled from wire reports  ·  27 November 2026"
    fw = foot_f.getlength(foot)
    dr.text(((W - fw) / 2, y), foot, font=foot_f, fill=GREY)
    return img


def main():
    img = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print("wrote", out)
    print("size", img.size, "bytes", len(data))
    print("sha256", hashlib.sha256(data).hexdigest())
    if len(data) > 1024 * 1024:
        print("WARNING: entry.png exceeds the 1 MiB limit")
    else:
        print("under the 1 MiB limit: OK")


if __name__ == "__main__":
    main()
