# This folder is not where the game database comes from

It is the `sql/` folder of the vmangos core, kept unchanged so that upstream updates merge cleanly.

The world, characters, logon and logs databases are loaded from the database repository, `mcm-tortoise-vmangos-db` (`sql/setup_databases.sh` / `.bat`). See the installation section of the main README.

| Content | What it is |
|---|---|
| `migrations/` | Needed: the build takes the list of migrations from here, and the server checks its database against it. `tools/apply_manual_sql.py` (or the installer) applies the ones the databases lack. |
| `old_migrations/` | vmangos history, not used for installing. |
| `characters.sql`, `logon.sql`, `logs.sql` | vmangos base schemas; an installation from the database repository does not use them. |
| `custom/`, `translations/` | Optional extras of vmangos. |
| `make_migration.*`, `touch_migration.sh` | Tools for writing a new migration. |
