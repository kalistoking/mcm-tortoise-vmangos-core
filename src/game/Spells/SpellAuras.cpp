/*
 * Copyright (C) 2005-2011 MaNGOS <http://getmangos.com/>
 * Copyright (C) 2009-2011 MaNGOSZero <https://github.com/mangos/zero>
 * Copyright (C) 2011-2016 Nostalrius <https://nostalrius.org>
 * Copyright (C) 2016-2017 Elysium Project <https://github.com/elysium-project>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
 */

#include "Common.h"
#include "Mcm/McmExtensions.h"
#include "WorldPacket.h"
#include "WorldSession.h"
#include "Opcodes.h"
#include "Log.h"
#include "World.h"
#include "ObjectMgr.h"
#include "SpellMgr.h"
#include "Player.h"
#include "Pet.h"
#include "PlayerAI.h"
#include "UpdateMask.h"
#include "Spell.h"
#include "SpellModifier.h"
#include "DynamicObject.h"
#include "Group.h"
#include "ObjectAccessor.h"
#include "Totem.h"
#include "Creature.h"
#include "Formulas.h"
#include "BattleGround.h"
#include "CreatureAI.h"
#include "ScriptMgr.h"
#include "Util.h"
#include "GridNotifiers.h"
#include "GridNotifiersImpl.h"
#include "CellImpl.h"
#include "Geometry.h"
#include "MoveSpline.h"
#include "MovementPacketSender.h"
#include "ZoneScript.h"
#include "ScriptObjects.h"
#include "Utilities/Random.h"
#include "ServerTrace.h"
#include "Mcm/McmHookCall.h"

using namespace Spells;

#define NULL_AURA_SLOT 0xFF

/**
 * An array with all the different handlers for taking care of
 * the various aura types that are defined in AuraType.
 */
pAuraHandler AuraHandler[TOTAL_AURAS] =
{
    &Aura::HandleNULL,                                      //  0 SPELL_AURA_NONE
    &Aura::HandleBindSight,                                 //  1 SPELL_AURA_BIND_SIGHT
    &Aura::HandleModPossess,                                //  2 SPELL_AURA_MOD_POSSESS
    &Aura::HandlePeriodicDamage,                            //  3 SPELL_AURA_PERIODIC_DAMAGE
    &Aura::HandleAuraDummy,                                 //  4 SPELL_AURA_DUMMY
    &Aura::HandleModConfuse,                                //  5 SPELL_AURA_MOD_CONFUSE
    &Aura::HandleModCharm,                                  //  6 SPELL_AURA_MOD_CHARM
    &Aura::HandleModFear,                                   //  7 SPELL_AURA_MOD_FEAR
    &Aura::HandlePeriodicHeal,                              //  8 SPELL_AURA_PERIODIC_HEAL
    &Aura::HandleModAttackSpeed,                            //  9 SPELL_AURA_MOD_ATTACKSPEED
    &Aura::HandleModThreat,                                 // 10 SPELL_AURA_MOD_THREAT
    &Aura::HandleModTaunt,                                  // 11 SPELL_AURA_MOD_TAUNT
    &Aura::HandleAuraModStun,                               // 12 SPELL_AURA_MOD_STUN
    &Aura::HandleModDamageDone,                             // 13 SPELL_AURA_MOD_DAMAGE_DONE
    &Aura::HandleNoImmediateEffect,                         // 14 SPELL_AURA_MOD_DAMAGE_TAKEN   implemented in Unit::MeleeDamageBonusTaken and Unit::SpellBaseDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         // 15 SPELL_AURA_DAMAGE_SHIELD      implemented in Unit::DealMeleeDamage
    &Aura::HandleModStealth,                                // 16 SPELL_AURA_MOD_STEALTH
    &Aura::HandleNoImmediateEffect,                         // 17 SPELL_AURA_MOD_STEALTH_DETECT
    &Aura::HandleInvisibility,                              // 18 SPELL_AURA_MOD_INVISIBILITY
    &Aura::HandleInvisibilityDetect,                        // 19 SPELL_AURA_MOD_INVISIBILITY_DETECTION
    &Aura::HandleAuraModTotalHealthPercentRegen,            // 20 SPELL_AURA_OBS_MOD_HEALTH
    &Aura::HandleAuraModTotalManaPercentRegen,              // 21 SPELL_AURA_OBS_MOD_MANA
    &Aura::HandleAuraModResistance,                         // 22 SPELL_AURA_MOD_RESISTANCE
    &Aura::HandlePeriodicTriggerSpell,                      // 23 SPELL_AURA_PERIODIC_TRIGGER_SPELL
    &Aura::HandlePeriodicEnergize,                          // 24 SPELL_AURA_PERIODIC_ENERGIZE
    &Aura::HandleAuraModPacify,                             // 25 SPELL_AURA_MOD_PACIFY
    &Aura::HandleAuraModRoot,                               // 26 SPELL_AURA_MOD_ROOT
    &Aura::HandleAuraModSilence,                            // 27 SPELL_AURA_MOD_SILENCE
    &Aura::HandleNoImmediateEffect,                         // 28 SPELL_AURA_REFLECT_SPELLS        implement in SpellCaster::SpellHitResult
    &Aura::HandleAuraModStat,                               // 29 SPELL_AURA_MOD_STAT
    &Aura::HandleAuraModSkill,                              // 30 SPELL_AURA_MOD_SKILL
    &Aura::HandleAuraModIncreaseSpeed,                      // 31 SPELL_AURA_MOD_INCREASE_SPEED
    &Aura::HandleAuraModIncreaseMountedSpeed,               // 32 SPELL_AURA_MOD_INCREASE_MOUNTED_SPEED
    &Aura::HandleAuraModDecreaseSpeed,                      // 33 SPELL_AURA_MOD_DECREASE_SPEED
    &Aura::HandleAuraModIncreaseHealth,                     // 34 SPELL_AURA_MOD_INCREASE_HEALTH
    &Aura::HandleAuraModIncreaseEnergy,                     // 35 SPELL_AURA_MOD_INCREASE_ENERGY
    &Aura::HandleAuraModShapeshift,                         // 36 SPELL_AURA_MOD_SHAPESHIFT
    &Aura::HandleAuraModEffectImmunity,                     // 37 SPELL_AURA_EFFECT_IMMUNITY
    &Aura::HandleAuraModStateImmunity,                      // 38 SPELL_AURA_STATE_IMMUNITY
    &Aura::HandleAuraModSchoolImmunity,                     // 39 SPELL_AURA_SCHOOL_IMMUNITY
    &Aura::HandleAuraModDmgImmunity,                        // 40 SPELL_AURA_DAMAGE_IMMUNITY
    &Aura::HandleAuraModDispelImmunity,                     // 41 SPELL_AURA_DISPEL_IMMUNITY
    &Aura::HandleAuraProcTriggerSpell,                      // 42 SPELL_AURA_PROC_TRIGGER_SPELL  implemented in Unit::ProcDamageAndSpellFor and Unit::HandleProcTriggerSpell
    &Aura::HandleNoImmediateEffect,                         // 43 SPELL_AURA_PROC_TRIGGER_DAMAGE implemented in Unit::ProcDamageAndSpellFor
    &Aura::HandleAuraTrackCreatures,                        // 44 SPELL_AURA_TRACK_CREATURES
    &Aura::HandleAuraTrackResources,                        // 45 SPELL_AURA_TRACK_RESOURCES
    &Aura::HandleUnused,                                    // 46 SPELL_AURA_MOD_PARRY_SKILL
    &Aura::HandleAuraModParryPercent,                       // 47 SPELL_AURA_MOD_PARRY_PERCENT
    &Aura::HandleUnused,                                    // 48 SPELL_AURA_MOD_DODGE_SKILL
    &Aura::HandleAuraModDodgePercent,                       // 49 SPELL_AURA_MOD_DODGE_PERCENT
    &Aura::HandleUnused,                                    // 50 SPELL_AURA_MOD_BLOCK_SKILL    obsolete?
    &Aura::HandleAuraModBlockPercent,                       // 51 SPELL_AURA_MOD_BLOCK_PERCENT
    &Aura::HandleAuraModCritPercent,                        // 52 SPELL_AURA_MOD_CRIT_PERCENT
    &Aura::HandlePeriodicLeech,                             // 53 SPELL_AURA_PERIODIC_LEECH
    &Aura::HandleNoImmediateEffect,                         // 54 SPELL_AURA_MOD_HIT_CHANCE implemented in SpellCaster::GetMeleeMissChance
    &Aura::HandleModSpellHitChance,                         // 55 SPELL_AURA_MOD_SPELL_HIT_CHANCE
    &Aura::HandleAuraTransform,                             // 56 SPELL_AURA_TRANSFORM
    &Aura::HandleModSpellCritChance,                        // 57 SPELL_AURA_MOD_SPELL_CRIT_CHANCE
    &Aura::HandleAuraModIncreaseSwimSpeed,                  // 58 SPELL_AURA_MOD_INCREASE_SWIM_SPEED
    &Aura::HandleNoImmediateEffect,                         // 59 SPELL_AURA_MOD_DAMAGE_DONE_CREATURE implemented in Unit::MeleeDamageBonusDone and Unit::SpellDamageBonusDone
    &Aura::HandleAuraModPacifyAndSilence,                   // 60 SPELL_AURA_MOD_PACIFY_SILENCE
    &Aura::HandleAuraModScale,                              // 61 SPELL_AURA_MOD_SCALE
    &Aura::HandlePeriodicHealthFunnel,                      // 62 SPELL_AURA_PERIODIC_HEALTH_FUNNEL
    &Aura::HandleUnused,                                    // 63 SPELL_AURA_PERIODIC_MANA_FUNNEL obsolete?
    &Aura::HandlePeriodicManaLeech,                         // 64 SPELL_AURA_PERIODIC_MANA_LEECH
    &Aura::HandleModCastingSpeed,                           // 65 SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK
    &Aura::HandleFeignDeath,                                // 66 SPELL_AURA_FEIGN_DEATH
    &Aura::HandleAuraModDisarm,                             // 67 SPELL_AURA_MOD_DISARM
    &Aura::HandleAuraModStalked,                            // 68 SPELL_AURA_MOD_STALKED
    &Aura::HandleSchoolAbsorb,                              // 69 SPELL_AURA_SCHOOL_ABSORB implemented in Unit::CalculateAbsorbAndResist
    &Aura::HandleUnused,                                    // 70 SPELL_AURA_EXTRA_ATTACKS      Useless, used by only one spell that has only visual effect
    &Aura::HandleModSpellCritChanceSchool,                  // 71 SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL
    &Aura::HandleModPowerCostPCT,                           // 72 SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT
    &Aura::HandleModPowerCost,                              // 73 SPELL_AURA_MOD_POWER_COST_SCHOOL
    &Aura::HandleReflectSpellsSchool,                       // 74 SPELL_AURA_REFLECT_SPELLS_SCHOOL  implemented in SpellCaster::SpellHitResult
    &Aura::HandleNoImmediateEffect,                         // 75 SPELL_AURA_MOD_LANGUAGE
    &Aura::HandleFarSight,                                  // 76 SPELL_AURA_FAR_SIGHT
    &Aura::HandleModMechanicImmunity,                       // 77 SPELL_AURA_MECHANIC_IMMUNITY
    &Aura::HandleAuraMounted,                               // 78 SPELL_AURA_MOUNTED
    &Aura::HandleModDamagePercentDone,                      // 79 SPELL_AURA_MOD_DAMAGE_PERCENT_DONE
    &Aura::HandleModPercentStat,                            // 80 SPELL_AURA_MOD_PERCENT_STAT
    &Aura::HandleNoImmediateEffect,                         // 81 SPELL_AURA_SPLIT_DAMAGE_PCT       implemented in Unit::CalculateAbsorbAndResist
    &Aura::HandleWaterBreathing,                            // 82 SPELL_AURA_WATER_BREATHING
    &Aura::HandleModBaseResistance,                         // 83 SPELL_AURA_MOD_BASE_RESISTANCE
    &Aura::HandleModRegen,                                  // 84 SPELL_AURA_MOD_REGEN
    &Aura::HandleModPowerRegen,                             // 85 SPELL_AURA_MOD_POWER_REGEN
    &Aura::HandleChannelDeathItem,                          // 86 SPELL_AURA_CHANNEL_DEATH_ITEM
    &Aura::HandleNoImmediateEffect,                         // 87 SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN implemented in Unit::MeleeDamageBonusTaken and Unit::SpellDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         // 88 SPELL_AURA_MOD_HEALTH_REGEN_PERCENT implemented in Player::RegenerateHealth
    &Aura::HandlePeriodicDamagePCT,                         // 89 SPELL_AURA_PERIODIC_DAMAGE_PERCENT
    &Aura::HandleUnused,                                    // 90 SPELL_AURA_MOD_RESIST_CHANCE  Useless
    &Aura::HandleNoImmediateEffect,                         // 91 SPELL_AURA_MOD_DETECT_RANGE implemented in Creature::GetAttackDistance
    &Aura::HandlePreventFleeing,                            // 92 SPELL_AURA_PREVENTS_FLEEING
    &Aura::HandleModUnattackable,                           // 93 SPELL_AURA_MOD_UNATTACKABLE
    &Aura::HandleInterruptRegen,                            // 94 SPELL_AURA_INTERRUPT_REGEN implemented in Player::RegenerateAll
    &Aura::HandleAuraGhost,                                 // 95 SPELL_AURA_GHOST
    &Aura::HandleNoImmediateEffect,                         // 96 SPELL_AURA_SPELL_MAGNET implemented in Unit::SelectMagnetTarget
    &Aura::HandleManaShield,                                // 97 SPELL_AURA_MANA_SHIELD implemented in Unit::CalculateAbsorbAndResist
    &Aura::HandleAuraModSkill,                              // 98 SPELL_AURA_MOD_SKILL_TALENT
    &Aura::HandleAuraModAttackPower,                        // 99 SPELL_AURA_MOD_ATTACK_POWER
    &Aura::HandleAurasVisible,                              //100 SPELL_AURA_AURAS_VISIBLE
    &Aura::HandleModResistancePercent,                      //101 SPELL_AURA_MOD_RESISTANCE_PCT
    &Aura::HandleNoImmediateEffect,                         //102 SPELL_AURA_MOD_MELEE_ATTACK_POWER_VERSUS implemented in Unit::MeleeDamageBonusDone
    &Aura::HandleAuraModTotalThreat,                        //103 SPELL_AURA_MOD_TOTAL_THREAT
    &Aura::HandleAuraWaterWalk,                             //104 SPELL_AURA_WATER_WALK
    &Aura::HandleAuraFeatherFall,                           //105 SPELL_AURA_FEATHER_FALL
    &Aura::HandleAuraHover,                                 //106 SPELL_AURA_HOVER
    &Aura::HandleAddModifier,                               //107 SPELL_AURA_ADD_FLAT_MODIFIER
    &Aura::HandleAddModifier,                               //108 SPELL_AURA_ADD_PCT_MODIFIER
    &Aura::HandleNoImmediateEffect,                         //109 SPELL_AURA_ADD_TARGET_TRIGGER
    &Aura::HandleModPowerRegenPCT,                          //110 SPELL_AURA_MOD_POWER_REGEN_PERCENT
    &Aura::HandleNoImmediateEffect,                         //111 SPELL_AURA_ADD_CASTER_HIT_TRIGGER implemented in SpellCaster::SelectMagnetTarget
    &Aura::HandleNoImmediateEffect,                         //112 SPELL_AURA_OVERRIDE_CLASS_SCRIPTS implemented in diff functions.
    &Aura::HandleNoImmediateEffect,                         //113 SPELL_AURA_MOD_RANGED_DAMAGE_TAKEN implemented in Unit::MeleeDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //114 SPELL_AURA_MOD_RANGED_DAMAGE_TAKEN_PCT implemented in Unit::MeleeDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //115 SPELL_AURA_MOD_HEALING                 implemented in Unit::SpellBaseHealingBonusTaken
    &Aura::HandleNoImmediateEffect,                         //116 SPELL_AURA_MOD_REGEN_DURING_COMBAT     imppemented in Player::RegenerateAll and Player::RegenerateHealth
    &Aura::HandleNoImmediateEffect,                         //117 SPELL_AURA_MOD_MECHANIC_RESISTANCE     implemented in SpellCaster::RollMeleeOutcomeAgainst, SpellCaster::MagicSpellHitChance and Unit::IsEffectResist
    &Aura::HandleNoImmediateEffect,                         //118 SPELL_AURA_MOD_HEALING_PCT             implemented in Unit::SpellHealingBonusTaken
    &Aura::HandleUnused,                                    //119 SPELL_AURA_SHARE_PET_TRACKING useless
    &Aura::HandleAuraUntrackable,                           //120 SPELL_AURA_UNTRACKABLE
    &Aura::HandleAuraEmpathy,                               //121 SPELL_AURA_EMPATHY
    &Aura::HandleModOffhandDamagePercent,                   //122 SPELL_AURA_MOD_OFFHAND_DAMAGE_PCT
    &Aura::HandleNoImmediateEffect,                         //123 SPELL_AURA_MOD_TARGET_RESISTANCE  implemented in Unit::CalculateAbsorbAndResist and Unit::CalcArmorReducedDamage
    &Aura::HandleAuraModRangedAttackPower,                  //124 SPELL_AURA_MOD_RANGED_ATTACK_POWER
    &Aura::HandleNoImmediateEffect,                         //125 SPELL_AURA_MOD_MELEE_DAMAGE_TAKEN implemented in Unit::MeleeDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //126 SPELL_AURA_MOD_MELEE_DAMAGE_TAKEN_PCT implemented in Unit::MeleeDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //127 SPELL_AURA_RANGED_ATTACK_POWER_ATTACKER_BONUS implemented in Unit::MeleeDamageBonusDone
    &Aura::HandleModPossessPet,                             //128 SPELL_AURA_MOD_POSSESS_PET
    &Aura::HandleAuraModIncreaseSpeed,                      //129 SPELL_AURA_MOD_SPEED_ALWAYS
    &Aura::HandleAuraModIncreaseMountedSpeed,               //130 SPELL_AURA_MOD_MOUNTED_SPEED_ALWAYS
    &Aura::HandleNoImmediateEffect,                         //131 SPELL_AURA_MOD_RANGED_ATTACK_POWER_VERSUS implemented in Unit::MeleeDamageBonusDone
    &Aura::HandleAuraModIncreaseEnergyPercent,              //132 SPELL_AURA_MOD_INCREASE_ENERGY_PERCENT
    &Aura::HandleAuraModIncreaseHealthPercent,              //133 SPELL_AURA_MOD_INCREASE_HEALTH_PERCENT
    &Aura::HandleAuraModRegenInterrupt,                     //134 SPELL_AURA_MOD_MANA_REGEN_INTERRUPT
    &Aura::HandleModHealingDone,                            //135 SPELL_AURA_MOD_HEALING_DONE
    &Aura::HandleNoImmediateEffect,                         //136 SPELL_AURA_MOD_HEALING_DONE_PERCENT   implemented in Unit::SpellHealingBonusDone
    &Aura::HandleModTotalPercentStat,                       //137 SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE
    &Aura::HandleModMeleeSpeedPct,                          //138 SPELL_AURA_MOD_MELEE_HASTE
    &Aura::HandleForceReaction,                             //139 SPELL_AURA_FORCE_REACTION
    &Aura::HandleAuraModRangedHaste,                        //140 SPELL_AURA_MOD_RANGED_HASTE
    &Aura::HandleRangedAmmoHaste,                           //141 SPELL_AURA_MOD_RANGED_AMMO_HASTE
    &Aura::HandleAuraModBaseResistancePercent,              //142 SPELL_AURA_MOD_BASE_RESISTANCE_PCT
    &Aura::HandleAuraModResistanceExclusive,                //143 SPELL_AURA_MOD_RESISTANCE_EXCLUSIVE
    &Aura::HandleAuraSafeFall,                              //144 SPELL_AURA_SAFE_FALL                         implemented in WorldSession::HandleMovementOpcodes
    &Aura::HandleUnused,                                    //145 SPELL_AURA_CHARISMA obsolete?
    &Aura::HandleUnused,                                    //146 SPELL_AURA_PERSUADED obsolete?
    &Aura::HandleModMechanicImmunityMask,                   //147 SPELL_AURA_MECHANIC_IMMUNITY_MASK            implemented in Unit::IsImmuneToSpell and Unit::IsImmuneToSpellEffect (check part)
    &Aura::HandleAuraRetainComboPoints,                     //148 SPELL_AURA_RETAIN_COMBO_POINTS
    &Aura::HandleNoImmediateEffect,                         //149 SPELL_AURA_RESIST_PUSHBACK
    &Aura::HandleShieldBlockValue,                          //150 SPELL_AURA_MOD_SHIELD_BLOCKVALUE_PCT
    &Aura::HandleAuraTrackStealthed,                        //151 SPELL_AURA_TRACK_STEALTHED
    &Aura::HandleNoImmediateEffect,                         //152 SPELL_AURA_MOD_DETECTED_RANGE         implemented in Creature::GetAttackDistance
    &Aura::HandleNoImmediateEffect,                         //153 SPELL_AURA_SPLIT_DAMAGE_FLAT          implemented in Unit::CalculateAbsorbAndResist
    &Aura::HandleNoImmediateEffect,                         //154 SPELL_AURA_MOD_STEALTH_LEVEL          implemented in Unit::IsVisibleForOrDetect
    &Aura::HandleModWaterBreathing,                         //155 SPELL_AURA_MOD_WATER_BREATHING
    &Aura::HandleNoImmediateEffect,                         //156 SPELL_AURA_MOD_REPUTATION_GAIN        implemented in Player::CalculateReputationGain
    &Aura::HandleUnused,                                    //157 SPELL_AURA_PET_DAMAGE_MULTI (single test like spell 20782, also single for 214 aura)
    &Aura::HandleShieldBlockValue,                          //158 SPELL_AURA_MOD_SHIELD_BLOCKVALUE
    &Aura::HandleNoImmediateEffect,                         //159 SPELL_AURA_NO_PVP_CREDIT      only for Honorless Target spell
    &Aura::HandleNoImmediateEffect,                         //160 SPELL_AURA_MOD_AOE_AVOIDANCE                 implemented in SpellCaster::MagicSpellHitChance
    &Aura::HandleNoImmediateEffect,                         //161 SPELL_AURA_MOD_HEALTH_REGEN_IN_COMBAT
    &Aura::HandleAuraPowerBurn,                             //162 SPELL_AURA_POWER_BURN_MANA
    &Aura::HandleUnused,                                    //163 SPELL_AURA_MOD_CRIT_DAMAGE_BONUS
    &Aura::HandleUnused,                                    //164 useless, only one test spell
    &Aura::HandleNoImmediateEffect,                         //165 SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS implemented in Unit::MeleeDamageBonusDone
    &Aura::HandleAuraModAttackPowerPercent,                 //166 SPELL_AURA_MOD_ATTACK_POWER_PCT
    &Aura::HandleAuraModRangedAttackPowerPercent,           //167 SPELL_AURA_MOD_RANGED_ATTACK_POWER_PCT
    &Aura::HandleNoImmediateEffect,                         //168 SPELL_AURA_MOD_DAMAGE_DONE_VERSUS            implemented in Unit::SpellDamageBonusDone, Unit::MeleeDamageBonusDone
    &Aura::HandleNoImmediateEffect,                         //169 SPELL_AURA_MOD_CRIT_PERCENT_VERSUS           implemented in Unit::DealDamageBySchool, Unit::DoAttackDamage, Unit::SpellCriticalBonus
    &Aura::HandleDetectAmore,                               //170 SPELL_AURA_DETECT_AMORE       only for Detect Amore spell
    &Aura::HandleAuraModIncreaseSpeed,                      //171 SPELL_AURA_MOD_SPEED_NOT_STACK
    &Aura::HandleAuraModIncreaseMountedSpeed,               //172 SPELL_AURA_MOD_MOUNTED_SPEED_NOT_STACK
    &Aura::HandleUnused,                                    //173 SPELL_AURA_ALLOW_CHAMPION_SPELLS  only for Proclaim Champion spell
    &Aura::HandleModSpellDamagePercentFromStat,             //174 SPELL_AURA_MOD_SPELL_DAMAGE_OF_STAT_PERCENT  implemented in Unit::SpellBaseDamageBonusDone (in 1.12.* only spirit)
    &Aura::HandleModSpellHealingPercentFromStat,            //175 SPELL_AURA_MOD_SPELL_HEALING_OF_STAT_PERCENT implemented in Unit::SpellBaseHealingBonusDone (in 1.12.* only spirit)
    &Aura::HandleSpiritOfRedemption,                        //176 SPELL_AURA_SPIRIT_OF_REDEMPTION   only for Spirit of Redemption spell, die at aura end
    &Aura::HandleAuraAoeCharm,                              //177 SPELL_AURA_AOE_CHARM
    &Aura::HandleNoImmediateEffect,                         //178 SPELL_AURA_MOD_DEBUFF_RESISTANCE          implemented in SpellCaster::MagicSpellHitChance
    &Aura::HandleNoImmediateEffect,                         //179 SPELL_AURA_MOD_ATTACKER_SPELL_CRIT_CHANCE implemented in Unit::SpellCriticalBonus
    &Aura::HandleNoImmediateEffect,                         //180 SPELL_AURA_MOD_FLAT_SPELL_DAMAGE_VERSUS   implemented in Unit::SpellDamageBonusDone
    &Aura::HandleUnused,                                    //181 SPELL_AURA_MOD_FLAT_SPELL_CRIT_DAMAGE_VERSUS unused
    &Aura::HandleAuraModResistenceOfStatPercent,            //182 SPELL_AURA_MOD_RESISTANCE_OF_STAT_PERCENT
    &Aura::HandleNoImmediateEffect,                         //183 SPELL_AURA_MOD_CRITICAL_THREAT only used in 28746, implemented in ThreatCalcHelper::CalcThreat
    &Aura::HandleNoImmediateEffect,                         //184 SPELL_AURA_MOD_ATTACKER_MELEE_HIT_CHANCE  implemented in SpellCaster::GetMeleeMissChance
    &Aura::HandleNoImmediateEffect,                         //185 SPELL_AURA_MOD_ATTACKER_RANGED_HIT_CHANCE implemented in SpellCaster::GetMeleeMissChance
    &Aura::HandleNoImmediateEffect,                         //186 SPELL_AURA_MOD_ATTACKER_SPELL_HIT_CHANCE  implemented in SpellCaster::MagicSpellHitChance
    &Aura::HandleNoImmediateEffect,                         //187 SPELL_AURA_MOD_ATTACKER_MELEE_CRIT_CHANCE  implemented in Unit::GetUnitCriticalChance
    &Aura::HandleNoImmediateEffect,                         //188 SPELL_AURA_MOD_ATTACKER_RANGED_CRIT_CHANCE implemented in Unit::GetUnitCriticalChance
    &Aura::HandleUnused,                                    //189 SPELL_AURA_MOD_RATING (not used in 1.12.1)
    &Aura::HandleNoImmediateEffect,                         //190 SPELL_AURA_MOD_FACTION_REPUTATION_GAIN     implemented in Player::CalculateReputationGain
    &Aura::HandleAuraModUseNormalSpeed,                     //191 SPELL_AURA_USE_NORMAL_MOVEMENT_SPEED
    // Nostalrius - custom
    &Aura::HandleAuraAuraSpell,                             //192 SPELL_AURA_AURA_SPELL
    &Aura::HandleNoImmediateEffect,                         //193 SPELL_AURA_SPLIT_DAMAGE_GROUP_PCT          implemented in Unit::CalculateDamageAbsorbAndResist
    &Aura::HandleNoImmediateEffect,                         //194 SPELL_AURA_MOD_AOE_DAMAGE_PERCENT_TAKEN    implemented in Unit::MeleeDamageBonusTaken and Unit::SpellDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //195 SPELL_AURA_MOD_HONOR_GAIN                  implemented in Player::RewardHonorOnDeath
    &Aura::HandleEnableFlying,                              //196 SPELL_AURA_ENABLE_FLYING
    &Aura::HandleNoImmediateEffect,                         //197 SPELL_AURA_MOD_PERIODIC_DAMAGE_PERCENT_TAKEN implemented in Unit::MeleeDamageBonusTaken and Unit::SpellDamageBonusTaken
    &Aura::HandleNoImmediateEffect,                         //198 SPELL_AURA_MOD_CRIT_DAMAGE_BONUS_TAKEN     implemented where critical damage is calculated
    &Aura::HandleModHealingFromArmor,                       //199 SPELL_AURA_MOD_SPELL_HEALING_OF_ARMOR_PERCENT implemented in SpellCaster::SpellBaseHealingBonusDone
    &Aura::HandleNoImmediateEffect,                         //200 SPELL_AURA_TRANSFER_TOTEM_THREAT           implemented in ThreatManager::addThreat
    &Aura::HandleAuraAuraSpell,                             //201 SPELL_AURA_TRIGGER_AURA_ON_TOTEMS
    &Aura::HandleAuraModPetStatsFromOwner,                  //202 SPELL_AURA_MOD_PET_STAT_PERCENT_OF_OWNER   implemented in Creature::UpdateStats
    &Aura::HandleAuraModPetStatsFromOwner,                  //203 SPELL_AURA_MOD_PET_ARMOR_PERCENT_OF_OWNER  implemented in Pet::UpdateArmor
    &Aura::HandleAuraModPetStatsFromOwner,                  //204 SPELL_AURA_MOD_PET_RESISTANCE_PERCENT_OF_OWNER implemented in Pet::UpdateResistances
    &Aura::HandleAuraModPetStatsFromOwner,                  //205 SPELL_AURA_MOD_PET_ATTACK_POWER_PERCENT_OF_OWNER implemented in Pet::UpdateAttackPowerAndDamage
    &Aura::HandleAuraModPetStatsFromOwner,                  //206 SPELL_AURA_MOD_PET_SPELL_DAMAGE_PERCENT_OF_OWNER implemented where pet spell power is calculated
    &Aura::HandleNoImmediateEffect,                         //207 SPELL_AURA_MOD_ATTACK_AND_SPELL_RANGE      implemented in the range checks
    &Aura::HandleNoImmediateEffect,                         //208 SPELL_AURA_MOD_REAGENT_CONSUMPTION_CHANCE  implemented in Spell::TakeReagents
    &Aura::HandleNoImmediateEffect,                         //209 SPELL_AURA_MOD_MECHANIC_DURATION           implemented in SpellAuraHolder
    &Aura::HandleNoImmediateEffect,                         //210 SPELL_AURA_MOD_SELF_RESURRECTION_RECOVERY  implemented in Spell::EffectSelfResurrect
    &Aura::HandleAuraModPetStatsFromOwner,                  //211 SPELL_AURA_MOD_PET_SPELL_CRIT_PERCENT_OF_OWNER implemented in Unit::GetSpellCritChance
    &Aura::HandleNoImmediateEffect,                         //212 SPELL_AURA_MOD_IGNORE_TARGET_ARMOR         implemented in armor reduction
    &Aura::HandleNoImmediateEffect,                         //213 SPELL_AURA_MOD_SPELL_DAMAGE_OF_INTELLECT_PERCENT implemented in SpellBaseDamageBonusDone
    &Aura::HandleNoImmediateEffect,                         //214 SPELL_AURA_MOD_MANA_GAIN_PERCENT           implemented in Unit::ModifyPower and Player::UpdateManaRegen
    &Aura::HandleAuraModPetStatsFromOwner,                  //215 SPELL_AURA_MOD_PET_SPELL_HIT_PERCENT_OF_OWNER implemented in SpellCaster::MagicSpellHitChance
    &Aura::HandleAuraModPetStatsFromOwner,                  //216 SPELL_AURA_MOD_PET_MELEE_HIT_PERCENT_OF_OWNER implemented in SpellCaster::GetMeleeMissChance
    &Aura::HandleNoImmediateEffect,                         //217 SPELL_AURA_MOD_ENERGY_REGEN_TIME           implemented in Player::RegenerateAll
    &Aura::HandleNoImmediateEffect,                         //218 SPELL_AURA_PERIODIC_TRIGGER_SPELL2         no spell gives it a triggered spell
    &Aura::HandleNoImmediateEffect,                         //219 SPELL_AURA_219                             unused
    &Aura::HandleNoImmediateEffect,                         //220 SPELL_AURA_MOD_DAMAGE_TAKEN_FROM_CASTER_PET implemented in the damage done bonuses
    &Aura::HandleAuraModAttackPowerArea,                    //221 SPELL_AURA_MOD_ATTACK_POWER_AREA
    &Aura::HandleAuraModAttackPowerPercentArea,             //222 SPELL_AURA_MOD_ATTACK_POWER_PERCENT_AREA
    &Aura::HandleNoImmediateEffect,                         //223 SPELL_AURA_MOD_ITEM_PROC_CHANCE            implemented in Player::CastItemCombatSpell
    &Aura::HandleNoImmediateEffect,                         //224 SPELL_AURA_MOD_BLOCK_DAMAGE_PERCENT        implemented where block is applied
    &Aura::HandleNoImmediateEffect,                         //225 SPELL_AURA_MOD_GATHERING_ITEM_CHANCE       implemented in LootStoreItem::Roll
    &Aura::HandleNoImmediateEffect,                         //226 SPELL_AURA_MOD_RAGE_FROM_DAMAGE_DEALT      proc, see Unit::HandleModRageFromDamageDealtAuraProc
};

static AuraType const frozenAuraTypes[] = { SPELL_AURA_MOD_ROOT, SPELL_AURA_MOD_STUN, SPELL_AURA_NONE };

Aura::Aura(SpellEntry const* spellproto, SpellEffectIndex eff, int32 *currentBasePoints, SpellAuraHolder* holder, Unit* target, Unit* caster, Item* castItem) :
    m_spellmod(nullptr), m_periodicTimer(0), m_periodicTick(0), m_removeMode(AURA_REMOVE_BY_DEFAULT),
    m_effIndex(eff), m_positive(false), m_isPeriodic(false), m_isAreaAura(false),
    m_isPersistent(false), m_in_use(0), m_spellAuraHolder(holder),
// NOSTALRIUS: Exclusive auras
    m_applied(false)
{
    MANGOS_ASSERT(target);
    MANGOS_ASSERT(spellproto && spellproto == sSpellMgr.GetSpellEntry(spellproto->Id) && "`info` must be pointer to a sSpellMgr element");
    ASSERT(spellproto->EffectApplyAuraName[eff]);

    m_currentBasePoints = currentBasePoints ? *currentBasePoints : spellproto->CalculateSimpleValue(eff);

    m_positive = spellproto->IsPositiveEffect(m_effIndex);
    m_applyTime = time(nullptr);

    float damage;
    if (!caster)
        damage = m_currentBasePoints;
    else
        damage = caster->CalculateSpellEffectValue(target, spellproto, m_effIndex, &m_currentBasePoints);

    damage *= GetStackAmount();

    if (caster && holder->GetAuraScript())
        damage = holder->GetAuraScript()->OnAuraValueCalculate(this, caster, target, spellproto, eff, castItem, damage);

    DEBUG_FILTER_LOG(LOG_FILTER_SPELL_CAST, "Aura: construct Spellid : %u, Aura : %u Target : %d Damage : %d", spellproto->Id, spellproto->EffectApplyAuraName[eff], spellproto->EffectImplicitTargetA[eff], damage);

    SetModifier(AuraType(spellproto->EffectApplyAuraName[eff]), damage, spellproto->EffectAmplitude[eff], spellproto->EffectMiscValue[eff]);

    // Snapshot the starting absorb amount so a script can reference it on shield break.
    if (m_modifier.m_auraname == SPELL_AURA_SCHOOL_ABSORB || m_modifier.m_auraname == SPELL_AURA_MANA_SHIELD)
        m_initialAbsorbAmount = int32(m_modifier.m_amount);
    CalculatePeriodic(caster ? caster->GetSpellModOwner() : nullptr, true);
    ComputeExclusive();
    if (IsLastAuraOnHolder())
    {
        // Exclude passive spells.
        if (holder->IsNeedVisibleSlot(caster))
        {
            if (m_positive)
                holder->CalculateForBuffLimit();
            else
                holder->CalculateForDebuffLimit();
        }

        if (!m_positive)
            holder->CalculateHeartBeat(caster, target);
    }
}

// a class formula of one aura, answered by the module that owns the class
static float FireAuraFormula(uint32 id, Aura* aura, Unit* caster, Unit* target, float value, bool apply = true)
{
    if (!McmHookWanted(id))
        return value;

    McmHookAuraFormula hook;
    McmHookInit(hook, id);
    hook.aura = aura;
    hook.caster = caster;
    hook.target = target;
    hook.apply = apply ? 1 : 0;
    hook.value = value;
    McmFireHook(hook);
    return hook.value;
}

void Aura::Refresh(Unit* caster, Unit* target, SpellAuraHolder* pRefreshWithHolder)
{
    Aura* pHolderAura = pRefreshWithHolder->GetAuraByEffectIndex(m_effIndex);
    if (!pHolderAura)
        return;
    m_periodicTick = 0;
    Player* modOwner = caster ? caster->GetSpellModOwner() : nullptr;
    m_applyTime = time(nullptr);
    CalculatePeriodic(modOwner, true);

    // re-calculation of damage amount
    if (IsApplied() || !IsExclusive())
    {
        // World of Warcraft Client Patch 1.7.0 (2005-09-13)
        // - When an attribute increasing effect (e.g. Arcane Intellect) is
        //   refreshed on a target, it will no longer reset the target's health or
        //   mana and then increase the total.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
        bool lockStats = false;
        switch (GetSpellProto()->EffectApplyAuraName[m_effIndex])
        {
            case SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE:
                if (GetSpellProto()->Attributes & 0x10)
                    break;
            // no break
            case SPELL_AURA_MOD_STAT:
            case SPELL_AURA_MOD_PERCENT_STAT:
            case SPELL_AURA_MOD_INCREASE_HEALTH:
            case SPELL_AURA_MOD_INCREASE_HEALTH_PERCENT: // Example: 27038
                lockStats = true;
                break;
        }
        if (lockStats)
            target->SetCanModifyStats(false);
#endif

        // unapply with the old modifiers and reapply with the new.
        ApplyModifier(false, true, false);
        // refresh of some modifier variables
        m_modifier.m_auraname = pHolderAura->GetModifier()->m_auraname;
        m_modifier.m_amount = pHolderAura->GetModifier()->m_amount;
        m_modifier.m_miscvalue = pHolderAura->GetModifier()->m_miscvalue;
        ApplyModifier(true, true, false);

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
        if (lockStats)
        {
            target->SetCanModifyStats(true);
            target->UpdateAllStats();
        }
#endif
    }
}

void SpellAuraHolder::Refresh(Unit* caster, Unit* target, SpellAuraHolder* pRefreshWithHolder)
{
    m_casterGuid = caster ? caster->GetObjectGuid() : target->GetObjectGuid();
    m_applyTime = time(nullptr);
    m_duration = pRefreshWithHolder->GetAuraDuration();
    m_maxDuration = pRefreshWithHolder->GetAuraMaxDuration();
    for (uint8 i = 0 ; i < MAX_EFFECT_INDEX; ++i)
    {
        if (Aura* pAura = GetAuraByEffectIndex(SpellEffectIndex(i)))
            pAura->Refresh(caster, target, pRefreshWithHolder);
    }
    UpdateAuraDuration();
    UpdateAuraApplication();
}

bool SpellAuraHolder::CanBeRefreshedBy(SpellAuraHolder* other) const
{
    if (!other)
        return false;
    if (other->GetCasterGuid() != GetCasterGuid())
        return false;
    // Must be the same Spell Effect ID
    if (other->GetId() != GetId())
        return false;
    if (m_spellProto->StackAmount) // Has stacks
        return false;
    if (m_spellProto->procCharges) // Or has charges (fixes a visual bug)
        return false;
    return true;
}

bool SpellAuraHolder::IsMoreImportantVisualAuraThan(SpellAuraHolder* other) const
{
    // Same category: last aura applies
    if (m_visibleSlotLimitScore == other->m_visibleSlotLimitScore)
        return m_applyTime > other->m_applyTime;
    // Else, compare categories
    return m_visibleSlotLimitScore > other->m_visibleSlotLimitScore;
}

Aura::~Aura()
{
    delete m_spellmod;
}

AreaAura::AreaAura(SpellEntry const* spellproto, SpellEffectIndex eff, int32 *currentBasePoints, SpellAuraHolder* holder, Unit* target,
                   Unit* caster, Item* castItem, uint32 originalRankSpellId) : Aura(spellproto, eff, currentBasePoints, holder, target, caster, castItem), m_originalRankSpellId(originalRankSpellId)
{
    m_isAreaAura = true;

    // caster==nullptr in constructor args if target==caster in fact
    Unit* caster_ptr = caster ? caster : target;

    m_radius = GetSpellRadius(sSpellRadiusStore.LookupEntry(spellproto->EffectRadiusIndex[m_effIndex]));
    if (Player* modOwner = caster_ptr->GetSpellModOwner())
        modOwner->ApplySpellMod(spellproto->Id, SPELLMOD_RADIUS, m_radius);

    switch (spellproto->Effect[eff])
    {
        case SPELL_EFFECT_APPLY_AREA_AURA_PARTY:
            m_areaAuraType = AREA_AURA_PARTY;
            if (target->GetCharmerOrOwnerOrOwnGuid().IsCreature())
                m_areaAuraType = AREA_AURA_FRIEND;
            if (target->GetTypeId() == TYPEID_UNIT && ((Creature*)target)->IsTotem())
                m_modifier.m_auraname = SPELL_AURA_NONE;
            break;
        case SPELL_EFFECT_APPLY_AREA_AURA_RAID:
            m_areaAuraType = AREA_AURA_RAID;
            if (target->GetCharmerOrOwnerOrOwnGuid().IsCreature())
                m_areaAuraType = AREA_AURA_FRIEND;
            if (target->GetTypeId() == TYPEID_UNIT && ((Creature*)target)->IsTotem())
                m_modifier.m_auraname = SPELL_AURA_NONE;
            break;
        case SPELL_EFFECT_APPLY_AREA_AURA_FRIEND:
            m_areaAuraType = AREA_AURA_FRIEND;
            break;
        case SPELL_EFFECT_APPLY_AREA_AURA_ENEMY:
            m_areaAuraType = AREA_AURA_ENEMY;
            if (target == caster_ptr)
                m_modifier.m_auraname = SPELL_AURA_NONE;    // Do not do any effect on self
            break;
        case SPELL_EFFECT_APPLY_AREA_AURA_PET:
            m_areaAuraType = AREA_AURA_PET;
            break;
        case SPELL_EFFECT_APPLY_AREA_AURA_OWNER:
        case SPELL_EFFECT_APPLY_AURA_PET:
            m_areaAuraType = AREA_AURA_OWNER;
            if (target == caster_ptr)
                m_modifier.m_auraname = SPELL_AURA_NONE;
            break;
        default:
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Wrong spell effect in AreaAura constructor");
            MANGOS_ASSERT(false);
            break;
    }
}

AreaAura::~AreaAura()
{
}

PersistentAreaAura::PersistentAreaAura(ObjectGuid dynObjectGuid, SpellEntry const* spellproto, SpellEffectIndex eff, SpellAuraHolder* holder, Unit* target, Unit* caster) :
    Aura(spellproto, eff, nullptr, holder, target, caster, nullptr), m_dynObjectGuid(dynObjectGuid)
{
    m_isPersistent = true;
}

PersistentAreaAura::~PersistentAreaAura()
{
}

DynamicObject* PersistentAreaAura::GetDynObject() const
{
    if (GetTarget()->IsInWorld())
        return GetTarget()->GetMap()->GetDynamicObject(m_dynObjectGuid);
    return nullptr;
}

SingleEnemyTargetAura::SingleEnemyTargetAura(SpellEntry const* spellproto, SpellEffectIndex eff, int32 *currentBasePoints, SpellAuraHolder* holder, Unit* target,
        Unit* caster, Item* castItem) : Aura(spellproto, eff, currentBasePoints, holder, target, caster, castItem)
{
    if (caster)
        m_castersTargetGuid = caster->GetTypeId() == TYPEID_PLAYER ? ((Player*)caster)->GetSelectionGuid() : caster->GetTargetGuid();
}

SingleEnemyTargetAura::~SingleEnemyTargetAura()
{
}

Unit* SingleEnemyTargetAura::GetTriggerTarget() const
{
    return ObjectAccessor::GetUnit(*(m_spellAuraHolder->GetTarget()), m_castersTargetGuid);
}

Aura* CreateAura(SpellEntry const* spellproto, SpellEffectIndex eff, int32 *currentBasePoints, SpellAuraHolder* holder, Unit* target, Unit* caster, Item* castItem)
{
    Aura* pAura;
    if (IsAreaAuraEffect(spellproto->Effect[eff]))
        pAura = new AreaAura(spellproto, eff, currentBasePoints, holder, target, caster, castItem);
    else
        pAura = new Aura(spellproto, eff, currentBasePoints, holder, target, caster, castItem);
    if (holder->GetAuraScript())
        holder->GetAuraScript()->OnAuraInit(pAura);
    return pAura;
}

SpellAuraHolder* CreateSpellAuraHolder(SpellEntry const* spellproto, Unit* target, Unit* caster, WorldObject* realCaster, Item* castItem)
{
    return new SpellAuraHolder(spellproto, target, caster, castItem, realCaster);
}

void Aura::SetModifier(AuraType t, float a, uint32 pt, int32 miscValue)
{
    m_modifier.m_auraname = t;
    m_modifier.m_amount = std::trunc(a);           // an aura amount is a whole number
    m_modifier.m_miscvalue = miscValue;
    m_modifier.periodictime = pt;
}

int32 Aura::GetMiscValue() const
{
    return m_spellAuraHolder->GetSpellProto()->EffectMiscValue[m_effIndex];
}

void Aura::UpdatePeriodicTimer(int32 duration)
{
    if (m_isPeriodic)
    {
        // If duration gets changed, also change the periodic timer so that we
        // aren't losing out on ticks. Required for channeled spells that utilize
        // dynamic objects - don't want periodic timer initialized to the full
        // tick timer on entry into the aura
        // Avoid using modulo if we don't need to (slight perf increase)
        int32 newtick = (duration > m_modifier.periodictime) ? (duration % m_modifier.periodictime) : duration;
        // can be a divisible amount, in which case set it to the full period
        if (!newtick)
            newtick = m_modifier.periodictime;

        m_periodicTimer = newtick;
    }
}

void Aura::UpdateForAffected(uint32 diff)
{
    SetInUse(true);
    Aura::Update(diff);
    SetInUse(false);
}

void Aura::Update(uint32 diff)
{
    if (m_isPeriodic)
    {
        m_periodicTimer -= (int32)(diff & 0x7FFFFFFF);

        if (m_periodicTimer <= 0) // tick also at m_periodicTimer==0 to prevent lost last tick in case max m_duration == (max m_periodicTimer)*N
        {
            // update before applying (aura can be removed in TriggerSpell or PeriodicTick calls)
            // dont allow timer to drift off to huge negative value over time for permanent periodic auras on mobs
            if (m_periodicTimer < -m_modifier.periodictime)
                m_periodicTimer = 0;
            else
                m_periodicTimer += m_modifier.periodictime;

            ++m_periodicTick; // for some infinity auras in some cases can overflow and reset
            PeriodicTick();
        }
    }

    if (GetSpellProto()->EffectImplicitTargetA[0] == TARGET_UNIT_RAID_AND_CLASS) // remove greater blessings on leaving raid
    {
        Unit* pTarget = GetTarget();
        ObjectGuid casterGuid = GetCasterGuid();
        if (casterGuid.IsPlayer() && casterGuid != pTarget->GetObjectGuid() && casterGuid != pTarget->GetCharmerOrOwnerGuid())
        {
            Player* pTargetPlayer = pTarget->GetCharmerOrOwnerPlayerOrPlayerItself();
            if (!pTargetPlayer || !pTargetPlayer->GetGroup() || !pTargetPlayer->GetGroup()->IsMember(casterGuid))
                pTarget->RemoveAurasByCasterSpell(GetId(), casterGuid, AURA_REMOVE_BY_GROUP);
        }
    }
}

// Called by caster of this area aura to tick auras for affected targets
void AreaAura::UpdateForAffected(uint32 diff)
{
    Aura::UpdateForAffected(diff);
}

void AreaAura::Update(uint32 diff)
{
    // update for the caster of the aura
    if (GetCasterGuid() == GetTarget()->GetObjectGuid())
    {
        Unit* caster = GetTarget();

        if (!caster->HasUnitState(UNIT_STATE_ISOLATED))
        {
            Unit* owner = caster->GetCharmerOrOwner();
            if (!owner)
                owner = caster;
            Spell::UnitList targets;

            switch (m_areaAuraType)
            {
                case AREA_AURA_PARTY:
                {
                    Group* pGroup = nullptr;

                    if (owner->GetTypeId() == TYPEID_PLAYER)
                        pGroup = ((Player*)owner)->GetGroup();

                    if (pGroup)
                    {
                        uint8 subgroup = ((Player*)owner)->GetSubGroup();
                        for (GroupReference* itr = pGroup->GetFirstMember(); itr != nullptr; itr = itr->next())
                        {
                            Player* Target = itr->getSource();
                            if (Target && Target->IsAlive() && Target->GetSubGroup() == subgroup &&
                               (!Target->m_duel || owner == Target) && caster->IsFriendlyTo(Target) &&
                               (caster->IsPvP() || !Target->IsPvP() || Target->GetMapId() > 1)) // outside the continents pvp flagged targets get unflagged auras too
                            {
                                if (caster->IsWithinDistInMap(Target, m_radius))
                                    targets.push_back(Target);
                                Pet* pet = Target->GetPet();
                                if (pet && pet->IsAlive() && caster->IsWithinDistInMap(pet, m_radius))
                                    targets.push_back(pet);
                            }
                        }
                    }
                    else
                    {
                        // add owner
                        if (owner != caster && caster->IsWithinDistInMap(owner, m_radius))
                            targets.push_back(owner);
                        // add caster's pet
                        Unit* pet = caster->GetPet();
                        if (pet && caster->IsWithinDistInMap(pet, m_radius))
                            targets.push_back(pet);
                    }
                    break;
                }
                case AREA_AURA_RAID:
                {
                    Group* pGroup = nullptr;

                    if (owner->GetTypeId() == TYPEID_PLAYER)
                        pGroup = ((Player*)owner)->GetGroup();

                    if (pGroup)
                    {
                        for (GroupReference* itr = pGroup->GetFirstMember(); itr != nullptr; itr = itr->next())
                        {
                            Player* Target = itr->getSource();
                            if (Target && Target->IsAlive() &&
                                caster->IsFriendlyTo(Target) &&
                               (caster->IsPvP() || !Target->IsPvP() || Target->GetMapId() > 1)) // outside the continents pvp flagged targets get unflagged auras too
                            {
                                if (caster->IsWithinDistInMap(Target, m_radius))
                                    targets.push_back(Target);
                                Pet* pet = Target->GetPet();
                                if (pet && pet->IsAlive() && caster->IsWithinDistInMap(pet, m_radius))
                                    targets.push_back(pet);
                            }
                        }
                    }
                    else
                    {
                        // add owner
                        if (owner != caster && caster->IsWithinDistInMap(owner, m_radius))
                            targets.push_back(owner);

                        // add caster's pet
                        Unit* pet = caster->GetPet();
                        if (pet && caster->IsWithinDistInMap(pet, m_radius))
                            targets.push_back(pet);
                    }
                    break;
                }
                case AREA_AURA_FRIEND:
                {
                    MaNGOS::AnyFriendlyUnitInObjectRangeCheck u_check(caster, m_radius);
                    MaNGOS::UnitListSearcher<MaNGOS::AnyFriendlyUnitInObjectRangeCheck> searcher(targets, u_check);
                    Cell::VisitAllObjects(caster, searcher, m_radius);
                    break;
                }
                case AREA_AURA_ENEMY:
                {
                    MaNGOS::AnyAoETargetUnitInObjectRangeCheck u_check(caster, caster, m_radius); // No GetCharmer in searcher
                    MaNGOS::UnitListSearcher<MaNGOS::AnyAoETargetUnitInObjectRangeCheck> searcher(targets, u_check);
                    Cell::VisitAllObjects(caster, searcher, m_radius);
                    break;
                }
                case AREA_AURA_OWNER:
                {
                    if (owner != caster && caster->IsWithinDistInMap(owner, m_radius))
                        targets.push_back(owner);
                    else if (Pet* pet = caster->GetPet())
                    {
                        if (pet->IsAlive() && caster->IsWithinDistInMap(pet, m_radius))
                            targets.push_back(pet);
                    }

                    if (GetSpellProto()->Custom & SPELL_CUSTOM_AREA_REACHES_ENSLAVED_DEMON)
                    {
                        Unit* charm = caster->GetCharm();
                        if (caster->IsWarlockEnslavedDemon(charm) && caster->IsWithinDistInMap(charm, m_radius))
                            targets.push_back(charm);
                    }
                    break;
                }
                case AREA_AURA_PET:
                {
                    if (owner != caster && caster->IsWithinDistInMap(owner, m_radius))
                        targets.push_back(owner);
                    break;
                }
                case AREA_AURA_CREATURE_GROUP:
                {
                    if (Creature* pCreature = caster->ToCreature())
                    {
                        if (pCreature->GetCreatureGroup())
                        {
                            MaNGOS::AnyCreatureGroupMembersInObjectRangeCheck u_check(pCreature, m_radius);
                            MaNGOS::UnitListSearcher<MaNGOS::AnyCreatureGroupMembersInObjectRangeCheck> searcher(targets, u_check);
                            Cell::VisitAllObjects(pCreature, searcher, m_radius);
                        }
                        else
                        {
                            // alternative when missing group definition, apply to same faction units
                            MaNGOS::AnySameFactionUnitInObjectRangeCheck u_check(pCreature, m_radius);
                            MaNGOS::UnitListSearcher<MaNGOS::AnySameFactionUnitInObjectRangeCheck> searcher(targets, u_check);
                            Cell::VisitAllObjects(pCreature, searcher, m_radius);
                        }
                    }

                    // add owner
                    if (owner != caster && caster->IsWithinDistInMap(owner, m_radius) && std::find(targets.begin(), targets.end(), owner) == targets.end())
                        targets.push_back(owner);

                    // add caster's pet
                    Unit* pet = caster->GetPet();
                    if (pet && caster->IsWithinDistInMap(pet, m_radius) && std::find(targets.begin(), targets.end(), pet) == targets.end())
                        targets.push_back(pet);

                    break;
                }
            }

            for (auto const& target : targets)
            {
                if (GetAuraScript() && !GetAuraScript()->OnAreaAuraCheckTarget(this, target))
                    continue;

                // default flag is to apply aura to current iteration target, set to
                // false if an area aura of the same spellid exists on the target
                bool apply = true;

                SpellEntry const* actualSpellInfo;
                if (GetCasterGuid() == target->GetObjectGuid()) // if caster is same as target then no need to change rank of the spell
                    actualSpellInfo = GetSpellProto();
                else
                    actualSpellInfo = sSpellMgr.SelectAuraRankForLevel(GetSpellProto(), target->GetLevel()); // use spell id according level of the target
                if (!actualSpellInfo)
                    continue;

                Unit::SpellAuraHolderBounds spair = target->GetSpellAuraHolderBounds(actualSpellInfo->Id);
                // we need to ignore present caster self applied area auras sometimes
                // in cases where this is the only aura applied for this spell effect
                for (Unit::SpellAuraHolderMap::const_iterator i = spair.first; i != spair.second; ++i)
                {
                    if (i->second->IsDeleted())
                        continue;

                    Aura* aur = i->second->GetAuraByEffectIndex(m_effIndex);

                    if (aur)
                    {
                        // If this unit is the caster, update the tick. Units won't tick their
                        // own area auras. Make sure we don't double tick if this unit is the caster
                        // though
                        if (i->second->GetCasterGuid() == GetCasterGuid() && i->second->GetTarget()->GetObjectGuid() != GetCasterGuid())
                        {
                            aur->UpdateForAffected(diff);
                        }

                        // in generic case not allow stacking area auras
                        apply = false;
                        break;
                    }
                    else
                        continue;
                }

                if (!apply)
                    continue;

                // Skip some targets (TODO: Might require better checks, also unclear how the actual caster must/can be handled)
                if (actualSpellInfo->HasAttribute(SPELL_ATTR_EX3_ONLY_ON_PLAYER) && target->GetTypeId() != TYPEID_PLAYER)
                    continue;

                int32 actualBasePoints = m_currentBasePoints;
                // recalculate basepoints for lower rank (all AreaAura spell not use custom basepoints?)
                if (actualSpellInfo != GetSpellProto())
                    actualBasePoints = actualSpellInfo->CalculateSimpleValue(m_effIndex);

                SpellAuraHolder* holder = target->GetSpellAuraHolder(actualSpellInfo->Id, GetCasterGuid());

                bool addedToExisting = true;
                if (!holder)
                {
                    holder = CreateSpellAuraHolder(actualSpellInfo, target, caster, caster);
                    addedToExisting = false;
                }

                AreaAura* aur = new AreaAura(actualSpellInfo, m_effIndex, &actualBasePoints, holder, target, caster, nullptr, GetSpellProto()->Id);
                holder->AddAura(aur, m_effIndex);

                if (!holder->IsPassive() && !holder->IsPermanent())
                {
                    // Aura duration has already been decremented in caster holder update, so re-add
                    // for the target's holder or it will be one diff in the future
                    holder->SetAuraDuration(GetAuraDuration() + diff);
                }

                // Caster's aura will tick at the end of this method, so subtract now to remain synced
                holder->RefreshAuraPeriodicTimers(m_periodicTimer - diff);

                if (addedToExisting)
                {
                    target->AddAuraToModList(aur);
                    holder->SetInUse(true);
                    aur->ApplyModifier(true, true);
                    holder->SetInUse(false);
                }
                else if (!target->AddSpellAuraHolder(holder))
                    holder = nullptr;

                sLog.Out(LOG_BASIC, LOG_LVL_DETAIL, "Added aura %u to holder for spell %u on %s", m_effIndex, GetId(), target->GetName());

                // Add holder to spell if it's channeled so the updates are synced
                if (holder && IsChanneled() && !addedToExisting)
                {
                    if (Spell* spell = caster->GetCurrentSpell(CURRENT_CHANNELED_SPELL))
                    {
                        spell->AddChanneledAuraHolder(holder);
                    }
                }
            }
        }
        Aura::Update(diff);
    }
    else                                                    // aura at non-caster
    {
        Unit* caster = GetCaster();
        Unit* target = GetTarget();
        uint32 originalRankSpellId = m_originalRankSpellId ? m_originalRankSpellId : GetId(); // caster may have different spell id if target has lower level

        // Aura updates in caster update, see above
        //Aura::Update(diff);

        // only do range/removal check, tick is done on caster update to remain in sync
        // remove aura if out-of-range from caster (after teleport for example)
        // or caster is isolated or caster no longer has the aura
        // or caster is (no longer) friendly
        bool needFriendly = (m_areaAuraType != AREA_AURA_ENEMY);
        if (!caster ||
            caster->HasUnitState(UNIT_STATE_ISOLATED) ||
            !caster->HasAura(originalRankSpellId, GetEffIndex()) ||
            !caster->IsWithinDistInMap(target, m_radius) ||
            caster->IsFriendlyTo(target) != needFriendly
            )
        {
            target->RemoveSingleAuraFromSpellAuraHolder(GetId(), GetEffIndex(), GetCasterGuid(), AURA_REMOVE_BY_RANGE);
        }
        else if (m_areaAuraType == AREA_AURA_PARTY)         // check if in same sub group
        {
            // not check group if target == owner or target == pet
            if (caster->GetCharmerOrOwnerGuid() != target->GetObjectGuid() && caster->GetObjectGuid() != target->GetCharmerOrOwnerGuid())
            {
                Player* check = caster->GetCharmerOrOwnerPlayerOrPlayerItself();

                Group* pGroup = check ? check->GetGroup() : nullptr;
                if (pGroup)
                {
                    Player* checkTarget = target->GetCharmerOrOwnerPlayerOrPlayerItself();
                    if (!checkTarget || !pGroup->SameSubGroup(check, checkTarget))
                        target->RemoveSingleAuraFromSpellAuraHolder(GetId(), GetEffIndex(), GetCasterGuid(), AURA_REMOVE_BY_GROUP);
                }
                else
                    target->RemoveSingleAuraFromSpellAuraHolder(GetId(), GetEffIndex(), GetCasterGuid(), AURA_REMOVE_BY_GROUP);
            }
        }
        else if (m_areaAuraType == AREA_AURA_PET)
        {
            if (target->GetObjectGuid() != caster->GetCharmerOrOwnerGuid())
                target->RemoveSingleAuraFromSpellAuraHolder(GetId(), GetEffIndex(), GetCasterGuid(), AURA_REMOVE_BY_GROUP);
        }
    }
}

void PersistentAreaAura::Update(uint32 diff)
{
    // remove the aura if its caster or the dynamic object causing it was removed
    // or if the target moves too far from the dynamic object

    bool remove;

    // Explosive Trap Effect should not be removed on leaving radius.
    if (remove = !GetSpellProto()->HasAttribute(SPELL_ATTR_EX3_NO_AVOIDANCE)) // assignment
    {
        Unit* pTarget = GetTarget();
        if (DynamicObject* pDynObject = GetDynObject())
        {
            if (pTarget->IsWithinDistInMap(pDynObject, pDynObject->GetRadius()))
                remove = false;
            else
                pDynObject->RemoveAffected(pTarget);           // let later reapply if target return to range
        }
    }

    // Note: Unit may have been removed from the world (mid-teleport) during this
    // update (since the caster updates area auras). We shouldn't be ticking it
    // when the target is out of range anyway.
    if (remove)
        GetTarget()->RemoveSingleAuraFromSpellAuraHolder(GetHolder(), m_effIndex, AURA_REMOVE_BY_RANGE);
    else
        Aura::Update(diff);
}

void Aura::ApplyModifier(bool apply, bool Real, bool skipCheckExclusive)
{
    // ApplyModifier is always called from Unit::RemoveAura
    if (IsApplied() == apply)
        return;
    AuraType aura = m_modifier.m_auraname;

    GetHolder()->SetInUse(true);
    SetInUse(true);
    // NOSTALRIUS: Exclusive auras.
    if (apply && !skipCheckExclusive && IsExclusive() && !ExclusiveAuraCanApply())
    {
        GetHolder()->SetInUse(false);
        SetInUse(false);
        return;
    }
    m_applied = apply;

    if (GetAuraScript())
        GetAuraScript()->OnBeforeApply(this, apply);
    if (Real && GetAuraScript())
        GetAuraScript()->OnBeforeRealApply(this, apply);
    if (aura < TOTAL_AURAS)
        (this->*AuraHandler [aura])(apply, Real);
    if (Real && GetAuraScript())
        GetAuraScript()->OnAfterRealApply(this, apply);
    if (GetAuraScript())
        GetAuraScript()->OnAfterApply(this, apply);
    else if (Real)                                          // no module AuraScript: a module's aura rows (apply, remove, expire, remove-not-dispel)
    {
        if (McmWorldHooks const* mcm = McmGetWorldHooks())
            if (mcm->auraEvent)
            {
                mcm->auraEvent(this, apply ? 0 : 1);
                if (!apply && m_removeMode == AURA_REMOVE_BY_EXPIRE)
                    mcm->auraEvent(this, 2);
                if (!apply && m_removeMode != AURA_REMOVE_BY_DISPEL)
                    mcm->auraEvent(this, 5);
            }
    }

    if (Real)
    {
        if (apply)
        {
            ScriptRegistry<UnitScript>::ForEachEnabledHook(UNITHOOK_ON_AURA_APPLY, [&](UnitScript* script)
            {
                script->OnAuraApply(GetTarget(), this);
            });
        }
        else
        {
            ScriptRegistry<UnitScript>::ForEachEnabledHook(UNITHOOK_ON_AURA_REMOVE, [&](UnitScript* script)
            {
                script->OnAuraRemove(GetTarget(), this);
            });
        }
    }

    if (!apply && !skipCheckExclusive && IsExclusive())
        ExclusiveAuraUnapply();

    SetInUse(false);
    GetHolder()->SetInUse(false);
}

bool Aura::IsAffectedOnSpell(SpellEntry const* spell) const
{
    if (m_spellmod)
        return m_spellmod->IsAffectedOnSpell(spell);

    // Check family name
    if (spell->SpellFamilyName != GetSpellProto()->SpellFamilyName)
        return false;

    uint64 mask = sSpellMgr.GetSpellAffectMask(GetId(), GetEffIndex());
    return spell->IsFitToFamilyMask(mask);
}

bool Aura::CanProcFrom(SpellEntry const* spell, uint32 EventProcEx, uint32 procEx, bool active, bool useClassMask) const
{
    // Check EffectClassMask (stored in EffectItemType)
    uint64 mask = sSpellMgr.GetSpellAffectMask(GetId(), GetEffIndex());

    // Nostalrius: it's the least we can do to use 'spell_proc_event' a little bit, right?
    if (!mask)
        if (SpellProcEventEntry const* entry = sSpellMgr.GetSpellProcEvent(GetId()))
            mask = entry->spellFamilyMask[GetEffIndex()];

    // if no class mask defined, or spell_proc_event has SpellFamilyName=0 - allow proc
    if (!useClassMask || !mask)
    {
        if (!(EventProcEx & PROC_EX_EX_TRIGGER_ALWAYS))
        {
            // Check for extra req (if none) and hit/crit
            if (EventProcEx == PROC_EX_NONE)
            {
                // No extra req, so can trigger only for active (damage/healing present) and hit/crit
                return (procEx & (PROC_EX_NORMAL_HIT | PROC_EX_CRITICAL_HIT)) && active;
            }
            else // Passive spells hits here only if resist/reflect/immune/evade
            {
                // Passive spells can`t trigger if need hit (exclude cases when procExtra include non-active flags)
                if ((EventProcEx & (PROC_EX_NORMAL_HIT | PROC_EX_CRITICAL_HIT) & procEx) && !active &&
                   !(EventProcEx & (PROX_EX_NO_DAMAGE_MASK) & procEx))
                    return false;
            }
        }
        return true;
    }
    else
    {
        // SpellFamilyName check is performed in SpellMgr::IsSpellProcEventCanTriggeredBy and it is done once for whole holder
        // note: SpellFamilyName is not checked if no spell_proc_event is defined
        return !!(mask & spell->SpellFamilyFlags);
    }
}

void Aura::ReapplyAffectedPassiveAuras(Unit* target)
{
    // we need store cast item guids for self casted spells
    // expected that not exist permanent auras from stackable auras from different items
    std::map<uint32, ObjectGuid> affectedSelf;

    for (Unit::SpellAuraHolderMap::const_iterator itr = target->GetSpellAuraHolderMap().begin(); itr != target->GetSpellAuraHolderMap().end(); ++itr)
    {
        // permanent passive
        // passive spells can be affected only by own or owner spell mods)
        if (itr->second->IsPassive() && itr->second->IsPermanent() &&
                // non deleted and not same aura (any with same spell id)
                !itr->second->IsDeleted() && itr->second->GetId() != GetId() &&
                // and affected by aura
                itr->second->GetCasterGuid() == target->GetObjectGuid() &&
                // and affected by spellmod
                IsAffectedOnSpell(itr->second->GetSpellProto()))
            affectedSelf[itr->second->GetId()] = itr->second->GetCastItemGuid();
    }

    if (!affectedSelf.empty())
    {
        Player* pTarget = target->GetTypeId() == TYPEID_PLAYER ? (Player*)target : nullptr;

        for (auto const& map_itr : affectedSelf)
        {
            Item* item = pTarget && map_itr.second ? pTarget->GetItemByGuid(map_itr.second) : nullptr;
            target->RemoveAurasDueToSpell(map_itr.first);
            target->CastSpell(target, map_itr.first, true, item);
        }
    }
}

struct ReapplyAffectedPassiveAurasHelper
{
    explicit ReapplyAffectedPassiveAurasHelper(Aura* _aura) : aura(_aura) {}
    void operator()(Unit* unit) const
    {
        aura->ReapplyAffectedPassiveAuras(unit);
    }
    Aura* aura;
};

void Aura::ReapplyAffectedPassiveAuras()
{
    // not reapply spell mods with charges (use original value because processed and at remove)
    if (GetSpellProto()->procCharges)
        return;

    // not reapply some spell mods ops (mostly speedup case)
    switch (m_modifier.m_miscvalue)
    {
        case SPELLMOD_DURATION:
        case SPELLMOD_CHARGES:
        case SPELLMOD_NOT_LOSE_CASTING_TIME:
        case SPELLMOD_CASTING_TIME:
        case SPELLMOD_COOLDOWN:
        case SPELLMOD_COST:
        case SPELLMOD_ACTIVATION_TIME:
        case SPELLMOD_GLOBAL_COOLDOWN:
        case SPELLMOD_SPEED:
        case SPELLMOD_HASTE:
        case SPELLMOD_ATTACK_POWER:
            return;
    }

    // reapply talents to own passive persistent auras
    ReapplyAffectedPassiveAuras(GetTarget());

    // re-apply talents/passives/area auras applied to pet/totems (it affected by player spellmods)
    GetTarget()->CallForAllControlledUnits(ReapplyAffectedPassiveAurasHelper(this), CONTROLLED_PET | CONTROLLED_TOTEMS);
}

/*********************************************************/
/***               BASIC AURA FUNCTION                 ***/
/*********************************************************/
void Aura::HandleAddModifier(bool apply, bool Real)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER || !Real)
        return;

    if (m_modifier.m_miscvalue >= MAX_SPELLMOD)
        return;

    if (apply)
    {
        m_spellmod = new SpellModifier(
            SpellModOp(m_modifier.m_miscvalue),
            SpellModType(m_modifier.m_auraname),            // SpellModType value == spell aura types
            m_modifier.m_amount,
            this,
            // prevent expire spell mods with (charges > 0 && m_stackAmount > 1)
            // all this spell expected expire not at use but at spell proc event check
            GetSpellProto()->StackAmount > 1 ? 0 : GetHolder()->GetAuraCharges());
    }

    ASSERT(m_spellmod);
    ((Player*)GetTarget())->AddSpellMod(m_spellmod, apply);
    if (!apply)
        m_spellmod = nullptr; // Deleted in Player::AddSpellMod.

    ReapplyAffectedPassiveAuras();
}

void Aura::TriggerSpell()
{
    ObjectGuid casterGUID = GetSpellProto()->HasAttribute(SPELL_ATTR_WEARER_CASTS_PROC_TRIGGER) ? GetTarget()->GetObjectGuid() : GetCasterGuid();
    Unit* triggerTarget = GetTriggerTarget();

    if (!casterGUID || !triggerTarget)
        return;

    SpellEntry const* triggeredSpellInfo = sSpellMgr.GetSpellEntry(GetSpellProto()->EffectTriggerSpell[m_effIndex]);
    SpellEntry const* auraSpellInfo = GetSpellProto();
    Unit* target = GetTarget();

    // not in banished state
    if (triggerTarget->HasUnitState(UNIT_STATE_ISOLATED))
        return;

    Unit* triggerCaster = triggerTarget;
    WorldObject* triggerTargetObject = nullptr;

    // for channeled spell cast applied from aura owner to channel target (persistent aura affects already applied to true target)
    // some periodic casts applied to targets, so need select proper caster (ex. 15790)
    if (IsChanneled() && GetSpellProto()->Effect[GetEffIndex()] != SPELL_EFFECT_PERSISTENT_AREA_AURA)
    {
        // interesting 2 cases: periodic aura at caster of channeled spell
        if (target->GetObjectGuid() == casterGUID)
        {
            triggerCaster = target;

            if (WorldObject* channelTarget = target->GetMap()->GetWorldObject(target->GetChannelObjectGuid()))
            {
                if (channelTarget->IsType(TYPEMASK_UNIT))
                    triggerTarget = (Unit*)channelTarget;
                else
                    triggerTargetObject = channelTarget;
            }
        }
        // or periodic aura at caster channel target
        else if (Unit* caster = GetCaster())
        {
            if (target->GetObjectGuid() == caster->GetChannelObjectGuid())
            {
                triggerCaster = caster;
                triggerTarget = target;
            }
        }

        // If spell is supposed to trigger another only at end of channel,
        // clear channel instantly before casting to fix cast animations.
        // This fixes the casting animation of Spirit Heal in battlegrounds.
        if (m_modifier.periodictime == GetAuraMaxDuration() &&
            triggerCaster->GetUInt32Value(UNIT_CHANNEL_SPELL) == GetId())
        {
            triggerCaster->CancelSpellChannelingAnimationInstantly();
        }
    }

    if (GetAuraScript())
        GetAuraScript()->OnPeriodicTrigger(this, triggerCaster, triggerTarget, triggerTargetObject, triggeredSpellInfo);

    // All ok cast by default case
    if (triggeredSpellInfo)
    {
        // Fixes Phasing Stealth (6718) triggering in combat.
        if (triggeredSpellInfo->HasAttribute(SPELL_ATTR_NOT_IN_COMBAT_ONLY_PEACEFUL) && triggerCaster->IsInCombat())
            return;

        Item* pItem = nullptr;
        if (auraSpellInfo->HasAttribute(SPELL_ATTR_EX2_RETAIN_ITEM_CAST) && !GetCastItemGuid().IsEmpty())
        {
            if (Player* pPlayer = ToPlayer(GetCaster()))
                pItem = pPlayer->GetItemByGuid(GetCastItemGuid());
        }

        if (triggerTargetObject)
            triggerCaster->CastSpell(triggerTargetObject->GetPositionX(), triggerTargetObject->GetPositionY(), triggerTargetObject->GetPositionZ(),
                                     triggeredSpellInfo, true, pItem, this, casterGUID);
        else
            triggerCaster->CastSpell(triggerTarget, triggeredSpellInfo, true, pItem, this, casterGUID);
    }
    else if (!GetAuraScript()) // if scripter scripted spell, it is handled somehow
    {
        if (Unit* caster = GetCaster())
        {
            if (triggerTarget->GetTypeId() != TYPEID_UNIT || !sScriptMgr.OnEffectDummy(caster, GetId(), GetEffIndex(), (Creature*)triggerTarget))
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Aura::TriggerSpell: Spell %u have 0 in EffectTriggered[%d], not handled custom case?", GetId(), GetEffIndex());
        }
    }
}

// send food spell visual on periodic worldobject heartbeat for unit
void Aura::HandlePeriodicFoodSpellVisualKit(bool apply)
{
    SpellEntry const* m_spellProto = GetSpellProto();

    if (m_spellProto->SpellFamilyName != SPELLFAMILY_GENERIC)
        return;

    if (!m_spellProto->HasAuraInterruptFlag(AURA_INTERRUPT_STANDING_CANCELS))
        return;

    // animation does not automatically play on apply aura
    if (apply)
    {
        GetTarget()->HandleEmoteCommand(EMOTE_ONESHOT_EAT);
        return;
    }

    bool food = false;
    bool drink = false;

    for (uint32 i : m_spellProto->EffectApplyAuraName)
    {
        switch (i)
        {
        case SPELL_AURA_MOD_REGEN:
        case SPELL_AURA_OBS_MOD_HEALTH:
            food = true;
            break;
        case SPELL_AURA_MOD_POWER_REGEN:
        case SPELL_AURA_OBS_MOD_MANA:
            drink = true;
            break;
        default:
            break;
        }
    }

    if (food)
        GetTarget()->SendPlaySpellVisualKit(SPELL_VISUAL_KIT_FOOD);
    
    if (drink)
        GetTarget()->SendPlaySpellVisualKit(SPELL_VISUAL_KIT_DRINK);
}

/*********************************************************/
/***                  AURA EFFECTS                     ***/
/*********************************************************/

void Aura::HandleAuraDummy(bool apply, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (GetAuraScript() && GetAuraScript()->OnDummyApply(this, apply))
        return;

    // a quest taming channel on a living target ends here
    if (!apply && GetSpellProto()->HasAttribute(SPELL_ATTR_EX2_SPECIAL_TAMING_FLAG) && target->IsAlive())
        return;

    // pet auras
    if (PetAura const* petSpell = sSpellMgr.GetPetAura(GetId()))
    {
        if (apply)
            target->AddPetAura(petSpell);
        else
            target->RemovePetAura(petSpell);
        return;
    }

    if (target->GetTypeId() == TYPEID_PLAYER)
    {
        SpellAreaForAreaMapBounds saBounds = sSpellMgr.GetSpellAreaForAuraMapBounds(GetId());
        if (saBounds.first != saBounds.second)
        {
            uint32 zone, area;
            target->GetZoneAndAreaId(zone, area);

            std::set<uint32> spellsToCast;
            std::set<uint32> spellsToRemove;

            for (SpellAreaForAreaMap::const_iterator itr = saBounds.first; itr != saBounds.second; ++itr)
            {
                // some auras remove at aura remove
                if (!itr->second->IsFitToRequirements((Player*)target, zone, area))
                {
                    spellsToRemove.insert(itr->second->spellId);
                }
                // some auras applied at aura apply
                else if (itr->second->autocast)
                {
                    if (!target->HasAura(itr->second->spellId, EFFECT_INDEX_0))
                        spellsToCast.insert(itr->second->spellId);
                }
            }

            for (auto i : spellsToRemove)
                if (spellsToCast.find(i) == spellsToCast.end())
                    target->RemoveAurasDueToSpell(i);

            for (auto i : spellsToCast)
                target->CastSpell(target, i, true);
        }
    }

    // script has to "handle with care", only use where data are not ok to use in the above code.
    if (target->GetTypeId() == TYPEID_UNIT)
        sScriptMgr.OnAuraDummy(this, apply);
}

void Aura::HandleAuraMounted(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
    {
        CreatureInfo const* ci = sObjectMgr.GetCreatureTemplate(m_modifier.m_miscvalue);
        if (!ci)
        {
            sLog.Out(LOG_DBERROR, LOG_LVL_MINIMAL, "AuraMounted: `creature_template`='%u' not found in database (only need its display_id)", m_modifier.m_miscvalue);
            return;
        }
        uint32 displayId  = Creature::ChooseDisplayId(ci);
        CreatureDisplayInfoAddon const* minfo = sObjectMgr.GetCreatureDisplayInfoRandomGender(displayId);
        if (minfo)
            displayId = minfo->display_id;

        target->Mount(displayId, GetId());
    }
    else
        target->Unmount(true);
}

void Aura::HandleAuraWaterWalk(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    GetTarget()->SetWaterWalking(apply);
}

void Aura::HandleAuraFeatherFall(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    GetTarget()->SetFeatherFall(apply);
}

void Aura::HandleAuraHover(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    GetTarget()->SetHover(apply);
}

void Aura::HandleWaterBreathing(bool apply, bool /*Real*/)
{
    if (Player* target = GetTarget()->ToPlayer())
        target->SetWaterBreathingIntervalMultiplier(((apply || target->HasAuraType(SPELL_AURA_WATER_BREATHING)) ? 0.0f : target->GetTotalAuraMultiplier(SPELL_AURA_MOD_WATER_BREATHING)));
}

void Aura::HandleModWaterBreathing(bool /*apply*/, bool /*Real*/)
{
    if (Player* target = GetTarget()->ToPlayer())
        target->SetWaterBreathingIntervalMultiplier(target->GetTotalAuraMultiplier(SPELL_AURA_MOD_WATER_BREATHING));
}

std::pair<unsigned int, float> GetShapeshiftDisplayInfo(ShapeshiftForm form, Unit* target){
    unsigned int display_id = 0;
    float mod = 1;

    // shapeshift_display: the row of the unit's native model, else the form's row for every model
    uint32 modelId = 0;
    if (CreatureDisplayInfoEntry const* pDisplayInfo = sCreatureDisplayInfoStore.LookupEntry(target->GetNativeDisplayId()))
        modelId = pDisplayInfo->ModelId;

    auto const& displays = sObjectMgr.GetWorldRules().shapeshiftDisplays;
    auto row = displays.find({ uint32(form), modelId });
    if (row == displays.end())
        row = displays.find({ uint32(form), 0 });
    if (row != displays.end())
    {
        ShapeshiftDisplay const& display = row->second;
        if (target->IsPlayer() || display.displayCreature < 0)
        {
            Team const team = Player::TeamForRace(target->GetRace());
            display_id = team == ALLIANCE ? display.displayAlliance : display.displayHorde;
        }
        else
            display_id = display.displayCreature;
        mod = display.scale;
    }

    if (target->IsPlayer() && McmHookWanted(MCM_HOOK_SHAPESHIFT_DISPLAY))
    {
        McmHookShapeshiftDisplay hook;
        McmHookInit(hook, MCM_HOOK_SHAPESHIFT_DISPLAY);
        hook.unit = target;
        hook.form = form;
        hook.display_id = display_id;
        McmFireHook(hook);
        display_id = hook.display_id;
    }
    return {display_id,mod};
}

// Tell the aura scripts of the unit that its shapeshift form changed (Tortoise SpellAuras.cpp:2246-2265).
static void NotifyAuraScriptsAfterShapeshift(Unit* target, ShapeshiftForm oldForm, ShapeshiftForm newForm)
{
    std::vector<SpellAuraHolder*> holders;
    holders.reserve(target->GetSpellAuraHolderMap().size());

    for (auto const& itr : target->GetSpellAuraHolderMap())
        if (!itr.second->IsDeleted() && itr.second->GetAuraScript())
            holders.push_back(itr.second);

    for (SpellAuraHolder* holder : holders)
    {
        if (holder->IsDeleted())
            continue;

        holder->SetInUse(true);
        if (Aura* aura = holder->GetAuraByEffectIndex(EFFECT_INDEX_0))
            holder->GetAuraScript()->OnAfterShapeshift(aura, oldForm, newForm);
        holder->SetInUse(false);
    }
}

// Tell the aura scripts of the unit that its cast speed changed.
static void NotifyAuraScriptsCastSpeedChanged(Unit* target)
{
    std::vector<SpellAuraHolder*> holders;
    holders.reserve(target->GetSpellAuraHolderMap().size());

    for (auto const& itr : target->GetSpellAuraHolderMap())
        if (!itr.second->IsDeleted() && itr.second->GetAuraScript())
            holders.push_back(itr.second);

    for (SpellAuraHolder* holder : holders)
    {
        if (holder->IsDeleted())
            continue;

        holder->SetInUse(true);
        if (Aura* aura = holder->GetAuraByEffectIndex(EFFECT_INDEX_0))
            holder->GetAuraScript()->OnCastSpeedChanged(aura);
        holder->SetInUse(false);
    }
}

// Tell the aura scripts of the charmer and of the charmed unit that a charm started or ended.
static void NotifyAuraScriptsCharmStateChanged(Unit* caster, Unit* target, bool apply)
{
    std::vector<SpellAuraHolder*> holders;
    if (caster)
        for (auto const& itr : caster->GetSpellAuraHolderMap())
            if (!itr.second->IsDeleted() && itr.second->GetAuraScript())
                holders.push_back(itr.second);

    if (target && target != caster)
        for (auto const& itr : target->GetSpellAuraHolderMap())
            if (!itr.second->IsDeleted() && itr.second->GetAuraScript())
                holders.push_back(itr.second);

    for (SpellAuraHolder* holder : holders)
    {
        if (holder->IsDeleted())
            continue;

        holder->SetInUse(true);
        if (Aura* aura = holder->GetAuraByEffectIndex(EFFECT_INDEX_0))
            holder->GetAuraScript()->OnCharmStateChanged(aura, caster, target, apply);
        holder->SetInUse(false);
    }
}

// returns the rage a stance keeps, as a module sets it
static uint32 FireShapeshiftHook(uint32 id, Unit* unit, Aura* aura, uint32 form, bool apply, uint32 oldPower)
{
    if (!McmHookWanted(id))
        return 0;

    McmHookShapeshiftAura hook;
    McmHookInit(hook, id);
    hook.unit = unit;
    hook.aura = aura;
    hook.form = form;
    hook.apply = apply ? 1 : 0;
    hook.oldPower = oldPower;
    McmFireHook(hook);
    return hook.keptRage;
}

void Aura::HandleAuraModShapeshift(bool apply, bool Real)
{
    if (!Real)
        return;
    ShapeshiftForm form = ShapeshiftForm(m_modifier.m_miscvalue);

    Unit* target = GetTarget();

    SpellShapeshiftFormEntry const* ssEntry = sSpellShapeshiftFormStore.LookupEntry(form);
    if (!ssEntry)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Unknown shapeshift form %u in spell %u", form, GetId());
        return;
    }

    // a scripted form aura may leave through its own spell in place of the regular exit
    if (!apply && GetAuraScript())
    {
        if (uint32 const exitSpell = GetAuraScript()->GetShapeshiftExitSpell(this, form))
        {
            HandleShapeshiftBoosts(apply);
            target->CastSpell(target, exitSpell, true);
            return;
        }
    }

    FireShapeshiftHook(MCM_HOOK_SHAPESHIFT_CHANGE, target, this, form, apply, 0);

    std::pair<uint32, float> info = GetShapeshiftDisplayInfo(form, target);
    uint32 display_id = info.first;
    if (display_id > 0 && !target->GetTransForm())
    {
        if (apply)
        {
            target->SetTransformScale(info.second);
            target->SetDisplayId(display_id);
        }
        else
        {
            target->ResetTransformScale();
            target->SetDisplayId(target->GetNativeDisplayId());
        }
    }

    if (apply)
    {
        Powers PowerType = POWER_MANA;
        switch (form)
        {
            case FORM_CAT:
                PowerType = POWER_ENERGY;
                break;
            case FORM_BEAR:
            case FORM_DIREBEAR:
                PowerType = POWER_RAGE;
                break;
                /*case FORM_TRAVEL:
                case FORM_AQUA:
                case FORM_GHOUL:
                case FORM_CREATUREBEAR:
                case FORM_GHOSTWOLF:
                case FORM_MOONKIN:
                case FORM_AMBIENT:
                case FORM_SHADOW:
                case FORM_STEALTH:
                case FORM_TREE:
                case FORM_SPIRITOFREDEMPTION:
                break;*/
            case FORM_BATTLESTANCE:
            case FORM_BERSERKERSTANCE:
            case FORM_DEFENSIVESTANCE:
                PowerType = POWER_RAGE;
                break;
            default:
                break;
        }

        // remove other shapeshift before applying a new one
        target->RemoveSpellsCausingAura(SPELL_AURA_MOD_SHAPESHIFT, GetHolder());

        if (!(ssEntry->flags1 & SHAPESHIFT_FLAG_STANCE))
        {
            target->RemoveSpellsCausingAura(SPELL_AURA_WATER_WALK, GetHolder());
            target->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_SHAPESHIFTING_CANCELS, GetId());
        }

        if (PowerType != POWER_MANA)
        {
            // reset power to default values only at power change
            uint32 powaa = target->GetPower(PowerType);
            if (target->GetPowerType() != PowerType)
                target->SetPowerType(PowerType);

            // a changed form starts with no energy; a bear keeps the rage it had
            if (form == FORM_CAT)
            {
#if SUPPORTED_CLIENT_BUILD != CLIENT_BUILD_1_11_2
                target->SetPower(POWER_ENERGY, 0);
#endif
            }
            else if (form == FORM_BEAR || form == FORM_DIREBEAR)
                target->SetPower(POWER_RAGE, powaa);

            uint32 const keptRage = FireShapeshiftHook(MCM_HOOK_SHAPESHIFT_POWER, target, this, form, apply, powaa);
            if (form == FORM_BATTLESTANCE || form == FORM_DEFENSIVESTANCE || form == FORM_BERSERKERSTANCE)
                if (target->GetPower(POWER_RAGE) > keptRage)
                    target->SetPower(POWER_RAGE, keptRage);
        }

        ShapeshiftForm const oldForm = target->GetShapeshiftForm();
        target->SetShapeshiftForm(form);
        target->ModifyAuraState(AURA_STATE_SHAPESHIFTED, true);
        NotifyAuraScriptsAfterShapeshift(target, oldForm, form);
    }
    else
    {
        if (target->GetClass() == CLASS_DRUID)
        {
            target->SetPowerType(POWER_MANA);
            target->SetPower(POWER_RAGE, 0);
        }

        ShapeshiftForm const oldForm = target->GetShapeshiftForm();
        target->SetShapeshiftForm(FORM_NONE);
        target->ModifyAuraState(AURA_STATE_SHAPESHIFTED, false);
        NotifyAuraScriptsAfterShapeshift(target, oldForm, FORM_NONE);
    }

    // adding/removing linked auras
    // add/remove the shapeshift aura's boosts
    HandleShapeshiftBoosts(apply);
    target->UpdateModelData();

    if (target->IsPlayer())
        ((Player*)target)->InitDataForForm();
    else
    {
        target->UpdateSpeed(MOVE_WALK, false);
        target->UpdateSpeed(MOVE_RUN, false);
    }
}

void Aura::HandleAuraTransform(bool apply, bool Real)
{
    Unit* target = GetTarget();
    if (apply)
    {
        float mod_x = 1;
        uint32 display_id = 0;

        // update active transform spell only not set or not overwriting negative by positive case
        if (!target->GetTransForm() || !IsPositiveSpell(GetId()) || IsPositiveSpell(target->GetTransForm()))
        {
            if (GetAuraScript() && GetAuraScript()->OnTransformDisplay(this, display_id, mod_x))
            {
                // the script chose the display
            }
            else if (m_modifier.m_miscvalue == 0)         // special case (spell specific functionality)
            {
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Aura::HandleAuraTransform, spell %u does not have creature entry defined, need custom defined display id.", GetId());
            }
            else
            {
                CreatureInfo const* ci = sObjectMgr.GetCreatureTemplate(m_modifier.m_miscvalue);
                if (!ci)
                {
                    display_id = UNIT_DISPLAY_ID_BOX;
                    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Aura::HandleAuraTransform - Unknown creature id (%d) (only need its display_id) for spell %d.", m_modifier.m_miscvalue, GetId());
                }
                else
                    display_id = Creature::ChooseDisplayId(ci);   // Will use the default display id here

                // creature case, need to update equipment
                if (ci && target->IsCreature())
                {
                    ((Creature*)target)->LoadEquipment(ci->equipment_id, true);
                    mod_x = Creature::GetTemplateScale(ci);
                }
            }

            if (display_id)
            {
                target->SetDisplayId(display_id);
                target->SetTransformScale(mod_x);
            }
            target->SetTransForm(GetId());
        }
    }
    else
    {
        //reset cosmetics only if it's the current transform
        if (target->GetTransForm() == GetId())
        {
            target->SetTransForm(0);
            target->SetDisplayId(target->GetNativeDisplayId());
            target->ResetTransformScale();
            target->UpdateModelData();

            // apply default equipment for creature case
            if (target->GetTypeId() == TYPEID_UNIT)
                ((Creature*)target)->LoadEquipment(((Creature*)target)->GetCreatureInfo()->equipment_id, true);


            // re-apply some from still active with preference negative cases
            Unit::AuraList const& otherTransforms = target->GetAurasByType(SPELL_AURA_TRANSFORM);
            if (!otherTransforms.empty())
            {
                // look for other transform auras
                Aura* handledAura = *otherTransforms.rbegin();
                for (Unit::AuraList::const_reverse_iterator i = otherTransforms.rbegin(); i != otherTransforms.rend(); ++i)
                {
                    // negative auras are preferred
                    if (!(*i)->GetSpellProto()->IsPositiveSpell())
                    {
                        handledAura = *i;
                        break;
                    }
                }
                handledAura->HandleAuraTransform(true,false);
            }
            else //reapply shapeshifting, there should be only one.
            {
                std::pair<unsigned int, float> info = GetShapeshiftDisplayInfo(target->GetShapeshiftForm(), target);
                if (info.first)
                {
                    target->SetDisplayId(info.first);
                    target->SetTransformScale(info.second);
                }
            }
        }
    }

    if (target->IsCreature())
    {
        target->UpdateSpeed(MOVE_WALK, false);
        target->UpdateSpeed(MOVE_RUN, false);
    }
}

void Aura::HandleForceReaction(bool apply, bool Real)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    if (!Real)
        return;

    Player* player = (Player*)GetTarget();

    uint32 faction_id = m_modifier.m_miscvalue;
    ReputationRank faction_rank = ReputationRank(uint32(m_modifier.m_amount));

    player->GetReputationMgr().ApplyForceReaction(faction_id, faction_rank, apply);
    player->GetReputationMgr().SendForceReactions();

    // stop fighting if at apply forced rank friendly or at remove real rank friendly
    if ((apply && faction_rank >= REP_FRIENDLY) || (!apply && player->GetReputationRank(faction_id) >= REP_FRIENDLY))
        player->StopAttackFaction(faction_id);

}

void Aura::HandleAuraModSkill(bool apply, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    uint16 const skillId = uint16(GetSpellProto()->EffectMiscValue[m_effIndex]);

    // Can't modify an unknown skill
    if (!GetTarget()->ToPlayer()->HasSkill(skillId))
    {
        // Revert m_applied assigned in Aura::ApplyModidier
        m_applied = !apply;
        return;
    }

    Player* target = static_cast<Player*>(GetTarget());
    Modifier const* mod = GetModifier();
    int16 const amount = int16(mod->m_amount);
    bool const permanent = (mod->m_auraname == SPELL_AURA_MOD_SKILL_TALENT);

    if (target->ModifySkillBonus(skillId, (apply ? amount : -amount), permanent))
    {
        if (skillId == SKILL_DEFENSE)
            target->UpdateDefenseBonusesMod();
    }
}
void Aura::HandleChannelDeathItem(bool apply, bool Real)
{
    if (Real && !apply)
    {
        if (m_removeMode != AURA_REMOVE_BY_DEATH)
            return;
        // Item amount
        if (m_modifier.m_amount <= 0)
            return;

        SpellEntry const* spellInfo = GetSpellProto();
        if (spellInfo->EffectItemType[m_effIndex] == 0)
            return;

        Unit* victim = GetTarget();
        Unit* caster = GetCaster();
        if (!caster || caster->GetTypeId() != TYPEID_PLAYER)
            return;
        if (FireAuraFormula(MCM_HOOK_CHANNEL_DEATH_ITEM, this, caster, victim, 0.0f) != 0.0f)
            return;

        //Adding items
        uint32 noSpaceForCount = 0;
        uint32 count = m_modifier.m_amount;

        ItemPosCountVec dest;
        InventoryResult msg = ((Player*)caster)->CanStoreNewItem(NULL_BAG, NULL_SLOT, dest, spellInfo->EffectItemType[m_effIndex], count, &noSpaceForCount);
        if (msg != EQUIP_ERR_OK)
        {
            count -= noSpaceForCount;
            ((Player*)caster)->SendEquipError(msg, nullptr, nullptr, 0, spellInfo->EffectItemType[m_effIndex]);
            if (count == 0)
                return;
        }

        Item* newitem = ((Player*)caster)->StoreNewItem(dest, spellInfo->EffectItemType[m_effIndex], true);
        ((Player*)caster)->SendNewItem(newitem, count, true, true);
    }
}

void Aura::HandleBindSight(bool apply, bool /*Real*/)
{
    Player* caster = ToPlayer(GetCaster());
    if (!caster)
        return;

    Camera& camera = caster->GetCamera();
    if (apply)
        camera.SetView(GetTarget());
    else
        camera.ResetView();
}

void Aura::HandleFarSight(bool apply, bool /*Real*/)
{
    Unit* caster = GetCaster();
    if (!caster || caster->GetTypeId() != TYPEID_PLAYER)
        return;

    if (apply)
        caster->ToPlayer()->SetLongSight(this);
    else
        caster->ToPlayer()->SetLongSight();
}

void Aura::HandleAuraTrackCreatures(bool apply, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    if (apply)
        GetTarget()->RemoveNoStackAurasDueToAuraHolder(GetHolder());

    if (apply)
        GetTarget()->SetFlag(PLAYER_TRACK_CREATURES, uint32(1) << (m_modifier.m_miscvalue - 1));
    else
        GetTarget()->RemoveFlag(PLAYER_TRACK_CREATURES, uint32(1) << (m_modifier.m_miscvalue - 1));
}

void Aura::HandleAuraTrackResources(bool apply, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    if (apply)
        GetTarget()->RemoveNoStackAurasDueToAuraHolder(GetHolder());

    if (apply)
        GetTarget()->SetFlag(PLAYER_TRACK_RESOURCES, uint32(1) << (m_modifier.m_miscvalue - 1));
    else
        GetTarget()->RemoveFlag(PLAYER_TRACK_RESOURCES, uint32(1) << (m_modifier.m_miscvalue - 1));
}

void Aura::HandleAuraTrackStealthed(bool apply, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    if (apply)
        GetTarget()->RemoveNoStackAurasDueToAuraHolder(GetHolder());

    GetTarget()->ApplyModByteFlag(PLAYER_FIELD_BYTES, PLAYER_FIELD_BYTES_OFFSET_FLAGS, PLAYER_FIELD_BYTE_TRACK_STEALTHED, apply);
}

void Aura::HandleAuraModScale(bool apply, bool /*Real*/)
{
    GetTarget()->ApplyPercentModFloatValue(OBJECT_FIELD_SCALE_X, m_modifier.m_amount, apply);
    GetTarget()->UpdateModelData();
}

static void RemoveAurasRemovedByControl(Unit* unit)
{
    std::vector<uint32> spellIds;
    for (auto const& itr : unit->GetSpellAuraHolderMap())
        if (itr.second->GetSpellProto()->Custom & SPELL_CUSTOM_REMOVED_BY_CONTROL)
            spellIds.push_back(itr.first);

    for (uint32 spellId : spellIds)
        unit->RemoveAurasDueToSpell(spellId);
}

void Aura::HandleModPossess(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit* pTarget = GetTarget();
    Unit* pCaster = GetCaster();
    if (!pCaster || !pTarget)
        return;

#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_9_4
    // Fix issue with control on old clients if player is afflicted by mind control,
    // while he himself is possessing another unit. Client needs to first be told
    // he no longer controls the other unit, have time to respond with set active mover,
    // and only then to be told he is mind controlled in order to have control disabled.
    if (pTarget->GetCharmGuid())
    {
        pTarget->CombatStop(true);
        AuraRemoveMode removeMode = m_removeMode;
        SpellEntry const* pSpellProto = GetSpellProto();
        pTarget->m_Events.AddLambdaEventAtOffset([pTarget, pCaster, apply, removeMode, pSpellProto]
        {
            pCaster->ModPossess(pTarget, apply, removeMode, pSpellProto);
        }, 500);
    }
    else
#endif
    {
        pCaster->ModPossess(pTarget, apply, m_removeMode, GetSpellProto());
    }

    // the possessed creature hates its possessor by its own health
    pTarget->AddThreat(pCaster, float(pTarget->GetHealth()), false, GetSpellProto()->GetSpellSchoolMask());

    if (apply)
    {
        if (Player* pPlayerCaster = pCaster->ToPlayer())
        {
            UpdateData newData;
            pTarget->BuildValuesUpdateBlockForPlayerWithFlags(newData, pPlayerCaster, UF_FLAG_OWNER_ONLY);
            if (newData.HasData())
                newData.Send(pPlayerCaster->GetSession());
        }
    }
}

void Unit::ModPossess(Unit* pTarget, bool apply, AuraRemoveMode removeMode, SpellEntry const* pSpellProto)
{
    // Cannot possess yourself.
    if (pTarget == this)
        return;

    // Only a player can possess units, mobs can charm.
    Player* pCaster = ToPlayer();
    if (!pCaster)
        return;

    if (apply)
    {
        // Remove the auras of spells with a possessed summon.
        RemoveAurasRemovedByControl(pTarget);

        FactionTemplateEntry const* origFactionTemplate = pTarget->GetFactionTemplateEntry();

        pTarget->AddUnitState(UNIT_STATE_POSSESSED);
        pTarget->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_POSSESSED);
        pTarget->SetCharmerGuid(pCaster->GetObjectGuid());
        pTarget->SetPossessorGuid(pCaster->GetObjectGuid());
        pTarget->SetFactionTemplateId(pCaster->GetFactionTemplateId());

        // Target should became visible at SetView call (if not visible before),
        // otherwise client will ignore packets from the target (SetClientControl for example).
        pCaster->GetCamera().SetView(pTarget);

        pCaster->SetCharm(pTarget);
        pCaster->SetMover(pTarget);

        pTarget->CombatStop(true);
        pTarget->DeleteThreatList();
        pTarget->GetHostileRefManager().deleteReferences();

        if (CharmInfo *charmInfo = pTarget->InitCharmInfo(pTarget))
        {
            charmInfo->InitPossessCreateSpells();
            charmInfo->SetReactState(REACT_PASSIVE);
            charmInfo->SetCommandState(COMMAND_STAY);
            charmInfo->SetOriginalFactionTemplate(origFactionTemplate);
        }

        pCaster->PossessSpellInitialize();

        if (Creature* pCreature = pTarget->ToCreature())
        {
            if (!pCreature->HasUnitState(UNIT_STATE_CAN_NOT_REACT))
                if (pCreature->AI()->SwitchAiAtControl())
                    pCreature->AIM_Initialize();
        }
        else if (Player* pPlayer = pTarget->ToPlayer())
        {
            if (ObjectGuid lootGuid = pPlayer->GetLootGuid())
                pPlayer->GetSession()->DoLootRelease(lootGuid);
        }

        // Mobs should attack the target being mind controlled.
        // So we call 'MoveInLineOfSight' for nearby mobs.
        pTarget->ScheduleAINotify(0);

        pTarget->UpdateControl();
        if (pTarget->HasUnitState(UNIT_STATE_STUNNED | UNIT_STATE_PENDING_STUNNED | UNIT_STATE_ROOT | UNIT_STATE_PENDING_ROOT))
            pTarget->SetRooted(true);
        pTarget->StopMoving();
        pTarget->SetWalk(pCaster->IsWalking());
    }
    else
    {
        // Clear threat generated when MC ends.
        pTarget->RemoveAttackersThreat(pCaster);

        pCaster->SetMover(nullptr);
        pCaster->SetCharm(nullptr);
        pCaster->UpdateControl();
        pCaster->SetClientControl(pTarget, false);

        // There is a possibility that target became invisible for client at ResetView call.
        // It must be called after movement control unapplying, not before! The reason is same as at aura applying.
        pCaster->GetCamera().ResetView();
        pCaster->RemovePetActionBar();

        // On delete only do caster related effects.
        if (removeMode == AURA_REMOVE_BY_DELETE)
            return;

        pTarget->ClearUnitState(UNIT_STATE_POSSESSED);
        pTarget->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_POSSESSED);
        pTarget->SetCharmerGuid(ObjectGuid());
        pTarget->SetPossessorGuid(ObjectGuid());

        if (Player* pPlayerTarget = pTarget->ToPlayer())
        {
            pPlayerTarget->RemoveTemporaryAI();
            pPlayerTarget->RelocateToLastClientPosition(); // Movement extrapolation - prevent undermap.
        }

        pTarget->RestoreFaction();
        pTarget->CombatStop(true);
        pTarget->UpdateControl();
        pTarget->SetWalk(false);
        pTarget->StopMoving();

        if (!pTarget->IsPet())
            pTarget->ClearCharmInfo();

        if (Creature* pCreature = pTarget->ToCreature())
        {
            bool canAttack; // never attack if we needed to switch AI but couldn't
            if (pCreature->AI() && pCreature->AI()->SwitchAiAtControl())
                canAttack = pCreature->AIM_Initialize();
            else
                canAttack = true;

            if (canAttack && removeMode != AURA_REMOVE_BY_DEATH &&
                pCaster->IsValidAttackTarget(pCreature))
            {
                pCreature->AttackedBy(pCaster);
                pCreature->AddThreat(pCaster, pTarget->GetMaxHealth(), false, pSpellProto ? pSpellProto->GetSpellSchoolMask() : SPELL_SCHOOL_MASK_NONE, pSpellProto);
            }

            // remove pvp flag on charm end if creature is not pvp flagged by default
            if (pCreature->IsPvP() && !pCreature->HasStaticFlag(CREATURE_STATIC_FLAG_PVP_ENABLING))
                pCreature->SetPvP(false);
        }

        if (McmHookWanted(MCM_HOOK_POSSESS_ENDED))
        {
            McmHookPossessEnded hook;
            McmHookInit(hook, MCM_HOOK_POSSESS_ENDED);
            hook.unit = pTarget;
            hook.caster = pCaster;
            McmFireHook(hook);
        }

        if (pTarget->IsPlayer() && pTarget->IsRooted())
            MovementPacketSender::AddMovementFlagChangeToController(pTarget, MOVEFLAG_ROOT, true);
    }

#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_8_4
    pTarget->SendCreateUpdateToPlayer(pCaster);
#endif
}

void Aura::HandleModPossessPet(bool apply, bool Real)
{
    if (!Real)
        return;

    Player* pCaster = ToPlayer(GetCaster());
    if (!pCaster)
        return;

    Unit* pTarget = GetTarget();
    if (!pTarget->IsPet())
        return;

    Pet* pPet = (Pet*)pTarget;
    pCaster->ModPossessPet(pPet, apply, m_removeMode);
}

void Player::ModPossessPet(Pet* pPet, bool apply, AuraRemoveMode m_removeMode)
{
    Player* pCaster = this;
    Camera& camera = pCaster->GetCamera();

    if (apply)
    {
        pPet->AddUnitState(UNIT_STATE_POSSESSED);

        // Target should became visible at SetView call(if not visible before),
        // otherwise client will ignore packets from the target(SetClientControl for example).
        camera.SetView(pPet);

        pCaster->SetCharm(pPet);
        pCaster->SetMover(pPet);

        pPet->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_POSSESSED);
        pPet->SetCharmerGuid(pCaster->GetObjectGuid());
        pPet->SetPossessorGuid(pCaster->GetObjectGuid());

        pPet->StopMoving();
        pPet->GetMotionMaster()->Clear(false);
        pPet->GetMotionMaster()->MoveIdle();
        pPet->UpdateControl();
        pPet->SetWalk(pCaster->IsWalking());

        if (CharmInfo* charmInfo = pPet->GetCharmInfo())
        {
            charmInfo->SetIsAtStay(false);
            charmInfo->SetIsReturning(false);
            charmInfo->SetIsFollowing(false);
        }

        if (pPet->IsRooted())
            MovementPacketSender::AddMovementFlagChangeToController(pPet, MOVEFLAG_ROOT, true);
    }
    else
    {
        pCaster->SetCharm(nullptr);
        pCaster->SetMover(nullptr);

        // There is a possibility that target became invisible for client at ResetView call.
        // It must be called after movement control unapplying, not before! the reason is same as at aura applying.
        camera.ResetView();
        pPet->UpdateControl();
        pPet->SetCharmerGuid(ObjectGuid());
        pPet->SetPossessorGuid(ObjectGuid());

        if (!pPet->HasUnitState(UNIT_STATE_CAN_NOT_REACT))
            pPet->StopMoving(true);

        // To avoid moving the wrong unit on server side between cancellation and mover swap
        // the pet has the controlled state removed in WorldSession::HandleSetActiveMoverOpcode
    }

#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_8_4
    pPet->SendCreateUpdateToPlayer(pCaster);
#endif
}

void Aura::HandleModCharm(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (!target)
        return;

    // Can't charm yourself
    if (GetCasterGuid() == target->GetObjectGuid())
        return;

    Unit* caster = GetCaster();

    if (apply)
    {
        if (!caster)
            return;

        FactionTemplateEntry const* origFactionTemplate = target->GetFactionTemplateEntry();

        // Remove dummy auras from spells with EffectSummonPossessed
        RemoveAurasRemovedByControl(target);

        // is it really need after spell check checks?
        target->RemoveSpellsCausingAura(SPELL_AURA_MOD_CHARM, GetHolder());
        target->RemoveSpellsCausingAura(SPELL_AURA_MOD_POSSESS, GetHolder());
        target->RemoveSpellsCausingAura(SPELL_AURA_AOE_CHARM, GetHolder()); // this is a bit dodgy, like most removals of SPELL_AURA_AOE_CHARM

        target->SetCharmerGuid(GetCasterGuid());
        target->SetFactionTemplateId(caster->GetFactionTemplateId());
        caster->SetCharm(target);

        target->CombatStop(true);
        target->DeleteThreatList();
        target->GetHostileRefManager().deleteReferences();

        CharmInfo *charmInfo = target->InitCharmInfo(target);
        charmInfo->InitCharmCreateSpells();
        charmInfo->SetReactState(REACT_DEFENSIVE);
        // Default movement is follow
        charmInfo->SetCommandState(COMMAND_FOLLOW);

        charmInfo->SetIsCommandAttack(false);
        charmInfo->SetIsAtStay(false);
        charmInfo->SetIsReturning(true);
        charmInfo->SetIsCommandFollow(true);
        charmInfo->SetIsFollowing(false);
        charmInfo->SetOriginalFactionTemplate(origFactionTemplate);

        target->AttackStop();
        target->InterruptNonMeleeSpells(false);

        if (Creature* pCreatureTarget = target->ToCreature())
        {
            pCreatureTarget->SetReactState(charmInfo->GetReactState());

            if (pCreatureTarget->AI() && pCreatureTarget->AI()->SwitchAiAtControl())
                pCreatureTarget->AIM_Initialize();

            if (caster->IsPlayer() && caster->GetClass() == CLASS_WARLOCK)
            {
                CreatureInfo const* cinfo = pCreatureTarget->GetCreatureInfo();
                if (cinfo && cinfo->type == CREATURE_TYPE_DEMON)
                {
                    // creature with pet number expected have class set
                    if (target->GetByteValue(UNIT_FIELD_BYTES_0, UNIT_BYTES_0_OFFSET_CLASS) == 0)
                    {
                        if (cinfo->unit_class == 0)
                            sLog.Out(LOG_DBERROR, LOG_LVL_MINIMAL, "Creature (Entry: %u) have unit_class = 0 but used in charmed spell, that will be result client crash.", cinfo->entry);
                        else
                            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Creature (Entry: %u) have unit_class = %u but at charming have class 0!!! that will be result client crash.", cinfo->entry, cinfo->unit_class);

                        target->SetByteValue(UNIT_FIELD_BYTES_0, UNIT_BYTES_0_OFFSET_CLASS, CLASS_MAGE);
                    }

                    //just to enable stat window
                    charmInfo->SetPetNumber(sObjectMgr.GeneratePetNumber(), true);
                    //if charmed two demons the same session, the 2nd gets the 1st one's name
                    target->SetUInt32Value(UNIT_FIELD_PET_NAME_TIMESTAMP, uint32(time(nullptr)));
                }
            }
        }
        else if (Player* pPlayer = target->ToPlayer())
        {
            if (ObjectGuid lootGuid = pPlayer->GetLootGuid())
                pPlayer->GetSession()->DoLootRelease(lootGuid);

            pPlayer->SetControlledBy(caster);
        }
        target->UpdateControl();

        if (Player* pPlayerCaster = caster->ToPlayer())
        {
            target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PLAYER_CONTROLLED);
            pPlayerCaster->CharmSpellInitialize();
            target->GetMotionMaster()->MoveFollow(caster, PET_FOLLOW_DIST, PET_FOLLOW_ANGLE);

            UpdateData newData;
            target->BuildValuesUpdateBlockForPlayerWithFlags(newData, pPlayerCaster, UF_FLAG_OWNER_ONLY);
            if (newData.HasData())
                newData.Send(pPlayerCaster->GetSession());
        }
        else
            target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PLAYER_CONTROLLED);

        caster->CastEnslavedDemonPetAuras();
        NotifyAuraScriptsCharmStateChanged(caster, target, true);
    }
    else
    {
        Creature* pCreatureTarget = target->ToCreature();
        Player* pPlayerTarget = target->ToPlayer();

        Unit* charmCaster = caster ? caster : target->GetCharmer();
        NotifyAuraScriptsCharmStateChanged(charmCaster, target, false);
        if (charmCaster)
            charmCaster->RemoveEnslavedDemonPetAuras();

        target->SetCharmerGuid(ObjectGuid());

        if (pCreatureTarget)
        {
            CreatureInfo const* cinfo = pCreatureTarget->GetCreatureInfo();

            // restore faction
            if (target->IsPet())
            {
                if (Unit* owner = target->GetOwner())
                    target->SetFactionTemplateId(owner->GetFactionTemplateId());
                else if (cinfo)
                    target->SetFactionTemplateId(cinfo->faction);
            }
            else if (cinfo)                             // normal creature
            {
                target->SetFactionTemplateId(cinfo->faction);

                // remove pvp flag on charm end if creature is not pvp flagged by default
                if (pCreatureTarget->IsPvP() && !pCreatureTarget->HasStaticFlag(CREATURE_STATIC_FLAG_PVP_ENABLING))
                    pCreatureTarget->SetPvP(false);
            }

            // restore UNIT_FIELD_BYTES_0
            if (cinfo && caster && caster->IsPlayer() && caster->GetClass() == CLASS_WARLOCK && cinfo->type == CREATURE_TYPE_DEMON)
            {
                // DB must have proper class set in field at loading, not req. restore, including workaround case at apply
                // target->SetByteValue(UNIT_FIELD_BYTES_0, UNIT_BYTES_0_OFFSET_CLASS, cinfo->unit_class);

                if (target->GetCharmInfo())
                    target->GetCharmInfo()->SetPetNumber(0, true);
                else
                    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Aura::HandleModCharm: target (GUID: %u TypeId: %u) has a charm aura but no charm info!", target->GetGUIDLow(), target->GetTypeId());
            }
        }

        if (caster)
        {
            caster->SetCharm(nullptr);
            if (caster->IsPlayer())
                static_cast<Player*>(caster)->RemovePetActionBar();

            // Clear threat generated when charm ends.
            if (pCreatureTarget)
                pCreatureTarget->RemoveAttackersThreat(caster);
        }

        target->UpdateControl();
        target->InterruptNonMeleeSpells(true);

        if (pPlayerTarget)
            pPlayerTarget->SetFactionForRace(target->GetRace());

        if (pPlayerTarget && pPlayerTarget->IsAlive() && caster && caster->IsAlive() && caster->IsInCombat())
        {
            pPlayerTarget->SendAttackSwingCancelAttack();

            target->AttackStop();
            target->RemoveAllAttackers();
            target->DeleteThreatList();
            target->GetHostileRefManager().deleteReferences();

            caster->SetInCombatWith(target);
            target->SetInCombatWith(caster);

            target->SetInCombatState(0, caster);
        }
        else
        {
            target->CombatStop(true);
            target->DeleteThreatList();
            target->GetHostileRefManager().deleteReferences();
        }

        target->StopMoving();
        target->GetMotionMaster()->Clear(false);
        target->GetMotionMaster()->MoveIdle();

        if (!target->IsPet())
            target->ClearCharmInfo();

        if (pCreatureTarget)
        {
            target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PLAYER_CONTROLLED);

            bool canAttack; // never attack if we needed to switch AI but couldn't
            if (pCreatureTarget->AI() && pCreatureTarget->AI()->SwitchAiAtControl())
                canAttack = pCreatureTarget->AIM_Initialize();
            else
                canAttack = true;

            if (canAttack && m_removeMode != AURA_REMOVE_BY_DEATH &&
                caster && caster->IsValidAttackTarget(pCreatureTarget))
            {
                pCreatureTarget->AttackedBy(caster);
            }
        }
        else if (pPlayerTarget)
        {
            target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PLAYER_CONTROLLED);

            pPlayerTarget->RemoveTemporaryAI();

            // Charmed players are seen as hostile and not in the group for other clients, restore
            // group upon charm end
            if (pPlayerTarget->GetGroup())
                pPlayerTarget->GetGroup()->BroadcastGroupUpdate();
        }
    }
}

void Aura::HandleModConfuse(bool apply, bool Real)
{
    if (!Real)
        return;

    GetTarget()->SetConfused(apply, GetCasterGuid(), GetId());
}

void Aura::HandleModFear(bool apply, bool Real)
{
    if (!Real)
        return;

    GetTarget()->SetFeared(apply, GetCasterGuid(), GetId());
}

void Aura::HandleFeignDeath(bool apply, bool Real)
{
    if (!Real)
        return;

    bool success = true;
    Unit* pTarget = GetTarget();

    if (apply)
    {
        HostileReference* pReference = pTarget->GetHostileRefManager().getFirst();
        while (pReference)
        {
            if (Unit* refTarget = pReference->getSourceUnit())
            {
                Creature* pCreature = refTarget->ToCreature();

                // World of Warcraft Client Patch 1.7.0 (2005-09-13)
                // - Feign death is no longer resisted by players.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
                if (!pCreature || refTarget->GetCharmerOrOwnerGuid().IsPlayer())
                {
                    pReference = pReference->next();
                    continue;
                }
#endif

                float const distance = pCreature ? pCreature->GetAttackDistance(pTarget) : 30.0f;
                if (refTarget->IsWithinDistInMap(pTarget, distance) &&
                    pTarget->MagicSpellHitResult(refTarget, GetHolder()->GetSpellProto(), nullptr) != SPELL_MISS_NONE)
                {
                    success = false;
                    break;
                }
            }
            pReference = pReference->next();
        }
    }

    pTarget->SetFeignDeath(apply, GetCasterGuid(), success);
}

void Aura::HandleAuraModDisarm(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (!apply && target->HasAuraType(SPELL_AURA_MOD_DISARM))
        return;

    // Main-hand speed and attack damage is already set for feral form (and they cannot be disarmed anyway)
    // If the form is switched the disarm speed/damage will be applied automatically
    // Only update swing timers for players on disarm
    // https://www.youtube.com/watch?v=8TDUpudEL-M&t=6m5s
    // Furthermore, we need to apply/unapply weapon mods for players on disarm
    // so they don't have weapon stats (or talent boosts) whilst disarmed
    if (target->GetTypeId() == TYPEID_PLAYER && !target->IsNoWeaponShapeShift())
    {
        Player* pTarget = target->ToPlayer();

        // (un)applying weapon dependent mods is more practical on a non disarmed player
        // if we unapply the aura remove the flag before _ApplyWeaponDependentAuraMods
        if (!apply)
        {
            target->ApplyModFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_DISARMED, false);
            pTarget->SetRegularAttackTime();
        }

        if (Item* weapon = pTarget->GetWeaponForAttack(BASE_ATTACK, true, true))
            pTarget->_ApplyWeaponDependentAuraMods(weapon, BASE_ATTACK, !apply);

        // if we apply the aura add the flag after _ApplyWeaponDependentAuraMods
        if (apply)
        {
            target->ApplyModFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_DISARMED, true);
            target->SetAttackTime(BASE_ATTACK, BASE_ATTACK_TIME);
        }
    }
    else
        target->ApplyModFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_DISARMED, apply);

    // Don't update damage if in feral
    if (!target->IsNoWeaponShapeShift())
        target->UpdateDamagePhysical(BASE_ATTACK);
}

void Aura::HandleAuraModStun(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
    {
        if (target->IsTaxiFlying())
            return;

        // Stun/roots effects apply at charge end
        bool inCharge = target->GetMotionMaster()->GetCurrentMovementGeneratorType() == CHARGE_MOTION_TYPE;

        // Frost stun aura -> freeze/unfreeze target
        if (GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
            target->ModifyAuraState(AURA_STATE_FROZEN, apply);

        if (!inCharge)
        {
            target->SetRooted(true);

            // rooting stops the movement, so the facing is sent after it
            if (target->IsCreature())
                target->SetFacingTo(target->GetOrientation());
        }

        target->AddUnitState(inCharge ? UNIT_STATE_PENDING_STUNNED : UNIT_STATE_STUNNED);
        target->SetTargetGuid(ObjectGuid());
        target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_STUNNED);

        // it appears that spell casts get interrupted even if they don't have the flag
        //target->InterruptSpellsWithInterruptFlags(SPELL_INTERRUPT_FLAG_STUN, target->GetObjectGuid() == GetCasterGuid() ? GetId() : 0);
        target->CastStop(target->GetObjectGuid() == GetCasterGuid() ? GetId() : 0);
        if (target->GetObjectGuid() != GetCasterGuid())
            target->InterruptNonMeleeSpells(false);

        // Player specific
        if (Player* targetPlayer = target->ToPlayer())
        {
            if (!targetPlayer->IsMounted())
                targetPlayer->SetStandState(UNIT_STAND_STATE_STAND);// in 1.5 client

            // Release loot if any
            if (ObjectGuid lootGuid = targetPlayer->GetLootGuid())
                targetPlayer->GetSession()->DoLootRelease(lootGuid);
        }
    }
    else
    {
        // Frost stun aura -> freeze/unfreeze target
        if (GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
        {
            bool found_another = false;
            for (AuraType const* itr = &frozenAuraTypes[0]; *itr != SPELL_AURA_NONE; ++itr)
            {
                Unit::AuraList const& auras = target->GetAurasByType(*itr);
                for (auto const& aura : auras)
                {
                    if (aura->GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
                    {
                        found_another = true;
                        break;
                    }
                }
                if (found_another)
                    break;
            }

            if (!found_another)
                target->ModifyAuraState(AURA_STATE_FROZEN, apply);
        }

        // Real remove called after current aura remove from lists, check if other similar auras active
        if (target->HasAuraType(SPELL_AURA_MOD_STUN))
            return;

        target->ClearUnitState(UNIT_STATE_STUNNED | UNIT_STATE_PENDING_STUNNED);
        target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_STUNNED);


        if (target->GetVictim() && target->IsAlive())
            target->SetTargetGuid(target->GetVictim()->GetObjectGuid());

        if (!target->HasUnitState(UNIT_STATE_ROOT | UNIT_STATE_PENDING_ROOT))         // prevent allow move if have also root effect
            target->SetRooted(false);
    }
}

void Aura::HandleModStealth(bool apply, bool Real)
{
    Unit* target = GetTarget();

    if (apply)
    {
        if (target->GetTypeId() == TYPEID_PLAYER)
        {
            if (ZoneScript* pScript = ((Player*)target)->GetZoneScript())
                pScript->OnPlayerMountOrStealth((Player*)target);
        }

        // drop flag at stealth in bg
        target->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_STEALTH_INVIS_CANCELS);

        // only at real aura add
        if (Real)
        {
            target->SetByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_CREEP);

#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_6_1
            if (target->GetTypeId() == TYPEID_PLAYER)
                target->SetByteFlag(PLAYER_FIELD_BYTES2, PLAYER_FIELD_BYTES_2_OFFSET_FLAGS, PLAYER_FIELD_BYTE2_STEALTH);
#endif

            // apply only if not in GM invisibility (and overwrite invisibility state)
            if (target->GetVisibility() != VISIBILITY_OFF)
            {
                target->SetVisibility(VISIBILITY_GROUP_NO_DETECT);
                target->SetVisibility(VISIBILITY_GROUP_STEALTH);
            }

            target->InterruptSpellsCastedOnMe(false, false, true);
        }
    }
    else
    {
        // only at real aura remove of _last_ SPELL_AURA_MOD_STEALTH
        if (Real && !target->HasAuraType(SPELL_AURA_MOD_STEALTH))
        {
            // if no GM invisibility
            if (target->GetVisibility() != VISIBILITY_OFF)
            {
                target->RemoveByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_CREEP);

#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_6_1
                if (target->GetTypeId() == TYPEID_PLAYER)
                    target->RemoveByteFlag(PLAYER_FIELD_BYTES2, PLAYER_FIELD_BYTES_2_OFFSET_FLAGS, PLAYER_FIELD_BYTE2_STEALTH);
#endif

                // restore invisibility if any
                if (target->HasAuraType(SPELL_AURA_MOD_INVISIBILITY))
                {
                    target->SetVisibility(VISIBILITY_GROUP_NO_DETECT);
                    target->SetVisibility(VISIBILITY_GROUP_INVISIBILITY);
                }
                else
                    target->SetVisibility(VISIBILITY_ON);
            }
        }
    }
}

void Aura::HandleInvisibility(bool apply, bool Real)
{
    Unit* target = GetTarget();

    if (apply)
    {
        target->m_invisibilityMask |= (1 << m_modifier.m_miscvalue);
        target->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_STEALTH_INVIS_CANCELS);

#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_6_1
        if (Real && target->GetTypeId() == TYPEID_PLAYER)
        {
            // apply glow vision
            target->SetByteFlag(PLAYER_FIELD_BYTES2, PLAYER_FIELD_BYTES_2_OFFSET_FLAGS, PLAYER_FIELD_BYTE2_INVISIBILITY_GLOW);
        }
#endif

        // apply only if not in GM invisibility and not stealth
        if (target->GetVisibility() == VISIBILITY_ON)
        {
            // Aura not added yet but visibility code expect temporary add aura
            target->SetVisibility(VISIBILITY_GROUP_NO_DETECT);
            target->SetVisibility(VISIBILITY_GROUP_INVISIBILITY);
        }
    }
    else
    {
        // recalculate value at modifier remove (current aura already removed)
        target->m_invisibilityMask = 0;
        Unit::AuraList const& auras = target->GetAurasByType(SPELL_AURA_MOD_INVISIBILITY);
        for (auto const& aura : auras)
            target->m_invisibilityMask |= (1 << aura->GetModifier()->m_miscvalue);

        // only at real aura remove and if not have different invisibility auras.
        if (Real && target->m_invisibilityMask == 0)
        {
#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_6_1
            // remove glow vision
            if (target->GetTypeId() == TYPEID_PLAYER)
                target->RemoveByteFlag(PLAYER_FIELD_BYTES2, PLAYER_FIELD_BYTES_2_OFFSET_FLAGS, PLAYER_FIELD_BYTE2_INVISIBILITY_GLOW);
#endif
            // apply only if not in GM invisibility & not stealthed while invisible
            if (target->GetVisibility() != VISIBILITY_OFF)
            {
                // if have stealth aura then already have stealth visibility
                if (!target->HasAuraType(SPELL_AURA_MOD_STEALTH))
                    target->SetVisibility(VISIBILITY_ON);
            }
        }
    }
}

void Aura::HandleInvisibilityDetect(bool apply, bool Real)
{
    Unit* target = GetTarget();

    if (apply)
        target->m_detectInvisibilityMask |= (1 << m_modifier.m_miscvalue);
    else
    {
        // recalculate value at modifier remove (current aura already removed)
        target->m_detectInvisibilityMask = 0;
        Unit::AuraList const& auras = target->GetAurasByType(SPELL_AURA_MOD_INVISIBILITY_DETECTION);
        for (auto const& aura : auras)
            target->m_detectInvisibilityMask |= (1 << aura->GetModifier()->m_miscvalue);
    }
    if (Real && target->GetTypeId() == TYPEID_PLAYER)
        ((Player*)target)->GetCamera().UpdateVisibilityForOwner();
}

void Aura::HandleDetectAmore(bool apply, bool /*real*/)
{
// World of Warcraft Client Patch 1.9.3 (2006-02-07)
// - Love is in the Air added.
#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_9_4
    if (!GetTarget()->IsPlayer())
        return;

    GetTarget()->ApplyModByteFlag(PLAYER_FIELD_BYTES2, PLAYER_FIELD_BYTES_2_OFFSET_FLAGS, PLAYER_FIELD_BYTE2_DETECT_AMORE, apply);
#endif
}

void Aura::HandleAuraModRoot(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
    {
        // Stun/roots effects apply at charge end
        bool inCharge = target->GetMotionMaster()->GetCurrentMovementGeneratorType() == CHARGE_MOTION_TYPE;
        // Frost root aura -> freeze/unfreeze target
        if (GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
            target->ModifyAuraState(AURA_STATE_FROZEN, apply);

        target->AddUnitState(inCharge ? UNIT_STATE_PENDING_ROOT : UNIT_STATE_ROOT);

        //Save last orientation
        if (target->GetVictim())
            target->SetOrientation(target->GetAngle(target->GetVictim()));

        if (!target->movespline->Finalized() && !inCharge)
            target->StopMoving();

        target->SetRooted(true);
    }
    else
    {
        // Frost root aura -> freeze/unfreeze target
        if (GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
        {
            bool found_another = false;
            for (AuraType const* itr = &frozenAuraTypes[0]; *itr != SPELL_AURA_NONE; ++itr)
            {
                Unit::AuraList const& auras = target->GetAurasByType(*itr);
                for (auto const& aura : auras)
                {
                    if (aura->GetSpellProto()->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FROST)
                    {
                        found_another = true;
                        break;
                    }
                }
                if (found_another)
                    break;
            }

            if (!found_another)
                target->ModifyAuraState(AURA_STATE_FROZEN, apply);
        }

        // Real remove called after current aura remove from lists, check if other similar auras active
        if (target->HasAuraType(SPELL_AURA_MOD_ROOT))
            return;

        target->ClearUnitState(UNIT_STATE_ROOT | UNIT_STATE_PENDING_ROOT);

        if (!target->HasUnitState(UNIT_STATE_STUNNED | UNIT_STATE_PENDING_STUNNED))      // prevent allow move if have also stun effect
        {
            target->SetRooted(false);
            //target->SetUnitMovementFlags(MOVEFLAG_NONE);
        }
    }
}

void Aura::HandleAuraModSilence(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
    {
        target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_SILENCED);
        // Stop cast only spells vs PreventionType == SPELL_PREVENTION_TYPE_SILENCE
        for (uint32 i = CURRENT_MELEE_SPELL; i < CURRENT_MAX_SPELL; ++i)
            if (Spell* spell = target->GetCurrentSpell(CurrentSpellTypes(i)))
                if (spell->m_spellInfo->PreventionType == SPELL_PREVENTION_TYPE_SILENCE)
                    // Stop spells on prepare or casting state
                    target->InterruptSpell(CurrentSpellTypes(i), false);
    }
    else
    {
        // Real remove called after current aura remove from lists, check if other similar auras active
        if (target->HasAuraType(SPELL_AURA_MOD_SILENCE))
            return;

        target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_SILENCED);
    }
}

void Aura::HandleModThreat(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (target->GetTypeId() == TYPEID_PLAYER)
        for (int8 x = 0; x < MAX_SPELL_SCHOOL; x++)
            if (m_modifier.m_miscvalue & int32(1 << x))
                ApplyPercentModFloatVar(target->m_threatModifier[x], m_modifier.m_amount, apply);
}

void Aura::HandleAuraModTotalThreat(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (!target->IsAlive() || target->GetTypeId() != TYPEID_PLAYER)
        return;

    Unit* caster = GetCaster();

    if (!caster || !caster->IsAlive())
        return;

    target->GetHostileRefManager().addTempThreat(m_modifier.m_amount, apply);
}

void Aura::HandleModTaunt(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
        target->AddTauntCaster(GetCasterGuid());
    else
        target->RemoveTauntCaster(GetCasterGuid());

    if (!target->IsAlive() || !target->CanHaveThreatList())
        return;

    Unit* caster = GetCaster();

    if (!caster || !caster->IsAlive())
        return;

    if (apply)
        target->TauntApply(caster);
    else
    {
        // When taunt aura fades out, mob will switch to previous target if current has less than 1.1 * secondthreat
        target->TauntFadeOut(caster);
    }
}

/*********************************************************/
/***                  MODIFY SPEED                     ***/
/*********************************************************/
void Aura::HandleAuraModIncreaseSpeed(bool apply, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    if (apply && !GetHolder()->IsAddedBySpell())
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_SPEED, m_modifier.m_amount);
    }

    GetTarget()->UpdateSpeed(MOVE_RUN, false);
}

void Aura::HandleAuraModIncreaseMountedSpeed(bool /*apply*/, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    // Mounts have a speed that depends on the riding skill unless a spell flag overrides it:
    if (Player* player = GetTarget()->ToPlayer())
    {
        bool mountAura = GetSpellProto()->EffectApplyAuraName[0] == SPELL_AURA_MOUNTED;

        if (mountAura)
        {
            switch (GetId())
            {
                default:
                    if (GetSpellProto()->Custom & SPELL_CUSTOM_MOUNT_SPEED_100)
                    {
                        m_modifier.m_amount = 100;
                        break;
                    }

                    if (GetSpellProto()->Custom & SPELL_CUSTOM_IGNORE_RIDING_SKILL_MOUNT_SPEED)
                        break;

                    uint32 skillValue = player->GetSkillValue(762);

                    switch (skillValue)
                    {
                        case 0: m_modifier.m_amount = static_cast<int32>(ceil(player->GetLevel() / 2)); break;
                        case 75: m_modifier.m_amount = 60; break;
                        case 150: m_modifier.m_amount = 100; break;
                        default:
                            // TODO If the player logs out and logs back in, riding skill value is not loaded yet. Unmounting in order to prevent wrong speed.
                            player->Unmount();
                            player->RemoveSpellsCausingAura(SPELL_AURA_MOUNTED);
                            return;
                    }
            }
        }
    }

    GetTarget()->UpdateSpeed(MOVE_RUN, false);
}

void Aura::HandleAuraModIncreaseSwimSpeed(bool /*apply*/, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    GetTarget()->UpdateSpeed(MOVE_SWIM, false);
}

void Aura::HandleAuraModDecreaseSpeed(bool apply, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    if (apply && !GetHolder()->IsAddedBySpell())
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_SPEED, m_modifier.m_amount);
    }

    Unit* target = GetTarget();

    target->UpdateSpeed(MOVE_RUN, false);
    target->UpdateSpeed(MOVE_RUN_BACK, false);
    target->UpdateSpeed(MOVE_SWIM, false);
}

void Aura::HandleAuraModUseNormalSpeed(bool /*apply*/, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    Unit* target = GetTarget();

    target->UpdateSpeed(MOVE_RUN, false);
    target->UpdateSpeed(MOVE_SWIM, false);
}

/*********************************************************/
/***                     IMMUNITY                      ***/
/*********************************************************/

void Aura::HandleModMechanicImmunity(bool apply, bool /*Real*/)
{
    uint32 misc  = m_modifier.m_miscvalue;
    Unit* target = GetTarget();

    if (apply && GetSpellProto()->HasAttribute(SPELL_ATTR_EX_IMMUNITY_PURGES_EFFECT))
        target->RemoveAurasAtMechanicImmunity(1 << (misc - 1), GetId());

    target->ApplySpellImmune(GetId(), IMMUNITY_MECHANIC, misc, apply);
}

void Aura::HandleModMechanicImmunityMask(bool apply, bool /*Real*/)
{
    uint32 mechanic  = m_modifier.m_miscvalue;

    if (apply && GetSpellProto()->HasAttribute(SPELL_ATTR_EX_IMMUNITY_PURGES_EFFECT))
        GetTarget()->RemoveAurasAtMechanicImmunity(mechanic, GetId());

    // check implemented in Unit::IsImmuneToSpell and Unit::IsImmuneToSpellEffect
}

// this method is called whenever we add / remove aura which gives m_target some immunity to some spell effect
void Aura::HandleAuraModEffectImmunity(bool apply, bool /*Real*/)
{
    Unit* target = GetTarget();

    // when removing flag aura, handle flag drop
    if (target->IsPlayer() && !target->HasAuraType(SPELL_AURA_MOD_POSSESS) && GetSpellProto()->HasAuraInterruptFlag(AURA_INTERRUPT_INVULNERABILITY_BUFF_CANCELS))
    {
        Player* player = static_cast<Player*>(target);

        if (apply)
            player->pvpInfo.isPvPFlagCarrier = true;
        else
        {
            player->pvpInfo.isPvPFlagCarrier = false;

            if (BattleGround* bg = player->GetBattleGround())
                bg->EventPlayerDroppedFlag(player);
        }
    }

    target->ApplySpellImmune(GetId(), IMMUNITY_EFFECT, m_modifier.m_miscvalue, apply);
}

void Aura::HandleAuraModStateImmunity(bool apply, bool Real)
{
    if (apply && Real && GetSpellProto()->HasAttribute(SPELL_ATTR_EX_IMMUNITY_PURGES_EFFECT))
    {
        Unit::AuraList const& auraList = GetTarget()->GetAurasByType(AuraType(m_modifier.m_miscvalue));
        for (Unit::AuraList::const_iterator itr = auraList.begin(); itr != auraList.end();)
        {
            if (auraList.front() != this)                   // skip itself aura (it already added)
            {
                GetTarget()->RemoveAurasDueToSpell(auraList.front()->GetId());
                itr = auraList.begin();
            }
            else
                ++itr;
        }
    }

    GetTarget()->ApplySpellImmune(GetId(), IMMUNITY_STATE, m_modifier.m_miscvalue, apply);
}

void Aura::HandleAuraModSchoolImmunity(bool apply, bool Real)
{
    Unit* target = GetTarget();
    target->ApplySpellImmune(GetId(), IMMUNITY_SCHOOL, m_modifier.m_miscvalue, apply);

    // remove all flag auras (they are positive, but they must be removed when you are immune)
    if (apply
        // World of Warcraft Client Patch 1.7.0 (2005-09-13)
        // Offensive use of damage immunities no longer causes the flag to drop
        // in Warsong Gulch.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
              && IsPositive()
#endif
              && target->IsPlayer() && !target->IsCharmed())
        target->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_INVULNERABILITY_BUFF_CANCELS);

    // TODO: optimalize this cycle - use RemoveAurasWithInterruptFlags call or something else
    if (Real && GetSpellProto()->HasAttribute(SPELL_ATTR_EX_IMMUNITY_PURGES_EFFECT)
             && IsPositiveSpell(GetId()))                        // Only positive immunity removes auras
    {
        if (apply)
        {
            uint32 school_mask = m_modifier.m_miscvalue;
            Unit::SpellAuraHolderMap& Auras = target->GetSpellAuraHolderMap();
            for (Unit::SpellAuraHolderMap::iterator iter = Auras.begin(), next; iter != Auras.end(); iter = next)
            {
                next = iter;
                ++next;
                SpellEntry const* spell = iter->second->GetSpellProto();
                if ((spell->GetSpellSchoolMask() & school_mask) // Check for school mask
                    && !spell->HasAttribute(SPELL_ATTR_NO_IMMUNITIES) // Spells unaffected by invulnerability
                    && !iter->second->IsPositive()          // Don't remove positive spells
                    && spell->Id != GetId())                // Don't remove self
                {
                    target->RemoveAurasDueToSpell(spell->Id);
                    if (Auras.empty())
                        break;
                    else
                        next = Auras.begin();
                }
            }
            target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_IMMUNE);
        }
        else
        {
            // Do not remove unit flag if there are more than this auraEffect of that kind on unit
            if (!target->HasAuraType(SPELL_AURA_SCHOOL_IMMUNITY))
                target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_IMMUNE);
        }

    }

    if (Real && GetSpellProto()->Mechanic == MECHANIC_BANISH)
    {
        if (apply)
            target->AddUnitState(UNIT_STATE_ISOLATED);
        else
            target->ClearUnitState(UNIT_STATE_ISOLATED);
    }
}

void Aura::HandleAuraModDmgImmunity(bool apply, bool /*Real*/)
{
    GetTarget()->ApplySpellImmune(GetId(), IMMUNITY_DAMAGE, m_modifier.m_miscvalue, apply);
}

void Aura::HandleAuraModDispelImmunity(bool apply, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    GetTarget()->ApplySpellDispelImmunity(GetSpellProto(), DispelType(m_modifier.m_miscvalue), apply);
}

void Aura::HandleAuraProcTriggerSpell(bool /*apply*/, bool /*Real*/)
{
}

void Aura::HandleAuraModStalked(bool apply, bool /*Real*/)
{
    // used by spells: Hunter's Mark, Mind Vision, Syndicate Tracker (MURP) DND
    if (apply)
    {
        GetTarget()->SetFlag(UNIT_DYNAMIC_FLAGS, UNIT_DYNFLAG_TRACK_UNIT);
        GetTarget()->ForceValuesUpdateAtIndex(UNIT_DYNAMIC_FLAGS);
    }
    else
        GetTarget()->RemoveFlag(UNIT_DYNAMIC_FLAGS, UNIT_DYNFLAG_TRACK_UNIT);
}

/*********************************************************/
/***                   PERIODIC                        ***/
/*********************************************************/

void Aura::HandlePeriodicTriggerSpell(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandlePeriodicTriggerSpellWithValue(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandlePeriodicEnergize(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandleAuraPowerBurn(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandlePeriodicHeal(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;

    Unit* target = GetTarget();

    // For prevent double apply bonuses
    bool loading = (target->GetTypeId() == TYPEID_PLAYER && ((Player*)target)->GetSession()->PlayerLoading());

    // Custom damage calculation after
    if (apply)
    {
        if (loading)
            return;

        Unit* caster = GetCaster();
        if (!caster)
            return;

        // World of Warcraft Client Patch 1.11.0 (2006-06-20)
        // - Periodic Healing: Spells which do periodic healing will now have
        //   their strength determined at the moment they are cast.Changing the
        //   amount of bonus healing you have during the duration of the periodic
        //   spell will have no impact on how much it heals for.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_10_2
        m_modifier.m_amount = std::trunc(caster->SpellHealingBonusDone(target, GetSpellProto(), GetEffIndex(), m_modifier.m_amount, DOT, GetStackAmount()));
#endif
    }
}

float Aura::CalculateDotDamage() const
{
    Unit* target = GetTarget();
    Unit* caster = GetCaster();
    SpellEntry const* spellProto = GetSpellProto();

    float damage = m_modifier.m_amount;

    damage = FireAuraFormula(MCM_HOOK_DOT_BASE_DAMAGE, const_cast<Aura*>(this), caster, target, damage);

    if (m_modifier.m_auraname == SPELL_AURA_PERIODIC_DAMAGE)
    {
        // SpellDamageBonusDone for magic spells
        if (spellProto->DmgClass == SPELL_DAMAGE_CLASS_NONE || spellProto->DmgClass == SPELL_DAMAGE_CLASS_MAGIC)
            damage = caster->SpellDamageBonusDone(target, GetSpellProto(), GetEffIndex(), damage, DOT, GetStackAmount());
        // MeleeDamagebonusDone for weapon based spells
        else
        {
            WeaponAttackType attackType = GetSpellProto()->GetWeaponAttackType();
            damage = caster->MeleeDamageBonusDone(target, damage, attackType, GetSpellProto(), GetEffIndex(), DOT, GetStackAmount());
        }
    }

    return damage;
}

void Aura::HandlePeriodicDamage(bool apply, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    m_isPeriodic = apply;

    // World of Warcraft Client Patch 1.10.0 (2006-03-28)
    // - Damage over time spells are no longer affected by changes in
    //   equipment after the cast.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_9_4
    Unit* target = GetTarget();

    // For prevent double apply bonuses
    bool loading = (target->GetTypeId() == TYPEID_PLAYER && ((Player*)target)->GetSession()->PlayerLoading());

    // Custom damage calculation after
    if (apply)
    {
        if (loading)
            return;

        if (!GetCaster())
            return;

        m_modifier.m_amount = std::trunc(CalculateDotDamage());
    }
#endif
}

void Aura::HandlePeriodicDamagePCT(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandlePeriodicLeech(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;

    // For prevent double apply bonuses
    bool loading = (GetTarget()->GetTypeId() == TYPEID_PLAYER && ((Player*)GetTarget())->GetSession()->PlayerLoading());

    // Custom damage calculation after
    if (apply)
    {
        if (loading)
            return;

        Unit* caster = GetCaster();
        if (!caster)
            return;

        m_modifier.m_amount = std::trunc(caster->SpellDamageBonusDone(GetTarget(), GetSpellProto(), GetEffIndex(), m_modifier.m_amount, DOT, GetStackAmount()));
    }
}

void Aura::HandlePeriodicManaLeech(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;
}

void Aura::HandlePeriodicHealthFunnel(bool apply, bool /*Real*/)
{
    m_isPeriodic = apply;

    // For prevent double apply bonuses
    bool loading = (GetTarget()->GetTypeId() == TYPEID_PLAYER && ((Player*)GetTarget())->GetSession()->PlayerLoading());

    // Custom damage calculation after
    if (apply)
    {
        if (loading)
            return;

        Unit* caster = GetCaster();
        if (!caster)
            return;

        m_modifier.m_amount = std::trunc(caster->SpellDamageBonusDone(GetTarget(), GetSpellProto(), GetEffIndex(), m_modifier.m_amount, DOT, GetStackAmount()));
    }
}

/*********************************************************/
/***                  MODIFY STATS                     ***/
/*********************************************************/

/********************************/
/***        RESISTANCE        ***/
/********************************/

void Aura::HandleAuraModResistanceExclusive(bool apply, bool /*Real*/)
{
    if (!m_modifier.m_amount)
        return;

    Unit* target = GetTarget();

    for (uint32 i = SPELL_SCHOOL_NORMAL; i < MAX_SPELL_SCHOOL; ++i)
    {
        if (m_modifier.m_miscvalue & (1 << i))
        {
            // Apply the value exclusively for each school
            float const amount = m_modifier.m_amount;
            float bonusMax = 0;
            float malusMax = 0;

            for (Aura* aura : target->GetAurasByType(m_modifier.m_auraname))
            {
                if (aura == this || !(aura->GetMiscValue() & (1 << i)))
                    continue;

                float const mod = aura->GetModifier()->m_amount;

                if (mod > bonusMax)
                    bonusMax = mod;
                else if (mod < malusMax)
                    malusMax = mod;
            }

            float oldResist = target->GetTotalResistanceValue(SpellSchools(i));
            if (amount > bonusMax)
            {
                target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_VALUE, apply ? bonusMax : amount, false);
                target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_VALUE, apply ? amount : bonusMax, true);
            }
            else if (amount < malusMax)
            {
                target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_VALUE, apply ? malusMax : amount, false);
                target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_VALUE, apply ? amount : malusMax, true);
            }
            float change = target->GetTotalResistanceValue(SpellSchools(i)) - oldResist;
            // UI malus info:
            if (target->GetTypeId() == TYPEID_PLAYER)
                static_cast<Player*>(target)->ApplyResistanceBuffModsMod(SpellSchools(i), (m_modifier.m_amount > 0), apply ? change : -change, apply);
        }
    }
}

void Aura::HandleAuraModResistance(bool apply, bool /*Real*/)
{
    if (!m_modifier.m_amount)
        return;

    Unit* target = GetTarget();

    // a weapon-bound resistance change does nothing on a player without a fitting main hand weapon
    SpellEntry const* weaponProto = GetSpellProto();
    if (weaponProto->EquippedItemClass == ITEM_CLASS_WEAPON && target->GetTypeId() == TYPEID_PLAYER)
    {
        Player* player = static_cast<Player*>(target);
        Item* item = player->GetWeaponForAttack(BASE_ATTACK, true, true);
        if (!item || !item->IsFitToSpellRequirements(weaponProto))
        {
            m_applied = !apply;
            return;
        }
    }

    for (uint32 i = SPELL_SCHOOL_NORMAL; i < MAX_SPELL_SCHOOL; ++i)
    {
        if (m_modifier.m_miscvalue & (1 << i))
        {
            float oldResist = target->GetTotalResistanceValue(SpellSchools(i));
            target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_VALUE, m_modifier.m_amount, apply);
            float change = target->GetTotalResistanceValue(SpellSchools(i)) - oldResist;
            // UI bonus/malus info:
            if (target->GetTypeId() == TYPEID_PLAYER)
                static_cast<Player*>(target)->ApplyResistanceBuffModsMod(SpellSchools(i), (m_modifier.m_amount > 0), apply ? change : -change, apply);
        }
    }

    FireAuraFormula(MCM_HOOK_AURA_STAT_CHANGED, this, GetCaster(), target, 0.0f, apply);
}


void Aura::HandleAurasVisible(bool apply, bool /*Real*/)
{
    GetTarget()->ApplyModFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_AURAS_VISIBLE, apply);
}

void Aura::HandleModResistancePercent(bool apply, bool /*Real*/)
{
    if (!m_modifier.m_amount)
        return;

    Unit* target = GetTarget();

    for (uint32 i = SPELL_SCHOOL_NORMAL; i < MAX_SPELL_SCHOOL; ++i)
    {
        if (m_modifier.m_miscvalue & (1 << i))
        {
            float oldResist = target->GetTotalResistanceValue(SpellSchools(i));
            target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), TOTAL_PCT, m_modifier.m_amount, apply);
            float change = target->GetTotalResistanceValue(SpellSchools(i)) - oldResist;
            // UI bonus/malus info:
            if (target->GetTypeId() == TYPEID_PLAYER)
            {
                static_cast<Player*>(target)->ApplyResistanceBuffModsMod(SpellSchools(i), (m_modifier.m_amount > 0), apply ? change : -change, apply);
            }
        }
    }
}

void Aura::HandleModBaseResistance(bool apply, bool /*Real*/)
{
    if (!m_modifier.m_amount)
        return;

    Unit* target = GetTarget();

    for (uint32 i = SPELL_SCHOOL_NORMAL; i < MAX_SPELL_SCHOOL; ++i)
    {
        if (m_modifier.m_miscvalue & (1 << i))
            target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), BASE_VALUE, m_modifier.m_amount, apply);
    }
}

void Aura::HandleAuraModBaseResistancePercent(bool apply, bool /*Real*/)
{
    if (!m_modifier.m_amount)
        return;

    Unit* target = GetTarget();

    for (uint32 i = SPELL_SCHOOL_NORMAL; i < MAX_SPELL_SCHOOL; ++i)
    {
        if (m_modifier.m_miscvalue & (1 << i))
            target->HandleStatModifier(UnitMods(UNIT_MOD_RESISTANCE_START + i), BASE_PCT, m_modifier.m_amount, apply);
    }
}

/********************************/
/***           STAT           ***/
/********************************/

void Aura::HandleAuraModStat(bool apply, bool /*Real*/)
{
    if (m_modifier.m_miscvalue < -2 || m_modifier.m_miscvalue > 4)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "WARNING: Spell %u effect %u have unsupported misc value (%i) for SPELL_AURA_MOD_STAT ", GetId(), GetEffIndex(), m_modifier.m_miscvalue);
        return;
    }

    Unit* target = GetTarget();

    for (int32 i = STAT_STRENGTH; i < MAX_STATS; i++)
    {
        // -1 or -2 is all stats ( misc < -2 checked in function beginning )
        if (m_modifier.m_miscvalue < 0 || m_modifier.m_miscvalue == i)
        {
            //m_target->ApplyStatMod(Stats(i), m_modifier.m_amount,apply);
            target->HandleStatModifier(UnitMods(UNIT_MOD_STAT_START + i), TOTAL_VALUE, m_modifier.m_amount, apply);
            if (target->GetTypeId() == TYPEID_PLAYER)
                ((Player*)target)->ApplyStatBuffMod(Stats(i), m_modifier.m_amount, apply);
        }
    }
}

void Aura::HandleModPercentStat(bool apply, bool /*Real*/)
{
    if (m_modifier.m_miscvalue < -1 || m_modifier.m_miscvalue > 4)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "WARNING: Misc Value for SPELL_AURA_MOD_PERCENT_STAT not valid");
        return;
    }

    // only players have base stats
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    for (int32 i = STAT_STRENGTH; i < MAX_STATS; ++i)
    {
        if (m_modifier.m_miscvalue == i || m_modifier.m_miscvalue == -1)
            GetTarget()->HandleStatModifier(UnitMods(UNIT_MOD_STAT_START + i), BASE_PCT, m_modifier.m_amount, apply);
    }
}

void Aura::HandleModSpellDamagePercentFromStat(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    // Magic damage modifiers implemented in Unit::SpellDamageBonusDone
    // This information for client side use only
    // Recalculate bonus
    ((Player*)GetTarget())->UpdateSpellDamageAndHealingBonus();
}

void Aura::HandleModSpellHealingPercentFromStat(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    // Recalculate bonus
    ((Player*)GetTarget())->UpdateSpellDamageAndHealingBonus();
}

void Aura::HandleModHealingDone(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;
    // implemented in Unit::SpellHealingBonusDone
    // this information is for client side only
    ((Player*)GetTarget())->UpdateSpellDamageAndHealingBonus();
}

void Aura::HandleModTotalPercentStat(bool apply, bool /*Real*/)
{
    if (m_modifier.m_miscvalue < -1 || m_modifier.m_miscvalue > 4)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "WARNING: Misc Value for SPELL_AURA_MOD_PERCENT_STAT not valid");
        return;
    }

    Unit* target = GetTarget();

    //save current and max HP before applying aura
    uint32 curHPValue = target->GetHealth();
    uint32 maxHPValue = target->GetMaxHealth();

    for (int32 i = STAT_STRENGTH; i < MAX_STATS; i++)
    {
        if (m_modifier.m_miscvalue == i || m_modifier.m_miscvalue == -1)
        {
            target->HandleStatModifier(UnitMods(UNIT_MOD_STAT_START + i), TOTAL_PCT, m_modifier.m_amount, apply);
            if (target->GetTypeId() == TYPEID_PLAYER)
                ((Player*)target)->ApplyStatPercentBuffMod(Stats(i), m_modifier.m_amount, apply);
        }
    }

    //recalculate current HP/MP after applying aura modifications (only for spells with 0x10 flag)
    if ((m_modifier.m_miscvalue == STAT_STAMINA) && (maxHPValue > 0) && (GetSpellProto()->Attributes & 0x10) && target->IsAlive())
    {
        // newHP = (curHP / maxHP) * newMaxHP = (newMaxHP * curHP) / maxHP -> which is better because no int -> double -> int conversion is needed
        uint32 newHPValue = (target->GetMaxHealth() * curHPValue) / maxHPValue;
        target->SetHealth(newHPValue);
    }
}

void Aura::HandleAuraModResistenceOfStatPercent(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    if (m_modifier.m_miscvalue != SPELL_SCHOOL_MASK_NORMAL)
    {
        // support required adding replace UpdateArmor by loop by UpdateResistence at intellect update
        // and include in UpdateResistence same code as in UpdateArmor for aura mod apply.
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Aura SPELL_AURA_MOD_RESISTANCE_OF_STAT_PERCENT(182) need adding support for non-armor resistances!");
        return;
    }

    // Recalculate Armor
    GetTarget()->UpdateArmor();
}

/********************************/
/***      HEAL & ENERGIZE     ***/
/********************************/
// eating (2 possible auras)
void Aura::HandleModRegen(bool apply, bool /*Real*/)
{
    if (apply)
        HandlePeriodicFoodSpellVisualKit(apply);

    if (m_modifier.periodictime == 0)
        m_modifier.periodictime = 5000;
    
    m_periodicTimer = 5000;
    m_isPeriodic = apply;
}

void Aura::HandleAuraModTotalHealthPercentRegen(bool apply, bool /*Real*/)
{
    if (apply)
        HandlePeriodicFoodSpellVisualKit(apply);

    m_isPeriodic = apply;
}

// drinking (2 possible auras)
void Aura::HandleModPowerRegen(bool apply, bool Real)
{
    if (!Real)
        return;

    Powers pt = GetTarget()->GetPowerType();
    if (m_modifier.periodictime == 0)
    {
        // Anger Management (only spell use this aura for rage)
        if (pt == POWER_RAGE)
            m_modifier.periodictime = 3000;
        else
            m_modifier.periodictime = 2000;
    }

    m_periodicTimer = 5000;

    if (m_modifier.m_miscvalue == POWER_MANA)
    {
        GetTarget()->UpdateManaRegen();

        if (apply)
            HandlePeriodicFoodSpellVisualKit(apply);
    }

    m_isPeriodic = apply;
}

void Aura::HandleAuraModTotalManaPercentRegen(bool apply, bool /*Real*/)
{
    if (apply)
        HandlePeriodicFoodSpellVisualKit(apply);

    if (m_modifier.periodictime == 0)
        m_modifier.periodictime = 1000;

    m_periodicTimer = m_modifier.periodictime;
    m_isPeriodic = apply;
}

void Aura::HandleModPowerRegenPCT(bool /*apply*/, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    // Update manaregen value
    if (m_modifier.m_miscvalue == POWER_MANA)
        (GetTarget())->UpdateManaRegen();
}

void Aura::HandleAuraModIncreaseHealth(bool apply, bool Real)
{
    Unit* target = GetTarget();

    // Special case with temporary increase max/current health
    if (GetSpellProto()->Custom & SPELL_CUSTOM_TEMPORARY_HEALTH_BONUS)
    {
        if (Real)
        {
            if (apply)
            {
                target->HandleStatModifier(UNIT_MOD_HEALTH, TOTAL_VALUE, m_modifier.m_amount, apply);
                target->ModifyHealth(m_modifier.m_amount);
            }
            else
            {
                if (int32(target->GetHealth()) > m_modifier.m_amount)
                    target->ModifyHealth(-m_modifier.m_amount);
                else if (target->IsAlive())
                    target->SetHealth(1);
                target->HandleStatModifier(UNIT_MOD_HEALTH, TOTAL_VALUE, m_modifier.m_amount, apply);
            }
        }
        return;
    }

    if (GetSpellProto()->Custom & SPELL_CUSTOM_KEEP_HEALTH_PERCENT)
    {
        if (Real)
        {
            float const healthPercent = float(target->GetHealth()) / target->GetMaxHealth();
            int32 newMaxHealth = target->GetMaxHealth();
            if (apply)
                newMaxHealth += m_modifier.m_amount;
            else
                newMaxHealth -= m_modifier.m_amount;

            uint32 const newHealth = ceil(newMaxHealth * healthPercent);
            target->HandleStatModifier(UNIT_MOD_HEALTH, TOTAL_VALUE, m_modifier.m_amount, apply);
            target->SetHealth(newHealth);
        }
        return;
    }

    // generic case
    target->HandleStatModifier(UNIT_MOD_HEALTH, TOTAL_VALUE, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModIncreaseEnergy(bool apply, bool /*Real*/)
{
    Unit* target = GetTarget();
    Powers powerType = Powers(m_modifier.m_miscvalue);

    UnitMods unitMod = UnitMods(UNIT_MOD_POWER_START + powerType);

    target->HandleStatModifier(unitMod, TOTAL_VALUE, m_modifier.m_amount, apply);
    target->ModifyPower(powerType, apply ? m_modifier.m_amount : -m_modifier.m_amount);
}

void Aura::HandleAuraModIncreaseEnergyPercent(bool apply, bool /*Real*/)
{
    Unit* target = GetTarget();
    Powers powerType = Powers(m_modifier.m_miscvalue);
    float powerPercent = target->GetPowerPercent(powerType);

    UnitMods unitMod = UnitMods(UNIT_MOD_POWER_START + powerType);
    target->HandleStatModifier(unitMod, TOTAL_PCT, m_modifier.m_amount, apply);

    if (target->IsAlive())
        target->SetPower(powerType, target->GetMaxPower(powerType) * powerPercent / 100.0f);
}

void Aura::HandleAuraModIncreaseHealthPercent(bool apply, bool /*Real*/)
{
    Unit* target = GetTarget();
    float healthPercent = target->GetHealthPercent();
    target->HandleStatModifier(UNIT_MOD_HEALTH, TOTAL_PCT, m_modifier.m_amount, apply);

    if (target->IsAlive())
        target->SetHealthPercent(healthPercent);

    if (target->GetMaxHealth() == 1)
        target->DoKillUnit(target);
}

/********************************/
/***          FIGHT           ***/
/********************************/

void Aura::HandleAuraModParryPercent(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    ((Player*)GetTarget())->UpdateParryPercentage();
}

void Aura::HandleAuraModDodgePercent(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    ((Player*)GetTarget())->UpdateDodgePercentage();
    //sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "BONUS DODGE CHANCE: + %f", float(m_modifier.m_amount));
}

void Aura::HandleAuraModBlockPercent(bool /*apply*/, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    ((Player*)GetTarget())->UpdateBlockPercentage();
    //sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "BONUS BLOCK CHANCE: + %f", float(m_modifier.m_amount));
}

void Aura::HandleAuraModRegenInterrupt(bool /*apply*/, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    ((Player*)GetTarget())->UpdateManaRegen();
}

void Aura::HandleAuraModCritPercent(bool apply, bool Real)
{
    Unit* target = GetTarget();

    if (target->GetTypeId() != TYPEID_PLAYER)
        return;

    if (apply && McmHookWanted(MCM_HOOK_AURA_CRIT_BONUS))
    {
        McmHookAuraCritBonus hook;
        McmHookInit(hook, MCM_HOOK_AURA_CRIT_BONUS);
        hook.caster = GetCaster();
        hook.spell_id = GetId();
        hook.amount = m_modifier.m_amount;
        McmFireHook(hook);
        m_modifier.m_amount = hook.amount;
    }

    if (GetSpellProto()->EquippedItemClass == -1)
    {
        ((Player*)target)->HandleBaseModValue(CRIT_PERCENTAGE,         FLAT_MOD, m_modifier.m_amount, apply);
        ((Player*)target)->HandleBaseModValue(RANGED_CRIT_PERCENTAGE,  FLAT_MOD, m_modifier.m_amount, apply);
    }
    else
    {
        // apply item specific bonuses for already equipped weapon
        if (Real)
        {
            // whether aura was really applied will be set in _ApplyWeaponDependentAuraCritMod
            m_applied = !m_applied;

            // mods must be applied base at equipped weapon class and subclass comparison
            // with spell->EquippedItemClass and  EquippedItemSubClassMask and EquippedItemInventoryTypeMask
            // m_modifier.m_miscvalue comparison with item generated damage types
            for (int i = 0; i < MAX_ATTACK; ++i)
                if (Item* pItem = ((Player*)target)->GetWeaponForAttack(WeaponAttackType(i), true, false))
                    ((Player*)target)->_ApplyWeaponDependentAuraCritMod(pItem, WeaponAttackType(i), this, apply);
        }
    }
}

void Aura::HandleModSpellHitChance(bool apply, bool /*Real*/)
{
    GetTarget()->m_modSpellHitChance += apply ? m_modifier.m_amount : (-m_modifier.m_amount);
}

void Aura::HandleModSpellCritChance(bool apply, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    if (apply && McmHookWanted(MCM_HOOK_AURA_CRIT_BONUS))
    {
        McmHookAuraCritBonus hook;
        McmHookInit(hook, MCM_HOOK_AURA_CRIT_BONUS);
        hook.caster = GetCaster();
        hook.spell_id = GetId();
        hook.amount = m_modifier.m_amount;
        McmFireHook(hook);
        m_modifier.m_amount = hook.amount;
    }

    GetTarget()->UpdateAllSpellCritChances();
}

void Aura::HandleModSpellCritChanceSchool(bool /*apply*/, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    for (int school = SPELL_SCHOOL_NORMAL; school < MAX_SPELL_SCHOOL; ++school)
        if (m_modifier.m_miscvalue & (1 << school))
            GetTarget()->UpdateSpellCritChance(school);
}

/********************************/
/***         ATTACK SPEED     ***/
/********************************/

void Aura::HandleModCastingSpeed(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_HASTE, m_modifier.m_amount);
    }

    GetTarget()->UpdateCastSpeed();
    NotifyAuraScriptsCastSpeedChanged(GetTarget());
}

void Aura::HandleModAttackSpeed(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_HASTE, m_modifier.m_amount);
    }

    Unit* target = GetTarget();
    target->ApplyAttackTimePercentMod(BASE_ATTACK, m_modifier.m_amount, apply);
    target->ApplyAttackTimePercentMod(OFF_ATTACK, m_modifier.m_amount, apply);
    target->ApplyAttackTimePercentMod(RANGED_ATTACK, m_modifier.m_amount, apply);

    FireAuraFormula(MCM_HOOK_AURA_STAT_CHANGED, this, GetCaster(), target, 0.0f, apply);
}

void Aura::HandleModMeleeSpeedPct(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_HASTE, m_modifier.m_amount);
    }

    Unit* target = GetTarget();
    target->ApplyAttackTimePercentMod(BASE_ATTACK, m_modifier.m_amount, apply);
    target->ApplyAttackTimePercentMod(OFF_ATTACK, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModRangedHaste(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_HASTE, m_modifier.m_amount);
    }

    GetTarget()->ApplyAttackTimePercentMod(RANGED_ATTACK, m_modifier.m_amount, apply);
}

void Aura::HandleRangedAmmoHaste(bool apply, bool /*Real*/)
{
    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    // Quivers should not increase attack speed for ranged weapons which do not require any ammo.
    Item* ranged_weapon = GetTarget()->ToPlayer()->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_RANGED);
    if ((!ranged_weapon || ranged_weapon->GetProto()->AmmoType == 0) && apply)
    {
        // Revert m_applied assigned in Aura::ApplyModidier
        m_applied = !apply;
        return;
    }

    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_HASTE, m_modifier.m_amount);
    }

    GetTarget()->ApplyAttackTimePercentMod(RANGED_ATTACK, m_modifier.m_amount, apply);
}

/********************************/
/***        ATTACK POWER      ***/
/********************************/

void Aura::HandleAuraModAttackPower(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_ATTACK_POWER, m_modifier.m_amount);
    }

    GetTarget()->HandleAttackPowerModifier(MELEE_AP_MODS, IsPositive() ? AP_MOD_POSITIVE_FLAT : AP_MOD_NEGATIVE_FLAT, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModRangedAttackPower(bool apply, bool /*Real*/)
{
    if ((GetTarget()->GetClassMask() & CLASSMASK_WAND_USERS) != 0)
        return;

    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_ATTACK_POWER, m_modifier.m_amount);
    }

    GetTarget()->HandleAttackPowerModifier(RANGED_AP_MODS, IsPositive() ? AP_MOD_POSITIVE_FLAT : AP_MOD_NEGATIVE_FLAT, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModAttackPowerPercent(bool apply, bool /*Real*/)
{
    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_ATTACK_POWER, m_modifier.m_amount);
    }

    // UNIT_FIELD_ATTACK_POWER_MULTIPLIER = multiplier - 1
    GetTarget()->HandleAttackPowerModifier(MELEE_AP_MODS, AP_MOD_PCT, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModRangedAttackPowerPercent(bool apply, bool /*Real*/)
{
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_8_4
    if ((GetTarget()->GetClassMask() & CLASSMASK_WAND_USERS) != 0)
        return;

    if (apply)
    {
        if (Unit* caster = GetCaster())
            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetSpellProto()->Id, SPELLMOD_ATTACK_POWER, m_modifier.m_amount);
    }

    // UNIT_FIELD_RANGED_ATTACK_POWER_MULTIPLIER = multiplier - 1
    GetTarget()->HandleAttackPowerModifier(RANGED_AP_MODS, AP_MOD_PCT, m_modifier.m_amount, apply);
#endif
}

/********************************/
/***        DAMAGE BONUS      ***/
/********************************/
void Aura::HandleModDamageDone(bool apply, bool Real)
{
    Unit* target = GetTarget();

    // apply item specific bonuses for already equipped weapon
    if (Real)
    {
        if (Player* player = target->ToPlayer())
        {
            for (int i = 0; i < MAX_ATTACK; ++i)
            {
                if (Item* pItem = player->GetWeaponForAttack(WeaponAttackType(i), true, false))
                {
                    player->_ApplyWeaponDependentAuraDamageMod(pItem, WeaponAttackType(i), this, apply);
                }
            }
        }
    }

    // m_modifier.m_miscvalue is bitmask of spell schools
    // 1 ( 0-bit ) - normal school damage (SPELL_SCHOOL_MASK_NORMAL)
    // 126 - full bitmask all magic damages (SPELL_SCHOOL_MASK_MAGIC) including wands
    // 127 - full bitmask any damages
    //
    // mods must be applied base at equipped weapon class and subclass comparison
    // with spell->EquippedItemClass and  EquippedItemSubClassMask and EquippedItemInventoryTypeMask
    // m_modifier.m_miscvalue comparison with item generated damage types

    if ((m_modifier.m_miscvalue & SPELL_SCHOOL_MASK_NORMAL) != 0)
    {
        // apply generic physical damage bonuses including wand case
        if (GetSpellProto()->EquippedItemClass == -1 || target->GetTypeId() != TYPEID_PLAYER)
        {
            target->HandleStatModifier(UNIT_MOD_DAMAGE_PHYSICAL, TOTAL_VALUE, float(m_modifier.m_amount), apply);
        }
        else
        {
            // done in Player::_ApplyWeaponDependentAuraMods
        }

        if (target->GetTypeId() == TYPEID_PLAYER)
        {
            if (m_positive)
                target->ApplyModUInt32Value(PLAYER_FIELD_MOD_DAMAGE_DONE_POS, m_modifier.m_amount, apply);
            else
                target->ApplyModUInt32Value(PLAYER_FIELD_MOD_DAMAGE_DONE_NEG, m_modifier.m_amount, apply);
        }
    }

    // Skip non magic case for speedup
    if ((m_modifier.m_miscvalue & SPELL_SCHOOL_MASK_MAGIC) == 0)
        return;

    if (GetSpellProto()->EquippedItemClass != -1 || GetSpellProto()->EquippedItemInventoryTypeMask != 0)
    {
        // wand magic case (skip generic to all item spell bonuses)
        // done in Player::_ApplyWeaponDependentAuraMods

        // Skip item specific requirements for not wand magic damage
        return;
    }

    // Magic damage modifiers implemented in Unit::SpellDamageBonusDone
    // This information for client side use only
    if (target->GetTypeId() == TYPEID_PLAYER)
    {
        if (m_positive)
        {
            for (int i = SPELL_SCHOOL_HOLY; i < MAX_SPELL_SCHOOL; ++i)
            {
                if ((m_modifier.m_miscvalue & (1 << i)) != 0)
                    target->ApplyModUInt32Value(PLAYER_FIELD_MOD_DAMAGE_DONE_POS + i, m_modifier.m_amount, apply);
            }
        }
        else
        {
            for (int i = SPELL_SCHOOL_HOLY; i < MAX_SPELL_SCHOOL; ++i)
            {
                if ((m_modifier.m_miscvalue & (1 << i)) != 0)
                    target->ApplyModUInt32Value(PLAYER_FIELD_MOD_DAMAGE_DONE_NEG + i, m_modifier.m_amount, apply);
            }
        }
        Pet* pet = target->GetPet();
        if (pet)
            pet->UpdateAttackPowerAndDamage();
    }
}

void Aura::HandleModDamagePercentDone(bool apply, bool Real)
{
    DEBUG_FILTER_LOG(LOG_FILTER_SPELL_CAST, "AURA MOD DAMAGE type:%u negative:%u", m_modifier.m_miscvalue, m_positive ? 0 : 1);

    Unit* target = GetTarget();

    // apply item specific bonuses for already equipped weapon
    if (Real)
    {
        // while disarmed HandleAuraModDisarm has taken the weapon's bonuses off
        Player* player = target->ToPlayer();
        if (player && !target->HasFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_DISARMED))
        {
            for (int i = 0; i < MAX_ATTACK; ++i)
            {
                if (Item* pItem = player->GetWeaponForAttack(WeaponAttackType(i), true, false))
                {
                    player->_ApplyWeaponDependentAuraDamageMod(pItem, WeaponAttackType(i), this, apply);
                }
            }
        }
    }

    // m_modifier.m_miscvalue is bitmask of spell schools
    // 1 ( 0-bit ) - normal school damage (SPELL_SCHOOL_MASK_NORMAL)
    // 126 - full bitmask all magic damages (SPELL_SCHOOL_MASK_MAGIC) including wand
    // 127 - full bitmask any damages
    //
    // mods must be applied base at equipped weapon class and subclass comparison
    // with spell->EquippedItemClass and  EquippedItemSubClassMask and EquippedItemInventoryTypeMask
    // m_modifier.m_miscvalue comparison with item generated damage types

    if ((m_modifier.m_miscvalue & SPELL_SCHOOL_MASK_NORMAL) != 0)
    {
        // apply generic physical damage bonuses including wand case
        if (GetSpellProto()->EquippedItemClass == -1 || !target->IsPlayer())
        {
            target->HandleStatModifier(UNIT_MOD_DAMAGE_MAINHAND, TOTAL_PCT, m_modifier.m_amount, apply);
            target->HandleStatModifier(UNIT_MOD_DAMAGE_OFFHAND, TOTAL_PCT, m_modifier.m_amount, apply);
            target->HandleStatModifier(UNIT_MOD_DAMAGE_RANGED, TOTAL_PCT, m_modifier.m_amount, apply);

            // for show in client
            if (target->IsPlayer())
                target->ApplyModSignedFloatValue(PLAYER_FIELD_MOD_DAMAGE_DONE_PCT, m_modifier.m_amount / 100.0f, apply);
        }
        else
        {
            // done in Player::_ApplyWeaponDependentAuraMods
        }
    }

    // Skip non magic case for speedup
    if ((m_modifier.m_miscvalue & SPELL_SCHOOL_MASK_MAGIC) == 0)
        return;

    // skip item specific requirements
    if (GetSpellProto()->EquippedItemClass != -1 || GetSpellProto()->EquippedItemInventoryTypeMask != 0)
        return;

    // update display in client: as Tortoise shows it, added up and on every magic school
    if (target->IsPlayer())
        for (int i = SPELL_SCHOOL_HOLY; i < MAX_SPELL_SCHOOL; ++i)
            target->ApplyModSignedFloatValue(PLAYER_FIELD_MOD_DAMAGE_DONE_PCT + i, m_modifier.m_amount / 100.0f, apply);
}

void Aura::HandleModOffhandDamagePercent(bool apply, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    DEBUG_FILTER_LOG(LOG_FILTER_SPELL_CAST, "AURA MOD OFFHAND DAMAGE");

    GetTarget()->HandleStatModifier(UNIT_MOD_DAMAGE_OFFHAND, TOTAL_PCT, m_modifier.m_amount, apply);
}

/********************************/
/***        POWER COST        ***/
/********************************/

void Aura::HandleModPowerCostPCT(bool apply, bool Real)
{
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
    // spells required only Real aura add/remove
    if (!Real)
        return;

    float amount = m_modifier.m_amount / 100.0f;
    for (int i = 0; i < MAX_SPELL_SCHOOL; ++i)
        if (m_modifier.m_miscvalue & (1 << i))
            GetTarget()->SetFloatValue(UNIT_FIELD_POWER_COST_MULTIPLIER + i, GetTarget()->GetTotalAuraModifierByMiscMask(SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT, (1 << i)) / 100.0f);
#endif
}

void Aura::HandleModPowerCost(bool apply, bool Real)
{
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
    // spells required only Real aura add/remove
    if (!Real)
        return;

    for (int i = 0; i < MAX_SPELL_SCHOOL; ++i)
        if (m_modifier.m_miscvalue & (1 << i))
            GetTarget()->ApplyModInt32Value(UNIT_FIELD_POWER_COST_MODIFIER + i, m_modifier.m_amount, apply);
#endif
}

/*********************************************************/
/***                    OTHERS                         ***/
/*********************************************************/

void Aura::HandleReflectSpellsSchool(bool apply, bool Real)
{
    // all applied/removed only at real aura add/remove
    if (!Real)
        return;

    if (Unit* pCaster = GetCaster())
        if (Player* modOwner = pCaster->GetSpellModOwner())
            modOwner->ApplySpellMod(GetId(), SPELLMOD_RESIST_MISS_CHANCE, m_modifier.m_amount);
}

void Aura::HandleShapeshiftBoosts(bool apply)
{
    uint32 spellId1 = 0;
    uint32 spellId2 = 0;

    ShapeshiftForm form = ShapeshiftForm(GetModifier()->m_miscvalue);

    Unit* target = GetTarget();

    // the passive spells a form carries come from the class modules
    if (McmHookWanted(MCM_HOOK_SHAPESHIFT_SPELLS))
    {
        McmHookShapeshiftSpells hook;
        McmHookInit(hook, MCM_HOOK_SHAPESHIFT_SPELLS);
        hook.unit = target;
        hook.form = form;
        McmFireHook(hook);
        spellId1 = hook.spell1;
        spellId2 = hook.spell2;                             // applied and removed after spell1
    }

    if (apply)
    {
        if (spellId1)
            target->AddAura(spellId1, 0, target);
        if (spellId2)
            target->AddAura(spellId2, 0, target);

        if (target->GetTypeId() == TYPEID_PLAYER)
        {
            PlayerSpellMap const& sp_list = ((Player*)target)->GetSpellMap();
            for (auto const& itr : sp_list)
            {
                if (itr.second.state == PLAYERSPELL_REMOVED) continue;
                if (itr.first == spellId1 || itr.first == spellId2) continue;
                SpellEntry const* spellInfo = sSpellMgr.GetSpellEntry(itr.first);
                if (!spellInfo || !spellInfo->IsNeedCastSpellAtFormApply(form))
                    continue;
                target->CastSpell(target, itr.first, true, nullptr, this);
            }

            FireShapeshiftHook(MCM_HOOK_SHAPESHIFT_BOOSTED, target, this, form, apply, 0);

            // World of Warcraft Client Patch 1.7.0 (2005-09-13)
            // - Retaliation, Recklessness and Shield Wall will no longer be cancelled
            //   if you switch stances while the effect is active.
#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_6_1
            if (target->GetClass() == CLASS_WARRIOR)
            {
                Unit::SpellAuraHolderMap& tAuras = target->GetSpellAuraHolderMap();
                for (Unit::SpellAuraHolderMap::iterator itr = tAuras.begin(); itr != tAuras.end();)
                {
                    if (!itr->second->IsPassive() && itr->second->GetSpellProto()->GetErrorAtShapeshiftedCast(form) != SPELL_CAST_OK)
                    {
                        target->RemoveAurasDueToSpell(itr->second->GetId());
                        itr = tAuras.begin();
                    }
                    else
                        ++itr;
                }
            }
#endif
        }
    }
    else
    {
        if (spellId1)
            target->RemoveAurasDueToSpell(spellId1);
        if (spellId2)
            target->RemoveAurasDueToSpell(spellId2);

        Unit::SpellAuraHolderMap& tAuras = target->GetSpellAuraHolderMap();
        for (Unit::SpellAuraHolderMap::iterator itr = tAuras.begin(); itr != tAuras.end();)
        {
            if (itr->second->IsRemovedOnShapeLost())
            {
                target->RemoveAurasDueToSpell(itr->second->GetId());
                itr = tAuras.begin();
            }
            else
                ++itr;
        }

        // Interrupt current shape specific spells
        for (uint32 i = CURRENT_MELEE_SPELL; i < CURRENT_MAX_SPELL; ++i)
            if (Spell* spell = target->GetCurrentSpell(CurrentSpellTypes(i)))
                if (spell->m_spellInfo->IsRemovedOnShapeLostSpell())
                    target->InterruptSpell(CurrentSpellTypes(i), false);
    }

    // Effects like Elemental Sharpening Stone should not apply in cat and bear form.
    if (target->IsPlayer() && IsAttackSpeedOverridenForm(form))
    {
        for (int i = 0; i < MAX_ATTACK; ++i)
        {
            if (Item* pItem = ((Player*)target)->GetWeaponForAttack(WeaponAttackType(i), true, false))
            {
                auto const& auraCritList = target->GetAurasByType(SPELL_AURA_MOD_CRIT_PERCENT);
                for (const auto itr : auraCritList)
                    ((Player*)target)->_ApplyWeaponDependentAuraCritMod(pItem, WeaponAttackType(i), itr, !apply);
            }
        }
    }
}

void Aura::HandleAuraEmpathy(bool apply, bool /*Real*/)
{
    Unit* target = GetTarget();

    target->ApplyModUInt32Value(UNIT_DYNAMIC_FLAGS, UNIT_DYNFLAG_SPECIALINFO, apply);

    if (apply)
    {
        if (Player* pPlayerCaster = ToPlayer(GetCaster()))
        {
            UpdateData newData;
            target->BuildValuesUpdateBlockForPlayerWithFlags(newData, pPlayerCaster, UpdateFieldFlags(UF_FLAG_SPECIAL_INFO | UF_FLAG_DYNAMIC));
            if (newData.HasData())
                newData.Send(pPlayerCaster->GetSession());
        }
    }
}

void Aura::HandleAuraUntrackable(bool apply, bool /*Real*/)
{
    if (apply)
        GetTarget()->SetByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_UNTRACKABLE);
    else
        GetTarget()->RemoveByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_UNTRACKABLE);
}

void Aura::HandleAuraModPacify(bool apply, bool /*Real*/)
{
    if (apply)
        GetTarget()->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PACIFIED);
    else
        GetTarget()->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PACIFIED);
}

void Aura::HandleAuraModPacifyAndSilence(bool apply, bool Real)
{
    HandleAuraModPacify(apply, Real);
    HandleAuraModSilence(apply, Real);
}

void Aura::HandleAuraGhost(bool apply, bool /*Real*/)
{
    Unit* pTarget = GetTarget();
    Player* pPlayer = pTarget->ToPlayer();

    if (apply)
    {
        GetTarget()->SetByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_GHOST);
        if (pPlayer)
            GetTarget()->SetFlag(PLAYER_FLAGS, PLAYER_FLAGS_GHOST);
    }
    else
    {
        GetTarget()->RemoveByteFlag(UNIT_FIELD_BYTES_1, UNIT_BYTES_1_OFFSET_VIS_FLAG, UNIT_VIS_FLAGS_GHOST);
        if (pPlayer)
            GetTarget()->RemoveFlag(PLAYER_FLAGS, PLAYER_FLAGS_GHOST);
    }

    if (pPlayer && pPlayer->GetGroup())
        pPlayer->SetGroupUpdateFlag(GROUP_UPDATE_FLAG_STATUS);
}

void Aura::HandleShieldBlockValue(bool apply, bool /*Real*/)
{
    BaseModType modType = FLAT_MOD;
    if (m_modifier.m_auraname == SPELL_AURA_MOD_SHIELD_BLOCKVALUE_PCT)
        modType = PCT_MOD;

    if (GetTarget()->GetTypeId() == TYPEID_PLAYER)
        ((Player*)GetTarget())->HandleBaseModValue(SHIELD_BLOCK_VALUE, modType, m_modifier.m_amount, apply);
}

void Aura::HandleAuraRetainComboPoints(bool apply, bool Real)
{
    // spells required only Real aura add/remove
    if (!Real)
        return;

    if (GetTarget()->GetTypeId() != TYPEID_PLAYER)
        return;

    Player* target = (Player*)GetTarget();

    // combo points was added in SPELL_EFFECT_ADD_COMBO_POINTS handler
    // remove only if aura expire by time (in case combo points amount change aura removed without combo points lost)
    if (!apply && m_removeMode == AURA_REMOVE_BY_EXPIRE && target->GetComboTargetGuid())
        if (Unit* unit = ObjectAccessor::GetUnit(*GetTarget(), target->GetComboTargetGuid()))
            target->AddComboPoints(unit, -m_modifier.m_amount);
}

void Aura::HandleModUnattackable(bool Apply, bool Real)
{
    if (Real && Apply)
    {
        GetTarget()->CombatStop();
        GetTarget()->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_INVULNERABILITY_BUFF_CANCELS);
    }
    GetTarget()->ApplyModFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NON_ATTACKABLE_2, Apply);
}

void Aura::HandleSpiritOfRedemption(bool /*apply*/, bool /*Real*/)
{
}

void Aura::HandleAuraAoeCharm(bool apply, bool real)
{
    if (!real)
        return;
    if (GetAuraScript() && GetAuraScript()->IsAoeCharm(this))
        HandleModCharm(apply, real);
}

void Aura::HandleSchoolAbsorb(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit* caster = GetCaster();
    if (!caster)
        return;

    Unit* target = GetTarget();
    SpellEntry const* spellProto = GetSpellProto();
    if (apply)
    {
        // prevent double apply bonuses
        if (target->GetTypeId() != TYPEID_PLAYER || !((Player*)target)->GetSession()->PlayerLoading())
        {
            float DoneActualBenefit = 0.0f;
            DoneActualBenefit = FireAuraFormula(MCM_HOOK_ABSORB_BONUS, this, caster, GetTarget(), DoneActualBenefit);

            DoneActualBenefit *= caster->CalculateLevelPenalty(GetSpellProto());

            m_modifier.m_amount += std::trunc(DoneActualBenefit);

            m_modifier.m_amount = std::trunc(m_modifier.m_amount);
        }
    }
}

void Aura::PeriodicTick(SpellEntry const* sProto, AuraType auraType, uint32 data)
{
    Unit* target = GetTarget();
    SpellEntry const* spellProto = sProto ? sProto : GetSpellProto();
    AuraType const aura_type = sProto ? auraType : m_modifier.m_auraname;

    if (!sProto)
        if (AuraScript* script = GetAuraScript())
            script->OnPeriodicTick(this);

    switch (aura_type)
    {
        case SPELL_AURA_PERIODIC_DAMAGE:
        case SPELL_AURA_PERIODIC_DAMAGE_PERCENT:
        {
            // don't damage target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            Unit* pCaster = GetCaster();
            if (!pCaster)
                return;

            if (spellProto->Effect[GetEffIndex()] == SPELL_EFFECT_PERSISTENT_AREA_AURA)
            {
                // a tick that misses says nothing to the client
                if (pCaster->SpellHitResult(target, spellProto, GetEffIndex(), false) != SPELL_MISS_NONE)
                    return;
            }

            // Check for immune (not use charges)
            if (target->IsImmuneToDamage(spellProto->GetSpellSchoolMask(), spellProto))
            {
                pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                return;
            }

            uint32 absorb = 0;
            int32 resist = 0;
            float fdamage;
            CleanDamage cleanDamage = CleanDamage(0, BASE_ATTACK, MELEE_HIT_NORMAL, 0, 0);

            if (sProto)
            {
                if (auraType == SPELL_AURA_PERIODIC_DAMAGE)
                    fdamage = data;
                else
                    fdamage = std::trunc(target->GetMaxHealth() * data / 100);
            }
            else
            {
                if (m_modifier.m_auraname == SPELL_AURA_PERIODIC_DAMAGE)
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_9_4
                    fdamage = (m_modifier.m_amount > 0 ? m_modifier.m_amount : 0);
#else
                    fdamage = CalculateDotDamage();
#endif
                else
                    fdamage = std::trunc(target->GetMaxHealth() * (m_modifier.m_amount > 0 ? m_modifier.m_amount : 0) / 100);
            }

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, fdamage);

            fdamage = FireAuraFormula(MCM_HOOK_PERIODIC_BASE_DAMAGE, this, pCaster, target, fdamage);

            if (GetAuraScript())
            {
                GetAuraScript()->OnPeriodicDamageCalculateAmount(this, fdamage);
                fdamage = float(rand_ditheru(std::max(fdamage, 0.0f)));   // Tortoise dithers the tick before the taken bonuses
            }

            // SpellDamageBonus for magic spells
            if (spellProto->DmgClass == SPELL_DAMAGE_CLASS_NONE || spellProto->DmgClass == SPELL_DAMAGE_CLASS_MAGIC)
                fdamage = target->SpellDamageBonusTaken(pCaster, spellProto, GetEffIndex(), fdamage, DOT, GetStackAmount());
            // MeleeDamagebonus for weapon based spells
            else
            {
                WeaponAttackType attackType = spellProto->GetWeaponAttackType();
                fdamage = target->MeleeDamageBonusTaken(pCaster, fdamage, attackType, spellProto, GetEffIndex(), DOT, GetStackAmount());
            }

            uint32 pdamage = rand_ditheru(fdamage);
            uint32 const originalDamage = pdamage;

            target->CalculateDamageAbsorbAndResist(pCaster, spellProto->GetSpellSchoolMask(), DOT, pdamage, &absorb, &resist, spellProto);

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s attacked %s for %u dmg inflicted by %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), pdamage, GetId());

            pCaster->DealDamageMods(target, pdamage, &absorb);

            // Set trigger flag
            uint32 procAttacker = PROC_FLAG_DEAL_HARMFUL_PERIODIC;
            uint32 procVictim   = PROC_FLAG_TAKE_HARMFUL_PERIODIC;

            uint32 const bonus = (resist < 0 ? uint32(std::abs(resist)) : 0);
            pdamage += bonus;
            uint32 const malus = (resist > 0 ? (absorb + uint32(resist)) : absorb);
            pdamage = (pdamage <= malus ? 0 : (pdamage - malus));

            SpellPeriodicAuraLogInfo pInfo(this, pdamage, absorb, resist, 0.0f);
            target->SendPeriodicAuraLog(&pInfo, sProto ? auraType : SPELL_AURA_NONE);

            if (pdamage)
                procVictim |= PROC_FLAG_TAKEN_ANY_DAMAGE;

            pCaster->ProcDamageAndSpell(ProcSystemArguments(target, procAttacker, procVictim, PROC_EX_NORMAL_HIT, pdamage, originalDamage, BASE_ATTACK, spellProto));

            cleanDamage.absorb = absorb;
            cleanDamage.resist = resist;

            bool addThreat = true;
            if (GetAuraScript())
                GetAuraScript()->OnPeriodicDamageBeforeDeal(this, pdamage, &cleanDamage, addThreat);

            uint32 const dealtDamage = addThreat ?
                pCaster->DealDamage(target, pdamage, &cleanDamage, DOT, spellProto->GetSpellSchoolMask(), spellProto, true, nullptr, GetHolder()->IsReflected()) :
                pCaster->DealDamageWithoutThreat(target, pdamage, &cleanDamage, DOT, spellProto->GetSpellSchoolMask(), spellProto, true, nullptr, GetHolder()->IsReflected());

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicDamageAfterDeal(this, dealtDamage, &cleanDamage);
            break;
        }
        case SPELL_AURA_PERIODIC_LEECH:
        case SPELL_AURA_PERIODIC_HEALTH_FUNNEL:
        {
            // don't damage target if not alive, possible death persistent effects
            if (!target->IsInWorld() || !target->IsAlive())
                return;

            Unit* pCaster = GetCaster();
            if (!pCaster)
                return;

            if (!pCaster->IsInWorld() || !pCaster->IsAlive())
                return;

            if (spellProto->Effect[GetEffIndex()] == SPELL_EFFECT_PERSISTENT_AREA_AURA)
            {
                // a tick that misses says nothing to the client
                if (pCaster->SpellHitResult(target, spellProto, GetEffIndex(), false) != SPELL_MISS_NONE)
                    return;
            }

            // Check for immune
            if (target->IsImmuneToDamage(spellProto->GetSpellSchoolMask(), spellProto))
            {
                pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                return;
            }

            uint32 absorb = 0;
            int32 resist = 0;
            CleanDamage cleanDamage =  CleanDamage(0, BASE_ATTACK, MELEE_HIT_NORMAL, 0, 0);

            float fdamage = rand_ditheru(m_modifier.m_amount > 0 ? m_modifier.m_amount : 0);

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, fdamage);

            uint32 pdamage = target->SpellDamageBonusTaken(pCaster, spellProto, GetEffIndex(), fdamage, DOT, GetStackAmount());
            uint32 const originalDamage = pdamage;

            target->CalculateDamageAbsorbAndResist(pCaster, spellProto->GetSpellSchoolMask(), DOT, pdamage, &absorb, &resist, spellProto);

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s health leech of %s for %u dmg inflicted by %u abs is %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), pdamage, GetId(), absorb);

            pCaster->DealDamageMods(target, pdamage, &absorb);

            pCaster->SendSpellNonMeleeDamageLog(target, GetId(), pdamage, spellProto->GetSpellSchoolMask(), absorb, resist, true, 0);

            float multiplier = spellProto->EffectMultipleValue[GetEffIndex()] > 0 ? spellProto->EffectMultipleValue[GetEffIndex()] : 1;

            // Set trigger flag
            uint32 procAttacker = PROC_FLAG_DEAL_HARMFUL_PERIODIC;
            uint32 procVictim   = PROC_FLAG_TAKE_HARMFUL_PERIODIC;

            uint32 const bonus = (resist < 0 ? uint32(std::abs(resist)) : 0);
            pdamage += bonus;
            uint32 const malus = (resist > 0 ? (absorb + uint32(resist)) : absorb);
            pdamage = (pdamage <= malus ? 0 : (pdamage - malus));

            pdamage = std::min(pdamage, target->GetHealth());

            if (pdamage)
                procVictim |= PROC_FLAG_TAKEN_ANY_DAMAGE;

            cleanDamage.absorb = absorb;
            cleanDamage.resist = resist;

            pCaster->ProcDamageAndSpell(ProcSystemArguments(target, procAttacker, procVictim, PROC_EX_NORMAL_HIT, pdamage, originalDamage, BASE_ATTACK, spellProto));
            int32 new_damage = pCaster->DealDamage(target, pdamage, &cleanDamage, DOT, spellProto->GetSpellSchoolMask(), spellProto, false, nullptr, GetHolder()->IsReflected());

            if (!target->IsAlive() && pCaster->IsNonMeleeSpellCasted(false))
                for (uint32 i = CURRENT_FIRST_NON_MELEE_SPELL; i < CURRENT_MAX_SPELL; ++i)
                    if (Spell* spell = pCaster->GetCurrentSpell(CurrentSpellTypes(i)))
                        if (spell->m_spellInfo->Id == GetId())
                            spell->cancel();

            if (Player* modOwner = pCaster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetId(), SPELLMOD_MULTIPLE_VALUE, multiplier);

            uint32 heal = int32(new_damage * multiplier);

            int32 gain = pCaster->DealHeal(pCaster, heal, spellProto);
            pCaster->GetHostileRefManager().threatAssist(pCaster, gain * 0.5f * sSpellMgr.GetSpellThreatMultiplier(spellProto), spellProto);
            break;
        }
        case SPELL_AURA_PERIODIC_HEAL:
        case SPELL_AURA_OBS_MOD_HEALTH:
        {
            // don't heal target if not alive, mostly death persistent effects from items
            if (!target->IsAlive())
                return;

            Unit* pCaster = GetCaster();
            if (!pCaster)
                return;

            // heal for caster damage (must be alive)
            if (target != pCaster && (spellProto->Extra & SPELL_EXTRA_ENDS_WITH_CASTER) && !pCaster->IsAlive())
                return;

            if (target->IsImmuneToSchool(spellProto, (1 << GetEffIndex())))
            {
                pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                return;
            }

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_10_2
            // Ignore non positive values (can be result apply spellmods to aura damage).
            float amount = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;
#else
            // Before 1.11 the heal bonuses were calculated each tick, not upon initial cast.
            float amount;
            if (aura_type == SPELL_AURA_PERIODIC_HEAL)
            {
                float intAmount = pCaster->SpellHealingBonusDone(target, GetSpellProto(), GetEffIndex(), m_modifier.m_amount, DOT, GetStackAmount());
                amount = intAmount > 0 ? intAmount : 0;
            }
            else
                amount = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;
#endif

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, amount);

            float fdamage;
            if (m_modifier.m_auraname == SPELL_AURA_OBS_MOD_HEALTH)
                fdamage = target->GetMaxHealth() * amount / 100;
            else
                fdamage = float(rand_ditheru(amount));

            uint32 pdamage = rand_ditheru(target->SpellHealingBonusTaken(pCaster, spellProto, GetEffIndex(), fdamage, DOT, GetStackAmount()));

            for (auto const& itr : pCaster->GetSpellAuraHolderMap())
            {
                SpellAuraHolder* modHolder = itr.second;
                if (!modHolder || modHolder->IsDeleted() || !modHolder->GetAuraScript())
                    continue;

                for (int32 i = 0; i < MAX_EFFECT_INDEX; ++i)
                    if (Aura* modifierAura = modHolder->GetAuraByEffectIndex(SpellEffectIndex(i)))
                        modHolder->GetAuraScript()->OnPeriodicHealingBonus(this, modifierAura, pCaster, target, pdamage);
            }

            // Don't heal target if it is already at max health. We still need
            // to do procs on the tick, however
            if (target->GetHealth() == target->GetMaxHealth())
            {
                uint32 procAttacker = PROC_FLAG_DEAL_HARMFUL_PERIODIC;
                uint32 procVictim = PROC_FLAG_TAKE_HARMFUL_PERIODIC;
                uint32 procEx = PROC_EX_NORMAL_HIT | PROC_EX_PERIODIC_POSITIVE;
                pCaster->ProcDamageAndSpell(ProcSystemArguments(target, procAttacker, procVictim, procEx, 1, pdamage, BASE_ATTACK, spellProto));
                return;
            }

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s heal of %s for %u health inflicted by %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), pdamage, GetId());

            int32 gain = target->ModifyHealth(pdamage);
            SpellPeriodicAuraLogInfo pInfo(this, pdamage, 0, 0, 0.0f);
            target->SendPeriodicAuraLog(&pInfo);

            // Set trigger flag
            uint32 procAttacker = PROC_FLAG_DEAL_HARMFUL_PERIODIC;
            uint32 procVictim   = PROC_FLAG_TAKE_HARMFUL_PERIODIC;
            uint32 procEx = PROC_EX_NORMAL_HIT | PROC_EX_PERIODIC_POSITIVE;
            pCaster->ProcDamageAndSpell(ProcSystemArguments(target, procAttacker, procVictim, procEx, gain, pdamage, BASE_ATTACK, spellProto));

            target->GetHostileRefManager().threatAssist(pCaster, float(gain) * 0.5f * sSpellMgr.GetSpellThreatMultiplier(spellProto), spellProto);

            // heal for caster damage, warlock's health funnel already cost hps
            if (target != pCaster && (spellProto->Extra & SPELL_EXTRA_ENDS_WITH_CASTER) &&
                FireAuraFormula(MCM_HOOK_PERIODIC_HEAL_COST, this, pCaster, target, 1.0f) != 0.0f)
            {
                uint32 dmg = spellProto->manaPerSecond;
                if (pCaster->GetHealth() <= dmg && pCaster->GetTypeId() == TYPEID_PLAYER)
                {
                    pCaster->RemoveAurasDueToSpell(GetId());

                    // finish current generic/channeling spells, don't affect autorepeat
                    pCaster->FinishSpell(CURRENT_GENERIC_SPELL);
                    pCaster->FinishSpell(CURRENT_CHANNELED_SPELL);
                }
                else
                {
                    uint32 damage = gain;
                    uint32 absorb = 0;
                    pCaster->DealDamageMods(pCaster, damage, &absorb);
                    pCaster->SendSpellNonMeleeDamageLog(pCaster, GetId(), damage, spellProto->GetSpellSchoolMask(), absorb, 0, true, 0, false);

                    CleanDamage cleanDamage =  CleanDamage(0, BASE_ATTACK, MELEE_HIT_NORMAL, absorb, 0);
                    pCaster->DealDamage(pCaster, damage, &cleanDamage, NODAMAGE, spellProto->GetSpellSchoolMask(), spellProto, true);
                }
            }
            break;
        }
        case SPELL_AURA_PERIODIC_MANA_LEECH:
        {
            // don't damage target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            if (m_modifier.m_miscvalue < 0 || m_modifier.m_miscvalue >= MAX_POWERS)
                return;

            Powers power = Powers(m_modifier.m_miscvalue);

            // power type might have changed between aura applying and tick (druid's shapeshift)
            if (target->GetPowerType() != power)
                return;

            Unit* pCaster = GetCaster();
            if (!pCaster)
                return;

            if (!pCaster->IsAlive())
                return;

            if (spellProto->Effect[GetEffIndex()] == SPELL_EFFECT_PERSISTENT_AREA_AURA)
            {
                // a tick that misses says nothing to the client
                if (pCaster->SpellHitResult(target, spellProto, GetEffIndex(), false) != SPELL_MISS_NONE)
                    return;
            }

            // Check for immune (not use charges)
            if (target->IsImmuneToDamage(spellProto->GetSpellSchoolMask(), spellProto))
            {
                pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                return;
            }

            // ignore non positive values (can be result apply spellmods to aura damage
            float fdamage = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, fdamage);

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s power leech of %s for %g dmg inflicted by %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), fdamage, GetId());

            int32 drain_amount = target->GetPower(power) > fdamage ? fdamage : target->GetPower(power);

            target->ModifyPower(power, -drain_amount);

            float gain_multiplier = 0;

            if (pCaster->GetMaxPower(power) > 0)
            {
                gain_multiplier = spellProto->EffectMultipleValue[GetEffIndex()];

                if (Player* modOwner = pCaster->GetSpellModOwner())
                    modOwner->ApplySpellMod(GetId(), SPELLMOD_MULTIPLE_VALUE, gain_multiplier);
            }

            SpellPeriodicAuraLogInfo pInfo(this, drain_amount, 0, 0, gain_multiplier);
            target->SendPeriodicAuraLog(&pInfo);

            int32 gain_amount = int32(drain_amount * gain_multiplier);

            if (gain_amount)
            {
                float threat = pCaster->ModifyPower(power, gain_amount) * sSpellMgr.GetSpellThreatMultiplier(spellProto);
                threat *= 0.5; // Mana Drain
                target->AddThreat(pCaster, threat, false, spellProto->GetSpellSchoolMask(), spellProto);
            }
            if (McmHookWanted(MCM_HOOK_MANA_LEECHED))
            {
                McmHookManaLeeched hook;
                McmHookInit(hook, MCM_HOOK_MANA_LEECHED);
                hook.caster = pCaster;
                McmFireHook(hook);
                if (hook.damageSpell)
                    PeriodicTick(static_cast<SpellEntry const*>(hook.damageSpell), SPELL_AURA_PERIODIC_DAMAGE, drain_amount * hook.damageShare);
            }

            target->RemoveAurasWithInterruptFlags(AURA_INTERRUPT_DAMAGE_CANCELS);
            break;
        }
        case SPELL_AURA_PERIODIC_ENERGIZE:
        {
            // don't energize target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            Unit* pCaster = GetCaster();

            if (pCaster)
            {
                if (target->IsImmuneToSchool(spellProto, (1 << GetEffIndex())))
                {
                    pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                    return;
                }
            }

            if (m_modifier.m_miscvalue < 0 || m_modifier.m_miscvalue >= MAX_POWERS)
                break;

            Powers power = Powers(m_modifier.m_miscvalue);

            if (target->GetMaxPower(power) == 0)
                break;

            // ignore non positive values (can be result apply spellmods to aura damage
            float fdamage = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, fdamage);

            fdamage = float(rand_ditheru(fdamage));

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s energize %s for %g dmg inflicted by %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), fdamage, GetId());

            SpellPeriodicAuraLogInfo pInfo(this, fdamage, 0, 0, 0.0f);
            target->SendPeriodicAuraLog(&pInfo);

            int32 gain = target->ModifyPower(power, fdamage);

            // 1.9 - Mana regeneration over time will no longer generate threat.
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_8_4
            if (pCaster && power != POWER_MANA && power != POWER_HAPPINESS)
#else
            if (pCaster && power != POWER_HAPPINESS)
#endif
                target->GetHostileRefManager().threatAssist(pCaster, float(gain) * 0.5f * sSpellMgr.GetSpellThreatMultiplier(spellProto), spellProto);

            break;
        }
        case SPELL_AURA_OBS_MOD_MANA:
        {
            // don't energize target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            Unit* pCaster = GetCaster();

            if (pCaster)
            {
                if (target->IsImmuneToSchool(spellProto, (1 << GetEffIndex())))
                {
                    pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                    return;
                }
            }

            if (target->GetMaxPower(POWER_MANA) == 0)
                break;

            // ignore non positive values (can be result apply spellmods to aura damage
            float amount = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, amount);

            uint32 pdamage = uint32(target->GetMaxPower(POWER_MANA) * amount / 100);

            DETAIL_FILTER_LOG(LOG_FILTER_PERIODIC_AFFECTS, "PeriodicTick: %s energize %s for %u mana inflicted by %u",
                              GetCasterGuid().GetString().c_str(), target->GetGuidStr().c_str(), pdamage, GetId());

            SpellPeriodicAuraLogInfo pInfo(this, pdamage, 0, 0, 0.0f);
            target->SendPeriodicAuraLog(&pInfo);

            int32 gain = target->ModifyPower(POWER_MANA, pdamage);

            if (pCaster)
                target->GetHostileRefManager().threatAssist(pCaster, float(gain) * 0.5f * sSpellMgr.GetSpellThreatMultiplier(spellProto), spellProto);
            break;
        }
        case SPELL_AURA_POWER_BURN_MANA:
        {
            // don't mana burn target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            Unit* pCaster = GetCaster();
            if (!pCaster)
                return;

            // Check for immune (not use charges)
            if (target->IsImmuneToDamage(spellProto->GetSpellSchoolMask(), spellProto))
            {
                pCaster->SendSpellOrDamageImmune(target, spellProto->Id, true);
                return;
            }

            Powers powerType = Powers(m_modifier.m_miscvalue);

            if (!target->IsAlive() || target->GetPowerType() != powerType)
                return;

            float fdamage = m_modifier.m_amount > 0 ? m_modifier.m_amount : 0;

            if (GetAuraScript())
                GetAuraScript()->OnPeriodicCalculateAmount(this, fdamage);

            uint32 gain = uint32(-target->ModifyPower(powerType, -rand_dither(fdamage)));

            gain = uint32(gain * spellProto->EffectMultipleValue[GetEffIndex()]);

            // maybe has to be sent different to client, but not by SMSG_PERIODICAURALOG
            SpellNonMeleeDamage damageInfo(pCaster, target, spellProto->Id, SpellSchools(spellProto->School));
            damageInfo.periodicLog = true;
            damageInfo.reflected = GetHolder()->IsReflected();

            bool isCrit = pCaster->IsSpellCrit(damageInfo.target, spellProto, GetSchoolMask(damageInfo.school), BASE_ATTACK);
            pCaster->CalculateSpellDamage(&damageInfo, gain, spellProto, GetEffIndex(), BASE_ATTACK, nullptr, isCrit);

            uint32 const originalDamage = damageInfo.damage;

            damageInfo.target->CalculateAbsorbResistBlock(pCaster, &damageInfo, spellProto);

            pCaster->DealDamageMods(damageInfo.target, damageInfo.damage, &damageInfo.absorb);

            pCaster->SendSpellNonMeleeDamageLog(&damageInfo);

            // Set trigger flag
            uint32 procAttacker = PROC_FLAG_DEAL_HARMFUL_PERIODIC;
            uint32 procVictim   = PROC_FLAG_TAKE_HARMFUL_PERIODIC;
            uint32 procEx       = CreateProcExtendMask(&damageInfo, SPELL_MISS_NONE);
            if (damageInfo.damage)
                procVictim |= PROC_FLAG_TAKEN_ANY_DAMAGE;

            pCaster->ProcDamageAndSpell(ProcSystemArguments(damageInfo.target, procAttacker, procVictim, procEx, damageInfo.damage, originalDamage, BASE_ATTACK, spellProto));

            pCaster->DealSpellDamage(&damageInfo, true);
            break;
        }
        case SPELL_AURA_MOD_POWER_REGEN:
        {
            // don't energize target if not alive, possible death persistent effects
            if (!target->IsAlive())
                return;

            Powers pt = target->GetPowerType();
            if (int32(pt) != m_modifier.m_miscvalue)
                return;

            // Anger Management
            // amount = 1+ 16 = 17 = 3,4*5 = 10,2*5/3
            // so 17 is rounded amount for 5 sec tick grow ~ 1 range grow in 3 sec
            if (pt == POWER_RAGE)
                target->ModifyPower(pt, m_modifier.m_amount * 3 / 5);
            break;
        }
        // Here tick dummy auras
        case SPELL_AURA_DUMMY:                              // some spells have dummy aura
        {
            PeriodicDummyTick();
            break;
        }
        case SPELL_AURA_PERIODIC_TRIGGER_SPELL:
        {
            TriggerSpell();
            break;
        }
        default:
            break;
    }

    if (GetAuraScript())
        GetAuraScript()->OnPeriodicTickEnd(this);
    else if (McmWorldHooks const* mcm = McmGetWorldHooks())
        if (mcm->auraEvent)
            mcm->auraEvent(this, 3);
}

void Aura::PeriodicDummyTick()
{
    if (GetAuraScript())
        GetAuraScript()->OnPeriodicDummy(this);
}

void Aura::HandlePreventFleeing(bool apply, bool Real)
{
    if (!Real)
        return;

    Unit::AuraList const& fearAuras = GetTarget()->GetAurasByType(SPELL_AURA_MOD_FEAR);
    if (fearAuras.empty())
    {
        // Units may be feared without spell (Creature::DoFleeToGetAssistance)
        if (GetTarget()->GetTypeId() == TYPEID_UNIT)
            if (GetTarget()->GetMotionMaster()->GetCurrentMovementGeneratorType() == FLEEING_MOTION_TYPE ||
                    GetTarget()->GetMotionMaster()->GetCurrentMovementGeneratorType() == ASSISTANCE_MOTION_TYPE ||
                    GetTarget()->GetMotionMaster()->GetCurrentMovementGeneratorType() == ASSISTANCE_DISTRACT_MOTION_TYPE ||
                    GetTarget()->GetMotionMaster()->GetCurrentMovementGeneratorType() == TIMED_FLEEING_MOTION_TYPE)
                GetTarget()->GetMotionMaster()->MovementExpired(false);
    }
    else
    {
        if (apply)
            GetTarget()->SetFeared(false, fearAuras.front()->GetCasterGuid());
        else
            GetTarget()->SetFeared(true, fearAuras.front()->GetCasterGuid(), fearAuras.front()->GetId());
    }
}

void Aura::HandleManaShield(bool apply, bool Real)
{
    if (!Real)
        return;

    // prevent double apply bonuses
    if (apply && (GetTarget()->GetTypeId() != TYPEID_PLAYER || !((Player*)GetTarget())->GetSession()->PlayerLoading()))
    {
        if (Unit* caster = GetCaster())
        {
            float DoneActualBenefit = 0.0f;

            // Mana Shield
            // 0% coeff in vanilla (changed patch 2.4.0)
            // if (GetSpellProto()->IsFitToFamily<SPELLFAMILY_MAGE, CF_MAGE_MANA_SHIELD>())
            //    DoneActualBenefit = caster->SpellBaseDamageBonusDone(GetSpellSchoolMask(GetSpellProto())) * 0.5f;

            // DoneActualBenefit *= caster->CalculateLevelPenalty(GetSpellProto());

            m_modifier.m_amount = std::trunc(m_modifier.m_amount + DoneActualBenefit);
        }
    }
}

bool Aura::IsLastAuraOnHolder()
{
    for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
        if (i != GetEffIndex() && GetHolder()->m_auras[i])
            return false;
    return true;
}

SpellAuraHolder::SpellAuraHolder(SpellEntry const* spellproto, Unit* target, Unit* caster, Item *castItem, WorldObject* pRealCaster) :
    m_spellProto(spellproto), m_auraScript(sScriptMgr.GetAuraScript(spellproto)), m_target(target), m_castItemGuid(castItem ? castItem->GetObjectGuid() : ObjectGuid()),
    m_auraSlot(MAX_AURAS), m_auraLevel(1), m_procCharges(0),
    m_stackAmount(1), m_removeMode(AURA_REMOVE_BY_DEFAULT), m_AuraDRGroup(DIMINISHING_NONE), m_timeCla(1000),
    m_permanent(false), m_isRemovedOnShapeLost(true), m_deleted(false), m_in_use(0),
    m_visibleSlotLimitAffected(false), m_visibleSlotLimitScore(0), _heartBeatRandValue(0), _pveHeartBeatData(nullptr),
    m_spellTriggered(false), m_isReflected(false), m_addedBySpell(false), m_AuraDRLevel(DIMINISHING_LEVEL_1)
{
    MANGOS_ASSERT(target);
    MANGOS_ASSERT(spellproto && spellproto == sSpellMgr.GetSpellEntry(spellproto->Id) && "`info` must be pointer to a sSpellMgr element");

    if (!caster)
        m_casterGuid = target->GetObjectGuid();
    else
    {
        // remove this assert when not unit casters will be supported
        MANGOS_ASSERT(caster->IsType(TYPEMASK_UNIT));
        m_casterGuid = caster->GetObjectGuid();
    }

    if (pRealCaster)
        m_realCasterGuid = pRealCaster->GetObjectGuid();
    else
        m_realCasterGuid = m_casterGuid;

    m_applyTime      = time(nullptr);
    m_isPassive      = IsPassiveSpell(GetId()) || (spellproto->Attributes == SPELL_ATTR_DO_NOT_DISPLAY && spellproto->DurationIndex == 21);
    m_isDeathPersist = spellproto->IsDeathPersistentSpell();
    m_isDungeonDeathPersist = spellproto->IsDeathPersistentDungeonSpell();
    m_isSingleTarget = spellproto->HasSingleTargetAura();
    m_procCharges    = spellproto->procCharges;
    m_isChanneled    = spellproto->IsChanneledSpell();

    m_isRemovedOnShapeLost = m_casterGuid == m_target->GetObjectGuid() && m_spellProto->IsRemovedOnShapeLostSpell();

    Unit* unitCaster = caster && caster->IsType(TYPEMASK_UNIT) ? (Unit*)caster : nullptr;

    m_duration = m_maxDuration = spellproto->CalculateDuration(unitCaster, target, m_auraScript);

    if (m_maxDuration > 0)
    {
        if (uint32 const mechanicMask = spellproto->GetAllSpellMechanicMask())
        {
            for (auto const aura : target->GetAurasByType(SPELL_AURA_MOD_MECHANIC_DURATION))
            {
                uint32 const mechanic = aura->GetModifier()->m_miscvalue;
                if (mechanic && (mechanicMask & (1 << (mechanic - 1))))
                    m_maxDuration = std::max<int32>(0, m_maxDuration + m_maxDuration * aura->GetModifier()->m_amount / 100);
            }
            m_duration = m_maxDuration;
        }
    }

    // Checking visual because of The Green Tower shield equip effect and Natural Shapeshifter talent.
    if (m_maxDuration == -1 || (m_isPassive && (spellproto->DurationIndex == 0 || !spellproto->SpellVisual)))
        m_permanent = true;

    // Fixes how very short duration buffs are displayed in the combat log
    // For example: Crowd-control immunity from PvP Trinket.
    else if (m_maxDuration < 200)
    {
        m_duration = 300;
        m_maxDuration = 300;
    }

    if (unitCaster)
    {
        if (Player* modOwner = unitCaster->GetSpellModOwner())
            modOwner->ApplySpellMod(GetId(), SPELLMOD_CHARGES, m_procCharges);
    }

    if (m_spellProto->Custom & SPELL_CUSTOM_APPLY_WITH_FULL_STACK)
        m_stackAmount = m_spellProto->StackAmount;

    for (auto& aura : m_auras)
        aura = nullptr;
    m_makesTargetSecondaryFocus = !GetSpellProto()->IsPositiveSpell() && (GetSpellProto()->HasAuraInterruptFlag(AURA_INTERRUPT_DAMAGE_CANCELS)
                                                                    ||  m_spellProto->HasAura(SPELL_AURA_MOD_CONFUSE)
                                                                    ||  m_spellProto->HasAura(SPELL_AURA_MOD_FEAR));
    //  Exception spells for targetsecondaryfocus:
    if (McmHookWanted(MCM_HOOK_AURA_SECONDARY_FOCUS))
    {
        McmHookAuraSecondaryFocus hook;
        McmHookInit(hook, MCM_HOOK_AURA_SECONDARY_FOCUS);
        hook.spell_id = m_spellProto->Id;
        McmFireHook(hook);
        if (hook.secondary)
            m_makesTargetSecondaryFocus = true;
    }

    if (m_auraScript)
        m_auraScript->OnHolderInit(this, caster);
}

void SpellAuraHolder::AddAura(Aura* aura, SpellEffectIndex index)
{
    ASSERT(index == aura->GetEffIndex());
    m_auras[index] = aura;
}

void SpellAuraHolder::RemoveAura(SpellEffectIndex index)
{
    m_auras[index] = nullptr;
}

void SpellAuraHolder::ApplyAuraModifiers(bool apply, bool real)
{
    for (uint8 i = 0; i < MAX_EFFECT_INDEX && !IsDeleted(); ++i)
        if (Aura* aur = GetAuraByEffectIndex(SpellEffectIndex(i)))
            aur->ApplyModifier(apply, real);
}

void SpellAuraHolder::_AddSpellAuraHolder()
{
    if (!GetId())
        return;
    if (!m_target)
        return;

    // Try find slot for aura
    uint8 slot = NULL_AURA_SLOT;
    Unit* caster = GetCaster();

    // Lookup free slot
    // will be < MAX_AURAS slot (if find free) with !secondaura
    if (IsNeedVisibleSlot(caster))
    {
        if (IsPositive())                                   // empty positive slot
        {
            for (uint8 i = 0; i < MAX_POSITIVE_AURAS; i++)
            {
                if (m_target->GetUInt32Value((uint16)(UNIT_FIELD_AURA + i)) == 0)
                {
                    slot = i;
                    break;
                }
            }
        }
        else                                                // empty negative slot
        {
            for (uint8 i = MAX_POSITIVE_AURAS; i < MAX_AURAS; i++)
            {
                if (m_target->GetUInt32Value((uint16)(UNIT_FIELD_AURA + i)) == 0)
                {
                    slot = i;
                    break;
                }
            }
        }
    }

    SetAuraSlot(slot);

    // Not update fields for not first spell's aura, all data already in fields
    if (slot < MAX_AURAS)                                   // slot found
    {
        SetAura(slot, false);
        SetAuraFlag(slot, true);
        SetAuraLevel(slot, caster ? caster->GetLevel() : sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL));
        UpdateAuraApplication();

        // update for out of range group members
        m_target->UpdateAuraForGroup(slot);

        UpdateAuraDuration();
    }

    //*****************************************************
    // Update target aura state flag (at 1 aura apply)
    // TODO: Make it easer
    //*****************************************************
    // Sitdown on apply aura req seated
    if (m_spellProto->HasAuraInterruptFlag(AURA_INTERRUPT_STANDING_CANCELS) && !m_target->IsSittingDown())
        m_target->SetStandState(UNIT_STAND_STATE_SIT);

    if (m_spellProto->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM))
        m_target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NO_EMOTE_ANIM);

    // register aura diminishing on apply
    if (getDiminishGroup() != DIMINISHING_NONE)
        m_target->ApplyDiminishingAura(getDiminishGroup(), true);

    // Update Seals information
    if (GetSpellProto()->IsSealSpell())
        m_target->ModifyAuraState(AURA_STATE_JUDGEMENT, true);

    // Break stealth on target
    if (GetSpellProto()->Custom & SPELL_CUSTOM_AURA_APPLY_BREAKS_STEALTH)
        m_target->RemoveSpellsCausingAura(SPELL_AURA_MOD_STEALTH, this);
}

void SpellAuraHolder::_RemoveSpellAuraHolder()
{
    // Remove all triggered by aura spells vs unlimited duration
    // except same aura replace case
    if (m_removeMode != AURA_REMOVE_BY_STACK)
        CleanupTriggeredSpells();

    for (auto const& aura : m_auras)
    {
        if (aura && aura->IsPersistent())
        {
            if (DynamicObject* pDynObject = static_cast<PersistentAreaAura*>(aura)->GetDynObject())
                pDynObject->RemoveAffected(m_target);
        }
    }

    uint8 slot = GetAuraSlot();

    if (slot < MAX_AURAS)
    {
        if (m_target->GetUInt32Value((uint16)(UNIT_FIELD_AURA + slot)) == 0)
            return;
        SetAura(slot, true);
        SetAuraFlag(slot, false);
        SetAuraLevel(slot, 0);
    }

    // unregister aura diminishing (and store last time)
    if (getDiminishGroup() != DIMINISHING_NONE)
        m_target->ApplyDiminishingAura(getDiminishGroup(), false);

    m_procCharges = 0;
    m_stackAmount = 1;
    UpdateAuraApplication();

    if (m_removeMode != AURA_REMOVE_BY_DELETE)
    {
        // update for out of range group members
        if (slot < MAX_AURAS)
            m_target->UpdateAuraForGroup(slot);

        // Update target aura state flag (at last aura remove)
        uint32 removeState = 0;
        uint64 removeFamilyFlag = m_spellProto->SpellFamilyFlags;
        switch (m_spellProto->SpellFamilyName)
        {
            case SPELLFAMILY_PALADIN:
                if (m_spellProto->IsSealSpell())
                    removeState = AURA_STATE_JUDGEMENT;     // Update Seals information
                break;
        }

        // Remove state (but need check other auras for it)
        if (removeState || m_spellProto->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM))
        {
            bool foundAuraWithSameAuraState = false;
            bool foundAuraWithPreventsAnimAttribute = false;
            Unit::SpellAuraHolderMap const& holders = m_target->GetSpellAuraHolderMap();
            for (auto const& holder : holders)
            {
                SpellEntry const* auraSpellInfo = holder.second->GetSpellProto();

                if (removeState && !foundAuraWithSameAuraState)
                    foundAuraWithSameAuraState = auraSpellInfo->IsFitToFamily(SpellFamily(m_spellProto->SpellFamilyName), removeFamilyFlag);

                if (m_spellProto->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM) && !foundAuraWithPreventsAnimAttribute)
                    foundAuraWithPreventsAnimAttribute = auraSpellInfo->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM);

                if ((!removeState || foundAuraWithSameAuraState) &&
                    (!m_spellProto->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM) || foundAuraWithPreventsAnimAttribute))
                    break;
            }

            // this has been last aura
            if (removeState && !foundAuraWithSameAuraState)
                m_target->ModifyAuraState(AuraState(removeState), false);
            if (m_spellProto->HasAttribute(SPELL_ATTR_EX_PREVENTS_ANIM) && !foundAuraWithPreventsAnimAttribute)
                m_target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NO_EMOTE_ANIM);
        }

        // reset cooldown state for spells
        if (GetSpellProto()->HasAttribute(SPELL_ATTR_COOLDOWN_ON_EVENT))
        {
            // some spells need to start cooldown at aura fade (like stealth)
            if (SpellCaster* caster = GetRealCaster())
                caster->AddCooldown(GetSpellProto());
        }
    }
}

void SpellAuraHolder::CleanupTriggeredSpells()
{
    for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
    {
        if (!m_spellProto->EffectApplyAuraName[i])
            continue;

        uint32 tSpellId = m_spellProto->EffectTriggerSpell[i];
        if (!tSpellId)
            continue;

        SpellEntry const* tProto = sSpellMgr.GetSpellEntry(tSpellId);
        if (!tProto)
            continue;

        if (tProto->GetDuration() != -1)
            continue;

        // needed for spell 43680, maybe others
        // TODO: is there a spell flag, which can solve this in a more sophisticated way?
        if (m_spellProto->EffectApplyAuraName[i] == SPELL_AURA_PERIODIC_TRIGGER_SPELL &&
                m_spellProto->GetDuration() == int32(m_spellProto->EffectAmplitude[i]))
            continue;

        m_target->RemoveAurasDueToSpell(tSpellId);
    }
}

bool SpellAuraHolder::ModStackAmount(int32 num)
{
    uint32 protoStackAmount = m_spellProto->StackAmount;

    // Can`t mod
    if (!protoStackAmount)
        return true;

    // Modify stack but limit it
    int32 stackAmount = m_stackAmount + num;
    if (stackAmount > (int32)protoStackAmount)
        stackAmount = protoStackAmount;
    else if (stackAmount <= 0) // Last aura from stack removed
    {
        m_stackAmount = 0;
        return true; // need remove aura
    }

    // Update stack amount
    SetStackAmount(stackAmount);
    return false;
}

void SpellAuraHolder::SetStackAmount(uint32 stackAmount)
{
    Unit* target = GetTarget();
    Unit* caster = GetCaster();
    if (!target || !caster)
        return;

    bool refresh = stackAmount >= m_stackAmount;
    if (stackAmount != m_stackAmount)
    {
        if (ServerTrace::On())
            ServerTrace::AuraStack(this, m_stackAmount, stackAmount);
        m_stackAmount = stackAmount;
        UpdateAuraApplication();

        for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
        {
            if (Aura* aur = m_auras[i])
            {
                int32 bp = aur->GetBasePoints();
                float amount = m_stackAmount * caster->CalculateSpellEffectValue(target, m_spellProto, SpellEffectIndex(i), &bp);
                if (m_auraScript)
                    amount = m_auraScript->OnAuraValueCalculate(aur, caster, target, GetSpellProto(), SpellEffectIndex(i), nullptr, amount);
                amount = std::trunc(amount);
                // Reapply if amount change
                if (amount != aur->GetModifier()->m_amount)
                {
                    aur->ApplyModifier(false, true);
                    aur->GetModifier()->m_amount = amount;
                    aur->ApplyModifier(true, true);
                }
            }
        }
    }

    if (refresh)
        // Stack increased refresh duration
        RefreshHolder();
}

uint32 SpellAuraHolder::GetId() const
{
    return m_spellProto->Id;
}

Unit* SpellAuraHolder::GetCaster() const
{
    if (GetCasterGuid() == m_target->GetObjectGuid())
        return m_target;

    return ObjectAccessor::GetUnit(*m_target, GetCasterGuid());// player will search at any maps
}

SpellCaster* SpellAuraHolder::GetRealCaster() const
{
    if (GetRealCasterGuid() == GetCasterGuid())
        return GetCaster();

    if (GetRealCasterGuid().IsUnit())
        return ObjectAccessor::GetUnit(*m_target, GetRealCasterGuid());

    if (GetRealCasterGuid().IsGameObject() && m_target->FindMap())
        return m_target->FindMap()->GetGameObject(GetRealCasterGuid());

    return nullptr;
}

bool SpellAuraHolder::IsWeaponBuffCoexistableWith(SpellAuraHolder const* ref) const
{
    // only item casted spells
    if (!GetCastItemGuid())
        return false;

    // Exclude Debuffs
    if (!IsPositive())
        return false;

    // Exclude Non-generic Buffs and Executioner-Enchant
    if (GetSpellProto()->SpellFamilyName != SPELLFAMILY_GENERIC)
        return false;

    // Exclude Stackable Buffs [ie: Blood Reserve]
    if (GetSpellProto()->StackAmount)
        return false;

    // only self applied player buffs
    if (m_target->GetTypeId() != TYPEID_PLAYER || m_target->GetObjectGuid() != GetCasterGuid())
        return false;

    Item* castItem = ((Player*)m_target)->GetItemByGuid(GetCastItemGuid());
    if (!castItem)
        return false;

    // Limit to Weapon-Slots
    if (!castItem->IsEquipped() ||
            (castItem->GetSlot() != EQUIPMENT_SLOT_MAINHAND && castItem->GetSlot() != EQUIPMENT_SLOT_OFFHAND))
        return false;

    // form different weapons
    return ref->GetCastItemGuid() && ref->GetCastItemGuid() != GetCastItemGuid();
}

bool SpellAuraHolder::IsManuallyCancelableBy(Unit const* user) const
{
    // Can only cancel aura on unit controlled by user.
    if (GetTarget()->GetCharmerOrOwnerOrOwnGuid() != user->GetObjectGuid())
        return false;

    // Not own area auras can't be canceled.
    if (GetCasterGuid() != user->GetObjectGuid() && GetSpellProto()->HasAreaAuraEffect())
        return false;

    if (!IsPositive())
    {
        // The only negative spells that can be canceled are charm auras we cast.
        if (GetCasterGuid() == user->GetObjectGuid())
        {
            bool allow = false;
            for (uint32 k : GetSpellProto()->EffectApplyAuraName)
            {
                if (k == SPELL_AURA_MOD_POSSESS ||
                    k == SPELL_AURA_MOD_POSSESS_PET)
                {
                    allow = true;
                    break;
                }
            }

            if (!allow)
                return false;
        }
        else
            return false;
    }

    return true;
}

bool SpellAuraHolder::IsNeedVisibleSlot(Unit const* caster) const
{
    // Custom spells cannot be displayed on aura bar.
    if (m_spellProto->IsCustomSpell())
        return false;

    bool totemAura = caster && caster->GetTypeId() == TYPEID_UNIT && ((Creature*)caster)->IsTotem();

    // Check for persistent area auras that only do damage. If it has a secondary effect, it takes
    // up a slot
    bool persistent = m_spellProto->Effect[EFFECT_INDEX_0] == SPELL_EFFECT_PERSISTENT_AREA_AURA;
    bool persistentWithSecondaryEffect = false;

    for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
    {
        // Check for persistent aura here since the effect aura is applied to the holder
        // by a dynamic object as the target passes through the object field, meaning
        // m_auras will be unset when this method is called (initialization)
        if (!m_auras[i] && !persistent)
            continue;

        // special area auras cases
        switch (m_spellProto->Effect[i])
        {
            case SPELL_EFFECT_APPLY_AREA_AURA_PET:
            case SPELL_EFFECT_APPLY_AREA_AURA_PARTY:
                // passive auras (except totem auras) do not get placed in caster slot
                return (m_target != caster || totemAura || !m_isPassive) && m_auras[i]->GetModifier()->m_auraname != SPELL_AURA_NONE;

                break;
            case SPELL_EFFECT_PERSISTENT_AREA_AURA:
                // If spell aura applies something other than plain damage, it takes
                // up a debuff slot.
                if (m_spellProto->EffectApplyAuraName[i] != SPELL_AURA_PERIODIC_DAMAGE)
                    persistentWithSecondaryEffect = true;

                break;
            default:
                break;
        }
    }

    /*  Persistent area auras such as Blizzard/RoF/Volley do not get require debuff slots
        since they just do area damage with no additional effects. However, spells like
        Hurricane do since they have a secondary effect attached to them. There are enough
        persistent area spells in-game that making a switch for all of them is a bit
        unreasonable. Any spell with a secondary affect should take up a slot. Note
        that most (usable) persistent spells only deal damage.

        It was considered whether spells with secondary effects should still deal damage,
        even if there is no room for the other effect, however the debuff tooltip states
        that the spell causes damage AND slows, therefore it must take a debuff slot.
     */
    if (persistent && !persistentWithSecondaryEffect)
    {
        return false;
    }

    // necessary for some spells, e.g. Immolate visual passive 28330
    if (m_spellProto->SpellVisual)
        return true;

    // passive auras (except totem auras) do not get placed in the slots
    return !m_isPassive || totemAura;
}

void Aura::HandleAuraSafeFall(bool Apply, bool Real)
{
    // implemented in WorldSession::HandleMovementOpcodes
}

void Aura::HandleAuraPersuaded(bool apply, bool Real)
{
    // only at real add/remove aura
    if (!Real)
        return;

    Unit* target = GetTarget();

    if (apply)
    {
        target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PERSUADED);
        target->SetGuidValue(UNIT_FIELD_PERSUADED, GetCasterGuid());
    }
    else
    {
        if (GetCasterGuid() != target->GetGuidValue(UNIT_FIELD_PERSUADED))
            return;

        target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PERSUADED);
        target->SetGuidValue(UNIT_FIELD_PERSUADED, ObjectGuid());
    }
}

SpellAuraHolder::~SpellAuraHolder()
{
    // note: auras in delete list won't be affected since they clear themselves from holder when adding to deletedAuraslist
    for (auto const& aura : m_auras)
        delete aura;

    delete m_auraScript;

    delete _pveHeartBeatData;
}

void SpellAuraHolder::Update(uint32 diff)
{
    // Heartbeats for 2 different cases
    // PvP
    if (_heartBeatRandValue)
    {
        float diminishRate = GetDiminishingRate(m_AuraDRLevel);
        float elapsedTime = (m_maxDuration - m_duration) / 1000.0f;
        float averageBreakTime = 12.0f * diminishRate; // 50% chance to break after 12 secs
        float maxBreakTime = 15.0f * diminishRate;
        static float const chanceBreakAtMax = 1.0f; // 1% break > 15 secs. Patch 1.2: "Players now have an increasing chance to break free of the effect, such that it is unlikely the effect will last more than 15 seconds."
        static float const chanceBreakAtMaxLog = log((100 - chanceBreakAtMax) / chanceBreakAtMax);
        float coeff = (1.0f / (maxBreakTime - averageBreakTime)) * chanceBreakAtMaxLog;
        float currHeartBeatValue = 100.0f / (1.0f + exp(coeff * (averageBreakTime - elapsedTime)));
        if (_heartBeatRandValue <=  currHeartBeatValue)
        {
            if (Unit* pTarget = GetTarget())
                pTarget->RemoveSpellAuraHolder(this);
            return;
        }
    }
    // PvE
    if (_pveHeartBeatData)
    {
        if (_pveHeartBeatData->timer <= diff)
        {
            _pveHeartBeatData->timer += 5000 - diff;
            if (Unit* pTarget = GetTarget())
            {
                uint32 missChance = 10000 - _pveHeartBeatData->hitChance;
                uint32 rand = urand(0, 10000);

                if (rand < missChance)
                {
                    delete _pveHeartBeatData;
                    _pveHeartBeatData = nullptr;
                    pTarget->RemoveSpellAuraHolder(this);
                    return;
                }
            }
        }
        else
            _pveHeartBeatData->timer -= diff;
    }

    if (m_duration > 0)
    {
        m_duration -= diff;
        if (m_duration < 0)
            m_duration = 0;

        m_timeCla -= diff;

        if (m_timeCla <= 0)
        {
            if (Unit* caster = GetCaster())
            {
                Powers powertype = Powers(m_spellProto->powerType);
                int32 manaPerSecond = m_spellProto->manaPerSecond + m_spellProto->manaPerSecondPerLevel * caster->GetLevel();
                m_timeCla = 1 * IN_MILLISECONDS;

                Unit* target = GetTarget();
                if (manaPerSecond && // avoid double cost for health funnel :
                   (!GetSpellProto()->HasAttribute(SPELL_ATTR_EX2_NO_TARGET_PER_SECOND_COSTS) || GetCasterGuid() == target->GetTargetGuid()))
                {
                    if (powertype == POWER_HEALTH && int32(caster->GetHealth()) > manaPerSecond)
                        caster->ModifyHealth(-manaPerSecond);
                    else if (int32(caster->GetPower(powertype)) >= manaPerSecond)
                        caster->ModifyPower(powertype, -manaPerSecond);
                    else
                    {
                        if (target)
                            target->RemoveAurasDueToSpell(m_spellProto->Id, this);
                        if (m_isChanneled)
                            caster->InterruptSpell(CURRENT_CHANNELED_SPELL);
                        if (Player* plCaster = caster->ToPlayer())
                            Spell::SendCastResult(plCaster, m_spellProto, SPELL_FAILED_FIZZLE);
                    }
                }
            }
        }
    }

    for (auto const& aura : m_auras)
        if (aura)
            aura->UpdateAura(diff);

    // Channeled aura required check distance from caster
    if (m_isChanneled && GetCasterGuid() != m_target->GetObjectGuid())
    {
        Unit* caster = GetCaster();
        if (!caster)
        {
            m_target->RemoveAurasByCasterSpell(GetId(), GetCasterGuid());
            return;
        }

        // enter combat
        if (!GetSpellProto()->HasAttribute(SPELL_ATTR_EX_NO_THREAT) &&
            !GetSpellProto()->HasAttribute(SPELL_ATTR_EX_THREAT_ONLY_ON_MISS) &&
            !GetSpellProto()->HasAttribute(SPELL_ATTR_EX2_NO_INITIAL_THREAT) &&
            !IsPositive() && caster->IsVisibleForOrDetect(m_target, m_target, false))
        {
            m_target->SetInCombatWith(caster);
            caster->SetInCombatWith(m_target);
        }

        // unlimited range
        if (m_spellProto->Custom & SPELL_CUSTOM_CHAN_NO_DIST_LIMIT)
            return;

        // need check distance for channeled target only
        if (caster->GetChannelObjectGuid() == m_target->GetObjectGuid())
        {
            // spell range + guessed interrupt leeway range
            float max_range = GetSpellMaxRange(sSpellRangeStore.LookupEntry(m_spellProto->rangeIndex));

            if (m_target->IsHostileTo(caster))
                max_range *= 1.33f;
            else // add radius of caster (see Spell::CheckRange)
                max_range += 1.25f;

            if (Player* modOwner = caster->GetSpellModOwner())
                modOwner->ApplySpellMod(GetId(), SPELLMOD_RANGE, max_range, nullptr);

            if (caster->GetCombatDistance(m_target) > max_range)
                caster->InterruptSpell(CURRENT_CHANNELED_SPELL);
        }
    }
}

void SpellAuraHolder::RefreshHolder()
{
    SetAuraDuration(GetAuraMaxDuration());
    UpdateAuraDuration();
}

void Aura::Heartbeat()
{
    HandlePeriodicFoodSpellVisualKit(false);
}

/**
 * Updates periodic timers based on the current duration. Used for channeled spells
 * which are applied using dynamic objects, when we want the tick to be based on
 * the current spell timer rather than a fresh holder.
 * @param duration Custom duration to base tick on (typically in the case of passive auras)
 *
 */
void SpellAuraHolder::RefreshAuraPeriodicTimers(int32 duration)
{
    for (uint8 i = 0 ; i < MAX_EFFECT_INDEX; ++i)
    {
        if (Aura* pAura = GetAuraByEffectIndex(SpellEffectIndex(i)))
        {
            // If the aura is periodic, update the periodic timer to correspond with the new
            // aura timer
            if (pAura->IsPeriodic())
                pAura->UpdatePeriodicTimer(duration > 0 ? duration : m_duration);
        }
    }
}

void SpellAuraHolder::SetAuraMaxDuration(int32 duration)
{
    m_maxDuration = duration;

    // possible overwrite persistent state
    if (duration > 0)
    {
        if (!(IsPassive() && GetSpellProto()->DurationIndex == 0))
            SetPermanent(false);
    }
}

bool SpellAuraHolder::HasAuraType(AuraType auraType) const
{
    for (auto const& aura : m_auras)
        if (aura)
            if (aura->GetModifier()->m_auraname == auraType)
                return true;
    return false;
}

bool SpellAuraHolder::HasMechanic(uint32 mechanic) const
{
    if (mechanic == m_spellProto->Mechanic)
        return true;

    for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
        if (m_auras[i] && m_spellProto->EffectMechanic[i] == mechanic)
            return true;
    return false;
}

bool SpellAuraHolder::HasMechanicMask(uint32 mechanicMask) const
{
    if (m_spellProto->Mechanic && mechanicMask & (1 << (m_spellProto->Mechanic - 1)))
        return true;

    for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
        if (m_auras[i] && m_spellProto->EffectMechanic[i] && ((1 << (m_spellProto->EffectMechanic[i] - 1)) & mechanicMask))
            return true;
    return false;
}

bool SpellAuraHolder::IsPersistent() const
{
    for (auto const& aura : m_auras)
        if (aura)
            if (aura->IsPersistent())
                return true;
    return false;
}

bool SpellAuraHolder::IsAreaAura() const
{
    for (auto const& aura : m_auras)
        if (aura)
            if (aura->IsAreaAura())
                return true;
    return false;
}

bool SpellAuraHolder::IsPositive() const
{
    for (auto const& aura : m_auras)
        if (aura)
            if (!aura->IsPositive())
                return false;
    return true;
}

bool SpellAuraHolder::IsEmptyHolder() const
{
    for (auto const& aura : m_auras)
        if (aura)
            return false;
    return true;
}

void SpellAuraHolder::UnregisterSingleCastHolder()
{
    if (IsSingleTarget())
    {
        if (Unit* caster = GetCaster())
            caster->GetSingleCastSpellTargets().erase(GetSpellProto());

        m_isSingleTarget = false;
    }
}

void SpellAuraHolder::SetAura(uint32 slot, bool remove)
{
    m_target->SetUInt32Value(UNIT_FIELD_AURA + slot, remove ? 0 : GetId());
}

void SpellAuraHolder::SetAuraFlag(uint32 slot, bool add)
{
    uint32 index    = slot >> 3;
    uint32 byte     = (slot & 7) << 2;
    uint32 val      = m_target->GetUInt32Value(UNIT_FIELD_AURAFLAGS + index);
    val &= ~(uint32(AFLAG_MASK_ALL) << byte);
    if (add)
    {
        uint32 flags = AFLAG_NONE;

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_6_1
        if (IsPositive() && !m_spellProto->HasAttribute(SPELL_ATTR_NO_AURA_CANCEL))
#else
        if (IsPositive())
#endif
            flags |= AFLAG_CANCELABLE;

        if (GetAuraByEffectIndex(EFFECT_INDEX_0))
            flags |= AFLAG_EFF_INDEX_0;
        if (GetAuraByEffectIndex(EFFECT_INDEX_1))
            flags |= AFLAG_EFF_INDEX_1;
        if (GetAuraByEffectIndex(EFFECT_INDEX_2))
            flags |= AFLAG_EFF_INDEX_2;

        val |= (flags << byte);
    }
    m_target->SetUInt32Value(UNIT_FIELD_AURAFLAGS + index, val);
}

void SpellAuraHolder::SetAuraLevel(uint32 slot, uint32 level)
{
    uint32 index    = slot / 4;
    uint32 byte     = (slot % 4) * 8;
    uint32 val      = m_target->GetUInt32Value(UNIT_FIELD_AURALEVELS + index);
    val &= ~(0xFF << byte);
    val |= (level << byte);
    m_target->SetUInt32Value(UNIT_FIELD_AURALEVELS + index, val);
}

void SpellAuraHolder::UpdateAuraApplication()
{
    if (m_auraSlot >= MAX_AURAS)
        return;

    uint32 stackCount = m_procCharges > 0 ? m_procCharges * m_stackAmount : m_stackAmount;

    uint32 index    = m_auraSlot / 4;
    uint32 byte     = (m_auraSlot % 4) * 8;
    uint32 val      = m_target->GetUInt32Value(UNIT_FIELD_AURAAPPLICATIONS + index);
    val &= ~(0xFF << byte);
    // field expect count-1 for proper amount show, also prevent overflow at client side
    val |= ((uint8(stackCount <= 255 ? stackCount - 1 : 255 - 1)) << byte);
    m_target->SetUInt32Value(UNIT_FIELD_AURAAPPLICATIONS + index, val);
}

void SpellAuraHolder::UpdateAuraDuration() const
{
    if (GetAuraSlot() >= MAX_AURAS || m_permanent)
        return;

    if (m_target->GetTypeId() == TYPEID_PLAYER)
    {
        WorldPacket data(SMSG_UPDATE_AURA_DURATION, 5);
        data << uint8(GetAuraSlot());
        data << uint32(GetAuraDuration());
        ((Player*)m_target)->SendDirectMessage(&data);
    }
}

void SpellAuraHolder::SetAffectedByVisibleSlotLimit(bool isAffectedByDebuffLimit)
{
    m_visibleSlotLimitAffected = isAffectedByDebuffLimit;
}

void SpellAuraHolder::CalculateForBuffLimit()
{
    m_visibleSlotLimitAffected = true;

    if (IsPermanent())
        m_visibleSlotLimitScore = 3;
    else if (GetCasterGuid() != GetTarget()->GetObjectGuid())
        m_visibleSlotLimitScore = 2;
    else if (GetCastItemGuid())
        m_visibleSlotLimitScore = 1;
    else
        m_visibleSlotLimitScore = 0;
}


/** NOSTALRIUS
 Debuff limitation
    Categories:
     * 4 (highest)  Highest Priority Debuffs (Generally, a debuff that alters the ability of a mob to act normally)
     * 3            Generally, a standalone debuff ability intentionally casted that gives benefits group/raid wide
     * 2            Generally, a debuff that is a secondary result of some other ability but still gives raid-wide benefits
     * 1            Generally, debuffs that are intentionally cast, stand-alone damage-over-time abilities
     * 0            Generally, a debuff that is a secondarily applied damage-over-time effect
  */
void SpellAuraHolder::CalculateForDebuffLimit()
{
    m_visibleSlotLimitAffected = true;
    m_visibleSlotLimitScore = 0;

    // the spells ranked by name are rows of spell_debuff_limit, owned by the modules of those spells
    int32 const listedScore = sSpellMgr.GetDebuffLimitScore(m_spellProto);
    if (listedScore >= 0)
    {
        m_visibleSlotLimitScore = listedScore;
        return;
    }

    // Determine based on aura type
    for (uint32 i : m_spellProto->EffectApplyAuraName)
    {
        if (!i)
            continue;

        uint32 currEffectScore = 0;
        switch (i)
        {
            case SPELL_AURA_MOD_TAUNT:
            case SPELL_AURA_MOD_THREAT:
            case SPELL_AURA_MOD_CHARM:
            case SPELL_AURA_MOD_FEAR:
            case SPELL_AURA_MOD_CONFUSE:
            case SPELL_AURA_MOD_POSSESS:
            case SPELL_AURA_MOD_STUN:
                currEffectScore = 4;
                break;
            case SPELL_AURA_MOD_RESISTANCE:
            case SPELL_AURA_MOD_LANGUAGE:                   // Language curse
            case SPELL_AURA_MOD_STALKED:                    // Hunter mark
            case SPELL_AURA_MOD_DISARM:
            case SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN:
            case SPELL_AURA_PREVENTS_FLEEING:               // Curse of recklessness
            case SPELL_AURA_MOD_ATTACKER_SPELL_CRIT_CHANCE: // Winter's Chill
            case SPELL_AURA_MOD_MELEE_HASTE:
            case SPELL_AURA_MOD_ATTACK_POWER:
            case SPELL_AURA_MOD_DAMAGE_DONE:
            case SPELL_AURA_MOD_DAMAGE_TAKEN:
            case SPELL_AURA_MOD_HEALING_PCT:                // Mortal Strike
                currEffectScore = 3;
                break;
            case SPELL_AURA_PERIODIC_DAMAGE:
            case SPELL_AURA_PERIODIC_DAMAGE_PERCENT:
            case SPELL_AURA_PERIODIC_LEECH:
                currEffectScore = 1;
                break;
            case SPELL_AURA_RANGED_ATTACK_POWER_ATTACKER_BONUS: // Expose Weakness
                m_visibleSlotLimitScore = 3;
                return;
        }
        if (currEffectScore > m_visibleSlotLimitScore)
            m_visibleSlotLimitScore = currEffectScore;
    }

    if (IsTriggered())
    {
        if (m_visibleSlotLimitScore > 2)
            m_visibleSlotLimitScore = 2;
        else
            m_visibleSlotLimitScore = 0;
    }
    else if (m_isChanneled && m_visibleSlotLimitScore < 1)
        m_visibleSlotLimitScore = 1;
}

// Fix premiers tics
void Aura::CalculatePeriodic(Player* modOwner, bool create)
{
    //m_modifier.periodictime = GetSpellProto()->EffectAmplitude[m_effIndex];

    // prepare periodics
    switch (GetSpellProto()->EffectApplyAuraName[m_effIndex])
    {
        case SPELL_AURA_PERIODIC_DAMAGE:
        case SPELL_AURA_PERIODIC_HEAL:
        case SPELL_AURA_PERIODIC_ENERGIZE:
        case SPELL_AURA_OBS_MOD_HEALTH:
        case SPELL_AURA_PERIODIC_LEECH:
        case SPELL_AURA_PERIODIC_HEALTH_FUNNEL:
        case SPELL_AURA_PERIODIC_MANA_LEECH:
        case SPELL_AURA_PERIODIC_DAMAGE_PERCENT:
        case SPELL_AURA_POWER_BURN_MANA:
        case SPELL_AURA_PERIODIC_TRIGGER_SPELL:
            m_isPeriodic = true;
            break;
        case SPELL_AURA_DUMMY:                              // a dummy aura with a DBC amplitude ticks when a module's rows own its tick (aura event 3)
            if (m_modifier.periodictime && !GetHolder()->GetAuraScript())
                if (McmWorldHooks const* mcm = McmGetWorldHooks())
                    if (mcm->hasAuraEvent && mcm->hasAuraEvent(GetId(), m_effIndex, 3))
                        m_isPeriodic = true;
            break;
        default:
            break;
    }

    if (!m_isPeriodic)
        return;

    // Apply casting time mods
    if (m_modifier.periodictime && modOwner)
    {
        // Apply periodic time mod
        modOwner->ApplySpellMod(GetId(), SPELLMOD_ACTIVATION_TIME, m_modifier.periodictime);
    }

    if (!(GetSpellProto()->Custom & SPELL_CUSTOM_PERIODIC_TICKS_AT_ONCE))
        m_periodicTimer = m_modifier.periodictime;
}

// Heartbeats (chance to break crowd-control effects)
void SpellAuraHolder::CalculateHeartBeat(Unit* caster, Unit* target)
{
    if (_pveHeartBeatData)
    {
        delete _pveHeartBeatData;
        _pveHeartBeatData = nullptr;
    }

    _heartBeatRandValue = 0;

    // Permanent effects and positive spells don't have resist heartbeats.
    // The aura is checked for being positive in Aura::Aura rather than here since the last-added Aura is not yet in m_auras
    if (!m_permanent && m_maxDuration > 10000)
    {
        if (m_spellProto->HasAttribute(SPELL_ATTR_HEARTBEAT_RESIST)
                || (m_spellProto->Custom & SPELL_CUSTOM_HEARTBEAT_RESIST))
        {
            // Only update the random value if a player is involved
            if (target->IsCharmerOrOwnerPlayerOrPlayerItself())
                _heartBeatRandValue = rand_norm_f() * 100.0f;
        }
        // For PvE/effects on NPCs. Doesn't affect certain spells with DR (For example: Fear being dispelled by damage).
        if (caster && target->GetTypeId() == TYPEID_UNIT && m_spellProto->IsPvEHeartBeat())
        {
            _pveHeartBeatData = new HeartBeatData;
            _pveHeartBeatData->timer = 5000;
            _pveHeartBeatData->hitChance = caster->MagicSpellHitChance(target, m_spellProto);
        }
    }
}

void Aura::HandleInterruptRegen(bool apply, bool real)
{
    if (!real)
        return;
    if (!apply)
        return;
    GetTarget()->SetInCombatState();
}

// Un nouvel aura ...
void Aura::HandleEnableFlying(bool apply, bool real)
{
    if (!real)
        return;

    if (Player* player = GetTarget()->ToPlayer())
        player->SetFlying(apply);
}

void Aura::HandleModHealingFromArmor(bool /*apply*/, bool /*Real*/)
{
    // only the number the client shows; the healing itself reads the aura
    if (Player* player = GetTarget()->ToPlayer())
        player->UpdateSpellDamageAndHealingBonus();
}

void Aura::HandleAuraModPetStatsFromOwner(bool /*apply*/, bool /*Real*/)
{
    Unit* target = GetTarget();
    Pet* pet = nullptr;

    if (Player* player = target->ToPlayer())
        pet = player->GetPet();
    else if (target->IsPet())
        pet = static_cast<Pet*>(target);

    if (pet)
        pet->UpdateAllStats();

    // an enslaved demon is not a pet, it gets its stamina and intellect share separately
    if (target->IsPlayer())
        target->UpdateEnslavedDemonPetStats();
    else if (Unit* charmer = target->GetCharmer())
        charmer->UpdateEnslavedDemonPetStats();
}

void Aura::HandleAuraModAttackPowerArea(bool apply, bool Real)
{
    HandleAuraModAttackPower(apply, Real);
    GetTarget()->HandleAttackPowerModifier(RANGED_AP_MODS, IsPositive() ? AP_MOD_POSITIVE_FLAT : AP_MOD_NEGATIVE_FLAT, m_modifier.m_amount, apply);
}

void Aura::HandleAuraModAttackPowerPercentArea(bool apply, bool Real)
{
    HandleAuraModAttackPowerPercent(apply, Real);
    GetTarget()->HandleAttackPowerModifier(RANGED_AP_MODS, AP_MOD_PCT, m_modifier.m_amount, apply);
}

void Aura::HandleAuraAuraSpell(bool apply, bool real)
{
    Unit* target = GetTarget();
    if (!real || !target)
        return;
    uint32 spell = GetSpellProto()->EffectTriggerSpell[m_effIndex];
    if (m_modifier.m_auraname == SPELL_AURA_TRIGGER_AURA_ON_TOTEMS)
    {
        // goes to the totems already standing; EffectSummonTotem gives it to new ones
        if (spell)
        {
            target->CallForAllControlledUnits([spell, apply, target](Unit* totem)
            {
                if (apply)
                    totem->AddAura(spell, ADD_AURA_PASSIVE, target);
                else
                    totem->RemoveAurasDueToSpell(spell);
            }, CONTROLLED_TOTEMS);
        }
        return;
    }
    if (apply)
        target->AddAura(spell, ADD_AURA_PASSIVE, target);
    else
        target->RemoveAurasDueToSpell(spell);
}


// Exclusive Auras
/*
Example spells:
Resistance (ID 11364) (+50)
Gift of the Wild (ID 21849) (+15)
*/

bool _IsExclusiveSpellAura(SpellEntry const* spellproto, SpellEffectIndex eff, AuraType auraname)
{
    // Flametongue Totem / Totem of Wrath / Strength of Earth Totem / Fel Intelligence / Leader of the Pack
    // Moonkin Aura / Mana Spring Totem / Tree of Life Aura / Improved Devotion Aura / Improved Icy Talons / Trueshot Aura
    // Improved Moonkin Form / Sanctified Retribution Aura / Blood Pact
    if (spellproto->Effect[eff] == SPELL_EFFECT_APPLY_AREA_AURA_RAID)
        return false;

    if (spellproto->Custom & SPELL_CUSTOM_AURA_NON_EXCLUSIVE)
        return false;

    if (spellproto->Custom & SPELL_CUSTOM_AURA_STACKS_WITH_EXCLUSIVE)
        return false;

    if (eff == EFFECT_INDEX_0 && spellproto->Custom & SPELL_CUSTOM_AURA_EFFECT0_STACKS_WITH_EXCLUSIVE)
        return false;

    if (spellproto->Custom & SPELL_CUSTOM_AURA_EXCLUSIVE)
        return true;

    // Food
    if (spellproto->AttributesEx2 & SPELL_ATTR_EX2_RETAIN_ITEM_CAST)
        return false;

    switch (auraname)
    {
        //case SPELL_AURA_PERIODIC_DAMAGE:
        //case SPELL_AURA_DUMMY:
        //    return false;
        case SPELL_AURA_MOD_HEALING_DONE:                               // Demonic Pact
        case SPELL_AURA_MOD_DAMAGE_DONE:                                // Demonic Pact
        case SPELL_AURA_MOD_ATTACK_POWER_PCT:                           // Abomination's Might / Unleashed Rage
        case SPELL_AURA_MOD_RANGED_ATTACK_POWER_PCT:
        case SPELL_AURA_MOD_ATTACK_POWER:                               // (Greater) Blessing of Might / Battle Shout
        case SPELL_AURA_MOD_RANGED_ATTACK_POWER:
        case SPELL_AURA_MOD_POWER_REGEN:                                // (Greater) Blessing of Wisdom
        case SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN:                       // Glyph of Salvation / Pain Suppression / Safeguard ?
        case SPELL_AURA_MOD_STAT:
        case SPELL_AURA_WATER_BREATHING:
            return true;
        case SPELL_AURA_MOD_SPELL_CRIT_CHANCE:
            return true;
        case SPELL_AURA_MOD_ATTACKER_SPELL_CRIT_CHANCE:                 // Winter's Chill / Improved Scorch
            return true;
        case SPELL_AURA_MOD_RESISTANCE_EXCLUSIVE: // Special case for Resistance
            return false;
        case SPELL_AURA_MOD_HEALING_PCT:                                // Mortal Strike / Wound Poison / Aimed Shot / Furious Attacks
            // Healing taken debuffs
            if (spellproto->EffectBasePoints[eff] < 0)
                return false;
            return true;
        case SPELL_AURA_MOD_RESISTANCE_PCT:
            return true;
        case SPELL_AURA_MOD_MELEE_HASTE:
        case SPELL_AURA_MOD_DECREASE_SPEED:
            // Attack and movement speed reduction
            if (spellproto->EffectBasePoints[eff] >= 0)
                return false;
            return true;
        default:
            return false;
    }
}

void Aura::ComputeExclusive()
{
    m_exclusive = false;
    //return;
    if (GetHolder()->IsPassive())
        return;
    m_exclusive = _IsExclusiveSpellAura(GetSpellProto(), GetEffIndex(), GetModifier()->m_auraname);
}

// Results :
// - 0 : Not in the same category.
// - 1 : I am more important. I apply myself.
// - 2 : Other aura is more important. It applies.
int Aura::CheckExclusiveWith(Aura const* other) const
{
    ASSERT(IsExclusive());
    ASSERT(other);
    ASSERT(other->IsExclusive());
    if (other->GetModifier()->m_auraname != GetModifier()->m_auraname)
        return 0;
    if (other->GetModifier()->m_miscvalue != GetModifier()->m_miscvalue)
        return 0;
    if (other->GetSpellProto()->EffectItemType[other->GetEffIndex()] != GetSpellProto()->EffectItemType[GetEffIndex()])
        return 0;
    if ((other->GetModifier()->m_amount > 0) != (GetModifier()->m_amount > 0))
        return 0;

    // Other aura is better.
    if (other->GetModifier()->m_amount > GetModifier()->m_amount && GetModifier()->m_amount >= 0)
        return 2;
    else if (other->GetModifier()->m_amount < GetModifier()->m_amount && GetModifier()->m_amount < 0)
        return 2;

    return 1;
}

bool Aura::ExclusiveAuraCanApply()
{
    Unit* target = GetTarget();
    ASSERT(target);
    if (Aura* mostImportant = target->GetMostImportantAuraAfter(this, this))
    {
        if (mostImportant->IsInUse())
        {
            sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[%s:Map%u:Aura%u:AuraImportant%u] Aura::ExclusiveAuraCanApply IsInUse", target->GetName(), target->GetMapId(), GetId(), mostImportant->GetId());
            return false;
        }
        ASSERT(!mostImportant->IsInUse());
        int checkResult = CheckExclusiveWith(mostImportant);
        switch (checkResult)
        {
            case 1: // I am more important.
                // Normally 'mostImportant' being the most important in its category should be applied.
                if (!mostImportant->IsApplied())
                {
                    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[%s:Map%u:Aura%u:AuraImportant%u] Aura::ExclusiveAuraCanApply IsApplied", target->GetName(), target->GetMapId(), GetId(), mostImportant->GetId());
                    return false;
                }
                ASSERT(mostImportant->IsApplied());
                // We deactivate the other aura, and I activate.
                mostImportant->ApplyModifier(false, true, true);
                break;
            case 2: // The other aura is more important, I leave it.
                return false;
            case 0: // Impossible.
            default: // Also impossible.
                ASSERT(false);
        }
    }

    // No other aura found, I apply myself.
    return true;
}

void Aura::ExclusiveAuraUnapply()
{
    Unit* target = GetTarget();
    ASSERT(target);
    // Restore the strongest aura that was previously applied
    if (Aura* mostImportant = target->GetMostImportantAuraAfter(this, this))
    {
        if (mostImportant->IsInUse())
        {
            sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[%s:Map%u:Aura%u:AuraImportant%u] Aura::ExclusiveAuraUnapply IsInUse", target->GetName(), target->GetMapId(), GetId(), mostImportant->GetId());
            return;
        }
        if (mostImportant->IsApplied())
        {
            sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[%s:Map%u:Aura%u:AuraImportant%u] Aura::ExclusiveAuraUnapply IsApplied", target->GetName(), target->GetMapId(), GetId(), mostImportant->GetId());
            return;
        }
        ASSERT(!mostImportant->IsInUse());
        ASSERT(!mostImportant->IsApplied());
        mostImportant->ApplyModifier(true, true, true);
    }
}
