#!/usr/bin/env python3
"""Every mangos_string id the code names in Language.h must exist in the world database.

A missing row reaches the player as the text "<error>". Point it at an installed world:
  lang_string_gate.py --mysql <client> --db <world> [--host H --port P --user U]
The password is read from MYSQL_PWD.
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def named_ids():
    """{LANG_ name: id} of the names some source file other than Language.h uses."""
    header = (ROOT / "src/game/Language.h").read_text(encoding="latin-1")
    enum = {n: int(v) for n, v in re.findall(r"^\s*(LANG_\w+)\s*=\s*(\d+)", header, re.M)}
    used = set()
    for top in ("src", "modules"):
        for path in (ROOT / top).rglob("*"):
            if path.suffix in (".cpp", ".h") and path.name != "Language.h" and "TortoiseBots" not in path.parts:
                used.update(re.findall(r"\bLANG_\w+", path.read_text(encoding="latin-1")))
    return {n: v for n, v in enum.items() if n in used}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mysql", default="mysql")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", default="3306")
    p.add_argument("--user", default="mangos")
    p.add_argument("--db", required=True)
    a = p.parse_args()
    rows = subprocess.run(
        [a.mysql, f"-h{a.host}", f"-P{a.port}", f"-u{a.user}", "-N", a.db, "-e", "SELECT entry FROM mangos_string"],
        check=True, capture_output=True, text=True).stdout.split()
    have = {int(r) for r in rows}
    names = named_ids()
    missing = sorted((v, n) for n, v in names.items() if v not in have)
    for value, name in missing:
        print(f"missing mangos_string {value}: {name}")
    print(f"lang string gate: {len(names)} ids used, {len(missing)} missing")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
