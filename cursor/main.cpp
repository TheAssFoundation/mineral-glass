// SPDX-License-Identifier: GPL-3.0-or-later
#include "cursor.h"
#include "cursorsource.h"
#include "effect/effect.h"
#include "effect/effecthandler.h"

#include <QPointer>
#include <QTimer>
#include <algorithm>

namespace KWin
{

// Reuse the compositor's ordinary cursor path. No overlay, input interception,
// forced software cursor or scene redraw. Only the selected theme opts in.
class MineralKiteEffect final : public Effect
{
    Q_OBJECT
public:
    MineralKiteEffect()
    {
        auto *cursors = Cursors::self();
        auto *mouse = cursors->mouse();
        m_last = mouse->pos();
        m_timer.setInterval(16);
        m_timer.setTimerType(Qt::PreciseTimer);
        connect(&m_timer, &QTimer::timeout, this, &MineralKiteEffect::advance);
        connect(mouse, &Cursor::themeChanged, this, &MineralKiteEffect::reset);
        connect(cursors, &Cursors::hiddenChanged, this, &MineralKiteEffect::reset);
        connect(effects, &EffectsHandler::screenLockingChanged, this, &MineralKiteEffect::reset);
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
                m_timer.start();
            }
            // Aggregate high polling rate mice once per display interval.
            m_travel += delta.x() - .48 * delta.y();
        });
    }

    ~MineralKiteEffect() override
    {
        reset();
    }

    bool isActive() const override
    {
        return false; // No painting hook is needed.
    }

private:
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
            || shape == "arrow" || shape == "top_left_arrow") {
            return src;
        }
        return nullptr;
    }

    void reset()
    {
        m_timer.stop();
        m_level = 0;
        m_travel = 0;
        auto src = m_owned;
        m_owned.clear();
        // A client may have requested text, resize, etc. since the last tick.
        if (src && src->shape() == m_pose) {
            src->setShape(m_original);
        }
    }

    void advance()
    {
        auto *src = arrow();
        if (!src || (m_owned && src != m_owned)) {
            reset();
            return;
        }
        const int goal = qRound(std::clamp(m_travel / 4., -6., 6.));
        m_travel = 0;
        m_level += std::clamp(goal - m_level, -2, 2);
        if (m_level == 0) {
            reset();
            return;
        }
        const auto pose = QByteArrayLiteral("kite-") + QByteArray::number(m_level + 6);
        if (src->shape() == pose) {
            return;
        }
        if (src->theme().shape(pose).isEmpty()) {
            reset();
            return;
        }
        if (src != m_owned || src->shape() != m_pose) {
            m_owned = src;
            m_original = src->shape();
        }
        m_pose = pose;
        src->setShape(pose);
    }

    QPointer<ShapeCursorSource> m_owned;
    QByteArray m_original;
    QByteArray m_pose;
    QPointF m_last;
    QTimer m_timer;
    double m_travel = 0;
    int m_level = 0;
};

KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(MineralKiteEffect, "metadata.json", return true;, return false;)

} // namespace KWin

#include "main.moc"
