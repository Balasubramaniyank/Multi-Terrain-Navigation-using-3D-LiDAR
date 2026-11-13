// grid_map_to_costmap_node.cpp
#include <rclcpp/rclcpp.hpp>
#include <grid_map_ros/grid_map_ros.hpp>
#include <grid_map_costmap_2d/grid_map_costmap_2d.hpp>
#include <grid_map_msgs/msg/grid_map.hpp>
#include <nav_msgs/msg/occupancy_grid.hpp>
#include <nav2_costmap_2d/costmap_2d.hpp>

class GridMapToCostmapNode : public rclcpp::Node
{
public:
  GridMapToCostmapNode() : Node("grid_map_to_costmap_node")
  {
    layer_name_ = declare_parameter<std::string>("layer", "traversability");
    robot_radius_ = declare_parameter<double>("robot_radius", 0.90);
    max_stale_time_ = declare_parameter<double>("max_stale_time", 3.0);

    sub_ = create_subscription<grid_map_msgs::msg::GridMap>(
      "output_trav", rclcpp::QoS(1),
      std::bind(&GridMapToCostmapNode::callback, this, std::placeholders::_1));
    rclcpp::QoS map_qos(rclcpp::KeepLast(1));
    map_qos.transient_local();
    map_qos.reliable();

    pub_ = create_publisher<nav_msgs::msg::OccupancyGrid>("costmap_from_gridmap", map_qos);

    RCLCPP_INFO(get_logger(), "GridMapToCostmap: robot exclusion zone = %.2f m, stale timeout = %.1f s",
                robot_radius_, max_stale_time_);
  }

private:
  void callback(const grid_map_msgs::msg::GridMap::SharedPtr msg)
  {
    grid_map::GridMap gridMap;
    if (!grid_map::GridMapRosConverter::fromMessage(*msg, gridMap)) {
      RCLCPP_WARN(get_logger(), "Failed to convert incoming GridMap message");
      return;
    }
    if (!gridMap.exists(layer_name_)) {
      RCLCPP_WARN(get_logger(), "Layer '%s' not found in grid map", layer_name_.c_str());
      return;
    }

    // Step 1: Clear the robot footprint area (inside LiDAR blind zone)
    clearRobotFootprint(gridMap, layer_name_);

    // Step 2: Clear stale obstacle cells (ghost trail cleanup)
    if (gridMap.exists("time")) {
      clearStaleObstacles(gridMap, layer_name_);
    }

    // Step 3: Convert traversability to cost
    gridMap.add("cost_layer", gridMap.get(layer_name_).unaryExpr(
    [](float v) -> float {
      if (std::isnan(v)) return 0.0f;   // NaN = unobserved = assume FREE (not obstacle!)
      float clamped = std::min(std::max(v, 0.0f), 1.0f);
      return (1.0f - clamped) * 100.0f;
         }));

    nav2_costmap_2d::Costmap2D costmap;
    grid_map::Costmap2DConverter<grid_map::GridMap> converter;

    // Resize costmap to match the incoming grid map geometry
    converter.initializeFromGridMap(gridMap, costmap);

    // Fill costmap cells from the traversability layer
    if (!converter.setCostmap2DFromGridMap(gridMap, "cost_layer", costmap)) {
      RCLCPP_WARN(get_logger(), "Conversion failed: %s", converter.errorMessage().c_str());
      return;
    }

    publishAsOccupancyGrid(costmap, gridMap.getFrameId());
  }

  void clearRobotFootprint(grid_map::GridMap & gridMap, const std::string & layer)
  {
    // The grid map center = robot position (because of track_point_frame_id: base_link).
    grid_map::Position center = gridMap.getPosition();
    double radius_sq = robot_radius_ * robot_radius_;

    auto & data = gridMap.get(layer);

    for (grid_map::GridMapIterator it(gridMap); !it.isPastEnd(); ++it) {
      grid_map::Position cellPos;
      gridMap.getPosition(*it, cellPos);
      double dx = cellPos.x() - center.x();
      double dy = cellPos.y() - center.y();
      if (dx * dx + dy * dy <= radius_sq) {
        // Set traversability to 1.0 (perfectly safe) inside robot footprint
        data((*it)(0), (*it)(1)) = 1.0f;
      }
    }
  }

  void clearStaleObstacles(grid_map::GridMap & gridMap, const std::string & layer)
  {
    // Find the latest time in the map (the most recently updated cell).
    const auto & timeData = gridMap.get("time");
    auto & travData = gridMap.get(layer);
    float maxTime = -std::numeric_limits<float>::infinity();

    for (grid_map::GridMapIterator it(gridMap); !it.isPastEnd(); ++it) {
      float t = timeData((*it)(0), (*it)(1));
      if (std::isfinite(t) && t > maxTime) {
        maxTime = t;
      }
    }

    if (!std::isfinite(maxTime)) {
      return;  // No valid time data yet
    }

    // Clear any OBSTACLE cell whose time is older than max_stale_time_ seconds.
    // This removes ghost trails from dynamic obstacles that have moved away.
    // Ground/terrain cells (traversability ~1.0) are NOT affected because they pass the threshold check.
    int cleared = 0;
    const float obstacle_threshold = 0.88f;  // Match the noise_gate threshold in traversability_filters.yaml
    for (grid_map::GridMapIterator it(gridMap); !it.isPastEnd(); ++it) {
      float trav = travData((*it)(0), (*it)(1));
      float t = timeData((*it)(0), (*it)(1));

      // Only clear cells that are:
      // 1. Marked as obstacles (traversability < threshold)
      // 2. AND have a stale timestamp (not recently updated by LiDAR)
      if (std::isfinite(trav) && trav < obstacle_threshold &&
          std::isfinite(t) && (maxTime - t) > max_stale_time_) {
        travData((*it)(0), (*it)(1)) = 1.0f;  // Force to FREE
        cleared++;
      }
    }

    if (cleared > 0) {
      RCLCPP_DEBUG(get_logger(), "Cleared %d stale obstacle cells (ghost cleanup)", cleared);
    }
  }

  void publishAsOccupancyGrid(const nav2_costmap_2d::Costmap2D & costmap, const std::string & frame_id)
  {
    nav_msgs::msg::OccupancyGrid grid;
    grid.header.stamp = now();
    grid.header.frame_id = frame_id;
    grid.info.resolution = costmap.getResolution();
    grid.info.width = costmap.getSizeInCellsX();
    grid.info.height = costmap.getSizeInCellsY();
    grid.info.origin.position.x = costmap.getOriginX();
    grid.info.origin.position.y = costmap.getOriginY();
    grid.info.origin.orientation.w = 1.0;

    grid.data.resize(grid.info.width * grid.info.height);
    const unsigned char * charMap = costmap.getCharMap();
    for (size_t i = 0; i < grid.data.size(); ++i) {
      unsigned char cost = charMap[i];
      // Map costmap 0-254 scale to occupancy 0-100 scale (simple linear mapping)
      if (cost == nav2_costmap_2d::NO_INFORMATION) {
        grid.data[i] = -1;
      } else {
        grid.data[i] = static_cast<int8_t>(
          std::round(static_cast<double>(cost) / 254.0 * 100.0));
      }
    }
    pub_->publish(grid);
  }

  double robot_radius_;
  double max_stale_time_;
  std::string layer_name_;
  rclcpp::Subscription<grid_map_msgs::msg::GridMap>::SharedPtr sub_;
  rclcpp::Publisher<nav_msgs::msg::OccupancyGrid>::SharedPtr pub_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<GridMapToCostmapNode>());
  rclcpp::shutdown();
  return 0;
}