#!/usr/bin/env python3
"""Mesa coordinate probe adapted from the owner's LiquidGL baseline harness.
Run from the checkout with the output of the Qt pack fixture in build/packed.
"""
from pathlib import Path
import ctypes as c
import math
import os
import sys

# This process only. Use no display or real desktop connection.
os.environ["EGL_PLATFORM"] = "surfaceless"
os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"

Int, UInt, Float, Ptr, Str = c.c_int, c.c_uint, c.c_float, c.c_void_p, c.c_char_p
VERT = """#version 300 es
void main() {
    gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0,
                       gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0);
}
"""
SETUP = """#version 300 es
precision highp float;
uniform vec4 opticalParameters, opticalSurface;
uniform float magnifyGlassStrength, padding, band, bezel, insidePx, aspect;
uniform vec2 halfpixel, direction;
out vec4 data;

// Expose the actual sampling coordinates. Use the checkout split function and identity color transfer.
vec3 lgOpticalBackdrop(vec2 uv) { return vec3(uv, 0.0); }
// SPLIT
vec3 lgOpticalEncode(vec3 color) { return color; }
vec3 lgOpticalDecode(vec3 color) { return color; }
#define opticalRefraction (magnifyGlassStrength / 0.032)
"""
split = Path('effect/shaders/optical-backdrop.glsl').read_text().split('vec3 lgSplitOpticalBackdrop', 1)[1]
SETUP = SETUP.replace('// SPLIT', 'vec3 lgSplitOpticalBackdrop' + split.split('\n}',1)[0] + '\n}')
LIQUID = Path('effect/shaders/liquid-material.glsl').read_text()
PACK = [list(map(float,line.split())) for line in Path('build/packed').read_text().splitlines()]
assert len(PACK)==201
MAIN = """
void main() {
    vec2 dims = vec2(640.0, 640.0 * aspect);
    vec2 local = dims * 0.5 + direction * (dims * 0.5 - insidePx);
    vec2 cap = dims + vec2(padding * 2.0);
    vec2 screen = local + vec2(padding);
    vec3 col = shadeLiquid(local, dims, -insidePx, normalize(direction), screen, cap,
                           64.0, bezel, band, vec2(1.0,0.0)/cap);
    data = vec4(dot(col.xy * cap - screen, normalize(direction)),0.0,0.0,1.0);
}
"""


def bind(lib, name, result, *params):
    api = getattr(lib, name)
    api.restype = result
    api.argtypes = params
    return api


def ints(*args):
    return (Int * len(args))(*args)


def check(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def offscreen():
    egl = c.CDLL("libEGL.so.1")
    lib = c.CDLL("libGLESv2.so.2")

    def E(name, result, *params):
        return bind(egl, "egl" + name, result, *params)

    def G(name, result, *params):
        return bind(lib, "gl" + name, result, *params)

    display = E("GetDisplay", Ptr, Ptr)(None)
    check(E("Initialize", UInt, Ptr, Ptr, Ptr)(display, None, None), "surfaceless EGL failed")
    check(E("BindAPI", UInt, UInt)(0x30A0), "GLES missing")
    cfg, count = Ptr(), Int()
    # EGL_PBUFFER_BIT, EGL_OPENGL_ES3_BIT
    attributes = ints(0x3033, 1, 0x3040, 0x40, 0x3038)
    choose = E("ChooseConfig", UInt, Ptr, Ptr, Ptr, Int, Ptr)
    check(choose(display, attributes, c.byref(cfg), 1, c.byref(count)) and count.value,
          "no EGL ES3 configuration")
    ctx = E("CreateContext", Ptr, Ptr, Ptr, Ptr, Ptr)(display, cfg, None, ints(0x3098, 3, 0x3038))
    current = E("MakeCurrent", UInt, Ptr, Ptr, Ptr, Ptr)
    check(ctx and current(display, None, None, ctx), "no EGL ES3 context")
    info = G("GetString", Str, UInt)
    print(info(0x1F01).decode(), "/", info(0x1F02).decode())

    def verify(kind, handle, flag):
        ok = Int()
        G("Get" + kind + "iv", None, UInt, UInt, Ptr)(handle, flag, c.byref(ok))
        if not ok.value:
            log = c.create_string_buffer(4096)
            G("Get" + kind + "InfoLog", None, UInt, Int, Ptr, Ptr)(handle, len(log), None, log)
            raise RuntimeError(log.value.decode(errors="replace"))

    program = G("CreateProgram", UInt)()
    for kind, src in [(0x8B31, VERT), (0x8B30, SETUP + LIQUID + MAIN)]:
        obj = G("CreateShader", UInt, UInt)(kind)
        G("ShaderSource", None, UInt, Int, Ptr, Ptr)(obj, 1, c.byref(Str(src.encode())), None)
        G("CompileShader", None, UInt)(obj)
        verify("Shader", obj, 0x8B81)
        G("AttachShader", None, UInt, UInt)(program, obj)
        G("DeleteShader", None, UInt)(obj)
    G("LinkProgram", None, UInt)(program)
    verify("Program", program, 0x8B82)
    G("UseProgram", None, UInt)(program)

    def allocate(kind):
        handle = UInt()
        G("Gen" + kind + "s", None, Int, Ptr)(1, c.byref(handle))
        return handle.value

    # R and G of a float target store the signed logical pixel displacement.
    tex, fb = allocate("Texture"), allocate("Framebuffer")
    G("BindTexture", None, UInt, UInt)(0x0DE1, tex)
    G("TexStorage2D", None, UInt, Int, UInt, Int, Int)(0x0DE1, 1, 0x8814, 1, 1)
    G("BindFramebuffer", None, UInt, UInt)(0x8D40, fb)
    attach = G("FramebufferTexture2D", None, UInt, UInt, UInt, UInt, Int)
    attach(0x8D40, 0x8CE0, 0x0DE1, tex, 0)
    check(G("CheckFramebufferStatus", UInt, UInt)(0x8D40) == 0x8CD5, "RGBA32F target unsupported")
    G("Viewport", None, Int, Int, Int, Int)(0, 0, 1, 1)

    def uniform(name, *values):
        loc = G("GetUniformLocation", Int, UInt, Str)(program, name.encode())
        check(loc >= 0, "missing uniform " + name)
        setter = G("Uniform" + str(len(values)) + "f", None, Int, *([Float] * len(values)))
        setter(loc, *values)

    def sample(strength, pad=256, band=64, kwin=True, aspect=1, gain=1, bezel_gain=4, axis=(1,0), depth=8, zoom=1, chroma=0, light=0, rim=16):
        i,strength,x,y = PACK[round(strength*1000)]
        assert x==1 and y==4 and abs(strength-i/1000)<1e-6
        uniform("direction",*axis)
        uniform("opticalParameters",x*gain,y*bezel_gain/4,chroma,zoom)
        uniform("opticalSurface", light, 0, 0, 0)
        # Exercise both host paths, including the ungated widget input.
        uniform("magnifyGlassStrength", strength if band > 0 or not kwin else 0)
        uniform("padding", pad)
        uniform("band", band)
        uniform("bezel", rim)
        uniform("insidePx", depth)
        uniform("aspect", aspect)
        G("DrawArrays", None, UInt, Int, Int)(4, 0, 3)
        result = (Float * 4)()
        G("ReadPixels", None, Int, Int, Int, Int, UInt, UInt, Ptr)(0, 0, 1, 1, 0x1908, 0x1406, result)
        check(G("GetError", UInt)() == 0, "OpenGL error")
        return result[0]

    try:
        run_cases(sample)
    finally:
        current(display, None, None, None)
        E("DestroyContext", UInt, Ptr, Ptr)(display, ctx)
        E("Terminate", UInt, Ptr)(display)


def run_cases(sample):
    print('strength    pad 256     pad 16     pad 0')
    for i in (0,8,16,20,22,23,24,25,26,32,64,200):
        print(f'{i/1000:8.3f}'+''.join(f'{sample(i/1000,pad=p):11.3f}' for p in (256,16,0)))
    for pad in (0,16,256):
        for axis in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
            values=[sample(i/1000,pad=pad,axis=axis) for i in range(201)]
            assert all(math.isfinite(x) and 0<x<=(pad+8)*math.hypot(*axis) for x in values[1:])
            # UV division and multiplication round by one float32 ULP (0.000061 px at 640).
            assert all(a<b for a,b in zip(values,values[1:])) and abs(values[0])<.0002
            for i in range(200,-1,-1):assert values[i]==sample(i/1000,pad=pad,axis=axis)
        for depth in range(1,321):
            sweep=[sample(g,pad=pad,depth=depth) for g in (0,.016,.032,.064,.2)]
            assert all(a<=b+.001 for a,b in zip(sweep,sweep[1:]))
            if depth>=64:assert abs(sweep[-1])<.001
    for kwin in (True,False):assert sample(.032,band=0,kwin=kwin,zoom=.8)==0
    assert abs(sample(.032,aspect=4)-sample(.032))<.001
    assert sample(.032,gain=0)>0 and sample(.032,bezel_gain=0)>0
    assert sample(.032,gain=0,bezel_gain=0)==0
    assert sample(.064,zoom=.8)>sample(.032,zoom=.8)>0
    assert sample(.064,zoom=1.2)<sample(.032,zoom=1.2)<0
    assert abs(sample(.032)-sample(.032,chroma=1)-1)<.001
    assert abs(sample(.016)-sample(.016,chroma=1)-.5)<.001
    assert abs(sample(0,chroma=1))<.001 and abs(sample(.032,band=0,chroma=1,kwin=False))<.001
    assert sample(.032,light=1)>sample(.032)
    assert sample(.032,rim=0)<sample(.032,bezel_gain=1)<sample(.032)
    assert abs(sample(.032,axis=(0,1),aspect=4)-sample(.032))<.001
    print('New default rim gain 1 at .032', [round(sample(.032,pad=p,bezel_gain=1),3) for p in (256,16,0)])
    print('PASS current shader, host gains, bidirectional edges/corners, depth, Off, aspect and zoom')


if __name__ == "__main__":
    try:
        offscreen()
    except (RuntimeError, OSError, AttributeError) as exc:
        sys.exit("Probe did not complete: " + str(exc))
