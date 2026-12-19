// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "componentmaterials.h"
#include <QVector3D>
#include <QVector4D>
#include <cmath>
#include <initializer_list>
#include <array>

namespace GlassMaterials {
// The order is part of the shader uniform interface. Config stores these
// names, independently of Acrylic Glass's existing appearance preset IDs.
inline const QStringList shaderKeys = {
    QStringLiteral("acrylic"), QStringLiteral("liquid"), QStringLiteral("milky-opal"), QStringLiteral("black-opal"),
    QStringLiteral("jade"), QStringLiteral("patina"), QStringLiteral("sapphire"), QStringLiteral("amber"),
    QStringLiteral("labradorite"), QStringLiteral("obsidian"), QStringLiteral("fluorite"), QStringLiteral("agate"),
    QStringLiteral("ruby"), QStringLiteral("slime"), QStringLiteral("riptide"),
    QStringLiteral("retro"),
    // Geological materials (geological-material.glsl, profile = model - Diamond).
    QStringLiteral("diamond"), QStringLiteral("emerald"), QStringLiteral("amethyst"), QStringLiteral("aquamarine"),
    QStringLiteral("topaz"), QStringLiteral("garnet"), QStringLiteral("tourmaline"), QStringLiteral("alexandrite"),
    QStringLiteral("citrine"), QStringLiteral("quartz"), QStringLiteral("rose-quartz"), QStringLiteral("smoky-quartz"),
    QStringLiteral("snowflake-obsidian"), QStringLiteral("rainbow-obsidian"), QStringLiteral("moldavite"),
    QStringLiteral("tektite"), QStringLiteral("libyan-desert-glass"), QStringLiteral("pumice"),
    QStringLiteral("granite"), QStringLiteral("marble"), QStringLiteral("basalt"), QStringLiteral("slate"),
    QStringLiteral("sandstone"), QStringLiteral("travertine"), QStringLiteral("onyx"), QStringLiteral("malachite"),
    QStringLiteral("lapis-lazuli"), QStringLiteral("tiger-eye"), QStringLiteral("jasper"), QStringLiteral("geode"),
    QStringLiteral("pyrite"), QStringLiteral("bismuth"),
};
inline const auto shaderKey = QStringLiteral("OpticalShader");
enum ShaderModel { Acrylic, Liquid, MilkyOpal, BlackOpal, Jade, Patina, Sapphire, Amber, Labradorite, Obsidian, Fluorite, Agate, Ruby, Slime, Riptide, Retro,
    Diamond, Emerald, Amethyst, Aquamarine, Topaz, Garnet, Tourmaline, Alexandrite, Citrine, Quartz, RoseQuartz, SmokyQuartz,
    SnowflakeObsidian, RainbowObsidian, Moldavite, Tektite, LibyanDesertGlass, Pumice,
    Granite, Marble, Basalt, Slate, Sandstone, Travertine, Onyx, Malachite, LapisLazuli, TigerEye, Jasper, Geode, Pyrite, Bismuth };
inline constexpr int lastShaderModel = Bismuth;

struct Parameter {
    const char *key;
    double initial;
    double minimum;
    double maximum;
    double step;

    float read(const QJsonObject &values) const {
        return number(values, key, initial, minimum, maximum);
    }
};

inline constexpr std::array liquidParameters{
    Parameter{"refractionGain", 1, 0, 4, 0.05},
    Parameter{"bezelGain", 4, 0, 6, 0.05},
    Parameter{"aberration", 0, 0, 1, 0.05},
    Parameter{"magnification", 1, 0.8, 1.2, 0.01},
    Parameter{"specular", 1, 0, 2, 0.05},
};
inline constexpr std::array opalParameters{
    Parameter{"density", 1, 0, 1, 0.05},
    Parameter{"ior", 1.45, 1, 2, 0.01},
    Parameter{"refraction", .86, 0, 2, 0.05},
    Parameter{"scattering", .48, 0, 1, 0.05},
    Parameter{"depth", 1, 0.1, 2, 0.05},
    Parameter{"spectral", .84, 0, 2, 0.05},
    Parameter{"scale", 62, 12, 160, 1},
    Parameter{"complexity", .78, 0, 1, 0.05},
    Parameter{"parallax", .80, 0, 1.5, 0.05},
    Parameter{"reflectivity", .80, 0, 1.5, 0.05},
    Parameter{"highlight", .88, 0, 2, 0.05},
};
inline constexpr std::array mineralParameters{
    Parameter{"refraction", 1, 0, 2, 0.05},
    Parameter{"viewAngle", 0, -1, 1, 0.05},
};
inline constexpr std::array labradoriteParameters{
    Parameter{"sweep", 0, 0, 1, 1},
    Parameter{"speed", 1, .25, 4, .25},
    Parameter{"spectralOffset", 0, 0, 1, .01},
};
inline constexpr std::array amberParameters{
    Parameter{"inclusionDensity", 1, 0, 2, 0.05},
    Parameter{"inclusionSize", 1, 0.5, 1.55, 0.05},
    Parameter{"inclusionDepth", .72, 0, 1, 0.05},
};
inline constexpr std::array rubyParameters{Parameter{"transparency", 0, 0, 1, .01}};

// Animated materials. Keys, ranges and defaults match FabGUI's SlimeGL and
// RiptideGL settings; switches are stored as 0 or 1.
inline constexpr std::array slimeParameters{
    Parameter{"transparency", .30, 0, 1, .01},
    Parameter{"refraction", 0, 0, 1, .01},
    Parameter{"motion", .65, 0, 2, .01},
    Parameter{"swirl", .63, 0, 1, .01},
    Parameter{"viscosity", .69, 0, 1, .01},
    Parameter{"drips", .55, 0, 1, .01},
    Parameter{"bubbles", .62, 0, 1, .01},
    Parameter{"bubbleSize", 1, .5, 1.6, .01},
    Parameter{"bubbleRandomness", .74, 0, 1, .01},
    Parameter{"glow", .57, 0, 1, .01},
    Parameter{"eyeActivity", .52, 0, 1, .01},
    Parameter{"eyes", 1, 0, 1, 1},
    Parameter{"cursor", 0, 0, 1, 1},
    Parameter{"animated", 1, 0, 1, 1},
    Parameter{"rate", 30, 5, 60, 5},
};
inline constexpr std::array riptideParameters{
    Parameter{"transparency", .42, 0, 1, .01},
    Parameter{"refraction", 0, 0, 1, .01},
    Parameter{"depth", .56, 0, 1, .01},
    Parameter{"clarity", .70, 0, 1, .01},
    Parameter{"color", .48, 0, 1, .01},
    Parameter{"reflection", .60, 0, 1, .01},
    Parameter{"roughness", .31, 0, 1, .01},
    Parameter{"motion", .66, 0, 2, .01},
    Parameter{"waveHeight", .56, 0, 1, .01},
    Parameter{"waveScale", 76, 28, 152, 1},
    Parameter{"steepness", .46, 0, 1, .01},
    Parameter{"currentSpeed", .52, 0, 2, .01},
    Parameter{"currentDirection", 28, 0, 360, 1},
    Parameter{"turbulence", .40, 0, 1, .01},
    Parameter{"ripples", .56, 0, 1, .01},
    Parameter{"caustics", .56, 0, 1, .01},
    Parameter{"causticScale", 49, 15, 126, 1},
    Parameter{"causticMotion", .54, 0, 2, .01},
    Parameter{"wildlife", 1, 0, 1, 1},
    Parameter{"wildlifeDensity", .56, 0, 1, .01},
    Parameter{"bioluminescence", 0, 0, 1, 1},
    Parameter{"planktonDensity", .36, 0, 1, .01},
    Parameter{"planktonGlow", .46, 0, 1, .01},
    Parameter{"foamDensity", .43, 0, 1, .01},
    Parameter{"foamIntensity", .61, 0, 1, .01},
    Parameter{"sunlight", .65, 0, 1, .01},
    Parameter{"moonlight", 0, 0, 1, .01},
    Parameter{"lightDirection", 232, 0, 360, 1},
    Parameter{"lightning", 0, 0, 1, 1},
    Parameter{"lightningFrequency", .46, 0, 1, .01},
    Parameter{"lightningIntensity", .42, 0, 1, .01},
    Parameter{"animated", 1, 0, 1, 1},
    Parameter{"rate", 30, 5, 60, 5},
};

// JadeGL and PatinaGL detail. Order follows the MineralDetail block in
// mineral-material.glsl: five groups of four, the last ones unused.
inline constexpr std::array jadeParameters{
    Parameter{"hue", .5, 0, 1, .01}, Parameter{"milk", .5, 0, 1, .01},
    Parameter{"inclusionTone", .5, 0, 1, .01}, Parameter{"whiteCoverage", .42, 0, 1, .01},
    Parameter{"inclusionDensity", .5, 0, 1, .01}, Parameter{"inclusionSize", .5, 0, 1, .01},
    Parameter{"inclusionComplexity", .6, 0, 1, .01}, Parameter{"sharpness", .62, 0, 1, .01},
    Parameter{"veins", .5, 0, 1, .01}, Parameter{"depth", .6, 0, 1, .01},
    Parameter{"translucency", .55, 0, 1, .01}, Parameter{"scattering", .5, 0, 1, .01},
    Parameter{"opacity", .88, 0, 1, .01}, Parameter{"refraction", 1, 0, 2, .01},
    Parameter{"frost", 0, 0, 12, .1}, Parameter{"saturation", 1, 0, 2, .01},
    Parameter{"polish", .6, 0, 1, .01},
};
inline constexpr std::array patinaParameters{
    Parameter{"coverage", .58, 0, 1, .01}, Parameter{"copper", .5, 0, 1, .01},
    Parameter{"hue", .5, 0, 1, .01}, Parameter{"pale", .45, 0, 1, .01},
    Parameter{"grain", .55, 0, 1, .01}, Parameter{"grainScale", 2.6, 1, 8, .1},
    Parameter{"pattern", 120, 40, 260, 1}, Parameter{"sharpness", .72, 0, 1, .01},
    Parameter{"complexity", .7, 0, 1, .01}, Parameter{"relief", .55, 0, 1, .01},
    Parameter{"reflectivity", .6, 0, 1, .01}, Parameter{"roughness", .7, 0, 1, .01},
    Parameter{"opacity", .9, 0, 1, .01}, Parameter{"refraction", 1, 0, 2, .01},
    Parameter{"frost", 0, 0, 12, .1},
};
inline bool hasDetail(int model) { return model == Jade || model == Patina || model == Labradorite; }

inline constexpr std::array retroParameters{
    Parameter{"genre", 8, 0, 8, 1},          // 0..7 one game, 8 rotates through all
    Parameter{"depth", 2, 1, 2, 1},          // bits per pixel
    Parameter{"palette", 0, 0, 3, 1},        // green, amber, ice, paper
    Parameter{"pixel", 3, 2, 8, .5},
    Parameter{"speed", 1, .25, 3, .05},
    Parameter{"density", .5, 0, 1, .01},
    Parameter{"scanlines", .35, 0, 1, .01},
    Parameter{"persistence", .4, 0, 1, .01},
    Parameter{"curvature", 0, 0, 1, .01},
    Parameter{"transparency", .35, 0, 1, .01},
    Parameter{"refraction", 0, 0, 1, .01},
    Parameter{"animated", 1, 0, 1, 1},
    Parameter{"rate", 30, 5, 60, 5},
};

// A preset resets its material to the defaults above, then applies these.
struct PresetValue { const char *key; double value; };
struct AnimatedPreset { const char *name; std::initializer_list<PresetValue> values; };
inline const std::array<AnimatedPreset, 4> slimePresets{{
    {"Classic Ectoplasm", {}},
    {"Radioactive Ooze", {{"transparency", .22}, {"refraction", .36}, {"motion", 1.2}, {"swirl", .95},
        {"viscosity", .48}, {"drips", .92}, {"bubbles", .96}, {"bubbleSize", 1.23}, {"bubbleRandomness", .9},
        {"glow", 1}, {"eyeActivity", .81}}},
    {"Lazy Slime", {{"transparency", .42}, {"motion", .24}, {"swirl", .29}, {"viscosity", .94}, {"drips", .28},
        {"bubbles", .34}, {"glow", .38}, {"eyeActivity", .19}, {"rate", 15}}},
    {"Extremely Suspicious Slime", {{"transparency", .25}, {"motion", .42}, {"viscosity", .83},
        {"eyeActivity", .94}, {"cursor", 1}}},
}};
inline const std::array<AnimatedPreset, 5> riptidePresets{{
    {"Tropical Lagoon", {{"depth", .10}, {"clarity", .95}, {"color", .03}, {"transparency", .47},
        {"waveHeight", .35}, {"waveScale", 84}, {"steepness", .3}, {"motion", .59}, {"turbulence", .19},
        {"ripples", .38}, {"caustics", .92}, {"causticScale", 43}, {"sunlight", .94}, {"foamDensity", .11},
        {"reflection", .49}}},
    {"Open Ocean", {}},
    {"Midnight Ocean", {{"depth", .73}, {"color", .81}, {"transparency", .22}, {"clarity", .54},
        {"sunlight", .04}, {"moonlight", .84}, {"reflection", .76}, {"roughness", .25}, {"motion", .52},
        {"waveScale", 96}, {"waveHeight", .51}, {"caustics", .27}, {"foamDensity", .24}, {"wildlife", 0},
        {"bioluminescence", 1}, {"planktonDensity", .47}, {"planktonGlow", .78}}},
    {"Raging Riptide", {{"depth", .77}, {"color", .37}, {"transparency", .19}, {"refraction", .48},
        {"clarity", .34}, {"sunlight", .22}, {"moonlight", .31}, {"reflection", .77}, {"roughness", .57},
        {"motion", 1.08}, {"waveHeight", 1}, {"waveScale", 61}, {"steepness", .91}, {"currentSpeed", 1.2},
        {"turbulence", .91}, {"ripples", .84}, {"foamDensity", .92}, {"foamIntensity", .88}, {"caustics", .24},
        {"wildlife", 0}, {"lightning", 1}}},
    {"Glassy Sea", {{"depth", .38}, {"color", .49}, {"transparency", .49}, {"clarity", .81}, {"motion", .29},
        {"waveHeight", .31}, {"waveScale", 145}, {"steepness", .16}, {"turbulence", .05}, {"currentSpeed", .19},
        {"ripples", .09}, {"foamDensity", 0}, {"reflection", .94}, {"roughness", .06}, {"caustics", .30},
        {"wildlifeDensity", .27}}},
}};

inline const std::array<AnimatedPreset, 4> retroPresets{{
    {"Pocket Arcade", {}},
    {"Amber Mainframe", {{"palette", 1}, {"depth", 1}, {"scanlines", .7}, {"persistence", .8}, {"curvature", .45}, {"pixel", 4}}},
    {"Frantic Cabinet", {{"palette", 2}, {"speed", 2.4}, {"density", 1}, {"pixel", 2.5}, {"scanlines", .2}, {"persistence", .65}}},
    {"Mosaic Lens", {{"palette", 3}, {"transparency", .8}, {"refraction", 1}, {"pixel", 6}, {"scanlines", 0}, {"persistence", .2}}},
}};

inline bool isAnimated(int model) { return model == Slime || model == Riptide || model == Retro; }
inline bool isGeological(int model) { return model >= Diamond && model <= lastShaderModel; }
// Stones that share the mineral refraction, view angle and tint controls.
inline bool isMineral(int model) { return (model >= Jade && model <= Ruby) || isGeological(model); }

// Gem Cut: facet geometry that any material except Classic glass can wear.
// It is one setting for the whole desktop, independent of the material.
enum GemCut { CutNone, CutRound, CutPrincess, CutEmerald, CutAsscher, CutCushion, CutRadiant, CutOval, CutPear,
    CutMarquise, CutHeart, CutRose, CutTrillion, CutBaguette, CutHexagonal, CutRaw, CutIrregular };
inline constexpr std::array gemCutParameters{
    Parameter{"cut", 0, 0, CutIrregular, 1},
    Parameter{"scale", 0, 0, 480, 1},           // stone height in px; 0 fits one stone to the surface
    Parameter{"depth", 1, 0, 2, .05},           // facet slope multiplier
    Parameter{"orientation", 0, -180, 180, 1},  // degrees
    Parameter{"sharpness", .8, 0, 1, .01},
    Parameter{"internalReflection", 1, 0, 2, .05},
    Parameter{"dispersion", 1, 0, 2, .05},
};

// Geology settings: stored per material, like the fleck settings, so each
// stone keeps its own. ObsidianGL uses them too (banding and translucency).
inline bool hasGeology(int model) { return model == Obsidian || isGeological(model); }
inline constexpr std::array geologyParameters{
    Parameter{"variant", 0, 0, 5, 1},
    Parameter{"scale", 72, 16, 320, 1},
    Parameter{"structure", .5, 0, 1, .01},
    Parameter{"translucency", .5, 0, 1, .01},
    Parameter{"polish", .5, 0, 1, .01},
    Parameter{"fracture", 0, 0, 1, .01},
};

// How many named variants a material has (named in the settings module).
inline int geologyVariantCount(int model)
{
    switch (model) {
    case Topaz: case Quartz: case Sandstone: case Onyx: case TigerEye: case Jasper: case Geode: return 3;
    case Tourmaline: case Granite: case Slate: return 4;
    case Marble: return 6;
    default: return 0;
    }
}

// Coordinated defaults: each stone starts from its own scale, structure,
// translucency and finish.
inline auto geologyDefaults(int model)
{
    auto p = geologyParameters;
    const auto set = [&p](double scale, double structure, double translucency, double polish) {
        p[1].initial = scale;
        p[2].initial = structure;
        p[3].initial = translucency;
        p[4].initial = polish;
    };
    switch (model) {
    case Obsidian: set(72, .5, .35, .5); break;
    case Quartz: set(72, .25, .5, .5); break;
    case SnowflakeObsidian: set(80, .5, .5, .5); break;
    case Moldavite: set(64, .5, .5, .45); break;
    case Tektite: set(60, .5, .5, .4); break;
    case Pumice: set(44, .5, .5, .5); break;
    case Granite: set(60, .5, .5, .55); break;
    case Marble: set(120, .5, .5, .55); break;
    case Basalt: set(56, .4, .5, .45); break;
    case Slate: set(80, .5, .5, .45); break;
    case Sandstone: set(70, .5, .5, .5); break;
    case Travertine: set(70, .5, .5, .5); break;
    case Onyx: set(90, .5, .5, .55); break;
    case Malachite: set(110, .5, .5, .55); break;
    case LapisLazuli: set(80, .5, .5, .55); break;
    case TigerEye: set(80, .5, .5, .55); break;
    case Jasper: set(80, .5, .5, .5); break;
    case Geode: set(60, .5, .5, .5); break;
    case Pyrite: set(56, .5, .5, .55); break;
    case Bismuth: set(110, .5, .5, .55); break;
    default: break;
    }
    p[0].maximum = std::max(0, geologyVariantCount(model) - 1);
    return p;
}

inline constexpr std::array fleckParameters{
    Parameter{"stripeContrast", .12, 0, 1, .05},
    Parameter{"stripeSpacing", .28, .12, 1, .02},
    Parameter{"iridescence", .35, 0, 1, .05},
    Parameter{"grainSize", 1, .5, 1.5, .01},
    Parameter{"grainSizeRandomness", 0, 0, 1, .01},
    Parameter{"inclusions", 0, 0, 1, .01},
};

inline bool hasFlecks(int model)
{
    return model == MilkyOpal || model == BlackOpal || model == Sapphire || model == Ruby;
}

inline auto fleckDefaults(int model)
{
    auto parameters = fleckParameters;
    if (model == BlackOpal) {
        parameters[0].initial = .15;
        parameters[1].initial = .30;
        parameters[2].initial = .40;
    } else if (model == Sapphire) {
        parameters[0].initial = .34;
        parameters[1].initial = .24;
        parameters[2].initial = .24;
    } else if (model == Ruby) {
        parameters[0].initial = .24;
        parameters[1].initial = .26;
        parameters[4].initial = .25;
        parameters[5].initial = .44;
    }
    return parameters;
}

// -1 keeps adaptive palette behavior for materials without a fixed polarity.
// Geological materials mirror geoLightness in geological-material.glsl.
inline int materialLightness(int model, float variantValue = 0)
{
    const int variant = int(std::lround(variantValue));
    switch (model) {
    case MilkyOpal: case Jade: case Fluorite: case Agate: return 1;
    case BlackOpal: case Sapphire: case Ruby: case Slime: case Riptide: case Retro: return 0;
    case RoseQuartz: case LibyanDesertGlass: case Pumice: case Travertine: return 1;
    case Granite: return variant <= 1 ? 1 : 0;
    case Marble: return variant == 1 || variant == 2 ? 0 : 1;
    case Sandstone: return variant == 1 ? 0 : 1;
    case Onyx: return variant == 0 ? 0 : variant == 1 ? -1 : 1;
    case Jasper: return variant == 0 ? 0 : 1;
    case Geode: return variant == 1 ? 0 : variant == 2 ? 1 : -1;
    case Diamond: case Aquamarine: case Topaz: case Citrine: case Quartz: case Pyrite: case Bismuth: return -1;
    default: return isGeological(model) ? 0 : -1;
    }
}

inline double mineralTintLightness(const QJsonObject &tints, const QString &material)
{
    const double tint = tints.value(material).toDouble();
    return std::isfinite(tint) ? std::clamp(tint, -1.0, 1.0) : 0.0;
}

struct ShaderSettings {
    int model = Acrylic;
    QVector4D optics;
    QVector4D detail;
    QVector4D surface;
    QVector4D flecks;
    QVector4D gemstone;
    QVector4D extra;
    // Gem cut: kind, stone height px, facet depth, orientation (radians);
    // facet sharpness, internal reflection, dispersion.
    QVector4D cut;
    QVector4D cutOptics;
    // Animated materials: phase speeds (x, y, z), update interval in
    // milliseconds (0 = frozen) and the features computed by the host.
    QVector3D speeds;
    int interval = 0;
    float eyeActivity = 0;      // SlimeGL; 0 hides the eyes
    bool cursorAware = false;   // SlimeGL
    float lightningFrequency = 0, lightningIntensity = 0; // RiptideGL; frequency 0 = off
    bool wildlife = false;      // RiptideGL
    int retroGenre = 8;         // RetroGL
    float retroDensity = .5f;   // RetroGL

    bool sweeping() const { return model == Labradorite && interval > 0; }
};

inline ShaderSettings shaderSettings(const QJsonObject &profile)
{
    ShaderSettings result;
    result.model = std::max(0, int(shaderKeys.indexOf(profile.value(shaderKey).toString())));
    const float refraction = number(profile.value(QStringLiteral("values")).toObject(),
                                   "MagnifyGlassStrength", .02, 0, .2) / .032f;
    const auto profiles = profile.value(QStringLiteral("shaderProfiles")).toObject();
    if (result.model != Acrylic) {
        const auto values = profiles.value(QStringLiteral("gemcut")).toObject();
        const auto v = [&](size_t i) { return gemCutParameters[i].read(values); };
        result.cut = {float(std::lround(v(0))), v(1), v(2), v(3) * float(M_PI / 180)};
        result.cutOptics = {v(4), v(5), v(6), 0};
    }
    if (hasFlecks(result.model)) {
        const auto values = profiles.value(QStringLiteral("flecks")).toObject().value(shaderKeys.at(result.model)).toObject();
        const auto p = fleckDefaults(result.model);
        const float iridescence = p[2].read(values);
        result.flecks = {values.value(QStringLiteral("striations")).toBool(true) ? 1.f : 0.f,
                         p[0].read(values), p[1].read(values), iridescence};
        result.gemstone = {p[3].read(values), p[4].read(values), iridescence, p[5].read(values)};
    }
    if (result.model == Liquid) {
        const auto &p = liquidParameters;
        const auto values = profiles.value(QStringLiteral("liquid")).toObject();
        result.optics = {p[0].read(values) * refraction, p[1].read(values) * refraction, p[2].read(values), p[3].read(values)};
        result.surface.setX(p[4].read(values));
    } else if (result.model == MilkyOpal || result.model == BlackOpal) {
        const auto &p = opalParameters;
        const auto values = profiles.value(QStringLiteral("opal")).toObject();
        result.optics = {p[0].read(values), p[1].read(values), p[2].read(values) * refraction, p[3].read(values)};
        result.detail = {p[4].read(values), p[5].read(values), p[6].read(values), p[7].read(values)};
        result.surface = {p[8].read(values), p[9].read(values), 0, p[10].read(values)};
    } else if (result.model == Slime) {
        const auto values = profiles.value(QStringLiteral("slime")).toObject();
        const auto v = [&](size_t i) { return slimeParameters[i].read(values); };
        result.optics = {v(0), v(1), v(3), v(4)};
        result.detail = {v(5), v(6), v(7), v(8)};
        result.surface.setX(v(9));
        const bool eyes = v(11) >= .5f;
        result.eyeActivity = eyes ? std::max(v(10), .001f) : 0;
        result.cursorAware = v(12) >= .5f;
        result.speeds = {(v(2) > 0 || v(5) > 0 || v(6) > 0) ? 1.f : 0.f, v(2), eyes ? v(10) * 2 : 0};
        if (v(13) >= .5f && !result.speeds.isNull()) result.interval = qRound(1000 / v(14));
    } else if (result.model == Riptide) {
        const auto values = profiles.value(QStringLiteral("riptide")).toObject();
        const auto v = [&](size_t i) { return riptideParameters[i].read(values); };
        const float radians = float(M_PI / 180);
        result.optics = {v(0), v(1), v(2), v(3)};
        result.detail = {v(8), v(9), v(10), v(13)};
        result.surface = {v(25), v(26), v(27) * radians, 0};
        result.flecks = {v(4), v(5), v(6), v(19)};
        result.gemstone = {v(12) * radians, v(14), v(15), v(16)};
        result.extra = {v(23), v(24), v(20) >= .5f ? v(21) : 0, v(22)};
        result.wildlife = v(18) >= .5f && v(19) > 0;
        if (v(28) >= .5f) {
            result.lightningFrequency = v(29);
            result.lightningIntensity = v(30);
        }
        result.speeds = {v(7), v(7) * v(17), v(7) * v(11)};
        if (v(31) >= .5f && !result.speeds.isNull()) result.interval = qRound(1000 / v(32));
    } else if (result.model == Retro) {
        const auto values = profiles.value(QStringLiteral("retro")).toObject();
        const auto v = [&](size_t i) { return retroParameters[i].read(values); };
        result.optics = {v(3), v(1), v(2), v(9)};
        result.detail = {v(6), v(7), v(8), v(10)};
        result.extra = {160, 90, 0, 0};
        result.retroGenre = qRound(v(0));
        result.retroDensity = v(5);
        result.speeds = {v(4), 0, 0};
        if (v(11) >= .5f) result.interval = qRound(1000 / v(12));
    } else if (result.model >= Jade) {
        const auto &p = mineralParameters;
        const auto values = profiles.value(QStringLiteral("mineral")).toObject();
        const float tint = mineralTintLightness(profiles.value(QStringLiteral("mineralTints")).toObject(),
                                                shaderKeys.at(result.model));
        result.optics = {p[0].read(values) * refraction, p[1].read(values), tint, 0};
        if (result.model == Ruby)
            result.optics.setW(rubyParameters[0].read(profiles.value(QStringLiteral("ruby")).toObject()));
        const auto &a = amberParameters;
        const auto amber = profiles.value(QStringLiteral("amber")).toObject();
        result.detail = {a[0].read(amber), a[1].read(amber), a[2].read(amber), 0};
        if (result.model == Labradorite) {
            const auto lab = profiles.value(QStringLiteral("labradorite")).toObject();
            result.detail.setW(labradoriteParameters[2].read(lab));
            if (labradoriteParameters[0].read(lab) >= .5f) {
                result.speeds.setX(labradoriteParameters[1].read(lab));
                // On slow passes the peak travels only a fraction of a
                // plate per second. Avoid paying for 30 full draws there.
                result.interval = result.speeds.x() <= .5f ? 50 : 33;
            }
        } else if (result.model == Jade) {
            const auto values = profiles.value(QStringLiteral("jade")).toObject();
            const auto v = [&](size_t i) { return jadeParameters[i].read(values); };
            result.detail = {v(0), v(1), v(2), v(3)};
            result.surface = {v(4), v(5), v(6), v(7)};
            result.flecks = {v(8), v(9), v(10), v(11)};
            result.gemstone = {v(12), v(13), v(14), 0};
            result.extra = {v(15), v(16), 0, 0};
        } else if (result.model == Patina) {
            const auto values = profiles.value(QStringLiteral("patina")).toObject();
            const auto v = [&](size_t i) { return patinaParameters[i].read(values); };
            result.detail = {v(0), v(1), v(2), v(3)};
            result.surface = {v(4), v(5), v(6), v(7)};
            result.flecks = {v(8), v(9), v(10), v(11)};
            result.gemstone = {v(12), v(13), v(14), 0};
        }
        if (hasGeology(result.model)) {
            // surface = (variant, scale, structure, translucency); flecks = (polish, fracture).
            const auto values = profiles.value(QStringLiteral("geology")).toObject().value(shaderKeys.at(result.model)).toObject();
            const auto p = geologyDefaults(result.model);
            result.surface = {std::round(p[0].read(values)), p[1].read(values), p[2].read(values), p[3].read(values)};
            result.flecks = {p[4].read(values), p[5].read(values), 0, 0};
        }
    }
    return result;
}
}
