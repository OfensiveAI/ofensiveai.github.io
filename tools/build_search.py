#!/usr/bin/env python3
"""Builds the word index for Bible Verse search (phrase search like "I will draw all men to myself").
Reads bible/v1/b/*.json (every English version) and writes bible/v1/s/<2 letters>.json:
{word: [verseId*16 + versions]} where verseId is book*1000000 + chapter*1000 + verse and
versions is how many translations use the word in that verse (1-15).
The app normalises words exactly like norm() below, so keep the two in sync."""
import json, os, re, sys, collections
OUT = sys.argv[1] if len(sys.argv) > 1 else "bible/v1"
SKIP = {"SpaRV"}  # Spanish: searched separately later
# Old and modern spellings meet on one word so a search in any wording finds the verse.
SAME = {"unto": "to", "thee": "you", "thou": "you", "ye": "you", "thy": "your", "thine": "your",
        "yourselves": "yourself", "hath": "has", "hast": "has", "doth": "does", "dost": "do",
        "saith": "says", "shalt": "shall", "wilt": "will", "art": "are", "wast": "was", "wert": "were",
        "men": "people", "mankind": "people", "lo": "behold", "spake": "spoke", "sware": "swore",
        "nigh": "near", "whoso": "whoever", "whosoever": "whoever", "begat": "fathered",
        "hither": "here", "thither": "there", "aught": "anything", "naught": "nothing"}
STOP = set("a an the and of to in that is it for be as on at by or but with from this these those i me my "
           "we us our they them their he him his she her it its you your yourself was were are am been "
           "so then there here not no all shall will".split()) - {"all", "will", "not", "no"}

def norm(w):
    w = w.lower()
    w = SAME.get(w, w)
    if w in STOP:
        return w
    if len(w) > 5 and (w.endswith("eth") or w.endswith("est")):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w

WORD = re.compile(r"[A-Za-z]+")
idx = collections.defaultdict(collections.Counter)
total = 0
for b in range(1, 67):
    d = json.load(open(os.path.join(OUT, "b", f"{b}.json")))
    for vid, chs in d["v"].items():
        if vid in SKIP:
            continue
        for c, verses in enumerate(chs, 1):
            for v, t in enumerate(verses, 1):
                if not t:
                    continue
                vid_ = b * 1000000 + c * 1000 + v
                seen = set()
                for w in WORD.findall(t.replace("’", "'").replace("'s", "")):
                    n = norm(w)
                    if len(n) < 2 or n in STOP or n in seen:
                        continue
                    seen.add(n)
                    idx[n][vid_] += 1
shards = collections.defaultdict(dict)
for w, ids in idx.items():
    # Each entry is verseId*16 + how many versions use the word there (1-15).
    shards[w[:2]][w] = sorted(i * 16 + min(n, 15) for i, n in ids.items())
os.makedirs(os.path.join(OUT, "s"), exist_ok=True)
for k, m in shards.items():
    with open(os.path.join(OUT, "s", f"{k}.json"), "w") as f:
        json.dump(m, f, separators=(",", ":"))
json.dump({"n": 31102, "shards": sorted(shards)}, open(os.path.join(OUT, "s", "meta.json"), "w"))
print("search index:", len(idx), "words,", len(shards), "files")
