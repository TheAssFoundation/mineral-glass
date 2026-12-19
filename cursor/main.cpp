// SPDX-License-Identifier: GPL-3.0-or-later
#include "cursor.h"
#include "cursorsource.h"
#include "effect/effect.h"
#include "effect/effecthandler.h"
#include "input.h"
#include "pointer_input.h"
#include "scene/imageitem.h"
#include "scene/workspacescene.h"
#include "lens.h"
#include "motion.h"
#include <QRandomGenerator>
#include <KConfig>
#include <KConfigGroup>

#include <QDBusConnection>
#include <QElapsedTimer>
#include <QPointer>
#include <QTimer>
#include <algorithm>
#include <cmath>

namespace KWin
{

// KDE owns input and Shake Cursor's scale curve. Both sizes use one lens,
// one motion clock and the same unfiltered pointer position.
class MineralKiteEffect final : public Effect
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.mineralgl.Kite")
public:
    MineralKiteEffect()
    {
        readRotation();
        auto *cursors = Cursors::self();
        auto *mouse = cursors->mouse();
        m_last = mouse->pos();
        m_timer.setInterval(16);
        m_timer.setTimerType(Qt::PreciseTimer);
        connect(&m_timer, &QTimer::timeout, this, &MineralKiteEffect::advance);
        connect(mouse, &Cursor::themeChanged, this, [this] {
            reset();
            m_zoomTheme = {};
            updateShake();
        });
        connect(cursors, &Cursors::hiddenChanged, this, [this, cursors] {
            // Shake Cursor hides the pointer *before* constructing its item.
            // Never reset the pose in the middle of that hand-off.
            if (cursors->isCursorHidden()) {
                QTimer::singleShot(0, this, &MineralKiteEffect::updateShake);
            } else {
                restoreShake();
                damage();
                if (!m_timer.isActive()) rest();
            }
        });
        connect(cursors, &Cursors::currentCursorChanged, this, &MineralKiteEffect::reset);
        connect(mouse, &Cursor::cursorChanged, this, &MineralKiteEffect::reset);
        m_idle.setSingleShot(true);
        connect(&m_idle, &QTimer::timeout, this, [this] {
            if (m_box.isEmpty()) return;
            m_flash.start();
            m_elapsed.start();
            m_timer.start();
        });
        connect(effects, &EffectsHandler::screenLockingChanged, this, [this] {
            reset();
            updateShake();
        });
        // Item::childAdded is emitted from the base constructor. Wait until
        // the item is complete, but replace the cached image before it paints.
        connect(effects->scene()->overlayItem(), &Item::childAdded, this, [this, mouse] {
            if (!m_pending && mouse->themeName() == QStringLiteral("MineralKiteMesh")
                && Cursors::self()->isCursorHidden()) {
                m_pending = connect(effects->scene(), &WorkspaceScene::preFrameRender, this,
                                    &MineralKiteEffect::updateShake, Qt::SingleShotConnection);
            }
        });
        connect(effects->scene(), &WorkspaceScene::preFrameRender, this, [this] {
            if (m_shake && m_shake->parentItem()) {
                const double scale = m_shake->parentItem()->transform().m11();
                if (scale != m_scale) {
                    m_scale = scale;
                    damage();
                }
            }
        });
        updateShake();
        QDBusConnection::sessionBus().registerObject(QStringLiteral("/org/mineralgl/Kite"), this,
                                                     QDBusConnection::ExportScriptableSlots);
        connect(mouse, &Cursor::posChanged, this, [this, mouse](const QPointF &pos) {
            const QPointF delta = pos - m_last;
            m_last = pos;
            if (mouse->themeName() != QStringLiteral("MineralKiteMesh")) {
                return;
            }
            if (!m_timer.isActive()) {
                if (!arrow()) {
                    return;
                }
                m_elapsed.start();
                m_timer.start();
            }
            m_travel += delta;
            m_motion.start();
            m_idle.stop();
            if (m_flash.isValid()) {
                m_flash.invalidate();
                m_pose.gleam = -1;
            }
            damage();
        });
        reset();
    }

    ~MineralKiteEffect() override
    {
        QDBusConnection::sessionBus().unregisterObject(QStringLiteral("/org/mineralgl/Kite"));
        releaseArrow();
        if (m_lens) {
            effects->makeOpenGLContextCurrent();
            m_lens.reset();
        }
    }

    void reconfigure(ReconfigureFlags) override
    {
        readRotation();
        reset();
    }

    bool isActive() const override
    {
        return !m_box.isEmpty();
    }

    void prePaintScreen(ScreenPrePaintData &data) override
    {
        // Redraw the entire sample footprint on partial backdrop damage;
        // otherwise the previous arrow can get refracted into the next.
        if (data.paint.intersects(m_box)) data.paint += m_box;
        effects->prePaintScreen(data);
    }

    bool paintScreen(const RenderTarget &target, const RenderViewport &view, int mask,
                     const Region &region, LogicalOutput *screen) override
    {
        const bool ok = effects->paintScreen(target, view, mask, region, screen);
        auto *src = arrow();
        if (!ok || m_box.isEmpty()) return ok;
        if (!src || !target.framebuffer()) {
            releaseArrow();
            return ok;
        }
        if (!region.intersects(view.mapToDeviceCoordinatesAligned(Rect(m_box)))) return ok;
        if (!m_lens) m_lens = std::make_unique<KiteLens>();
        const bool zoom = m_shake && !m_zoomImage.isNull();
        const QSizeF size = src->size() * m_scale;
        const QPointF hot = zoom ? m_zoomHotspot * size.width() : src->hotspot() * m_scale;
        if (!m_lens->prepare(zoom ? m_zoomImage : src->image())
            || !m_lens->draw(target, view, m_box, m_last, hot, size,
                             m_pose.angle, m_pose.bank, m_pose.gleam)) {
            m_failed = true;
            releaseArrow();
        } else if (!m_hidden) {
            auto *item = effects->scene()->cursorItem();
            m_opacity = item->opacity();
            item->setOpacity(0);
            m_hidden = true;
        }
        return ok;
    }

public Q_SLOTS:
    Q_SCRIPTABLE bool refreshTheme()
    {
        auto *mouse = Cursors::self()->mouse();
        if (mouse->themeName() != QStringLiteral("MineralKiteMesh")) {
            return false;
        }
        // Cursor::updateTheme suppresses same-name/size updates. Tell KWin's
        // WaylandCursorImage to rediscover the newly published sprites.
        Q_EMIT mouse->themeChanged();
        return true;
    }

private:
    void restoreShake()
    {
        if (m_shake) m_shake->setOpacity(m_shakeOpacity);
        m_shake.clear();
        m_scale = 1;
    }

    void updateShake()
    {
        restoreShake();
        auto *mouse = Cursors::self()->mouse();
        if (!Cursors::self()->isCursorHidden() || effects->isScreenLocked()
            || mouse->themeName() != QStringLiteral("MineralKiteMesh")) {
            return;
        }
        // KWin 6.8 caches a separate high-DPI theme by name, size and
        // scale, so changing the material in place leaves its arrow stale.
        // Only touch the native ShakeCursorItem's image, never other overlays.
        for (auto *item : effects->scene()->overlayItem()->childItems()) {
            if (!item->inherits("KWin::ShakeCursorItem")) {
                continue;
            }
            for (auto *child : item->childItems()) {
                if (auto *image = qobject_cast<ImageItem *>(child)) {
                    const auto ratio = image->image().devicePixelRatio();
                    if (m_zoomTheme.isEmpty() || m_zoomTheme.devicePixelRatio() != ratio) {
                        m_zoomTheme = CursorTheme(mouse->themeName(), mouse->themeSize(), ratio);
                        m_zoomImage = {};
                        const auto sprites = m_zoomTheme.shape("left_ptr");
                        if (!sprites.isEmpty() && !sprites.first().data().isNull()) {
                            m_zoomImage = sprites.first().data();
                            m_zoomHotspot = sprites.first().hotspot() / m_zoomImage.deviceIndependentSize().width();
                        }
                    }
                    m_shake = image;
                    m_shakeOpacity = image->opacity();
                    m_scale = item->transform().m11();
                    damage();
                    return;
                }
            }
        }
        reset();
    }

    ShapeCursorSource *arrow() const
    {
        auto *cursors = Cursors::self();
        auto *mouse = cursors->mouse();
        if (cursors->currentCursor() != mouse || (cursors->isCursorHidden() && !m_shake) || effects->isScreenLocked()) {
            return nullptr;
        }
        auto *src = qobject_cast<ShapeCursorSource *>(mouse->source());
        if (!src || src->theme().name() != QStringLiteral("MineralKiteMesh")) {
            return nullptr;
        }
        const auto shape = src->shape();
        if (shape == "default" || shape == "left_ptr"
            || shape == "arrow" || shape == "top_left_arrow" || shape == "op_left_arrow") {
            return src;
        }
        return nullptr;
    }

    void releaseArrow()
    {
        if (m_shake) m_shake->setOpacity(m_shakeOpacity);
        if (m_hidden) {
            m_hidden = false;
            effects->scene()->cursorItem()->setOpacity(m_opacity);
        }
        if (!m_box.isEmpty()) {
            effects->addRepaint(Rect(m_box));
            m_box = {};
        }
    }

    void damage()
    {
        auto *src = arrow();
        if (!src || m_failed || !effects->isOpenGLCompositing()
            || src->size().isEmpty() || effects->animationTimeFactor() <= 0) {
            releaseArrow();
            return;
        }
        if (m_shake) m_shake->setOpacity(0);
        const int radius = qCeil(src->size().width() * m_scale * 1.25) + 2;
        const QRect next(m_last.toPoint() - QPoint(radius, radius), QSize(2*radius, 2*radius));
        if (!m_box.isEmpty() && next != m_box) effects->addRepaint(Rect(m_box));
        m_box = next;
        effects->addRepaint(Rect(m_box));
    }

    void rest()
    {
        m_timer.stop();
        if (!m_box.isEmpty()) m_idle.start(QRandomGenerator::global()->bounded(5200, 10200));
    }

    bool m_rotate = false;
    void readRotation()
    {
        KConfig config(QStringLiteral("kwinrc"), KConfig::SimpleConfig);
        m_rotate = config.group(QStringLiteral("Effect-liquidglass")).readEntry("KiteRotation", false);
    }

    void reset()
    {
        m_idle.stop();
        m_motion.invalidate();
        m_flash.invalidate();
        m_pose.settle(m_rotate);
        m_travel = {};
        releaseArrow();
        damage();
        rest();
    }

    void advance()
    {
        if (!arrow()) {
            reset();
            return;
        }
        const double elapsed = m_elapsed.restart();
        const auto travel = m_travel;
        m_travel = {};
        if (m_pose.advance(travel, elapsed, m_motion.isValid() ? m_motion.elapsed() : 0,
                           m_flash.isValid() ? m_flash.elapsed() : -1, m_rotate)) rest();
        damage();
    }

    std::unique_ptr<KiteLens> m_lens;
    QRect m_box;
    bool m_hidden = false, m_failed = false;
    double m_opacity = 1;
    QPointer<ImageItem> m_shake;
    QMetaObject::Connection m_pending;
    CursorTheme m_zoomTheme;
    QImage m_zoomImage;
    QPointF m_zoomHotspot;
    double m_scale = 1, m_shakeOpacity = 1;
    QPointF m_last;
    QTimer m_timer;
    QElapsedTimer m_elapsed;
    QTimer m_idle;
    QElapsedTimer m_motion, m_flash;
    QPointF m_travel;
    KiteMotion m_pose;
};

KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(MineralKiteEffect, "metadata.json", return true;, return false;)

} // namespace KWin

#include "main.moc"
