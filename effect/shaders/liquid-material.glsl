// SPDX-License-Identifier: MIT
// Adapted from liquidGL, Copyright (c) NaughtyDuk (88f681a).
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in all
// copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.

vec3 shadeLiquid(vec2 local, vec2 size, float distanceToEdge, vec2 normal,
                 vec2 screen, vec2 backdropSize, float bevel, float bezel, float refractionWidth,
                 vec2 chromaticOffset)
{
    // Strength enters once here. Both hosts pass logical lengths.
    float strength = refractionWidth > 0.0 ? opticalRefraction : 0.0;
    float width = min(bevel, refractionWidth);
    float edge = width > 0.0 ? 1.0 - smoothstep(0.0, width, -distanceToEdge) : 0.0;
    float rim = bezel > 0.0 ? 1.0 - smoothstep(0.0, bezel, -distanceToEdge) : 0.0;
    float offsetAmount = edge * (opticalParameters.x * refractionWidth * 0.0625
                              + rim * opticalParameters.y * bezel * 0.125);
    vec2 radial = local - size * 0.5;
    float centerBlend = smoothstep(0.15, 0.45, length(radial / max(size, vec2(1.0))));
    vec2 bend = normal * offsetAmount * centerBlend * strength;
    // Calibrated zoom at .032, with a smooth approach to twice that change.
    vec2 zoom = radial * (1.0 / opticalParameters.w - 1.0) * (2.0 * strength / (1.0 + strength));
    // Compress travel into the available capture on each axis. A larger bend
    // approaches the boundary instead of reversing direction or pinning there.
    vec2 delta = zoom + bend;
    vec2 room = max(vec2(0.0), mix(screen, backdropSize - screen, step(vec2(0.0), delta)) - vec2(0.5));
    vec2 uv = (screen + delta * room / max(room + abs(delta), vec2(0.0001))) / backdropSize;
    // The source resolves five taps when frost is zero. The shared Kawase
    // pass handles frost here; this resolve keeps its refraction sampling.
    vec2 texel = halfpixel * 2.0;
    vec3 col = lgOpticalBackdrop(uv)
        + lgOpticalBackdrop(uv + vec2(texel.x, 0.0)) + lgOpticalBackdrop(uv - vec2(texel.x, 0.0))
        + lgOpticalBackdrop(uv + vec2(0.0, texel.y)) + lgOpticalBackdrop(uv - vec2(0.0, texel.y));
    col *= 0.2;
    col = lgSplitOpticalBackdrop(col, uv, chromaticOffset * opticalParameters.z * min(1.0, strength));
    // Fixed phase of the original two lights (t = 5 s). Drawing the same
    // surface twice is deterministic and never forces a compositor repaint.
    vec2 point = local / size;
    float glint = (1.0 - smoothstep(0.0, 0.4, distance(point, vec2(1.005, 0.542)))) * 0.1
        + (1.0 - smoothstep(0.0, 0.4, distance(point, vec2(0.212, 0.824)))) * 0.08;
    return lgOpticalEncode(lgOpticalDecode(col) + glint * opticalSurface.x);
}
