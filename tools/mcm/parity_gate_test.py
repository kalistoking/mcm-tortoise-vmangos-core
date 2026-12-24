#!/usr/bin/env python3
"""Unit tests of the parity gate: python -m unittest tools/mcm/parity_gate_test.py"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_gate as P  # noqa: E402


def reg(name):
    return 's->Name = "%s";\ns->RegisterSelf();\n' % name


SPELL = 'void Cast()\n{\n    if (m_spellInfo->Id == 28863)\n        Fix();\n}\n'


def w(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as handle:
        handle.write(text)


class Parity(unittest.TestCase):
    def git(self, *args):
        subprocess.run(['git', '-C', self.ref] + list(args), check=True, capture_output=True)

    def commit(self, subject):
        self.git('add', '-A')
        self.git('commit', '-q', '-m', subject)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ref = os.path.join(self.tmp.name, 'ref')
        self.ours = os.path.join(self.tmp.name, 'ours')
        os.makedirs(self.ref)
        for args in (['init', '-q'], ['config', 'user.name', 't'], ['config', 'user.email', 't@t']):
            self.git(*args)
        w(self.ref, 'modules/mod-base/base.cpp', reg('npc_base'))
        w(self.ref, 'src/game/Spell.cpp', SPELL)
        w(self.ref, 'src/scripts/boss_x.cpp', reg('boss_x'))
        self.commit('start')
        # The move: the file leaves the core, and the special case goes into a new module.
        os.remove(os.path.join(self.ref, 'src/scripts/boss_x.cpp'))
        w(self.ref, 'modules/mod-x/boss_x.cpp', reg('boss_x'))
        w(self.ref, 'src/game/Spell.cpp', 'void Cast()\n{\n    Hook();\n}\n')
        w(self.ref, 'modules/mod-wboss-y/y.cpp', reg('npc_y'))
        self.commit('tidy')
        # Ours: everything moved.
        w(self.ours, 'modules/mod-base/base.cpp', reg('npc_base'))
        w(self.ours, 'modules/mod-x/boss_x.cpp', reg('boss_x'))
        w(self.ours, 'modules/mod-event-y/y.cpp', reg('npc_y'))
        w(self.ours, 'src/game/Spell.cpp', 'void Cast()\n{\n    Hook();\n}\n')

    def run_gate(self, accept=''):
        path = os.path.join(self.tmp.name, 'accept.tsv')
        w(self.tmp.name, 'accept.tsv', accept)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = P.main(['--reference', self.ref, '--ref', 'HEAD', '--root', self.ours, '--accept', path, '--json'])
        if code == 2:
            return code, out.getvalue()
        import json
        return code, json.loads(out.getvalue())

    def keys(self, result):
        return {(f['kind'], f['key']) for f in result['findings']}

    def test_all_moved_passes(self):
        code, result = self.run_gate()
        self.assertEqual((code, result['findings']), (0, []))
        self.assertEqual(result['summary']['leaves-the-core commits'], 1)

    def test_module_only_in_reference(self):
        os.remove(os.path.join(self.ours, 'modules/mod-x/boss_x.cpp'))
        os.rmdir(os.path.join(self.ours, 'modules/mod-x'))
        code, result = self.run_gate()
        self.assertEqual(code, 1)
        self.assertEqual(self.keys(result), {('module-missing', 'mod-x'), ('script-missing', 'boss_x')})

    def test_core_copies_left_behind(self):
        w(self.ours, 'src/scripts/boss_x.cpp', reg('boss_x'))
        w(self.ours, 'src/game/Spell.cpp', SPELL)
        code, result = self.run_gate()
        self.assertEqual(code, 1)
        self.assertEqual(self.keys(result), {
            ('core-file', 'src/scripts/boss_x.cpp'), ('core-script', 'boss_x'),
            ('core-line', 'src/game/Spell.cpp: if (m_spellInfo->Id == 28863)')})
        self.assertEqual(result['summary']['with removals still here'], 1)

    def test_lines_of_a_reported_file_are_not_repeated(self):
        w(self.ref, 'src/scripts/z.cpp', 'int a = 12345;\nint keep;\n')
        self.commit('add z')
        w(self.ref, 'src/scripts/z.cpp', 'int keep;\n')
        w(self.ref, 'modules/mod-x/z.h', 'int b;\n')
        self.commit('partly moved')
        os.remove(os.path.join(self.ref, 'src/scripts/z.cpp'))
        self.commit('gone')
        w(self.ours, 'modules/mod-x/z.h', 'int b;\n')
        w(self.ours, 'src/scripts/z.cpp', 'int a = 12345;\nint keep;\n')
        code, result = self.run_gate()
        self.assertEqual((code, self.keys(result)), (1, {('core-file', 'src/scripts/z.cpp')}))

    def test_removal_the_reference_took_back(self):
        w(self.ref, 'src/game/Spell.cpp', SPELL)
        self.commit('put it back')
        w(self.ours, 'src/game/Spell.cpp', SPELL)
        self.assertEqual(self.run_gate()[0], 0)

    def test_only_here_is_listed_not_failed(self):
        w(self.ours, 'modules/mod-mine/m.cpp', reg('npc_mine'))
        w(self.ours, 'src/scripts/old.cpp', reg('npc_old'))
        code, result = self.run_gate()
        self.assertEqual(code, 0)
        self.assertEqual(result['listing']['vmangos-module'], ['mod-mine'])
        self.assertEqual(result['listing']['vmangos-script'], ['npc_old'])
        self.assertEqual(result['listing']['vmangos-core-script-file'], ['src/scripts/old.cpp'])

    def test_accept_needs_reason_and_goes_stale(self):
        w(self.ours, 'src/scripts/boss_x.cpp', reg('boss_x'))
        accept = 'core-file\tsrc/scripts/*\treviewed\ncore-script\tboss_x\treviewed\n'
        self.assertEqual(self.run_gate(accept)[0], 0)
        os.remove(os.path.join(self.ours, 'src/scripts/boss_x.cpp'))
        code, result = self.run_gate(accept)
        self.assertEqual(code, 1)
        self.assertEqual([f['kind'] for f in result['findings']], ['stale-accept', 'stale-accept'])
        self.assertEqual(self.run_gate('core-file\tx\t\n')[0], 2)


if __name__ == '__main__':
    unittest.main()
