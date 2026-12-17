#include <iostream>

#include "laundrybot_navigation/utils/route_json_loader.hpp"

int main(int argc, char* argv[])
{
    Route route;

    const std::string file_path = argc > 1 ? argv[1] : "test_route.json";

    if (!RouteJsonLoader::loadFromFile(file_path, route))
    {
        std::cerr << "Failed to load route." << std::endl;
        return 1;
    }

    std::cout << "Route ID: "
              << route.getRouteId()
              << std::endl;

    std::cout << "Route Name: "
              << route.getRouteName()
              << std::endl;

    std::cout << "Waypoint Count: "
              << route.size()
              << std::endl;

    for (std::size_t i = 0; i < route.size(); ++i)
    {
        const Waypoint& wp =
            route.getWaypoint(i);

        std::cout
            << "Waypoint " << i
            << ": x=" << wp.x
            << ", y=" << wp.y
            << ", theta=" << wp.theta
            << ", distance=" << wp.distance
            << std::endl;
    }

    return 0;
}
