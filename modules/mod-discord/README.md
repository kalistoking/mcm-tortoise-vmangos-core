# mod-discord: Discord alerts and GM commands

Optional. A server built without `-DUSE_DISCORD_BOT=ON` has no extra dependency: the module is empty. A server
built with it and left at `DiscordBot.Enable = 0` (the default) registers no script and no hook. The core only
has generic hooks (chat logged, command logged, staff alert, account rating); what is posted and who may run
what is decided in this module. It needs a module build (`MODULES=static` or `dynamic`).
It works with any Discord server; no id and no token is part of the code.

## Turn it on

1. Install D++ (the `dpp` library, https://dpp.dev), which this repository does not contain.
   - Windows: `vcpkg install dpp --triplet x64-windows`, in the vcpkg that holds the other dependencies.
   - Linux: the `libdpp` package from https://github.com/brainboxdotcc/DPP/releases, a distribution
     package if yours has one, or a source build. CMake must find `dppConfig.cmake`
     (set `-Ddpp_DIR=...` or `-DCMAKE_PREFIX_PATH=...` otherwise).
2. Configure with `-DUSE_DISCORD_BOT=ON` and build. Testlab installers: set `"discord": true` in
   `testlab.config.json` (`make_config.py --discord`); both pass the CMake flag. They rewrite
   `etc/modules/mod-discord.conf` on every run and keep its `DiscordBot.*` lines.
3. In the Discord developer portal create an application with a bot, for the commands enable the
   **Message Content** intent (without it Discord refuses the connection), and invite the bot to your
   server with the scopes `bot` and `applications.commands` and the permission to view and send
   messages in the channels you name below.
4. In your `etc/modules/mod-discord.conf` (never in a file that goes into a repository) set
   `DiscordBot.Enable = 1`, `DiscordBot.Token`, and the ids you want. Every key is described in the
   `.conf.dist`.
5. Restart the server. The console shows `[Discord] Bot started.`

`.discbot stop` in game or on the console (administrator) disconnects the bot until the next start.
A build with the connection is taken in and out by a restart: `module load|unload mod-discord` is refused.

## Alerts

Each kind has its own channel key; a kind without a channel is not sent. Player text in an alert can
not mention anyone. The only mentions are the two roles set with `DiscordBot.PingRole.*`.

| Key `DiscordBot.Channel.` | Message |
| --- | --- |
| `Anticheat` | cheat reports to GMs, warden check failures, logins with a marked hardware print |
| `Suspicious` | suspicious statistics (`.sus`) |
| `AccountAnalysis` | account analyser: login from an untrusted address over the warning threshold |
| `ModeratorLog` | commands and chat of staff below developer level |
| `GmLog` | commands and chat of developers and administrators |
| `Ticket` | new GM tickets |
| `NoGmOnline` | the last developer or administrator logged out |

`ModeratorLog` and `GmLog` carry whispers between players and staff. Choose who sees these channels.

## Who can run the commands

All of these must hold, checked again at every command:

1. `DiscordBot.ServerId`, `DiscordBot.Commands.ChannelIds` and `DiscordBot.Commands.RoleIds` are all
   set. Otherwise nobody can do anything.
2. The command comes from that server, in one of those channels (a thread is a different channel).
3. The member has one of those roles.
4. The member has logged in with `/login` using a game account of moderator level or higher that is
   not banned. The level is read again at every command. A login lasts until the server restarts.

| Command | Does | Account level |
| --- | --- | --- |
| `/login` | opens a form for account name and password | staff |
| `/gm command:<text> [selfonly]`, or `.gm <text>` | runs a server command as the account and returns its output | moderator |
| `/logs log:<name> [chars]`, or `.logs <name> [chars]` | the end of a server log, at most 8000 characters | developer |

Log names: `server`, `chat`, `char`, `gm`, `gmcritical`, `anticheat`, `ra`, `dberrors`, `scripts`,
`perf`. `logs` is not available with `LogFile.TimeStamp = 1` (and `gm` not with `GmLogPerAccount = 1`).

Things to know:

- The `/login` form sends the game password through Discord. It checks name and password only, no
  second factor and no address lock. Give the command roles only to people you trust with that, and
  keep the command channel private.
- Five failed logins lock that Discord user out of `/login` for 15 minutes.
- Answers are visible to everyone in the channel; `selfonly` shows a `/gm` answer to the caller only.
- Commands, logins and refusals are written to the server log with the Discord user id.

## Licences

D++ is under the Apache License 2.0. It is linked from your own installation and not distributed
here. Apache 2.0 is compatible with GPL version 3, not with GPL version 2: a build with D++ that you
pass on to others is covered by the "or any later version" of this server's GPL (the same already
holds for OpenSSL 3, which the server links).

## Test without Discord

`modules/mod-discord/test` holds the tests of the bot logic (who may run what, logins, message splitting)
against a fake connection; they need only a C++17 compiler:

    cmake -S modules/mod-discord/test -B <build folder>
    cmake --build <build folder> --config Release
    ctest --test-dir <build folder> -C Release

Built without `USE_DISCORD_BOT` the server needs no `mod-discord.conf`; built with it, the file is required like any
module's configuration (copy the `.conf.dist`).
