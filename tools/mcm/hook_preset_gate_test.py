# SPDX-License-Identifier: GPL-2.0-or-later
import pathlib, unittest
import hook_preset_gate as gate


class HookPresetGateTest(unittest.TestCase):
    def test_every_preset_is_assigned(self):
        sites, missing = gate.check(pathlib.Path(__file__).resolve().parents[2])
        self.assertGreater(sites, 0)
        self.assertEqual(missing, [])

    def test_a_stage_preset_belongs_to_its_stage(self):
        header = "struct McmHookX : McmHookArgs\n{\n    int a;  // stage 1: in: the core value\n    int b;  // in: 0\n};"
        self.assertEqual(gate.presets(header), {"McmHookX": [("a", "1")]})


if __name__ == "__main__":
    unittest.main()
