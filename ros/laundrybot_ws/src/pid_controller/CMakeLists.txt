cmake_minimum_required(VERSION 3.8)
project(pid_controller)
find_package(ament_cmake REQUIRED)

add_library(pid_controller_lib STATIC src/pid.cpp)
target_compile_features(pid_controller_lib PUBLIC cxx_std_17)
target_include_directories(pid_controller_lib PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
add_executable(test_pid src/test_pid.cpp)
target_link_libraries(test_pid pid_controller_lib)
install(TARGETS pid_controller_lib EXPORT export_pid_controller ARCHIVE DESTINATION lib)
install(TARGETS test_pid DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)
ament_export_targets(export_pid_controller HAS_LIBRARY_TARGET)
ament_package()
