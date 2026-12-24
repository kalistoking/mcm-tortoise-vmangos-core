#!/usr/bin/env python3
"""Writes SQL that clears the script names which only a module NOT built into this install registers.

A world whose data names a module's script ('boss_lucifron') logs "No script found for script_name" when that module is not built.
The names come from the module sources: every name a module registers (Name = "x", Script("x"), AddScript("x"), Register...("x")), minus every
string literal under src/ (names the core and the legacy scripts register) and minus the names the built modules register.
Only the tables ScriptMgr::LoadScriptNames reads are touched; a table or column that does not exist is skipped.

A module whose C++ switch is off in its config (--cpp-off) registers its spell scripts only, so its other names are cleared from every
table but spell_template.

usage: unbuilt_script_names.py --core-dir <core> --built mod-a,mod-b [--cpp-off mod-a] --out <file.sql> [--list]
"""
import argparse
import os
import re
import sys

REGISTER = re.compile(r'(?:\bName\s*=\s*|\b\w*Script\(\s*|\bAddScript\(\s*|\bRegister\w*\(\s*)"([A-Za-z0-9_]+)"')
LITERAL = re.compile(r'"([A-Za-z][A-Za-z0-9_]*)"')
# The lab's commands name scripts of other modules to find them (a type name); that binds nothing.
MENTIONS_ONLY = ("mod-lab",)
TABLES = ("areatrigger_template", "creature_template", "gameobject_template", "scripted_event_id",
          "spell_template", "map_template", "item_template")


def _sources(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "build")]
        for name in files:
            if name.endswith((".cpp", ".h", ".hpp", ".inl")):
                yield os.path.join(base, name)


COMMENTS = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return COMMENTS.sub("", handle.read())


def module_names(module_dir, pattern):
    found = set()
    for path in _sources(module_dir):
        found.update(pattern.findall(_read(path)))
    return found


def core_literals(core_dir):
    found = set()
    for path in _sources(os.path.join(core_dir, "src")):
        found.update(LITERAL.findall(_read(path)))
    return found


def unbuilt_names(core_dir, built, off=()):
    """Names to unbind. A module in `off` was switched off by the user: its names are unbound even where the core also
    carries a script of that name, so that only the rows run."""
    modules_dir = os.path.join(core_dir, "modules")
    keep = set(core_literals(core_dir))
    registered, switched_off, built_literals = set(), set(), set()
    for entry in sorted(os.listdir(modules_dir)):
        path = os.path.join(modules_dir, entry)
        if not os.path.isdir(path) or not os.path.isdir(os.path.join(path, "src")):
            continue
        names = module_names(path, REGISTER)
        if entry in built:
            if entry not in MENTIONS_ONLY:
                built_literals.update(module_names(path, LITERAL))
        else:
            registered.update(names)
            if entry in off:
                switched_off.update(names)
    return sorted((registered - keep - built_literals) | (switched_off - built_literals))


def cpp_off_names(core_dir, built, cpp_off, off=()):
    """Names to unbind outside spell_template: registered only by modules whose C++ is switched off."""
    built_on = set(built) - set(cpp_off)
    kept = set()
    for module in cpp_off:
        path = os.path.join(core_dir, "modules", module, "rows_cpp_names.txt")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                kept.update(line.strip() for line in handle if line.strip() and not line.startswith("#"))
    return sorted(set(unbuilt_names(core_dir, built_on, off)) - set(unbuilt_names(core_dir, built, off)) - kept)


def build_sql(names, outside_spells=()):
    lines = ["-- script names registered only by modules that are not built into this install (unbuilt_script_names.py)"]
    if not names and not outside_spells:
        lines.append("SELECT 'no unbuilt module script names' AS note;")
        return "\n".join(lines) + "\n"
    for table in TABLES:
        table_names = sorted(set(names) | (set() if table == "spell_template" else set(outside_spells)))
        if not table_names:
            continue
        in_list = ",".join("'" + n + "'" for n in table_names)
        update = "UPDATE `%s` SET `script_name` = '' WHERE `script_name` IN (%s)" % (table, in_list)
        guard = ("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = '%s' "
                 "AND COLUMN_NAME = 'script_name'" % table)
        lines.append("SET @stmt = IF((%s) > 0, '%s', 'SELECT 1');" % (guard, update.replace("'", "''")))
        lines.append("PREPARE st FROM @stmt; EXECUTE st; DEALLOCATE PREPARE st;")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--core-dir", required=True)
    ap.add_argument("--built", default="")
    ap.add_argument("--off", default="", help="modules the user switched off (modules.off)")
    ap.add_argument("--cpp-off", default="", help="built modules whose <module>.Cpp is 0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--list", action="store_true", help="print the names")
    args = ap.parse_args(argv)
    built = {item for item in args.built.split(",") if item}
    off = {item for item in args.off.split(",") if item}
    cpp_off = {item for item in args.cpp_off.split(",") if item}
    names = unbuilt_names(args.core_dir, built, off)
    outside_spells = cpp_off_names(args.core_dir, built, cpp_off, off) if cpp_off else []
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(build_sql(names, outside_spells))
    if args.list:
        print("\n".join(names))
    print("unbuilt module script names: %d, C++ switched off: %d" % (len(names), len(outside_spells)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
