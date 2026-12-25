#!/usr/bin/env python3
"""gen_exports.py: what a clean build need not emit is never listed."""
import importlib.util, os, shutil, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('gen_exports', os.path.join(HERE, 'gen_exports.py'))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

DUMP = """COFF SYMBOL TABLE
000 00000000 SECT1  notype       Static       | .text$mn
    Section length   10, #relocs    0, #linenums    0, checksum 1, selection    1 (pick no duplicates)
002 00000000 SECT1  notype ()    External     | ?Out@Unit@@QEAAXXZ (public: void __cdecl Unit::Out(void))
003 00000000 SECT2  notype       Static       | .text$mn
    Section length   10, #relocs    0, #linenums    0, checksum 2, selection    2 (pick any)
005 00000000 SECT2  notype ()    External     | ?In@Unit@@QEAAXXZ (public: void __cdecl Unit::In(void))
006 00000000 UNDEF  notype ()    External     | ?Else@Unit@@QEAAXXZ (public: void __cdecl Unit::Else(void))
"""


class GenExports(unittest.TestCase):
    def test_definitions(self):
        self.assertEqual(gen.definitions(DUMP.splitlines(), {}), {'?Out@Unit@@QEAAXXZ': True, '?In@Unit@@QEAAXXZ': False})

    def test_one_strong_definition_wins(self):
        seen = {'?In@Unit@@QEAAXXZ': True}
        self.assertTrue(gen.definitions(DUMP.splitlines(), seen)['?In@Unit@@QEAAXXZ'])

    def test_unstable(self):
        self.assertIsNone(gen.unstable('?Out@Unit@@QEAAXXZ', True, set()))
        self.assertEqual(gen.unstable('?In@Unit@@QEAAXXZ', False, set()), 'inline function')
        self.assertIsNone(gen.unstable('??_7Unit@@6B@', False, set()))
        self.assertIsNone(gen.unstable('??$Add@VCorpse@@@Map@@QEAAXPEAVCorpse@@@Z', False, {'Add'}))
        self.assertEqual(gen.unstable('??$Do@H@Map@@QEAAXH@Z', False, {'Add'}), 'implicit template instantiation')
        self.assertIsNone(gen.unstable('?Instance@?$Singleton@VPool@@@MaNGOS@@SAAEAVPool@@XZ', False, {'Singleton'}))

    def test_explicit_templates(self):
        root = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(root, 'src'))
            with open(os.path.join(root, 'src', 'a.cpp'), 'w') as f:
                f.write('template void Map::Add(Corpse*);\n'
                        'template void ObjectUpdater::Visit<GameObject>(GameObjectMapType&);\n'
                        'template class PlayerWrapper<Player>;\n'
                        'INSTANTIATE_SINGLETON_1(AccountMgr);\n'
                        'template <class T>\nvoid NotOne(T) {}\n'
                        'template<> void Special<int>(int) {}\n')
            self.assertEqual(gen.explicit_templates(root), {'Add', 'Visit', 'PlayerWrapper', 'Singleton'})
        finally:
            shutil.rmtree(root)


if __name__ == '__main__':
    unittest.main()
