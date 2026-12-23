#!/usr/bin/env python3
"""Coverage matrix of a raid SHEET against its cards (stdlib only, deterministic for one tree and one runs folder).

Reads SHEET.md in config.folder (every mechanic row of the unit sections, Instance, Parity D and Objects) and every
`<prefix>*/card.toml` below it, links a row to a step when its id is cited in one of the step's clause quotes (a clause
link), in a comment of the step's actions or in its title (a step link with no clause), and to the card when it is cited
only in the card's header or title (card-level). Writes COVERAGE.md in config.folder.

A raid wrapper builds its Config and calls run(); the wrapper's command line is:
    python coverage_matrix.py            # writes COVERAGE.md, reads the latest runs from the runs folder
    python coverage_matrix.py --no-runs  # leaves the run column out
    python coverage_matrix.py --check    # exits 1 if COVERAGE.md is not what the script would write
"""
import glob
import os
import re
import sys
import tomllib

RUNS_DEFAULT = os.environ.get("TORTOISE_RUNS", "tortoise-runs")
ID = re.compile(r"^[A-Z]{1,2}\d+$")


class Config:
    """A raid's names and paths; everything that differs between raids lives here."""

    def __init__(self, folder, prefix, title, raid_name, generator_name, gaps):
        self.folder = os.path.abspath(folder)
        self.prefix = prefix
        self.title = title
        self.raid_name = raid_name
        self.generator_name = generator_name
        self.gaps = gaps

    def short(self, card):
        """The card id without the raid prefix, as the matrix writes it."""
        return card[len(self.prefix):]


def read(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


# ---------------------------------------------------------------- SHEET
def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_sheet(config):
    """Rows in SHEET order: dicts id, mech, cls, cards, section."""
    rows, section, header = [], "", None
    card_re = re.escape(config.prefix) + r"[a-z0-9-]+"
    for line in read(os.path.join(config.folder, "SHEET.md")).split("\n"):
        if line.startswith("## "):
            section, header = line[3:].strip(), None
            continue
        if line.startswith("### "):
            header = None
            continue
        if not line.startswith("|"):
            continue
        cells = split_row(line)
        if cells and set(cells[0]) <= set("-: "):
            continue
        if cells[0] in ("#", "D", "GO", "Entry", "Tag"):
            header = [c.lower() for c in cells]
            continue
        if header is None:
            continue
        rid = cells[0]
        if not (ID.match(rid) or (header[0] == "go" and rid.isdigit())):
            continue
        if section.startswith("Parity D"):
            rows.append(dict(id=rid, mech="%s: %s" % (cells[2], cells[3][:90]), cls="D", cards=[], section=section,
                             rowsof=re.findall(r"[A-Z]{1,2}\d+", cells[1])))
        elif header[0] == "go":
            rows.append(dict(id=rid, mech=cells[1], cls="GO", cards=re.findall(card_re, cells[3]), section=section,
                             rowsof=re.findall(r"[A-Z]{1,2}\d+", cells[2])))
        else:
            ci, ki = header.index("class"), header.index("card")
            rows.append(dict(id=rid, mech=cells[1], cls=cells[ci], cards=re.findall(card_re, cells[ki]), section=section,
                             rowsof=[]))
    return rows


# ---------------------------------------------------------------- cards
IDTOK = re.compile(r"(?<![A-Za-z0-9])([A-Z]{1,2})(\d{1,2})(?:-([A-Z]{1,2})?(\d{1,2}))?(?![A-Za-z0-9])")


def ids_in(text, known):
    """Row ids cited in a text: single ids, `K1-K3` / `A2-A6` ranges, `O4/O11` lists."""
    out = set()
    for m in IDTOK.finditer(text):
        a, n1, b, n2 = m.groups()
        if n2 is not None and (b is None or b == a) and int(n2) >= int(n1):
            for n in range(int(n1), int(n2) + 1):
                if "%s%d" % (a, n) in known:
                    out.add("%s%d" % (a, n))
        else:
            if "%s%s" % (a, n1) in known:
                out.add("%s%s" % (a, n1))
            if n2 is not None and b and "%s%s" % (b, n2) in known:
                out.add("%s%s" % (b, n2))
    return out


def numbers_in(text):
    return set(re.findall(r"(?<![\d.])(\d{5,6})(?![\d.])", text))


def head_of(quote):
    """The citation head of a clause quote: the text after `Expected: ` up to the first `(` or `:`, so an id named only in the
    explanation (`D7 ... not claimed`) is no citation."""
    q = re.sub(r"^(Expected|Must not|Premise|State): ", "", quote)
    return re.split(r"[(:]", q, maxsplit=1)[0]


def parse_cards(config, known):
    cards = {}
    for path in sorted(glob.glob(os.path.join(config.folder, "*", config.prefix + "*", "card.toml"))):
        cid = os.path.basename(os.path.dirname(path))
        raw = read(path)
        data = tomllib.loads(raw)
        head = raw.split("[[step]]", 1)[0]
        blocks = raw.split("\n[[step]]")[1:]
        steps = []
        for i, st in enumerate(data.get("step", [])):
            comments = " ".join(re.findall(r"\}\s*,?\s*#(.*)$", blocks[i] if i < len(blocks) else "", re.M))
            clauses = []
            for c in st.get("checks", []):
                kind = "forbid" if "forbid" in c else "expect" if "expect" in c else "forbid_err" if "forbid_err" in c else "eyes" if "eyes" in c else "other"
                text = " ".join(str(c.get(k, "")) for k in ("expect", "forbid", "quote")) + " " + " ".join(c.get("any", []))
                clauses.append(dict(kind=kind, premise=bool(c.get("premise")) or str(c.get("quote", "")).startswith("Premise"),
                                    ids=ids_in(head_of(str(c.get("quote", ""))), known), nums=numbers_in(text)))
            steps.append(dict(name=st.get("name", "?"), idx=i + 1, clauses=clauses,
                              textids=ids_in(st.get("card_text", "") + " " + st.get("name", "") + " " + comments, known),
                              nums=numbers_in(comments + " " + st.get("card_text", ""))))
        title = data.get("card", {}).get("title", "")
        modes = "w1" if re.search(r"(?i)\bw1 only\b|rows only", head) else "both"
        cards[cid] = dict(steps=steps, headids=ids_in(head, known) | ids_in(title, known), title=title, modes=modes,
                          expect_fail=bool(re.search(r"^expect_fail", raw, re.M)))
    return cards


# ---------------------------------------------------------------- runs
def latest_runs(config):
    """card -> mode -> 'PASS n' / 'RED n' from the newest verdict.md per card and mode (folder name stamps sort by time)."""
    runs = os.environ.get("TRT_RUNS", RUNS_DEFAULT)
    prefix = re.escape(config.prefix)
    best = {}
    for d in glob.glob(os.path.join(runs, "w[12]-*", config.prefix + "*__pc__w[12]__*")):
        name = os.path.basename(d)
        m = re.match("(" + prefix + r"[a-z0-9-]+)__pc__(w[12])__(\d{8}-\d{6})$", name)
        v = os.path.join(d, "verdict.md")
        if not m or not os.path.exists(v):
            continue
        key = (m.group(1), m.group(2))
        if key not in best or m.group(3) > best[key][0]:
            best[key] = (m.group(3), v)
    out = {}
    for (card, mode), (stamp, v) in sorted(best.items()):
        first = read(v).split("\n", 1)[0]
        m = re.search(r"PRO\S+ (\d+) / NEPRO\S+ (\d+)", first)
        out.setdefault(card, {})[mode] = ("%s %s/%s" % ("PASS" if m and m.group(2) == "0" else "RED", m.group(1), m.group(2)) if m else "?")
    return out


# ---------------------------------------------------------------- the matrix
def link(rows, cards):
    """For each row: clause links, step-only links, card-level links, by card."""
    res = {}
    for r in rows:
        rid = r["id"]
        hits = []  # (card, step name, idx, clauses, premises)
        step_only, card_level = [], []
        for cid, c in cards.items():
            for st in c["steps"]:
                if r["cls"] == "GO":
                    cl = [k for k in st["clauses"] if rid in k["nums"] and k["kind"] != "eyes"]
                    textual = rid in st["nums"]
                else:
                    cl = [k for k in st["clauses"] if rid in k["ids"] and k["kind"] != "eyes"]
                    textual = rid in st["textids"]
                real = [k for k in cl if not k["premise"]]
                if cl:
                    hits.append((cid, st["name"], st["idx"], len(real), len(cl) - len(real)))
                elif textual:
                    step_only.append((cid, st["name"], st["idx"]))
            if r["cls"] != "GO" and rid in c["headids"]:
                card_level.append(cid)
        res[rid] = dict(hits=hits, step_only=step_only, card_level=card_level)
    return res


def fmt_steps(config, hit_list, step_only, card_level):
    parts = []
    for cid, name, idx, n, p in hit_list:
        parts.append("%s:%s" % (config.short(cid), name))
    for cid, name, idx in step_only:
        parts.append("%s:%s (step text only)" % (config.short(cid), name))
    for cid in card_level:
        if not any(h[0] == cid for h in hit_list) and not any(s[0] == cid for s in step_only):
            parts.append("%s (card-level)" % config.short(cid))
    return "; ".join(parts) if parts else "-"


# ---------------------------------------------------------------- random steps
def load_random_steps(config):
    """(card, step, world) -> entry from random_steps.toml: a step random by nature may be proven by one clean pass in 3-4 runs.
    An entry with an empty passed_run is a named step with no pass recorded yet."""
    path = os.path.join(config.folder, "random_steps.toml")
    if not os.path.exists(path):
        return {}
    data = tomllib.loads(read(path))
    return {(e["card"], e["step"], e["world"]): e for e in data.get("step", [])}


def random_text(entry, world):
    if entry.get("accepted"):
        runs = entry.get("runs") or []
        txt = "%s accepted by the owner (%s), no read pass (runs, none judged: %s)" % (world, entry["accepted"], ", ".join(runs))
    elif entry.get("passed_run"):
        runs = entry.get("runs") or []
        txt = "%s proven by 1 of %d runs (%s; runs: %s)" % (world, len(runs), entry["passed_run"], ", ".join(runs))
    else:
        txt = "%s random by nature: no pass recorded yet" % world
    return txt + (" [%s]" % entry["note"] if entry.get("note") else "")


# ---------------------------------------------------------------- the matrix
def render(config, rows, cards, links, runs, rand=None):
    rand = rand or {}
    m_rows = [r for r in rows if r["cls"] == "M"]

    def covered(r):
        return bool(links[r["id"]]["hits"])

    m_cov = [r for r in m_rows if covered(r)]
    m_step_text = [r for r in m_rows if not covered(r) and (links[r["id"]]["step_only"])]
    m_card_only = [r for r in m_rows if not covered(r) and not links[r["id"]]["step_only"] and links[r["id"]]["card_level"]]
    m_none = [r for r in m_rows if not covered(r) and not links[r["id"]]["step_only"] and not links[r["id"]]["card_level"]]
    by_cls = {}
    for r in rows:
        by_cls.setdefault(r["cls"], []).append(r)
    L = []
    L.append("# " + config.title)
    L.append("")
    L.append("GENERATED by `coverage_matrix.py` from SHEET.md and the %d `%s*/card.toml`; edit neither the matrix nor a card by hand, "
             "change the SHEET or `%s` and run the script again." % (len(cards), config.prefix, config.generator_name))
    L.append("")
    L.append("Link rule: a row is linked to a step when its id is cited in the head of the quote of one of the step's clauses (the text up to the first `(` or `:`) (`clauses` counts the "
             "Expected and Must-not clauses, premises apart as `+N prem`; eyes clauses never count). A row cited only in a step's title "
             "or action comments is `step text only` (no clause). A row cited only in a card's header or title is `card-level`. Object rows "
             "are linked by the GO number in a clause. Class as written in SHEET: M a card measures it, E excluded, U unmeasurable, "
             "D a divergence note (Parity D), GO an object row.")
    L.append("")
    L.append("The `latest run` column is the newest verdict per card and world in the runs folder, for the card.toml of THAT run: a card "
             "changed after it ran has a stale verdict until it runs again (`--no-runs` leaves the column out).")
    L.append("")
    L.append("## Random steps")
    L.append("")
    L.append("A step random by nature may be proven by one clean pass in 3-4 runs, but only when that pass READ the clause (not nelze); a red on "
             "a read clause is never averaged away. The pass and the runs are filled by hand in `random_steps.toml`; the `latest run` cell then "
             "reads `<world> proven by 1 of N runs (<run id>; runs: ...)`, or `random by nature: no pass recorded yet` while the entry is empty; "
             "an entry with `accepted = \"yes\"` reads `accepted by the owner, no read pass` and is not a proof.")
    L.append("")
    named = sorted(set((k[0], k[1]) for k in rand))
    L.append("Named steps: %s." % ("; ".join("%s:%s" % (config.short(c), st) for c, st in named) or "none"))
    L.append("")
    L.append("## Summary")
    L.append("")
    L.append("- Rows parsed: %d (%s)." % (len(rows), ", ".join("%s %d" % (k, len(v)) for k, v in sorted(by_cls.items()))))
    L.append("- M rows: %d. With at least one clause on a step: %d. Linked only by step text: %d. Linked only at card level: %d. "
             "No card step at all: %d." % (len(m_rows), len(m_cov), len(m_step_text), len(m_card_only), len(m_none)))
    L.append("- M rows with no clause: %s." % (", ".join(r["id"] for r in m_rows if not covered(r)) or "none"))
    for r in m_rows:
        if not covered(r) and r["id"] in config.gaps:
            L.append("  - gap %s: %s." % (r["id"], config.gaps[r["id"]]))
    for label, lst in (("no link at all", m_none), ("step text only, no clause", m_step_text), ("card-level only", m_card_only)):
        if lst:
            L.append("  - %s: %s" % (label, ", ".join(r["id"] for r in lst)))
    for k, why in (("E", "excluded by the SHEET (data the module does not own, start-up, restart, a defect with no consumer, a wait no "
                          "run affords): no card step by rule"),
                   ("U", "unmeasurable with the party: no card step by rule"),
                   ("D", "a divergence note between the two worlds, not a mechanic: it has no step of its own, its rows' steps carry it "
                         "(a clause that cites it is listed)"),
                   ("GO", "an object row: linked by its GO number in a clause")):
        lst = by_cls.get(k, [])
        if lst:
            w = [r["id"] for r in lst if links[r["id"]]["hits"]]
            L.append("- %s rows: %d, %s. With a clause citing them: %d%s." % (k, len(lst), why, len(w), " (%s)" % ", ".join(w) if w else ""))
    L.append("")
    L.append("## Matrix")
    L.append("")
    L.append("| row | class | card | step(s) | clauses | modes | latest run |")
    L.append("|---|---|---|---|---|---|---|")
    for r in rows:
        lk = links[r["id"]]
        n = sum(h[3] for h in lk["hits"])
        p = sum(h[4] for h in lk["hits"])
        clauses = "%d%s" % (n, " +%d prem" % p if p else "")
        card_names = [config.short(c) for c in r["cards"]]
        mode, run = "-", "-"
        used = sorted(set(h[0] for h in lk["hits"]) | set(s[0] for s in lk["step_only"]) | set(lk["card_level"])) or [config.prefix + c for c in card_names]
        if used:
            ms = set(cards[c]["modes"] for c in used if c in cards)
            mode = "w1" if ms == {"w1"} else "both"
            if runs is not None:
                rs = []
                for c in used:
                    if c in runs:
                        rsteps = sorted(set(h[1] for h in lk["hits"] if h[0] == c and any(k[:2] == (c, h[1]) for k in rand)))
                        plain = [h for h in lk["hits"] if h[0] == c and h[1] not in rsteps]
                        base = "" if rsteps and not plain else " ".join("%s %s" % (k, v) for k, v in sorted(runs[c].items()))
                        extra = ["%s: %s" % (st, random_text(rand[(c, st, wd)], wd))
                                 for st in rsteps for wd in ("w1", "w2") if (c, st, wd) in rand]
                        rs.append("%s: %s" % (config.short(c), "; ".join(([base] if base else []) + extra)))
                run = "; ".join(rs) if rs else "-"
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (r["id"], r["cls"], ", ".join(card_names) or "-",
                                                     fmt_steps(config, lk["hits"], lk["step_only"], lk["card_level"]), clauses, mode, run))
    L.append("")
    return "\n".join(L)


def run(config, argv):
    rows = parse_sheet(config)
    known = set(r["id"] for r in rows)
    cards = parse_cards(config, known)
    runs = None if "--no-runs" in argv else latest_runs(config)
    text = render(config, rows, cards, link(rows, cards), runs, load_random_steps(config))
    out = os.path.join(config.folder, "COVERAGE.md")
    if "--check" in argv:
        same = os.path.exists(out) and read(out) == text
        print("up to date" if same else "COVERAGE.md differs")
        sys.exit(0 if same else 1)
    with open(out, "wb") as f:
        f.write(text.encode("utf-8"))
    print("wrote COVERAGE.md: %d rows, %d cards" % (len(rows), len(cards)))
