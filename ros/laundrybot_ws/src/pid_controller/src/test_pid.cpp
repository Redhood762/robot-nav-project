#include <iostream>
#include <vector>

#include "pid_controller/pid.hpp"

int main()
{
    PID pid(1.0, 0.1, 0.05);

    double dt = 0.02;

    std::vector<double> errors =
    {
        10,
        8,
        6,
        5,
        3,
        2,
        1,
        0.5,
        0.2,
        0
    };

    std::cout << "Error\tPID Output\n";

    for(double error : errors)
    {
        double output = pid.update(error, dt);

        std::cout << error
                  << "\t"
                  << output
                  << std::endl;
    }

    return 0;
}
