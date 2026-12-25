# Tests of the bot logic without a server, a Discord library or a Discord account (docs/DISCORD.md).
cmake_minimum_required(VERSION 3.16)
project(discord_test CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
enable_testing()
add_executable(discord_test DiscordTest.cpp ../net/DiscordBot.cpp ../net/DiscordText.cpp)
target_include_directories(discord_test PRIVATE ../net)
add_test(NAME discord_test COMMAND discord_test)
