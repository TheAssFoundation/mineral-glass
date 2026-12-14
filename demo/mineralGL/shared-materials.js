// SPDX-License-Identifier: GPL-3.0-or-later
// Material catalogue and default uniform packing, mirroring
// GlassMaterials::shaderKeys and shaderSettings() in effect/materialmodels.h.

const REFRACTION = .02 / .032; // MagnifyGlassStrength default / reference

// [key, name, family, note, lightness, variants, geology defaults (scale, structure, translucency, polish)]
const geology = [
  ["diamond", "DiamondGL", "gem", "Fire and adamantine lustre", -1],
  ["emerald", "EmeraldGL", "gem", "A garden of veils", 0],
  ["amethyst", "AmethystGL", "gem", "Chevron colour zoning", 0],
  ["aquamarine", "AquamarineGL", "gem", "Sea-blue growth tubes", -1],
  ["topaz", "TopazGL", "gem", "Warm and brilliant", -1, ["Imperial", "Golden", "Sherry"]],
  ["garnet", "GarnetGL", "gem", "Deep wine red", 0],
  ["tourmaline", "TourmalineGL", "gem", "Many-coloured crystal", 0,
    ["Watermelon", "Green (verdelite)", "Pink (rubellite)", "Neon blue (Paraíba)"]],
  ["alexandrite", "AlexandriteGL", "gem", "Shifts colour with the light", 0],
  ["citrine", "CitrineGL", "gem", "Golden quartz", -1],
  ["quartz", "QuartzGL", "gem", "Rock crystal", -1, ["Clear", "Rutilated", "Phantom"], [72, .25, .5, .5]],
  ["rose-quartz", "Rose QuartzGL", "gem", "Milky pink haze", 1],
  ["smoky-quartz", "Smoky QuartzGL", "gem", "Smoke held in glass", 0],
  ["snowflake-obsidian", "Snowflake ObsidianGL", "glass", "Frost in volcanic glass", 0, null, [80, .5, .5, .5]],
  ["rainbow-obsidian", "Rainbow ObsidianGL", "glass", "Iridescent sheen", 0],
  ["moldavite", "MoldaviteGL", "glass", "Sculpted impact glass", 0, null, [64, .5, .5, .45]],
  ["tektite", "TektiteGL", "glass", "Fallen from the sky", 0, null, [60, .5, .5, .4]],
  ["libyan-desert-glass", "Libyan Desert GlassGL", "glass", "Sahara impact glass", 1],
  ["pumice", "PumiceGL", "glass", "Frothy vesicles", 1, null, [44, .5, .5, .5]],
  ["granite", "GraniteGL", "rock", "Interlocking grains", 1, ["Gray", "Pink", "Black", "Red"], [60, .5, .5, .55]],
  ["marble", "MarbleGL", "rock", "Veined and polished", 1,
    ["White", "Black", "Green", "Pink", "Golden", "Multicolored"], [120, .5, .5, .55]],
  ["basalt", "BasaltGL", "rock", "Dark volcanic stone", 0, null, [56, .4, .5, .45]],
  ["slate", "SlateGL", "rock", "Cleaved in layers", 0, ["Blue-gray", "Green", "Plum", "Black"], [80, .5, .5, .45]],
  ["sandstone", "SandstoneGL", "rock", "Wind-laid bands", 1, ["Buff", "Red", "Banded desert"], [70, .5, .5, .5]],
  ["travertine", "TravertineGL", "rock", "Spring-water limestone", 1, null, [70, .5, .5, .5]],
  ["onyx", "OnyxGL", "rock", "Banded chalcedony", 0, ["Black and white", "Honey", "Green"], [90, .5, .5, .55]],
  ["malachite", "MalachiteGL", "rock", "Concentric copper green", 0, null, [110, .5, .5, .55]],
  ["lapis-lazuli", "Lapis LazuliGL", "rock", "Ultramarine with pyrite", 0, null, [80, .5, .5, .55]],
  ["tiger-eye", "Tiger EyeGL", "rock", "Chatoyant fibres", 0, ["Golden", "Blue (hawk’s eye)", "Red"], [80, .5, .5, .55]],
  ["jasper", "JasperGL", "rock", "Opaque picture stone", 0, ["Red", "Picture", "Ocean"], [80, .5, .5, .5]],
  ["geode", "GeodeGL", "rock", "Crystals in a hollow", -1, ["Quartz", "Amethyst", "Agate-filled"], [60, .5, .5, .5]],
  ["pyrite", "PyriteGL", "rock", "Fool's gold", -1, null, [56, .5, .5, .55]],
  ["bismuth", "BismuthGL", "rock", "Iridescent hopper crystals", -1, null, [110, .5, .5, .55]],
];

// The original materials that render without host animation.
const classic = [
  ["liquid", "LiquidGL", "Liquid lens", -1],
  ["milky-opal", "Milky OpalGL", "Play of colour, light body", 1],
  ["black-opal", "Black OpalGL", "Play of colour, dark body", 0],
  ["jade", "JadeGL", "Milky Jade", 1],
  ["patina", "PatinaGL", "Living Copper", 0],
  ["sapphire", "SapphireGL", "Crystalline Sapphire", 0],
  ["amber", "AmberGL", "Fossilized Resin", 0],
  ["labradorite", "LabradoriteGL", "Spectral Flash", 0],
  ["obsidian", "ObsidianGL", "Volcanic Glass", 0],
  ["fluorite", "FluoriteGL", "Layered Crystal", 1],
  ["agate", "AgateGL", "Banded Mineral", 1],
  ["ruby", "RubyGL", "Crystalline Ruby", 0],
];

const MODEL = Object.fromEntries([
  "acrylic", "liquid", "milky-opal", "black-opal", "jade", "patina", "sapphire", "amber", "labradorite",
  "obsidian", "fluorite", "agate", "ruby", "slime", "riptide", "retro", ...geology.map((g) => g[0]),
].map((key, index) => [key, index]));

// Defaults from jadeParameters and patinaParameters.
const JADE = [.5, .5, .5, .42, .5, .5, .6, .62, .5, .6, .55, .5, .88, 1, 0, 1, .6];
const PATINA = [.58, .5, .5, .45, .55, 2.6, 120, .72, .7, .55, .6, .7, .9, 1, 0];
const FLECKS = { "milky-opal": [.12, .28, .35, 1, 0, 0], "black-opal": [.15, .30, .40, 1, 0, 0],
  sapphire: [.34, .24, .24, 1, 0, 0], ruby: [.24, .26, .35, 1, .25, .44] };

export const gemCuts = ["None", "Round brilliant", "Princess", "Emerald", "Asscher", "Cushion", "Radiant", "Oval",
  "Pear", "Marquise", "Heart", "Rose", "Trillion", "Baguette", "Hexagonal", "Raw crystalline", "Irregular facets"];

export const sharedMaterials = [
  ...classic.map(([key, name, note, lightness]) => ({ key, name, note, lightness, family: "classic", variants: [] })),
  ...geology.map(([key, name, family, note, lightness, variants, defaults]) =>
    ({ key, name, family, note, lightness, variants: variants ?? [], defaults: defaults ?? [72, .5, .5, .5] })),
].map((material) => ({ ...material, model: MODEL[material.key] }));

// Light (true) or dark (false) surface; mirrors materialLightness().
export function isLight(material, variant = 0) {
  switch (material.key) {
    case "granite": return variant <= 1;
    case "marble": return !(variant === 1 || variant === 2);
    case "sandstone": return variant !== 1;
    case "onyx": return variant === 2;
    case "jasper": return variant !== 0;
    case "geode": return variant === 2;
    default: return material.lightness === 1;
  }
}

// Uniforms for one material: { variant, cut, cutScale, viewAngle }.
export function uniformsFor(material, { variant = 0, cut = 0, cutScale = 0, viewAngle = 0, orientation = 0 } = {}) {
  const s = { model: material.model, light: isLight(material, variant),
    cut: [cut, cutScale, 1, orientation], cutOptics: [.8, 1, 1, 0] };
  const key = material.key;
  if (key === "liquid") {
    s.parameters = [REFRACTION, 4 * REFRACTION, 0, 1];
    s.surface = [1, 0, 0, 0];
  } else if (key === "milky-opal" || key === "black-opal") {
    s.parameters = [1, 1.45, .86 * REFRACTION, .48];
    s.detail = [1, .84, 62, .78];
    s.surface = [.80, .80, 0, .88];
  } else {
    s.parameters = [REFRACTION, viewAngle, 0, 0];
    s.detail = [1, 1, .72, 0];
    if (key === "jade") {
      s.detail = JADE.slice(0, 4); s.surface = JADE.slice(4, 8); s.flecks = JADE.slice(8, 12);
      s.gemstone = [...JADE.slice(12, 15), 0]; s.extra = [JADE[15], JADE[16], 0, 0];
    } else if (key === "patina") {
      s.detail = PATINA.slice(0, 4); s.surface = PATINA.slice(4, 8); s.flecks = PATINA.slice(8, 12);
      s.gemstone = [...PATINA.slice(12, 15), 0];
    }
    if (key === "obsidian") {
      s.surface = [0, 72, .5, .35];
      s.flecks = [.5, 0, 0, 0];
    } else if (material.family !== "classic") {
      const [scale, structure, translucency, polish] = material.defaults;
      s.surface = [variant, scale, structure, translucency];
      s.flecks = [polish, 0, 0, 0];
    }
  }
  const fleck = FLECKS[key];
  if (fleck) {
    s.flecks = [1, fleck[0], fleck[1], fleck[2]];
    s.gemstone = [fleck[3], fleck[4], fleck[2], fleck[5]];
  }
  return s;
}
