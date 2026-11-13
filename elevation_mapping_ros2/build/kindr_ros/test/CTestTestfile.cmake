# CMake generated Testfile for 
# Source directory: /home/arz-1028/elevation_map/elevation_mapping_ros2/kindr_ros/kindr_ros/test
# Build directory: /home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(kindr_ros-test "/usr/bin/python3" "-u" "/opt/ros/jazzy/share/ament_cmake_test/cmake/run_test.py" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test_results/kindr_ros/kindr_ros-test.gtest.xml" "--package-name" "kindr_ros" "--output-file" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/ament_cmake_gtest/kindr_ros-test.txt" "--command" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test/kindr_ros-test" "--gtest_output=xml:/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test_results/kindr_ros/kindr_ros-test.gtest.xml")
set_tests_properties(kindr_ros-test PROPERTIES  LABELS "gtest" REQUIRED_FILES "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test/kindr_ros-test" TIMEOUT "60" WORKING_DIRECTORY "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr_ros/test" _BACKTRACE_TRIPLES "/opt/ros/jazzy/share/ament_cmake_test/cmake/ament_add_test.cmake;125;add_test;/opt/ros/jazzy/share/ament_cmake_gtest/cmake/ament_add_gtest_test.cmake;95;ament_add_test;/opt/ros/jazzy/share/ament_cmake_gtest/cmake/ament_add_gtest.cmake;93;ament_add_gtest_test;/home/arz-1028/elevation_map/elevation_mapping_ros2/kindr_ros/kindr_ros/test/CMakeLists.txt;1;ament_add_gtest;/home/arz-1028/elevation_map/elevation_mapping_ros2/kindr_ros/kindr_ros/test/CMakeLists.txt;0;")
subdirs("../gtest")
