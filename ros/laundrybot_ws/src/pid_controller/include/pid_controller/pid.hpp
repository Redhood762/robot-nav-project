#ifndef PID_CONTROLLER_PID_HPP_
#define PID_CONTROLLER_PID_HPP_

class PID
{
public:
    PID(double kp, double ki, double kd);

    double update(double error, double dt);

    void reset();

private:
    double kp_;
    double ki_;
    double kd_;

    double integral_;
    double previous_error_;
    double integral_limit_;
    double previous_derivative_;
    double derivative_filter_alpha_;
};

#endif
