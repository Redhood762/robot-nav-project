#ifndef LAUNDRYBOT_NAVIGATION_UTILS_ROUTE_JSON_LOADER_HPP_
#define LAUNDRYBOT_NAVIGATION_UTILS_ROUTE_JSON_LOADER_HPP_

#include <string>

#include "../models/route.hpp"

namespace RouteJsonLoader
{

bool loadFromFile(
    const std::string& file_path,
    Route& route);

}

#endif
