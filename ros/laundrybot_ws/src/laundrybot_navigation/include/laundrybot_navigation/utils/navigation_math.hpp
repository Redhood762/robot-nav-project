#ifndef LAUNDRYBOT_NAVIGATION_UTILS_NAVIGATION_MATH_HPP_
#define LAUNDRYBOT_NAVIGATION_UTILS_NAVIGATION_MATH_HPP_

#include "../models/pose.hpp"
#include "../models/waypoint.hpp"
#include "angle_utils.hpp"
#include <cmath>

namespace NavigationMath
{

inline double computeDistance(
    const Pose& pose,
    const Waypoint& waypoint)
{
    double dx = waypoint.x - pose.x;
    double dy = waypoint.y - pose.y;

    return std::sqrt(dx * dx + dy * dy);
}

inline double computeBearing(
    const Pose& pose,
    const Waypoint& waypoint)
{
    return std::atan2(
        waypoint.y - pose.y,
        waypoint.x - pose.x
    );
}

inline double computeHeadingError(
    const Pose& pose,
    const Waypoint& waypoint)
{
    double desired_heading =
        computeBearing(pose, waypoint);

    return normalizeAngle(
        desired_heading - pose.theta
    );
}
inline bool reachedWaypoint(
    const Pose& pose,
    const Waypoint& waypoint,
    double tolerance)
{
    return computeDistance(
        pose,
        waypoint
    ) <= tolerance;
}

}

#endif
