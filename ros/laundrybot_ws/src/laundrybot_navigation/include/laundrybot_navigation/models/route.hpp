#ifndef LAUNDRYBOT_NAVIGATION_MODELS_ROUTE_HPP_
#define LAUNDRYBOT_NAVIGATION_MODELS_ROUTE_HPP_

#include <cstddef>
#include <string>
#include <vector>

#include "waypoint.hpp"

class Route
{
public:

    Route();

    void addWaypoint(const Waypoint& waypoint);

    void clear();

    bool empty() const;

    std::size_t size() const;

    const Waypoint& getWaypoint(std::size_t index) const;

    void setRouteId(const std::string& id);

    void setRouteName(const std::string& name);

    const std::string& getRouteId() const;

    const std::string& getRouteName() const;

    const std::vector<Waypoint>& getWaypoints() const;

private:

    std::string route_id_;

    std::string route_name_;

    std::vector<Waypoint> waypoints_;

    bool isValidIndex(std::size_t index) const;
};

#endif
