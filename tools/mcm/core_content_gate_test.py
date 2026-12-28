import os
import tempfile
import unittest

import core_content_gate as gate


class CoreContentGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.write("src/scripts/ScriptLoader.cpp", '#include "scriptPCH.h"\n\nvoid AddScripts()\n{\n}\n')
        self.write("src/scripts/ScriptLoader_noscripts.cpp", "void AddScripts() {}\n")
        self.write("src/scripts/PrecompiledHeaders/scriptPCH.cpp", '#include "scriptPCH.h"\n')
        self.write("src/game/GameEventMgr.h", "struct WorldEvent {};\n")

    def write(self, relative, text):
        path = os.path.join(self.root, *relative.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)

    def failures(self):
        return gate.check(self.root)[0]

    def fails(self, relative, text, part):
        """One file with one form of content; the gate names it. The file is removed again."""
        path = os.path.join(self.root, *relative.split("/"))
        before = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                before = handle.read()
        self.write(relative, text)
        found = self.failures()
        if before is None:
            os.remove(path)
        else:
            self.write(relative, before)
        self.assertTrue(any(part in line for line in found), "%r not reported for %r: %r" % (part, text, found))

    def passes(self, relative, text):
        self.write(relative, text)
        self.assertEqual(self.failures(), [], text)

    def test_loader_framework_passes(self):
        self.assertEqual(gate.check(self.root), ([], []))

    def test_rules_by_id(self):
        for text in ("if (c->GetEntry() == 12017) {}", "if (12017 == entry) {}", "if (subzone == 11) {}",
                     "if (info->Id == 15268) {}",
                     "if (c->GetEntry() == NPC_X) {}", "if (info->Id == SPELL_X) {}", "if (m->GetMapId() == 533) {}",
                     "if (m->GetMapId() != MAP_NAXXRAMAS) {}", "case MAP_NAXXRAMAS:"):
            self.fails("src/game/A.cpp", text + "\n", "by id-compare")
        self.fails("src/game/A.cpp", "case 20424:\n", "by id-case")
        self.fails("src/game/A.cpp", "constexpr uint32 SPELL_X = 23397;\n", "by id-constant")
        self.fails("src/game/A.cpp", "#define NPC_X 11502\n", "by id-constant")
        self.fails("src/game/A.cpp", "uint32 ids[] = {15268, 15323};\n", "by id-list")
        self.fails("src/game/A.cpp", "player->CastSpell(player, 23397, true);\n", "by id-call")
        self.fails("src/game/A.cpp", "((Creature*)s)->CastSpell(((Creature*)s), 17251, true);\n", "by id-call")
        self.passes("src/game/A.cpp", "if (m->GetMapId() == MAP_KALIMDOR || m->GetMapId() > 1) {}\n")

    def test_rules_by_name_place_and_sql(self):
        self.fails("src/game/A.cpp", 'if (name == "Ragnaros") {}\n', "by name")
        self.fails("src/game/A.cpp", "if (go->IsWithinDist2d(-4074.74f, -1315.79f, 100.0f)) {}\n", "by coordinate")
        self.fails("src/game/A.cpp", 'db.Query("SELECT 1 FROM creature WHERE id = 11502");\n', "by sql-id")

    def test_class_mechanics(self):
        for text in ("float f = c->GetClass() == CLASS_PALADIN ? 0.25f : 0.5f;", "if (cls != CLASS_MAGE) {}",
                     "case CLASS_ROGUE:"):
            self.fails("src/game/A.cpp", text + "\n", "by class")
        for text in ("if (s->IsFitToFamily<SPELLFAMILY_ROGUE, CF_ROGUE_SAP>()) {}",
                     "if (s->IsFitToFamily(SPELLFAMILY_ROGUE, uint64(0x400000))) {}",
                     "if (s->IsFitToFamilyMask(uint64(0x0000000000200080))) {}",
                     "if (s->SpellFamilyName == SPELLFAMILY_MAGE) {}", "case SPELLFAMILY_SHAMAN:",
                     "if (s->SpellFamilyFlags & uint64(0x4000)) {}", "if (s->SpellFamilyFlags == 0x40800) {}",
                     "if (s->SpellFamilyFlags & UI64LIT(0x4000)) {}", "uint64 mask = 1ull << CF_PALADIN_SEALS;"):
            self.fails("src/game/A.cpp", text + "\n", "by family")
        self.passes("src/game/Spells/SpellClassMask.h", "enum { CF_ROGUE_SAP = 22 };\n")
        self.passes("src/game/A.cpp", "if (s->SpellFamilyFlags == 0 || s->SpellFamilyName == SPELLFAMILY_GENERIC) {}\n")

    def test_every_core_folder_and_suffix(self):
        for folder in ("src/game", "src/shared", "src/framework", "src/mangosd"):
            for suffix in (".h", ".hpp", ".cpp", ".cc", ".inl"):
                self.fails(folder + "/a/New" + suffix, "class NewEvent : public WorldEvent {};\n", "NewEvent")
                self.fails(folder + "/a/New" + suffix, "case 20424:\n", "by id-case")

    def test_script_classes_in_every_form(self):
        for head in ("struct boss_x : ScriptedAI", "class E : public WorldEvent", "class E : public Foo, public WorldEvent",
                     "class E : protected WorldEvent", "class E : public virtual WorldEvent", "class E : public ::WorldEvent",
                     "class MANGOS_API E : public WorldEvent", "class __declspec(dllexport) E final : public WorldEvent",
                     "class E\n    : public Base<int, 2>,\n      public WorldEvent", "class E : public ZoneScript",
                     "class E : public OutdoorPvP", "struct instance_x : public ScriptedInstance",
                     "struct E : npc_escortAI", "class E : public InstanceMapScript, public CreatureScript"):
            self.fails("src/game/A.h", "class CreatureScript : public ScriptObject {};\n%s\n{\n};\n" % head
                       if "CreatureScript" in head else head + "\n{\n};\n", "script or event class")

    def test_derived_from_derived(self):
        self.write("src/game/ScriptObjects.h", "class CreatureScript : public ScriptObject {};\n")
        self.fails("src/game/A.cpp", "class boss_x : public CreatureScript {};\n", "class boss_x")
        self.fails("src/game/A.cpp", "using Base = ScriptedAI;\nstruct boss_y : Base {};\n", "class boss_y")

    def test_framework_classes_pass_only_in_their_header(self):
        self.passes("src/game/AI/ScriptedEscortAI.h", "struct npc_escortAI : ScriptedAI {};\n")
        self.fails("src/game/Other.h", "struct FollowerAI : ScriptedAI {};\n", "FollowerAI")

    def test_script_registration(self):
        for text in ("void AddSC_boss_x();", "    AddSC_boss_x();", 's->Name = "boss_x"; s->RegisterSelf();',
                     "Script* s = new Script;", "RegisterSpellScript(spell_x);", "RegisterAuraScript(aura_x);"):
            self.fails("src/game/World.cpp", text + "\n", "registers a script")
        self.passes("src/game/ScriptMgr.cpp", "void Script::RegisterSelf(bool report)\n{\n}\n")

    def test_scripts_folder(self):
        self.fails("src/scripts/world/npc.cpp", "", "content in the core")
        self.fails("src/scripts/PrecompiledHeaders/boss.cpp", "", "content in the core")
        for loader in ("src/scripts/ScriptLoader.cpp", "src/scripts/ScriptLoader_noscripts.cpp"):
            for text in ("void AddSC_x();\nvoid AddScripts() { AddSC_x(); }\n", "void AddScripts() { Register_x(); }\n",
                         "struct boss_x {};\nvoid AddScripts() {}\n"):
                self.fails(loader, text, "more than the empty AddScripts")
        self.fails("src/scripts/PrecompiledHeaders/scriptPCH.cpp", "void Boss() {}\n", "precompiled header")
        self.fails("src/scripts/PrecompiledHeaders/scriptPCH.h", "inline void Boss() {}\n", "precompiled header")

    def test_comments_and_strings(self):
        self.passes("src/game/A.cpp", "// case 20424:\n/* class E : public WorldEvent {}; */\n")
        self.fails("src/game/A.cpp", 'char const* s = "/*";\nclass E : public WorldEvent {};\n// */\n', "class E")
        self.fails("src/game/A.cpp", "char c = '\"';\ncase 20424:\n", "by id-case")

    def test_accepted_lines(self):
        self.write("src/game/A.cpp", "case 20424:\n")
        lines = gate.rule_hits(gate.sources(self.root))[("id-case", "src/game/A.cpp")]
        self.write("tools/mcm/core_content_allow.tsv",
                   "id-case\tsrc/game/A.cpp\t1\t%s\twhy\n" % gate.digest(lines))
        self.assertEqual(self.failures(), [])
        for text in ("case 20425:\n", "case 20424:\ncase 20425:\n", "\n"):
            self.fails("src/game/A.cpp", text, "accepted id-case lines changed")

    def test_accept_entry_needs_a_reason(self):
        self.write("tools/mcm/core_content_allow.tsv", "id-case\tsrc/game/A.cpp\t1\tabc\t\n")
        self.assertTrue(any("want rule" in line for line in self.failures()))


if __name__ == "__main__":
    unittest.main()
