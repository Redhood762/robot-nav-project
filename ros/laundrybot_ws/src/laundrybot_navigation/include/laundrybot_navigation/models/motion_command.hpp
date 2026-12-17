#ifndef LAUNDRYBOT_NAVIGATION_MODELS_MOTION_COMMAND_HPP_
#define LAUNDRYBOT_NAVIGATION_MODELS_MOTION_COMMAND_HPP_

struct MotionCommand
{
    double linear_velocity;
    double angular_velocity;

    MotionCommand()
        : linear_velocity(0.0),
          angular_velocity(0.0)
    {
    }
};

#endif
