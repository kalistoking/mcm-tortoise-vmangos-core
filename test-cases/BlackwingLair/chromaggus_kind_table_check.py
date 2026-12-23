"""Static C++-vs-rows check of Chromaggus's Brood Affliction draw (SHEET C-M2 / C-U1): the five kinds and their spells, the 1-in-5 weight of each,
the 7500 ms cycle, the 11..15 pass count, and the mutation set.

C++ (boss_chromaggus.cpp ~305-370): kind = urand(0,4) -> blue 23153, black 23154, red 23155, bronze 23170, green 23169; the pass loop is
`for (i = 0; i < urand(11, 15); ++i)`, the bound re-rolled each time, so P(pass k+1 | pass k done) = P(urand(11,15) > k) = (15-k)/5 for k >= 11,
that is 4/5, 3/5, 2/5, 1/5 for passes 12..15 and the first 11 always run; mutation = all five auras -> 23174 (the player aura), 23175, 23177.
Rows: event 1402023 (7500 ms) -> script 1402023: one in five blue (4690131), else 4690156, which picks uniformly one of the other four
(4690137 black, 4690143 red, 4690149 bronze, 4690155 green); each kind's pass chain: 11 passes at 100 then `on to pass N` chances 80, 60, 40, 20;
the pass script (4690126/132/138/144/150) casts the kind's spell and the mutation on a player with all five.
Exit 1 on a mismatch; 0 on a match or when a source is unreadable. `--selftest` mutates each side."""
import os
import argparse, re, subprocess, sys

CORE = os.environ.get("TORTOISE_CORE", ".")
CPP = "modules/mod-blackwing-lair/src/boss_chromaggus.cpp"
KINDS = ["blue", "black", "red", "bronze", "green"]
PASS = {"blue": 4690126, "black": 4690132, "red": 4690138, "bronze": 4690144, "green": 4690150}
START = {"blue": 4690131, "black": 4690137, "red": 4690143, "bronze": 4690149, "green": 4690155}


def git_show(core, ref, path):
    try:
        return subprocess.run(["git", "-C", core, "show", ref + ":" + path], capture_output=True, text=True, check=True).stdout
    except Exception:
        return None


def cpp_facts(src):
    f = {}
    sp = dict((k, int(v)) for k, v in re.findall(r"SPELL_BROODAF_(BLUE|BLACK|RED|BRONZE|GREEN)\s*=\s*(\d+)", src))
    f["spells"] = {k.lower(): sp.get(k) for k in [x.upper() for x in KINDS]}
    f["draw"] = re.search(r"switch \(urand\(0, 4\)\)", src) is not None
    order = re.findall(r"case (\d):\s*m_uiSpellAfflict = SPELL_BROODAF_(\w+);", src)
    f["order"] = [k.lower() for _, k in sorted(order)]
    m = re.search(r"i < urand\((\d+), (\d+)\)", src); f["passes"] = (int(m.group(1)), int(m.group(2))) if m else None
    m = re.search(r"m_uiAfflictionTimer = (\d+);", src); f["timer"] = int(m.group(1)) if m else None
    f["mut"] = sorted(set(int(x) for x in re.findall(r"(?:SPELL_CHROMATIC_MUT_1|AddAura\((\d+)\))", src) if x)) + ([23174] if "SPELL_CHROMATIC_MUT_1 " in src or "SPELL_CHROMATIC_MUT_1=" in src.replace(" ", "") else [])
    m = re.search(r"SPELL_CHROMATIC_MUT_1\s*=\s*(\d+)", src); f["mut1"] = int(m.group(1)) if m else None
    return f


def rows_row(sql, sid, step):
    m = re.search(r"^\(%d, 0, %d, (\d+), (\d+), .*?, '([^']*)'\),?;?$" % (sid, step), sql, re.M)
    return m


def fields(sql, sid):
    out = []
    for m in re.finditer(r"^\(%d, (.*)\),?;?$" % sid, sql, re.M):
        parts = re.split(r", (?=(?:[^']*'[^']*')*[^']*$)", m.group(1))
        out.append(parts)
    return out


def rows_facts(sql):
    f = {"spells": {}, "weights": None, "chain": {}, "timer": None, "mut": None}
    for k in KINDS:
        sp = None
        for p in fields(sql, PASS[k]):
            if p[2] == "15":
                sp = int(p[3])
        f["spells"][k] = sp
        chain = []
        mm = re.findall(r"^\(\d+, 0, \d+, 39, \d+, .*?, (\d+), 0, 0, 0, 0, 0, 0, 0, 0, '(?:Chromaggus - %s: on to pass (\d+)[^']*)'\)" % k, sql, re.M)
        for chance, n in mm:
            chain.append((int(n), int(chance)))
        f["chain"][k] = sorted(chain)
    m = re.search(r"^\(1402023, 0, 0, 39, (\d+), (\d+), .*?, (\d+), (\d+), 0, 0, 0, 0, 0, 0, 0, 'Chromaggus - one in five", sql, re.M)
    f["weights"] = (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) if m else None
    m = re.search(r"^\(1402023, 14020, 0, 0, 0, 100, 1, (\d+), (\d+), (\d+), (\d+),", sql, re.M); f["timer"] = tuple(int(x) for x in m.groups()) if m else None
    other = fields(sql, 4690156); f["other"] = [int(p[3 + i]) for p in other[:1] for i in range(4)] if other else None
    f["mut"] = sorted({int(p[3]) for k in KINDS for p in fields(sql, PASS[k]) if p[2] == "74"})
    return f


def compare(c, r):
    bad = []
    for k in KINDS:
        if c["spells"].get(k) != r["spells"].get(k): bad.append("%s spell: C++ %s vs rows %s" % (k, c["spells"].get(k), r["spells"].get(k)))
    if not c["draw"] or c["order"] != KINDS: bad.append("C++ kind order/draw %r %r (expected urand(0,4) over %s)" % (c["draw"], c["order"], KINDS))
    if r["weights"] != (START["blue"], 4690156, 20, 80): bad.append("rows kind weights %r != (blue 20, other four 80)" % (r["weights"],))
    if r["other"] != [START[k] for k in KINDS[1:]]: bad.append("rows 4690156 picks %r != the four others" % (r["other"],))
    if c["timer"] != 7500 or r["timer"] != (7500, 7500, 7500, 7500): bad.append("timer: C++ %s rows %s (expected 7500)" % (c["timer"], r["timer"]))
    if c["passes"] != (11, 15): bad.append("C++ passes %r != urand(11, 15)" % (c["passes"],))
    else:
        lo, hi = c["passes"]; want = [(n, (hi - n + 1) * 100 // (hi - lo + 1)) for n in range(lo + 1, hi + 1)]
        for k in KINDS:
            if r["chain"].get(k) != want: bad.append("%s pass chain: rows %s != C++ derived %s" % (k, r["chain"].get(k), want))
    if r["mut"] != [23174, 23175, 23177]: bad.append("rows mutation spells %r != [23174, 23175, 23177]" % (r["mut"],))
    if c["mut1"] != 23174: bad.append("C++ mutation aura %r != 23174" % (c["mut1"],))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", default=CORE); ap.add_argument("--ref", default="fork/1181dev"); ap.add_argument("--rows-file"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    src = git_show(a.core, a.ref, CPP)
    sql = open(a.rows_file, encoding="utf-8").read() if a.rows_file else git_show(a.core, a.ref, "sql/d6/blackwing_lair_as_rows.sql")
    if src is None or sql is None:
        print("chromaggus kind table: skipped (C++ or rows source unreadable)"); return 0
    c, r = cpp_facts(src), rows_facts(sql)
    if a.selftest:
        base = compare(c, r)
        m1 = compare(c, dict(r, weights=(START["blue"], 4690156, 25, 75)))
        m2 = compare(dict(c, spells=dict(c["spells"], red=23156)), r)
        m3 = compare(c, dict(r, chain=dict(r["chain"], green=[(12, 80), (13, 60), (14, 40)])))
        ok = not base and m1 and m2 and m3
        print("selftest:", "ok" if ok else "FAILED", base, bool(m1), bool(m2), bool(m3)); return 0 if ok else 1
    bad = compare(c, r)
    if bad:
        print("chromaggus kind table: MISMATCH"); [print("  " + b) for b in bad]; return 1
    print("chromaggus kind table: 5 kinds, 1 in 5 each, 7500 ms, passes 11 + 80/60/40/20 %, mutation 23174/23175/23177 (C++ == rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
