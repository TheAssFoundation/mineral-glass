// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "core/rendertarget.h"
#include "core/renderviewport.h"
#include "opengl/glframebuffer.h"
#include "opengl/glshader.h"
#include "opengl/glshadermanager.h"
#include "opengl/gltexture.h"

namespace KWin
{
// The neutral Xcursor sprite supplies the material and silhouette. Keep a
// single cursor-sized copy of the scene, entirely on the compositor GPU.
class KiteLens
{
public:
    bool prepare(const QImage &image)
    {
        if (image.isNull()) return false;
        if (!shader) {
            shader = ShaderManager::instance()->loadShaderFromCode(R"(#version 140
                in vec2 position;
                uniform mat4 mvp;
                uniform vec2 extent;
                out vec2 uv;
                void main() {
                    uv = position / extent;
                    gl_Position = mvp * vec4(position, 0., 1.);
                })", R"(#version 140
                in vec2 uv;
                out vec4 color;
                uniform sampler2D stone, scene;
                uniform vec2 pivot, turn, ratio, hotspot;
                uniform float bank, gleam;
                uniform vec4 limits;
                void main() {
                    mat2 rot = mat2(turn, vec2(-turn.y, turn.x));
                    vec2 p = ((uv - pivot) * ratio) * rot;
                    // The baked kite points up-left, .605 rad from vertical.
                    vec2 axis = vec2(.56876,.82250);
                    vec2 across = vec2(axis.y,-axis.x);
                    float along = dot(p,axis);
                    float side = dot(p,across);
                    vec2 st = p + hotspot + across * side * (.17 * abs(bank));
                    if (any(lessThan(st,vec2(0))) || any(greaterThan(st,vec2(1)))) discard;
                    vec4 gem = texture(stone, st);
                    if (gem.a <= .002) discard;
                    // Opposing pavilion planes bend light in opposite
                    // directions. Clamp to the portion inside this output.
                    float slope = sign(side + .045 * bank) * .106 + .062 * bank;
                    vec2 bend = rot * (across * slope + axis * (.5 - along) * .26) / ratio;
                    vec2 sampleAt = clamp(uv + bend, limits.xy, limits.zw);
                    vec3 transmitted = texture(scene, vec2(sampleAt.x,1.-sampleAt.y)).rgb;
                    float line = abs(along + .55 * side - gleam);
                    float shine = 1. - smoothstep(.005,.085,line);
                    float facet = max(0.,bank * sign(side));
                    color = vec4(.62 * gem.rgb + gem.a * (.38 * transmitted
                        + vec3(.78,.93,1.) * (shine + .18 * facet)), gem.a);
                })");
        }
        if (!shader) return false;
        if (!stone || key != image.cacheKey()) {
            stone = GLTexture::upload(image);
            if (!stone) return false;
            stone->setFilter(GL_LINEAR);
            key = image.cacheKey();
        }
        return true;
    }

    bool draw(const RenderTarget &target, const RenderViewport &view, const QRect &box,
              QPointF tip, QPointF hot, QSizeF size, double angle, double bank, double gleam)
    {
        const QRect clip = box.intersected(QRectF(view.renderRect()).toAlignedRect());
        if (clip.isEmpty()) return true;
        const QRect device = view.mapToDeviceCoordinatesAligned(Rect(box));
        const QRect part = QRect(view.mapToDeviceCoordinatesAligned(Rect(clip))).translated(-device.topLeft());
        if (!scene || scene->size() != device.size()) {
            fbo.reset();
            scene = GLTexture::allocate(GL_RGBA16F, device.size());
            if (!scene) return false;
            scene->setFilter(GL_LINEAR);
            scene->setWrapMode(GL_CLAMP_TO_EDGE);
            fbo = std::make_unique<GLFramebuffer>(scene.get());
        }
        if (!fbo->valid() || !fbo->blitFromRenderTarget(target, view, clip, part)) return false;
        auto mvp = view.projectionMatrix();
        mvp.translate(device.x(), device.y());
        ShaderBinder binder(shader.get());
        shader->setUniform("mvp", mvp);
        shader->setUniform("stone", 0);
        shader->setUniform("scene", 1);
        shader->setUniform("extent", QVector2D(device.width(), device.height()));
        shader->setUniform("pivot", QVector2D(tip - box.topLeft()) / box.width());
        shader->setUniform("hotspot", QVector2D(hot) / size.width());
        shader->setUniform("ratio", QVector2D(box.width() / size.width(), box.height() / size.height()));
        shader->setUniform("turn", QVector2D(std::cos(angle), std::sin(angle)));
        shader->setUniform("bank", float(bank));
        shader->setUniform("gleam", float(gleam));
        shader->setUniform("limits", QVector4D((part.left()+.5)/device.width(), (part.top()+.5)/device.height(),
                                               (part.right()+.5)/device.width(), (part.bottom()+.5)/device.height()));
        glActiveTexture(GL_TEXTURE1);
        scene->bind();
        glActiveTexture(GL_TEXTURE0);
        stone->bind();
        glEnable(GL_BLEND);
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        stone->render(device.size());
        glDisable(GL_BLEND);
        stone->unbind();
        glActiveTexture(GL_TEXTURE1);
        scene->unbind();
        glActiveTexture(GL_TEXTURE0);
        return true;
    }

private:
    qint64 key = 0;
    std::unique_ptr<GLShader> shader;
    std::unique_ptr<GLTexture> stone, scene;
    std::unique_ptr<GLFramebuffer> fbo;
};
}
