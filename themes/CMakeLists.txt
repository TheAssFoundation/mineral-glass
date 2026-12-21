# SPDX-License-Identifier: GPL-3.0-or-later
# Mineral Glass Dark and Light: every piece is plain data built by tools/import.py and committed here.
set(_data "${KDE_INSTALL_DATADIR}")
foreach(_mode Dark Light)
    install(DIRECTORY gtk/Mineral-Glass-${_mode} DESTINATION "${_data}/themes" USE_SOURCE_PERMISSIONS)
    install(FILES gtk/MODIFICATIONS.md DESTINATION "${_data}/themes/Mineral-Glass-${_mode}")
    install(DIRECTORY icons/Mineral-Glass-Icons-${_mode} DESTINATION "${_data}/icons" USE_SOURCE_PERMISSIONS)
    install(DIRECTORY plasma/desktoptheme/Mineral-Glass-${_mode} DESTINATION "${_data}/plasma/desktoptheme")
    install(FILES color-schemes/MineralGlass${_mode}.colors DESTINATION "${_data}/color-schemes")
endforeach()
foreach(_base Mineral-Glass-Icons-Base Mineral-Glass-Icons-Base-Dark)
    install(DIRECTORY icons/${_base} DESTINATION "${_data}/icons" USE_SOURCE_PERMISSIONS)
endforeach()
install(DIRECTORY plasma/look-and-feel/org.mineralglass.dark plasma/look-and-feel/org.mineralglass.light
    DESTINATION "${_data}/plasma/look-and-feel")
install(DIRECTORY Kvantum/MineralGlass Kvantum/MineralGlassDark DESTINATION "${_data}/Kvantum")
install(DIRECTORY wallpapers/Mineral-Glass-Exuma DESTINATION "${_data}/wallpapers")
# COSMIC system theme bundles (listed in COSMIC Settings > Appearance, adopted on first pick).
install(DIRECTORY cosmic/bundles/ DESTINATION "${_data}/cosmic")
# Plasma: keep Kvantum and GTK in step with the Mineral Glass global theme (light/dark).
install(PROGRAMS tools/plasma-follow.py DESTINATION "${KDE_INSTALL_LIBEXECDIR}" RENAME mineral-glass-plasma-follow)
configure_file(mineral-glass-plasma-follow.desktop.in "${CMAKE_CURRENT_BINARY_DIR}/mineral-glass-plasma-follow.desktop" @ONLY)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/mineral-glass-plasma-follow.desktop" DESTINATION "${KDE_INSTALL_AUTOSTARTDIR}")
# GTK3 window transparency for both themes (0 = opaque .. 100 = see-through), as a window and a command.
install(PROGRAMS tools/transparency.py DESTINATION "${KDE_INSTALL_BINDIR}" RENAME mineral-glass-transparency)
install(FILES mineral-glass-transparency.desktop DESTINATION "${KDE_INSTALL_APPDIR}")
