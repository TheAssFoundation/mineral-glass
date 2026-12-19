// SPDX-License-Identifier: GPL-3.0-or-later
#include "motion.h"
int main()
{
    for (bool rotate : {false, true}) {
        for (int direction = 0; direction < 24; ++direction) {
            KWin::KiteMotion pose;
            const double a = direction * M_PI / 12.;
            const QPointF delta(8 * std::cos(a), 8 * std::sin(a));
            for (int i = 0; i < 30; ++i) {
                pose.advance(delta, 16, 0, -1, rotate);
                if (!rotate && pose.angle != 0) return 1;
            }
            const double heading = pose.angle;
            if (rotate && heading == 0) return 2;
            if (pose.bank == 0) return 3;
            for (int t = 16; t <= 2048; t += 16) {
                pose.advance({}, 16, t, -1, rotate);
                if (pose.angle != heading) return 4;
            }
            pose.settle(rotate);
            for (int t = 0; t <= 1200; t += 16) {
                pose.advance({}, 16, 6000, t, rotate);
                if (pose.angle != heading) return 5;
            }
            pose.settle(false);
            if (pose.angle != 0) return 6;
        }
    }
}
