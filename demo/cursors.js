// SPDX-License-Identifier: GPL-3.0-or-later
// MineralCursorGL gallery and KiteRock replay. The trace is [ms, x, pose,
// magnification, pressed] from KWin; the sprite hotspots come from bake.py.
const groups = {
  "Pointers": { left_ptr: "Kite", pointer: "Link", openhand: "Grab", "dnd-move": "Grabbing",
    right_ptr: "Right kite", center_ptr: "Upright kite" },
  "Editing": { text: "Text", "vertical-text": "Vertical text", crosshair: "Crosshair", cell: "Cell",
    pencil: "Pencil", draft: "Pen nib", "color-picker": "Colour picker", "zoom-in": "Zoom in", "zoom-out": "Zoom out" },
  "Actions": { wait: "Wait", progress: "Progress", help: "Help", "context-menu": "Context menu",
    alias: "Shortcut", copy: "Copy", "not-allowed": "Not allowed", "no-drop": "No drop", "dnd-no-drop": "Drag denied" },
  "Resize": { fleur: "Move", "all-scroll": "All scroll", size_hor: "Horizontal", size_ver: "Vertical",
    size_fdiag: "NW / SE", size_bdiag: "NE / SW", "col-resize": "Columns", "row-resize": "Rows" },
  "Edges": { top_side: "Top edge", right_side: "Right edge", bottom_side: "Bottom edge", left_side: "Left edge",
    top_left_corner: "Top left", top_right_corner: "Top right", bottom_right_corner: "Bottom right", bottom_left_corner: "Bottom left" },
  "Tools": { "up-arrow": "Up arrow", "right-arrow": "Right arrow", "down-arrow": "Down arrow",
    "left-arrow": "Left arrow", pirate: "Force quit", "wayland-cursor": "Wayland", "x-cursor": "X11" },
};
const names = Object.assign({}, ...Object.values(groups));
const finishes = {
  liquid: ["LiquidGL", "#addeed"], "black-opal": ["Black Opal", "#44938e"], sapphire: ["Sapphire", "#2761ee"],
  patina: ["Patina", "#6bcab2"], amethyst: ["Amethyst", "#ad60ed"], amber: ["Amber", "#ffaf30"],
  emerald: ["Emerald", "#21b266"], ruby: ["Ruby", "#dc3259"],
};
const get = (id) => document.getElementById(id);

async function json(path) {
  const response = await fetch(new URL(path, import.meta.url));
  if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
  return response.json();
}

function sheet(name) {
  const image = new Image();
  image.src = new URL(`./cursors/${name}.webp`, import.meta.url);
  return image.decode().then(() => image);
}

export async function createCursors(setMotion, redraw) {
  const [layout, trace, initial] = await Promise.all([json("cursors/layout.json"), json("kwin-trace.json"), sheet("liquid")]);
  const frame = get("landscape"), pointer = get("pointer"), dock = get("dock");
  const clickPoint = get("click-point");
  const scrub = get("trace"), speed = get("speed");
  const icons = [];
  const painted = new WeakMap();
  let atlas = initial, material = "liquid", role = "left_ptr", pending;
  let position = null, pressed = false, travel = 0, velocity = 0, lean = 0;
  let time = 0, animation = 0, lastSlot;
  scrub.max = Math.ceil(trace.at(-1)[0]);

  function paint(canvas, name) {
    const item = layout.roles[name];
    const index = item.start + (item.delay ? Math.floor(animation / item.delay) % item.frames : 0);
    const previous = painted.get(canvas);
    if (previous?.index !== index || previous.atlas !== atlas) {
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(atlas, index % layout.columns * layout.stride, Math.floor(index / layout.columns) * layout.stride,
        item.side, item.side, 0, 0, canvas.width, canvas.height);
      painted.set(canvas, { index, atlas });
    }
    return item;
  }

  function select(key) {
    role = key;
    for (const { button, name } of icons) button.setAttribute("aria-pressed", name === key);
    redraw();
  }

  function choice(parent, name) {
    const button = document.createElement("button");
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 96;
    canvas.setAttribute("aria-hidden", "true");
    const label = document.createElement("span");
    label.textContent = names[name];
    button.type = "button";
    button.title = `Try ${names[name]}`;
    button.append(canvas, label);
    button.addEventListener("click", () => {
      select(name);
      if (parent !== dock) frame.scrollIntoView({ block: "center", behavior: "auto" });
    });
    parent.append(button);
    icons.push({ button, name, canvas });
  }
  for (const key of ["left_ptr", "pointer", "openhand", "text", "crosshair", "wait"]) choice(dock, key);
  const collection = get("collection");
  for (const key of Object.keys(names)) choice(collection, key);
  select(role);

  const filters = get("cursor-groups");
  function filter(label) {
    for (const button of filters.children) button.setAttribute("aria-pressed", label === button.textContent);
    for (const { button, name } of icons) {
      if (button.parentNode === collection) button.hidden = !!groups[label] && !(name in groups[label]);
    }
  }
  for (const name of [...Object.keys(groups), "All 47"]) {
    const button = document.createElement("button");
    button.textContent = name;
    button.addEventListener("click", () => filter(name));
    filters.append(button);
  }
  filter("Pointers");

  function setFinish(key, image) {
    material = key;
    atlas = image;
    get("material-name").textContent = finishes[key][0];
    for (const gem of get("palette").children) gem.setAttribute("aria-pressed", gem.dataset.key === key);
    redraw();
  }
  for (const [key, [name, colour]] of Object.entries(finishes)) {
    const gem = document.createElement("button");
    gem.type = "button";
    gem.title = name;
    gem.setAttribute("aria-label", name);
    gem.dataset.key = key;
    gem.style.setProperty("--stone", colour);
    gem.addEventListener("click", async () => {
      pending = key;
      get("material-name").textContent = `${name}…`;
      try {
        const image = key === "liquid" ? initial : await sheet(key);
        if (key === pending) setFinish(key, image);
      } catch (error) {
        if (key === pending) get("material-name").textContent = "Load failed. Retry";
        console.error(error);
      }
    });
    get("palette").append(gem);
  }
  setFinish(material, initial);
  for (const id of ["depth", "detail"]) {
    const slider = get(id);
    slider.addEventListener("input", () => {
      slider.previousElementSibling.value = slider.value + (id === "depth" ? "%" : "");
      get("detail").disabled = get("depth").value === "0";
      redraw();
    });
  }
  function leave() {
    position = null;
    pressed = false;
    travel = velocity = lean = 0;
    frame.classList.remove("tracking");
    redraw();
  }
  function move(event) {
    if (dock.contains(event.target)) return leave();
    const bounds = frame.getBoundingClientRect();
    const x = (event.clientX - bounds.left) * 1200 / bounds.width;
    const y = (event.clientY - bounds.top) * 520 / bounds.height;
    if (position && !pressed) travel += x - position.x - .69 * (y - position.y);
    position = { x, y };
    frame.classList.add("tracking");
    redraw();
  }
  frame.addEventListener("pointermove", move);
  frame.addEventListener("pointerdown", (event) => {
    if (dock.contains(event.target)) return;
    pressed = true;
    travel = lean = velocity = 0;
    move(event);
  });
  frame.addEventListener("pointerup", (event) => {
    pressed = false;
    if (event.pointerType === "touch") leave();
    redraw();
  });
  frame.addEventListener("pointerleave", leave);
  frame.addEventListener("pointercancel", leave);
  get("wiggle").addEventListener("click", () => {
    leave();
    time = 2110;
    select("left_ptr");
    setMotion(true);
  });
  scrub.addEventListener("input", () => {
    time = +scrub.value;
    setMotion(false);
  });

  // Same travel projection and damped spring as cursor/main.cpp.
  function pose(elapsed) {
    if (!elapsed || pressed) return 0;
    const dt = Math.min(.05, Math.max(.004, elapsed));
    const clamp = (v) => Math.max(-6, Math.min(6, v));
    const target = clamp(travel / (dt * 210));
    const steps = Math.ceil(dt / .005), step = dt / steps;
    travel = 0;
    for (let i = 0; i < steps; i++) {
      velocity += (1600 * (target - lean) - 30 * velocity) * step;
      lean += velocity * step;
    }
    return Math.round(clamp(lean));
  }
  function sample() {
    let l = 0, r = trace.length;
    while (l + 1 < r) {
      const mid = (l + r) >> 1;
      if (trace[mid][0] <= time) l = mid; else r = mid;
    }
    return trace[l];
  }
  function render(elapsed) {
    animation += elapsed * 1000;
    if (!position && elapsed) time = (time + elapsed * 1000 * +speed.value) % trace.at(-1)[0];
    const [, x, tilt, size, click] = sample();
    const kite = role === "left_ptr";
    const level = kite ? position ? pose(elapsed) : tilt : 0;
    const zoom = kite && !position ? size : 1;
    const spot = position ?? { x: 829 + (x - 190) * .46, y: 154 };
    const item = paint(pointer, level ? `rock-${level + 6}` : role);
    const k = (position ? 54 : 68) * zoom / item.size;
    pointer.style.width = `${item.side * k / 12}%`;
    pointer.style.left = `${(spot.x - (item.x + .5) * k) / 12}%`;
    pointer.style.top = `${(spot.y - (item.y + .5) * k) / 5.2}%`;
    const down = position ? pressed : click;
    pointer.classList.toggle("pressed", !!down);
    clickPoint.hidden = !down;
    if (down) {
      clickPoint.style.left = `${spot.x / 12}%`;
      clickPoint.style.top = `${spot.y / 5.2}%`;
    }
    scrub.value = Math.round(time);
    const phase = position ? "Live pointer" : time < 950 ? "Slow travel" : time < 2110 ? "Flick & return"
      : time < 2774 ? "Wiggle" : time < 3950 ? "Shake Cursor" : time < 5210 ? "At rest" : time < 5650 ? "Shrinking" : "Normal size";
    const label = down ? "Press" : kite ? phase : names[role];
    const readout = `${zoom.toFixed(1)}×  ·  ${level * 1.5}°`;
    if (get("phase").textContent !== label) get("phase").textContent = label;
    if (get("readout").textContent !== readout) get("readout").textContent = readout;
    if (lastSlot !== atlas) {
      for (const icon of icons) paint(icon.canvas, icon.name);
      lastSlot = atlas;
    } else {
      for (const icon of icons) if (layout.roles[icon.name].frames > 1) paint(icon.canvas, icon.name);
    }
  }
  render(0);
  get("desktop-controls").hidden = false;
  return { render, get material() { return material; } };
}
