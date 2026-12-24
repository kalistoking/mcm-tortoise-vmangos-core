
set(LIBRARY_NAME scripts)

set (SCRIPTS_SRCS
    ScriptLoader.h
    custom/custom.h
    eastern_kingdoms/burning_steppes/blackrock_depths/blackrock_depths.h
    eastern_kingdoms/burning_steppes/blackrock_spire/blackrock_spire.h
    eastern_kingdoms/burning_steppes/blackwing_lair/blackwing_lair.h
    eastern_kingdoms/burning_steppes/molten_core/molten_core.h
    eastern_kingdoms/eastern_plaguelands/naxxramas/naxxramas.h
    eastern_kingdoms/eastern_plaguelands/stratholme/stratholme.h
    eastern_kingdoms/stormwind_city/quest_stormwind_rendezvous.h
    eastern_kingdoms/stranglethorn_vale/zulgurub/zulgurub.h
    eastern_kingdoms/swamp_of_sorrows/sunken_temple/sunken_temple.h
    eastern_kingdoms/tirisfal_glades/scarlet_monastery/scarlet_monastery.h
    eastern_kingdoms/uldaman/uldaman.h
    eastern_kingdoms/western_plaguelands/scholomance/scholomance.h
    eastern_kingdoms/westfall/deadmines/deadmines.h
    kalimdor/desolace/maraudon/maraudon.h
    kalimdor/dustwallow_marsh/onyxias_lair/instance_onyxia_lair.h
    kalimdor/feralas/dire_maul/dire_maul.h
    kalimdor/moonglade/boss_omen.h
    kalimdor/silithus/ruins_of_ahnqiraj/ruins_of_ahnqiraj.h
    kalimdor/silithus/temple_of_ahnqiraj/temple_of_ahnqiraj.h
    kalimdor/tanaris/zulfarrak/zulfarrak.h
    kalimdor/the_barrens/razorfen_downs/razorfen_downs.h
    kalimdor/the_barrens/razorfen_kraul/razorfen_kraul.h
    PrecompiledHeaders/scriptPCH.h
    world/dragons_of_nightmare/boss_dragon_of_nightmare.h
    world/npc_j_eevee.h
    ScriptLoader.cpp
    ScriptLoader_noscripts.cpp
    battlegrounds/battleground.cpp
    battlegrounds/battleground_alterac.cpp
    custom/custom.cpp
    custom/custom_creatures.cpp
    eastern_kingdoms/alterac_mountains/alterac_mountains.cpp
    eastern_kingdoms/arathi_highlands/arathi_highlands.cpp
    eastern_kingdoms/burning_steppes/blackrock_depths/blackrock_depths.cpp
    eastern_kingdoms/burning_steppes/blackrock_spire/instance_blackrock_spire.cpp
    eastern_kingdoms/burning_steppes/blackwing_lair/boss_nefarian.cpp
    eastern_kingdoms/burning_steppes/blackwing_lair/instance_blackwing_lair.cpp
    eastern_kingdoms/burning_steppes/molten_core/boss_golemagg.cpp
    eastern_kingdoms/burning_steppes/molten_core/boss_shazzrah.cpp
    eastern_kingdoms/dun_morogh/gnomeregan/spell_gnomeregan.cpp
    eastern_kingdoms/duskwood/duskwood.cpp
    eastern_kingdoms/eastern_plaguelands/eastern_plaguelands.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_faerlina.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_gluth.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_gothik.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_grobbulus.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_heigan.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_kelthuzad.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_loatheb.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_maexxna.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_noth.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_sapphiron.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/boss_thaddius.cpp
    eastern_kingdoms/eastern_plaguelands/naxxramas/instance_naxxramas.cpp
    eastern_kingdoms/eastern_plaguelands/stratholme/boss_order_of_silver_hand.cpp
    eastern_kingdoms/eastern_plaguelands/stratholme/stratholme.cpp
    eastern_kingdoms/hillsbrad_foothills/hillsbrad_foothills.cpp
    eastern_kingdoms/silverpine_forest/shadowfang_keep/instance_shadowfang_keep.cpp
    eastern_kingdoms/stormwind_city/quest_stormwind_rendezvous.cpp
    eastern_kingdoms/stranglethorn_vale/zulgurub/zulgurub_trash.cpp
    eastern_kingdoms/tirisfal_glades/scarlet_monastery/instance_scarlet_monastery.cpp
    eastern_kingdoms/uldaman/uldaman.cpp
    eastern_kingdoms/westfall/deadmines/instance_deadmines.cpp
    kalimdor/azshara/azshara.cpp
    kalimdor/dustwallow_marsh/dustwallow_marsh.cpp
    kalimdor/felwood/felwood.cpp
    kalimdor/feralas/dire_maul/dreadsteed_ritual.cpp
    kalimdor/moonglade/boss_omen.cpp
    kalimdor/silithus/silithus.cpp
    kalimdor/silithus/ruins_of_ahnqiraj/boss_kurinnaxx.cpp
    kalimdor/silithus/ruins_of_ahnqiraj/boss_moam.cpp
    kalimdor/silithus/ruins_of_ahnqiraj/ruins_of_ahnqiraj.cpp
    kalimdor/silithus/temple_of_ahnqiraj/boss_huhuran.cpp
    kalimdor/silithus/temple_of_ahnqiraj/boss_ouro.cpp
    kalimdor/silithus/temple_of_ahnqiraj/boss_twinemperors.cpp
    kalimdor/tanaris/zulfarrak/zulfarrak.cpp
    kalimdor/the_barrens/wailing_caverns/instance_wailing_caverns.cpp
    kalimdor/ungoro_crater/ungoro_crater.cpp
    spells/spell_druid.cpp
    spells/spell_hunter.cpp
    spells/spell_item.cpp
    spells/spell_mage.cpp
    spells/spell_paladin.cpp
    spells/spell_priest.cpp
    spells/spell_rogue.cpp
    spells/spell_shaman.cpp
    spells/spell_special.cpp
    spells/spell_warlock.cpp
    spells/spell_warrior.cpp
    world/areatrigger_scripts.cpp
    world/easter_egg.cpp
    world/go_scripts.cpp
    world/npcs_special.cpp
    world/totems.cpp
    world/scourge_invasion.cpp
    world/scourge_invasion.h
    world/world_event_wareffort.cpp
    world/world_event_wareffort.h
    world/dragons_of_nightmare/boss_dragon_of_nightmare.cpp

)

if((${CMAKE_VERSION} VERSION_LESS "3.16") OR USE_PCH_OLD)
  list(APPEND SCRIPTS_SRCS
        PrecompiledHeaders/scriptPCH.cpp
    )
  # Enable precompiled headers when using the GCC compiler.
  if(USE_PCH)
    include_directories(${CMAKE_CURRENT_BINARY_DIR})
  endif()
endif()

# Used in game ScriptMgr, not need here
list(REMOVE_ITEM SCRIPTS_SRCS ScriptLoader.cpp)
list(REMOVE_ITEM SCRIPTS_SRCS ScriptLoader_noscripts.cpp)
list(REMOVE_ITEM SCRIPTS_SRCS ScriptLoader.h)

foreach(SRC ${SCRIPTS_SRCS})
  get_filename_component(PTH ${SRC} PATH)
  if(PTH)
    if(NOT XCODE) # FIXME: Xcode Generator has bug with nested dirs
      string(REPLACE "/" "\\\\" PTH ${PTH})
    endif()
    source_group(${PTH} FILES ${SRC})
  endif()
endforeach(SRC)

include_directories(
  ${CMAKE_CURRENT_SOURCE_DIR}/PrecompiledHeaders
  ${CMAKE_SOURCE_DIR}/src/shared
  ${CMAKE_SOURCE_DIR}/src/framework
  ${CMAKE_SOURCE_DIR}/src/game
  ${CMAKE_SOURCE_DIR}/src/game/AI
  ${CMAKE_SOURCE_DIR}/src/game/Anticheat
  ${CMAKE_SOURCE_DIR}/src/game/AuctionHouse
  ${CMAKE_SOURCE_DIR}/src/game/Battlegrounds
  ${CMAKE_SOURCE_DIR}/src/game/Chat
  ${CMAKE_SOURCE_DIR}/src/game/Commands
  ${CMAKE_SOURCE_DIR}/src/game/Database
  ${CMAKE_SOURCE_DIR}/src/game/Group
  ${CMAKE_SOURCE_DIR}/src/game/Guild
  ${CMAKE_SOURCE_DIR}/src/game/Handlers
  ${CMAKE_SOURCE_DIR}/src/game/LFG
  ${CMAKE_SOURCE_DIR}/src/game/Mail
  ${CMAKE_SOURCE_DIR}/src/game/Maps
  ${CMAKE_SOURCE_DIR}/src/game/Maps/Pool
  ${CMAKE_SOURCE_DIR}/src/game/Movement
  ${CMAKE_SOURCE_DIR}/src/game/Movement/spline
  ${CMAKE_SOURCE_DIR}/src/game/Objects
  ${CMAKE_SOURCE_DIR}/src/game/OutdoorPvP
  ${CMAKE_SOURCE_DIR}/src/game/PlayerBots
  ${CMAKE_SOURCE_DIR}/src/game/Server
  ${CMAKE_SOURCE_DIR}/src/game/Server/Protocol
  ${CMAKE_SOURCE_DIR}/src/game/Spells
  ${CMAKE_SOURCE_DIR}/src/game/Threat
  ${CMAKE_SOURCE_DIR}/src/game/Transports
  ${CMAKE_SOURCE_DIR}/src/game/vmap
  ${CMAKE_SOURCE_DIR}/dep/include
  ${CMAKE_SOURCE_DIR}/dep/recastnavigation
  ${CMAKE_SOURCE_DIR}/dep/recastnavigation/Detour/Include
  ${CMAKE_BINARY_DIR}
  ${CMAKE_BINARY_DIR}/src/shared
  ${MYSQL_INCLUDE_DIR}
)

add_library(${LIBRARY_NAME} STATIC
  ${SCRIPTS_SRCS}
)
mangos_target_flags(${LIBRARY_NAME})

SET_TARGET_PROPERTIES (${LIBRARY_NAME} PROPERTIES FOLDER "Game Libs")

# Fails the build when the core registers a script nobody has compared with Tortoise (tools/mcm/upstream_scripts.tsv).
find_package(Python3 COMPONENTS Interpreter)
if(Python3_Interpreter_FOUND)
  add_custom_target(upstream_script_gate
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tools/mcm/upstream_script_gate.py --root ${CMAKE_SOURCE_DIR}
    VERBATIM)
  add_dependencies(${LIBRARY_NAME} upstream_script_gate)
else()
  message(WARNING "No Python 3: tools/mcm/upstream_script_gate.py does not run in this build.")
endif()

target_link_libraries(scripts
  game
)

#add_dependencies(${LIBRARY_NAME} revision.h)

if((${CMAKE_VERSION} VERSION_LESS "3.16") OR USE_PCH_OLD)
  if(USE_PCH)
    if(MSVC OR XCODE)
      if(MSVC)
        set(scripts_pch "${CMAKE_CURRENT_SOURCE_DIR}/PrecompiledHeaders/scriptPCH.cpp")
      endif()
      add_native_precompiled_header(scripts ${CMAKE_CURRENT_SOURCE_DIR}/PrecompiledHeaders/scriptPCH.h)
    elseif(CMAKE_COMPILER_IS_GNUCXX)
      add_precompiled_header(scripts ${CMAKE_CURRENT_SOURCE_DIR}/PrecompiledHeaders/scriptPCH.h)
    endif()
  endif()
else()
  set(PCHS
      ../game/Mail/Mail.h
      ../game/ScriptMgr.h
      ../game/Objects/Object.h
      ../game/ObjectMgr.h
      ../game/Objects/Unit.h
      ../game/Spells/Spell.h
      ../game/Objects/Creature.h
      ../game/AI/CreatureAI.h
      ../game/Objects/GameObject.h
      ../game/GameEventMgr.h
      ../game/AI/ScriptedAI.h
      ../game/AI/ScriptedPetAI.h
      ../game/AI/ScriptedGameObject.h
      ../game/AI/ScriptedFollowerAI.h
      ../game/AI/ScriptedEscortAI.h
      ../game/ScriptedGossip.h
      ../game/Maps/GridSearchers.h
      ../game/AI/ScriptedInstance.h
      ../game/Spells/SpellAuras.h
      ../game/Objects/TemporarySummon.h
      ../game/AI/NullCreatureAI.h
      ../game/Chat/Chat.h
      ../game/Battlegrounds/BattleGroundAV.h
      ../game/World.h
      ../game/Weather.h
      ../game/AI/TotemAI.h
      PrecompiledHeaders/scriptPCH.h
      )

  if(WIN32)
      list(APPEND PCHS <windows.h>)
  endif()

  # Generate precompiled header
  if(USE_PCH)
      target_precompile_headers(${LIBRARY_NAME} PRIVATE
          ${PCHS}
          )
  endif()
endif()

