// SPDX-License-Identifier: AGPL-3.0-or-later
// The Mineral Glass showcase. Chapter I draws the original fifteen materials
// with FabGUI's renderer (see sync-from-fabgui.sh). The One Pane and chapters
// II to IV draw with the desktop's own shader files (see mineralGL/shared-glass.js).
import { LiquidGlass } from "./liquidGL/fabgui-glass.js";
import { minerals } from "./mineralGL/profiles.js";
import { slimeEyePose } from "./mineralGL/slime-eyes.js";
import { riptideRanges, riptideChecks } from "./mineralGL/riptide-settings.js";
import { retroRanges } from "./mineralGL/retro-settings.js";
import { jadeRanges, patinaRanges } from "./mineralGL/mineral-detail-settings.js";
import { createArcade } from "./mineralGL/retro-games.js";
import { SharedGlass, loadSharedShader, loadChapterShader } from "./mineralGL/shared-glass.js";
import { sharedMaterials, gemCuts, uniformsFor, isLight } from "./mineralGL/shared-materials.js";
import { createClock } from "./clock.js";
import { createCursors } from "./cursors.js";

const status = document.querySelector("#status");
const DPR = Math.max(1, Math.min(2, (devicePixelRatio || 1) * Math.min(1, innerWidth / 1200)));
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
let running = !reduced.matches;
let clock = 0;

// ---------------------------------------------------------------------------
// Backdrops: ribbons and discs with hard edges, so bending shows.

function makeBackdrop(width, height, { sky, colors, ring = false, embers = 0, seed = 0 }) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const pen = canvas.getContext("2d", { alpha: false });
  const blurred = document.createElement("canvas");
  blurred.width = width >> 1;
  blurred.height = height >> 1;
  const soft = blurred.getContext("2d", { alpha: false });
  const ringArt = ring ? drawRing(Math.min(width, height) * .44) : null;
  const sparks = Array.from({ length: embers }, (_, i) => ({
    x: (Math.sin(i * 91.7 + seed) * .5 + .5) * width, phase: (i * .618) % 1,
    speed: .05 + .06 * ((i * .37) % 1), size: 1.5 + 3 * ((i * .71) % 1) }));

  function draw(time) {
    const gradient = pen.createLinearGradient(0, 0, width, height);
    gradient.addColorStop(0, sky[0]);
    gradient.addColorStop(.55, sky[1]);
    gradient.addColorStop(1, sky[2]);
    pen.fillStyle = gradient;
    pen.fillRect(0, 0, width, height);
    if (ringArt) {
      const glow = pen.createRadialGradient(width / 2, height / 2, 0, width / 2, height / 2, height * .62);
      glow.addColorStop(0, `rgba(255,${110 + 30 * Math.sin(time * 1.3)},30,.42)`);
      glow.addColorStop(1, "rgba(255,90,20,0)");
      pen.fillStyle = glow;
      pen.fillRect(0, 0, width, height);
    }
    for (let i = 0; i < 9; i++) {
      const x = (i * 157 + seed * 31 + time * (12 + i * 3)) % (width + 240) - 120;
      const y = height * (.2 + .6 * ((i * .37 + seed * .11) % 1)) + Math.sin(time * .4 + i) * 40;
      pen.fillStyle = colors[i % colors.length] + "55";
      pen.beginPath();
      pen.arc(x, y, 34 + (i % 4) * 22, 0, 6.2832);
      pen.fill();
    }
    pen.lineWidth = 5;
    pen.lineCap = "round";
    for (let i = 0; i < colors.length; i++) {
      pen.strokeStyle = colors[i];
      pen.beginPath();
      for (let x = -20; x <= width + 20; x += 20) {
        const y = height * (i + .7) / (colors.length + .4)
          + Math.sin(x * .008 + time * (.5 + i * .07) + i * 1.7 + seed) * 46 + Math.sin(x * .021 - time * .3 + i) * 14;
        if (x < 0) pen.moveTo(x, y); else pen.lineTo(x, y);
      }
      pen.stroke();
    }
    if (ringArt) {
      pen.save();
      pen.translate(width / 2, height / 2);
      pen.rotate(time * .12);
      pen.drawImage(ringArt, -ringArt.width / 2, -ringArt.height / 2);
      pen.restore();
    }
    for (const spark of sparks) {
      const t = (spark.phase + time * spark.speed) % 1;
      const y = height * (1.05 - t * 1.15);
      const x = spark.x + Math.sin(time * 1.7 + spark.phase * 40) * 18;
      pen.fillStyle = `rgba(255,${150 + 80 * (1 - t)},60,${(1 - t) * .9})`;
      pen.beginPath();
      pen.arc(x, y, spark.size * (1 - t * .6), 0, 6.2832);
      pen.fill();
    }
    soft.filter = "blur(4px)";
    soft.drawImage(canvas, 0, 0, blurred.width, blurred.height);
  }
  return { canvas, blurred, draw, width, height };
}

// The One Ring: a band of gold with the inscription burning on it.
function drawRing(radius) {
  const size = Math.ceil(radius * 2 + 80);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const pen = canvas.getContext("2d");
  const c = size / 2, band = radius * .16;
  const gold = pen.createRadialGradient(c, c, radius - band, c, c, radius + band);
  gold.addColorStop(0, "#5a3507");
  gold.addColorStop(.35, "#f1c35a");
  gold.addColorStop(.5, "#fff0b8");
  gold.addColorStop(.68, "#d69a2c");
  gold.addColorStop(1, "#4a2a05");
  pen.lineWidth = band * 2;
  pen.strokeStyle = gold;
  pen.shadowColor = "#ffb34a";
  pen.shadowBlur = 30;
  pen.beginPath();
  pen.arc(c, c, radius, 0, 6.2832);
  pen.stroke();
  pen.shadowBlur = 0;
  const words = "One theme to rule them all · one theme to bind them · ".toUpperCase();
  pen.font = `700 ${Math.round(band * .82)}px Cinzel, Palatino, Georgia, serif`;
  pen.fillStyle = "#ff5a12";
  pen.shadowColor = "#ff8a2a";
  pen.shadowBlur = 12;
  pen.textAlign = "center";
  pen.textBaseline = "middle";
  const step = 6.2832 / words.length;
  for (let i = 0; i < words.length; i++) {
    pen.save();
    pen.translate(c, c);
    pen.rotate(i * step);
    pen.translate(0, -radius);
    pen.fillText(words[i], 0, 0);
    pen.restore();
  }
  return canvas;
}

// ---------------------------------------------------------------------------
// Chapter I: the original materials through FabGUI's renderer.

const initial = (ranges) => Object.fromEntries(Object.values(ranges).flat().map((range) => [range[0], range[6]]));
const gem = { grainSize: 1, grainSizeRandomness: 0, iridescence: 0, inclusions: 0 };
const base = {
  glassEnabled: true, material: "liquid", mineralProfile: "jade",
  tint: 24, glassFrost: 6, refractionIndex: 1.5, refractionStrength: .65, thickness: 24, bevelWidth: .18,
  curvature: .68, dispersion: .2, specular: .8, caustics: .3, colorBleed: 0,
  opalRefraction: .86, opalDensity: 1, opalScattering: .48, opalSpectrum: .84, opalScale: 62, opalDepth: 1,
  rubyTransparency: 0,
  gemstones: { sapphire: { ...gem }, ruby: { ...gem, grainSizeRandomness: .25, iridescence: .35, inclusions: .44 },
    "milky-opal": { ...gem, iridescence: .35 }, "black-opal": { ...gem, iridescence: .35 } },
  slimeTransparency: .30, slimeRefraction: .2, slimeMotion: .65, slimeSwirl: .63, slimeViscosity: .69, slimeDrips: .55,
  slimeBubbles: .62, slimeBubbleSize: 1, slimeBubbleRandomness: .74, slimeGlow: .57, slimeEyeActivity: .7,
  ...initial(riptideRanges), ...riptideChecks, oceanRefraction: .25,
  ...initial(retroRanges), retroRefraction: 0, ...initial(jadeRanges), ...initial(patinaRanges),
  dim: 0, bloom: 0, particles: 0, aurora: 0, grain: 0, vignette: 0,
};

const elders = [
  { name: "LiquidGL", note: "Liquid lens", settings: { material: "liquid" } },
  { name: "Milky OpalGL", note: "Play of colour, light body", settings: { material: "opal" }, night: 0, light: true },
  { name: "Black OpalGL", note: "Play of colour, dark body", settings: { material: "opal" }, night: 1 },
  ...minerals.filter((profile) => !profile.renderer).map((profile) => ({
    name: profile.name, note: profile.variant, light: profile.light,
    settings: { material: "mineral", mineralProfile: profile.key },
  })),
  { name: "SlimeGL", note: "Living ectoplasm", kind: "slime", settings: { material: "mineral", mineralProfile: "slime" } },
  { name: "RiptideGL", note: "Living ocean", kind: "riptide", settings: { material: "mineral", mineralProfile: "riptide" } },
  { name: "RetroGL", note: "An arcade inside", kind: "retro", settings: { material: "mineral", mineralProfile: "retro" } },
];

async function startElders(schedule, setMotion) {
  const WIDTH = 1200, HEIGHT = 760;
  const stage = document.querySelector("#stage");
  const frame = document.querySelector("#frame");
  const art = makeBackdrop(WIDTH, HEIGHT, { sky: ["#141a2c", "#2a2140", "#0e2a33"],
    colors: ["#6e9cc8", "#a484c6", "#68c4ae", "#ca9c76", "#e6c15a", "#76bae4", "#d490b0", "#84d09c"] });
  const output = document.querySelector("#backdrop").getContext("bitmaprenderer");
  if (typeof OffscreenCanvas !== "function" || !output) throw new Error("Offscreen canvas compositing is unavailable");
  const renderer = new LiquidGlass(new OffscreenCanvas(1, 1), output);
  const shaders = [
    ["opalGL/opal.glsl", "prepareOpal"], ["mineralGL/mineral.glsl", "prepareMineral"],
    ["mineralGL/slime.glsl", "prepareSlime"], ["mineralGL/riptide.glsl", "prepareRiptide"],
    ["mineralGL/retro.glsl", "prepareRetro"],
  ];
  for (const [url, prepare] of shaders) {
    renderer[prepare](await loadChapterShader(new URL(url, import.meta.url), new URL("../", import.meta.url)));
  }
  renderer.resize(WIDTH, HEIGHT, DPR);

  let focused = -1;
  for (const [index, material] of elders.entries()) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = material.light ? "tile light" : "tile";
    const layer = document.createElement("canvas");
    layer.setAttribute("aria-hidden", "true");
    const label = document.createElement("span");
    label.className = "label";
    label.innerHTML = `<b></b><small></small>`;
    label.firstChild.textContent = material.name;
    label.lastChild.textContent = material.note;
    button.append(layer, label);
    button.addEventListener("click", () => select(focused === index ? -1 : index));
    stage.append(button);
    Object.assign(material, { button, layer, context: layer.getContext("bitmaprenderer"), seed: 17 + index * 7 });
  }
  const allButton = document.querySelector("#all");
  const angleControl = document.querySelector("#labradorite-view");
  const angle = document.querySelector("#view-angle");
  const angleText = angleControl.querySelector('output[for="view-angle"]');
  const sweep = document.querySelector("#play-sweep");
  const speed = document.querySelector("#sweep-speed");
  let manualAngle = angle.valueAsNumber, sweepPhase = 0;
  // Scrubbing takes over from playback; switching playback off instead
  // restores the manual angle, just like the desktop material.
  angle.addEventListener("input", () => {
    sweep.checked = false;
    manualAngle = angle.valueAsNumber;
    angleText.value = manualAngle.toFixed(2);
    schedule();
  });
  sweep.addEventListener("change", () => {
    sweepPhase = Math.asin(manualAngle);
    if (sweep.checked && !running) setMotion(true);
    if (!sweep.checked) {
      angle.value = manualAngle;
      angleText.value = manualAngle.toFixed(2);
    }
    schedule();
  });
  speed.addEventListener("input", () => {
    angleControl.querySelector('output[for="sweep-speed"]').value = `${speed.valueAsNumber.toFixed(2)}×`;
  });
  function viewAngle(elapsed) {
    if (!sweep.checked) return manualAngle;
    // Use the stage clock so pause and visibility apply to the sweep too.
    sweepPhase = (sweepPhase + elapsed * speed.valueAsNumber * (2 * Math.PI / 9)) % (2 * Math.PI);
    const value = Math.sin(sweepPhase);
    angle.value = value;
    angleText.value = value.toFixed(2);
    return value; // Never quantize the shader to the slider's manual steps.
  }
  function select(index) {
    focused = index;
    allButton.hidden = index < 0;
    angleControl.hidden = elders[index]?.settings.mineralProfile !== "labradorite";
    layout();
  }
  allButton.addEventListener("click", () => select(-1));

  // Grid of five by three, or one large pane for the close-up.
  function layout() {
    for (const [index, material] of elders.entries()) {
      const shown = focused < 0 || focused === index;
      material.button.hidden = !shown;
      material.button.classList.toggle("focus", focused === index);
      if (!shown) continue;
      const box = focused === index ? [150, 110, 900, 540, 44]
        : [30 + (index % 5) * 232, 26 + Math.floor(index / 5) * 244, 212, 220, 26];
      const [x, y, w, h, radius] = box;
      material.box = [x, y, w, h, radius, material.seed];
      const { scaleX, scaleY } = renderer;
      const cx = Math.floor(x * scaleX), cy = Math.floor(y * scaleY);
      const cw = Math.ceil((x + w) * scaleX) - cx, ch = Math.ceil((y + h) * scaleY) - cy;
      material.crop = [cx, cy, cw, ch];
      Object.assign(material.button.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px`,
        borderRadius: `${radius}px` });
      Object.assign(material.layer.style, { left: `${cx / scaleX - x}px`, top: `${cy / scaleY - y}px`,
        width: `${cw / scaleX}px`, height: `${ch / scaleY}px` });
      material.layer.width = cw;
      material.layer.height = ch;
    }
  }
  layout();
  fitStage(frame, stage, WIDTH);

  const arcade = createArcade(2026);
  return {
    frame,
    render(elapsed) {
      art.draw(clock);
      renderer.upload(art.canvas, WIDTH, HEIGHT);
      renderer.compose(base, true, clock, 0);
      if (arcade.step(elapsed, { genre: 8, speed: 1, density: .6 }) || !renderer.frameSize)
        renderer.uploadFrame(arcade.frame, arcade.width, arcade.height);
      for (const [index, material] of elders.entries()) {
        if (focused >= 0 && focused !== index) continue;
        const settings = { ...base, ...material.settings };
        if (focused === index && settings.mineralProfile === "labradorite") settings.mineralViewAngle = viewAngle(elapsed);
        const [, , w, h] = material.box;
        if (material.kind === "retro" && focused === index) settings.retroPixel = h / arcade.height;
        const plate = { box: material.box, crop: material.crop, context: material.context };
        let animation;
        if (material.kind === "slime") {
          const radius = Math.min(24, h * .16, w / 11);
          plate.eyeHost = [w * .5, h * .42, radius];
          animation = { time: clock, flow: clock * settings.slimeMotion,
            eyes: slimeEyePose(clock * settings.slimeEyeActivity * 2, settings.slimeEyeActivity) };
        } else if (material.kind === "riptide") {
          plate.wildlifeHost = true;
          animation = { moving: running, phases: [clock * settings.oceanMotion,
            clock * settings.oceanMotion * settings.oceanCausticMotion, clock * settings.oceanMotion * settings.oceanCurrentSpeed] };
        }
        renderer.paint(settings, [], [plate], clock, material.night ?? 0, animation);
      }
    },
  };
}

// ---------------------------------------------------------------------------
// Stages drawn by the shared desktop shader.

function fitStage(frame, stage, width) {
  const fit = () => { stage.style.transform = `scale(${frame.clientWidth / width})`; };
  new ResizeObserver(fit).observe(frame);
  fit();
}

function createFrame(width, height, label) {
  const frame = document.createElement("div");
  frame.className = "frame";
  frame.style.aspectRatio = `${width} / ${height}`;
  const stage = document.createElement("div");
  stage.className = "stage";
  Object.assign(stage.style, { width: `${width}px`, height: `${height}px` });
  const canvas = document.createElement("canvas");
  canvas.className = "stage-canvas";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", label);
  stage.append(canvas);
  frame.append(stage);
  return { frame, stage, canvas };
}

function prepareCanvas(canvas, width, height) {
  canvas.width = Math.round(width * DPR);
  canvas.height = Math.round(height * DPR);
  Object.assign(canvas.style, { width: `${width}px`, height: `${height}px` });
  return canvas.getContext("2d", { alpha: false });
}

// Pointer tilt: each stone turns towards the pointer, as if held to the light.
function trackPointer(frame, stage, width) {
  const pointer = { x: null, y: null };
  frame.addEventListener("pointermove", (event) => {
    const rect = frame.getBoundingClientRect();
    pointer.x = (event.clientX - rect.left) / rect.width * width;
    pointer.y = (event.clientY - rect.top) / rect.height * (rect.height / rect.width * width);
  });
  frame.addEventListener("pointerleave", () => { pointer.x = null; });
  return pointer;
}

const families = {
  gem: { columns: 6, tile: [176, 200], label: "Twelve gemstones refracting a moving backdrop",
    cut: 1, art: { sky: ["#0b0f1f", "#1c1430", "#06222a"], seed: 3,
      colors: ["#e6c15a", "#76bae4", "#d490b0", "#84d09c", "#a484c6", "#ffe9a8", "#6e9cc8", "#ca9c76"] } },
  glass: { columns: 6, tile: [176, 230], label: "Six natural glasses over a lava-lit backdrop",
    cut: 0, art: { sky: ["#1a0705", "#3a1206", "#120806"], seed: 7, embers: 40,
      colors: ["#ff7a2a", "#ffb347", "#e04a1a", "#ffd27a", "#b8321a", "#ff9a52", "#f2d0a0", "#ff6030"] } },
  rock: { columns: 7, tile: [150, 196], label: "Fourteen rocks and minerals over a cave backdrop",
    cut: 0, art: { sky: ["#0d0f14", "#1b1a22", "#10171c"], seed: 11,
      colors: ["#8fa3b8", "#c9a36a", "#6fb5a6", "#d4cfc4", "#9b7fc0", "#e6c15a", "#7d9cc8", "#c98a6a"] } },
};

function createSharedStage(section, family, spec, summon) {
  const materials = sharedMaterials.filter((material) => material.family === family);
  const [tw, th] = spec.tile;
  const columns = spec.columns, rows = Math.ceil(materials.length / columns);
  const width = 1200, pad = 26;
  const gap = Math.floor((width - 2 * pad - columns * tw) / (columns - 1));
  const height = pad * 2 + rows * th + (rows - 1) * gap;
  const { frame, stage, canvas } = createFrame(width, height, spec.label);
  section.append(frame);
  const context = prepareCanvas(canvas, width, height);
  fitStage(frame, stage, width);
  const art = makeBackdrop(width, height, spec.art);
  const pointer = trackPointer(frame, stage, width);
  const state = { cut: spec.cut, field: false };

  const tiles = materials.map((material, index) => {
    const row = Math.floor(index / columns), column = index % columns;
    // Centre a short last row.
    const inRow = Math.min(columns, materials.length - row * columns);
    const offset = (columns - inRow) * (tw + gap) / 2;
    const x = pad + offset + column * (tw + gap), y = pad + row * (th + gap);
    const tile = { material, variant: 0, box: [x, y, tw, th, 24], tilt: 0, phase: index * 1.7 };
    const button = document.createElement("button");
    button.type = "button";
    button.className = "tile";
    Object.assign(button.style, { left: `${x}px`, top: `${y}px`, width: `${tw}px`, height: `${th}px`, borderRadius: "24px" });
    button.innerHTML = `<span class="label"><b></b><small></small></span>`;
    button.querySelector("b").textContent = material.name;
    button.querySelector("small").textContent = material.note;
    button.title = `Summon ${material.name} to the One Pane`;
    button.addEventListener("click", () => summon(material, tile.variant));
    if (material.variants.length) {
      const chip = document.createElement("span");
      chip.className = "variant";
      chip.setAttribute("role", "button");
      chip.tabIndex = 0;
      const update = () => {
        chip.textContent = `◆ ${material.variants[tile.variant]}`;
        chip.setAttribute("aria-label", `${material.name} variety: ${material.variants[tile.variant]}. Change variety`);
        button.classList.toggle("light", isLight(material, tile.variant));
      };
      const next = (event) => {
        event.stopPropagation();
        event.preventDefault();
        tile.variant = (tile.variant + 1) % material.variants.length;
        update();
      };
      chip.addEventListener("click", next);
      chip.addEventListener("keydown", (event) => { if (event.key === "Enter" || event.key === " ") next(event); });
      button.append(chip);
      update();
    } else {
      button.classList.toggle("light", isLight(material, 0));
    }
    stage.append(button);
    return tile;
  });

  const controls = document.createElement("div");
  controls.className = "controls";
  const cutLabel = document.createElement("label");
  cutLabel.textContent = "Gem cut ";
  const cutSelect = document.createElement("select");
  gemCuts.forEach((name, index) => cutSelect.add(new Option(name, index, false, index === state.cut)));
  cutSelect.addEventListener("change", () => { state.cut = +cutSelect.value; });
  cutLabel.append(cutSelect);
  const fieldLabel = document.createElement("label");
  const field = document.createElement("input");
  field.type = "checkbox";
  field.addEventListener("change", () => { state.field = field.checked; });
  fieldLabel.append(field, " A field of small stones instead of one");
  controls.append(cutLabel, fieldLabel);
  section.append(controls);

  return {
    frame,
    render(glass) {
      art.draw(clock);
      glass.upload(art.canvas, art.blurred);
      const draws = tiles.map((tile) => {
        const [x, , w] = tile.box;
        const target = pointer.x === null ? .55 * Math.sin(clock * .6 + tile.phase)
          : Math.max(-1, Math.min(1, (pointer.x - (x + w / 2)) / 260));
        tile.tilt += (target - tile.tilt) * .18;
        return { box: tile.box, settings: uniformsFor(tile.material, { variant: tile.variant, cut: state.cut,
          cutScale: state.field ? 44 : 0, viewAngle: tile.tilt }) };
      });
      glass.draw(draws, width, height);
      glass.present(context);
    },
    size: [width, height],
  };
}

// The One Pane: every shared material in turn, with a wipe between them.
function createHero(summonHolder) {
  const width = 1200, height = 600;
  const holder = document.querySelector('[data-stage="hero"]');
  holder.style.aspectRatio = `${width} / ${height}`;
  const stage = holder.querySelector(".stage");
  Object.assign(stage.style, { width: `${width}px`, height: `${height}px` });
  const canvas = holder.querySelector("canvas");
  const context = prepareCanvas(canvas, width, height);
  fitStage(holder, stage, width);
  const art = makeBackdrop(width, height, { sky: ["#120806", "#24100a", "#0a0d16"], ring: true, embers: 60, seed: 5,
    colors: ["#ffb347", "#ff7a2a", "#ffd27a", "#e6c15a", "#c9622a", "#ffe9a8", "#b8321a", "#f2a05a"] });
  const pane = [200, 90, 800, 420, 46];
  const label = holder.querySelector(".pane-label");
  const count = holder.querySelector(".pane-count");
  Object.assign(label.style, { left: `${pane[0] + 34}px`, top: `${pane[1] + pane[3] - 112}px`, width: `${pane[2] - 60}px` });

  const controls = document.querySelector(".hero-controls");
  const cutSelect = controls.querySelector('[data-hero="cut"]');
  cutSelect.add(new Option("Cycle through every cut", -1));
  gemCuts.forEach((name, index) => cutSelect.add(new Option(name, index)));
  const pauseButton = controls.querySelector('[data-hero="pause"]');
  const variantBox = controls.querySelector('[data-hero="variants"]');

  const list = sharedMaterials;
  const cutOrder = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 0];
  const start = list.findIndex((material) => material.key === "diamond");
  const show = { index: start, variant: 0, cut: 1, turn: 0 };
  let previous = null, wipe = 1, cycling = true, dwell = 0, cutMode = -1;
  const DWELL = 3.4;

  function choose(index, variant = 0, cut = null) {
    previous = { ...show };
    show.index = (index + list.length) % list.length;
    show.variant = variant;
    show.turn++;
    show.cut = cut ?? (cutMode >= 0 ? cutMode : cutOrder[show.turn % cutOrder.length]);
    wipe = 0;
    dwell = 0;
    describe();
  }
  function describe() {
    const material = list[show.index];
    const variety = material.variants[show.variant];
    label.querySelector("b").textContent = material.name;
    label.querySelector("small").textContent = [variety ?? material.note, show.cut ? `${gemCuts[show.cut]} cut` : "Uncut"]
      .join(" · ");
    label.classList.toggle("light", isLight(material, show.variant));
    label.classList.remove("swap");
    void label.offsetWidth;
    label.classList.add("swap");
    count.textContent = `${show.index + 1} / ${list.length}`;
    variantBox.replaceChildren(...material.variants.map((name, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = name;
      button.setAttribute("aria-pressed", String(index === show.variant));
      button.addEventListener("click", () => { setCycling(false); choose(show.index, index, show.cut); });
      return button;
    }));
  }
  function setCycling(on) {
    cycling = on;
    pauseButton.textContent = on ? "Pause the cycle" : "Resume the cycle";
  }
  controls.querySelector('[data-hero="previous"]').addEventListener("click", () => { setCycling(false); choose(show.index - 1); });
  controls.querySelector('[data-hero="next"]').addEventListener("click", () => { setCycling(false); choose(show.index + 1); });
  pauseButton.addEventListener("click", () => setCycling(!cycling));
  cutSelect.addEventListener("change", () => {
    cutMode = +cutSelect.value;
    show.cut = cutMode >= 0 ? cutMode : show.cut;
    describe();
  });
  summonHolder.summon = (material, variant) => {
    setCycling(false);
    choose(list.indexOf(material), variant);
    holder.scrollIntoView({ behavior: reduced.matches ? "auto" : "smooth", block: "center" });
  };
  describe();
  controls.hidden = false;

  const settingsFor = (state) => uniformsFor(list[state.index], { variant: state.variant, cut: state.cut,
    viewAngle: .7 * Math.sin(clock * .45), orientation: Math.sin(clock * .21) * .5 });
  return {
    frame: holder,
    render(glass, elapsed) {
      if (cycling && running) {
        dwell += elapsed;
        if (dwell > DWELL) {
          const next = (show.index + 1) % list.length, varieties = list[next].variants.length;
          choose(next, varieties ? (show.turn + 1) % varieties : 0);
        }
      }
      wipe = Math.min(1, wipe + (running ? elapsed : 1) / .8);
      art.draw(clock);
      glass.upload(art.canvas, art.blurred);
      const draws = [];
      const eased = wipe < 1 ? wipe * wipe * (3 - 2 * wipe) : 1;
      if (previous && eased < 1) draws.push({ box: pane, settings: settingsFor(previous) });
      draws.push({ box: pane, settings: settingsFor(show),
        clip: eased < 1 ? [pane[0], pane[2] * eased] : null });
      glass.draw(draws, width, height);
      glass.present(context);
    },
    size: [width, height],
  };
}

// ---------------------------------------------------------------------------

function countUp() {
  for (const node of document.querySelectorAll("[data-count]")) {
    const target = +node.dataset.count;
    if (reduced.matches || !target) { node.textContent = target; continue; }
    const begin = performance.now();
    const tick = (now) => {
      const t = Math.min(1, (now - begin) / 1600);
      node.textContent = Math.round(target * (1 - (1 - t) ** 3));
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

async function start() {
  const shared = [];
  let glass, desktop, cursors, elders;
  let last = null, due = 0, request = 0;
  const motion = document.querySelector("#motion");
  const elderMotion = document.querySelector("#elder-motion");
  const loading = document.querySelector("#loading");
  const schedule = () => { if (!request && !document.hidden) request = requestAnimationFrame(render); };
  const setMotion = (on) => {
    running = on;
    last = null;
    elderMotion.textContent = motion.textContent = on ? "Pause motion" : "Play motion";
    document.body.classList.toggle("paused", !on);
    schedule();
  };
  setMotion(running);
  motion.addEventListener("click", () => setMotion(!running));
  elderMotion.addEventListener("click", () => setMotion(!running));
  const visible = new Set();
  const watch = new IntersectionObserver((entries) => {
    for (const entry of entries) entry.isIntersecting ? visible.add(entry.target) : visible.delete(entry.target);
    schedule();
  });
  const scene = document.querySelector("#landscape");
  const collection = document.querySelector("#collection");
  watch.observe(scene);
  watch.observe(collection);
  const errors = [];
  function report(label, error) {
    console.error(error);
    errors.push(`${label}: ${error.message}`);
    status.textContent = errors.join(" · ");
  }
  const sprites = createCursors(setMotion, schedule).then((result) => {
    cursors = result;
    schedule();
  }).catch((error) => report("Cursor preview unavailable", error));
  const glyphs = createClock().catch((error) => report("Clock unavailable", error));

  // Shared shader stages.
  const summonHolder = { summon: () => {} };
  try {
    const source = await loadSharedShader(new URL("../", import.meta.url));
    glass = new SharedGlass(document.createElement("canvas"), source);
    await glass.ready;
    shared.push(createHero(summonHolder));
    for (const section of document.querySelectorAll("[data-family]")) {
      const family = section.dataset.family;
      shared.push(createSharedStage(section, family, families[family], (...args) => summonHolder.summon(...args)));
    }
    const largest = shared.reduce((size, stage) => [Math.max(size[0], stage.size[0]), Math.max(size[1], stage.size[1])], [1200, 520]);
    glass.resize(largest[0], largest[1], DPR);
  } catch (error) {
    glass = null;
    shared.length = 0;
    report("The shared desktop shader could not run here", error);
  }
  desktop = await glyphs;
  await sprites;
  desktop?.render(glass, cursors?.material ?? "liquid");
  if (desktop && glass && cursors) loading.hidden = true;
  else {
    loading.textContent = !glass && desktop && cursors
      ? "Showing a plain clock and the cursor set. The live glass shaders need WebGL 2."
      : errors.join(" · ");
    if (!desktop || !glass) document.querySelectorAll(".workbench label").forEach((el) => el.hidden = true);
  }
  for (const stage of shared) watch.observe(stage.frame);
  schedule();

  try {
    elders = await startElders(schedule, setMotion);
    watch.observe(elders.frame);
    document.querySelector(".elder-controls").hidden = false;
  } catch (error) {
    report("Chapter I needs WebGL 2 and offscreen canvas compositing", error);
  }
  document.addEventListener("visibilitychange", () => { last = null; schedule(); });
  // The clock keeps time even when movement and material animation are paused.
  function minuteTick() {
    if (!running && visible.has(scene)) schedule();
    setTimeout(minuteTick, 60010 - Date.now() % 60000);
  }
  minuteTick();
  function render(now) {
    request = 0;
    if (running && visible.size) schedule();
    if (running && now < due) return;
    due = now + 1000 / 30 - 2;                     // 30 updates per second
    const elapsed = running && last !== null ? Math.min(.1, (now - last) / 1000) : 0;
    last = now;
    clock += elapsed;
    if (desktop && visible.has(scene)) desktop.render(glass, cursors?.material ?? "liquid");
    if (visible.has(scene) || visible.has(collection)) cursors?.render(elapsed);
    for (const stage of shared) if (visible.has(stage.frame)) stage.render(glass, elapsed);
    if (elders && visible.has(elders.frame)) elders.render(elapsed);
  }
  // Paused motion still redraws on interaction.
  addEventListener("pointermove", () => { if (!running) schedule(); }, { passive: true });
  addEventListener("click", () => { if (!running) setTimeout(schedule); });
  addEventListener("change", () => { if (!running) schedule(); });

  if (!errors.length) status.textContent = "One theme to bind them. Forged on CachyOS by TheAssFoundation.";
  countUp();
  schedule();
}

start().catch((error) => {
  console.error(error);
  status.textContent = `Live rendering is unavailable in this browser: ${error.message}. The demo needs WebGL 2.`;
});
