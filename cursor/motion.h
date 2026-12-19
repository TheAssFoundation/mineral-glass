// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <algorithm>
#include <cmath>
#include <QPointF>

namespace KWin
{
struct KiteMotion
{
    double angle = 0;
    double bank = 0;
    double gleam = -1;

    // Times in milliseconds. Only the image rotates; never delay the hotspot.
    bool advance(QPointF travel, double dt, double stopped, double flash, bool rotate)
    {
        constexpr double hold = 180;
        if (!rotate) angle = 0;
        const auto blend = [dt](double ms) { return -std::expm1(-dt / ms); };
        const auto wrap = [](double a) { return std::remainder(a, 2 * M_PI); };
        if (flash >= 0) {
            const double t = std::min(1., flash / 850.);
            const double wiggle = std::sin(4 * M_PI * t) * std::sin(M_PI * t);
            gleam = std::lerp(-.25, 1.3, t);
            bank = std::lerp(bank, wiggle, blend(50));
            if (t < 1 || std::abs(bank) > .002) return false;
        } else if (stopped < hold) {
            if (!travel.isNull()) goal = std::atan2(travel.y(), travel.x()) + M_PI_2 + .605;
            const double error = wrap(goal - angle);
            if (rotate && !travel.isNull()) angle = wrap(std::lerp(angle, angle + error, blend(42)));
            const double speed = std::hypot(travel.x(), travel.y()) / std::max(1., dt);
            drive = std::lerp(drive, std::min(1., speed / 1.5), blend(55));
            bank = std::lerp(bank, std::clamp(error * 1.8 + drive, -1., 1.), blend(70));
            returnBank = bank;
            return false;
        } else if (stopped < hold + 220.) {
            bank = std::lerp(returnBank, 0., (stopped - hold) / 220.);
            return false;
        }
        settle(rotate);
        return true;
    }

    // Cursor source changes may interrupt the lens. Preserve the last heading.
    void settle(bool rotate)
    {
        const double heading = rotate ? angle : 0.;
        *this = {};
        goal = angle = heading;
    }

private:
    double goal = 0, drive = 0;
    double returnBank = 0;
};
}
