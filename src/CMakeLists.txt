# Copyright (C) 2005-2011 MaNGOS <http://getmangos.com/>
# Copyright (C) 2009-2011 MaNGOSZero <https://github.com/mangos/zero>
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA

# Needs to link against mangos_worldd.lib
if(WIN32)
  include_directories(
    ${CMAKE_SOURCE_DIR}/dep/include # For Win32
  )
endif()

add_subdirectory(shared)
add_subdirectory(framework)
add_subdirectory(realmd)
add_subdirectory(game)
add_subdirectory(mangosd)

if(USE_SCRIPTS)
  add_subdirectory(scripts)
endif()

# Fails the build on content logic in the core (tools/mcm/core_content_gate.py), with or without the scripts library.
# A build without Python 3 has to say that it skips the gate.
option(MCM_SKIP_CONTENT_GATE "Build without the core content gate" OFF)
if(MCM_SKIP_CONTENT_GATE)
  message(WARNING "MCM_SKIP_CONTENT_GATE: tools/mcm/core_content_gate.py does NOT run; content logic in the core goes unnoticed.")
else()
  find_package(Python3 COMPONENTS Interpreter)
  if(NOT Python3_Interpreter_FOUND)
    message(FATAL_ERROR "The core content gate (tools/mcm/core_content_gate.py) needs Python 3. "
      "Install it, or configure with -DMCM_SKIP_CONTENT_GATE=ON to build without the gate.")
  endif()
  add_custom_target(core_content_gate
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tools/mcm/core_content_gate.py --root ${CMAKE_SOURCE_DIR}
    VERBATIM)
  add_dependencies(game core_content_gate)
endif()
