#include "TravMapDisplay.hpp"
#include <rviz_rendering/objects/shape.hpp>
#include <rviz_common/properties/bool_property.hpp>
#include <rviz_common/properties/color_property.hpp>
#include <rviz_common/properties/float_property.hpp>
#include <rviz_common/properties/int_property.hpp>
#include <rviz_common/logging.hpp>
#include <geometry_msgs/msg/point.hpp>
#include <OgreSceneManager.h>
#include <cmath>

namespace ugv_nav4d_ros2 {

namespace ugv_nav4d_ros2_trav_map_plugin {

TravMapDisplay::TravMapDisplay()
{
  // Constructor implementation
}

TravMapDisplay::~TravMapDisplay()
{
  // Destructor implementation
}

void TravMapDisplay::onInitialize()
{
  MFDClass::onInitialize();
}

void TravMapDisplay::reset()
{
  MFDClass::reset();
  for (auto& object : manual_objects_) {
      scene_manager_->destroyManualObject(object);
  }
  manual_objects_.clear();

}

void TravMapDisplay::onDisable(){
  MFDClass::onDisable();
  for (auto& object : manual_objects_) {
      scene_manager_->destroyManualObject(object);
  }
  manual_objects_.clear();  
}

void TravMapDisplay::processMessage(ugv_nav4d_ros2::msg::TravMap::ConstSharedPtr msg)
{
  // Clear any previous visuals
  for (auto& object : manual_objects_) {
      if (object->getParentNode()) {
          object->getParentSceneNode()->detachObject(object);
      }
      scene_manager_->destroyManualObject(object);
  }
  manual_objects_.clear();

  if (msg->patches.empty()) {
      return;
  }

  // Create a single manual object for all patches to avoid massive performance drops
  auto map_object = scene_manager_->createManualObject();
  manual_objects_.push_back(map_object);
  
  // Estimate vertex count to avoid reallocations (4 vertices per patch)
  map_object->estimateVertexCount(msg->patches.size() * 4);
  map_object->estimateIndexCount(msg->patches.size() * 6);
  
  map_object->begin("BaseWhiteNoLighting", Ogre::RenderOperation::OT_TRIANGLE_LIST);

  int vertex_count = 0;
  int skipped_patches = 0;
  for (const auto& patch : msg->patches) {
    // Convert the plane parameters to a visual representation
    Ogre::Vector3 position(patch.position.x, patch.position.y, patch.position.z);

    // Guard: skip patches with NaN or Inf positions
    if (std::isnan(position.x) || std::isnan(position.y) || std::isnan(position.z) ||
        std::isinf(position.x) || std::isinf(position.y) || std::isinf(position.z)) {
      skipped_patches++;
      continue;
    }

    // Compute the normal vector of the plane (a, b, c)
    Ogre::Vector3 normal(patch.a, patch.b, patch.c);

    // Guard: skip patches with NaN normals
    if (std::isnan(normal.x) || std::isnan(normal.y) || std::isnan(normal.z)) {
      skipped_patches++;
      continue;
    }

    // Guard: if normal length is near-zero, fall back to default up vector
    // This prevents normalise() from producing NaN which cascades into
    // getRotationTo() returning NaN quaternion -> NaN vertices -> Ogre AABB crash
    Ogre::Real normal_length = normal.length();
    if (normal_length < 1e-6f) {
      normal = Ogre::Vector3(0, 0, 1);
    } else {
      normal /= normal_length;
    }

    // Compute the orientation from the normal
    Ogre::Vector3 default_normal(0, 0, 1);
    Ogre::Quaternion orientation = default_normal.getRotationTo(normal);

    // Guard: check for NaN quaternion (can happen with anti-parallel vectors)
    if (std::isnan(orientation.w) || std::isnan(orientation.x) ||
        std::isnan(orientation.y) || std::isnan(orientation.z)) {
      // Anti-parallel case: rotate 180° around X axis
      orientation = Ogre::Quaternion(Ogre::Degree(180), Ogre::Vector3::UNIT_X);
    }

    // Set the color of the plane
    Ogre::ColourValue color(patch.color.r, patch.color.g, patch.color.b, patch.color.a);

    // Define the vertices of the plane based on the patch parameters
    float size = msg->resolution / 2.0f;

    Ogre::Vector3 corners[4] = {
      position + orientation * Ogre::Vector3(-size, -size, 0),
      position + orientation * Ogre::Vector3(size, -size, 0),
      position + orientation * Ogre::Vector3(size, size, 0),
      position + orientation * Ogre::Vector3(-size, size, 0)
    };

    // Final guard: verify computed corners are valid
    bool corners_valid = true;
    for (int i = 0; i < 4; i++) {
      if (std::isnan(corners[i].x) || std::isnan(corners[i].y) || std::isnan(corners[i].z) ||
          std::isinf(corners[i].x) || std::isinf(corners[i].y) || std::isinf(corners[i].z)) {
        corners_valid = false;
        break;
      }
    }
    if (!corners_valid) {
      skipped_patches++;
      continue;
    }

    map_object->position(corners[0]);
    map_object->colour(color);
    map_object->position(corners[1]);
    map_object->colour(color);
    map_object->position(corners[2]);
    map_object->colour(color);
    map_object->position(corners[3]);
    map_object->colour(color);

    map_object->index(vertex_count + 0);
    map_object->index(vertex_count + 1);
    map_object->index(vertex_count + 2);
    map_object->index(vertex_count + 2);
    map_object->index(vertex_count + 3);
    map_object->index(vertex_count + 0);

    vertex_count += 4;
  }

  // If all patches were skipped, we still need at least one vertex for end() to work,
  // or we can just discard the object
  if (vertex_count == 0) {
    map_object->end();
    scene_manager_->destroyManualObject(map_object);
    manual_objects_.clear();
    RVIZ_COMMON_LOG_WARNING_STREAM(
      "TravMapDisplay: All " << skipped_patches << " patches had invalid data (NaN/Inf). Nothing to display.");
    return;
  }

  if (skipped_patches > 0) {
    RVIZ_COMMON_LOG_WARNING_STREAM(
      "TravMapDisplay: Skipped " << skipped_patches << " patches with invalid data (NaN/Inf/zero-normal).");
  }

  map_object->end();
  scene_node_->attachObject(map_object);
}

} // namespace ugv_nav4d_ros2_trav_map_plugin
} // namespace ugv_nav4d_ros2

#include <pluginlib/class_list_macros.hpp>
PLUGINLIB_EXPORT_CLASS(ugv_nav4d_ros2::ugv_nav4d_ros2_trav_map_plugin::TravMapDisplay, rviz_common::Display)
