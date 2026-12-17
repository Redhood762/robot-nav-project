#include <iomanip>
#include <iostream>
#include "laundrybot_navigation/navigation/motion_planner.hpp"
#include "laundrybot_navigation/navigation/navigation_manager.hpp"

int main()
{
    std::size_t count;
    bool return_home;
    if (!(std::cin >> count >> return_home) || count == 0) return 1;
    Route route;
    for (std::size_t i = 0; i < count; ++i) {
        Waypoint next;
        if (!(std::cin >> next.x >> next.y >> next.theta >> next.distance)) return 1;
        route.addWaypoint(next);
    }
    NavigationManager manager;
    MotionPlanner planner;
    manager.setRoute(route, return_home);
    std::cout << std::setprecision(16);
    Pose pose;
    double dt;
    while (std::cin >> pose.x >> pose.y >> pose.theta >> dt) {
        manager.updatePose(pose);
        manager.update();
        const auto& target = manager.getTargetWaypoint();
        const auto state = manager.getState();
        const auto command = planner.computeCommand(pose, target, state, dt);
        std::cout << stateName(state) << ' ' << target.x << ' ' << target.y << ' '
                  << command.linear_velocity << ' ' << command.angular_velocity << ' '
                  << (manager.isReturning() ? "return" : "outbound") << std::endl;
    }
    return 0;
}
