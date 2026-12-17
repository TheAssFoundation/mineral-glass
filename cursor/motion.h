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
    bool advance(QPointF travel, double dt, double stopped, double flash)
    {
        constexpr double hold = 180;
        constexpr double duration = 1000;
        const auto blend = [dt](double ms) { return -std::expm1(-dt / ms); };
        const auto wrap = [](double a) { return std::remainder(a, 2 * M_PI); };
        if (flash >= 0) {
            const double t = std::min(1., flash / 850.);
            const double wiggle = std::sin(4 * M_PI * t) * std::sin(M_PI * t);
            gleam = std::lerp(-.25, 1.3, t);
            angle = std::lerp(angle, .19 * wiggle, blend(32));
            bank = std::lerp(bank, wiggle, blend(50));
            if (t < 1 || std::abs(angle) > .001 || std::abs(bank) > .002) return false;
        } else if (stopped < hold) {
            if (!travel.isNull()) goal = std::atan2(travel.y(), travel.x()) + M_PI_2 + .605;
            const double error = wrap(goal - angle);
            angle = wrap(std::lerp(angle, angle + error, blend(42)));
            const double speed = std::hypot(travel.x(), travel.y()) / std::max(1., dt);
            drive = std::lerp(drive, std::min(1., speed / 1.5), blend(55));
            bank = std::lerp(bank, std::clamp(error * 1.8 + drive, -1., 1.), blend(70));
            returnFrom = angle;
            returnBank = bank;
            return false;
        } else if (stopped < hold + duration) {
            // Interpolate from the fixed release pose, not the previous
            // frame. A late tick samples the same path at the correct time.
            const double elapsed = stopped - hold;
            angle = std::lerp(returnFrom, 0., elapsed / duration);
            bank = std::lerp(returnBank, 0., std::min(1., elapsed / 220.));
            drive = 0;
            return false;
        }
        *this = {};
        return true;
    }

private:
    double goal = 0, drive = 0;
    double returnFrom = 0, returnBank = 0;
};
}
