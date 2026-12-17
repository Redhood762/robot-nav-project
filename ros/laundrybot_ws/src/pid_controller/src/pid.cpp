#include "pid_controller/pid.hpp"
#include <algorithm>

PID::PID(double kp, double ki, double kd)
    : kp_(kp),
      ki_(ki),
      kd_(kd),
      integral_(0.0),
      previous_error_(0.0),
      integral_limit_(100.0),
      previous_derivative_(0.0),
      derivative_filter_alpha_(0.9)
{
}

double PID::update(double error, double dt)
{
    double proportional = kp_ * error;

    integral_ += error * dt;

    integral_ = std::clamp(
        integral_,
        -integral_limit_,
        integral_limit_
    );

    double integral = ki_ * integral_;

    double derivative = 0.0;

    if (dt > 0.0)
    {
    double raw_derivative =
        (error - previous_error_) / dt;

    derivative =
        derivative_filter_alpha_ * previous_derivative_
        + (1.0 - derivative_filter_alpha_) * raw_derivative;
    }

    previous_derivative_ = derivative;

    double derivative_output = kd_ * derivative;
    previous_error_ = error;

    return proportional +
       integral +
       derivative_output;
}
void PID::reset()
{
    integral_ = 0.0;
    previous_error_ = 0.0;
    previous_derivative_ = 0.0;
}
