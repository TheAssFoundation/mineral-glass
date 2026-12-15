// SPDX-License-Identifier: GPL-3.0-or-later
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;

layout(location = 1) in vec3 meshPosition;
#include "widget-block.glsl"

layout(binding = 1) uniform sampler2D backdrop;
layout(binding = 2) uniform sampler2D sharpBackdrop;
layout(binding = 5) uniform sampler2D retroFrame;
