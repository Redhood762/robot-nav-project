#ifndef LAUNDRYBOT_NAVIGATION_MODELS_MOTION_LIMITS_HPP_
#define LAUNDRYBOT_NAVIGATION_MODELS_MOTION_LIMITS_HPP_

struct MotionLimits
{
    double max_linear_speed;
    double approach_speed;
    double turn_speed;

    double max_angular_speed;

    double goal_alignment_speed;

    MotionLimits()
        : max_linear_speed(0.60),
          approach_speed(0.35),
          turn_speed(0.20),
          max_angular_speed(1.20),
          goal_alignment_speed(0.40)
    {
    }
};

#endif
