#include <chrono>
#include <cmath>
#include <memory>
#include <stdexcept>
#include <string>

#include "ament_index_cpp/get_package_share_directory.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "nav_msgs/msg/path.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

#include "laundrybot_navigation/navigation/motion_planner.hpp"
#include "laundrybot_navigation/navigation/navigation_manager.hpp"
#include "laundrybot_navigation/utils/route_json_loader.hpp"

using geometry_msgs::msg::PoseStamped;
using geometry_msgs::msg::Twist;
using nav_msgs::msg::Odometry;
using nav_msgs::msg::Path;

class NavigationNode : public rclcpp::Node
{
public:
    NavigationNode() : Node("laundrybot_navigation")
    {
        const auto share = ament_index_cpp::get_package_share_directory("laundrybot_navigation");
        const auto file = declare_parameter<std::string>("route_file", share + "/routes/test_route.json");
        Route route;
        if (!RouteJsonLoader::loadFromFile(file, route)) throw std::runtime_error("Invalid route: " + file);
        manager_.setRoute(route, declare_parameter<bool>("return_home", false));

        auto latched = rclcpp::QoS(1).transient_local();
        reference_ = create_publisher<Path>("/laundrybot/route", latched);
        trail_ = create_publisher<Path>("/laundrybot/trail", latched);
        target_ = create_publisher<PoseStamped>("/laundrybot/target", 10);
        state_ = create_publisher<std_msgs::msg::String>("/laundrybot/state", latched);
        commands_ = create_publisher<Twist>("/cmd_vel", 10);
        Path path;
        path.header.frame_id = "odom";
        path.header.stamp = now();
        for (const auto& point : manager_.plannedRoute().getWaypoints()) {
            path.poses.push_back(stampedPose(point));
        }
        reference_->publish(path);
        subscription_ = create_subscription<Odometry>("/odom", 10, [this](Odometry::ConstSharedPtr msg) {
            const auto& p = msg->pose.pose;
            const auto& q = p.orientation;
            pose_ = Pose(p.position.x, p.position.y,
                         std::atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z)));
            manager_.updatePose(pose_);
            have_pose_ = true;
            if (driven_.poses.empty() || std::hypot(pose_.x - driven_.poses.back().pose.position.x,
                                                    pose_.y - driven_.poses.back().pose.position.y) >= 0.03) {
                PoseStamped sample;
                sample.header = msg->header;
                sample.pose = p;
                driven_.header = sample.header;
                driven_.poses.push_back(sample);
                trail_->publish(driven_);
            }
        });
        timer_ = create_wall_timer(std::chrono::milliseconds(50), [this]() { update(); });
    }

private:
    PoseStamped stampedPose(const Waypoint& waypoint)
    {
        PoseStamped result;
        result.header.frame_id = "odom";
        result.header.stamp = now();
        result.pose.position.x = waypoint.x;
        result.pose.position.y = waypoint.y;
        result.pose.orientation.z = std::sin(waypoint.theta / 2);
        result.pose.orientation.w = std::cos(waypoint.theta / 2);
        return result;
    }

    void update()
    {
        if (!have_pose_) return;
        manager_.update();
        if (manager_.isReturning() && !return_announced_) {
            RCLCPP_INFO(get_logger(), "Destination reached. Retracing the route home.");
            return_announced_ = true;
        }
        const auto state = manager_.getState();
        const auto& point = manager_.getTargetWaypoint();
        target_->publish(stampedPose(point));
        const auto command = planner_.computeCommand(pose_, point, state, 0.05);
        Twist msg;
        msg.linear.x = command.linear_velocity;
        msg.angular.z = command.angular_velocity;
        commands_->publish(msg);
        if (last_state_ != stateName(state)) {
            std_msgs::msg::String value;
            value.data = stateName(state);
            last_state_ = value.data;
            state_->publish(value);
            RCLCPP_INFO(get_logger(), "%s", value.data.c_str());
        }
    }

    NavigationManager manager_;
    MotionPlanner planner_;
    Pose pose_;
    Path driven_;
    bool have_pose_ = false;
    bool return_announced_ = false;
    std::string last_state_;
    rclcpp::Publisher<Path>::SharedPtr reference_, trail_;
    rclcpp::Publisher<PoseStamped>::SharedPtr target_;
    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr state_;
    rclcpp::Publisher<Twist>::SharedPtr commands_;
    rclcpp::Subscription<Odometry>::SharedPtr subscription_;
    rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char* argv[])
{
    rclcpp::init(argc, argv);
    int result = 0;
    try {
        rclcpp::spin(std::make_shared<NavigationNode>());
    } catch (const std::exception& e) {
        RCLCPP_ERROR(rclcpp::get_logger("laundrybot_navigation"), "%s", e.what());
        result = 1;
    }
    rclcpp::shutdown();
    return result;
}
