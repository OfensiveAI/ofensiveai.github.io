#!/usr/bin/env python3
"""Builds Bible Verse data: one JSON per book with every translation side by side.
Source: github.com/scrollmapper/bible_databases (formats/json). Public-domain texts only."""
import json, os, re, sys
SRC = sys.argv[1]; OUT = sys.argv[2]
VERSIONS = [  # id, abbreviation shown, full name, language, note
 ("KJV","KJV","King James Version","en","1769, public domain"),
 ("BSB","BSB","Berean Standard Bible","en","Public domain (2023)"),
 ("NHEB","NHEB","New Heart English Bible","en","Public domain"),
 ("ASV","ASV","American Standard Version","en","1901, public domain"),
 ("AKJV","AKJV","American King James Version","en","Public domain"),
 ("ACV","ACV","A Conservative Version","en","Public domain"),
 ("OEB","OEB","Open English Bible","en","Public domain (CC0)"),
 ("BBE","BBE","Bible in Basic English","en","1965, public domain in the US"),
 ("YLT","YLT","Young's Literal Translation","en","1898, public domain"),
 ("Darby","DBY","Darby Translation","en","1889, public domain"),
 ("Webster","WBT","Webster Bible","en","1833, public domain"),
 ("DRC","DRA","Douay-Rheims (Challoner)","en","1752, public domain"),
 ("Geneva1599","GNV","Geneva Bible","en","1599, public domain"),
 ("SpaRV","RVA","Reina-Valera 1909","es","Public domain"),
]
BOOKS = ["Genesis","Exodus","Leviticus","Numbers","Deuteronomy","Joshua","Judges","Ruth","1 Samuel","2 Samuel","1 Kings","2 Kings","1 Chronicles","2 Chronicles","Ezra","Nehemiah","Esther","Job","Psalms","Proverbs","Ecclesiastes","Song of Songs","Isaiah","Jeremiah","Lamentations","Ezekiel","Daniel","Hosea","Joel","Amos","Obadiah","Jonah","Micah","Nahum","Habakkuk","Zephaniah","Haggai","Zechariah","Malachi","Matthew","Mark","Luke","John","Acts","Romans","1 Corinthians","2 Corinthians","Galatians","Ephesians","Philippians","Colossians","1 Thessalonians","2 Thessalonians","1 Timothy","2 Timothy","Titus","Philemon","Hebrews","James","1 Peter","2 Peter","1 John","2 John","3 John","Jude","Revelation"]
def clean(t):
    t = re.sub(r"\s+", " ", t or "").strip()
    return t.replace("¶","").strip()
data = {}
for vid, *_ in VERSIONS:
    d = json.load(open(os.path.join(SRC, vid + ".json")))
    data[vid] = d["books"]
base = data["KJV"]
os.makedirs(os.path.join(OUT, "b"), exist_ok=True)
index_books = []
for i, name in enumerate(BOOKS):
    srcname = base[i]["name"]
    nch = len(base[i]["chapters"])
    out = {"n": name, "c": nch, "v": {}}
    for vid, *_ in VERSIONS:
        bk = next((b for b in data[vid] if b["name"] == srcname), None)
        chs = []
        for c in range(1, nch + 1):
            ch = next((x for x in (bk["chapters"] if bk else []) if x["chapter"] == c), None)
            verses = []
            if ch:
                mx = max([v["verse"] for v in ch["verses"]] or [0])
                m = {v["verse"]: clean(v["text"]) for v in ch["verses"]}
                verses = [m.get(n, "") for n in range(1, mx + 1)]
            chs.append(verses)
        if any(any(x for x in c) for c in chs):
            out["v"][vid] = chs
    with open(os.path.join(OUT, "b", f"{i+1}.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    # One small file per chapter (all versions side by side) for fast loading.
    cdir = os.path.join(OUT, "c", str(i + 1))
    os.makedirs(cdir, exist_ok=True)
    for c in range(1, nch + 1):
        ch = {vid: chs[c - 1] for vid, chs in out["v"].items() if c <= len(chs) and any(chs[c - 1])}
        with open(os.path.join(cdir, f"{c}.json"), "w") as f:
            json.dump({"v": ch}, f, ensure_ascii=False, separators=(",", ":"))
    index_books.append({"n": name, "c": nch})
json.dump({"version": 1,
           "versions": [{"id": a, "abbr": b, "name": c, "lang": d, "note": e} for a, b, c, d, e in VERSIONS],
           "books": index_books},
          open(os.path.join(OUT, "index.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(BOOKS), "books")
# Small file of featured verses (verse of the day + topics) so Home loads instantly.
FEATURED = [(1, 1, 1), (4, 6, 26), (5, 31, 6), (6, 1, 9), (16, 8, 10), (19, 23, 1), (19, 27, 1), (19, 34, 18), (19, 37, 4), (19, 46, 1), (19, 55, 22), (19, 91, 1), (19, 94, 19), (19, 103, 3), (19, 103, 12), (19, 119, 105), (19, 147, 3), (20, 3, 5), (20, 18, 10), (23, 1, 18), (23, 26, 3), (23, 40, 31), (23, 41, 10), (23, 53, 5), (24, 17, 14), (24, 29, 11), (24, 30, 17), (25, 3, 22), (36, 3, 17), (40, 5, 16), (40, 6, 14), (40, 6, 33), (40, 6, 34), (40, 11, 28), (40, 28, 20), (41, 11, 24), (43, 1, 1), (43, 3, 16), (43, 12, 32), (43, 14, 27), (43, 15, 13), (43, 16, 33), (44, 1, 8), (45, 5, 5), (45, 5, 8), (45, 8, 28), (45, 8, 38), (45, 10, 17), (45, 12, 2), (45, 15, 13), (46, 13, 4), (47, 5, 7), (47, 5, 17), (47, 12, 9), (48, 2, 20), (49, 2, 8), (49, 4, 32), (50, 4, 6), (50, 4, 7), (50, 4, 13), (51, 3, 13), (51, 3, 23), (55, 1, 7), (58, 11, 1), (58, 11, 6), (58, 13, 5), (59, 1, 5), (59, 5, 15), (60, 5, 7), (62, 1, 9), (62, 4, 8), (62, 4, 19), (66, 21, 4)]
feat = {}
for b, c, v in FEATURED:
    d = json.load(open(os.path.join(OUT, "b", f"{b}.json")))
    row = {}
    for vid, chs in d["v"].items():
        if c <= len(chs) and v <= len(chs[c - 1]) and chs[c - 1][v - 1]:
            row[vid] = chs[c - 1][v - 1]
    feat[f"{b}.{c}.{v}"] = row
json.dump(feat, open(os.path.join(OUT, "featured.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print("featured", len(feat))

