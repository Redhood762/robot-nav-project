#pragma once

#include "../models/motion_command.hpp"
#include "../models/motion_limits.hpp"
#include "../models/pose.hpp"
#include "../models/waypoint.hpp"
#include "navigation_state.hpp"
#include "pid_controller/pid.hpp"

class MotionPlanner
{
public:
    MotionPlanner();
    MotionCommand computeCommand(const Pose& pose, const Waypoint& target,
                                 NavigationState state, double dt);

private:
    MotionLimits limits_;
    PID heading_pid_;
};
