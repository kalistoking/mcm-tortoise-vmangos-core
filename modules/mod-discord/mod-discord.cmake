# mod-discord: optional Discord alerts and GM commands (README.md). Without USE_DISCORD_BOT (the default) the
# module is empty and needs nothing; with it, D++ must be installed.
option(USE_DISCORD_BOT "Discord alerts and GM commands of mod-discord (requires D++, see modules/mod-discord/README.md)" OFF)

if(USE_DISCORD_BOT AND MCM_MODULE_CMAKE_PHASE STREQUAL "POST_TARGETS")
  # D++'s package file looks for OpenSSL itself and needs CMake's own result (OpenSSL_FOUND and the
  # OpenSSL:: targets), which cmake/find/FindOpenSSL.cmake does not give. A function keeps the
  # variables of that second search away from the rest of the build.
  function(mcm_discord_library)
    list(FILTER CMAKE_MODULE_PATH EXCLUDE REGEX "cmake/find$")
    find_package(dpp CONFIG REQUIRED)

    # the bot logic and its connection, without server headers: D++ needs C++17
    set(net "${CMAKE_SOURCE_DIR}/modules/mod-discord/net")
    add_library(mcm_discord STATIC
      "${net}/DiscordBot.cpp"
      "${net}/DiscordText.cpp"
      "${net}/DiscordTransportDpp.cpp")
    set_target_properties(mcm_discord PROPERTIES CXX_STANDARD 17 CXX_STANDARD_REQUIRED ON
      POSITION_INDEPENDENT_CODE ON FOLDER "modules")
    target_include_directories(mcm_discord PUBLIC "${net}")
    target_link_libraries(mcm_discord PRIVATE dpp::dpp)
    if(MSVC)
      # D++'s own headers warn about their exported classes
      target_compile_options(mcm_discord PRIVATE /wd4251 /bigobj)
    endif()

    if(MCM_CURRENT_MODULE_LINKAGE STREQUAL "dynamic")
      set(target mod_mod_discord)
    else()
      set(target modules)
    endif()
    target_compile_definitions(${target} PRIVATE USE_DISCORD_BOT)
    target_link_libraries(${target} PUBLIC mcm_discord)

    if(WIN32)
      get_target_property(type dpp::dpp TYPE)
      if(type STREQUAL "SHARED_LIBRARY")
        install(FILES $<TARGET_FILE:dpp::dpp> DESTINATION ${LIBS_DIR})
      endif()
      # the voice codec D++ links, when it is in the same folder as the other dependencies
      file(GLOB voice "${WINDOWS_RUNTIME_DLL_DIR}/opus*.dll")
      if(voice)
        install(FILES ${voice} DESTINATION ${LIBS_DIR})
      endif()
    endif()
  endfunction()
  mcm_discord_library()
endif()
