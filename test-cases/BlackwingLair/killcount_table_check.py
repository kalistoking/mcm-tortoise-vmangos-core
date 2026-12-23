"""Static C++-vs-rows check of Victor Nefarius's kill count (SHEET VN-U1): the cap 42, Nefarian at cap-2, +1 per add death, which adds count.

C++: modules/mod-blackwing-lair/src/boss_victor_nefarius.cpp (read from the working tree of --core or `git show`).
Rows: sql/d6/blackwing_lair_as_rows.sql at fork/1181dev (--rows-ref / --rows-file): conditions 469241/469243 (object data 3 >= 40 / 42),
events 1016250/1016251 on those conditions, and the six `dead: one more killed` events whose script adds 1 to Victor's object data 3.
Exit 1 on a mismatch, 0 on match, 0 with a note when a source cannot be read (like classcall_table_check.py). `--selftest` mutates each side."""
import argparse, os, re, subprocess, sys

CORE = os.environ.get("TORTOISE_CORE", ".")
CPP = "modules/mod-blackwing-lair/src/boss_victor_nefarius.cpp"


def read_cpp(core, ref):
    try:
        return subprocess.run(["git", "-C", core, "show", ref + ":" + CPP], capture_output=True, text=True, check=True).stdout
    except Exception:
        return None


def read_rows(core, ref, path):
    if path:
        return open(path, encoding="utf-8").read()
    try:
        return subprocess.run(["git", "-C", core, "show", ref + ":sql/d6/blackwing_lair_as_rows.sql"], capture_output=True, text=True, check=True).stdout
    except Exception:
        return None


def cpp_facts(src):
    f = {}
    m = re.search(r"MAX_DRAKE_KILLED\s*=\s*(\d+)", src); f["cap"] = int(m.group(1)) if m else None
    m = re.search(r"MAX_DRAKE_KILLED\s*-\s*(\d+)\)\s*\)?\s*//", src) or re.search(r">=\s*\(MAX_DRAKE_KILLED\s*-\s*(\d+)\)", src)
    f["nef_off"] = int(m.group(1)) if m else None
    f["step"] = 1 if re.search(r"else\s*\n?\s*\+\+m_uiKilledAdds;", src) else None
    # the counted entries: every summoned add that is not Nefarian (SummonedCreatureJustDied: Nefarian returns before the else)
    f["drakes"] = {int(x) for x in re.findall(r"NPC_(?:BRONZE|BLUE|RED|GREEN|BLACK|CHROMATIC)_DRAKANOID\s*=\s*(\d+)", src)}
    return f


def rows_facts(sql):
    f = {}
    cond = {}
    for m in re.finditer(r"^\((\d+), 71, (\d+), (\d+), (\d+), (\d+), (\d+)\),?;?\s*$", sql, re.M):
        cond[int(m.group(1))] = tuple(int(m.group(i)) for i in range(2, 7))
    f["c40"], f["c42"] = cond.get(469241), cond.get(469243)
    ev = {}
    for m in re.finditer(r"^\((10162(?:50|51)), 10162, (\d+),", sql, re.M):
        ev[int(m.group(1))] = int(m.group(2))
    f["ev50"], f["ev51"] = ev.get(1016250), ev.get(1016251)
    f["or50"] = bool(re.search(r"^\(469264, -1, 469239, 469241,", sql, re.M))
    f["or51"] = bool(re.search(r"^\(469265, -1, 469239, 469243,", sql, re.M))
    drakes = set()
    for m in re.finditer(r"^\((\d+), (\d+), 43001, 6, 0, 100, 0, 0, 0, 0, 0, (\d+),.*'(?:[A-Za-z]+) Drakonid - dead: one more killed, on Victor Nefarius'", sql, re.M):
        eid, ent, script = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if re.search(r"^\(%d, 0, 0, 114, 3, 1, 1," % script, sql, re.M):
            drakes.add(ent)
    f["drakes"] = drakes
    return f


def compare(c, r):
    bad = []
    cap, off = c["cap"], c["nef_off"]
    if None in (cap, off, c["step"]): bad.append("C++: cap / Nefarian offset / +1 step not found: %r" % c)
    else:
        if not (r["c40"] and r["c42"]): bad.append("rows: conditions 469241/469243 missing")
        else:
            if r["c40"][1] != cap - off: bad.append("rows 469241 threshold %d != C++ %d-%d=%d" % (r["c40"][1], cap, off, cap - off))
            if r["c42"][1] != cap: bad.append("rows 469243 threshold %d != C++ %d" % (r["c42"][1], cap))
            if r["c40"][0] != 3 or r["c42"][0] != 3: bad.append("rows: the counter slot is not 3")
    if r["ev50"] != 469264 or r["ev51"] != 469265 or not r["or50"] or not r["or51"]: bad.append("rows: events 1016250/1016251 are not wired to 469264/469265 (map 469 AND slot 3 >= 40/42)")
    if c["drakes"] != r["drakes"]: bad.append("counted adds differ: C++ %s vs rows %s" % (sorted(c["drakes"]), sorted(r["drakes"])))
    return bad


def run(c, r):
    bad = compare(c, r)
    if bad:
        print("killcount table: MISMATCH"); [print("  " + b) for b in bad]; return 1
    print("killcount table: cap %d, Nefarian at %d, +1 per add death, %d add entries match (C++ == rows)" % (c["cap"], c["cap"] - c["nef_off"], len(c["drakes"])))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", default=CORE); ap.add_argument("--cpp-ref", default="fork/1181dev")
    ap.add_argument("--rows-ref", default="fork/1181dev"); ap.add_argument("--rows-file"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    src, sql = read_cpp(a.core, a.cpp_ref), read_rows(a.core, a.rows_ref, a.rows_file)
    if src is None or sql is None:
        print("killcount table: skipped (C++ or rows source unreadable)"); return 0
    c, r = cpp_facts(src), rows_facts(sql)
    if a.selftest:
        base = compare(c, r)
        m1 = compare(c, dict(r, c40=(3, 41, 1, 0, 2)))
        m2 = compare(c, dict(r, drakes=r["drakes"] - {14302}))
        m3 = compare(dict(c, cap=40), r)
        ok = not base and m1 and m2 and m3
        print("selftest:", "ok" if ok else "FAILED", base, bool(m1), bool(m2), bool(m3)); return 0 if ok else 1
    return run(c, r)


if __name__ == "__main__":
    sys.exit(main())
