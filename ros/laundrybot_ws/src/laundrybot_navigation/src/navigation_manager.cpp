#include "laundrybot_navigation/navigation/navigation_manager.hpp"
#include "laundrybot_navigation/utils/navigation_math.hpp"

namespace {
constexpr double waypoint_radius = 0.12;
constexpr double turn_entry = 0.52;
constexpr double turn_exit = 0.09;
constexpr double approach_distance = 0.65;
}

void NavigationManager::setRoute(const Route& route, bool return_home)
{
    route_ = route;
    outbound_count_ = route.size();
    if (return_home && outbound_count_ > 1) {
        double distance = route.getWaypoint(outbound_count_ - 1).distance;
        for (std::size_t i = outbound_count_ - 1; i > 0; --i) {
            const auto& from = route.getWaypoint(i);
            auto next = route.getWaypoint(i - 1);
            const double dx = next.x - from.x;
            const double dy = next.y - from.y;
            distance += std::hypot(dx, dy);
            next.distance = distance;
            if (i > 1 && (dx != 0.0 || dy != 0.0)) next.theta = std::atan2(dy, dx);
            route_.addWaypoint(next);
        }
    }
    target_ = 0;
    state_ = NavigationState::IDLE;
}

void NavigationManager::updatePose(const Pose& pose) { pose_ = pose; }
NavigationState NavigationManager::getState() const { return state_; }
const Waypoint& NavigationManager::getTargetWaypoint() const { return route_.getWaypoint(target_); }

void NavigationManager::update()
{
    if (route_.empty() || state_ == NavigationState::FINISHED) {
        return;
    }
    const auto last = route_.size() - 1;
    while (target_ < last && NavigationMath::reachedWaypoint(pose_, getTargetWaypoint(), waypoint_radius)) {
        ++target_;
    }
    const auto& target = getTargetWaypoint();
    const double distance = NavigationMath::computeDistance(pose_, target);
    if (target_ == last && distance <= GOAL_POSITION_TOLERANCE) {
        const double error = std::abs(angleDifference(target.theta, pose_.theta));
        state_ = error <= GOAL_HEADING_TOLERANCE ? NavigationState::FINISHED
                                                : NavigationState::GOAL_ALIGNMENT;
        return;
    }

    const double bearing = NavigationMath::computeBearing(pose_, target);
    const double error = std::abs(angleDifference(bearing, pose_.theta));
    const double turn_threshold = state_ == NavigationState::TURN ? turn_exit : turn_entry;
    if (error > turn_threshold) {
        state_ = NavigationState::TURN;
        return;
    }
    state_ = NavigationState::FOLLOW_STRAIGHT;
    if (target_ < last && distance < approach_distance) {
        const auto& next = route_.getWaypoint(target_ + 1);
        const double next_bearing = std::atan2(next.y - target.y, next.x - target.x);
        if (std::abs(angleDifference(next_bearing, bearing)) > turn_entry) {
            state_ = NavigationState::APPROACH_TURN;
        }
    }
}
