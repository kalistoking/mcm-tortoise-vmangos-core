"""The module gate for SQL over this tree, and over the database repository when DB_REPO names one."""
import os
import subprocess
import sys
import tempfile
import unittest

import module_sql_gate as gate

HERE = os.path.dirname(os.path.abspath(__file__))


class ModuleSqlGate(unittest.TestCase):
    def test_tree_passes(self):
        args = [sys.executable, os.path.join(HERE, "module_sql_gate.py")]
        if os.environ.get("DB_REPO"):
            args += ["--db-repo", os.environ["DB_REPO"]]
        result = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_binding_of_another_module_is_listed(self):
        with tempfile.TemporaryDirectory() as tree:
            def put(name, text):
                path = os.path.join(tree, "modules", name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            put("mod-a/src/a.cpp", 'Register("boss_a");\n')
            put("mod-b/src/b.cpp", "\n")
            put("mod-b/data/sql/world/b.sql", "UPDATE `creature_template` SET `script_name` = 'boss_a';\n")
            found = list(gate.check_modules(tree, gate.script_owners(tree)))
            self.assertEqual(1, len(found), found)
            self.assertIn("mod-a", found[0])

    def test_bots_plan_leg_is_no_binding_but_a_script_name_is(self):
        with tempfile.TemporaryDirectory() as tree:
            def put(name, text):
                path = os.path.join(tree, "modules", name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            put("mod-a/src/a.cpp", 'Register("boss_a");\n')
            put("TortoiseBots/src/b.cpp", "\n")
            put("TortoiseBots/data/sql/world/b.sql", "INSERT INTO `ai_dungeon_leg` (`plan`, `name`) VALUES\n('p', 'boss_a');\n"
                "UPDATE `creature_template`\n  SET `script_name` = 'boss_a';\n")
            found = list(gate.check_modules(tree, gate.script_owners(tree)))
            self.assertEqual(1, len(found), found)
            self.assertIn(":4:", found[0])

    def test_only_the_published_update_is_let_through(self):
        with tempfile.TemporaryDirectory() as tree:
            def put(name, text):
                path = os.path.join(tree, *name.split("/"))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            put("modules/mod-a/src/a.cpp", 'Register("boss_a");\n')
            clearing = "UPDATE `creature_template` SET `script_name` = '' WHERE `script_name` = 'boss_a';\n"
            owners = gate.script_owners(tree)
            put(gate.PUBLISHED_UPDATE, clearing)
            self.assertEqual([], list(gate.check_central(tree, owners)))
            put("sql/database_updates/world/20261224010501_world.sql", clearing)
            put("sql/database_updates/characters/" + gate.PUBLISHED_UPDATE.rsplit("/", 1)[1], clearing)
            found = list(gate.check_central(tree, owners))
            self.assertEqual(2, len(found), found)


if __name__ == "__main__":
    unittest.main()
