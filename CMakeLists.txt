cmake_minimum_required(VERSION 3.8)
project(final_year_pkg)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

# Install directories (launch, config, urdf, map, worlds)
install(
  DIRECTORY launch config urdf map worlds
  DESTINATION share/${PROJECT_NAME}
)

# Install Python nodes
install(PROGRAMS
  src/arduino_bridge_node.py
  src/visual_odometry_node.py
  src/object_detection_node.py
  src/lane_detection_node.py
  src/lane_follower_node.py
  src/sensor_fusion_node.py
  src/obstacle_manager_node.py
  src/scan_filter_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
