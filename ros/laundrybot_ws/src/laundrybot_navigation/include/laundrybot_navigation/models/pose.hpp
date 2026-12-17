#ifndef LAUNDRYBOT_NAVIGATION_MODELS_POSE_HPP_
#define LAUNDRYBOT_NAVIGATION_MODELS_POSE_HPP_

struct Pose
{
    double x;
    double y;
    double theta;

    Pose()
        : x(0.0),
          y(0.0),
          theta(0.0)
    {
    }

    Pose(double x_pos,
         double y_pos,
         double heading)
        : x(x_pos),
          y(y_pos),
          theta(heading)
    {
    }
};

#endif
