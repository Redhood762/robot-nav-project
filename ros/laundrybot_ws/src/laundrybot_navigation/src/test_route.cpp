#include <iostream>

#include "laundrybot_navigation/models/route.hpp"

int main()
{
    Route route;

    route.setRouteId("route_001");
    route.setRouteName("Bedroom Route");

    route.addWaypoint(Waypoint(0.0, 0.0, 0.0, 0.0));
    route.addWaypoint(Waypoint(1.0, 0.0, 0.0, 1.0));
    route.addWaypoint(Waypoint(2.0, 0.5, 0.4, 2.1));

    std::cout << "Route ID: " << route.getRouteId() << '\n';
    std::cout << "Route Name: " << route.getRouteName() << '\n';
    std::cout << "Waypoints: " << route.size() << '\n';

    const Waypoint& wp = route.getWaypoint(1);

    std::cout << "Waypoint 2:\n";
    std::cout << "x = " << wp.x << '\n';
    std::cout << "y = " << wp.y << '\n';
    std::cout << "theta = " << wp.theta << '\n';
    std::cout << "distance = " << wp.distance << '\n';

    return 0;
}
