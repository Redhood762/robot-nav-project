#include <iostream>
#include <vector>

#include "laundrybot_navigation/navigation/navigation_manager.hpp"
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

    NavigationManager navigation;

    navigation.setRoute(route);

    std::vector<Pose> test_poses =
    {
        Pose(0.0, 0.0, 0.0),
        Pose(2.0, 0.0, 0.0),
        Pose(4.0, 0.0, 0.0),
        Pose(5.0, 0.0, 0.0),
        Pose(5.0, 0.5, 1.57),
Pose(5.0, 1.0, 1.57),
Pose(5.0, 1.5, 1.57),
Pose(5.0, 2.0, 1.57),
Pose(5.0, 3.0, 1.57)
    };

    for (const Pose& pose : test_poses)
    {
        navigation.updatePose(pose);
        navigation.update();

        const Waypoint& target =
            navigation.getTargetWaypoint();

        std::cout << "\nRobot pose: "
                  << "x=" << pose.x
                  << ", y=" << pose.y
                  << std::endl;

        std::cout << "State: "
                  << static_cast<int>(navigation.getState())
                  << std::endl;

        std::cout << "Target: "
                  << "x=" << target.x
                  << ", y=" << target.y
                  << ", distance=" << target.distance
                  << std::endl;
    }

    return 0;
}
