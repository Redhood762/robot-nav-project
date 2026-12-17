#include "laundrybot_navigation/utils/route_json_loader.hpp"
#include <cmath>
#include <fstream>
#include <iostream>
#include <nlohmann/json.hpp>

bool RouteJsonLoader::loadFromFile(const std::string& path, Route& route)
{
    try {
        std::ifstream file(path);
        if (!file) throw std::runtime_error("could not open file");

        const auto data = nlohmann::json::parse(file);
        const auto& points = data.at("waypoints");
        if (!points.is_array() || points.empty()) throw std::runtime_error("expected waypoints");
        Route parsed;
        parsed.setRouteId(data.value("route_id", std::string{}));
        parsed.setRouteName(data.value("route_name", std::string{}));
        for (const auto& point : points) {
            Waypoint wp(point.at("x").get<double>(), point.at("y").get<double>(),
                        point.at("theta").get<double>(), point.at("distance").get<double>());
            if (!std::isfinite(wp.x) || !std::isfinite(wp.y) || !std::isfinite(wp.theta)
                || !std::isfinite(wp.distance)) throw std::runtime_error("non-finite waypoint");
            parsed.addWaypoint(wp);
        }
        route = parsed;
        return true;
    } catch (const std::exception& error) {
        std::cerr << path << ": " << error.what() << '\n';
        return false;
    }
}
