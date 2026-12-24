/* Copyright (C) 2006 - 2009 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
* This program is free software licensed under GPL version 2
* Please see the included DOCS/LICENSE.TXT for more information */

#include "scriptPCH.h"

//battlegrounds
void AddSC_battleground();
void AddSC_bg_alterac();

//custom
void AddSC_zero_scripts();
//void AddSC_gmisland();
//void AddSC_boss_arena_hardog(); // EVENT de TORKIN

// Event
//void AddSC_event_attack_city();

// HT
void AddSC_dreadsteed_ritual();

//world
void AddSC_areatrigger_scripts();
void AddSC_dragons_of_nightmare();
void AddSC_go_scripts();
void AddSC_npcs_special();
void AddSC_easter_egg();
void AddSC_Totems();
void AddSC_scourge_invasion();

//eastern kingdoms
void AddSC_instance_blackrock_spire();
void AddSC_blackrock_depths();                       //blackrock_depths
void AddSC_boss_nefarian();
void AddSC_instance_blackwing_lair();

void AddSC_instance_deadmines();

void AddSC_spell_gnomeregan();                       //gnomeregan

void AddSC_boss_shazzrah();
void AddSC_boss_golemagg();
void AddSC_boss_faerlina();
void AddSC_boss_gluth();
void AddSC_boss_gothik();
void AddSC_boss_kelthuzad();
void AddSC_boss_loatheb();
void AddSC_boss_maexxna();
void AddSC_boss_noth();
void AddSC_boss_heigan();
void AddSC_boss_grobbulus();
void AddSC_boss_thaddius();
void AddSC_boss_sapphiron();
void AddSC_instance_naxxramas();
//void AddSC_boss_azshir_the_sleepless();
void AddSC_instance_scarlet_monastery();
//void AddSC_boss_kormok();
void AddSC_instance_shadowfang_keep();
void AddSC_stratholme();
void AddSC_uldaman();                                //uldaman
//void AddSC_boss_grilek();
//void AddSC_boss_hazzarah();
void AddSC_boss_ouro();
//void AddSC_boss_wushoolay();
void AddSC_zg_trash();
void AddSC_boss_omen();

//void AddSC_alterac_mountains();
void AddSC_arathi_highlands();
void AddSC_eastern_plaguelands();
void AddSC_hillsbrad_foothills();
//void AddSC_redridge_mountains();
void AddSC_quest_stormwind_rendezvous();

//kalimdor
void AddSC_boss_kurinnaxx();
void AddSC_boss_moam();
void AddSC_ruins_of_ahnqiraj();
void AddSC_boss_huhuran();
void AddSC_boss_twinemperors();
void AddSC_instance_temple_of_ahnqiraj();
void AddSC_instance_wailing_caverns();               //Wailing caverns
void AddSC_zulfarrak();                              //zulfarrak

void AddSC_azshara();
void AddSC_dustwallow_marsh();
void AddSC_duskwood();
void AddSC_felwood();
void AddSC_silithus();
void AddSC_ungoro_crater();


// Spells
void AddSC_druid_spell_scripts();
void AddSC_hunter_spell_scripts();
void AddSC_item_spell_scripts();
void AddSC_mage_spell_scripts();
void AddSC_paladin_spell_scripts();
void AddSC_priest_spell_scripts();
void AddSC_rogue_spell_scripts();
void AddSC_shaman_spell_scripts();
void AddSC_special_spell_scripts();
void AddSC_warlock_spell_scripts();
void AddSC_warrior_spell_scripts();

void AddScripts()
{
    //battlegrounds
    AddSC_battleground();
    AddSC_bg_alterac();

    //custom
    AddSC_zero_scripts();
    //AddSC_gmisland();

    // Event
    //AddSC_event_attack_city();

    // HT
    AddSC_dreadsteed_ritual();

    //world
    AddSC_areatrigger_scripts();
    AddSC_dragons_of_nightmare();
    AddSC_go_scripts();
    AddSC_npcs_special();
    AddSC_easter_egg();
    AddSC_Totems();
    AddSC_scourge_invasion();


    //eastern kingdoms
    AddSC_blackrock_depths();                               //blackrock_depths

    AddSC_instance_blackrock_spire();
    AddSC_boss_nefarian();
    AddSC_instance_blackwing_lair();
    AddSC_instance_deadmines();
    AddSC_spell_gnomeregan();                               //gnomeregan
    AddSC_boss_shazzrah();
    AddSC_boss_golemagg();
    AddSC_boss_faerlina();
    AddSC_boss_gluth();
    AddSC_boss_gothik();
    AddSC_boss_kelthuzad();
    AddSC_boss_loatheb();
    AddSC_boss_maexxna();
    AddSC_boss_noth();
    AddSC_boss_heigan();
    AddSC_boss_grobbulus();
    AddSC_boss_thaddius();
    AddSC_boss_sapphiron();
    AddSC_instance_naxxramas();
    //AddSC_boss_azshir_the_sleepless();
    AddSC_instance_scarlet_monastery();
    //AddSC_boss_kormok();
    AddSC_instance_shadowfang_keep();
    AddSC_stratholme();
    AddSC_uldaman();
    //AddSC_boss_grilek();
    //AddSC_boss_hazzarah();
    AddSC_boss_ouro();
    //AddSC_boss_wushoolay();
    AddSC_zg_trash();
    AddSC_boss_omen();

    //AddSC_alterac_mountains();
    AddSC_arathi_highlands();
    AddSC_eastern_plaguelands();
    AddSC_hillsbrad_foothills();
    //AddSC_redridge_mountains();
    AddSC_quest_stormwind_rendezvous();

    //kalimdor
    AddSC_boss_kurinnaxx();
    AddSC_boss_moam();
    AddSC_ruins_of_ahnqiraj();
    AddSC_boss_huhuran();
    AddSC_boss_twinemperors();
    AddSC_instance_temple_of_ahnqiraj();
    AddSC_instance_wailing_caverns();
    AddSC_zulfarrak();                                      //zulfarrak

    AddSC_azshara();
    AddSC_dustwallow_marsh();
    AddSC_duskwood();
    AddSC_felwood();
    AddSC_silithus();
    AddSC_ungoro_crater();


    AddSC_druid_spell_scripts();
    AddSC_hunter_spell_scripts();
    AddSC_item_spell_scripts();
    AddSC_mage_spell_scripts();
    AddSC_paladin_spell_scripts();
    AddSC_priest_spell_scripts();
    AddSC_rogue_spell_scripts();
    AddSC_shaman_spell_scripts();
    AddSC_special_spell_scripts();
    AddSC_warlock_spell_scripts();
    AddSC_warrior_spell_scripts();
}
