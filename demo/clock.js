// SPDX-License-Identifier: GPL-3.0-or-later
// Browser mask for GlassClockText.qml. Only the font rasterizer and distance
// transform live here; liquidglasstext.frag still does the optical work.
import { sharedMaterials, uniformsFor } from "./mineralGL/shared-materials.js";

const width = 1200, height = 520;
const box = [306, 45, 588, 298, 0];
const weekday = new Intl.DateTimeFormat(undefined, { weekday: "long" });

function canvas(w, h) {
  const element = document.createElement("canvas");
  element.width = w;
  element.height = h;
  return element;
}

// Two chamfer sweeps from the antialiased contour. Interior distances are
// negative; pack the outward normal and distance as in glyph_sdf.frag.
function distanceField(mask, scale) {
  const { width: w, height: h, data } = mask;
  const distance = new Float32Array(w * h).fill(64 * scale);
  const inside = (i) => data[4 * i + 3] > 127;
  for (let i = w; i < distance.length - w; i++) {
    const alpha = data[4 * i + 3] / 255;
    if (alpha > 0 && alpha < 1 || inside(i) !== inside(i - 1) || inside(i) !== inside(i + 1)
        || inside(i) !== inside(i - w) || inside(i) !== inside(i + w)) distance[i] = Math.abs(alpha - .5);
  }
  for (const step of [1, -1]) {
    const row = step * w;
    for (let i = step > 0 ? w + 1 : distance.length - w - 2; i > w && i < distance.length - w - 1; i += step) {
      distance[i] = Math.min(distance[i], distance[i - step] + 1, distance[i - row] + 1,
        distance[i - row - 1] + Math.SQRT2, distance[i - row + 1] + Math.SQRT2);
    }
  }
  for (let i = 0; i < distance.length; i++) if (inside(i)) distance[i] *= -1;
  const offset = Math.round(2 * scale);
  for (let i = w * offset; i < distance.length - w * offset; i++) {
    const x = distance[i + offset] - distance[i - offset];
    const y = distance[i + offset * w] - distance[i - offset * w];
    const length = Math.hypot(x, y) || 1;
    data[i * 4] = (x / length + 1) * 127.5;
    data[i * 4 + 1] = (y / length + 1) * 127.5;
    data[i * 4 + 2] = (distance[i] / (64 * scale) + 1) * 127.5;
  }
  return mask;
}

function clockMask(date, scale) {
  const [, , w, h] = box;
  const mask = canvas(w * scale, h * scale);
  const ctx = mask.getContext("2d");
  ctx.scale(scale, scale);
  ctx.fillStyle = "white";
  const hour = String(date.getHours() % 12 || 12);
  const minute = String(date.getMinutes()).padStart(2, "0");
  const day = `${date.getDate()}  ${weekday.format(date)}`;
  const font = (px) => {
    ctx.font = `700 ${px}px system-ui, sans-serif`;
    ctx.letterSpacing = `${-.02 * px}px`;
  };
  let px = Math.min(w * .42, h * .62);
  font(px);
  const natural = ctx.measureText(hour).width + ctx.measureText(minute).width + .31 * px;
  px *= Math.min(1, .86 * w / natural);
  font(px);
  const dot = Math.round(.11 * px), gap = .1 * px;
  const a = ctx.measureText(hour).width, b = ctx.measureText(minute).width;
  const middle = (w + a - b) / 2, baseline = h / 2 + px * .49;
  ctx.fillText(hour, middle - dot / 2 - gap - a, baseline);
  ctx.fillText(minute, middle + dot / 2 + gap, baseline);
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(middle, baseline - px * .36 + side * dot * 1.2, dot / 2, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.font = `600 ${px * .19}px system-ui, sans-serif`;
  ctx.letterSpacing = `${-.0022 * px}px`;
  ctx.textAlign = "center";
  ctx.fillText(day, w / 2, baseline - .87 * px, w * .45);
  const time = document.querySelector("#local-time");
  time.dateTime = date.toISOString();
  time.textContent = `${day}\n${hour}:${minute}`;
  time.setAttribute("aria-label", `Glass Text Clock: ${time.textContent}`);
  const shadow = canvas(mask.width, mask.height);
  const pen = shadow.getContext("2d");
  pen.shadowColor = "rgba(1, 7, 23, .95)";
  pen.shadowBlur = 7 * scale;
  pen.shadowOffsetY = 4 * scale;
  pen.drawImage(mask, 0, 0);
  pen.shadowBlur = 0;
  pen.shadowOffsetY = 0;
  pen.globalCompositeOperation = "destination-out";
  pen.drawImage(mask, 0, 0);
  return { mask, shadow, field: distanceField(ctx.getImageData(0, 0, mask.width, mask.height), scale) };
}

// A pair of engraved arcs, with a compass star above the clock.
function halo(ctx) {
  ctx.save();
  ctx.translate(600, 215);
  ctx.strokeStyle = "#f6d89499";
  ctx.fillStyle = "#fff4be";
  ctx.lineWidth = .9;
  for (const radius of [177, 182, 193]) {
    ctx.beginPath();
    ctx.arc(0, 0, radius, Math.PI * 1.13, Math.PI * 1.87);
    ctx.stroke();
  }
  for (let n = -36; n <= 36; n++) {
    ctx.save();
    ctx.rotate(n * Math.PI / 100);
    if (n % 6 === 0) {
      ctx.translate(0, -187);
      const s = n === 0 ? 3.6 : 1.25;
      ctx.scale(s, s);
      ctx.beginPath();
      ctx.moveTo(0, -5); ctx.lineTo(.75, -.8); ctx.lineTo(3, 0); ctx.lineTo(.75, .8);
      ctx.lineTo(0, 5); ctx.lineTo(-.75, .8); ctx.lineTo(-3, 0); ctx.lineTo(-.75, -.8);
      ctx.closePath();
      ctx.fill();
    } else ctx.fillRect(-.45, -190, .9, n % 3 ? 2 : 5);
    ctx.restore();
  }
  ctx.restore();
}

export async function createClock() {
  const scene = document.querySelector("#scene");
  const scale = Math.min(2, Math.ceil(devicePixelRatio || 1));
  scene.width = width * scale;
  scene.height = height * scale;
  const out = scene.getContext("2d", { alpha: false });
  const wallpaper = new Image();
  wallpaper.src = new URL("./twilight.webp", import.meta.url);
  await wallpaper.decode();
  const card = canvas(scene.width, scene.height);
  const ctx = card.getContext("2d");
  ctx.scale(scale, scale);
  ctx.drawImage(wallpaper, 0, 0, width, height);
  halo(ctx);
  const blur = canvas(width, height);
  const soft = blur.getContext("2d");
  soft.filter = "blur(4px)";
  soft.drawImage(card, 0, 0, width, height);
  const depth = document.querySelector("#depth"), detail = document.querySelector("#detail");
  let minute, mask, shadow, signature;

  return {
    frame: document.querySelector("#landscape"), size: [width, height],
    render(glass, material) {
      const now = new Date();
      const stamp = Math.floor(now.getTime() / 60000);
      const key = `${material}:${depth.value}:${detail.value}:${stamp}`;
      if (key === signature) return;
      if (minute !== stamp) {
        const clock = clockMask(now, scale);
        mask = clock.mask;
        shadow = clock.shadow;
        glass?.uploadGlyph(clock.field);
        minute = stamp;
      }
      if (glass) {
        const settings = uniformsFor(sharedMaterials.find((m) => m.key === material));
        if (material === "liquid") {
          settings.refraction = .032;
          settings.parameters = [2, 4, .32, 1.14];
        }
        const mesh = { depth: +depth.value, detail: +detail.value };
        glass.upload(card, blur);
        glass.draw([
          { box, settings: { ...settings, highlight: .56 }, text: true, ...mesh },
          { box: [321, 399, 558, 91, 29], settings, ...mesh },
        ], width, height);
        glass.present(out);
      } else {
        out.drawImage(card, 0, 0);
      }
      // A thin edge and the clock's optional light text tint keep the date
      // legible over both the dark peaks and the sunlit horizon.
      out.save();
      out.scale(scale, scale);
      const [x, y, w, h] = box;
      out.drawImage(shadow, x, y, w, h);
      out.globalAlpha = !glass ? .92 : material === "liquid" ? .31 : .10;
      out.drawImage(mask, x, y, w, h);
      out.restore();
      scene.classList.add("ready");
      signature = key;
    },
  };
}
