// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick

ShaderEffect {
    id: effect

    // Logical coordinates keep density independent of the output DPR. Only
    // resize or changing the level retessellates an active surface.
    property int meshDepth: 0
    property int meshTessellation: 4
    readonly property int meshPitch: [80, 60, 44, 32, 23, 16, 11, 8][Math.max(1, Math.min(8, meshTessellation)) - 1]
    readonly property size meshCells: meshDepth <= 0 ? Qt.size(1, 1) : Qt.size(
        Math.max(4, Math.min(128, 2 + Math.ceil(size.width / meshPitch))),
        Math.max(4, Math.min(128, 2 + Math.ceil(size.height / meshPitch))))
    readonly property vector3d meshInfo: Qt.vector3d(meshCells.width, meshCells.height,
                                                     Math.max(0, Math.min(100, meshDepth)) / 100)
    mesh: GridMesh { resolution: effect.meshCells }
    vertexShader: Qt.resolvedUrl("shaders/widget-mesh.vert.qsb")

    required property bool useLightInk
    required property bool hasWallpaper
    property vector2d uvOffset: Qt.vector2d(0, 0)
    property vector2d uvScale: Qt.vector2d(1, 1)
    property vector2d sharpOffset: uvOffset
    property vector2d sharpScale: uvScale
    property var backdrop
    property var sharpBackdrop: backdrop
    property size size: Qt.size(Math.max(1, width), Math.max(1, height))
    property real cornerRadius: 0
    property real roundness: 2
    property real sdfRange: 64
    property color fillColor: useLightInk ? "black" : "white"
    property vector4d overlayDarken: Qt.vector4d(0, 0, 0, 0)

    readonly property var optics: WallpaperSettings.wallpaperOptics
    readonly property var appearance: useLightInk ? optics.dark : optics.light
    readonly property int wallpaperReady: hasWallpaper ? 1 : 0
    readonly property int wallpaperLightInk: useLightInk ? 1 : 0
    readonly property int adaptiveContrast: optics.adaptive ? 1 : 0
    readonly property real wallpaperDpr: Screen.devicePixelRatio
    readonly property int opticalModel: optics.model
    readonly property vector4d opticalParameters: optics.sweeping ? WallpaperSettings.sweepParameters : optics.parameters
    readonly property vector4d opticalDetail: optics.detail
    readonly property vector4d opticalSurface: optics.surface
    readonly property vector4d opticalFlecks: optics.flecks
    readonly property vector4d opticalGemstone: optics.gemstone
    readonly property vector4d opticalExtra: optics.extra
    readonly property vector4d opticalCut: optics.cut
    readonly property vector4d opticalCutOptics: optics.cutOptics
    // Bound only for animated materials, so static ones never repaint on a tick.
    readonly property vector4d opticalTime: optics.animated ? WallpaperSettings.opticalTime : Qt.vector4d(0, 0, 0, 0)
    // RetroGL reads the arcade frame; other materials bind any valid texture.
    readonly property bool retro: optics.model === 15 // GlassMaterials::Retro
    property var retroFrame: retro && arcade.item ? arcade.item : backdrop
    Loader {
        id: arcade
        active: effect.retro
        sourceComponent: ShaderEffectSource {
            width: 160; height: 90
            visible: false
            smooth: false
            live: true
            hideSource: true
            textureSize: Qt.size(160, 90)
            sourceItem: RetroFrame { }
        }
    }
    readonly property matrix4x4 opticalHost: WallpaperSettings.opticalHost(uvOffset.x * 8192, uvOffset.y * 8192)
    readonly property vector4d wallpaperBands: Qt.vector4d(band(optics.ratios.x), band(optics.ratios.y),
                                                            band(optics.ratios.z), band(optics.ratios.w))
    readonly property vector3d wallpaperLens: Qt.vector3d(band(optics.highlightRatio),
                                                            optics.highlightStrength, optics.refraction)
    readonly property vector3d wallpaperTone: optics.color
    readonly property vector4d gradientTop: appearance.top
    readonly property vector4d gradientCenter: appearance.center
    readonly property vector4d gradientBottom: appearance.bottom
    readonly property vector3d finishTint: Qt.vector3d(fillColor.r, fillColor.g, fillColor.b)
    readonly property vector4d finish: Qt.vector4d(appearance.midpoint, appearance.fill, optics.coverage, optics.grain)

    function band(ratio) {
        return Math.min(size.width, size.height) * Math.min(0.4, ratio * optics.calibration)
    }
}
