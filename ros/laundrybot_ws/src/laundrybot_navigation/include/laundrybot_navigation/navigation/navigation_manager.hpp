#pragma once

#include "../models/route.hpp"
#include "../models/pose.hpp"
#include "navigation_state.hpp"
#include <cstddef>

class NavigationManager
{
public:
    static constexpr double GOAL_POSITION_TOLERANCE = 0.15;
    static constexpr double GOAL_HEADING_TOLERANCE = 0.05236;

    void setRoute(const Route& route, bool return_home = false);
    const Route& plannedRoute() const { return route_; }
    bool isReturning() const { return target_ >= outbound_count_ && outbound_count_ > 0; }
    void updatePose(const Pose& pose);
    void update();
    NavigationState getState() const;
    const Waypoint& getTargetWaypoint() const;

private:
    Route route_;
    Pose pose_;
    std::size_t target_ = 0;
    std::size_t outbound_count_ = 0;
    NavigationState state_ = NavigationState::IDLE;
};
