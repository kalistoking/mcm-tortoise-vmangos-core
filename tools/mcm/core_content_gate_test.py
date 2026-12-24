import os
import tempfile
import unittest

import core_content_gate as gate


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


class CoreContentGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        write(os.path.join(self.root, "src", "scripts", "ScriptLoader.cpp"), "void AddScripts() {}\n")
        write(os.path.join(self.root, "src", "game", "GameEventMgr.h"), "struct WorldEvent {};\n")

    def test_loader_framework_passes(self):
        write(os.path.join(self.root, "src", "scripts", "PrecompiledHeaders", "scriptPCH.h"), "")
        self.assertEqual(gate.check(self.root), ([], []))

    def test_script_file_and_loader_call_fail(self):
        write(os.path.join(self.root, "src", "scripts", "world", "npc.cpp"), "")
        write(os.path.join(self.root, "src", "scripts", "ScriptLoader.cpp"), "void AddSC_npc();\n// AddSC_comment\n")
        self.assertEqual(len(gate.check(self.root)[0]), 2)

    def test_event_class_fails(self):
        write(os.path.join(self.root, "src", "game", "New.h"), "class NewEvent : public WorldEvent {};\n")
        self.assertEqual(len(gate.check(self.root)[0]), 1)


if __name__ == "__main__":
    unittest.main()
