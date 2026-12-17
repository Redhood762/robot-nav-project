#include "laundrybot_navigation/models/route.hpp"

Route::Route()
{
}

void Route::addWaypoint(const Waypoint& waypoint)
{
    waypoints_.push_back(waypoint);
}

void Route::clear()
{
    waypoints_.clear();
}

bool Route::empty() const
{
    return waypoints_.empty();
}

std::size_t Route::size() const
{
    return waypoints_.size();
}

const Waypoint& Route::getWaypoint(std::size_t index) const
{
    return waypoints_.at(index);
}
void Route::setRouteId(const std::string& id)
{
    route_id_ = id;
}

void Route::setRouteName(const std::string& name)
{
    route_name_ = name;
}

const std::string& Route::getRouteId() const
{
    return route_id_;
}

const std::string& Route::getRouteName() const
{
    return route_name_;
}
const std::vector<Waypoint>& Route::getWaypoints() const
{
    return waypoints_;
}
bool Route::isValidIndex(std::size_t index) const
{
    return index < waypoints_.size();
}
