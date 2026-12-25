#!/usr/bin/env python3
"""The SQL of a manual install that lives in this repository: the core migrations and the modules' SQL.

The database repository's setup script creates the databases and loads the world. This script does what is left, as the
installer does: every sql/migrations file whose id the database's migrations table lacks, then the SQL of the modules
(world first, each group in path order; module files may be applied again). Run it after a new install and again after
an update. It stops at the first failing file.

  python tools/apply_manual_sql.py --host H --port P --user U --password PW --prefix PREFIX [--mysql PATH]
                                   [--disable mod-a,mod-b]
"""
import argparse
import glob
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# suffix of a core migration -> database name suffix
MIGRATIONS = (("world", ""), ("characters", "_characters"), ("logon", "_logon"))
# folder under data/sql -> database name suffix
MODULE_FOLDERS = (("world", ""), ("character", "_characters"), ("characters", "_characters"), ("auth", "_logon"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default="3306")
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", default=os.environ.get("MYSQL_PWD", ""))
    parser.add_argument("--prefix", default="vmangos")
    parser.add_argument("--mysql", default=shutil.which("mariadb") or shutil.which("mysql"))
    parser.add_argument("--disable", default="", help="modules that are not built, separated by commas")
    args = parser.parse_args()
    if not args.mysql:
        sys.exit("no mariadb or mysql client found: give --mysql")

    command = [args.mysql, "-h" + args.host, "-P" + args.port, "-u" + args.user, "--default-character-set=utf8mb4",
               "--max-allowed-packet=512M"]
    environment = dict(os.environ, MYSQL_PWD=args.password)

    def run(database, data, what):
        result = subprocess.run(command + ["-N", "-B", database], input=data, capture_output=True, env=environment)
        if result.returncode:
            sys.exit("%s failed on %s: %s" % (what, database, result.stderr.decode("utf-8", "replace").strip()))
        return result.stdout.decode("utf-8", "replace").split()

    def apply(database, path):
        with io.open(path, "rb") as handle:
            run(database, handle.read(), os.path.relpath(path, ROOT))

    applied = 0
    for suffix, database_suffix in MIGRATIONS:
        database = args.prefix + database_suffix
        done = set(run(database, b"SELECT `id` FROM `migrations`;", "reading the applied migrations"))
        for path in sorted(glob.glob(os.path.join(ROOT, "sql", "migrations", "*_%s.sql" % suffix))):
            identifier = os.path.basename(path).split("_")[0]
            if len(identifier) != 14 or identifier in done:
                continue
            apply(database, path)
            if identifier not in run(database, b"SELECT `id` FROM `migrations`;", "reading the applied migrations"):
                sys.exit("%s did not record its id in %s" % (os.path.basename(path), database))
            applied += 1
    print("core migrations applied: %d" % applied)

    disabled = set(filter(None, args.disable.split(",")))
    files = []
    for folder, database_suffix in MODULE_FOLDERS:
        for path in glob.glob(os.path.join(ROOT, "modules", "*", "data", "sql", folder, "*.sql")):
            module = os.path.relpath(path, os.path.join(ROOT, "modules")).split(os.sep)[0]
            # *.rows.sql stands in for a module's C++ on a world that runs without it
            if module not in disabled and not path.endswith(".rows.sql"):
                files.append((folder != "world", path.replace(os.sep, "/"), database_suffix))
    for _, path, database_suffix in sorted(files):
        apply(args.prefix + database_suffix, path)
    print("module SQL files applied: %d" % len(files))


if __name__ == "__main__":
    main()
