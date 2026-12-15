#version 440
// SPDX-License-Identifier: GPL-3.0-or-later
layout(location = 0) in vec4 qt_Vertex;
layout(location = 1) in vec2 qt_MultiTexCoord0;
layout(location = 0) out vec2 qt_TexCoord0;
layout(location = 1) out vec3 meshPosition;
#include "widget-block.glsl"

// Stable by vertex index. No frame clock, wallpaper sampling or per-frame noise.
vec3 crystalOffset(vec2 id)
{
    vec3 p = fract(vec3(id.xyx) * vec3(.1031, .11369, .13787));
    p += dot(p, p.yzx + 19.19);
    return fract((p.xxy + p.yxx) * p.zyx) - .5;
}

void main()
{
    if (meshInfo.z <= 0.) {
        meshPosition = vec3(qt_Vertex.xy, 0.);
        qt_TexCoord0 = qt_MultiTexCoord0;
        gl_Position = qt_Matrix * qt_Vertex;
        return;
    }
    vec2 cells = meshInfo.xy;
    vec2 index2 = floor(qt_MultiTexCoord0 * cells + .5);
    vec2 edges = min(index2, cells - index2);
    float span = min(size.x, size.y);
    // One perimeter strip on each side. Stretch the interior in two axes
    // without stretching the bevel when the widget becomes wide or tall.
    float bevel = min(14., span * .105);
    vec2 pitch = (size - 2. * bevel) / (cells - 2.);
    vec2 p = vec2(bevel) + (index2 - 1.) * pitch;
    vec3 rough = crystalOffset(index2);
    p += step(vec2(1.5), edges) * rough.xy * pitch * .29;
    p = mix(p, qt_MultiTexCoord0 * size, lessThan(edges, vec2(.5)));

    // Convex crown sampled at grid vertices with small, bounded irregularities.
    // Relief and pitch remain independent. Outside vertices stay pinned.
    vec2 xy = 2. * p / size - 1.;
    float height = bevel * (.72 + .85 * (1. - .5 * dot(xy, xy)));
    height += rough.z * min(.55 * bevel, .42 * min(pitch.x, pitch.y));
    height *= meshInfo.z * step(.5, min(edges.x, edges.y));
    meshPosition = vec3(p, height);
    // Project in item space. Qt Quick owns the final z for stacking and
    // batching. Keep UVs in the projected plane to preserve glyph outlines.
    vec2 projected = p + vec2(-.10, .075) * height;
    qt_TexCoord0 = projected / size;
    gl_Position = qt_Matrix * vec4(projected, 0., 1.);
}
