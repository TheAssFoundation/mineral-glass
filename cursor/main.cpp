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
#include <QRandomGenerator>

#include <QDBusConnection>
#include <QElapsedTimer>
#include <QPointer>
#include <QTimer>
#include <algorithm>
#include <cmath>

namespace KWin
{

// Keep KWin's pointer and hotspot for input. Replace only its ordinary
// Mineral arrow's pixels; KDE still owns Shake Cursor magnification.
class MineralKiteEffect final : public Effect
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.mineralgl.Kite")
public:
    MineralKiteEffect()
    {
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
        connect(cursors, &Cursors::hiddenChanged, this, &MineralKiteEffect::reset);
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
        connect(input(), &InputRedirection::pointerButtonStateChanged, this, &MineralKiteEffect::reset);
        // Item::childAdded is emitted from the base constructor. Wait until
        // the item is complete, but replace the cached image before it paints.
        connect(effects->scene()->overlayItem(), &Item::childAdded, this, [this, mouse] {
            if (!m_pending && mouse->themeName() == QStringLiteral("MineralKiteMesh")
                && Cursors::self()->isCursorHidden()) {
                m_pending = connect(effects->scene(), &WorkspaceScene::preFrameRender, this,
                                    &MineralKiteEffect::updateShake, Qt::SingleShotConnection);
            }
        });
        updateShake();
        QDBusConnection::sessionBus().registerObject(QStringLiteral("/org/mineralgl/Kite"), this,
                                                     QDBusConnection::ExportScriptableSlots);
        connect(mouse, &Cursor::posChanged, this, [this, mouse](const QPointF &pos) {
            const QPointF delta = pos - m_last;
            m_last = pos;
            if (mouse->themeName() != QStringLiteral("MineralKiteMesh") || input()->pointer()->buttons()) {
                return;
            }
            if (!m_timer.isActive()) {
                if (!m_shake && !arrow()) {
                    return;
                }
                m_elapsed.start();
                m_timer.start();
            }
            m_travel += delta;
            m_motion.start();
            m_idle.stop();
            m_flash.invalidate();
            if (!m_shake) damage();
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
        if (!m_lens->prepare(src->image())
            || !m_lens->draw(target, view, m_box, m_last, src->hotspot(), src->size(),
                             m_angle, m_bank, m_gleam)) {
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
    static QByteArray pose(int level)
    {
        return level ? QByteArrayLiteral("rock-") + QByteArray::number(level + 6) : QByteArrayLiteral("left_ptr");
    }

    void updateShake()
    {
        m_shake.clear();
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
                    if (m_zoomTheme.isEmpty()) {
                        m_zoomTheme = CursorTheme(mouse->themeName(), mouse->themeSize(), image->image().devicePixelRatio());
                    }
                    m_shake = image;
                    showShake(0);
                    return;
                }
            }
        }
    }

    void showShake(int level)
    {
        const auto sprites = m_zoomTheme.shape(pose(level));
        if (sprites.isEmpty()) {
            return;
        }
        const auto &sprite = sprites.first();
        const auto image = sprite.data();
        if (m_shake->image().cacheKey() != image.cacheKey()) {
            m_shake->setImage(image);
            m_shake->setPosition(-sprite.hotspot());
            m_shake->setSize(image.deviceIndependentSize());
        }
    }

    ShapeCursorSource *arrow() const
    {
        auto *cursors = Cursors::self();
        auto *mouse = cursors->mouse();
        if (cursors->currentCursor() != mouse || cursors->isCursorHidden() || effects->isScreenLocked()) {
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
        if (!src || m_failed || input()->pointer()->buttons() || !effects->isOpenGLCompositing()
            || src->size().isEmpty() || effects->animationTimeFactor() <= 0) {
            releaseArrow();
            return;
        }
        const int radius = qCeil(src->size().width() * 1.25) + 2;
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

    void reset()
    {
        m_idle.stop();
        m_motion.invalidate();
        m_flash.invalidate();
        m_lean = m_velocity = m_angle = m_goal = m_bank = 0;
        m_gleam = -1;
        m_travel = {};
        releaseArrow();
        damage();
        rest();
        if (m_shake) {
            showShake(0);
        }
    }

    void advance()
    {
        auto *src = arrow();
        if (!src && !m_shake) {
            reset();
            return;
        }
        const double dt = std::clamp(m_elapsed.restart() / 1000., .004, .050);
        const auto travel = m_travel;
        m_travel = {};
        if (!m_shake) {
            if (!travel.isNull()) {
                m_goal = std::atan2(travel.y(), travel.x()) + M_PI_2 + .605;
            }
            const bool moving = m_motion.isValid() && m_motion.elapsed() < 180;
            if (!moving) m_goal = 0;
            const double t = m_flash.isValid() ? m_flash.elapsed() / 850. : 1.;
            const double wiggle = t < 1 ? std::sin(4*M_PI*t) * std::sin(M_PI*t) : 0;
            m_gleam = t < 1 ? 1.55*t - .25 : -1;
            const double error = std::remainder(m_goal + .19*wiggle - m_angle, 2*M_PI);
            m_angle = std::remainder(m_angle + error * (1 - std::exp(-(moving ? 36 : 18)*dt)), 2*M_PI);
            const double roll = std::clamp(error * 1.8 + wiggle + travel.manhattanLength() / 24., -1., 1.);
            m_bank += (roll - m_bank) * (1 - std::exp(-20*dt));
            if (!moving && t >= 1 && std::abs(m_angle) < .005 && std::abs(m_bank) < .01) {
                m_angle = m_bank = 0;
                rest();
            }
            damage();
            return;
        }
        const double goal = std::clamp((travel.x() - .69*travel.y()) / (dt * 210.), -6., 6.);
        const int steps = std::ceil(dt / .005);
        const double step = dt / steps;
        for (int i = 0; i < steps; ++i) {
            m_velocity += (1600. * (goal - m_lean) - 30. * m_velocity) * step;
            m_lean += m_velocity * step;
        }
        if (goal == 0 && std::abs(m_lean) < .25 && std::abs(m_velocity) < 8.) {
            reset();
            return;
        }
        const int level = qRound(std::clamp(m_lean, -6., 6.));
        showShake(level);
    }

    std::unique_ptr<KiteLens> m_lens;
    QRect m_box;
    bool m_hidden = false, m_failed = false;
    double m_opacity = 1;
    QPointer<ImageItem> m_shake;
    QMetaObject::Connection m_pending;
    CursorTheme m_zoomTheme;
    QPointF m_last;
    QTimer m_timer;
    QElapsedTimer m_elapsed;
    QTimer m_idle;
    QElapsedTimer m_motion, m_flash;
    QPointF m_travel;
    double m_angle = 0, m_goal = 0, m_bank = 0, m_gleam = -1;
    double m_lean = 0;
    double m_velocity = 0;
};

KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(MineralKiteEffect, "metadata.json", return true;, return false;)

} // namespace KWin

#include "main.moc"
