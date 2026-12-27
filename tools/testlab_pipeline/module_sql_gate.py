#!/usr/bin/env python3
"""The module gate for SQL: a content module's script binding or rows live in that module, nowhere else.

  module_sql_gate.py [--core-dir <dir>] [--db-repo <dir>]

Fails (exit 1) with a list when
  - a module's data/sql names a script that only another content module registers;
  - with --db-repo: an update of sql/database_updates names a script of a content module, or a file of the converted
    world's rows (sql/rows_package 63-66) names one or carries a row that standin_rows.py attributes to a content module;
  - with --db-repo: a module's data/sql writes a row of a test overlay (sql/lab_rows.py of that repository).
The bots checkout (modules/TortoiseBots) names its own plan legs after bosses: there a name counts only in a statement
that names a script_name column.
One published database update is let through by its exact path (PUBLISHED_UPDATE).
Not checked: sql/base (the one world both installations share), the stock-route files of sql/rows_package (below 63,
applied by apply.py to a stock vmangos world) and sql/tortoise_d6 (source files no installer applies).
"""
import argparse
import collections
import glob
import os
import re
import sys

from unbuilt_script_names import REGISTER, module_names

HERE = os.path.dirname(os.path.abspath(__file__))
# Modules that are not content: the installers' spell, system and infrastructure lists.
NOT_CONTENT = re.compile(r"^mod-(spells-.*|arena|bg-queue|cartographer|challenge-modes|chat-channels|client-commands|collection-.*|custom-.*|"
                         r"daily-quest-timer|dynamic-visibility|generic-spell-ai|gm-ticket-template|hardcore|honor-rules|"
                         r"miscellaneous|object-scaling|phase-quest|player-state|quest-cast-objective|shell-coin|shop|"
                         r"skill-race-class-mod|spell-tw-tables|sunnyglade|threat-meter|titles|transmog|waypoint-straight-path|"
                         r"xp-rules|tortoise-db-scripts|world-safe-locs|instance-data-slot|lab|probe|real|trttemplate)$")
ROWS_FILES = ("63_*.sql", "64_*.sql", "65_*.sql", "66_*.sql")
# Published and already applied by installs, so it is neither edited nor removed. It clears two script names that
# mod-event-mirage-raceway has registered since; the installers set them again with that module's SQL, which they apply
# after the database updates (-UpdateDb too). This one file only: any other central file that names them fails.
PUBLISHED_UPDATE = "sql/database_updates/world/20261224010500_world.sql"


def script_owners(core_dir):
    """script name -> the modules that register it."""
    owners = collections.defaultdict(set)
    for path in glob.glob(os.path.join(core_dir, "modules", "*", "src")):
        folder = os.path.dirname(path)
        for name in module_names(folder, REGISTER):
            owners[name].add(os.path.basename(folder))
    return owners


def named_scripts(path, owners):
    """(line number, script name) for every quoted script name of a SQL file, comments aside."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for number, line in enumerate(fh, 1):
            if line.lstrip().startswith(("--", "#")):
                continue
            for name in re.findall(r"'([A-Za-z_]\w*)'", line):
                if name in owners:
                    yield number, name


BOTS_MODULE = "TortoiseBots"


def binding_lines(path):
    """The line numbers of the statements of a SQL file that name a script_name column."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    found, statement = set(), []
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith(("--", "#")):
            continue
        statement.append((number, line))
        if line.rstrip().endswith(";") or number == len(lines):
            if any(re.search(r"script_?name", text, re.IGNORECASE) for _, text in statement):
                found.update(n for n, _ in statement)
            statement = []
    return found


def content_only(modules):
    """The owners when every one of them is a content module, else None: a shared name is not one module's content."""
    return modules if all(not NOT_CONTENT.match(m) for m in modules) else None


def check_modules(core_dir, owners):
    for path in sorted(glob.glob(os.path.join(core_dir, "modules", "*", "data", "sql", "**", "*.sql"), recursive=True)):
        module = os.path.relpath(path, os.path.join(core_dir, "modules")).split(os.sep)[0]
        bound = binding_lines(path) if module == BOTS_MODULE else None
        for number, name in named_scripts(path, owners):
            if bound is not None and number not in bound:
                continue
            if content_only(owners[name]) and module not in owners[name]:
                yield "%s:%d: script '%s' belongs to %s" % (path, number, name, ", ".join(sorted(owners[name])))


def check_central(db_repo, owners):
    central = sorted(glob.glob(os.path.join(db_repo, "sql", "database_updates", "**", "*.sql"), recursive=True))
    for pattern in ROWS_FILES:
        central += sorted(glob.glob(os.path.join(db_repo, "sql", "rows_package", pattern)))
    for path in central:
        if os.path.relpath(path, db_repo).replace(os.sep, "/") == PUBLISHED_UPDATE:
            continue
        for number, name in named_scripts(path, owners):
            if content_only(owners[name]):
                yield "%s:%d: script '%s' belongs to %s" % (path, number, name, ", ".join(sorted(owners[name])))


def check_db_repo(db_repo, core_dir, owners):
    yield from check_central(db_repo, owners)
    sys.path.insert(0, os.path.join(db_repo, "tools", "db"))
    import standin_rows
    try:
        parsed, origin, owned = standin_rows.load(os.path.abspath(db_repo), os.path.abspath(core_dir))
    except standin_rows.Unattributed as error:
        yield "rows package: %s" % error
        return
    counts = collections.Counter()
    for statement, sets, source in zip(parsed, owned, origin):
        for owner in sets:
            for module in owner or ():
                if module.startswith("mod-") and not NOT_CONTENT.match(module):
                    counts[(source, module, statement.table)] += 1
    for (source, module, table), count in sorted(counts.items()):
        yield "rows_package/%s: %d %s row(s) of %s" % (source, count, table, module)


def check_lab_rows(db_repo, core_dir):
    path = os.path.join(db_repo, "sql", "lab_rows.py")
    if not os.path.isfile(path):  # a database repository from before the check
        return
    sys.path.insert(0, os.path.dirname(path))
    import lab_rows
    for name in sorted(glob.glob(os.path.join(core_dir, "modules", "*", "data", "sql", "**", "*.sql"), recursive=True)):
        yield from lab_rows.check_file(name)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--core-dir", default=os.path.join(HERE, "..", ".."))
    parser.add_argument("--db-repo")
    args = parser.parse_args(argv)
    owners = script_owners(args.core_dir)
    found = list(check_modules(args.core_dir, owners))
    if args.db_repo:
        found += check_db_repo(args.db_repo, args.core_dir, owners)
        found += check_lab_rows(args.db_repo, args.core_dir)
    for line in found:
        print(line)
    print("module SQL gate: %d violation(s)%s" % (len(found), "" if args.db_repo else " (database repository not checked)"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
