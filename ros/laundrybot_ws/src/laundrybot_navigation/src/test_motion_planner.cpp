#include <iostream>

#include "laundrybot_navigation/navigation/motion_planner.hpp"

int main()
{
    MotionPlanner planner;

    Pose robot(0.0, 0.0, 0.0);

    Waypoint target(
        2.0,
        0.0,
        0.0,
        2.0);

    MotionCommand command =
        planner.computeCommand(
            robot,
            target,
            NavigationState::FOLLOW_STRAIGHT,
            0.05);

    std::cout << "Linear Velocity : "
              << command.linear_velocity
              << std::endl;

    std::cout << "Angular Velocity: "
              << command.angular_velocity
              << std::endl;

    return 0;
}
