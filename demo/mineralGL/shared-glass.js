// SPDX-License-Identifier: GPL-3.0-or-later
// The desktop's own material shader, in the browser. This compiles the Qt
// Quick widget shader (widgets/common/shaders/liquidglass.frag) and the KWin
// material files it includes (effect/shaders/*.glsl) as WebGL 2, unchanged,
// so the geological materials and gem cuts here are the same code Plasma runs.
// The text and pane entry points share one program and one copy of the optics.

const UNIFORMS = `
uniform float qt_Opacity;
uniform vec2 size;
uniform float cornerRadius;
uniform float roundness;
uniform float sdfRange;
uniform vec2 uvOffset;
uniform vec2 uvScale;
uniform vec2 sharpOffset;
uniform vec2 sharpScale;
uniform int wallpaperLightInk;
uniform int wallpaperReady;
uniform int adaptiveContrast;
uniform float wallpaperDpr;
uniform int opticalModel;
uniform vec4 opticalParameters;
uniform vec4 opticalDetail;
uniform vec4 opticalSurface;
uniform vec4 opticalFlecks;
uniform vec4 opticalGemstone;
uniform vec4 opticalExtra;
uniform vec4 opticalTime;
uniform mat4 opticalHost;
uniform vec4 opticalCut;
uniform vec4 opticalCutOptics;
uniform vec4 wallpaperBands;
uniform vec3 wallpaperLens;
uniform vec3 wallpaperTone;
uniform vec4 gradientTop;
uniform vec4 gradientCenter;
uniform vec4 gradientBottom;
uniform vec3 finishTint;
uniform vec4 finish;
uniform vec4 overlayDarken;
uniform vec3 meshInfo;
uniform bool textGlass;
uniform sampler2D backdrop;
uniform sampler2D sharpBackdrop;
uniform sampler2D retroFrame;
in vec2 qt_TexCoord0;
in vec3 meshPosition;
out vec4 fragColor;
`;

const VERTEX = `#version 300 es
in vec2 corner;
out vec2 qt_TexCoord0;
void main() {
  qt_TexCoord0 = vec2(corner.x, 1.0 - corner.y);
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}`;

// Feed the desktop mesh shader a procedural grid and the Qt top-left projection.
// No vertex buffer to rebuild when the tessellation slider moves.
const GRID = `#version 300 es
precision highp float;
uniform vec2 size;
uniform vec3 meshInfo;
out vec2 qt_TexCoord0;
out vec3 meshPosition;
vec2 gridPoint() {
  const vec2 offsets[6] = vec2[6](vec2(0,0),vec2(0,1),vec2(1,0),vec2(1,0),vec2(0,1),vec2(1,1));
  int cell = gl_VertexID / 6, columns = int(meshInfo.x);
  return (vec2(cell % columns, cell / columns) + offsets[gl_VertexID % 6]) / meshInfo.xy;
}
#define qt_MultiTexCoord0 gridPoint()
#define qt_Vertex vec4(qt_MultiTexCoord0 * size, 0., 1.)
#define qt_Matrix mat4(2./size.x,0,0,0, 0,-2./size.y,0,0, 0,0,1,0, -1,1,0,1)
`;

// Backdrop pass: the moving picture behind the tiles, drawn full frame.
const COPY = `#version 300 es
precision highp float;
in vec2 qt_TexCoord0;
out vec4 fragColor;
uniform sampler2D sharpBackdrop;
void main() { fragColor = vec4(texture(sharpBackdrop, qt_TexCoord0).rgb, 1.0); }`;

async function text(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Could not load ${url.pathname ?? url} (${response.status})`);
  return response.text();
}

// Resolves #include the way the desktop build does: the widget files first,
// then the effect's shader folder.
async function expand(source, roots, seen = new Set()) {
  const parts = [];
  let last = 0;
  for (const match of source.matchAll(/^[ \t]*#include\s+"([^"]+)"[ \t]*$/gm)) {
    parts.push(source.slice(last, match.index));
    last = match.index + match[0].length;
    const name = match[1];
    if (name === "widget-uniforms.glsl") { parts.push(UNIFORMS); continue; }
    if (seen.has(name)) continue;
    seen.add(name);
    const url = new URL(name, name === "wallpaper-material.glsl" ? roots.widgets : roots.effect);
    parts.push(text(url).then((file) => expand(file, roots, seen)));
  }
  parts.push(source.slice(last));
  return (await Promise.all(parts)).join("");
}

function shaderRoots(repository) {
  return { widgets: new URL("widgets/", repository), effect: new URL("effect/shaders/", repository) };
}

// Chapter I uses FabGUI's pane geometry but shares the desktop's crystal planes.
export async function loadChapterShader(url, repository) {
  return expand(await text(url), shaderRoots(repository));
}

export async function loadSharedShader(repository) {
  const folder = new URL("widgets/common/shaders/", repository);
  const roots = shaderRoots(repository);
  const [mesh, pane, glyph] = await Promise.all(["widget-mesh.vert", "liquidglass.frag", "liquidglasstext.frag"]
    .map((name) => text(new URL(name, folder))));
  const vertex = GRID + mesh.split('#include "widget-block.glsl"')[1];
  const body = await expand(pane.replace("void main()", "void paneMain()") + "\n"
    + glyph.replace('#include "widget-uniforms.glsl"', "").replace("void main()", "void textMain()"), roots);
  const fragment = "#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\n"
    + body.replace(/^[ \t]*#version.*$/gm, "").replace(/layout\(binding = \d+\) /g, "")
    + "\nvoid main() { if (textGlass) textMain(); else paneMain(); }";
  return { vertex, fragment };
}

function compile(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  return shader;
}

function link(gl, vertex, fragment) {
  const program = gl.createProgram();
  gl.attachShader(program, compile(gl, gl.VERTEX_SHADER, vertex));
  gl.attachShader(program, compile(gl, gl.FRAGMENT_SHADER, fragment));
  gl.bindAttribLocation(program, 0, "corner");
  gl.linkProgram(program);
  return program;
}

function check(gl, program, label) {
  if (gl.getProgramParameter(program, gl.LINK_STATUS)) return;
  const logs = gl.getAttachedShaders(program).map((s) => gl.getShaderInfoLog(s)).filter(Boolean).join("\n");
  throw new Error(`${label} did not compile: ${logs || gl.getProgramInfoLog(program)}`);
}

export class SharedGlass {
  constructor(canvas, source) {
    const gl = canvas.getContext("webgl2", { alpha: false, antialias: false, premultipliedAlpha: true,
      preserveDrawingBuffer: false, powerPreference: "high-performance" });
    if (!gl) throw new Error("WebGL 2 is unavailable");
    this.gl = gl;
    this.canvas = canvas;
    const parallel = gl.getExtension("KHR_parallel_shader_compile");
    this.material = link(gl, source.vertex, source.fragment);
    this.copy = link(gl, VERTEX, COPY);
    this.ready = (async () => {
      if (parallel) {
        while (!gl.getProgramParameter(this.material, parallel.COMPLETION_STATUS_KHR))
          await new Promise((resolve) => setTimeout(resolve, 30));
      }
      check(gl, this.material, "The shared material shader");
      check(gl, this.copy, "The backdrop shader");
      this.locations = new Map();
      const count = gl.getProgramParameter(this.material, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < count; i++) {
        const info = gl.getActiveUniform(this.material, i);
        this.locations.set(info.name.replace(/\[0\]$/, ""), [gl.getUniformLocation(this.material, info.name), info.type]);
      }
    })();

    const quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.sharp = this.texture();
    this.blurred = this.texture();
    this.glyph = this.texture();
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D, this.glyph);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    gl.useProgram(this.copy);
    gl.uniform1i(gl.getUniformLocation(this.copy, "sharpBackdrop"), 1);
  }

  // The text shader reads the signed distance/normal in RGB and coverage in A.
  uploadGlyph({ width, height, data }) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D, this.glyph);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, width, height, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
  }

  texture() {
    const gl = this.gl;
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return texture;
  }

  // The drawing buffer holds the largest stage; smaller ones use its bottom rows.
  resize(width, height, dpr) {
    this.dpr = dpr;
    this.canvas.width = Math.round(width * dpr);
    this.canvas.height = Math.round(height * dpr);
  }

  // sharp: the stage's backdrop, top row first. blurred: the same picture
  // blurred, standing in for the widget's Kawase-blurred wallpaper.
  upload(sharp, blurred) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, this.sharp);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sharp);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.blurred);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, blurred);
  }

  // Copies the last drawn stage to a 2D canvas the stage's size.
  present(context) {
    const w = Math.round(this.width * this.dpr), h = Math.round(this.height * this.dpr);
    context.drawImage(this.canvas, 0, this.canvas.height - h, w, h, 0, 0, context.canvas.width, context.canvas.height);
  }

  // Draws the backdrop, then every tile: { box: [x, y, w, h, radius], settings, clip }.
  draw(tiles, width, height) {
    const gl = this.gl;
    this.width = width;
    this.height = height;
    gl.disable(gl.SCISSOR_TEST);
    gl.disable(gl.BLEND);
    gl.viewport(0, 0, Math.round(width * this.dpr), Math.round(height * this.dpr));
    gl.useProgram(this.copy);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.useProgram(this.material);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    this.set("backdrop", 0);
    this.set("retroFrame", 0);
    this.set("sharpBackdrop", 1);
    this.set("sdfTex", 2);
    this.set("maskTex", 2);
    for (const tile of tiles) this.tile(tile);
  }

  tile({ box: [x, y, w, h, radius], settings, clip, text = false, depth = 0, detail = 4 }) {
    const gl = this.gl, dpr = this.dpr, W = this.width, H = this.height;
    const px = Math.floor(x * dpr), py = Math.floor((H - y - h) * dpr);
    const pw = Math.ceil((x + w) * dpr) - px, ph = Math.ceil((H - y) * dpr) - py;
    gl.viewport(px, py, pw, ph);
    if (clip) {
      gl.enable(gl.SCISSOR_TEST);
      const [cx, cw] = clip;
      gl.scissor(Math.floor(cx * dpr), py, Math.max(0, Math.ceil(cw * dpr)), ph);
    } else {
      gl.disable(gl.SCISSOR_TEST);
    }
    const band = (ratio) => Math.min(w, h) * Math.min(.4, ratio);
    const s = settings;
    // Same pitch and perimeter as widgets/common/MaterialEffect.qml.
    const pitch = [80, 60, 44, 32, 23, 16, 11, 8][detail - 1];
    const cells = (span) => depth ? Math.min(128, Math.max(4, 2 + Math.ceil(span / pitch))) : 1;
    const columns = cells(w), rows = cells(h);
    this.set("meshInfo", [columns, rows, depth / 100]);
    this.set("textGlass", text);
    this.set("qt_Opacity", 1);
    this.set("size", [w, h]);
    this.set("cornerRadius", radius);
    this.set("roundness", s.roundness ?? 2);
    this.set("sdfRange", 64);
    this.set("uvOffset", [x / W, y / H]);
    this.set("uvScale", [w / W, h / H]);
    this.set("sharpOffset", [x / W, y / H]);
    this.set("sharpScale", [w / W, h / H]);
    this.set("wallpaperLightInk", s.light ? 0 : 1);
    this.set("wallpaperReady", 1);
    this.set("adaptiveContrast", 0);
    this.set("wallpaperDpr", dpr);
    this.set("opticalModel", s.model);
    for (const name of ["parameters", "detail", "surface", "flecks", "gemstone", "extra", "cut", "cutOptics", "time"])
      this.set("optical" + name[0].toUpperCase() + name.slice(1), s[name] ?? [0, 0, 0, 0]);
    this.set("opticalHost", s.host ?? new Float32Array(16));
    this.set("wallpaperBands", [band(.10), band(.025), band(.10), band(.0125)]);
    this.set("wallpaperLens", [band(.025), s.highlight ?? .1, s.refraction ?? .02]);
    this.set("wallpaperTone", [1.33, 1, 1]);
    this.set("gradientTop", [0, 0, 0, 0]);
    this.set("gradientCenter", [0, 0, 0, 0]);
    this.set("gradientBottom", [0, 0, 0, 0]);
    this.set("finishTint", s.light ? [1, 1, 1] : [0, 0, 0]);
    this.set("finish", [.5, 0, 1, 0]);
    this.set("overlayDarken", [0, 0, 0, 0]);
    gl.drawArrays(gl.TRIANGLES, 0, 6 * columns * rows);
  }

  set(name, value) {
    const entry = this.locations.get(name);
    if (!entry) return;
    const gl = this.gl, [location, type] = entry;
    switch (type) {
      case gl.FLOAT: gl.uniform1f(location, value); break;
      case gl.INT: case gl.SAMPLER_2D: case gl.BOOL: gl.uniform1i(location, value); break;
      case gl.FLOAT_VEC2: gl.uniform2fv(location, value); break;
      case gl.FLOAT_VEC3: gl.uniform3fv(location, value); break;
      case gl.FLOAT_VEC4: gl.uniform4fv(location, value); break;
      case gl.FLOAT_MAT4: gl.uniformMatrix4fv(location, false, value); break;
    }
  }
}
