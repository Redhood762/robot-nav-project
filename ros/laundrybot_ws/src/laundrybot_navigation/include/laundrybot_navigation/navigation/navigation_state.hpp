#ifndef LAUNDRYBOT_NAVIGATION_NAVIGATION_STATE_HPP_
#define LAUNDRYBOT_NAVIGATION_NAVIGATION_STATE_HPP_

enum class NavigationState
{
    IDLE,

    FOLLOW_STRAIGHT,

    APPROACH_TURN,

    TURN,

    GOAL_ALIGNMENT,

    FINISHED
};

inline const char* stateName(NavigationState state)
{
    switch (state) {
        case NavigationState::IDLE: return "IDLE";
        case NavigationState::FOLLOW_STRAIGHT: return "FOLLOW_STRAIGHT";
        case NavigationState::APPROACH_TURN: return "APPROACH_TURN";
        case NavigationState::TURN: return "TURN";
        case NavigationState::GOAL_ALIGNMENT: return "GOAL_ALIGNMENT";
        case NavigationState::FINISHED: return "FINISHED";
    }
    return "UNKNOWN";
}

#endif
