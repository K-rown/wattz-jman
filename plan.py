#!/usr/bin/env python3
"""Kymani's six weeks to the Maryland Journeyperson exam -> sixweeks.json.

The app (index.html) draws this as his plan when his record holds {kind:'fixed', id:'six'};
the link #plan=six puts it there. Every quiz named here is one of Mike's, already in
quizzes.json, so it is taken and graded on the page and every miss lands in the notebook
the page keeps. Every video stretch is a Mike Holt video the page plays, cut at the second
a section is taught (sections.json). Pages are given both ways: the number printed on the
page, and the number to type in Mike's digital viewer (printed + offset).

THE EXAM (PSI Maryland bulletin, read 2026-11-07): 70 questions, 210 minutes, 49 to pass.
Theory 20 · Wiring & Protection (Art 100–285) 20 · Wiring Methods (300–398) 12 ·
Equipment (400–490) 6 · Special Occupancies 4 · Special Equipment 2 · Communications 6.
No separate calculations section. So every lookup drill, nightly quiz and Sunday sim here
is drawn from POOLS of Mike's questions sorted by the article they cite, in the exam's own
proportions, and no question is handed out twice.

    python3 plan.py && python3 build.py
"""
import datetime as dt, json, re, collections, sys

OFF = {"NEC Vol 1": 20, "B&G": 14, "Calcs": 12, "Exam Prep": 20, "Sim": 8}   # viewer = printed + offset
URL = {"NEC Vol 1": "https://www.mikeholt.com/checkout/#/account/digital-books/book-viewer/23UNEC1-DB/5392",
       "Calcs": "https://www.mikeholt.com/checkout/#/account/digital-books/book-viewer/23FUNDCAL-DB/5383",
       "Exam Prep": "https://www.mikeholt.com/checkout/#/account/digital-books/book-viewer/23EP-DB/5382",
       "B&G": "https://www.mikeholt.com/checkout/#/account/digital-books/book-viewer/23UNECBG-DB/5380"}
S = json.load(open("sections.json", encoding="utf-8"))
V = {v["video_id"]: v for v in json.load(open("videos.json", encoding="utf-8"))["units"]}
Q = json.load(open("quizzes.json", encoding="utf-8"))

def sec(vid, s):
    t = S.get(vid, {}).get(s); assert t is not None, (vid, s); return t
def dur(vid): return V[vid]["duration_s"]
def pages(book, lo, hi=None, what=""):
    o = OFF[book]
    return {"book": book, "printed": f"{lo}–{hi}" if hi else str(lo), "viewer": f"{lo + o}–{hi + o}" if hi else str(lo + o), "what": what, "url": URL.get(book)}
def vid(id_, frm=0, to=None, say=""):
    assert id_ in V, id_
    return {"id": id_, "from": int(frm), "to": int(to if to is not None else dur(id_)), "say": say}

# ---------------- the question pools ----------------
# Every question in these banks, keyed by the article its answer cites; a block is a run of
# articles the bulletin names on one line. Handing out from a pool marks the question used.
BANKS = ["Exam_Prep_Ch_1", "Exam_Prep_Ch_2", "Exam_Prep_Ch_3", "Exam_Prep_Ch_4", "Exam_Prep_Ch_5", "Exam_Prep_Ch_6", "Exam_Prep_Ch_7", "Exam_Prep_Ch_8",
         "NEC_Vol_1_Ch_2", "NEC_Vol_1_Ch_3", "NEC_Vol_1_Ch_4", "NEC_Vol_2_Ch_5", "NEC_Vol_2_Ch_6", "NEC_Vol_2_Ch_7", "NEC_Vol_2_Ch_8"]
BLOCKS = {  # name: (low article, high article)
    "100": (100, 100), "110": (110, 110), "210": (200, 210), "215-225": (215, 225), "230": (230, 230), "240": (240, 240), "242": (242, 242), "250": (250, 285),
    "300": (300, 300), "310": (310, 310), "312-314": (312, 314), "320-330": (320, 330), "332-356": (332, 356), "358-374": (358, 374), "376-398": (376, 398),
    "400-411": (400, 411), "422-427": (422, 427), "430-450": (430, 450), "455-490": (455, 490),
    "500-525": (500, 525), "530-547": (530, 547), "550-590": (550, 590), "600-675": (600, 675), "680-695": (680, 695), "700-708": (700, 708), "720-830": (720, 830),
}
def art_of(q):
    m = re.match(r"^(?:Table\s+)?(\d{3})(?:\.|\b)", q.get("ref") or "")
    return int(m.group(1)) if m else None
ART2020 = set(json.load(open("nec2020_articles.json", encoding="utf-8"))["articles"]) | {460, 516, 640, 646, 650}
POOL = collections.defaultdict(list)   # block -> [(key, n), ...] in bank order
for key in BANKS:
    for q in Q[key]["questions"]:
        a = art_of(q)
        if a is None or a not in ART2020: continue   # a 2023-only article is not on his exam
        for name, (lo, hi) in BLOCKS.items():
            if lo <= a <= hi: POOL[name].append((key, q["n"])); break
USED = set()
def used_range(key, lo, hi):
    for n in range(lo, hi + 1):
        assert (key, n) not in USED, ("handed out twice", key, n); USED.add((key, n))
import difflib
QN = {(k, q["n"]): q for k in Q for q in Q[k]["questions"]}
def _sig(x): return re.sub(r"[^a-z0-9]+", " ", QN[x]["q"].lower()).strip()
# wording that is handed out by a fixed quiz built later in this file but sat earlier on the calendar
RESERVED = [(k, q["n"]) for k in ("Simulated_Exams_Exam_A", "Simulated_Exams_Exam_B", "Exam_Prep_Module_I_Practice_Exam") for q in Q[k]["questions"]]
NEW2023 = {s for d in json.load(open("book_changes.json", encoding="utf-8")).values() for s, v in d.items() if v == "new"}
NOT2020 = {("Exam_Prep_Ch_2", 87), ("Exam_Prep_Ch_2", 110), ("NEC_Vol_1_Ch_2", 21), ("NEC_Vol_1_Ch_2", 26), ("NEC_Vol_1_Ch_2", 31), ("Exam_Prep_Ch_2", 143),
           ("Exam_Prep_Ch_4", 35), ("Exam_Prep_Ch_4", 38), ("Exam_Prep_Ch_7", 38), ("Exam_Prep_Ch_7", 39), ("Exam_Prep_Ch_7", 40),
           ("NEC_Vol_1_Ch_4", 17), ("NEC_Vol_1_Ch_4", 14), ("NEC_Vol_1_Ch_4", 49), ("Exam_Prep_Ch_7", 79), ("Exam_Prep_Ch_7", 80), ("NEC_Vol_2_Ch_5", 161),
           ("Exam_Prep_Ch_2", 69), ("Exam_Prep_Ch_2", 76), ("Exam_Prep_Ch_2", 84), ("NEC_Vol_1_Ch_2", 33), ("Exam_Prep_Ch_7", 157), ("Exam_Prep_Ch_7", 158), ("Exam_Prep_Ch_7", 163)}
NOT2020 |= {("Exam_Prep_Ch_7", n) for n in range(23, 30)}   # 700.11, Class 2 emergency circuits: 2023 only
# Exam Prep Unit 6 Q10-12 are keyed to the 2023 floor-area rule that counts the garage (2020: 220.11 leaves it out);
# Q48 is 220.57, EV supply equipment, new in 2023. Unit 6 is in no pool, so naming them here changes no deal.
NOT2020 |= {("Exam_Prep_Unit_6", 10), ("Exam_Prep_Unit_6", 11), ("Exam_Prep_Unit_6", 12), ("Exam_Prep_Unit_6", 48)}
def _new2023(x):
    m = re.match(r"^(?:Table\s+)?(\d{3}\.\d+)((?:\([A-Za-z0-9]{1,4}\))*)", QN[x].get("ref") or "")
    if not m: return False
    g = re.findall(r"\([A-Za-z0-9]{1,4}\)", m.group(2))
    return any(m.group(1) + "".join(g[:i]) in NEW2023 for i in range(len(g) + 1))
_TOK = {}
def _tok(x):
    if x not in _TOK: s = _sig(x); _TOK[x] = (s, frozenset(s.split()), re.findall(r"\d+", s))
    return _TOK[x]
class Seen:
    """every wording handed out so far, by article; near-identical wording counts as seen"""
    def __init__(self, items):
        self.b = collections.defaultdict(list)
        for x in items: self.add(x)
    def add(self, x): self.b[art_of(QN[x])].append(_tok(x))
    def has(self, x):
        s, w, d = _tok(x)
        for t, v, e in self.b[art_of(QN[x])]:
            if t == s: return True
            if d == e and len(w & v) >= 0.6 * len(w | v) and difflib.SequenceMatcher(None, s, t).ratio() >= 0.88: return True
        return False
FROZEN = True   # the nights already sat are dealt exactly as they were; False from the first night not yet sat
def take(block, n, fresh=False, strict=True):
    """the next n unused questions of a block. fresh=True (the sims): no wording already handed
    out under any key, nothing new in 2023, spread across the block instead of its first sections"""
    if not fresh:
        items = [x for x in POOL[block] if x not in USED and (FROZEN or x not in NOT2020)][:n]
    else:
        seen = Seen(list(USED) + RESERVED); cand = []
        for x in POOL[block]:
            if x in USED or x in NOT2020 or _new2023(x) or seen.has(x): continue
            seen.add(x); cand.append(x)
        items = [cand[int((i + 0.5) * len(cand) / n)] for i in range(n)] if len(cand) >= n else cand
        if len(items) < n and not strict:   # a practice sim may fall back to the next unused ones
            items += [x for x in POOL[block] if x not in USED and x not in items][:n - len(items)]
    assert len(items) == n, (f"pool {block} short: wanted {n}, have {len(items)}")
    USED.update(items)
    return items
def ranges(items):
    out = []
    for key, n in items:
        if out and out[-1]["key"] == key and out[-1]["to"] == n - 1: out[-1]["to"] = n
        else: out.append({"key": key, "from": n, "to": n})
    return out
def quiz(key, lo=None, hi=None, retake=None):
    """retake=(lo, hi): questions already handed out that this quiz gives again on purpose"""
    assert key in Q, key
    N = len(Q[key]["questions"])
    if lo is None: lo, hi = 1, N
    assert 1 <= lo <= hi <= N, (key, lo, hi, N)
    if retake: assert lo == retake[0] and retake[1] < hi; used_range(key, retake[1] + 1, hi)
    else: used_range(key, lo, hi)
    return {"key": key, "from": lo, "to": hi} if (lo, hi) != (1, N) else {"key": key}
def mix(name, parts, minutes):
    """several ranges, one sitting, one score"""
    return {"mix": [dict(p, **({"from": 1, "to": len(Q[p["key"]]["questions"])} if "from" not in p else {})) for p in parts], "name": name, "minutes": minutes}
def pool_quiz(name, spec, minutes=30):
    """spec: [(block, n), ...] -> one mixed quiz from the pools"""
    items = []
    for block, n in spec: items += take(block, n)
    return mix(name, ranges(items), minutes)

# the lookup drill: fifteen of Mike's code questions a night, code book only, 90 s each;
# the week's six nights walk the whole Code the way the bulletin lists it
DRILL = {
    1: [[("100", 8), ("110", 7)], [("210", 15)], [("300", 15)], [("400-411", 15)], [("500-525", 15)], [("700-708", 15)]],
    2: [[("110", 15)], [("215-225", 15)], [("312-314", 15)], [("422-427", 7), ("430-450", 8)], [("600-675", 8), ("680-695", 7)], [("720-830", 15)]],
    3: [[("100", 15)], [("230", 15)], [("320-330", 3), ("332-356", 12)], [("430-450", 15)], [("530-547", 5), ("550-590", 10)], [("700-708", 15)]],
    4: [[("210", 3), ("240", 3), ("242", 1), ("376-398", 2), ("400-411", 3), ("500-525", 2), ("680-695", 1)],
        [("210", 3), ("240", 2), ("242", 1), ("358-374", 1), ("376-398", 2), ("400-411", 3), ("500-525", 2), ("680-695", 1)],
        [("210", 3), ("240", 2), ("242", 1), ("358-374", 1), ("376-398", 3), ("400-411", 3), ("500-525", 1), ("680-695", 1)],
        [("210", 4), ("240", 2), ("358-374", 1), ("376-398", 3), ("400-411", 3), ("500-525", 1), ("680-695", 1)],
        [("210", 3), ("240", 2), ("376-398", 2), ("400-411", 3), ("500-525", 2), ("680-695", 3)]],
}
DRILL_NAME = {1: ["Art 100–110", "Art 200–210", "Art 300", "Art 400–411", "Art 500–525", "Art 700–708"],
              2: ["Art 110", "Art 215–225", "Art 312–314", "Art 422–450", "Art 600–695", "Art 720–830"],
              3: ["Art 100", "Art 230", "Art 320–356", "Art 430–450", "Art 530–590", "Art 700–708"],
              4: ["mixed, say the article first"] * 5}
def drill(week, dow): return pool_quiz("Lookup drill · " + DRILL_NAME[week][dow], DRILL[week][dow], 30)

D = dt.date
days = []
# THE PAPER WORK (2026-11-16): a night's problems are written out here, each with its answer, and the
# page shows them under the videos with the answer behind a tap. A step that only says "work five"
# gave him nothing to work. Keyed by the night's written date. Two minutes a problem in THE CHECK.
WORK = {
    "2026-11-16": [   # Table 250.66 and its caps; all GECs copper
        ("3/0 AWG copper service conductors. The GEC runs to the metal water pipe. What size GEC?", "4 AWG copper. Table 250.66: 2/0 or 3/0 copper."),
        ("500 kcmil copper service conductors. The GEC runs to building steel. What size GEC?", "1/0 AWG copper. Table 250.66: over 350 through 600 kcmil."),
        ("500 kcmil copper service conductors. The GEC runs to a ground rod and nothing else. What size GEC?", "6 AWG copper. The table says 1/0, but 250.66(A) caps a GEC to a rod, pipe or plate at 6 AWG copper."),
        ("400 kcmil copper service conductors. The GEC runs to a concrete-encased electrode and nothing else. What size GEC?", "4 AWG copper. The table says 1/0, but 250.66(B) caps a GEC to a concrete-encased electrode at 4 AWG copper."),
        ("4/0 AWG aluminum service conductors. The GEC runs to the metal water pipe. What size copper GEC?", "4 AWG copper. Table 250.66, aluminum column: 4/0 or 250 kcmil."),
    ],
    "2026-11-17": [   # Table 250.102(C)(1) and Table 250.122; all copper
        ("2/0 AWG copper service conductors. What size copper main bonding jumper?", "4 AWG copper. Table 250.102(C)(1): 2/0 or 3/0 copper."),
        ("600 kcmil copper service conductors. What size copper supply-side bonding jumper?", "1/0 AWG copper. Table 250.102(C)(1): over 350 through 600 kcmil."),
        ("Three parallel sets of 500 kcmil copper service conductors, and one main bonding jumper for all of them. What size?", "4/0 AWG copper. 3 × 500 = 1,500 kcmil, over 1,100, so Note 1 applies: 12.5% of 1,500 = 187.5 kcmil. The next size up in Chapter 9 Table 8 is 4/0 (211.6 kcmil)."),
        ("A feeder on a 100 A breaker. What size copper equipment grounding conductor?", "8 AWG copper. Table 250.122, by the rating of the breaker, not the size of the wire."),
        ("A feeder on a 400 A breaker. What size copper equipment grounding conductor?", "3 AWG copper. Table 250.122."),
        ("A 60 A circuit would normally be 6 AWG copper with a 10 AWG EGC. The circuit conductors are increased to 3 AWG for voltage drop. What size EGC now?", "6 AWG copper. 250.122(B): the EGC grows in the same proportion. 52,620 ÷ 26,240 = 2.005; 10,380 × 2.005 = 20,815 cmil; 8 AWG is 16,510, too small, so 6 AWG (26,240)."),
    ],
    "2026-11-19": [   # 314.16(B) box fill, Table 314.16(B) volumes; 314.28(A) pull boxes
        ("A box has four 12 AWG and two 14 AWG insulated conductors that come in and are spliced there, plus two 12 AWG EGCs. No clamps, no device. What volume does the box need?", "15.25 cu in. Table 314.16(B): 12 AWG = 2.25, 14 AWG = 2.00. Four 12s = 9.00, two 14s = 4.00, and all the EGCs together count once at the largest EGC: 2.25. 9 + 4 + 2.25 = 15.25."),
        ("A single-gang box with internal cable clamps holds one receptacle. Two 12/2 cables with ground come in: four 12 AWG insulated conductors and two 12 AWG EGCs. What volume does the box need?", "18.00 cu in. Count 8 at 2.25: four conductors, 1 for all the EGCs (314.16(B)(5)), 1 for the clamps (B)(2), 2 for the receptacle yoke (B)(4). 8 × 2.25 = 18."),
        ("A box holds a switch fed with 14 AWG. Two 12 AWG conductors pass straight through without a splice (less than 12 in. of loop). Four 14 AWG conductors come in and terminate. The EGCs are one 12 AWG and one 14 AWG. No clamps. What volume?", "18.75 cu in. Pass-throughs count 1 each: 2 × 2.25 = 4.50. Four 14s: 4 × 2.00 = 8.00. The EGCs count once at the largest, 12 AWG: 2.25. The switch yoke counts 2 at the largest conductor on the switch, 14 AWG: 4.00. 4.5 + 8 + 2.25 + 4 = 18.75."),
        ("A straight pull through a pull box. The largest raceway is 3 in. trade size. How long must the box be?", "24 in. at least. 314.28(A)(1): 8 × the largest raceway, 8 × 3 = 24."),
        ("An angle pull. On the wall where the conductors enter, in one row: one 3 in. raceway and two 2 in. raceways. How far must that wall be from the opposite wall? And how far apart must the entries of the 3 in. raceway be, if its conductors leave through the bottom wall?", "22 in. to the opposite wall: 314.28(A)(2), 6 × the largest (6 × 3 = 18) plus the others in the same row (2 + 2) = 22. The two entries of the 3 in. raceway: 6 × 3 = 18 in. apart at least."),
    ],
    # From here on (2026-11-19) a problem may name its own minutes as a third item; two if it does not.
    # Every value below was read off the 2020 tables and the arithmetic redone before it was written.
    "2026-11-20": [   # 220.14(J) and Table 220.42 (2020 numbers), 220.52, 220.54, Table 220.55
        ("A 2,000 sq ft house. What is the demand load for the general lighting, the two small-appliance circuits and the laundry circuit together?",
         "5,625 VA. Lighting 2,000 × 3 VA = 6,000. Two small-appliance circuits = 3,000. Laundry = 1,500. Total 10,500. Table 220.42: the first 3,000 at 100% = 3,000; the other 7,500 at 35% = 2,625. 3,000 + 2,625 = 5,625. (Mike's 2023 book calls these 220.41 and Table 220.45.)", 3),
        ("Table 220.55, Column C. What is the demand load for (a) one 12 kW range, (b) five 12 kW ranges, (c) one 16 kW range?",
         "(a) 8 kW. (b) 20 kW. (c) 9.6 kW: 16 kW is 4 kW over 12, and Note 1 adds 5% for each kW over 12, so 8 kW × 1.20 = 9.6.", 3),
        ("The whole standard method on one house: 1,500 sq ft, 120/240 V, one 12 kW range, one 5.5 kW dryer, nothing else. What is the service load in amperes?",
         "78 A. Lighting 1,500 × 3 = 4,500, plus 3,000 small-appliance, plus 1,500 laundry = 9,000; the first 3,000 at 100% and the other 6,000 at 35% = 5,100 VA. Range 8,000 (Table 220.55). Dryer 5,500 (220.54: 5,000 or the nameplate, whichever is larger). 5,100 + 8,000 + 5,500 = 18,600 VA ÷ 240 V = 77.5 A.", 4),
        ("A 5.5 kW dryer and one 12 kW range. What is the neutral load of each?",
         "Dryer 3.85 kW, range 5.6 kW. 220.61(B)(1): the neutral for a household range or dryer is 70% of its demand load. Dryer: demand 5.5 kW (220.54) × 0.70 = 3.85. Range: demand 8 kW (Table 220.55, Column C) × 0.70 = 5.6.", 3),
    ],
    "2026-11-25": [   # Annex C; Chapter 9 Tables 4 and 5, Notes 4 and 7
        ("How many 12 AWG THHN conductors fit in trade size ¾ EMT?", "16. All one size, so go straight to Annex C, Table C.1."),
        ("Three 4 AWG THHN and four 8 AWG THHN in one EMT. What trade size?", "Trade size 1¼. Table 5: 4 THHN = 0.0824 sq in., 8 THHN = 0.0366. 3 × 0.0824 = 0.2472; 4 × 0.0366 = 0.1464; together 0.3936 sq in. Table 4, EMT, 40% column: trade size 1 is 0.346, too small; 1¼ is 0.598.", 3),
        ("How many 6 AWG THHN conductors fit in a 20 in. nipple of trade size 1 RMC?", "10. A nipple 24 in. or shorter fills to 60% (Chapter 9, Note 4). Table 4, RMC trade size 1, 60% column: 0.532 sq in. Table 5: 6 THHN = 0.0507. 0.532 ÷ 0.0507 = 10.49. Note 7 rounds up only at 0.8 or more, so 10.", 3),
        ("By Tables 4 and 5, not Annex C: how many 10 AWG THHN fit in trade size ½ EMT?", "5. Table 4, EMT ½, 40% column: 0.122 sq in. Table 5: 10 THHN = 0.0211. 0.122 ÷ 0.0211 = 5.78. Under 0.8, so it stays 5. Annex C says 5 too."),
    ],
    "2026-11-27": [   # VD = 2 × K × I × D ÷ cmil, 1.732 in place of the 2 for three-phase; Chapter 9 Table 8
        ("A 24 A load, 120 V single-phase, 160 ft from the panel on 10 AWG copper. What is the voltage drop, in volts and in percent?", "9.54 V, 7.95%. Table 8: 10 AWG = 10,380 cmil. VD = 2 × 12.9 × 24 × 160 ÷ 10,380 = 99,072 ÷ 10,380 = 9.54 V. 9.54 ÷ 120 = 7.95%.", 3),
        ("A 40 A load, 208 V three-phase, 200 ft away on 8 AWG copper. Voltage drop in volts and in percent?", "10.83 V, 5.2%. Table 8: 8 AWG = 16,510 cmil. VD = 1.732 × 12.9 × 40 × 200 ÷ 16,510 = 178,742 ÷ 16,510 = 10.83 V. 10.83 ÷ 208 = 5.2%.", 3),
        ("A 16 A load, 120 V single-phase, 150 ft away. What size copper keeps the drop to 3%?", "6 AWG. 3% of 120 V = 3.6 V. cmil = 2 × 12.9 × 16 × 150 ÷ 3.6 = 17,200. Table 8: 8 AWG is 16,510, too small; 6 AWG is 26,240.", 3),
        ("What is the resistance of 300 ft of 12 AWG stranded copper?", "0.594 Ω. Chapter 9, Table 8: 12 AWG stranded, uncoated copper is 1.98 Ω per 1,000 ft. 1.98 × 0.3 = 0.594."),
    ],
    "2026-11-30": [   # 110.14(C), Table 310.16, Table 310.15(B)(1), Table 310.15(C)(1)
        ("A 100 A breaker with terminals rated 75°C, a 100 A load. What is the smallest copper THHN you can land on it?", "3 AWG. Size by the terminals: Table 310.16, 75°C column, 3 AWG = 100 A. THHN is 90°C wire, but 110.14(C) holds it to the terminal's column."),
        ("What is the ampacity of 8 AWG THHN copper in a 110°F ambient? Three current-carrying conductors.", "47.85 A. Table 310.16, 90°C column: 55 A. Table 310.15(B)(1), 105–113°F, 90°C wire: 0.87. 55 × 0.87 = 47.85."),
        ("Six current-carrying 12 AWG THHN copper conductors share one raceway, normal ambient. What is the ampacity of each?", "24 A. 90°C column: 30 A. Table 310.15(C)(1), 4 to 6 conductors: 80%. 30 × 0.80 = 24."),
        ("Eight current-carrying 10 AWG THHN copper conductors in one raceway at 100°F. What is the ampacity of each?", "25.48 A. 90°C column: 40 A. Correction for 96–104°F: 0.91. Adjustment for 7 to 9 conductors: 70%. 40 × 0.91 × 0.70 = 25.48.", 3),
    ],
    "2026-12-02": [   # Tables 430.248 and 430.250, 430.22
        ("A 3 hp, 230 V, single-phase motor. What is its FLC, and the smallest ampacity its branch-circuit conductors may have?", "17 A and 21.25 A. Table 430.248: 3 hp at 230 V = 17 A. 430.22: 17 × 1.25 = 21.25 A."),
        ("A 10 hp, 208 V, three-phase motor, terminals rated 75°C. What size copper branch-circuit conductors?", "8 AWG. Table 430.250: 10 hp at 208 V = 30.8 A. 30.8 × 1.25 = 38.5 A. Table 310.16, 75°C: 10 AWG is 35 A, too small; 8 AWG is 50 A.", 3),
        ("A 25 hp, 460 V, three-phase motor, terminals rated 75°C. What size copper branch-circuit conductors?", "8 AWG. Table 430.250: 25 hp at 460 V = 34 A. 34 × 1.25 = 42.5 A. Table 310.16, 75°C: 8 AWG = 50 A.", 3),
    ],
    "2026-12-03": [   # 430.32, Table 430.52 and 430.52(C)(1) Ex 1, Table 250.122
        ("A motor's nameplate reads 24 A, service factor 1.15. What is the largest overload setting?", "30 A. 430.32(A)(1): service factor 1.15 or more, 125% of the nameplate current. 24 × 1.25 = 30. Overloads are the one place the nameplate is used."),
        ("A 10 hp, 208 V, three-phase motor (FLC 30.8 A). What size inverse time breaker?", "80 A. Table 430.52: inverse time breaker, 250%. 30.8 × 2.5 = 77 A. That is not a standard size, so 430.52(C)(1) Exception 1 allows the next size up in 240.6(A): 80 A.", 3),
        ("The same motor on that 80 A breaker. What size copper equipment grounding conductor?", "8 AWG. Table 250.122, by the breaker: 80 A is over the 60 A row, so use the 100 A row."),
        ("The same motor on dual-element time-delay fuses instead. What size?", "60 A. Table 430.52: dual-element fuse, 175%. 30.8 × 1.75 = 53.9 A; next size up, 60 A."),
    ],
    "2026-12-04": [   # 430.24, 430.62(A)
        ("One feeder supplies three 460 V, three-phase motors: 10 hp, 15 hp and 25 hp. Terminals rated 75°C. What size copper feeder conductors?", "4 AWG. Table 430.250 at 460 V: 14 A, 21 A, 34 A. 430.24: 125% of the largest plus the others. 34 × 1.25 = 42.5; 42.5 + 21 + 14 = 77.5 A. Table 310.16, 75°C: 6 AWG is 65 A, too small; 4 AWG is 85 A.", 3),
        ("The same three motors, each on its own inverse time breaker. What is the largest feeder breaker?", "125 A. 430.62(A): the largest branch breaker plus the FLC of the other motors. Largest: 34 × 2.5 = 85, next size up 90 A. 90 + 21 + 14 = 125 A. A feeder may not round up; 125 A happens to be a standard size.", 3),
    ],
    "2026-12-08": [
        ("The standard method, start to finish: a 2,000 sq ft house, 120/240 V, with a 10 kW range, a 5 kW dryer, a 4.5 kW water heater and a 1.2 kW dishwasher. What is the service load in amperes?", "101 A. Lighting 6,000 + small-appliance 3,000 + laundry 1,500 = 10,500; 3,000 at 100% and 7,500 at 35% = 5,625 VA (Table 220.42). Water heater and dishwasher: only two appliances, so no 75% (220.53 needs four): 5,700. Dryer 5,000 (220.54). Range 8,000 (Table 220.55, Column C). 5,625 + 5,700 + 5,000 + 8,000 = 24,325 VA ÷ 240 V = 101 A.", 7),
    ],
    "2026-12-09": [
        ("How many 10 AWG THHN conductors fit in trade size 1 EMT?", "16. Annex C, Table C.1."),
        ("Four 6 AWG THHN and three 10 AWG THHN in one EMT. What trade size?", "Trade size 1. Table 5: 4 × 0.0507 = 0.2028; 3 × 0.0211 = 0.0633; together 0.2661 sq in. Table 4, EMT, 40% column: ¾ is 0.213, too small; 1 is 0.346.", 3),
        ("A 20 A load, 240 V single-phase, 120 ft away on 12 AWG copper. Voltage drop in volts and in percent?", "9.48 V, 3.95%. Table 8: 12 AWG = 6,530 cmil. VD = 2 × 12.9 × 20 × 120 ÷ 6,530 = 61,920 ÷ 6,530 = 9.48 V. 9.48 ÷ 240 = 3.95%.", 3),
        ("Four current-carrying 8 AWG THHN copper conductors in one raceway at 120°F. What is the ampacity of each?", "36.08 A. Table 310.16, 90°C column: 55 A. Correction for 114–122°F: 0.82. Adjustment for 4 to 6 conductors: 80%. 55 × 0.82 × 0.80 = 36.08.", 3),
    ],
    "2026-12-10": [
        ("One motor circuit, end to end: 15 hp, 230 V, three-phase, nameplate 40 A, service factor 1.15, terminals 75°C. Give the conductor, the overload setting, the inverse time breaker and the copper EGC.", "6 AWG, 50 A, 110 A, 6 AWG. FLC from Table 430.250: 42 A. Conductor: 42 × 1.25 = 52.5 A, so 6 AWG (65 A at 75°C). Overload, from the nameplate: 40 × 1.25 = 50 A. Breaker: 42 × 2.5 = 105 A, next size up 110 A. EGC by the 110 A breaker: over the 100 A row of Table 250.122, so the 200 A row, 6 AWG.", 7),
    ],
}
def add(day, kind, title, **k):
    k.setdefault("steps", []); k.setdefault("video", []); k.setdefault("stars", []); k.setdefault("pages", [])
    if day.isoformat() in WORK: k["work"] = [dict({"q": w[0], "a": w[1]}, **({"min": w[2]} if len(w) > 2 else {})) for w in WORK[day.isoformat()]]
    days.append(dict(day=day.isoformat(), kind=kind, title=title, **k))

# ---- Sat Nov 7: the restart ----
add(D(2026, 11, 7), "setup", "Restart night",
    steps=["Sim Exams book, Ch 2 How to Use the NEC (printed p7–8). Read it once, 15 min.",
           "Sim Exams book, Ch 4 test-taking tips (printed p59–62). 5 min.",
           "Check the code book against PSI's rules: tabs must be permanent plastic (Avery Swift Tabs or Redi-Tag), not Post-it flags; highlighter is fine, pen anywhere in the book is not; nothing loose inside."],
    drill=quiz("Exam_Prep_Art_90", 1, 13), quiz=quiz("Exam_Prep_Module_II_Practice_Exam", 1, 20),
    note="Light night. Sim A tomorrow, 4 hours, start by 9 am.")

# ---- Week 1 (written dates Nov 9-12; the first three are done and must not change) ----
A, B = "23UNECBGArticle250PartA", "23UNECBGArticle250PartB"
U1, U2, U3, U4, U5, U6 = "23EPUnit1", "23EPUnit2", "23EPUnit3edit", "23EPUnit4", "23EPUnit5", "23EPUnit6"
W1 = [
    ("Art 250 Part I · the effective ground-fault current path",
     [vid(A, sec(A, "250.1"), 4000, "Mike opens 250: scope, 250.4(A)(1)–(5) and (B), what grounding is for")],
     [pages("B&G", 127, 137, "Art 250 intro and Part I")],
     ["Highlight 250.4 and 250.6 in the 2020 book as he reads them: blue over the heading, yellow after shall, red highlighter under the numbers. Highlighter only, never pen."],
     quiz("B&G_Art_250", 1, 20), [A]),
    ("Art 250 Part I · objectionable current, connections",
     [vid(A, 4000, sec(A, "250.24"), "250.6 objectionable current, 250.8 connection methods, 250.10, 250.12")],
     [pages("B&G", 134, 137, "250.6 to 250.12")],
     ["Finish highlighting Part I."],
     quiz("B&G_Art_250", 21, 40), [A]),
    ("Art 250 Part II · service grounding, bonding jumpers, separately derived systems",
     [vid("GroundingandBondingServiceEquipment25024", 0, None, "250.24: where the grounded conductor lands and why nowhere else"),
      vid("TransformerSeparatelyDerivedSystems25030", 0, None, "250.30(A)(1)–(8)"),
      vid("BuildingsSuppliedbyaFeeder25032", 0, None, "250.32: a second building on a feeder")],
     [pages("B&G", 138, 153, "Part II")],
     ["The quiz is last night's twenty again, now that the video has taught them, plus the six that finish Part II. Each night's quiz covers that night's video or earlier, never ahead of it.",
      "Work five supply-side bonding jumper sizes from Table 250.102(C)(1). Highlight 250.24(A)(1), (A)(5), (B), (C); 250.28(D); 250.30(A); 250.32(A), (B)(1).", "The generator video (250.30 for generators, 19 min) is for the drive, not tonight."],
     quiz("B&G_Art_250", 21, 46, retake=(21, 40)), [A]),
    # Fri Nov 13 (written Nov 12): theory comes forward, ahead of Sunday's twenty theory questions
    ("Theory I · Ohm's law, Watt's law, the formula wheel",
     [vid("ETC5U12", 0, None, "Unit 12 Ohm's law"), vid("ETC5U13", 0, None, "Unit 13 Watt's law"), vid("ETC10U29", 0, None, "Unit 29 the formula wheel")],
     [pages("Exam Prep", 19, 28, "Units 12–13"), pages("Exam Prep", 105, 107, "Unit 29")],
     ["Sim #1 said theory 2 of 10, and theory is 20 of the 70 on the real exam; the next sim has twenty of them. Pen and paper the whole hour: every example Mike works, you work first. E = I × R, P = E × I, and the wheel for the rest."],
     mix("Theory · Ohm's and Watt's law", [quiz("Exam_Prep_Unit_12", 1, 11), quiz("Exam_Prep_Unit_13", 1, 9)], 30), []),
]
for i, (title, video, pg, steps, q, stars) in enumerate(W1):
    add(D(2026, 11, 9) + dt.timedelta(days=i), "study", title, video=video, stars=stars, pages=pg, steps=steps, drill=drill(1, i), quiz=q)
FROZEN = False

# ---- Nov 16 to Dec 5: every night on its own date; (week, night) names its lookup drill ----
NIGHTS = [
    (D(2026, 11, 16), (1, 4), "Art 250 Part III · electrodes and the grounding electrode conductor",
     [vid(A, sec(A, "250.50"), sec(A, "250.54"), "250.50 to 250.53: every electrode, the rod rules"),
      vid(A, sec(A, "250.64"), sec(A, "250.70"), "250.64 the GEC, Table 250.66, 250.68")],
     [pages("B&G", 154, 172, "Part III")],
     ["Highlight 250.52(A), 250.53(A), 250.64, 250.66, 250.68 in the 2020 book."],
     mix("Art 250 · electrodes and the GEC", [quiz("B&G_Art_250", 47, 58), quiz("B&G_Art_250", 62, 66), quiz("B&G_Art_250", 89, 91)], 30), [A]),
    (D(2026, 11, 17), (1, 5), "Art 250 Parts V–VI · the bonding jumper and the equipment grounding conductor",
     [vid(B, sec(B, "250.102"), sec(B, "250.104"), "250.102: bonding jumpers, Table 250.102(C)(1)"),
      vid(B, sec(B, "250.118"), sec(B, "250.119"), "250.118: what counts as an EGC"),
      vid(B, sec(B, "250.122"), sec(B, "250.138"), "250.122 and its table")],
     [pages("B&G", 173, 201, "Parts IV to VII: read 250.92, 250.94, 250.104, 250.146, 250.148 from the star list")],
     ["250.140 in your 2020 book is the main paragraph and its exception, not an (A). The rest of Parts IV to VII is lookup: highlight it from the star list, do not watch it."],
     mix("Art 250 · bonding jumpers and EGCs", [quiz("B&G_Art_250", 123, 127), quiz("B&G_Art_250", 141, 146), quiz("B&G_Art_250", 151, 158)], 30), [B]),
    (D(2026, 11, 18), (2, 0), "Theory II · series and parallel circuits",
     [vid("ETC6U14", 0, None, "Unit 14 series circuits"), vid("ETC6U15", 0, None, "Unit 15 parallel circuits")],
     [pages("Exam Prep", 31, 46, "Units 14–15")],
     ["On paper: resistors in series add; in parallel 1/R = 1/R1 + 1/R2 + 1/R3, and equal resistors in parallel are R ÷ n (three 5 Ω in parallel is 1.66 Ω). Voltage divides across series resistors by their share of the resistance."],
     mix("Theory · series and parallel", [quiz("Exam_Prep_Unit_14", 1, 10), quiz("Exam_Prep_Unit_15", 1, 10)], 30), []),
    (D(2026, 11, 19), (2, 1), "Box fill and pull boxes · 314.16, 314.28",
     [vid(U2, 0, None, "Unit 2 whole: Table 314.16(A), 314.16(B), then 8× straight, 6× angle and U pulls")],
     [pages("Exam Prep", 265, 278, "Unit 2")],
     ["Highlight 314.16(A), (B)(1)–(5), 314.28(A)(1)–(3)."],
     quiz("Exam_Prep_Unit_2", 1, 20), []),
    (D(2026, 11, 20), (2, 2), "Dwelling load · the standard method, Table 220.55",
     # 2026-11-20: he asked whether this is on the journeyperson exam at all, then said to do whatever prepares him
     # best. Read against the captions: the first 26 minutes of this video are the optional method (220.82), a
     # whole-house calculation, and PSI's journeyperson outline has no calculations section. Everything tonight's
     # twenty questions ask is taught from 26:35 on (lighting 27:23, appliances 39:00, dryers 42:00, ranges 45:00,
     # A/C against heat 60:00, service conductors 69:00, the steps again 72:00). So the video starts at 26:25.
     # The neutral rule, 220.61(B), is in the second half of the video, which no night plays: it is on the card instead.
     [vid(U6, 1585, 4640, "Unit 6: the standard method, load by load")],
     [pages("Exam Prep", 369, 382, "Unit 6 Parts A and B")],
     ["The video starts at 26:25, where the standard method begins. The 26 minutes before it are the optional method, a whole-house calculation, and PSI's journeyperson outline has no calculations section. One line to know from it: 220.82(B), the first 10 kVA at 100% and the rest at 40%.",
      "In your 2020 book the house's 3 VA per square foot is in 220.14(J) and its demand table is Table 220.42; Mike's 2023 book calls them 220.41 and Table 220.45. Table 220.12 in your book is for buildings that are not dwellings.",
      "Your 2020 book leaves garages out of the square footage, along with open porches (220.11). The 2023 Code counts the garage. If Mike adds a garage's square feet, the 2020 exam does not. The electric-vehicle rule he reads near the hour mark, 220.57, is 2023 only: it is not in your book.",
      "PSI's own sample question is a range off Table 220.55. In your 2020 book the oven and cooktop rules are all in Note 4 under that table; Mike's 2023 book splits them into Notes 4, 5 and 6.",
      "One rule this stretch of video does not reach: the neutral for a household range or dryer is 70% of its demand load, 220.61(B)(1). Problem 4 uses it."],
     # 2026-11-19: Q1-14 of this unit are whole-house service calculations, five to ten minutes each, and Q10-12 are
     # keyed to the 2023 garage rule. Tonight's twenty are the one-step ones the first half of the video teaches:
     # appliances, dryers, ranges, cooking branch circuits, A/C against heat, the lighting demand. The old call
     # stays for what it marks as handed out, so nothing dealt after it changes.
     (quiz("Exam_Prep_Unit_6", 1, 20), mix("Dwelling load · 20 timed", [{"key": "Exam_Prep_Unit_6", "from": 15, "to": 33}, {"key": "Exam_Prep_Unit_6", "from": 43, "to": 43}], 30))[1], []),
    (D(2026, 11, 21), (2, 3), "Theory III · alternating current",
     [vid("ETC7U17", 0, None, "Unit 17 AC fundamentals: frequency, peak and RMS, phase")],
     [pages("Exam Prep", 55, 62, "Unit 17")],
     ["Two numbers to keep from tonight: RMS = peak × 0.707, peak = RMS × 1.414. The quiz is the rest of parallel circuits from the last theory night; Unit 17's own questions come on the next one."],
     quiz("Exam_Prep_Unit_15", 11, 22), []),
    (D(2026, 11, 23), (2, 4), "Article 230 · services", [],
     [pages("NEC Vol 1", 197, 222, "Art 230, no video tonight: read it with the book open")],
     ["230.2 number of services, 230.6 outside a building, 230.9 clearances, 230.24 overhead clearances, 230.42 sizing, 230.43 wiring methods, 230.70–230.72 the disconnect, 230.79 ratings, 230.85 emergency disconnect, 230.90 overload protection.",
      "Highlight the whole article from its ★ list."],
     pool_quiz("Art 230 · 15 timed", [("230", 15)], 25), ["23UNEC1Article230"]),
    (D(2026, 11, 24), (2, 5), "Theory IV · power factor, series-parallel",
     [vid("ETC7U20", 0, None, "Unit 20 true power, power factor, apparent power"), vid("ETC6U16", 0, None, "Unit 16 series-parallel circuits")],
     [pages("Exam Prep", 67, 73, "Unit 20"), pages("Exam Prep", 51, 52, "Unit 16")],
     ["The formulas tonight: PF = W ÷ VA; VA = E × I, × 1.732 for three-phase. The quiz is Unit 17, from the last theory night."],
     quiz("Exam_Prep_Unit_17", 1, 20), []),
    (D(2026, 11, 25), (3, 0), "Raceway fill · Chapter 9 and Annex C",
     [vid(U1, 0, 4318, "Unit 1, first half: Tables 1, 4, 5 and Annex C")],
     [pages("Exam Prep", 241, 258, "Unit 1")],
     ["The Chapter 9 notes that decide answers: Note 7, round up only at 0.8 or more; Note 4, a nipple 24 in. or shorter fills to 60%. Wireways are 20% (376.22). Tab Annex C by raceway type (permanent tabs)."],
     quiz("Exam_Prep_Unit_1", 1, 20), []),
    (D(2026, 11, 26), (3, 1), "Wiring methods · Art 300 and the cable and raceway articles (no video)", [],
     [pages("NEC Vol 1", 339, 366, "Art 300: 300.4, 300.5 and its table, 300.11, 300.14")],
     ["Every 3xx article is numbered alike: .10 uses permitted, .12 not permitted, .24 bends, .30 support. Learn that once and twelve of the seventy are lookups.",
      "Highlight 300, 320, 330, 334, 344, 352, 358 from their ★ lists."],
     pool_quiz("Art 300–356 · 20 timed", [("300", 10), ("332-356", 10)], 30),
     ["23UNEC1Article300", "23UNEC1Article334", "23UNEC1Article358", "23UNEC1Article320", "23UNEC1Article330", "23UNEC1Article344", "23UNEC1Article352"]),
    (D(2026, 11, 27), (3, 2), "Voltage drop · the formula",
     [vid(U5, 0, None, "Unit 5 whole: circular mils, Table 8, 2KID/CM and the three-phase 1.732")],
     [pages("Exam Prep", 351, 364, "Unit 5")],
     ["K is 12.9 for copper and 21.2 for aluminum; the circular mils are in Chapter 9, Table 8. The 3% and 5% are informational notes under 210.19 and 215.2: a recommendation, not a rule."],
     quiz("Exam_Prep_Unit_5", 1, 20), []),
    (D(2026, 11, 28), (3, 3), "Theory V · transformers and generators",
     [vid("ETC8U24", 0, 2820, "Unit 24 transformers, the first 47 minutes: ratios, kVA, primary and secondary current"), vid("ETC8U22", 0, None, "Unit 22 generators")],
     [pages("Exam Prep", 91, 96, "Unit 24"), pages("Exam Prep", 83, 84, "Unit 22")],
     ["Keep from tonight: a 4:1 transformer divides voltage by 4 and multiplies current by 4; I = VA ÷ (E × 1.732) for three-phase. The quiz is Unit 20, from the last theory night."],
     quiz("Exam_Prep_Unit_20", 1, 20), []),
    (D(2026, 11, 30), (3, 4), "Conductor sizing · insulation, terminals, ampacity, Art 310",
     [vid(U3, 0, 4431, "Unit 3, first half: 110.14(C), 240.4, Table 310.16, correction and adjustment")],
     [pages("Exam Prep", 283, 296, "Unit 3 Parts A and B to 3.9")],
     ["The method every time: size from the 75°C column for the terminals, then check that the corrected and adjusted 90°C ampacity still carries the load. In the 2020 book the insulation table is Table 310.4(A). Highlight Art 310 from its ★ list: 310.10, 310.12 and Table 310.12(A), 310.15(B), (C), (E), Table 310.16."],
     quiz("Exam_Prep_Unit_3", 1, 20), ["23UNEC1Article310"]),
    (D(2026, 12, 1), (3, 5), "Article 240 · overcurrent protection, feeders and taps",
     [vid("23UNEC1Article240", 0, None, "Art 240 whole"), vid(U3, sec(U3, "215.2"), None, "Unit 3, the end: 215.2, 215.3, the tap rules of 240.21(B)")],
     [pages("NEC Vol 1", 223, 246, "Art 240")],
     ["Memorize 240.6(A). Highlight the whole article from its ★ list; 240.4(B), 240.4(D), 240.21(B) and (C), 240.24 first."],
     quiz("Exam_Prep_Unit_3", 64, 78), ["23UNEC1Article240"]),
    (D(2026, 12, 2), (4, 0), "Motors · full-load current and conductors",
     [vid(U4, 0, 3150, "Unit 4, the first 52 minutes: the FLC tables 430.248 and 430.250, conductors by 430.22, duty cycle")],
     [pages("Exam Prep", 315, 334, "Unit 4 Part A")],
     ["FLC comes from the table, never the nameplate; the conductor is 125% of it by 430.22. Highlight Art 430 from its ★ list; tab Table 430.52 and the FLC tables."],
     quiz("Exam_Prep_Unit_4", 1, 19), ["23UNEC1Article430"]),
    (D(2026, 12, 3), (4, 1), "Motors · overloads, the breaker, the equipment grounding conductor",
     [vid(U4, 3150, 7254, "Unit 4, the middle: overloads 430.32, short-circuit and ground-fault protection by Table 430.52, the EGC by 250.122(D)")],
     [pages("Exam Prep", 315, 344, "Unit 4")],
     ["Overloads go by the nameplate (430.32). The breaker or fuse goes by the table FLC and Table 430.52, and 430.52(C)(1) Exception 1 allows the next size up. The EGC goes by the breaker (Table 250.122)."],
     quiz("Exam_Prep_Unit_4", 20, 39), []),
    (D(2026, 12, 4), (4, 2), "Motor feeders, air conditioning, transformers · Art 422, 424, 440",
     [vid(U4, 7254, None, "Unit 4, the end: feeders 430.24 and 430.62, air conditioning 440, transformers 450.3")],
     [pages("NEC Vol 1", 589, 600, "Art 422 and 424")],
     ["Highlight 422, 424 and 440 from their ★ lists: 422.10, 422.11, 422.16 cords, 422.31 disconnects, 424.3, 440.4(B), 440.14. Six of the seventy are Articles 400–490."],
     quiz("Exam_Prep_Unit_4", 40, 62), ["23UNEC1Article422", "23UNEC1Article424", "23UNEC1Article440"]),
]
for day, (wk, n), title, video, pg, steps, q, stars in NIGHTS:
    add(day, "study", title, video=video, pages=pg, steps=steps, drill=drill(wk, n), quiz=q, stars=stars)
THEORY_RE = r"^(Theory\b|\d{1,2}\.\d)"
add(D(2026, 12, 5), "notebook", "Theory VI · every theory miss, then twenty mixed", redo=THEORY_RE,
    what="Your theory misses from Sims #1 to #4 and the theory nights, redone below. Twenty of benchmark 1's seventy are theory.",
    steps=[],
    drill=drill(4, 3), quiz=mix("Theory · 20 timed", [quiz("Exam_Prep_Module_I_Practice_Exam", 41, 50), quiz("Exam_Prep_Unit_24", 1, 10)], 30))

# ---- Week 5 · the notebook, and one night of lookups ----
W5 = [
    ("All sim misses, cold", r"^", "Your misses from Sims #1–#5, the newest first. Redo them below without looking at the old answer; anything missed twice comes back on the twice-missed night.",
     [],
     quiz("Exam_Prep_Module_III_Practice_Exam", 1, 20)),
    ("250, 220 and 314 misses", r"^(Table\s+)?(250|220|314)\.", "Your grounding, load-calc and box-fill misses. For each one you miss again, read the whole section in the 2020 book, not just the line. Then the one whole dwelling calculation written out under them.",
     [],
     mix("Art 250 · the grounding electrode conductor", [quiz("B&G_Art_250", 76, 87), quiz("B&G_Art_250", 92, 99)], 30)),
    ("Chapter 9, voltage drop and 310 misses", r"^(Table\s+)?(310\.|Chapter 9|Ch\.? 9|Annex|Table [1458]\b)", "Your conduit-fill, voltage-drop and ampacity misses, then the four problems written out under them.",
     [],
     pool_quiz("Art 310 · 20 timed", [("310", 20)], 30)),
    ("240, 430, 440 misses", r"^(Table\s+)?(240|430|440|450)\.", "Your overcurrent, motor and air-conditioning misses, then one whole motor circuit written out under them.",
     [],
     quiz("Exam_Prep_Module_III_Practice_Exam", 21, 40)),
    ("Twice-missed, and theory", r"^", "Whatever you have missed twice comes first. Then the theory questions: 20 of the 70 are theory, the biggest block on the exam.",
     [], quiz("Theory_Final_Exam", 21, 40)),
]
for i, (title, redo, what, steps, q) in enumerate(W5):
    add(D(2026, 12, 7) + dt.timedelta(days=i), "notebook", title, redo=redo, what=what, steps=steps, quiz=q)
# Sat Dec 12: the last night, and the one that falls off if another night is lost
add(D(2026, 12, 12), "study", "Chapters 7 and 8 · emergency systems, fire alarm, where the rest lives",
    video=[vid("23UNEC2Article700", 0, sec("23UNEC2Article700", "700.12"), "Art 700 to 700.12: tests, transfer equipment, wiring kept apart"), vid("23UNEC2Article760", 0, None, "Art 760 fire alarm")], pages=[],
    steps=["Six of the seventy are Articles 700–830. In the 2020 book find, by the index and without the contents page: 700.10(B), 700.12, 701.12, 702.5, 725.121, 725.136, 760.41, 760.121, 800.24, 810.21. Mike's video is the 2023 Code: where a number differs, yours is the 2020 one in the book.",
      "Read the scope (.1) of 700, 701, 702, 725, 760, 770, 800, 810, 820: one line each, so a question names its article."],
    drill=drill(4, 4), quiz=pool_quiz("Art 700–830 · 20 timed", [("700-708", 10), ("720-830", 10)], 30))

# ---- the Sunday sims: Mike's two mixed exams, four in Maryland's own shape ----
def md_mix(k, theory):
    """70 questions in the bulletin's proportions, from the pools; nothing shared with any other night"""
    parts = list(theory)
    for block, n in [("100", 2), ("110", 2), ("210", 3), ("215-225", 3), ("230", 3), ("240", 3), ("250", 4),
                     ("300", 2), ("310", 2), ("312-314", 1), ("320-330", 1), ("332-356", 3), ("358-374", 1), ("376-398", 2),
                     ("400-411", 2), ("422-427", 1), ("430-450", 3),
                     ("500-525", 2), ("530-547", 1), ("550-590", 1), ("600-675", 1), ("680-695", 1), ("700-708", 3), ("720-830", 3)]:
        parts += ranges(take(block, n, fresh=True, strict=k >= 3))
    assert sum(p["to"] - p["from"] + 1 for p in parts) == 70, sum(p["to"] - p["from"] + 1 for p in parts)
    return mix(f"Maryland mix {k}", parts, 210)
SIM_STEPS = lambda mins, n=70: [
    "Start by 9 am. " + ("Four hours" if mins == 240 else "3½ hours") + " on the clock, 2020 code book only, phone face down.",
    f"Checkpoints: {n} questions in {mins} minutes is {mins / n:.1f} minutes each. At 60 min you have answered {round(60 * n / mins)}; at 120 min, {round(120 * n / mins)}. Behind that, best-guess the flagged ones and move. No scheduled break; the clock runs if you leave the room.",
    "Grade when time is called, not before. Then read every miss; press Rewatch where it offers one. Theory misses first: open the Exam Prep unit the reference names and work that example on paper. Review stops at 60 min: the misses are in the notebook, and the notebook nights redo them."]
def theory_fresh():
    seen = Seen(list(USED) + RESERVED); cand = []
    for n in range(41, 91):
        x = ("Theory_Final_Exam", n)
        if x in USED or seen.has(x): continue
        seen.add(x); cand.append(x)
    # the theory nights use up some of that wording; the rest comes one at a time from Mike's
    # unit banks, round the units the exam leans on, until there are forty
    units = [12, 14, 15, 17, 20, 21, 24, 25, 13, 16, 22]; i = 0
    while len(cand) < 40 and i < 400:
        k = "Theory_Unit_%d" % units[i % len(units)]; i += 1
        qs = [(k, q["n"]) for q in Q[k]["questions"]]
        for x in qs[len(qs) // 2:] + qs[:len(qs) // 2]:
            if x in USED or x in cand or seen.has(x): continue
            seen.add(x); cand.append(x); break
    assert len(cand) >= 40, len(cand)
    cand = cand[:40]
    return cand[0:40:2], cand[1:40:2]
_T1, _T2 = theory_fresh(); USED.update(_T1 + _T2)
_B1 = md_mix(3, ranges(_T1)); _B2 = md_mix(4, ranges(_T2))   # the benchmarks draw first: they get the unseen questions
SIMS = [
    (D(2026, 11, 8), "Sim #1 · baseline", quiz("Simulated_Exams_Exam_A"), 240, "Mike's Exam A, 100 questions, 4 hours. Whatever the score, it is the starting line. On paper, note the clock at every tenth question: your real pace, from day one."),
    (D(2026, 11, 15), "Sim #2 · Maryland shape", md_mix(1, [quiz("Exam_Prep_Module_I_Practice_Exam", 1, 20)]), 210, "70 questions in PSI Maryland's own proportions, 3½ hours. 49 right passes the real one. Twenty of them are theory, mixed in with the rest."),
    (D(2026, 11, 22), "Sim #3", quiz("Simulated_Exams_Exam_B"), 240, "Mike's Exam B, 100 questions, 4 hours: the one code-wide stress test. Heavier on Chapters 5–8 than Maryland is."),
    (D(2026, 11, 29), "Sim #4 · Maryland shape", md_mix(2, [quiz("Exam_Prep_Module_I_Practice_Exam", 21, 40)]), 210, "70 questions, 3½ hours, Maryland's proportions."),
    (D(2026, 12, 6), "Sim #5 · benchmark 1", _B1, 210, "Benchmark 1, in the exam's shape. 80 or better (56 of 70): on track. 74–79: sit it and taper. Under 72 (50): this score alone moves the date, today, while a reschedule is still free."),
    (D(2026, 12, 13), "Sim #6 · benchmark 2", _B2, 210, "Benchmark 2, same shape. Both benchmarks 80 or better: sit it. Both 74–79: sit it; Mike's questions run harder than PSI's. Either under 72: the holding weeks below, and the date moves."),
]
for day, title, q, mins, note in SIMS:
    add(day, "sim", title, quiz=q, minutes=mins, note=note, steps=SIM_STEPS(mins, sum(p["to"] - p["from"] + 1 for p in q["mix"]) if "mix" in q else len(Q[q["key"]]["questions"])))

# ---- exam week, and the holding weeks if PSI's date comes later ----
for i, (title, steps) in enumerate([
    ("Taper, one hour", []),
    ("Taper, one hour", []),
    ("Taper, one hour", ["Call PSI once: arrival time, what ID they want. The bulletin gives an on-screen calculator and nothing else: use the computer's calculator on every quiz from today."]),
    ("Taper, one hour", ["Pack: the 2020 NEC, tabbed with permanent plastic tabs only (no Post-it flags, no paper inserts, nothing written in it, nothing loose), two forms of ID with the name on the application, the PSI confirmation."]),
    ("Night before", ["Sim Exams book Ch 4 (printed p59–62). Nothing else. No swim in the morning, or a short easy one done two hours before the slot. In bed early."]),
    ("Exam day", ["Breakfast. Arrive 30 minutes early. Read every question twice before touching the book. Flag the long ones and come back. 49 right is a pass."]),
]):
    add(D(2026, 12, 14) + dt.timedelta(days=i), "taper", title, steps=steps)
# PSI approval can run past mid-December. Until the date is in hand, nothing is lost:
# a Sunday sim and an hour a night of drill and redo, from banks not yet touched.
HOLD_SIMS = {D(2026, 12, 20): ("NEC_Vol_1_Final_Exam_A", 240), D(2026, 12, 27): ("B&G_Final_Exam_A", 240), D(2027, 1, 3): ("NEC_Vol_1_Final_Exam_B", 240), D(2027, 1, 10): ("B&G_Final_Exam_B", 240)}
OFF_DAYS = {D(2026, 12, 24): "Christmas Eve", D(2026, 12, 25): "Christmas", D(2026, 12, 31): "New Year's Eve", D(2027, 1, 1): "New Year's Day"}
hold_q = [quiz("Exam_Prep_Module_II_Practice_Exam", lo, lo + 19) for lo in (21, 41, 61, 81)] + [quiz("NEC_Vol_2_Final_Exam_A", lo, lo + 19) for lo in range(1, 100, 20)] + [quiz("NEC_Vol_2_Final_Exam_B", lo, lo + 19) for lo in range(1, 100, 20)] + [quiz("Exam_Prep_Module_IV_Practice_Exam", 1, 20)]
d = D(2026, 12, 20)
while d <= D(2027, 1, 10):
    if d in HOLD_SIMS:
        key, mins = HOLD_SIMS[d]
        add(d, "sim", "Holding sim", quiz=quiz(key), minutes=mins, note="Only if PSI has not given you a date yet. Same conditions, same clock.", steps=SIM_STEPS(mins))
    elif d in OFF_DAYS:
        add(d, "taper", OFF_DAYS[d] + " · off", steps=["Day off. The plan says so."])
    else:
        add(d, "notebook", "Holding week · about an hour", redo=r"^", redo_max=10, redo_sort="twice", what="Until PSI gives a date: ten of the misses still red, then twenty timed questions. No new material; the book does not get thicker.",
            drill_note="Ten sections from the Missed questions list, book shut to start, 60 seconds each to find.", quiz=hold_q.pop(0))
    d += dt.timedelta(days=1)

days.sort(key=lambda x: x["day"])

# ---------------- THE NIGHT AS HE REALLY STUDIES IT (2026-11-19) ----------------
# Four nights running he had to stop studying and ask: a problem set the card named but did not show, a
# figure question with no figure, a video labelled 54 minutes that takes him 67 (so he stopped before the
# pull boxes and the quiz asked them), and whether to skip the lookup drill at 8:45 after the gym.
# Everything here is laid over the days after they are dealt, so no question changes hands and what was
# sat stays what it was. THE CHECK below refuses a plan that brings any of the four back.
DAY = {d["day"]: d for d in days}
PACE = 1.2   # seconds of video he gets through per second of evening, pauses included; measured Nov 16-18
# 1. No lookup drill on a weeknight that has a video. The drills are his main work on Chapters 5-8, so none
#    is dropped: each goes, with its own questions and its own score key, to a night that has the room.
#    The five he skipped (written Nov 11, 16, 17, 18, 19) go to the holding weeks.
DRILL_TO = {"2026-11-20": "2026-12-07", "2026-11-23": "2026-12-08", "2026-11-24": "2026-12-09", "2026-11-25": "2026-12-10", "2026-11-27": "2026-12-11",
            "2026-11-30": "2026-12-14", "2026-12-01": "2026-12-15", "2026-12-02": "2026-12-16", "2026-12-03": "2026-12-17", "2026-12-04": "2026-12-17",
            "2026-12-05": "2026-12-21", "2026-11-11": "2026-12-22", "2026-11-16": "2026-12-23", "2026-11-17": "2026-12-26", "2026-11-18": "2026-12-28", "2026-11-19": "2026-12-29"}
for src, dst in DRILL_TO.items():
    assert "mix" in DAY[src]["drill"] and dst > src and DAY[dst]["kind"] in ("notebook", "taper"), (src, dst)
    DAY[src]["drill_at"] = dst
    DAY[dst].setdefault("drills_in", []).append(src)
    DAY[dst].pop("drill_note", None)
# 2. What a night left behind gets a night of its own, and the card says which.
CARRY_FROM = 3200   # he stopped the box fill video at 53:52 (3232 s); the stretch starts half a minute before
DAY["2026-11-23"]["carry"] = [{"day": "2026-11-19", "from": "Thu Nov 19", "say": "the last 23 minutes of the box fill video and the rest of its 20 questions",
                               "video": [vid(U2, CARRY_FROM, None, "Pull boxes: 8× for a straight pull, 6× for angle and U pulls, the distance between raceways holding the same conductor")], "quiz": True}]
assert round((dur(U2) - CARRY_FROM) / 60 / PACE) == 23
DAY["2026-11-19"]["carried_to"] = "2026-11-23"
DAY["2026-12-05"]["carry"] = [{"day": "2026-11-12", "from": "Fri Nov 13", "say": "the Ohm's and Watt's law quiz that was never taken", "quiz": True}]
DAY["2026-11-12"]["carried_to"] = "2026-12-05"
# 2b. FRI NOV 20 DID NOT LAND (2026-11-20). He sat down to it at the shop at four, the video put him to sleep, and
#     reading the rules cold did not teach him the lighting load: he could not find the 3 VA in his book until he
#     was told 220.14(J), because Mike says 220.41. Nothing was graded. So the lighting load, the one rule with
#     three steps, is watched on Tue Nov 24 (12 minutes: 27:23 to 39:00, where Mike works it), and the twenty
#     questions go to Tue Dec 8, the night that already redoes 220 misses, with every rule written above them under
#     its 2020 number. That night redoes twenty fewer misses to hold the same length.
DAY["2026-11-24"]["carry"] = [{"day": "2026-11-20", "from": "Fri Nov 20", "say": "the 12 minutes of the dwelling video that work the lighting load", "vsay": "the lighting load, worked on video",
                               "video": [vid(U6, 1643, 2340, "The lighting load, worked: 3 VA a square foot, then the 35%")],
                               "steps": ["He teaches from the 2023 book. When he says 220.41, open 220.14(J); when he says Table 220.45, open Table 220.42. Both are highlighted in your book already.",
                                         "Three steps, the same for every house. One: square feet × 3 VA, plus 1,500 VA for each of the two small-appliance circuits, plus 1,500 VA for the laundry circuit (220.52). Two: Table 220.42, the first 3,000 VA counts in full and the rest at 35%. Three: add those two.",
                                         "A 2,000 sq ft house: 6,000 + 3,000 + 1,500 = 10,500 VA. First 3,000 in full; the other 7,500 × 0.35 = 2,625. 3,000 + 2,625 = 5,625 VA."]}]
DAY["2026-12-08"]["carry"] = [{"day": "2026-11-20", "from": "Fri Nov 20", "say": "the 20 dwelling load questions that were never taken", "quiz": True,
                               "steps": ["Book open at Article 220. Every question is one of these rules used once; all of them are on the pages you highlighted on Nov 20.",
                                         "Lighting, 220.14(J) and Table 220.42: square feet × 3 VA, plus 3,000 VA for the two small-appliance circuits, plus 1,500 VA for the laundry. The first 3,000 VA in full, the rest at 35%.",
                                         "Appliances, 220.53: four or more fastened in place count at 75% of their total; three or fewer count in full. Four that add up to 8,000 VA count as 6,000 VA.",
                                         "Dryer, 220.54: 5,000 W or the nameplate, whichever is larger. A 4.5 kW dryer counts as 5 kW; a 6 kW dryer counts as 6 kW.",
                                         "Range, Table 220.55, Column C: one range over 8¾ kW and up to 12 kW is 8 kW. Over 12 kW, Note 1 adds 5% for each kW over 12, and half a kW or more counts as a whole one. A 14 kW range: 2 over, 8 × 1.10 = 8.8 kW. A 17.5 kW range: 5.5 over counts as 6, 8 × 1.30 = 10.4 kW.",
                                         "Oven and cooktop, Note 4 under Table 220.55: one wall oven or one cooktop counts at its nameplate. A cooktop and up to two wall ovens on one circuit in the same room: add the nameplates and treat the total as one range. A 6 kW cooktop and two 4 kW ovens are one 14 kW range, 8.8 kW.",
                                         "Air conditioning against heat, 220.60: count only the larger. Heat counts in full (220.51). A/C in VA is amperes × volts: 25 A at 240 V is 6,000 VA, so against 10 kW of heat you count the 10 kW."]}]
DAY["2026-11-20"]["carried_to"] = "2026-12-08"
# 2c. SAT NOV 21: THE QUIZ WAS TAKEN (12 of 12), THE VIDEO AND THE DRILL WERE NOT (2026-11-21). The video is 100
#     minutes and Tuesday's twenty questions are all Unit 17, so it has to be seen by then, and neither Monday nor
#     Tuesday had 83 minutes. The captions say where the questions come from: nonlinear loads 45:25 to 56:40, then
#     frequency, phase and peak against effective 75:45 to 98:08. The first 45 minutes are history and rectifiers
#     and 56:40 to 75:45 is drives and power quality; none of Tuesday's twenty is drawn from either (five questions
#     elsewhere in the bank cite 17.2, in the theory unit quiz he took before this plan and the theory final). So Tuesday
#     watches those two parts (28 minutes at his pace) ahead of its own power factor video. To make the room,
#     Tuesday's series-parallel video goes to Wed Dec 2 and the lighting load stretch from 2b goes to Fri Nov 27.
#     The drill goes to Thu Nov 26, the one night that week with no video.
DAY["2026-11-27"]["carry"] = DAY["2026-11-24"].pop("carry")
_u16 = [v for v in DAY["2026-11-24"]["video"] if v["id"] == "ETC6U16"]
assert len(_u16) == 1 and len(DAY["2026-11-24"]["video"]) == 2
DAY["2026-11-24"]["video"] = [v for v in DAY["2026-11-24"]["video"] if v["id"] != "ETC6U16"]
DAY["2026-11-24"]["title"] = "Theory IV · alternating current, power factor"
DAY["2026-11-24"]["carry"] = [{"day": "2026-11-21", "from": "Sat Nov 21", "say": "the two parts of the alternating current video that Tuesday's questions come from", "vsay": "the two parts of the alternating current video tonight's questions come from",
                               "video": [vid("ETC7U17", 2725, 3400, "Nonlinear loads: the current waveform does not follow the shape of the voltage"),
                                         vid("ETC7U17", 4545, 5888, "Frequency, in phase and out of phase, then peak against effective (RMS)")],
                               "steps": ["Watch these two before tonight's questions; all twenty come from them. The rest of that video is history and variable-speed drives; none of the twenty asks about it.",
                                         "Peak = effective × 1.414. Effective (RMS) = peak × 0.707. A 120 V circuit peaks at 120 × 1.414 = 170 V; 170 × 0.707 = 120.",
                                         "Three one-liners he does not say in these two parts. Nonlinear loads make harmonics: waveforms at a multiple of the 60 Hz fundamental. Voltage is always the reference waveform. In a purely capacitive circuit the current leads the voltage by up to 90°; in a purely inductive one it lags."]}]
DAY["2026-11-21"]["carried_to"] = "2026-11-24"
DAY["2026-11-24"]["quiz_gate"] = "carry"   # the twenty come from the carried parts, so they may be taken before the power factor video
DAY["2026-11-24"]["pages"] = DAY["2026-11-21"]["pages"] + [p for p in DAY["2026-11-24"]["pages"] if p["what"] != "Unit 16"]
assert len(DAY["2026-11-24"]["pages"]) == 2
DAY["2026-11-24"]["steps"] = ["Order tonight: the two alternating current parts, then the twenty questions while it is fresh, then the power factor video. Its formulas: PF = W ÷ VA; VA = E × I, × 1.732 for three-phase. Its questions come Saturday."]
DAY["2026-12-02"]["carry"] = [{"day": "2026-11-24", "from": "Tue Nov 24", "say": "the 14-minute series-parallel video", "vsay": "series-parallel circuits",
                               "video": _u16, "steps": ["Moved off Tue Nov 24 to make room there. In the book: Exam Prep p.71–72 (printed 51–52), Unit 16."]}]
DAY["2026-11-21"]["drill_at"] = "2026-11-26"
DAY["2026-11-26"].setdefault("drills_in", []).append("2026-11-21")
# 3. Minutes that are true. A question that is a whole calculation gets two minutes; a reading night says how
#    long the reading is; a notebook night redoes only as many misses as the night holds.
for _day, _m in {"2026-12-01": 2, "2026-12-04": 2, "2026-12-07": 2, "2026-12-10": 2}.items(): DAY[_day]["minq"] = _m
for _day, _m in {"2026-11-23": 25, "2026-11-26": 30}.items(): DAY[_day]["read_min"] = _m
for _day, _m in {"2026-12-05": 36, "2026-12-07": 26, "2026-12-08": 8, "2026-12-09": 26, "2026-12-10": 22, "2026-12-11": 30}.items(): DAY[_day]["redo_max"] = _m
DAY["2026-12-07"]["redo_sort"] = "new"; DAY["2026-12-11"]["redo_sort"] = "twice"
# 4. Exam week is rows to press, like every other night: twenty of the misses, then a drill.
for _day, _re, _sort, _what in [
        ("2026-12-14", r"^", "new", "Sunday's benchmark misses come first. No new material this week."),
        ("2026-12-15", THEORY_RE, "twice", "Theory tonight. What you have missed twice comes first."),
        ("2026-12-16", r"^", "twice", "Any article. What you have missed twice comes first.")]:
    DAY[_day].update(redo=_re, redo_max=20, redo_sort=_sort, what=_what)
DAY["2026-12-16"]["tick_name"] = "Call PSI"
DAY["2026-12-17"]["tick_name"] = "Pack the bag"
# 7. THE SIM IS SAT IN TWO PASSES (2026-11-19). Sim #2 was 46 of 70, three short of 49, graded with 45 of its
#    210 minutes unused; 16 of the 23 wrong answers had been given in under two minutes, without the book.
#    Sim #1 was graded with 30 blanks and 91 minutes left. The points he is missing are on the clock he hands
#    back. From Sim #3 on the card says how to sit it, and the app has the mark and the second pass it names
#    (quizBlock in index.html). Laid over the sims still to come; the two already sat keep their words.
def SIM_STEPS2(mins, n):
    first = round(mins * 2 / 3 / 5) * 5
    return [
        "Start by 9 am. " + ("Four hours" if mins == 240 else "3½ hours") + " on the clock, 2020 code book only, phone face down. No scheduled break; the clock runs if you leave the room.",
        f"First pass, done by the {first}-minute mark: answer all {n}. Any answer you did not check in the book, tap ⚑ under it and keep moving. Past 3 minutes on one question: best guess, tap ⚑, next. Never leave a blank.",
        f"Second pass, the last {mins - first} minutes: tap Second pass at the top. It shows only what you marked. Open the book on each one, code lookups first, calculations after. Tap ⚑ again when the book agrees with your answer.",
        "Do not grade while the clock has time and marks are left. Sim #2 was 46 of 70, three short of passing, graded with 45 minutes unused. 16 of its 23 wrong answers were given in under two minutes.",
        "After grading, read every miss and press Rewatch where it offers one. Mike writes to the 2023 code and your exam is the 2020: a miss on a rule that changed between them says so. Review stops at 60 min; the redo nights bring the misses back."]
# 9. WHAT SUNDAY SHOWED (2026-11-20). He asked for each Sunday sim to be read that evening and the week adjusted
#    from it. simreview.py reads the graded sim out of his record and writes one short note per sim into
#    simnotes.json, keyed by the next study night; it is laid on that night's card as `coach`. This is the only
#    thing the unattended Sunday run may change: no question, video, minute or row moves because of it.
import os as _os
SIMNOTES = json.load(open("simnotes.json", encoding="utf-8")) if _os.path.exists("simnotes.json") else {}
# 2026-11-27: three nights that were not sat are drawn again from Mon Nov 30 (section 11); a note is keyed by
# the written night whose card is drawn next after the sim, so "before it" is measured from where it is drawn.
NOT_BEFORE = {"2026-11-23": "2026-11-30", "2026-11-25": "2026-11-30", "2026-11-26": "2026-11-30"}
for _day, _n in SIMNOTES.items():
    assert _day in DAY and DAY[_day]["kind"] != "sim", "simnotes.json: %s is not a study night" % _day
    assert _n.get("sim") in DAY and DAY[_n["sim"]]["kind"] == "sim" and _n["sim"] < NOT_BEFORE.get(_day, _day), "simnotes.json: %s names no sim before it" % _day
    assert isinstance(_n.get("text"), str) and 20 <= len(_n["text"]) <= 480, "simnotes.json: the note for %s must be 20 to 480 characters" % _day
    DAY[_day]["coach"] = {"sim": _n["sim"], "text": _n["text"]}
# 8. THE SEAT (2026-11-19). PSI's "Your Application was received" email for MD Journey Electrician is dated
#    Nov 17 and allows ten business days to approve: Nov 18, 19, 20, 23, 24, 25, 27, 30, Dec 1, Dec 2.
#    The plan's exam day is Sat Dec 19 and a December Saturday fills, so the night the ten days run out says so.
#    2026-11-27: approved Nov 23 and booked Nov 27 (section 11), so that night carries no note.
for d in days:
    if d["kind"] == "sim" and d["day"] >= "2026-11-22":
        q = d["quiz"]
        d["steps"] = SIM_STEPS2(d["minutes"], sum(x["to"] - x["from"] + 1 for x in q["mix"]) if "mix" in q else len(Q[q["key"]]["questions"]))
# 10. SIM #3 IS THE EXAM, IN LENGTH AND IN WEIGHT (2026-11-22). He opened it at seven in the evening, short of
#     sleep, saw 100 questions and four hours and said he had wanted a sim exam whose score he can hold against
#     the real one: 70 questions, 3½ hours, PSI's weights. So tonight is PSI's outline exactly: theory 20,
#     Articles 100-285 20, wiring methods 12, equipment 6, special occupancies 4, special equipment 2, Chapters 7
#     and 8 6. Exam B gives 56 of them. It has only ten theory questions, so ten more come from the theory final,
#     ones this plan asks nowhere else and whose wording nothing else in the plan repeats; and four on Articles
#     100-285 come from the pools' leftovers, drawn after every other night has been dealt, so no other night
#     changes. Left out of Exam B first: the questions citing an article the 2020 book does not have (Q19, Q24,
#     Q49) and the two on 820.154, which the 2020 book moved. Exam B stays reserved whole; the 44 of it not asked
#     tonight are asked nowhere else.
_B56 = (list(range(1, 11))                                                         # theory, all ten
        + [30, 34, 39, 42, 43, 44, 48, 58, 61, 66, 73, 77, 81, 94, 99, 100]        # Articles 100-285, sixteen of its seventeen
        + [25, 26, 45, 47, 55, 64, 68, 74, 76, 91, 92, 93]                         # 300-398 and Chapter 9
        + [13, 14, 54, 60, 67, 96] + [32, 53, 65, 84] + [28, 37]                   # 400-490, 500-590, 600-695
        + [22, 59, 69, 71, 83, 88])                                                # 700-830
assert len(_B56) == len(set(_B56)) == 56 and not set(_B56) & {19, 24, 49, 21, 46}
assert DAY["2026-11-22"]["quiz"] == {"key": "Simulated_Exams_Exam_B"} and DAY["2026-11-22"]["minutes"] == 240
_seen = Seen(list(USED) + RESERVED); _th = []
for _n in (59, 60, 62, 85, 83, 82, 43, 42, 46, 47, 99, 100, 91, 96, 97, 98, 94, 93, 92, 95, 16, 15, 48):   # the theory final, calculations first; never the Unit 17 ones Tuesday teaches
    _x = ("Theory_Final_Exam", _n)
    if len(_th) == 10 or _x in USED or _seen.has(_x): continue
    _seen.add(_x); _th.append(_x)
assert len(_th) == 10, _th
USED.update(_th)
_wp = take("250", 2, fresh=True, strict=False) + take("230", 1, fresh=True, strict=False) + take("210", 1, fresh=True, strict=False)
_b = lambda ns: [("Simulated_Exams_Exam_B", n) for n in ns]
DAY["2026-11-22"]["quiz"] = mix("Maryland mix · Exam B", ranges(_b(_B56[:10]) + sorted(_th) + _b(sorted(_B56[10:])) + sorted(_wp)), 210)
assert sum(x["to"] - x["from"] + 1 for x in DAY["2026-11-22"]["quiz"]["mix"]) == 70
DAY["2026-11-22"]["minutes"] = 210
DAY["2026-11-22"]["title"] = "Sim #3 · Maryland shape"
DAY["2026-11-22"]["note"] = ("70 questions in PSI Maryland's own proportions, 3½ hours. 49 right passes the real one. Twenty of them are theory, mixed in with the rest. "
                             "56 are from Mike's Exam B; ten theory and four code questions come from his other books to fill PSI's weights.")
DAY["2026-11-22"]["steps"] = SIM_STEPS2(210, 70)
DAY["2026-11-22"]["steps"][0] = "3½ hours on the clock, 2020 code book only, phone face down. No scheduled break; the clock runs if you leave the room. Tired is fine: tonight the job is the two passes, not the score."

# 11. THE SEAT IS BOOKED: WED DEC 23, 1:00 PM, PSI ROCKVILLE (2026-11-27). Four days after the plan's old exam
#     day, and three nights of Thanksgiving week were not sat: Mon Nov 23, Wed Nov 25, Thu Nov 26 (Tue Nov 24 and
#     Fri Nov 27 were). Week 5's notebook nights redo the misses those three make, so they cannot wait until
#     after it: they are drawn first, Mon Nov 30 to Wed Dec 2 (not_before: the page lays them there and walks
#     every later night three nights on, sims staying on their Sundays). Sat Nov 28 stays where it is; Sunday's
#     sim asks its transformer video. The last written night, Chapters 7 and 8, now lands Wed Dec 16. After it:
#     three review nights (Dec 17 to 19: ten misses, the timed questions that were dealt for the holding weeks,
#     the lookup drills that had no night), PSI's own practice test Sun Dec 20 at the real hour, pack on
#     Monday, nothing on Tuesday. The holding weeks are gone: there is a date. Nothing is dealt here; every
#     question below was handed out above. Of the five drills he skipped in weeks 1 and 2, Art 300 and Art
#     500-525 get a night; the other three (written Nov 17, 18, 19) are asked on no night, as before.
for _x, _to in NOT_BEFORE.items(): DAY[_x]["not_before"] = _to
_hq = [DAY[_x]["quiz"] for _x in ("2026-12-21", "2026-12-22", "2026-12-23")]
assert [(_q["key"], _q["from"], _q["to"]) for _q in _hq] == [("Exam_Prep_Module_II_Practice_Exam", lo, lo + 19) for lo in (21, 41, 61)]
# Mike's Module II practice exam is written to the 2023 code: what cites an article or a section the 2020 book lacks is left out
_m2 = [("Exam_Prep_Module_II_Practice_Exam", n) for n in range(21, 81)]
_m2 = [x for x in _m2 if (art_of(QN[x]) in ART2020 or QN[x]["ref"].startswith("90.")) and x not in NOT2020 and not _new2023(x)]
assert len(_m2) == 59, len(_m2)   # Q52 cites Article 722, which the 2020 book does not have
_rq = [mix("Code-wide · %d timed" % len(part), ranges(part), round(len(part) * 1.5)) for part in (_m2[:20], _m2[20:40], _m2[40:])]
days[:] = [d for d in days if d["day"] < "2026-12-14"]
for _x in [k for k in DAY if k >= "2026-12-14"]: del DAY[_x]
for d in days:
    if d.get("drill_at", "") >= "2026-12-14": del d["drill_at"]
_n0 = len(days)
add(D(2026, 12, 14), "notebook", "Review · your newest misses", redo=r"^", redo_max=10, redo_sort="new", quiz=_rq[0],
    what="Your newest misses first, then timed questions from all over the book. No new material from here on.",
    steps=["From tonight every calculation goes through the computer's calculator: PSI gives you one on the screen and nothing else.",
           "Open your PSI account (test-takers.psiexams.com/mdelec, Tests) and see that the practice test you paid for is listed. Do not start it: it is one attempt, and it is Sunday's."])
add(D(2026, 12, 15), "notebook", "Review · theory misses", redo=THEORY_RE, redo_max=10, redo_sort="twice", quiz=_rq[1],
    what="Theory tonight, what you have missed twice first. Then timed questions from all over the book.")
add(D(2026, 12, 16), "notebook", "Review · what you have missed twice", redo=r"^", redo_max=10, redo_sort="twice", quiz=_rq[2],
    what="Any article, what you have missed twice first. On the drills, say the article before you open the book. The last full night.")
add(D(2026, 12, 20), "taper", "PSI's own practice test · 1:00 pm",
    steps=["1:00 pm, the hour of the real exam, and the same morning Wednesday will have: sleep in, a real lunch, your one drink at 12:00, nothing at the desk.",
           "Log in at test-takers.psiexams.com/mdelec, Tests, and start the Journeyman Electrician Practice Test you bought with the booking. It is one attempt.",
           "Sit it like Wednesday: silence, the 2020 code book and nothing else, the computer's calculator, phone in another room. Two passes: answer everything and note what you did not check in the book, then go back to those with the book.",
           "When it ends, stop. Nothing else today. Write down the score and whatever it says about weak areas."],
    note="Last call on the date. PSI moves it free until 1:00 pm tomorrow, Mon Dec 21, at test-takers.psiexams.com/mdelec/manage or (855) 898-0715; after that the fee goes with it. "
         "If Dec 13 was 49 or better, you sit it Wednesday. Move it only if Dec 6 and Dec 13 were both under 50.")
add(D(2026, 12, 21), "taper", "Taper · a short night, then pack", redo=r"^", redo_max=15, redo_sort="twice",
    what="What you have missed twice comes first. Then pack.", tick_name="Pack the bag",
    steps=["Pack tonight: the 2020 NEC (permanent plastic tabs only; highlighting is fine; nothing written in it, nothing loose inside) and your driver's license. The name on it must match your PSI registration. Nothing else goes into the room."])
add(D(2026, 12, 22), "taper", "Night before",
    steps=["Ten minutes with the Sim Exams book, Ch 4 test-taking tips (printed p59–62). No questions tonight.",
           "Bag by the door: the 2020 NEC and your driver's license. No hard workout tonight or tomorrow morning. In bed early enough for eight hours."])
add(D(2026, 12, 23), "taper", "Exam day · 1:00 pm, PSI Rockville",
    steps=["Sleep in. A real lunch by 11:30. Your one energy drink at 12:00, finished before you walk in: nothing to eat or drink is allowed in the room.",
           "Be at 3206 Tower Oaks Blvd, Suite 400, Rockville by 12:30 with the 2020 NEC and your driver's license. PSI gives the seat away 15 minutes after 1:00, and the fee with it. Phone and everything else stay out of the room.",
           "First pass: answer all 70, flag every answer you did not check in the book, never leave a blank. Second pass: the book on every flag, code lookups first, calculations after. Use the whole 3½ hours.",
           "49 right is a pass, and the score shows when you finish. A few questions may be unscored trial ones: if one looks strange, best guess, flag, move on."])
for d in days[_n0:]: DAY[d["day"]] = d
days.sort(key=lambda x: x["day"])
# the drills whose night is gone, each with its own questions and its own score key. Art 300 goes to the Motors
# night, which lands on Sat Dec 5, three nights after the wiring methods reading; the mixed ones go last.
for _src, _dst in [("2026-11-11", "2026-12-02"), ("2026-11-30", "2026-12-14"), ("2026-11-16", "2026-12-14"), ("2026-12-01", "2026-12-15"), ("2026-12-03", "2026-12-15"),
                   ("2026-12-02", "2026-12-16"), ("2026-12-04", "2026-12-16"), ("2026-12-12", "2026-12-16"), ("2026-12-05", "2026-12-21")]:
    assert "mix" in DAY[_src]["drill"] and not DAY[_src].get("drill_at") and _dst > _src, (_src, _dst)
    DAY[_src]["drill_at"] = _dst
    DAY[_dst].setdefault("drills_in", []).append(_src)
for _src in ("2026-11-17", "2026-11-18", "2026-11-19"):
    assert not DAY[_src].get("drill_at"); DAY[_src]["drill_at"] = "unsat"   # on no night: the page shows a drill only where drill_at or drills_in puts it
DAY["2026-12-05"]["redo_max"] = 30   # the theory notebook was written for a Saturday and is drawn on Wed Dec 9: six fewer misses hold it to 1 h 45
assert DAY["2026-12-05"]["what"].startswith("Your theory misses from Sims #1 to #4")   # it was the night before benchmark 1 and is now three nights after it
DAY["2026-12-05"]["what"] = "Your theory misses from the sims and the theory nights, redone below. Twenty of the exam's seventy are theory."
# the sims still to come are sat like the real one: its hour, its silence, nothing on the desk
for _x in ("2026-11-29", "2026-12-06", "2026-12-13"):
    assert DAY[_x]["steps"][0].startswith("Start by 9 am. 3½ hours on the clock")
    DAY[_x]["steps"][0] = ("Start at 1 pm, the hour of the real exam (9 am if the afternoon is taken). 3½ hours on the clock, 2020 code book only, phone face down. "
                           "Silence, and nothing to eat or drink at the desk: PSI's room allows neither. No scheduled break; the clock runs if you leave the room.")
DAY["2026-12-06"]["note"] = "Benchmark 1, in the exam's shape. 56 or better (80%): on track for Dec 23. 49 to 55: a pass, keep going. Under 49: Dec 13 decides."
DAY["2026-12-13"]["note"] = ("Benchmark 2, same shape. 49 or better: you sit it on Dec 23; Mike's questions run harder than PSI's. "
                             "This one and Dec 6 both under 50: move the date into January. PSI moves it free until 1:00 pm Mon Dec 21.")

# 12. FRI NOV 27 STOPPED AFTER THE VIDEO (2026-11-27). He watched all of Unit 5, worked the first problem (right
#     set-up, 24 and 160 keyed as one number), then left for the gym and his mother's. The twenty questions were
#     not taken and the lighting load stretch was not watched. Every weeknight next week is full, so:
#     - the twenty go first on Sat Nov 28, the day after the video and the day before Sim #4. They are Table 8
#       lookups, not the formula, and the card says so;
#     - to hold Saturday inside its two hours its lookup drill goes to Sat Dec 12, after the motor nights it
#       looks things up for, and its two videos stop where their sections do: transformers at 44:04, the end
#       of the current rating (the old 47:00 stopped part-way into wye and delta, which no question here asks),
#       generators at 32:54, before the closing summary;
#     - the lighting load stretch goes to Tue Dec 8 (written Dec 4), three nights before its twenty questions.
assert not DAY["2026-11-27"].get("carried_to") and not DAY["2026-11-28"].get("carry") and not DAY["2026-12-04"].get("carry")
assert [c["day"] for c in DAY["2026-11-27"]["carry"]] == ["2026-11-20"]
DAY["2026-12-04"]["carry"] = DAY["2026-11-27"].pop("carry")
assert DAY["2026-11-27"]["quiz"] == {"key": "Exam_Prep_Unit_5", "from": 1, "to": 20}
DAY["2026-11-28"]["carry"] = [{"day": "2026-11-27", "from": "Fri Nov 27", "say": "the 20 questions that go with the voltage drop video", "quiz": True,
                               "steps": ["All twenty are read off Chapter 9, Table 8, open in front of you. None of them needs the voltage drop formula.",
                                         "Questions 1 to 9: find the wire size and read the circular mils column. Aluminum has the same circular mils as copper.",
                                         "Questions 10 to 13: the ohms per 1,000 ft, copper uncoated column. Take the stranded row unless the question says solid, and the aluminum column when it says aluminum.",
                                         "Questions 14 to 20, the resistance of a length: ohms per 1,000 ft × feet ÷ 1,000. 300 ft of 12 AWG stranded copper: 1.98 × 0.3 = 0.594 Ω."]}]
DAY["2026-11-27"]["carried_to"] = "2026-11-28"
_v = DAY["2026-11-28"]["video"]
assert [(v["id"], v["from"], v["to"]) for v in _v] == [("ETC8U24", 0, 2820), ("ETC8U22", 0, dur("ETC8U22"))]
_v[0]["to"] = 2644; _v[0]["say"] = "Unit 24 transformers, the first 44 minutes: ratios, kVA, primary and secondary current"
_v[1]["to"] = 1974; _v[1]["say"] = "Unit 22 generators, up to the closing summary"
assert "mix" in DAY["2026-11-28"]["drill"] and not DAY["2026-11-28"].get("drill_at")
DAY["2026-11-28"]["drill_at"] = "2026-12-09"
DAY["2026-12-09"].setdefault("drills_in", []).append("2026-11-28")

# 13. THE FORMULA GETS ITS QUESTIONS (2026-11-27). Unit 5 Q1-20, the only Unit 5 questions the plan dealt, are
#     Table 8 lookups. On Nov 27 he worked the card's four problems: the set-up was right every time and three
#     of the four came out wrong (24 and 160 keyed as one number, a 2 where three-phase wants 1.732, a guessed
#     circular mils where the size was the question, a slipped decimal). Q21-40 are those same problems, twenty
#     of them, and were on no night. They go into the three review nights' timed questions, 7, 7 and 6, inside
#     the minutes those nights had spare; nothing is taken off. A calculation is two minutes, so each night's
#     minq is the blend that makes the row's minutes true. Every answer was worked against Table 8 (2020).
for _x, _lo, _hi, _say in [
        ("2026-12-14", 21, 27, " Seven of tonight's 27 are voltage drop. One asks the resistance of a length: ohms per 1,000 ft × feet ÷ 1,000. The other six are 2 × K × I × D ÷ CM: K is 12.9 for copper and 21.2 for aluminum, CM is in Chapter 9, Table 8."),
        ("2026-12-15", 28, 34, " Seven of tonight's 27 are voltage drop: 2 × K × I × D ÷ CM, with 1.732 in place of the 2 when the question says three-phase and K 21.2 when it says aluminum."),
        ("2026-12-16", 35, 40, " Six of tonight's 25 are voltage drop. Five ask the wire size: the volts allowed are 3% of the circuit's voltage, CM = 2 × K × I × D ÷ those volts (1.732 for three-phase), then the first size in Table 8 that is at least that big. A motor's amperes come from Table 430.248. 250 kcmil is 250,000 circular mils.")]:
    _q = DAY[_x]["quiz"]; _n = sum(_p["to"] - _p["from"] + 1 for _p in _q["mix"])
    assert _q["name"] == "Code-wide · %d timed" % _n and not DAY[_x].get("minq"), (_x, _q["name"])
    used_range("Exam_Prep_Unit_5", _lo, _hi)
    _q["mix"].append({"key": "Exam_Prep_Unit_5", "from": _lo, "to": _hi})
    _k = _hi - _lo + 1
    _q["name"] = "Code-wide and voltage drop · %d timed" % (_n + _k)
    _q["minutes"] = round(_n * 1.5 + _k * 2)
    DAY[_x]["minq"] = round((_n * 1.5 + _k * 2) / (_n + _k), 2)   # 1.5 a lookup, 2 a calculation
    DAY[_x]["what"] += _say

# 14. SAT NOV 28 WAS NOT SAT (2026-11-29). He worked until seven and went out; Sunday's sim is sat at six in the
#     evening. Every night from Mon Nov 30 to Sat Dec 19 already holds a full night, so Saturday cannot be drawn
#     again whole. What it held goes to the nights that ask it, and lookup drills give way to theory (theory was
#     12 of 20 on Sim #3, code 40 of 50):
#     - the transformer video goes to the theory night that asks it (written Dec 5, drawn Wed Dec 9: eleven of
#       its twenty questions cite Unit 24). That night's Ohm's and Watt's law quiz moves to the Motors Saturday
#       (written Dec 2, drawn Sat Dec 5, the day before benchmark 1), and it redoes five fewer misses;
#     - the Motors Saturday gives up the Art 300 lookup drill to hold that quiz;
#     - Saturday's own twenty questions (Unit 20: power, power loss, efficiency, cost) go to the second theory
#       night (written Dec 11, drawn Tue Dec 15), which gives up the Art 320-356 lookup drill;
#     - on no night: the generators video (one question in the sims still to come cites Unit 22), Unit 5 Q1-20
#       (Table 8 lookups; Q21-40, on the review nights, read the same table) and those two lookup drills.
#     Nothing is re-dealt. Sim #4 asks one transformer question (Module I Q39) before the video is seen.
_s = DAY["2026-11-28"]
assert not _s.get("carried_to") and [v["id"] for v in _s["video"]] == ["ETC8U24", "ETC8U22"]
assert _s["quiz"] == {"key": "Exam_Prep_Unit_20", "from": 1, "to": 20}
_t = [v for v in _s["video"] if v["id"] == "ETC8U24"]
_s["video"] = [v for v in _s["video"] if v["id"] != "ETC8U24"]
_th = DAY["2026-12-05"]
assert [c["day"] for c in _th["carry"]] == ["2026-11-12"] and _th["redo_max"] == 30
assert sum(1 for _p in _th["quiz"]["mix"] for _n in range(_p["from"], _p["to"] + 1) if QN[(_p["key"], _n)]["ref"].startswith("Theory 24.")) == 11
_ohm = _th["carry"]
_th["carry"] = [{"day": "2026-11-28", "from": "Sat Nov 28", "say": "the transformer video", "vsay": "transformers: ratios, kVA, primary and secondary current",
                 "video": _t,
                 "steps": ["Watch it before tonight's twenty questions: eleven of them come from it.",
                           "Keep from it: a 4:1 transformer divides the voltage by 4 and multiplies the current by 4. Current = VA ÷ volts, and VA ÷ (volts × 1.732) for three-phase.",
                           "In the book: Exam Prep p.111–116 (printed 91–96), Unit 24."]}]
_th["redo_max"] = 25
_th["what"] += " The transformer video left from Sat Nov 28 comes first."
_m = DAY["2026-12-02"]
assert _m["drills_in"] == ["2026-11-11"] and [c["day"] for c in _m["carry"]] == ["2026-11-24"] and DAY["2026-11-11"]["drill_at"] == "2026-12-02"
del _m["drills_in"]
DAY["2026-11-11"]["drill_at"] = "unsat"
_m["carry"] = _m["carry"] + _ohm
assert DAY["2026-11-12"]["carried_to"] == "2026-12-05"
DAY["2026-11-12"]["carried_to"] = "2026-12-02"
_t2 = DAY["2026-12-11"]
assert _t2["drills_in"] == ["2026-11-27"] and not _t2.get("carry") and DAY["2026-11-27"]["drill_at"] == "2026-12-11"
del _t2["drills_in"]
DAY["2026-11-27"]["drill_at"] = "unsat"
_t2["carry"] = [{"day": "2026-11-28", "from": "Sat Nov 28", "say": "the 20 power questions from the theory night that was not sat", "quiz": True,
                 "steps": ["Power = volts × amperes for a heater or a lamp.",
                           "Power lost in a wire or at a terminal = I × I × R. 10 A through 0.5 Ω: 10 × 10 × 0.5 = 50 W.",
                           "Efficiency = output watts ÷ input watts: 900 W out of 1,000 W in is 90%. Asked for the input: output ÷ efficiency; then amperes = watts ÷ volts.",
                           "Cost = kilowatts × hours × the price of a kWh. 2,000 W for 5 hours a day for 30 days: 2 × 5 × 30 = 300 kWh, and at 10 cents that is $30. A year is 365 days."]}]
assert _t2["what"].startswith("Whatever you have missed twice comes first. Then the theory questions")
_t2["what"] = "Three things tonight, all theory or your own misses: the twenty power questions left from Sat Nov 28, what you have missed twice, and twenty more theory questions. 20 of the 70 are theory, the biggest block on the exam."
_s["carried_to"] = "2026-12-05"

# 15. THE POWER FORMULAS GET THEIR QUESTIONS BEFORE BENCHMARK 1 (2026-11-29, the evening of Sim #4: 54 of 70,
#     theory 14 of 20, code 40 of 50). Four of the six theory misses were Unit 20 (power loss twice, power
#     factor, apparent power) and his worksheets say why: "forgot power factor + power loss + power". He watched
#     the Unit 20 video on Tue Nov 24, whose card says its questions come Saturday; that Saturday was not sat,
#     section 14 put its twenty questions on Tue Dec 15, after both benchmarks, and Q21-32 (power factor,
#     apparent power, true power) were on no night at all. Benchmark 1 asks power factor three times. So:
#     - Sat Dec 5 (written Dec 2), the day before benchmark 1, holds Unit 20 Q1-10 (power, power loss) and the
#       nine of Q21-32 that neither benchmark repeats (Q21, Q24 and Q28 are worded as benchmark questions and
#       stay unseen), in place of the Ohm's and Watt's law quiz;
#     - that quiz, unchanged, goes back to a theory night: written Dec 11, drawn Tue Dec 15;
#     - Unit 20 Q11-20 (efficiency, cost) join the Chapters 7 and 8 night (written Dec 12, drawn Wed Dec 16),
#       the one night with minutes to spare.
#     A one-step theory calculation stays at a minute and a half: on Sim #4 his ran from 17 seconds to 1:53.
#     Nothing is re-dealt.
_s = DAY["2026-11-28"]; _m = DAY["2026-12-02"]; _t2 = DAY["2026-12-11"]; _c78 = DAY["2026-12-12"]
assert _s["quiz"] == {"key": "Exam_Prep_Unit_20", "from": 1, "to": 20} and len(Q["Exam_Prep_Unit_20"]["questions"]) == 32
_bm = [_tok((_p["key"], _n)) for _d in ("2026-12-06", "2026-12-13") for _p in DAY[_d]["quiz"]["mix"] for _n in range(_p["from"], _p["to"] + 1)]
def _in_bm(x):   # the wording, or the same numbers in nearly the same words (the rule Seen uses), is in a benchmark
    s, w, d = _tok(x)
    return any(t == s or (d == e and len(w & v) >= 0.6 * len(w | v) and difflib.SequenceMatcher(None, s, t).ratio() >= 0.88) for t, v, e in _bm)
_pf = [_n for _n in range(21, 33) if not _in_bm(("Exam_Prep_Unit_20", _n))]
assert _pf == [22, 23, 25, 26, 27, 29, 30, 31, 32], _pf
assert not any(_in_bm(("Exam_Prep_Unit_20", _n)) for _n in range(1, 21)) and not any(_in_bm((_p["key"], _n)) for _p in DAY["2026-11-12"]["quiz"]["mix"] for _n in range(_p["from"], _p["to"] + 1))
for _n in _pf: used_range("Exam_Prep_Unit_20", _n, _n)
_s["quiz"] = {"mix": ranges([("Exam_Prep_Unit_20", _n) for _n in list(range(1, 11)) + _pf]), "name": "Theory · power, power loss, power factor", "minutes": 29}
assert sum(_p["to"] - _p["from"] + 1 for _p in _s["quiz"]["mix"]) == 19
assert [c["day"] for c in _m["carry"]] == ["2026-11-24", "2026-11-12"] and [c["day"] for c in _t2["carry"]] == ["2026-11-28"]
_ohm = _m["carry"][1]
assert _ohm.get("quiz") and not _ohm.get("steps")
_m["carry"] = [_m["carry"][0],
               {"day": "2026-11-28", "from": "Sat Nov 28", "say": "the power, power loss and power factor questions from the theory night that was not sat", "quiz": True,
                "steps": ["You watched the power and power factor video on Tue Nov 24 and its questions never came, which is why these formulas were gone on Sim #4. Three formulas, nineteen questions.",
                          "Power: watts = volts × amperes. A 20 A heater at 240 V: 240 × 20 = 4,800 W.",
                          "Power lost in a wire or at a terminal = I × I × R. 10 A through 0.5 Ω: 10 × 10 × 0.5 = 50 W. Twice the current is four times the loss, which Mike's key calls 400 percent.",
                          "Power factor = watts ÷ VA, and VA = volts × amperes. A 180 W load drawing 2 A at 120 V: 180 ÷ 240 = 0.75, so 75%.",
                          "Turned around: VA = watts ÷ power factor (90 W at 75% is 120 VA; the VA is never smaller than the watts), and watts = VA × power factor (120 V × 10 A at 80% is 960 W). 20 kVA is 20,000 VA. Unity power factor is 100%."]}]
_ohm = dict(_ohm, steps=["Volts = amperes × ohms. Watts = volts × amperes, so amperes = watts ÷ volts.",
                         "From volts and ohms: watts = volts × volts ÷ ohms. 120 V across 10 Ω: 120 × 120 ÷ 10 = 1,440 W.",
                         "Power lost in a wire = its amperes × the volts dropped along it: 10 A with 3 V dropped is 30 W."])
_t2["carry"] = [_ohm]
assert DAY["2026-11-12"]["carried_to"] == "2026-12-02"
DAY["2026-11-12"]["carried_to"] = "2026-12-11"
assert _t2["what"].startswith("Three things tonight, all theory or your own misses: the twenty power questions left from Sat Nov 28")
_t2["what"] = "Three things tonight, all theory or your own misses: the Ohm's and Watt's law quiz left from Fri Nov 13, what you have missed twice, and twenty more theory questions. 20 of the 70 are theory, the biggest block on the exam."
_q = _c78["quiz"]
assert _q["name"] == "Art 700–830 · 20 timed" and sum(_p["to"] - _p["from"] + 1 for _p in _q["mix"]) == 20 and not _c78.get("minq")
_q["mix"].append({"key": "Exam_Prep_Unit_20", "from": 11, "to": 20})
_q["name"] = "Art 700–830 and theory · 30 timed"; _q["minutes"] = 45
_c78["steps"] = list(_c78["steps"]) + ["Ten of tonight's 30 questions are theory left from Sat Nov 28. Efficiency = output watts ÷ input watts: 900 W out of 1,000 W in is 90%. Asked for the input: output ÷ efficiency, then amperes = watts ÷ volts. Cost = kilowatts × hours × the price of a kWh: 2,000 W for 5 hours a day for 30 days is 2 × 5 × 30 = 300 kWh, $30 at 10 cents. A year is 365 days. A wire's wasted watts are I × I × R."]

# 16. WED DEC 2 IS OFF (2026-11-30). No later night has room for what it held (the wiring methods night written for
#     Thanksgiving), and the raceway fill night was 72 minutes of one video. Mon Nov 30 showed what that does: an
#     80-minute calculation video was half watched and its questions could not be answered. So Tue Dec 1 is re-cut:
#     - the video is two stretches, seen frame by frame (its captions stop at 30 minutes): Table 4 (50:40 to 60:55:
#       area, the 40% and 60% columns, trade size) and the first Annex C problem (64:50 to 67:10). The first half
#       hour reads cells off Tables 5 and 5A aloud;
#     - its quiz keeps ten of twenty: Table 5 (Q1-5) and Table 1 and the notes (Q16-20). Q6-15 read single cells off
#       Tables 5A and 8; the review nights' voltage drop questions read Table 8;
#     - the twenty wiring methods questions and the second half of Art 230 move onto it, because 300-398 is twelve
#       of the seventy and 100-285 is twenty;
#     - on no night: the 30-minute Art 300 reading and the Art 422-450 drill (Dec 5, 7 and 8 teach 422, 430, 440, 450).
#     The wiring methods night goes back to the Thanksgiving it was written for, like Nov 28: not sat, carried.
#     Nothing is re-dealt and no other night moves.
_w = DAY["2026-11-26"]; _r = DAY["2026-11-25"]
assert [(v["id"], v["from"], v["to"]) for v in _r["video"]] == [("23EPUnit1", 0, 4318)] and not _r.get("carry") and not _r.get("drills_in")
_r["video"] = [{"id": "23EPUnit1", "from": 3040, "to": 3655, "say": "Unit 1, Table 4: raceway area, the 40% and 60% columns, trade size"},
               {"id": "23EPUnit1", "from": 3890, "to": 4030, "say": "Unit 1, Annex C: how many wires of one size fit"}]
assert _r["quiz"] == {"key": "Exam_Prep_Unit_1", "from": 1, "to": 20}
_r["quiz"] = {"mix": [{"key": "Exam_Prep_Unit_1", "from": 1, "to": 5}, {"key": "Exam_Prep_Unit_1", "from": 16, "to": 20}], "name": "Chapter 9 · 10 timed", "minutes": 15}
assert len(_r["steps"]) == 1 and _r["steps"][0].startswith("The Chapter 9 notes that decide answers")
_r["steps"] = ["Tonight's ten questions are read straight off Chapter 9, open in front of you. Table 1: one wire 53%, two wires 31%, three or more 40%. Note 3: equipment grounds count, at their real size. Table 5: RHH or RHW with no outer cover is the row marked *."] + list(_r["steps"])
assert _w["drills_in"] == ["2026-11-21"] and DAY["2026-11-21"]["drill_at"] == "2026-11-26" and not _w.get("drill_at") and not _w.get("carry")
assert sum(_p["to"] - _p["from"] + 1 for _p in _w["quiz"]["mix"]) == 20
del _w["drills_in"]
DAY["2026-11-21"]["drill_at"] = "unsat"
_w["drill_at"] = "2026-11-25"
_r["drills_in"] = ["2026-11-26"]
_r["carry"] = [{"day": "2026-11-26", "from": "Thanksgiving", "say": "the 20 wiring methods questions", "quiz": True,
                "steps": ["Code book open. Find each answer before you click it, and highlight the section when you land on it.",
                          "They go in book order: eight from 300.5, two from 300.6, nine from Article 334, one from 336.10.",
                          "Every cable and raceway article is numbered alike: .10 uses permitted, .12 not permitted, .24 bends, .30 support."]}]
_w["carried_to"] = "2026-11-25"
del _w["not_before"]

# 17. TUE DEC 1: ONLY THE WIRING METHODS QUESTIONS (2026-12-01). He started at 11 pm and did row 1 (15 of 20, two
#     blank), nothing else; Wed Dec 2 is off. What Tuesday still held goes where it fits, and lookup drills give way:
#     - the raceway video's two stretches and its ten Chapter 9 questions go to the Chapter 9 notebook night
#       (written Dec 9, drawn Sat Dec 12), with the nipple and the Table 4 problems. That night already works an
#       Annex C count and a mixed-size trade size, so the other two of Tuesday's problems are not repeated. It
#       gives up its two lookup drills (Art 720-830: Wed Dec 16 is the Chapters 7 and 8 night; Art 430-450: the
#       motor nights, Dec 5, 7 and 8): 125 to 111 minutes;
#     - the second half of Art 230 (fifteen lookups) takes the place of the Art 600-695 drill on Fri Dec 11
#       (written Dec 8). 100-285 is twenty of the seventy; 600-695 is two.
#     Nothing is re-dealt and no night moves.
_r = DAY["2026-11-25"]; _n9 = DAY["2026-12-09"]; _f = DAY["2026-12-08"]
assert [v["from"] for v in _r["video"]] == [3040, 3890] and _r["drills_in"] == ["2026-11-26"] and len(_r["work"]) == 4
assert _n9["drills_in"] == ["2026-11-24", "2026-11-28"] and not _n9.get("carry") and len(_n9["work"]) == 4
assert _f["drills_in"] == ["2026-11-23"] and DAY["2026-11-23"]["drill_at"] == "2026-12-08"
_n9["carry"] = [{"day": "2026-11-25", "from": "Tue Dec 1", "say": "the raceway fill video and its ten questions", "quiz": True,
                 "vsay": "the raceway fill video, 13 minutes: Table 4 and Annex C", "video": _r["video"],
                 "steps": ["Watch both stretches first, then the ten questions, Chapter 9 open in front of you."] + list(_r["steps"])}]
_nip, _t45 = _r["work"][2], _r["work"][3]
assert "nipple" in _nip["q"] and "Tables 4 and 5" in _t45["q"]
_n9["work"] = _n9["work"][:2] + [_nip, _t45] + _n9["work"][2:]
_r["video"] = []; _r["work"] = []
_r["carried_to"] = "2026-12-09"
for _x in ("2026-11-24", "2026-11-28"): DAY[_x]["drill_at"] = "unsat"
del _n9["drills_in"]
del _r["drills_in"]
DAY["2026-11-23"]["drill_at"] = "unsat"
DAY["2026-11-26"]["drill_at"] = "2026-12-08"
_f["drills_in"] = ["2026-11-26"]
# Thu Dec 10 (written Dec 7) asks two Annex C counts (Module III Q1-2) before Sat Dec 12 shows Annex C: its card says how to read it
_c = DAY["2026-12-07"]
assert _c["quiz"] == {"key": "Exam_Prep_Module_III_Practice_Exam", "from": 1, "to": 20} and _c["steps"] == []
assert [QN[("Exam_Prep_Module_III_Practice_Exam", _n)]["ref"] for _n in (1, 2)] == ["Annex C, Table C.9", "Annex C, Table C.9(A)"]
_c["steps"] = ["The first two timed questions are read off Annex C, the back of the code book. Annex C has one table per raceway: C.9 is rigid metal conduit, C.9(A) the same for compact conductors. Find the wire type and size on the left, then read across to the trade size column."]
_n9["what"] = "Tuesday's raceway fill video and its ten questions first. Then your conduit-fill, voltage-drop and ampacity misses, and the six problems written out under them."

# 18. Thu Dec 3, 5 pm: Kymani is at his desk and skips the gym until Sunday to catch up, so Thu Dec 3 to Sat Dec 5
#     start near 5:30, not nine. Tonight's card is not touched (he is sitting at it); the time it frees goes to what
#     the page lists under "Not finished". Friday and Saturday get lookup drills that were on no night, on the
#     articles where points were lost:
#     - Fri Dec 4 (written Dec 1): Art 300 (Ch 3 Q1-15) and Art 320-344 (Ch 3 Q106-108, 125-136). Five of Tuesday's
#       twenty wiring methods questions were guessed or not found, in 300.5 and Article 334; wiring methods are
#       twelve of the seventy. 101 to 146 minutes.
#     - Sat Dec 5 (written Dec 2): Art 110 (Ch 1 Q43-57 less Q50, which is keyed to the 2023 arc-flash label,
#       feeder equipment at 1,000 A; the 2020 110.16(B) is service equipment at 1,200 A). 120 to 141 minutes.
#     On these nights the cap is the usual one plus the 45 minutes the gym took (GYM_OFF, by drawn date), and a drill
#     may follow a video. Nothing is re-dealt and no night moves.
GYM_OFF = {"2026-12-03", "2026-12-04", "2026-12-05"}
_fr, _sa = DAY["2026-12-01"], DAY["2026-12-02"]
assert not _fr.get("drills_in") and not _sa.get("drills_in") and _fr["drill_at"] == "2026-12-15" and _sa["drill_at"] == "2026-12-16"
assert [DAY[_x]["drill_at"] for _x in ("2026-11-11", "2026-11-27", "2026-11-18")] == ["unsat"] * 3
assert DAY["2026-11-18"]["drill"]["mix"] == [{"key": "Exam_Prep_Ch_1", "from": 43, "to": 57}] and QN[("Exam_Prep_Ch_1", 50)]["ref"] == "110.16(B)"
NOT2020.add(("Exam_Prep_Ch_1", 50))   # after every deal: it is USED, so naming it changes no deal
DAY["2026-11-18"]["drill"]["mix"] = [{"key": "Exam_Prep_Ch_1", "from": 43, "to": 49}, {"key": "Exam_Prep_Ch_1", "from": 51, "to": 57}]
for _x in ("2026-11-11", "2026-11-27"): DAY[_x]["drill_at"] = "2026-12-01"
_fr["drills_in"] = ["2026-11-11", "2026-11-27"]
DAY["2026-11-18"]["drill_at"] = "2026-12-02"; _sa["drills_in"] = ["2026-11-18"]
_fr["steps"] = list(_fr["steps"]) + ["Two Chapter 3 drills close the night: Art 300, then Art 320–356, the cable and conduit articles. Tuesday's guesses and blanks were in 300.5 and Article 334. For each question, name the article, open to it and read down its bold section numbers until one fits: 300.4 protection, 300.5 underground; in every cable and conduit article .10 is permitted, .12 not permitted, .24 bends, .30 support. Never leave one blank."]
_sa["steps"] = list(_sa["steps"]) + ["The Art 110 drill closes the night, in book order: 110.14 terminals, 110.15 the high leg, 110.16 arc-flash labels, 110.24 and 110.25, then 110.26 working space. Name the section, open to it, then answer."]

# 19. Thu Dec 3: Kymani worked (Tradesman) and watched only the conductor sizing video, to 1:13 of 1:13:51, so it
#     counts as watched. Its four problems and twenty questions are not done, nor the box fill catch-up (the last
#     23 minutes of the box fill video and its questions, left since Thu Nov 19). Lookup drills give way first:
#     - Fri Dec 4 (written Dec 1) takes Thursday's four problems and twenty questions (Unit 3 Q1-20, ahead of its
#       own Q64-78) and the box fill video's last stretch. Its Art 240 video starts at 240.4(G): 240.1 to 240.4(D)
#       is what Thursday's Unit 3 video taught. Its two Chapter 3 drills go back to no night. 146 to 147 of 150.
#     - Sat Dec 5 (written Dec 2) takes the box fill questions; its Art 110 drill goes back to no night. 141 to 150 of 170.
#     Thursday's card keeps only the video. Nothing is re-dealt and no night moves.
_th3, _bx = DAY["2026-11-30"], DAY["2026-11-23"]
assert _th3["quiz"] == {"key": "Exam_Prep_Unit_3", "from": 1, "to": 20} and len(_th3["work"]) == 4 and not _th3.get("carry")
assert [c["day"] for c in _bx["carry"]] == ["2026-11-19"] and DAY["2026-11-19"]["carried_to"] == "2026-11-23"
assert _fr["video"][0]["id"] == "23UNEC1Article240" and _fr["video"][0]["from"] == 0 and _fr["drills_in"] == ["2026-11-11", "2026-11-27"]
_box = _bx.pop("carry")[0]
_fr["video"][0] = dict(_fr["video"][0], **{"from": 1200, "say": "Art 240 from 240.4(G): 240.15, 240.21 taps, 240.22, 240.24, 240.33, 240.81"})
_fr["carry"] = [{"day": "2026-11-30", "from": "Thu Dec 3", "say": "the conductor sizing questions", "quiz": True,
                 "steps": ["You watched its video Thursday, so these can come first. " + _th3["steps"][0].split(" In the 2020 book")[0] + " Thursday's four problems are under tonight's video."]},
                {"day": "2026-11-19", "from": "Thu Nov 19", "vsay": "the last 23 minutes of the box fill video: pull boxes", "video": _box["video"],
                 "steps": ["Its questions are Saturday's."]}]
_fr["work"] = list(_th3["work"])
_th3["work"] = []; _th3["quiz_away"] = True; _th3["carried_to"] = "2026-12-01"
for _x in ("2026-11-11", "2026-11-27"): DAY[_x]["drill_at"] = "unsat"
del _fr["drills_in"]
_fr["steps"] = [s for s in _fr["steps"] if not s.startswith("Two Chapter 3 drills")]
_fr["steps"][0] = _fr["steps"][0].replace("Highlight the whole article", "Highlight the whole article (240.1 to 240.4(D) were on Thursday's video)")
_sa["carry"] = _sa["carry"] + [{"day": "2026-11-19", "from": "Thu Nov 19", "say": "the box fill questions", "quiz": True,
                                "steps": ["Friday's box fill video teaches the pull box ones: 8 × the largest raceway for a straight pull; 6 × the largest plus the others in the row for angle and U pulls."]}]
DAY["2026-11-18"]["drill_at"] = "unsat"; del _sa["drills_in"]
_sa["steps"] = [s for s in _sa["steps"] if not s.startswith("The Art 110 drill")]
DAY["2026-11-19"]["carried_to"] = "2026-12-02"

# 20. Sat Dec 5, noon: Friday was not sat, and today is a whole day ("Today can be an ultra study day... I have a sim
#     exam tomorrow, prep me for my best score yet"). Friday's card joins today's and no night moves: about five hours
#     of work from 12:30, in the order that counts most on the 70: the power questions first (four of Sim #4's six
#     theory misses), Thursday's conductor sizing problems and questions, Art 240 and the end of Unit 3 with their 15,
#     the motors night itself, then the pull box stretch with the box fill questions, the series-parallel video last.
#     ULTRA is today's cap. A carry may now hold problems (work), ★ lists and pages, steps for its video row (vsteps),
#     and come after the day's own rows (after). Sunday's sim card says what Sim #4 showed about the last 30 minutes.
ULTRA = {"2026-12-05": 300}
_fr, _sa, _th3 = DAY["2026-12-01"], DAY["2026-12-02"], DAY["2026-11-30"]
assert [c["day"] for c in _fr["carry"]] == ["2026-11-30", "2026-11-19"] and [c["day"] for c in _sa["carry"]] == ["2026-11-24", "2026-11-28", "2026-11-19"]
assert len(_fr["work"]) == 4 and _fr["quiz"] == {"key": "Exam_Prep_Unit_3", "from": 64, "to": 78} and _fr["stars"] == ["23UNEC1Article240"]
_csq, _bxv = _fr.pop("carry")
_sp, _pw, _bxq = _sa["carry"]
_csw = {"day": "2026-11-30", "from": "Thu Dec 3", "wsay": "its %d conductor sizing problems" % len(_fr["work"]), "work": _fr["work"],
        "steps": [_th3["steps"][0].split(" In the 2020 book")[0] + " Work each one before you open its answer."]}
_csq = dict(_csq, steps=["You watched its video Thursday. Table 310.16 and its correction and adjustment tables open, the same method as the problems."])
_f240 = {"day": "2026-12-01", "from": "Fri Dec 4", "say": "Art 240 and the end of Unit 3, and its 15 questions", "quiz": True,
         "vsay": "Art 240 from 240.4(G), then the end of Unit 3: feeders and the tap rules", "video": _fr["video"],
         "stars": _fr["stars"], "pages": _fr["pages"], "vsteps": list(_fr["steps"]), "steps": []}
_box = {"day": "2026-11-19", "from": "Thu Nov 19", "say": "the pull box stretch and the box fill questions", "quiz": True, "after": True,
        "vsay": _bxv["vsay"], "video": _bxv["video"],
        "steps": ["The video teaches the pull box ones: 8 × the largest raceway for a straight pull; 6 × the largest plus the others in the row for angle and U pulls."]}
_sa["carry"] = [_pw, _csw, _csq, _f240, _box, dict(_sp, after=True)]
_fr["video"] = []; _fr["work"] = []; _fr["stars"] = []; _fr["pages"] = []; _fr["steps"] = []
_fr["quiz_away"] = True; _fr["carried_to"] = "2026-12-02"
_th3["carried_to"] = "2026-12-02"
_sa["title"] = "Friday and Saturday · power, conductor sizing, Art 240, motors, box fill"
_sa["lead"] = "Friday's card and today's in one day, in the order that counts most on the exam. Take ten minutes off every hour and eat a real meal. Stop by 8 pm, whatever is left, and sleep: benchmark 1 is at 1 pm tomorrow."
_b1 = DAY["2026-12-06"]
_i = next(i for i, s in enumerate(_b1["steps"]) if s.startswith("Do not grade while the clock"))
_b1["steps"] = list(_b1["steps"]); _b1["steps"][_i] = "Do not grade while the clock has time. Sim #4 was graded with 30 minutes left, and 10 of its 16 misses were not on your sticky note: use ⚑, not a note. Time left after the second pass goes to redoing every theory calculation, power and power factor first."

# 21. Sat Dec 5, 6:30 pm: the day went to work, after about five hours of broken sleep. Kymani can study tonight after
#     eating, and benchmark 1 is tomorrow at 1 pm. Tonight is rows 1-3 only: the questions on what was already watched
#     (the 19 power questions, Thursday's 4 conductor sizing problems and its 20 questions), 68 minutes, then sleep.
#     tonight_n makes the page count only those rows in tonight's total and draw a line before the rest; rows 4-10
#     get nights in the re-cut after the benchmark.
_sa["lead"] = "Tonight is rows 1 to 3 only: questions on what you have already watched. Then stop and sleep: benchmark 1 is at 1 pm tomorrow."
_sa["tonight_n"] = 3
_sa["later"] = "Not tonight. Rows 4 to 10 get their own nights this week, after the sim."

# 22. Sat Dec 5, 7 pm: "I'm literally forgetting them... How can I easily remember it?" Row 1's formulas get the
#     hooks electricians use: PIE (P = I × E), "twinkle, twinkle, little star, power equals I squared R", and the beer
#     mug for power factor (the beer is the watts, the whole mug the VA). The nineteen questions ask exactly these
#     (Unit 20 Q1-10, 22, 23, 25-27, 29-32: P = E × I, I²R in a wire and at a terminal, PF, apparent and true power).
_pw = _sa["carry"][0]
assert _pw["day"] == "2026-11-28" and len(_pw["steps"]) == 5 and _pw["steps"][1].startswith("Power: watts = volts × amperes.")
_pw["steps"] = [_pw["steps"][0],
    "PIE: Power = I × E. Mike writes amperes as I and volts as E, so it is watts = amperes × volts. A 20 A heater at 240 V: 20 × 240 = 4,800 W.",
    "Twinkle, twinkle, little star: power equals I squared R. That is the power lost in a wire or at a terminal: I × I × R. 10 A through 0.5 Ω: 10 × 10 × 0.5 = 50 W. Twice the current is four times the loss, which Mike's key calls 400 percent.",
    "Power factor is a mug of beer: the beer is the watts, the foam is not, the whole mug is the VA. Power factor = beer ÷ mug = watts ÷ VA, and VA is volts × amperes (the name says it). A 180 W load drawing 2 A at 120 V: 180 ÷ 240 = 0.75, so 75%.",
    "The mug is never smaller than the beer. Turned around: VA = watts ÷ power factor (90 W at 75% is 120 VA), and watts = VA × power factor (120 V × 10 A at 80% is 960 W). 20 kVA is 20,000 VA. Unity power factor is 100%: no foam."]

# 23. Sat Dec 5, 7:30 pm, at the shop: "make the most effective use possible of my hour or two, even a custom video to
#     hone in the formulas". Watching is what did not stick; doing does. Row 4 is a formula sprint: fifteen problems
#     the page makes up fresh each run (Ohm's law, PIE, I squared R, the beer mug, three-phase current), checked as he
#     answers and worked out under each. Tonight is rows 1-4, 80 minutes, then sleep.
_sprint = {"day": "2026-12-02", "from": "tonight", "sprint": 15, "sprint_min": 12,
           "steps": ["Fifteen problems on the formulas that keep leaving: Ohm's law, PIE, twinkle, the beer mug, three-phase current. New numbers every time. Calculator out, type the answer, press Check; each one is worked out after you answer."]}
assert [c.get("day") for c in _sa["carry"][:3]] == ["2026-11-28", "2026-11-30", "2026-11-30"]
_sa["carry"] = _sa["carry"][:3] + [_sprint] + _sa["carry"][3:]
_sa["tonight_n"] = 4
_sa["lead"] = "Tonight is rows 1 to 4: questions on what you have already watched, then a formula sprint. Then stop and sleep: benchmark 1 is at 1 pm tomorrow."
_sa["later"] = "Not tonight. Rows 5 to 11 get their own nights this week, after the sim."
ULTRA["2026-12-05"] = 310   # the card holds 309 minutes; tonight is its first 80, the rest is re-cut after the benchmark

# 24. Mon Dec 7, at the shop after benchmark 1 (55/70, theory 12/20): "update the card then". Saturday's rows 5-11
#     were never sat. They go where they fit, and lookup drills give way first:
#     - tonight (no gym, at the shop early, so GYM_OFF): the motor FLC and conductor questions (Unit 4 Q1-19) come
#       first, taught in the steps (the tables and 430.22 are lookups he already does), then the night as written;
#       two problems on the sim's motor misses (nameplate amps by calculation against the table FLC for sizing);
#     - Wed Dec 9, the theory night: the series-parallel video, for six fewer misses redone;
#     - Mon Dec 14, the 240/430/440 night: the rest of Art 240 and the end of Unit 3 with its 15 questions, in place
#       of its lookup drill and its twenty code-wide questions;
#     - Thu Dec 17: the pull box stretch with the box fill questions, in place of its two lookup drills.
_mo, _thv, _m240, _rnew = DAY["2026-12-03"], DAY["2026-12-05"], DAY["2026-12-10"], DAY["2026-12-14"]
_f240s, _boxs, _sps = _sa["carry"][4:7]
assert [_f240s["day"], _boxs["day"], _sps["day"]] == ["2026-12-01", "2026-11-19", "2026-11-24"]
assert _sa["quiz"] == {"key": "Exam_Prep_Unit_4", "from": 1, "to": 19}
assert _m240.get("drills_in") == ["2026-11-25"] and _rnew.get("drills_in") == ["2026-11-30", "2026-11-16"]
_u4a = [{"day": "2026-12-02", "from": "Sat Dec 5", "say": "the motor full-load current and conductor questions", "quiz": True,
                 "steps": ["Code book open at the back of Article 430.",
                           "Full-load current (FLC) comes from the tables, never the nameplate: Table 430.247 for dc, 430.248 for single-phase, 430.250 for three-phase. Find the horsepower row, then the column for the voltage.",
                           "The branch-circuit conductor is 125% of the table FLC (430.22), then Table 310.16. Terminals rated 75°C: the 75°C column. No terminal rating given: the 60°C column (110.14(C)(1)). A 5 hp, 230 V, three-phase motor: 15.2 A × 1.25 = 19 A; no rating given, so 60°C: 12 AWG (20 A).",
                           "A motor that is not on continuous duty (430.22(E)): Table 430.22(E) gives a percent of the nameplate amps, by its duty and its minutes. That one starts from the nameplate, not the table."]}]
_mo["work"] = list(_mo.get("work", [])) + [
    {"q": "A 10 hp, 460 V, three-phase motor, 85% efficient, 88% power factor. What does its nameplate read, in amperes?",
     "a": "12.5 A. Work out to wire, and the wire always gives more, so divide: 10 × 746 = 7,460 W ÷ 0.85 = 8,776 ÷ 0.88 = 9,973 VA ÷ (460 × 1.732 = 797) = 12.5 A. Benchmark 1 Q10 and Q19 were this, and both multiplied.", "min": 2},
    {"q": "The same motor. What current do you size its branch-circuit conductors from, and what size is that?",
     "a": "The table, not the nameplate: Table 430.250, 10 hp at 460 V = 14 A. × 1.25 = 17.5 A (430.22). The nameplate's 12.5 A is used only for the overloads (430.32).", "min": 2}]
# Mon Dec 7, 6 pm: "I'm going to the gym tonight though!" Tonight stays as written, with the two problems; the
# motor FLC questions go to Saturday Dec 12, ahead of its raceway fill video, for fewer misses redone there.
_sat12 = DAY["2026-12-09"]
_sat12["carry"] = _u4a + list(_sat12.get("carry", []))
_sat12["redo_max"] = 16
_sa["carried_to"] = "2026-12-09"
# Wed Dec 9: series-parallel with the theory misses
_thv["carry"] = list(_thv.get("carry", [])) + [dict(_sps, after=False, steps=["In the book: Exam Prep p.71–72 (printed 51–52), Unit 16."])]
_thv["redo_max"] -= 8
# Mon Dec 14: Art 240's rest and the end of Unit 3
DAY["2026-11-25"]["drill_at"] = "unsat"; del _m240["drills_in"]
_m240["quiz_away"] = True
_m240["redo_max"] = 8   # its 240/430/440 misses, fewer: the untaught rest of Art 240 counts for more
_m240["carry"] = list(_m240.get("carry", [])) + [dict(_f240s, **{"from": "Sat Dec 5"})]
# Thu Dec 17: pull boxes and the box fill questions
for _x in _rnew["drills_in"]: DAY[_x]["drill_at"] = "unsat"
del _rnew["drills_in"]
_rnew["redo_max"] = 5
_rnew["carry"] = list(_rnew.get("carry", [])) + [dict(_boxs, after=False, **{"from": "Sat Dec 5"})]

# 25. Mon Dec 7, 6:15 pm: "I can only spare like an hour tonight." Tonight is the video and the two problems on the
#     benchmark's motor misses. The video's four sizing problems and its 20 questions go to Thu Dec 10, the night of
#     all the sim misses, ahead of them; its lookup drill gives way and fewer misses are redone.
_m10 = DAY["2026-12-07"]
assert _m10.get("drills_in") == ["2026-11-20"] and len(_mo["work"]) == 6
_mw = {"day": "2026-12-03", "from": "Mon Dec 7", "wsay": "the 4 motor sizing problems from Monday's video", "work": _mo["work"][:4],
       "steps": [_mo["steps"][0] + " Work each one before you open its answer."]}
_mq = {"day": "2026-12-03", "from": "Mon Dec 7", "say": "the 20 questions on Monday's motors video", "quiz": True,
       "steps": ["The video you watched Monday: overloads by the nameplate, the breaker by the table FLC and Table 430.52, the EGC by Table 250.122."]}
_mo["work"] = _mo["work"][4:]; _mo["quiz_away"] = True
_mo["lead"] = "Tonight is about an hour: the video, then the two problems under it. Its other four problems and its 20 questions are on Thursday's card."
DAY["2026-11-20"]["drill_at"] = "unsat"; del _m10["drills_in"]
_m10["carry"] = [_mw, _mq] + list(_m10.get("carry", []))
_m10["redo_max"] = 14

# 26. Tue Dec 8: "I'm going to skip tonight." Every night to Dec 19 is full, so Skip (which pushes every night back
#     one) would run into exam week. Tonight's rows go where reviews give way instead: the end of the motors video to
#     Tue Dec 15 (in place of most of its twice-missed redo; Sat Dec 19 still redoes those), its two feeder problems
#     and its 23 questions to Fri Dec 18 (in place of its two lookup drills), the lighting load video to Sat Dec 19
#     (in place of one lookup drill).
_tu, _d15, _d18, _d19 = DAY["2026-12-04"], DAY["2026-12-11"], DAY["2026-12-15"], DAY["2026-12-16"]
assert [c["day"] for c in _tu["carry"]] == ["2026-11-20"] and _d18["drills_in"] == ["2026-12-01", "2026-12-03"]
assert _d19["drills_in"] == ["2026-12-02", "2026-12-04", "2026-12-12"] and _tu["quiz"] == {"key": "Exam_Prep_Unit_4", "from": 40, "to": 62}
_d15["carry"] = [{"day": "2026-12-04", "from": "Tue Dec 8", "say": "the end of the motors video", "vsay": "Unit 4, the end: motor feeders, air conditioning, transformers",
                  "video": _tu["video"], "stars": _tu["stars"], "pages": _tu["pages"], "vsteps": list(_tu["steps"]), "steps": []}] + list(_d15.get("carry", []))
_d15["redo_max"] = 2
_d18["carry"] = [{"day": "2026-12-04", "from": "Tue Dec 8", "wsay": "the 2 motor feeder problems from Tuesday's video", "work": _tu["work"],
                  "steps": ["The video you watched Tuesday: 430.24 for the feeder conductors, 430.62(A) for the feeder breaker. Work each one before you open its answer."]},
                 {"day": "2026-12-04", "from": "Tue Dec 8", "say": "the 23 questions on Tuesday's motors video", "quiz": True,
                  "steps": ["Motor feeders, air conditioning (Art 440) and transformers (450.3), from the end of the Unit 4 video."]}] + list(_d18.get("carry", []))
for _x in _d18["drills_in"]: DAY[_x]["drill_at"] = "unsat"
del _d18["drills_in"]
_d18["redo_max"] = 5
_d19["carry"] = list(_tu["carry"]) + list(_d19.get("carry", []))
DAY["2026-12-02"]["drill_at"] = "unsat"; _d19["drills_in"] = ["2026-12-04", "2026-12-12"]
_tu["carry"] = []; _tu["video"] = []; _tu["work"] = []; _tu["stars"] = []; _tu["pages"] = []; _tu["steps"] = []
_tu["quiz_away"] = True; _tu["carried_to"] = "2026-12-11"
_tu["lead"] = "Night off. Its video is on Tue Dec 15, its problems and questions on Fri Dec 18, the lighting video on Sat Dec 19."

# 27. Thu Dec 10, 9:40 pm: up at 5:30 for work, nothing sat tonight. Monday's four motor problems and its 20
#     questions go to Sat Dec 12, first on the card, in place of Saturday's redo; Saturday runs to 2 h 20, the day
#     before benchmark 2. Tonight's own twenty (Module III Q1-20) and its redo give way: the review nights bring the
#     misses back.
_th10, _sat12 = DAY["2026-12-07"], DAY["2026-12-09"]
_mcar = [c for c in _th10["carry"] if c["day"] == "2026-12-03"]
assert len(_mcar) == 2 and _sat12["carry"][0]["day"] == "2026-12-02"
_th10["carry"] = [c for c in _th10["carry"] if c["day"] != "2026-12-03"]
_th10["quiz_away"] = True; _th10["carried_to"] = "2026-12-09"; _th10["redo_max"] = 0; _th10["steps"] = []
_th10["lead"] = "Night off: up at 5:30. Monday's motor problems and questions are on Saturday's card."
_sat12["carry"] = [dict(c, **{"from": "Mon Dec 7"}) for c in _mcar] + list(_sat12["carry"])
_sat12["redo_max"] = 0
ULTRA["2026-12-12"] = 140

# 28. Fri Dec 11, 11:30 pm: tonight is the Art 250 questions only, already part answered, so that quiz is untouched
#     (its answers are kept under mix:2026-12-08). The 20 dwelling load questions and the whole dwelling calculation
#     go to Sat Dec 19, under the lighting load video that teaches them, in place of one mixed lookup drill. The
#     Art 230 drill and tonight's redo give way; Wednesday's open theory redo is left to Fri Dec 18's theory review.
_fr11, _d19 = DAY["2026-12-08"], DAY["2026-12-16"]
_ld, _lv = _fr11["carry"][0], _d19["carry"][0]
assert len(_fr11["carry"]) == 1 and _ld["day"] == _lv["day"] == "2026-11-20" and _ld["quiz"] and _lv["video"] and len(_fr11["work"]) == 1
assert _fr11["drills_in"] == ["2026-11-26"] and _d19["drills_in"] == ["2026-12-04", "2026-12-12"]
_d19["carry"] = [dict(_lv, quiz=True, say="the 12 minutes of the dwelling video, and its 20 dwelling load questions", vsteps=list(_lv["steps"]), steps=list(_ld["steps"]))] + list(_d19["carry"][1:])
_d19["work"] = list(_fr11["work"]) + list(_d19.get("work") or [])
_d19["drills_in"] = ["2026-12-12"]; DAY["2026-12-04"]["drill_at"] = "unsat"
_fr11["carry"] = []; _fr11["work"] = []; _fr11["redo_max"] = 0
del _fr11["drills_in"]; DAY["2026-11-26"]["drill_at"] = "unsat"
_fr11["title"] = "Grounding · 20 questions"
_fr11["lead"] = "Just these 20 tonight. The ones you already answered are saved: press the quiz and carry on. The load questions are on Sat Dec 19."
DAY["2026-11-20"]["carried_to"] = "2026-12-16"
DAY["2026-12-05"]["carried_to"] = "2026-12-15"

CROSSWALK = [
    ("220.41 dwelling general lighting", "220.14(J)"), ("Table 220.42(A) lighting unit loads", "Table 220.12"),
    ("220.42(B) energy-code exception", "220.12 Exception"), ("220.43 office receptacle load", "220.14(K)"),
    ("220.44 banks and offices", "220.14(M)"), ("220.45 lighting demand factors", "220.42"),
    ("220.46 show windows and track", "220.43"), ("220.47 receptacle demand", "220.44"),
    ("220.11 maximum load", "220.18"), ("220.5(C) floor area (2023 counts the garage)", "220.11 (garage left out)"),
    ("Table 220.55 Notes 4, 5, 6 cooking branch circuits", "Table 220.55 Note 4"),
    ("Table 310.4(1) insulation", "Table 310.4(A)"), ("242.12 uses not permitted", "242.6"),
    ("242.13(A) Type 1 SPDs", "242.12(A)"), ("250.140(A) ranges and dryers", "250.140 main paragraph"),
    ("410.71 LED drivers", "410.130(G)"), ("220.120 shore power", "555.6"),
]
WEEKS = [
    ("Week 0", "2026-11-07", "2026-11-08", "Restart and baseline"),
    ("Week 1", "2026-11-09", "2026-11-15", "Article 250 Parts I–II, and the first theory night"),
    ("Week 2", "2026-11-16", "2026-11-22", "Electrodes and equipment grounding, theory, box fill, the dwelling load"),
    ("Week 3", "2026-11-23", "2026-11-29", "Art 230, raceway fill, wiring methods, voltage drop, theory"),
    ("Week 4", "2026-11-30", "2026-12-06", "Conductor sizing, Art 240, motors, theory review"),
    ("Week 5", "2026-12-07", "2026-12-13", "The notebook, then Chapters 7 and 8"),
    ("Review", "2026-12-14", "2026-12-19", "Misses, timed questions from all over the book, lookup drills. Nothing new."),
    ("Exam week", "2026-12-20", "2026-12-23", "PSI's practice test Sunday at 1, pack Monday, rest Tuesday. The exam: Wed Dec 23, 1:00 pm."),
]
# Nights off, named from the chat. The page also keeps the ones he taps (Skip tonight, Take
# this day off). A night off moves the plan, it never deletes a day: the page draws every day
# after it one free night later, keeps the sims on their Sundays, and lists anything pushed
# past Dec 13. Days keep their written date as their name, so ticks and scores stay put.
OFF_NIGHTS = {"2026-11-11": "Skipped · admin and the Germantown drive", "2026-11-14": "Day off",
              "2026-11-23": "Not sat · moved to Mon Nov 30", "2026-11-25": "Not sat · moved to Tue Dec 1", "2026-12-02": "Night off"}
out = {"id": "six", "title": "Six weeks to the exam", "start": "2026-11-07", "exam_week": "2026-12-20", "off": OFF_NIGHTS,
       "chat": "https://claude.ai/code/session_01StANTDh1Xk6D1iJErq86dB",   # the Claude chat that keeps this plan: a press after grading lands back in it
       "exam": {"when": "Wed Dec 23, 1:00 pm, PSI Rockville (3206 Tower Oaks Blvd, Suite 400)", "questions": 70, "minutes": 210, "pass": 49, "shape": "Theory 20 · Wiring & Protection (100–285) 20 · Wiring Methods (300–398) 12 · Equipment (400–490) 6 · Special Occupancies 4 · Special Equipment 2 · Communications (700–830) 6", "source": "PSI Maryland Master and Journeyperson Electrician bulletin, read 2026-11-07"},
       "ready": "On track is both benchmarks (Dec 6 and Dec 13, in the exam's shape) at 56 of 70 or better. 49 is a pass. Both under 50: move the date; PSI moves it free until 1:00 pm Mon Dec 21.",
       "offsets": OFF, "weeks": [dict(zip(("label", "from", "to", "theme"), w)) for w in WEEKS],
       "crosswalk": CROSSWALK, "days": days}
def lay_out(days, off, end, start):
    """where the page draws each written day (its sixLayout, with the nights off this file names): a sim keeps its
    Sunday, every other night before exam week takes the next free night, in order of not_before or its own date"""
    nxt = lambda s: (dt.date.fromisoformat(s) + dt.timedelta(days=1)).isoformat()
    at = {}; free = lambda s: s not in off and s not in at
    flow = sorted([d for d in days if d["day"] < end], key=lambda d: d["day"])
    for d in flow:
        if d["kind"] == "sim":
            s = d["day"]
            while not free(s): s = nxt(s)
            at[s] = d
    cur = start; key = lambda d: d.get("not_before") or d["day"]
    for d in sorted([d for d in flow if d["kind"] != "sim"], key=lambda d: (key(d), d["day"])):
        s = max(cur, key(d))
        while not free(s): s = nxt(s)
        cur = nxt(s); at[s] = d
    m = {d["day"]: s for s, d in at.items()}
    late = [(d["day"], s) for s, d in at.items() if s >= end]
    assert not late, "pushed into exam week: %s" % late
    m.update({d["day"]: d["day"] for d in days if d["day"] >= end})
    return m
DRAWN = lay_out(days, OFF_NIGHTS, out["exam_week"], out["start"])
out["drawn"] = {k: v for k, v in sorted(DRAWN.items()) if k != v}
def count(spec):
    if not spec: return 0
    if "mix" in spec: return sum(p["to"] - p["from"] + 1 for p in spec["mix"])
    return (spec["to"] - spec["from"] + 1) if "from" in spec else len(Q[spec["key"]]["questions"])

# ---------------- THE CHECK (2026-11-12): a plan that fails any of these is not written ----------------
# Kymani budgets each night to the minute. On Nov 10 a quiz ran ahead of its video and on Nov 12 a row
# said 20 questions for a quiz of 26. So: every night fits two hours at the page's own pace, every name
# that states a count states the real one, every page range starts where the book's own contents say
# that article or unit starts, nothing from the 2023-only list is handed out, and no question is asked
# before the night that teaches it (planahead.py).
MIN_Q, NIGHT = 1.5, 120
FIRST = "2026-11-12"   # the first written day not yet sat
# 2026-11-19: from NEW on, a night is measured the way he really spends it (PACE, his problems, his reading, a
# carried quiz in full, the redo at its cap) and held to less than the old two hours, because he starts near
# nine after the gym. Before NEW the nights are sat and keep the sums they were checked with.
NEW = "2026-11-20"
WEEKNIGHT, SATURDAY, TAPER, HOLDING = 105, 125, 60, 75
FIGS = {k: v for k, v in json.load(open("figures.json", encoding="utf-8")).items() if not k.startswith("_")}
# words that send him to work the page does not show; a night's problems go in WORK, a drill is a drill row
INVISIBLE = re.compile(r"on paper|\bWork (example|six|three|five|every|\w+ fills)|do three of|Finish the three|One feeder for three|fresh (fills|drops)|full motor circuit|formula-wheel questions|blind and timed|any sim you have not|Lookup drill|written out:|\bSame\.", re.I)
def night_minutes(d):
    """the whole night at his pace, counting the most it can ask"""
    t = sum(v["to"] - v["from"] for v in d["video"]) / 60 / PACE + d.get("read_min", 0) + sum(w.get("min", 2) for w in d.get("work", []))
    if d.get("quiz") and not d.get("quiz_away"): t += count(d["quiz"]) * d.get("minq", MIN_Q)
    if d.get("drill") and not d.get("drill_at"): t += count(d["drill"]) * MIN_Q
    t += sum(count(DAY[x]["drill"]) * MIN_Q for x in d.get("drills_in", []))
    for c in d.get("carry", []):
        t += sum(v["to"] - v["from"] for v in c.get("video", [])) / 60 / PACE
        t += sum(w.get("min", 2) for w in c.get("work", []))
        t += c.get("sprint_min", 0)
        if c.get("quiz"): t += count(DAY[c["day"]]["quiz"]) * DAY[c["day"]].get("minq", MIN_Q)
    if d.get("redo"): t += d.get("redo_max", 40) * MIN_Q
    if d.get("drill_note"): t += 20
    return t
def set_with_next(key, n):
    """question n and n+1 of a bank share one scenario or one figure: a range may not end between them"""
    a, b = QN.get((key, n)), QN.get((key, n + 1))
    if not a or not b: return False
    fa = FIGS.get("%s#%d" % (key, n))
    if fa and fa == FIGS.get("%s#%d" % (key, n + 1)): return True
    pat = r"applies to the next \w+ questions?"
    if not (re.search(pat, a["q"], re.I) and re.search(pat, b["q"], re.I)): return False
    c = 0
    for x, y in zip(a["q"], b["q"]):
        if x != y: break
        c += 1
    return c >= 0.6 * min(len(a["q"]), len(b["q"]))
BOOKP = {"NEC Vol 1": json.load(open("paste2/2-NEC_Vol_1.json", encoding="utf-8"))["pages"], "Exam Prep": json.load(open("paste2/6-Exam_Prep.json", encoding="utf-8"))["pages"]}
def starts(book, what):
    """the printed pages the book's contents give for the articles or units `what` opens with: (first page, last page)"""
    m = re.match(r"(Art|Units?) (\d+)((?:(?:–| and |, )\d+)*)", what)
    if not m or book not in BOOKP: return None
    pre = "Article %s—" if m.group(1) == "Art" else "Unit %s—"
    keys = list(BOOKP[book]); P = BOOKP[book]
    lesson = lambda n: next((k for k in keys if k.startswith(pre % n) and "Review" not in k), None)
    first, last = lesson(m.group(2)), lesson((re.findall(r"\d+", m.group(3)) or [m.group(2)])[-1])
    if not first or not last: return None
    nxt = [P[k] for k in keys[keys.index(last) + 1:] if P[k] > P[last] and "Review" not in k]
    return P[first], (nxt[0] - 1 if nxt else 10 ** 6)
bad = []
for d in days:
    if d["day"] < FIRST: continue
    if d["day"] >= NEW and d["kind"] in ("study", "notebook", "taper"):
        t = night_minutes(d); d["minutes_real"] = round(t)
        wd = dt.date.fromisoformat(DRAWN[d["day"]]).weekday()
        cap = TAPER if d["kind"] == "taper" else SATURDAY if wd == 5 else WEEKNIGHT
        if DRAWN[d["day"]] in GYM_OFF: cap += 45   # no gym before it: he starts near 5:30
        cap = ULTRA.get(DRAWN[d["day"]], cap)   # a whole day, from noon
        if t > cap: bad.append((d["day"], "night is %d min at his pace, over %d" % (t, cap)))
        if d["kind"] == "study" and wd < 5 and d["video"] and d.get("drill") and not d.get("drill_at") and DRAWN[d["day"]] not in GYM_OFF: bad.append((d["day"], "a lookup drill on a weeknight that has a video"))
        m = INVISIBLE.search(" ".join(list(d.get("steps", [])) + [d.get("what") or ""]))
        if m: bad.append((d["day"], "asks for work the page does not show: '%s'" % m.group(0)))
        for w in d.get("work", []):
            if not (w["q"].strip() and w["a"].strip()): bad.append((d["day"], "a problem without its answer"))
    if d["day"] >= NEW:
        for spec in (d.get("drill"), d.get("quiz")):
            for p in ((spec["mix"] if "mix" in spec else [spec]) if spec else []):
                lo, hi = p.get("from", 1), p.get("to", len(Q[p["key"]]["questions"]))
                if d["kind"] != "sim" and (set_with_next(p["key"], lo - 1) or set_with_next(p["key"], hi)): bad.append((d["day"], "%s %d-%d cuts a set of questions that share one scenario or figure" % (p["key"], lo, hi)))
                for n in range(lo, hi + 1):
                    if re.search(r"\bFigure \d", QN.get((p["key"], n), {}).get("q", "")) and "%s#%d" % (p["key"], n) not in FIGS: bad.append((d["day"], "%s #%d names a figure the page does not have" % (p["key"], n)))
    if not (FIRST <= d["day"] <= "2026-12-23"): continue
    if d["kind"] in ("study", "notebook") and d["day"] < NEW:
        t = round(count(d.get("drill")) * MIN_Q) + sum(v["to"] - v["from"] for v in d["video"]) / 90 + round(count(d.get("quiz")) * MIN_Q)
        d["minutes_real"] = round(t)
        w = 2 * len(d.get("work", []))
        d["minutes_real"] = round(t + w)
        if t > NIGHT - 10 or t + w > NIGHT: bad.append((d["day"], "night is %d min, %d of it the written problems" % (t + w, w)))
    for spec in (d.get("drill"), d.get("quiz")):
        if not spec: continue
        m = re.search(r"(\d+) timed", spec.get("name") or "")
        if m and int(m.group(1)) != count(spec): bad.append((d["day"], "'%s' is %d questions" % (spec["name"], count(spec))))
        for p in (spec["mix"] if "mix" in spec else [spec]):
            for n in range(p.get("from", 1), p.get("to", len(Q[p["key"]]["questions"])) + 1):
                if (p["key"], n) not in QN: bad.append((d["day"], "no such question %s #%d" % (p["key"], n)))
                elif (p["key"], n) in NOT2020 and d["kind"] != "sim": bad.append((d["day"], "2023-only question %s #%d" % (p["key"], n)))
    for p in d.get("pages", []):
        r = starts(p["book"], p["what"])
        lo = int(re.split("[–-]", p["printed"])[0])
        hi = int(re.split("[–-]", p["printed"])[-1])
        if r and not (lo == r[0] and hi <= r[1]): bad.append((d["day"], "pages %s %s for '%s': the book has it on %d–%d" % (p["book"], p["printed"], p["what"][:30], r[0], r[1])))
    if d["kind"] == "sim" and d["day"] >= "2026-11-15" and "mix" in d["quiz"] and count(d["quiz"]) != 70: bad.append((d["day"], "sim is %d questions" % count(d["quiz"])))
assert not bad, "\n" + "\n".join("%s  %s" % b for b in bad)
out["checked"] = "Plan checked " + dt.date.today().strftime("%b %d").replace(" 0", " ") + ": every weeknight from Nov 20 fits 1 h 45 and every Saturday 2 h 05 at the pace you really watch (45 minutes more on Dec 3 to 5, with no gym first), every count and minute shown is the real one, every problem a night asks for is written on its card, page ranges match the books' contents, no quiz asks ahead of its video, and the two benchmarks hold no question seen before."
out["pace"] = PACE
json.dump(out, open("sixweeks.check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import subprocess, os
r = subprocess.run([sys.executable, "planahead.py", "sixweeks.check.json"], capture_output=True, text=True, encoding="utf-8")
if r.returncode:
    os.remove("sixweeks.check.json")
    sys.exit(chr(10).join(l for l in r.stdout.split(chr(10)) if "AHEAD   " in l or (l[:2] == "20" and "AHEAD= 0" not in l)) + chr(10) + (r.stderr or ""))
os.replace("sixweeks.check.json", "sixweeks.json")
vm = sum((v["to"] - v["from"]) / PACE for d in days for v in d["video"]) / 60
print(f"sixweeks.json: {len(days)} days, {vm:.0f} min of video at his {PACE}x, {sum(count(d.get('quiz')) for d in days)} quiz questions + {sum(count(d.get('drill')) for d in days)} drill questions, {len(USED)} distinct")
print("left in the pools:", {b: len([x for x in POOL[b] if x not in USED]) for b in BLOCKS})
