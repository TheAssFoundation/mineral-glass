# SPDX-License-Identifier: GPL-3.0-or-later
find_package(Python3 REQUIRED COMPONENTS Interpreter)
execute_process(COMMAND "${Python3_EXECUTABLE}" -B -c "from PIL import Image; import PyQt6.QtQuick"
    RESULT_VARIABLE kite_imports)
if(NOT kite_imports EQUAL 0)
    message(FATAL_ERROR "Mineral Kite requires Pillow and PyQt6. Select the system Python with -DPython3_EXECUTABLE=/usr/bin/python3")
endif()
set(MINERAL_KITE_GEM "sapphire" CACHE STRING "Mineral Kite colour")
set_property(CACHE MINERAL_KITE_GEM PROPERTY STRINGS sapphire amethyst sunstone tourmaline)
if(NOT MINERAL_KITE_GEM MATCHES "^(sapphire|amethyst|sunstone|tourmaline)$")
    message(FATAL_ERROR "Unknown Mineral Kite colour")
endif()

add_library(mineralkite MODULE main.cpp)
set_target_properties(mineralkite PROPERTIES AUTOMOC ON PREFIX "")
target_link_libraries(mineralkite PRIVATE KWin::kwin Qt6::Quick Qt6::DBus KF6::ConfigGui)
install(TARGETS mineralkite DESTINATION "${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins" COMPONENT KiteEffect)

set(kite_dir "${CMAKE_CURRENT_BINARY_DIR}/${MINERAL_KITE_GEM}")
set(kite_theme "${kite_dir}/MineralKiteMesh")
set(kite_outputs "${kite_theme}/index.theme" "${kite_dir}/MineralKite.obj")
execute_process(COMMAND "${Python3_EXECUTABLE}" -B shapes.py
    WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}" OUTPUT_VARIABLE kite_names
    OUTPUT_STRIP_TRAILING_WHITESPACE RESULT_VARIABLE kite_status)
if(NOT kite_status EQUAL 0)
    message(FATAL_ERROR "Could not enumerate Mineral Kite cursors")
endif()
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS shapes.py)
foreach(shape IN LISTS kite_names)
    list(APPEND kite_outputs "${kite_theme}/cursors/${shape}")
endforeach()
add_custom_command(OUTPUT ${kite_outputs}
    COMMENT "Baking Mineral Kite cursor meshes (${MINERAL_KITE_GEM})"
    COMMAND Python3::Interpreter -B "${CMAKE_CURRENT_SOURCE_DIR}/bake.py" "${kite_dir}" --gem "${MINERAL_KITE_GEM}"
    DEPENDS bake.py shapes.py VERBATIM)
add_custom_target(kite_cursors ALL DEPENDS ${kite_outputs})
install(DIRECTORY "${kite_theme}" DESTINATION "${KDE_INSTALL_DATADIR}/icons")

# Also installable on top of the original mesh package with a user prefix.
configure_file(mineral-kite.service.in mineral-kite.service @ONLY)
install(FILES bake.py shapes.py material.py Texture.qml sync.py
    DESTINATION "${KDE_INSTALL_DATADIR}/mineral-glass/kite" COMPONENT KiteSync)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/mineral-kite.service"
    DESTINATION "${KDE_INSTALL_DATADIR}/systemd/user" COMPONENT KiteSync)

if(BUILD_TESTING)
    add_executable(kite-motion-test motion_test.cpp)
    target_link_libraries(kite-motion-test PRIVATE Qt6::Core)
    add_test(NAME kite-motion COMMAND kite-motion-test)
endif()
