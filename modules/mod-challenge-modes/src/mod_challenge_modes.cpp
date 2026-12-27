// SPDX-License-Identifier: GPL-2.0-or-later
// The challenge modes of TortoiseWoW as a module: the create-screen choice (MCM_HOOK_CHAR_CREATE_EXTRA stores the mask, the
// first login learns the spells), the XP rules (MCM_HOOK_PLAYER_XP_RATE, OnGiveXP, the quest, exploration and rest XP hooks and
// the XP loss of a Slow & Steady death), War mode PvP (MCM_HOOK_PLAYER_PVP_STATE) and the equip rules of Craftmaster and
// Vagrant's Endeavor (MCM_HOOK_PLAYER_CAN_EQUIP). Hardcore is mod-hardcore's status: bit 0 of the mask calls
// mod_hardcore::SetupHardcoreMode and HasChallenge(CHALLENGE_HARDCORE) is mod_hardcore::IsHardcore().
// The double weapon skill of Exhaustion is MCM_HOOK_PLAYER_WEAPON_SKILL_GAIN.
#include "mod_challenge_modes_api.h"
#include "../../mod-player-state/src/mod_player_state_api.h"
#include "../../mod-titles/src/mod_titles_api.h"
#include "Mail.h"
#include <sstream>
#include "Config/Config.h"
#include <cstdlib>
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_challenge_modes
{
    float g_slowXpFactor = 0.5f;
    float g_warXpFactor = 1.2f;
    uint32 g_heroicMaxLevel = 58;

    // the bits of the create-screen mask, in order
    constexpr uint32 MaskSpells[] =
    {
        SPELL_HARDCORE,         // bit 0
        SPELL_SLOW_AND_STEADY,  // bit 1
        SPELL_WAR_MODE,         // bit 2
        SPELL_VARGANT_MODE,     // bit 3
        SPELL_CRAFTMASTER,      // bit 4
        SPELL_LUNATIC,          // bit 5
        SPELL_BOARING_MODE,     // bit 6
        SPELL_EXHAUSTION_MODE,  // bit 7
        SPELL_BREWMASTER,       // bit 8
        SPELL_HEROIC,           // bit 9
    };

    class ChallengePlayer : public PlayerScript
    {
    public:
        ChallengePlayer() : PlayerScript("mod-challenge-modes_player", { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_GIVE_EXP, PLAYERHOOK_ON_LEVEL_CHANGED }) {}

        void OnLogin(Player* player) override
        {
            auto pending = GetPlayerVariable(player, PlayerVariables::PendingChallengeMask);
            if (pending && *pending != "0" && !pending->empty())
            {
                uint32 const mask = uint32(strtoul(pending->c_str(), nullptr, 10));
                for (uint32 i = 0; i < sizeof(MaskSpells) / sizeof(MaskSpells[0]); ++i)
                    if ((mask & (1u << i)) && !player->HasSpell(MaskSpells[i]))
                        player->LearnSpell(MaskSpells[i], false);

                if (mask & 1u)
                    mod_hardcore::SetupHardcoreMode(player);

                SetPlayerVariable(player, PlayerVariables::PendingChallengeMask, "0");
            }

            // the state is the spell: a War mode character is flagged at every login
            if (HasChallenge(player, CHALLENGE_WAR_MODE))
                player->SetPvP(true);
        }

        void OnGiveXP(Player* player, uint32& amount, Unit* victim) override
        {
            if (!amount)
                return;

            if (HasChallenge(player, CHALLENGE_BREWMASTER) && Player::GetDrunkenstateByValue(player->GetDrunkValue()) != DRUNKEN_SMASHED)
            {
                amount = 0;
                return;
            }

            if (HasChallenge(player, CHALLENGE_HEROIC))
            {
                uint32 const level = player->GetLevel();
                if (level >= g_heroicMaxLevel)
                {
                    FinishHeroic(player);
                    amount = 0;
                    return;
                }
                if (victim && victim->GetLevel() < level + 3)
                {
                    amount = 0;
                    return;
                }
                // never past the last level: the XP that would carry over is dropped
                if (level + 1 == g_heroicMaxLevel)
                {
                    uint32 const next = player->GetUInt32Value(PLAYER_NEXT_LEVEL_XP);
                    uint32 const have = player->GetUInt32Value(PLAYER_XP);
                    if (next > have && amount > next - have)
                        amount = next - have;
                }
            }

            if (HasChallenge(player, CHALLENGE_BOARING_MODE) && victim)
            {
                Creature* creature = victim->ToCreature();
                if (!creature || creature->GetCreatureInfo()->pet_family != CREATURE_FAMILY_BOAR)
                    amount = 0;
            }
        }

        void OnLevelChanged(Player* player, uint8 /*oldLevel*/) override
        {
            if (HasChallenge(player, CHALLENGE_HEROIC) && player->GetLevel() >= g_heroicMaxLevel)
                FinishHeroic(player);
            SendLevelRewards(player);
        }

    private:
        // the reward mails of a challenge (Tortoise Player::GiveLevel and the Mail*ModeRewards functions)
        static void SendLevelRewards(Player* player)
        {
            uint32 const level = player->GetLevel();
            bool const maxLevel = level >= sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL);

            if (HasChallenge(player, CHALLENGE_SLOW_AND_STEADY) && level % 10 == 0 && level >= 10 && level <= 60)
            {
                std::ostringstream subject;
                subject << "Congratulations on level " << level << "!";
                std::ostringstream body;
                body << "Your recent achievements on reaching level " << level << " in Turtle Mode "
                     << "have not gone unnoticed. To commend you for your dedication "
                     << "and enthusiasm of exploring Azeroth to its fullest, we bestow upon you this reward box filled with goodies!";
                MailReward(player, 50050 + level / 10 - 1, subject.str(), body.str());

                if (level == 60)
                {
                    LoginDatabase.PExecute("INSERT INTO `shop_coins` (`id`, `coins`) VALUES (%u, 200) ON DUPLICATE KEY UPDATE `coins` = `coins` + 200", player->GetSession()->GetAccountId());
                    ChatHandler(player).SendSysMessage("|cffF58CBASpeedy whispers: Impressive! Your recent achievements on reaching level 60 in Turtle Mode have not gone unnoticed. We've added additional 200 Turtle Tokes to your account balance!|r");
                }
            }

            if (!maxLevel)
                return;
            bool const alliance = player->GetTeam() == ALLIANCE;
            if (HasChallenge(player, CHALLENGE_VAGRANT_MODE))
                MailReward(player, alliance ? 50007 : 51421, "A Wanderer's Best Friend!", "Congratulations to you, brave warrior who has reached level 60 in Vagrant Mode! As a gesture of gratitude, we give you a reliable companion, who will carry your belongings on your dangerous adventures. May your travels be successful and your fights triumphant!");
            if (HasChallenge(player, CHALLENGE_BREWMASTER))
                MailReward(player, alliance ? 81234 : 80455, "Master of the Brew", "Congratulations on reaching level 60 while walking the Path of the Brewmaster! Accept this Brewfest mount as a reward for your spirited journey.");
            if (HasChallenge(player, CHALLENGE_BOARING_MODE))
                MailReward(player, 40998, "Boar's Honor Pack", "Took you long enough! Here's your boar and sword.");
        }

        static void MailReward(Player* player, uint32 itemId, std::string const& subject, std::string const& body)
        {
            Item* item = Item::CreateItem(itemId, 1, player->GetObjectGuid());
            if (!item || !player->GetSession())
                return;
            item->SaveToDB();
            MailDraft(subject, sObjectMgr.CreateItemText(body))
                .AddItem(item)
                .SendMailTo(MailReceiver(player), MailSender(MAIL_CREATURE, uint32(16547), MAIL_STATIONERY_DEFAULT), MAIL_CHECK_MASK_COPIED, 0, 30 * DAY);
        }

        static void FinishHeroic(Player* player)
        {
            mod_titles::Award(player, mod_titles::TITLE_HERO_OF_AZEROTH);
            player->RemoveSpell(SPELL_HEROIC, false, false);
            ChatHandler(player).SendSysMessage("You have completed the Trial of Heroism.");
            sLog.outString("[mod-challenge-modes] %s completed the Heroic challenge", player->GetName());
        }
    };

    // Slow & Steady death: 5% of the level's XP, not below the start of the level, nothing at the last level
    void LoseDeathXp(Player* player)
    {
        uint32 const percent = 5;
        if (player->GetLevel() >= sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL))
            return;
        uint32 const curXp = player->GetUInt32Value(PLAYER_XP);
        uint32 xp = player->GetUInt32Value(PLAYER_NEXT_LEVEL_XP) / (100 / percent);
        if (xp >= curXp)
            xp = curXp;
        player->SendLogXPGain(xp, player, 0);
        player->SetUInt32Value(PLAYER_XP, curXp - xp);
    }

    class ChallengeWorld : public WorldScript
    {
    public:
        ChallengeWorld() : WorldScript("mod-challenge-modes_world") {}

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (!args)
                return false;
            switch (id)
            {
                case MCM_HOOK_CHAR_CREATE_EXTRA:
                {
                    if (args->size < sizeof(McmHookCharCreateExtra))
                        return false;
                    auto const* hook = static_cast<McmHookCharCreateExtra const*>(args);
                    if (hook->challenge_mask & ((1u << (sizeof(MaskSpells) / sizeof(MaskSpells[0]))) - 1))
                        CharacterDatabase.PExecute("REPLACE INTO `character_variables` (`lowGuid`, `variableType`, `value`) VALUES (%u, %u, '%u')",
                            hook->guid_low, uint32(PlayerVariables::PendingChallengeMask), hook->challenge_mask & ((1u << (sizeof(MaskSpells) / sizeof(MaskSpells[0]))) - 1));
                    return true;
                }
                case MCM_HOOK_PLAYER_XP_RATE:
                {
                    if (args->size < sizeof(McmHookPlayerXpRate))
                        return false;
                    auto* hook = const_cast<McmHookPlayerXpRate*>(static_cast<McmHookPlayerXpRate const*>(args));
                    Player const* player = static_cast<Player const*>(hook->player);
                    bool const slow = HasChallenge(player, CHALLENGE_SLOW_AND_STEADY);
                    bool const war = HasChallenge(player, CHALLENGE_WAR_MODE);
                    if (hook->mode != 2 && slow)
                    {
                        hook->kill_rate = 1.0f;     // Slow & Steady skips the XP rates
                        hook->elite_rate = 1.0f;
                    }
                    if (hook->mode == 2 && args->size >= offsetof(McmHookPlayerXpRate, share) + sizeof(hook->share))
                    {
                        // a member's share of a group kill: each factor cuts the share to a whole number
                        if (slow)
                            hook->share = uint32(hook->share * g_slowXpFactor);
                        if (war)
                            hook->share = uint32(hook->share * g_warXpFactor);
                    }
                    else if (hook->mode != 1)
                    {
                        if (slow)
                            hook->multiplier *= g_slowXpFactor;
                        if (war)
                            hook->multiplier *= g_warXpFactor;
                    }
                    return true;
                }
                case MCM_HOOK_PLAYER_QUEST_XP:
                {
                    if (args->size < sizeof(McmHookPlayerQuestXp))
                        return false;
                    auto* hook = const_cast<McmHookPlayerQuestXp*>(static_cast<McmHookPlayerQuestXp const*>(args));
                    Player const* player = static_cast<Player const*>(hook->player);
                    Quest const* quest = static_cast<Quest const*>(hook->quest);
                    // Slow & Steady skips the quest XP rate, War mode gives more; Heroic: only quests 3+ levels above, none from the last level
                    if (HasChallenge(player, CHALLENGE_SLOW_AND_STEADY))
                        hook->rate = 1.0f;
                    if (HasChallenge(player, CHALLENGE_WAR_MODE))
                        hook->give_multiplier *= g_warXpFactor;
                    if (HasChallenge(player, CHALLENGE_HEROIC) &&
                        (player->GetLevel() >= g_heroicMaxLevel || player->GetQuestLevelForPlayer(quest) < player->GetLevel() + 3))
                        hook->rate = 0.0f;
                    return true;
                }
                case MCM_HOOK_PLAYER_EXPLORE_XP:
                {
                    if (args->size < sizeof(McmHookPlayerExploreXp))
                        return false;
                    auto* hook = const_cast<McmHookPlayerExploreXp*>(static_cast<McmHookPlayerExploreXp const*>(args));
                    Player const* player = static_cast<Player const*>(hook->player);
                    if (HasChallenge(player, CHALLENGE_WAR_MODE))
                    {
                        // the bonus part of the factor; 0.2f itself for the default 1.2 (1.2f - 1.0f is not 0.2f)
                        float const bonus = g_warXpFactor == 1.2f ? 0.2f : g_warXpFactor - 1.0f;
                        hook->xp = uint32(hook->xp + hook->xp * bonus);
                    }
                    if (HasChallenge(player, CHALLENGE_HEROIC))
                        hook->xp = 0;
                    return true;
                }
                case MCM_HOOK_PLAYER_REST:
                {
                    if (args->size < sizeof(McmHookPlayerRest))
                        return false;
                    auto* hook = const_cast<McmHookPlayerRest*>(static_cast<McmHookPlayerRest const*>(args));
                    // Exhaustion: the rest pool stays empty
                    if (hook->stage == 1 && HasChallenge(static_cast<Player const*>(hook->player), CHALLENGE_EXHAUSTION_MODE))
                        hook->value = 0.0f;
                    return true;
                }
                case MCM_HOOK_UNIT_KILLED:
                {
                    if (args->size < sizeof(McmHookUnitKilled))
                        return false;
                    auto const* hook = static_cast<McmHookUnitKilled const*>(args);
                    Unit* killer = static_cast<Unit*>(hook->killer);
                    Player* victim = static_cast<Player*>(hook->victim);
                    // Slow & Steady: a death not caused by a player (or a player's pet or charm) costs XP, outside battlegrounds
                    if (victim && killer && HasChallenge(victim, CHALLENGE_SLOW_AND_STEADY) && !victim->InBattleGround() &&
                        !killer->GetCharmerOrOwnerPlayerOrPlayerItself())
                        LoseDeathXp(victim);
                    return true;
                }
                case MCM_HOOK_PLAYER_PVP_STATE:
                {
                    if (args->size < sizeof(McmHookPlayerPvpState))
                        return false;
                    auto* hook = const_cast<McmHookPlayerPvpState*>(static_cast<McmHookPlayerPvpState const*>(args));
                    if (HasChallenge(static_cast<Player const*>(hook->player), CHALLENGE_WAR_MODE))
                        hook->state = 1;
                    return true;
                }
                case MCM_HOOK_PLAYER_WEAPON_SKILL_GAIN:
                {
                    if (args->size < sizeof(McmHookPlayerWeaponSkillGain))
                        return false;
                    auto* hook = const_cast<McmHookPlayerWeaponSkillGain*>(static_cast<McmHookPlayerWeaponSkillGain const*>(args));
                    // Exhaustion: every weapon skill-up gives twice the points
                    if (HasChallenge(static_cast<Player const*>(hook->player), CHALLENGE_EXHAUSTION_MODE))
                        hook->gain *= 2;
                    return true;
                }
                case MCM_HOOK_PLAYER_CRAFTED_ITEM:
                {
                    if (args->size < sizeof(McmHookPlayerCraftedItem))
                        return false;
                    auto const* hook = static_cast<McmHookPlayerCraftedItem const*>(args);
                    Player* player = static_cast<Player*>(hook->player);
                    Item* item = static_cast<Item*>(hook->item);
                    if (HasChallenge(player, CHALLENGE_CRAFTMASTER) && item->GetProto()->InventoryType != INVTYPE_NON_EQUIP &&
                        player->GetLevel() < sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL))
                        item->SetGuidValue(ITEM_FIELD_CREATOR, player->GetObjectGuid());
                    return true;
                }
                case MCM_HOOK_CAN_ENCHANT:
                {
                    if (args->size < sizeof(McmHookCanEnchant))
                        return false;
                    auto* hook = const_cast<McmHookCanEnchant*>(static_cast<McmHookCanEnchant const*>(args));
                    Player* owner = static_cast<Player*>(hook->owner);
                    Item const* item = static_cast<Item const*>(hook->item);
                    if (HasChallenge(owner, CHALLENGE_VAGRANT_MODE) && item->IsEquipped() &&
                        owner->GetLevel() < sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL))
                    {
                        static_cast<Player*>(hook->caster)->GetSession()->SendNotification("You cannot enchant items that are currently equipped while participating in a Vagrant's Endeavor challenge.");
                        hook->refuse = 1;
                    }
                    return true;
                }
                case MCM_HOOK_PLAYER_CAN_EQUIP:
                {
                    if (args->size < sizeof(McmHookPlayerCanEquip))
                        return false;
                    auto* hook = const_cast<McmHookPlayerCanEquip*>(static_cast<McmHookPlayerCanEquip const*>(args));
                    Player* player = static_cast<Player*>(hook->player);
                    ItemPrototype const* proto = static_cast<ItemPrototype const*>(hook->proto);
                    Item const* item = static_cast<Item const*>(hook->item);
                    if (!proto || !player->GetSession() || player->GetLevel() >= sWorld.getConfig(CONFIG_UINT32_MAX_PLAYER_LEVEL))
                        return false;

                    if (HasChallenge(player, CHALLENGE_CRAFTMASTER) && proto->InventoryType != INVTYPE_TABARD &&
                        (!item || item->GetGuidValue(ITEM_FIELD_CREATOR) != player->GetObjectGuid()))
                    {
                        player->GetSession()->SendNotification("You can only equip items you crafted yourself in the Traveling Craftmaster challenge.");
                        hook->result = EQUIP_ERR_CANT_DO_RIGHT_NOW;
                        return true;
                    }

                    if (HasChallenge(player, CHALLENGE_VAGRANT_MODE))
                    {
                        if (proto->Quality > ITEM_QUALITY_NORMAL)
                        {
                            player->GetSession()->SendNotification("You can only equip items of poor and common quality in the Vagrant's Endeavor challenge.");
                            hook->result = EQUIP_ERR_CANT_DO_RIGHT_NOW;
                            return true;
                        }
                        if (item && item->GetEnchantmentId(PERM_ENCHANTMENT_SLOT) > 0)
                        {
                            player->GetSession()->SendNotification("You cannot equip enchanted items while participating in a Vagrant's Endeavor challenge.");
                            hook->result = EQUIP_ERR_CANT_DO_RIGHT_NOW;
                            return true;
                        }
                    }
                    return false;
                }
            }
            return false;
        }
    };
}

namespace
{
class LunaticSeams : public WorldScript
{
public:
    LunaticSeams() : WorldScript("mod-challenge-modes_LunaticSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_AREATRIGGER_LEVEL:
            {
                if (args->size < sizeof(McmHookAreaTriggerLevel))
                    return false;
                auto* h = static_cast<McmHookAreaTriggerLevel*>(const_cast<McmHookArgs*>(args));
                // characters in the Lunatic challenge (spell 57736) may enter the low dungeons at any level
                if ((h->map_id == 36 || h->map_id == 43 || h->map_id == 389 || h->map_id == 822) && static_cast<Player*>(h->player)->HasSpell(57736))
                    h->waive = 1;
                return true;
            }
        }
        return false;
    }
};
}

void Addmod_challenge_modesScripts()
{
    if (!sConfig.GetBoolDefault("mod-challenge-modes.Enable", true))
    {
        sLog.outString("[mod-challenge-modes] disabled by mod-challenge-modes.Enable -- no script registered");
        return;
    }
    mod_challenge_modes::g_slowXpFactor = sConfig.GetFloatDefault("mod-challenge-modes.SlowXpFactor", 0.5f);
    mod_challenge_modes::g_warXpFactor = sConfig.GetFloatDefault("mod-challenge-modes.WarXpFactor", 1.2f);
    mod_challenge_modes::g_heroicMaxLevel = sConfig.GetIntDefault("mod-challenge-modes.HeroicMaxLevel", 58);
    McmWantHook(MCM_HOOK_PLAYER_QUEST_XP);
    McmWantHook(MCM_HOOK_PLAYER_EXPLORE_XP);
    McmWantHook(MCM_HOOK_PLAYER_REST);
    McmWantHook(MCM_HOOK_UNIT_KILLED);
    McmWantHook(MCM_HOOK_PLAYER_CRAFTED_ITEM);
    McmWantHook(MCM_HOOK_CAN_ENCHANT);
    McmWantHook(MCM_HOOK_PLAYER_WEAPON_SKILL_GAIN);
    new mod_challenge_modes::ChallengePlayer();
    new mod_challenge_modes::ChallengeWorld();
    McmWantHook(MCM_HOOK_AREATRIGGER_LEVEL);
    new LunaticSeams();
    sLog.outString("[mod-challenge-modes] create-screen challenges, XP rules, War mode PvP and equip rules registered");
}
