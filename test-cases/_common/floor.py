"""The floor under a generator's teleport points (FD2, after Stratholme's FD1 table): every literal `.go xyz` a card generator writes
takes its z from here, so the card carries the server's floor + 0.25 and `trt lint-cards` (rule `teleport-floor`) finds it clean.

Why: `.go xyz` takes its z as written (Commands.cpp:8301). A z under the floor is recalled by the anti-undermap check (about +2.5 yd a
try; the ~22 yd "falls" of Stratholme r219 were route hops 14-106 yd under the terrain), a z over it is a fall. benilla seats an
arrival 0.25 yd up (mover.rs ARRIVAL_LIFT), so the point to write is the floor + 0.25.

The rule (`Floors.z(map, x, y, z_hint, what)`), the lint's `--fix-z` rule:

* the floors of the column at x, y that One can stand on (`standable`: a floor with another floor less than HEADROOM = 2 yd over it is
  the underside of a slab or a step) that lie within WIN = 2 yd of the hint must be exactly one, f;
* z := round(f + 0.25, 2) (round, never ceil);
* the server's floor from that z (GetHeightStatic from z + 2) must be f again (within 0.02).

Anything else raises FloorError (a SystemExit: the generator stops) naming the point, the hint and the whole column, so a human picks the
point: a new hint, a new x, y, or a `# floor-ok: <why>` on the card's line for a point off the floor on purpose (and then no floor_z()).

Offline and deterministic: the floors come from a small checked-in table next to the generator (`<gen>_floor.tsv`: map, x, y, z as
`%.2f`, the server's floor, every floor of the column, the nearest surface over z), never from a server or a DB.

* A plain run (`python <gen>.py`) reads the table; a point the table lacks is asked of `tools/vmapfloor` (`vmapfloor batch`, the port of
  TerrainInfo::GetHeightStatic over the extracted maps / vmaps; the exe from VMAPFLOOR, default <wow>/cargo-target/release/vmapfloor.exe,
  its data from VMAPFLOOR_DATA, default the exe's own `<wow>/data - pro 1.18.2_7272`). At the end (`finish()`) the table is written with
  exactly the rows the run asked, sorted. A fetched row goes through the table's own text form before it is used, so a run that fetched
  and a run that read the table answer the same.
* `--check` never calls the exe: a point the table lacks stops the generator (run it plainly where the exe and the data are), and a table
  whose rows are not exactly the asked ones is out of date like a card. So `--check` is reproducible on a machine with neither.
* `--floors` (refresh) asks every point of the exe again, the way to take a new extract (and the only reason to).

The floors are the server's only on the same extract the server reads: `tools/vmapfloor/README.md`, the data version check.

Use (a generator):

    sys.path.insert(0, os.path.join(ROOT, "_common"))
    import floor as FL
    FLOOR = FL.Floors(os.path.join(HERE, "xx_floor.tsv"), "test-cases/<Dungeon>/xx_cards.py", check=CHECK_ONLY)
    OUTSIDE = FLOOR.go(1, -4708, -3727, 54, "outside")        # ".go xyz -4708 -3727 54.86 1"
    ...
    DIRTY += FLOOR.finish()                                    # in main(), with the cards
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

LIFT = 0.25  # yd over the floor: benilla's arrival seat
WIN = 2.0  # yd: the floor a point means lies within this of its hint
HEADROOM = 2.0  # yd: a floor with another one less than this over it is no place to stand
PROOF = 0.02  # yd: the server's floor from the written z must be the chosen floor within this
VMAPFLOOR = os.environ.get("VMAPFLOOR", "vmapfloor")
VMAPFLOOR_DATA = os.environ.get("VMAPFLOOR_DATA")
GO_XYZ = re.compile(r"\.go xyz (\S+) (\S+) (\S+)(?: (\d+))?")


class FloorError(SystemExit):
    """A point the floor rule gives no single answer for (or the table cannot answer): the generator stops, a human decides."""


def key(m, x, y, z):
    return (int(m), "%.2f" % x, "%.2f" % y, "%.2f" % z)


def standable(col):
    s = sorted(col)
    return [f for i, f in enumerate(s) if i + 1 == len(s) or s[i + 1] - f >= HEADROOM]


def _cells(floor, floors, above):
    """A row's table cells (the text form every row goes through)."""
    return ("none" if floor is None else "%.4f" % floor, ",".join("%.3f" % v for v in floors), above)


def _parse(cells):
    floor, floors, above = cells
    return (None if floor == "none" else float(floor), [float(v) for v in floors.split(",") if v], above)


def vmapfloor(keys):
    """vmapfloor batch over the keys: {key: (floor, [floors], above)}, each through the table's text form."""
    if not os.path.exists(VMAPFLOOR):
        raise FloorError("floor: %d point(s) are not in the table and %s is not here (set VMAPFLOOR): first %s"
                         % (len(keys), VMAPFLOOR, " ".join(keys[0][1:])))
    tmp = tempfile.mkdtemp(prefix="floor_")
    try:
        src, dst = os.path.join(tmp, "in.tsv"), os.path.join(tmp, "out.tsv")
        with open(src, "w", encoding="utf-8", newline="") as f:
            for i, k in enumerate(keys):
                f.write("k%d\t%d\t%s\t%s\t%s\n" % ((i,) + k))
        cmd = [VMAPFLOOR] + (["--data", VMAPFLOOR_DATA] if VMAPFLOOR_DATA else []) + ["batch", src, dst]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        out = {}
        with open(dst, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\r\n").split("\t")
                if not p[0].startswith("k"):
                    continue
                p += [""] * (11 - len(p))
                floor = None if p[7] in ("", "none") else float(p[7])
                out[keys[int(p[0][1:])]] = _parse(_cells(floor, [float(v) for v in p[9].split(",") if v], p[10]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    lost = [k for k in keys if k not in out]
    if lost:
        raise FloorError("floor: vmapfloor gave no row for %s" % (lost[0],))
    return out


class Floors:
    """One generator's floor table (see the module doc)."""

    def __init__(self, tsv, gen, check=False, refresh=None):
        self.tsv, self.gen, self.check = tsv, gen, check
        self.refresh = ("--floors" in sys.argv) if refresh is None else refresh
        self.rows = {} if self.refresh else self._load()
        self.fresh = set()  # keys fetched by this run (refresh: each is asked once)
        self.asked = set()
        self.used = set()  # (map, "%g" x, "%g" y, "%g" z) of every point z() answered

    def _load(self):
        rows = {}
        if not os.path.exists(self.tsv):
            return rows
        with open(self.tsv, encoding="utf-8", newline="") as f:
            for line in f:
                p = line.rstrip("\r\n").split("\t")
                if len(p) != 7 or p[0] == "map" or p[0].startswith("#"):
                    continue
                rows[(int(p[0]), p[1], p[2], p[3])] = _parse(p[4:7])
        return rows

    def fail(self, msg):
        raise FloorError("%s, floor: %s" % (os.path.basename(self.gen), msg))

    def row(self, m, x, y, z, what=""):
        """(the server's floor from z + 2 or None, [every floor of the column], the nearest surface over z) at the point."""
        k = key(m, x, y, z)
        self.asked.add(k)
        if k not in self.rows:
            if self.check:
                self.fail("%s%g %g %g (map %d) is not in %s: run `python %s` where vmapfloor and the data are"
                          % (what + ": " if what else "", x, y, z, m, os.path.basename(self.tsv), self.gen))
            self.rows.update(vmapfloor([k]))
            self.fresh.add(k)
        return self.rows[k]

    def floor_of(self, m, x, y, z, what):
        """The one standable floor within WIN of z at x, y."""
        row = self.row(m, x, y, z, what)
        near = [f for f in standable(row[1]) if abs(f - z) <= WIN]
        if len(near) != 1:
            self.fail("%s: %g %g %g (map %d) has %d standable floors within %g yd (server floor %s, column %s): a human picks the point"
                      % (what, x, y, z, m, len(near), WIN, "none" if row[0] is None else "%.3f" % row[0],
                         ",".join("%.3f" % v for v in row[1]) or "empty"))
        return near[0]

    def z(self, m, x, y, z_hint, what):
        """The z a teleport to x, y (meant at about z_hint) carries: round(floor + 0.25, 2), proven by the server's floor from there."""
        f = self.floor_of(m, x, y, z_hint, what)
        zz = round(f + LIFT, 2)
        row = self.row(m, x, y, zz, what)
        if row[0] is None or abs(zz - (row[0] + LIFT)) > PROOF:
            self.fail("%s: %g %g (map %d): the server's floor from %g + 2 is %s, not %.3f" % (what, x, y, m, zz, row[0], f))
        self.used.add((int(m), "%g" % x, "%g" % y, "%g" % zz))
        return zz

    def go(self, m, x, y, z_hint, what):
        """`.go xyz x y z m` with z from z()."""
        return ".go xyz %g %g %g %d" % (x, y, self.z(m, x, y, z_hint, what), m)

    def strays(self, text, default_map=None):
        """The `.go xyz` literals of a card's text that z() did not answer (a run-time `..` build is skipped): each [(literal)]."""
        out = []
        for g in GO_XYZ.finditer(text):
            if '"' in g.group(0) or "'" in g.group(0) or ".." in g.group(0):
                continue
            mp = g.group(4) or default_map
            if mp is None or (int(mp), g.group(1), g.group(2), g.group(3)) not in self.used:
                out.append(g.group(0))
        return out

    def text(self):
        name = os.path.basename(self.tsv)
        head = ["# %s: the server's floor under every point %s asks one for (tools/vmapfloor batch, GetHeightStatic from z + 2;"
                % (name, os.path.basename(self.gen)),
                "# floors = every up-facing surface and the terrain in the column; above = the nearest surface over z). Generated: do not edit;",
                "# a run of `python %s` asks vmapfloor for a missing row (VMAPFLOOR=<vmapfloor.exe>, default <wow>/cargo-target/release),"
                % self.gen,
                "# --floors asks every row again, --check reads only this table (test-cases/_common/floor.py).",
                "map\tx\ty\tz\tfloor\tfloors\tabove"]
        keys = sorted(self.asked, key=lambda k: (k[0], float(k[1]), float(k[2]), float(k[3])))
        return "\n".join(head + ["\t".join(("%d" % k[0],) + k[1:] + _cells(*self.rows[k])) for k in keys]) + "\n"

    def finish(self):
        """Write the table with exactly the asked rows (in --check: compare only). Returns [the table's path] when it is (or was) out of
        date, else []."""
        text = self.text()
        old = None
        if os.path.exists(self.tsv):
            with open(self.tsv, encoding="utf-8", newline="") as f:
                old = f.read()
        if old == text:
            return []
        if not self.check:
            with open(self.tsv, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        return [self.tsv]
