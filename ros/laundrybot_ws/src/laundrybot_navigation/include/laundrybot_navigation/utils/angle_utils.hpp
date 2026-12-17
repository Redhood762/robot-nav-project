#ifndef LAUNDRYBOT_NAVIGATION_UTILS_ANGLE_UTILS_HPP_
#define LAUNDRYBOT_NAVIGATION_UTILS_ANGLE_UTILS_HPP_

#include <cmath>

inline double normalizeAngle(double angle)
{
    while(angle > M_PI)
    {
        angle -= 2.0 * M_PI;
    }

    while(angle < -M_PI)
    {
        angle += 2.0 * M_PI;
    }

    return angle;
}

inline double angleDifference(
    double target,
    double current)
{
    return normalizeAngle(target - current);
}

#endif
