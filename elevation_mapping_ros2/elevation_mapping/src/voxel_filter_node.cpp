#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/point_cloud2.hpp>

// PCL includes
#include <pcl_conversions/pcl_conversions.h>
#include <pcl/point_cloud.h>
#include <pcl/filters/voxel_grid.h>

class PointCloudVoxelFilter : public rclcpp::Node
{
public:
  PointCloudVoxelFilter() : Node("voxel_filter_node")
  {
    // Declare the leaf size parameter (default to 0.03 meters / 3 cm)
    // This is the size of the "box" used to average the points together.
    this->declare_parameter<double>("leaf_size", 0.03);

    // Setup Subscriber and Publisher
    sub_ = this->create_subscription<sensor_msgs::msg::PointCloud2>(
      "d455/points", rclcpp::SensorDataQoS(), 
      std::bind(&PointCloudVoxelFilter::cloudCallback, this, std::placeholders::_1));

    pub_ = this->create_publisher<sensor_msgs::msg::PointCloud2>(
      "d455/points_filtered", rclcpp::SensorDataQoS());

    RCLCPP_INFO(this->get_logger(), "Voxel Grid Filter Node started.");
    RCLCPP_INFO(this->get_logger(), "Listening on: d455/points -> Publishing on: d455/points_filtered");
  }

private:
  void cloudCallback(const sensor_msgs::msg::PointCloud2::SharedPtr msg)
  {
    // 1. Get the current leaf size from parameters
    double leaf_size;
    this->get_parameter("leaf_size", leaf_size);

    // 2. Convert ROS PointCloud2 to PCL PointCloud2
    pcl::PCLPointCloud2::Ptr cloud_pcl(new pcl::PCLPointCloud2());
    pcl_conversions::toPCL(*msg, *cloud_pcl);

    // 3. Apply the Voxel Grid Filter
    pcl::PCLPointCloud2::Ptr cloud_filtered(new pcl::PCLPointCloud2());
    pcl::VoxelGrid<pcl::PCLPointCloud2> voxel_filter;
    voxel_filter.setInputCloud(cloud_pcl);
    voxel_filter.setLeafSize(leaf_size, leaf_size, leaf_size);
    voxel_filter.filter(*cloud_filtered);

    // 4. Convert PCL PointCloud2 back to ROS PointCloud2
    sensor_msgs::msg::PointCloud2 output_msg;
    pcl_conversions::fromPCL(*cloud_filtered, output_msg);

    // 5. Ensure the header (timestamp and frame_id) matches the original message perfectly
    output_msg.header = msg->header;

    // 6. Publish the filtered cloud
    pub_->publish(output_msg);
  }

  rclcpp::Subscription<sensor_msgs::msg::PointCloud2>::SharedPtr sub_;
  rclcpp::Publisher<sensor_msgs::msg::PointCloud2>::SharedPtr pub_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<PointCloudVoxelFilter>());
  rclcpp::shutdown();
  return 0;
}