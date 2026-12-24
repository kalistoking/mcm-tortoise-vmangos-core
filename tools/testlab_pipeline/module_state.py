#!/usr/bin/env python3
"""Switch content modules between their states on an installed server: no compile, no reinstall, one restart.

  module_state.py --db-repo <dir> --world <db> --conf-dir <server>/etc/modules --set mod-x=rows [--set mod-y=disabled]
                  [--core-dir <dir>] [--host 127.0.0.1] [--port 3306] [--user mangos] [--mysql mysql] [--dry-run]

States: on = the module's C++ runs; rows = its C++ is off and its database rows run; disabled = its content is gone.
--print-states (with --world and --conf-dir, no --set) writes nothing and prints "<module> <state>" for every module
that can be switched; the installers' database update reads it, so that it keeps what was switched here.

The password is read from MYSQL_PWD. Stop the world server (or restart it afterwards).

The world database holds different rows per state. The tool builds, in two scratch databases beside the world, the world
an installation of the old states and of the new ones would give (base, updates, script names, module SQL), and applies
their difference to the installed world: a column the two states do not differ in keeps what the installed world has.
The states it last applied are kept in the world's table mcm_module_state; before the first run they are read from the
module configs. It writes <module>.Enable and <module>.Cpp into the configs. A module whose config is missing there was not
built and cannot be switched.
"""
import argparse
import collections
import glob
import os
import re
import subprocess
import sys
import tempfile

from module_sql_gate import NOT_CONTENT

HERE = os.path.dirname(os.path.abspath(__file__))
STATES = ("on", "rows", "disabled")


class Server:
    def __init__(self, args):
        self.command = [args.mysql, "-h" + args.host, "-P" + str(args.port), "-u" + args.user,
                        "--default-character-set=utf8mb4", "--max-allowed-packet=512M"]

    def run(self, data, db=None, what="SQL"):
        result = subprocess.run(self.command + ["-N", "-B", "-r"] + ([db] if db else []), input=data, capture_output=True)
        if result.returncode:
            raise SystemExit("module_state: %s failed: %s" % (what, result.stderr.decode("utf-8", "replace")))
        return result.stdout.decode("utf-8", "replace")

    def query(self, sql, db=None):
        return [line.rstrip("\r").split("\t") for line in self.run(sql.encode("utf-8"), db).split("\n") if line.rstrip("\r")]

    def apply(self, path, db):
        with open(path, "rb") as fh:
            self.run(fh.read(), db, path)

    def tables(self, db):
        return [t for t, kind in self.query("SHOW FULL TABLES", db) if kind == "BASE TABLE"]

    def fresh(self, db):
        self.run(("DROP DATABASE IF EXISTS `%s`; CREATE DATABASE `%s`;" % (db, db)).encode())

    def copy(self, source, target):
        self.fresh(target)
        sql = ["SET FOREIGN_KEY_CHECKS=0; SET SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO';"]
        for t in self.tables(source):
            sql.append("CREATE TABLE `%s` LIKE `%s`.`%s`; INSERT INTO `%s` SELECT * FROM `%s`.`%s`;" % (t, source, t, t, source, t))
        self.run("\n".join(sql).encode(), target)


def read_conf(path, module, key):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        found = re.findall(r"(?m)^\s*%s\.%s\s*=\s*\"?(\w+)" % (re.escape(module), key), fh.read())
    return found[-1] if found else "1"


def write_conf(path, module, key, value):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        text = fh.read()
    line = "%s.%s = %s" % (module, key, value)
    text, count = re.subn(r"(?m)^[ \t]*%s\.%s[ \t]*=[^\r\n]*" % (re.escape(module), key), line, text)
    if not count:
        text = text.rstrip("\r\n") + "\n\n" + line + "\n"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def current_states(server, args, modules):
    """module -> state, and the modules that can be switched (those with a config)."""
    recorded = {}
    if server.query("SHOW TABLES LIKE 'mcm_module_state'", args.world):
        recorded = dict(server.query("SELECT module, state FROM mcm_module_state", args.world))
    states, built = {}, set()
    for module in modules:
        conf = os.path.join(args.conf_dir, module + ".conf")
        if not os.path.isfile(conf):
            # a module without any config is always built and cannot be switched; one whose config is missing was not built
            dist = os.path.join(args.core_dir, "modules", module, "conf", module + ".conf.dist")
            states[module] = "disabled" if os.path.isfile(dist) else "on"
            continue
        built.add(module)
        if read_conf(conf, module, "Enable") == "0":
            state = "disabled"
        elif read_conf(conf, module, "Cpp") == "0" and not NOT_CONTENT.match(module):
            state = "rows"
        else:
            state = "on"
        states[module] = recorded.get(module, state)
    return states, built


def build_world(server, args, template, target, states):
    """The world an installation with these states would give, from the template (base plus updates)."""
    server.copy(template, target)
    selected = sorted(m for m, s in states.items() if s != "disabled")
    disabled = sorted(m for m, s in states.items() if s == "disabled")
    cpp_off = sorted(m for m, s in states.items() if s == "rows")
    with tempfile.TemporaryDirectory() as folder:
        names = os.path.join(folder, "names.sql")
        command = [sys.executable, os.path.join(HERE, "unbuilt_script_names.py"), "--core-dir", args.core_dir,
                   "--built", ",".join(selected), "--off", ",".join(disabled), "--cpp-off", ",".join(cpp_off), "--out", names]
        subprocess.run(command, check=True, capture_output=True)
        server.apply(names, target)
    files = []
    for module in selected:
        for path in glob.glob(os.path.join(args.core_dir, "modules", module, "data", "sql", "world", "*.sql")):
            if path.endswith(".cpp.sql") and module in cpp_off:
                continue
            if path.endswith(".rows.sql") and module not in cpp_off:
                continue
            files.append(path.replace("\\", "/"))
    for path in sorted(files):
        server.apply(path, target)
    server.apply(os.path.join(HERE, "dangling_battlemasters.sql"), target)


def literal_rows(server, db, table, columns):
    select = "SELECT CONCAT_WS(CHAR(9), %s) FROM `%s`" % (", ".join("QUOTE(`%s`)" % c for c in columns), table)
    return collections.Counter(tuple(row) for row in server.query(select, db))


def delta(server, old, new, live):
    """SQL that applies to `live` what differs from `old` to `new`, and the tables it touches."""
    tables = sorted(set(server.tables(old)) & set(server.tables(new)))
    listed = ",".join("`%s`" % t for t in tables)
    sums = [dict((name.split(".", 1)[1], value) for name, value in server.query("CHECKSUM TABLE " + listed, db)) for db in (old, new)]
    sql, touched = [], []
    for table in tables:
        if sums[0][table] == sums[1][table]:
            continue
        touched.append(table)
        info = server.query("SHOW COLUMNS FROM `%s`" % table, old)
        columns = [row[0] for row in info]
        keys = [row[4] for row in server.query("SHOW KEYS FROM `%s` WHERE Key_name = 'PRIMARY'" % table, old)]
        l, a, b = "`%s`.`%s`" % (live, table), "`%s`.`%s`" % (old, table), "`%s`.`%s`" % (new, table)

        def on(x, y):
            return " AND ".join("%s.`%s` = %s.`%s`" % (x, k, y, k) for k in keys)

        if keys:
            sql.append("DELETE l FROM %s l JOIN %s a ON %s LEFT JOIN %s b ON %s WHERE b.`%s` IS NULL;"
                       % (l, a, on("l", "a"), b, on("b", "a"), keys[0]))
            rest = [c for c in columns if c not in keys]
            if rest:
                same = " AND ".join("BINARY a.`%s` <=> BINARY b.`%s`" % (c, c) for c in rest)
                sets = ", ".join("l.`%s` = IF(BINARY a.`%s` <=> BINARY b.`%s`, l.`%s`, b.`%s`)" % (c, c, c, c, c) for c in rest)
                sql.append("UPDATE %s l JOIN %s a ON %s JOIN %s b ON %s SET %s WHERE NOT (%s);"
                           % (l, a, on("l", "a"), b, on("b", "a"), sets, same))
            sql.append("REPLACE INTO %s SELECT b.* FROM %s b LEFT JOIN %s a ON %s WHERE a.`%s` IS NULL;"
                       % (l, b, a, on("a", "b"), keys[0]))
        else:
            before, after = literal_rows(server, old, table, columns), literal_rows(server, new, table, columns)
            for row, count in (before - after).items():
                where = " AND ".join("BINARY QUOTE(`%s`) <=> BINARY %s" % (c, quoted(v)) for c, v in zip(columns, row))
                sql.append("DELETE FROM %s WHERE %s LIMIT %d;" % (l, where, count))
            for row, count in (after - before).items():
                for _ in range(count):
                    sql.append("INSERT INTO %s (%s) VALUES (%s);" % (l, ", ".join("`%s`" % c for c in columns), ", ".join(row)))
    return sql, touched


def quoted(literal):
    """A string literal holding the text QUOTE() gave, to compare with QUOTE() of the live row."""
    return "'" + literal.replace("\\", "\\\\").replace("'", "\\'") + "'"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db-repo")
    parser.add_argument("--core-dir", default=os.path.join(HERE, "..", ".."))
    parser.add_argument("--world", required=True)
    parser.add_argument("--conf-dir", required=True)
    parser.add_argument("--set", action="append", default=[], metavar="MODULE=STATE")
    parser.add_argument("--print-states", action="store_true")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--user", default="mangos")
    parser.add_argument("--mysql", default="mysql")
    parser.add_argument("--scratch-prefix", help="names of the scratch databases (default: <world>_state)")
    parser.add_argument("--dry-run", action="store_true", help="list the tables that would change; write nothing")
    args = parser.parse_args(argv)
    if not args.print_states and not (args.db_repo and args.set):
        parser.error("--db-repo and --set are required")

    modules = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(args.core_dir, "modules", "*", "src")))
    wanted = {}
    for item in args.set:
        module, _, state = item.partition("=")
        if module not in modules or state not in STATES:
            parser.error("'%s': expected <module under modules/>=on|rows|disabled" % item)
        if state == "rows" and NOT_CONTENT.match(module):
            parser.error("%s is no content module: it has no rows state" % module)
        wanted[module] = state

    server = Server(args)
    old, built = current_states(server, args, modules)
    if args.print_states:
        for module in sorted(built):
            print(module, old[module])
        return 0
    missing = sorted(set(wanted) - built)
    if missing:
        parser.error("not built (no config in %s): %s" % (args.conf_dir, ", ".join(missing)))
    new = dict(old, **wanted)
    for module, state in sorted(wanted.items()):
        print("%s: %s -> %s" % (module, old[module], state))

    prefix = args.scratch_prefix or args.world + "_state"
    scratch = [prefix + "_base", prefix + "_old", prefix + "_new"]
    try:
        print("building the two reference worlds (some minutes) ...", flush=True)
        server.fresh(scratch[0])
        for path in sorted(glob.glob(os.path.join(args.db_repo, "sql", "base", "world", "*.sql"))) + \
                sorted(glob.glob(os.path.join(args.db_repo, "sql", "database_updates", "world", "*.sql"))):
            server.apply(path, scratch[0])
        build_world(server, args, scratch[0], scratch[1], old)
        build_world(server, args, scratch[0], scratch[2], new)
        sql, touched = delta(server, scratch[1], scratch[2], args.world)
        print("tables that change: %s" % (", ".join(touched) or "none"))
        if args.dry_run:
            return 0
        record = ["CREATE TABLE IF NOT EXISTS `%s`.mcm_module_state (module varchar(64) PRIMARY KEY, state varchar(8) NOT NULL);" % args.world]
        record += ["REPLACE INTO `%s`.mcm_module_state VALUES ('%s', '%s');" % (args.world, m, s) for m, s in sorted(new.items())]
        head = ["SET NAMES utf8mb4; SET FOREIGN_KEY_CHECKS=0; SET SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO';"]
        server.run("\n".join(head + sql + record).encode("utf-8"), args.world, "applying the difference")
    finally:
        for db in scratch:
            server.run(("DROP DATABASE IF EXISTS `%s`;" % db).encode())
    for module, state in sorted(wanted.items()):
        conf = os.path.join(args.conf_dir, module + ".conf")
        write_conf(conf, module, "Enable", "0" if state == "disabled" else "1")
        if state != "disabled" and not NOT_CONTENT.match(module):
            write_conf(conf, module, "Cpp", "0" if state == "rows" else "1")
    print("done. Restart the world server.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
