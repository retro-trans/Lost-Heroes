"""Check English names against the width of the list columns that show them.

Widths are VWF pixels at the font's 1x size, measured from game screenshots
(the text must end before the column's divider or the next field):
  * Force names (SkillName section 2): Force list, 152 (Font14)
  * sub-quest titles (QuestMess 0.1-0.51): Sub Quest board, 185 (Font14)
  * main quest titles (QuestMess 0.301-0.399): quest log, 228 (Font14)
  * idle action names (WaitActMess 0.1-0.4): Rebuild Status, 55 (Font10, the
    three-slot layout before the casino opens);
    the action list (Font14, 116) is wider
  * idle action status (WaitActMess section 2): character list, 116 (Font14)
Sub-quest descriptions (QuestMess 0.52-0.99) must also fit 3 lines of 330 px:
on the request board the 4th line is drawn over the reward line.

Usage:
    python tools/check_lists.py
"""
import glob
import json
import os

import check_en
import latin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def font_widths(name):
    w = json.load(open(os.path.join(ROOT, "work/output/font", name + ".tpc.widths.json")))["widths"]
    return {ch: w[f"0x{code:04X}"] for ch, code in latin.CODES.items() if f"0x{code:04X}" in w}


def rules():
    """(label, table, section, first entry, last entry, font, limit)"""
    return [
        ("Force list", "Table/Skill/SkillName.mbb", 2, 0, 9999, "Font14", 152),
        ("Sub Quest board", "Table/Quest/QuestMess.mbb", 0, 1, 51, "Font14", 185),
        ("quest log title", "Table/Quest/QuestMess.mbb", 0, 301, 399, "Font14", 228),
        ("Rebuild Status", "Table/WaitAct/WaitActMess.mbb", 0, 1, 4, "Font10", 55),
        ("action list", "Table/WaitAct/WaitActMess.mbb", 0, 0, 9999, "Font14", 116),
        ("character list", "Table/WaitAct/WaitActMess.mbb", 2, 0, 9999, "Font14", 116),
    ]


def main():
    fonts = {"Font14": font_widths("Font14"), "Font10": font_widths("Font10")}
    rows = {}
    for p in glob.glob(os.path.join(ROOT, "work/translation/en/*/*.en.json")):
        for r in json.load(open(p, encoding="utf-8"))["rows"]:
            if r.get("en"):
                rows[r["key"]] = r["en"]
    bad = 0
    for label, table, section, lo, hi, font, limit in rules():
        for key, en in sorted(rows.items()):
            t, _, rid = key.partition("#")
            if t != table or "." not in rid:
                continue
            s, e = (int(x) for x in rid.split("."))
            if s == section and lo <= e <= hi:
                w = check_en.text_width(en, fonts[font])
                if w > limit:
                    bad += 1
                    print(f"{label}: {key} {w} > {limit}: {en}")
    for key, en in sorted(rows.items()):
        t, _, rid = key.partition("#")
        if t == "Table/Quest/QuestMess.mbb" and rid.startswith("0.") and 52 <= int(rid[2:]) <= 99:
            n = len(check_en.wrap(en, fonts["Font14"], 330))
            if n > 3:
                bad += 1
                print(f"request board: {key} {n} lines > 3: {en}")
    print(f"list check: {bad} name(s) too wide or too long")


if __name__ == "__main__":
    main()
