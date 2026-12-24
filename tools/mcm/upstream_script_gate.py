#!/usr/bin/env python3
"""Gate on the scripts the core itself registers (src/scripts).

A core script runs whenever no module replaces it, so each one needs a verdict in upstream_scripts.tsv:

  same    reviewed: behaves as Tortoise does. The file's code hash is pinned, so a changed body needs a new review.
  module  a mod-spells-* module replaces it, and every install selection that runs content builds that module.
  differs known to behave unlike Tortoise where the module is not loaded. Listed, and failing with --strict.
  unnamed no script_name row of the worlds named it at review time, so it never ran and was not reviewed. Data
          that starts naming it needs a review and a new verdict (the gate cannot read a database).

The build fails on a registration without a verdict, a stale row, a pinned file that changed, a "module" row
whose module does not register the name or is missing from the installers' rows selection.

  python upstream_script_gate.py [--root <core>] [--strict] [--update]

--update rewrites the hashes (after a review of the changed files); it never adds or changes a verdict.
"""
import argparse
import hashlib
import io
import os
import re
import sys

HEADER = "# name\tverdict\tfile\tcode hash (same/differs)\tnote\n"
NAME = re.compile(r'\b\w+\s*->\s*Name\s*=\s*"([^"]+)"\s*;|\bRegister(?:Spell|Aura|SpellAndAura)Script\s*\(\s*"([^"]+)"')
REGISTER_SELF = re.compile(r"->\s*RegisterSelf\s*\(")


def code(path):
    """The source without comments and whitespace."""
    with io.open(path, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    token = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|/\*.*?\*/|//[^\n]*', re.S)
    text = token.sub(lambda m: " " if m.group(0).startswith("/") else m.group(0), text)
    return text


def digest(path):
    return hashlib.sha1(" ".join(code(path).split()).encode("utf-8")).hexdigest()[:12]


def registrations(folder):
    """name -> source file (relative to folder), plus the files whose registrations cannot all be read."""
    names, unreadable = {}, []
    for base, _, files in os.walk(folder):
        for file_name in sorted(files):
            if not file_name.endswith(".cpp") or file_name == "ScriptLoader.cpp":
                continue
            path = os.path.join(base, file_name)
            text = code(path)
            relative = os.path.relpath(path, folder).replace(os.sep, "/")
            found = NAME.findall(text)
            for direct, helper in found:
                names[direct or helper] = relative
            if len(REGISTER_SELF.findall(text)) > sum(1 for direct, _ in found if direct):
                unreadable.append(relative)
    return names, unreadable


def rows_spell_modules(root):
    """The spell modules both installers add to the rows selection."""
    pipeline = os.path.join(root, "tools", "testlab_pipeline")
    result = None
    for file_name, pattern in (("Install-Testlab.ps1", r"\$script:RowsSpellModules = @\(([^)]*)\)"),
                               ("setup-testlab.sh", r"ROWS_SPELL_MODULES=\(([^)]*)\)")):
        with io.open(os.path.join(pipeline, file_name), encoding="utf-8") as handle:
            match = re.search(pattern, handle.read())
        found = set(re.findall(r'"([^"]+)"', match.group(1))) if match else set()
        result = found if result is None else result & found
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()

    scripts = os.path.join(args.root, "src", "scripts")
    manifest = os.path.join(args.root, "tools", "mcm", "upstream_scripts.tsv")
    names, unreadable = registrations(scripts)
    rows = {}
    with io.open(manifest, encoding="utf-8") as handle:
        for line in handle:
            if line.strip() and not line.startswith("#"):
                name, verdict, file_name, pinned, note = (line.rstrip("\r\n").split("\t") + [""] * 3)[:5]
                rows[name] = [verdict, file_name, pinned, note]

    if args.update:
        for name, row in rows.items():
            if name in names:
                row[1] = names[name]
                row[2] = "" if row[0] in ("module", "unnamed") else digest(os.path.join(scripts, names[name]))
        with io.open(manifest, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(HEADER)
            for name in sorted(rows):
                handle.write("\t".join([name] + rows[name]) + "\n")

    failures, open_rows = [], []
    for file_name in unreadable:
        failures.append("%s: a RegisterSelf() without a literal Name, the gate cannot see it" % file_name)
    for name in sorted(set(names) - set(rows)):
        failures.append("%s (%s): registered by the core without a verdict" % (name, names[name]))
    for name in sorted(set(rows) - set(names)):
        failures.append("%s: in upstream_scripts.tsv, but the core does not register it" % name)

    modules = os.path.join(args.root, "modules")
    in_rows = rows_spell_modules(args.root)
    provided = {}
    for module in in_rows:
        for name in registrations(os.path.join(modules, module, "src"))[0]:
            provided[name] = module
    for name in sorted(set(rows) & set(names)):
        verdict, _, pinned, note = rows[name]
        if verdict == "module":
            if name not in provided:
                failures.append("%s: verdict module, but no spell module of the rows selection registers it" % name)
            continue
        if verdict == "unnamed":
            continue
        if verdict not in ("same", "differs"):
            failures.append("%s: unknown verdict %r" % (name, verdict))
            continue
        if pinned != digest(os.path.join(scripts, names[name])):
            failures.append("%s (%s): the code changed since its review; review it, then --update" % (name, names[name]))
        if verdict == "differs":
            open_rows.append("%s: %s" % (name, note))

    for line in failures:
        print("upstream script gate: " + line)
    for line in open_rows:
        print("upstream script gate: %s differs from Tortoise -- %s" % ("FAIL" if args.strict else "open", line))
    bad = len(failures) + (len(open_rows) if args.strict else 0)
    print("upstream script gate: %d core scripts, %d open, %d failures" % (len(names), len(open_rows), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
