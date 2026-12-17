#ifndef LAUNDRYBOT_NAVIGATION_MODELS_WAYPOINT_HPP_
#define LAUNDRYBOT_NAVIGATION_MODELS_WAYPOINT_HPP_

struct Waypoint
{
    double x;
    double y;
    double theta;
    double distance;

    Waypoint()
        : x(0.0),
          y(0.0),
          theta(0.0),
          distance(0.0)
    {
    }

    Waypoint(double x_pos,
             double y_pos,
             double heading,
             double path_distance)
        : x(x_pos),
          y(y_pos),
          theta(heading),
          distance(path_distance)
    {
    }
};

#endif
