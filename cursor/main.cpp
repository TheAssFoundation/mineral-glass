// SPDX-License-Identifier: GPL-3.0-or-later
#include "cursor.h"
#include "cursorsource.h"
#include "effect/effect.h"
#include "effect/effecthandler.h"
#include "input.h"
#include "pointer_input.h"
#include "scene/imageitem.h"
#include "scene/workspacescene.h"

#include <QDBusConnection>
#include <QElapsedTimer>
#include <QPointer>
#include <QTimer>
#include <algorithm>
#include <cmath>

namespace KWin
{

// Use KWin's ordinary pointer and, during Shake Cursor, its own magnified
// image. KDE still owns detection, positioning, magnification and deflation.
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
            // Signed travel perpendicular to the sloping kite, independent
            // of how many mouse reports arrive in this animation interval.
            m_travel += delta.x() - .69 * delta.y();
        });
    }

    ~MineralKiteEffect() override
    {
        QDBusConnection::sessionBus().unregisterObject(QStringLiteral("/org/mineralgl/Kite"));
        reset();
    }

    bool isActive() const override
    {
        return false; // No painting hook is needed.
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
        if ((src == m_owned && shape == m_pose) || shape == "default" || shape == "left_ptr"
            || shape == "arrow" || shape == "top_left_arrow" || shape == "op_left_arrow") {
            return src;
        }
        return nullptr;
    }

    void releaseArrow()
    {
        auto src = m_owned;
        m_owned.clear();
        // A client may have requested text, resize, etc. since the last tick.
        if (src && src->shape() == m_pose) {
            src->setShape(m_original);
        }
    }

    void reset()
    {
        m_timer.stop();
        m_lean = m_velocity = m_travel = 0;
        releaseArrow();
        if (m_shake) {
            showShake(0);
        }
    }

    void advance()
    {
        auto *src = arrow();
        if ((!src && !m_shake) || (m_owned && src != m_owned)) {
            reset();
            return;
        }
        // Damped spring in pose units. Substep late ticks so a stalled
        // compositor cannot fling the tip past the +/-9 degree limit.
        const double dt = std::clamp(m_elapsed.restart() / 1000., .004, .050);
        const double goal = std::clamp(m_travel / (dt * 210.), -6., 6.);
        m_travel = 0;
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
        if (m_shake) {
            showShake(level);
            return;
        }
        if (!level) {
            releaseArrow(); // Allow the spring to pass through zero and rebound.
            return;
        }
        auto next = pose(level);
        if (src->shape() == next) {
            return;
        }
        if (src->theme().shape(next).isEmpty()) {
            next = QByteArrayLiteral("kite-") + QByteArray::number(level + 6);
            if (src->theme().shape(next).isEmpty()) {
                reset();
                return;
            }
        }
        if (src != m_owned || src->shape() != m_pose) {
            m_owned = src;
            m_original = src->shape();
        }
        m_pose = next;
        src->setShape(next);
    }

    QPointer<ShapeCursorSource> m_owned;
    QPointer<ImageItem> m_shake;
    QMetaObject::Connection m_pending;
    CursorTheme m_zoomTheme;
    QByteArray m_original;
    QByteArray m_pose;
    QPointF m_last;
    QTimer m_timer;
    QElapsedTimer m_elapsed;
    double m_travel = 0;
    double m_lean = 0;
    double m_velocity = 0;
};

KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(MineralKiteEffect, "metadata.json", return true;, return false;)

} // namespace KWin

#include "main.moc"
