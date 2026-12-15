# SPDX-License-Identifier: GPL-3.0-or-later
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(MINERAL_KITE_GEM "sapphire" CACHE STRING "Mineral Kite colour")
set_property(CACHE MINERAL_KITE_GEM PROPERTY STRINGS sapphire amethyst sunstone tourmaline)
if(NOT MINERAL_KITE_GEM MATCHES "^(sapphire|amethyst|sunstone|tourmaline)$")
    message(FATAL_ERROR "Unknown Mineral Kite colour")
endif()

add_library(mineralkite MODULE main.cpp)
set_target_properties(mineralkite PROPERTIES AUTOMOC ON PREFIX "")
target_link_libraries(mineralkite PRIVATE KWin::kwin Qt6::Quick KF6::ConfigGui)
install(TARGETS mineralkite DESTINATION "${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins")

set(kite_dir "${CMAKE_CURRENT_BINARY_DIR}/${MINERAL_KITE_GEM}")
set(kite_theme "${kite_dir}/MineralKiteMesh")
set(kite_outputs "${kite_theme}/index.theme" "${kite_dir}/MineralKite.obj")
foreach(shape IN ITEMS left_ptr arrow default top_left_arrow kite-0 kite-1 kite-2 kite-3 kite-4 kite-5
                       kite-7 kite-8 kite-9 kite-10 kite-11 kite-12)
    list(APPEND kite_outputs "${kite_theme}/cursors/${shape}")
endforeach()
add_custom_command(OUTPUT ${kite_outputs}
    COMMAND Python3::Interpreter "${CMAKE_CURRENT_SOURCE_DIR}/bake.py" "${kite_dir}" --gem "${MINERAL_KITE_GEM}"
    DEPENDS bake.py VERBATIM)
add_custom_target(kite_cursors ALL DEPENDS ${kite_outputs})
install(DIRECTORY "${kite_theme}" DESTINATION "${KDE_INSTALL_DATADIR}/icons")
