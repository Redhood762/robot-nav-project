cmake_minimum_required(VERSION 3.8)
project(laundrybot_navigation)

find_package(ament_cmake REQUIRED)
find_package(ament_index_cpp REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(pid_controller REQUIRED)
find_package(nlohmann_json REQUIRED)

add_library(laundrybot_navigation_lib STATIC
  src/route.cpp src/route_json_loader.cpp src/navigation_manager.cpp src/motion_planner.cpp)
target_compile_features(laundrybot_navigation_lib PUBLIC cxx_std_17)
target_include_directories(laundrybot_navigation_lib PUBLIC include)
target_link_libraries(laundrybot_navigation_lib nlohmann_json::nlohmann_json pid_controller::pid_controller_lib)

add_executable(navigation_node src/navigation_node.cpp)
target_link_libraries(navigation_node laundrybot_navigation_lib)
ament_target_dependencies(navigation_node ament_index_cpp rclcpp geometry_msgs nav_msgs std_msgs)

foreach(program test_navigation test_route test_motion_planner test_route_json)
  add_executable(${program} src/${program}.cpp)
  target_link_libraries(${program} laundrybot_navigation_lib)
endforeach()

install(TARGETS navigation_node test_navigation test_route test_motion_planner test_route_json
  DESTINATION lib/${PROJECT_NAME})
install(FILES ../../test_route.json DESTINATION share/${PROJECT_NAME}/routes)
install(DIRECTORY include/ DESTINATION include)
ament_package()
