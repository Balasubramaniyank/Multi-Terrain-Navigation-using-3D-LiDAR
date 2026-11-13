# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target kindr_msgs::kindr_msgs
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${kindr_msgs_TARGETS}.
if(kindr_msgs_TARGETS AND NOT TARGET kindr_msgs::kindr_msgs)
  add_library(kindr_msgs::kindr_msgs INTERFACE IMPORTED)
  set_target_properties(kindr_msgs::kindr_msgs PROPERTIES
    INTERFACE_LINK_LIBRARIES "${kindr_msgs_TARGETS}")
endif()
