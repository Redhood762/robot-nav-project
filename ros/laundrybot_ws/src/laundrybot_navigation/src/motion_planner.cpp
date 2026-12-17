#include "laundrybot_navigation/navigation/motion_planner.hpp"
#include "laundrybot_navigation/utils/navigation_math.hpp"
#include <algorithm>

MotionPlanner::MotionPlanner() : heading_pid_(2.0, 0.0, 0.2) {}

MotionCommand MotionPlanner::computeCommand(const Pose& pose, const Waypoint& target,
                                            NavigationState state, double dt)
{
    MotionCommand command;
    if (state == NavigationState::IDLE || state == NavigationState::FINISHED) {
        heading_pid_.reset();
        return command;
    }
    const double distance = NavigationMath::computeDistance(pose, target);
    const bool align = state == NavigationState::GOAL_ALIGNMENT || distance < 0.10;
    const double error = align ? angleDifference(target.theta, pose.theta)
                               : NavigationMath::computeHeadingError(pose, target);
    if (state == NavigationState::FOLLOW_STRAIGHT || state == NavigationState::APPROACH_TURN) {
        const double limit = state == NavigationState::APPROACH_TURN
                           ? limits_.approach_speed : limits_.max_linear_speed;
        command.linear_velocity = std::min(distance, limit);
    }
    command.angular_velocity = std::clamp(heading_pid_.update(error, dt),
                                          -limits_.max_angular_speed, limits_.max_angular_speed);
    return command;
}
