# CMake generated Testfile for 
# Source directory: /home/arz-1028/elevation_map/elevation_mapping_ros2/kindr/test
# Build directory: /home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(test_kindr "/usr/bin/python3" "-u" "/opt/ros/jazzy/share/ament_cmake_test/cmake/run_test.py" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test_results/kindr/test_kindr.gtest.xml" "--package-name" "kindr" "--output-file" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/ament_cmake_gtest/test_kindr.txt" "--command" "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test/test_kindr" "--gtest_output=xml:/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test_results/kindr/test_kindr.gtest.xml")
set_tests_properties(test_kindr PROPERTIES  LABELS "gtest" REQUIRED_FILES "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test/test_kindr" TIMEOUT "60" WORKING_DIRECTORY "/home/arz-1028/elevation_map/elevation_mapping_ros2/build/kindr/test" _BACKTRACE_TRIPLES "/opt/ros/jazzy/share/ament_cmake_test/cmake/ament_add_test.cmake;125;add_test;/opt/ros/jazzy/share/ament_cmake_gtest/cmake/ament_add_gtest_test.cmake;95;ament_add_test;/opt/ros/jazzy/share/ament_cmake_gtest/cmake/ament_add_gtest.cmake;93;ament_add_gtest_test;/home/arz-1028/elevation_map/elevation_mapping_ros2/kindr/test/CMakeLists.txt;170;ament_add_gtest;/home/arz-1028/elevation_map/elevation_mapping_ros2/kindr/test/CMakeLists.txt;0;")
subdirs("../gtest")
