#!/usr/bin/env python3
"""
cloud_merger_node.py  — v2 (Ground + LiveScan architecture)

WHY THIS APPROACH:
  The previous radius-based approach discarded accumulated RTAB-Map terrain
  within 10m and replaced it with a single live LiDAR frame. A single LiDAR
  frame is too sparse for ugv_nav4d's traversability generator, which needs
  dense accumulated data per cell to compute slopes and classify patches.

NEW APPROACH:
  1. Subscribe to /rtabmap/cloud_ground  (ONLY ground points)
       - RTAB-Map classifies terrain → ground/obstacle.
       - Dynamic obstacles (people) are classified as obstacles, NOT ground.
       - So ghost obstacles NEVER appear in cloud_ground → no radius filter needed.
       - Full dense accumulated terrain → traversability generation works.
  2. Subscribe to /scan/points  (live LiDAR, single frame)
       - Adds current-state obstacle detection (people, boxes, etc.)
       - When person moves away, live scan shows empty space.
  3. Merge: all_ground_points + live_scan_points → /ugv_merged_cloud

Topic flow:
  /rtabmap/cloud_ground  (static terrain, ghost-free) ─┐
                                                        ├→ /ugv_merged_cloud → ugv_nav4d
  /scan/points           (live LiDAR)                 ─┘
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

import numpy as np
import sensor_msgs_py.point_cloud2 as pc2
from sensor_msgs.msg import PointCloud2, PointField
from geometry_msgs.msg import TransformStamped
from tf2_ros import Buffer, TransformListener
import tf2_ros


class CloudMergerNode(Node):
    def __init__(self):
        super().__init__('cloud_merger_node')

        # ── Parameters ─────────────────────────────────────────────────────────
        self.declare_parameter('ground_topic',    '/rtabmap/cloud_ground')
        self.declare_parameter('live_scan_topic', '/scan/points')
        self.declare_parameter('output_topic',    '/ugv_merged_cloud')
        self.declare_parameter('robot_frame',     'base_link')
        self.declare_parameter('output_frame',    'map')
        self.declare_parameter('publish_rate_hz', 2.0)

        self.ground_topic  = self.get_parameter('ground_topic').value
        self.live_topic    = self.get_parameter('live_scan_topic').value
        self.output_topic  = self.get_parameter('output_topic').value
        self.robot_frame   = self.get_parameter('robot_frame').value
        self.output_frame  = self.get_parameter('output_frame').value
        rate_hz            = self.get_parameter('publish_rate_hz').value

        # ── TF ─────────────────────────────────────────────────────────────────
        self.tf_buffer   = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # ── Storage ────────────────────────────────────────────────────────────
        self.ground_cloud_xyz  = None   # np.ndarray (N, 3) — static terrain
        self.live_cloud_xyz    = None   # np.ndarray (M, 3) — live LiDAR
        self.live_cloud_frame  = None   # frame of live scan

        # ── QoS ────────────────────────────────────────────────────────────────
        volatile_qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE
        )
        sensor_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )

        # ── Subscribers ────────────────────────────────────────────────────────
        self.create_subscription(
            PointCloud2, self.ground_topic,
            self.ground_cloud_callback, volatile_qos
        )
        self.create_subscription(
            PointCloud2, self.live_topic,
            self.live_scan_callback, sensor_qos
        )

        # ── Publisher ──────────────────────────────────────────────────────────
        self.merged_pub = self.create_publisher(PointCloud2, self.output_topic, 10)

        # ── Timer ──────────────────────────────────────────────────────────────
        self.create_timer(1.0 / rate_hz, self.publish_merged)

        self.get_logger().info(
            f'CloudMerger v2 ready.\n'
            f'  Ground topic : {self.ground_topic}\n'
            f'  Live topic   : {self.live_topic}\n'
            f'  Output topic : {self.output_topic}'
        )

    # ────────────────────────────────────────────────────────────────────────────
    def ground_cloud_callback(self, msg: PointCloud2):
        pts = self._pc2_to_numpy(msg)
        if pts is not None and len(pts) > 0:
            pts = self._filter_nan(pts)
            if len(pts) > 0:
                self.ground_cloud_xyz = pts
                self.get_logger().info(
                    f'Ground cloud updated: {len(pts)} pts (frame: {msg.header.frame_id})',
                    throttle_duration_sec=5.0
                )

    def live_scan_callback(self, msg: PointCloud2):
        pts = self._pc2_to_numpy(msg)
        if pts is not None and len(pts) > 0:
            pts = self._filter_nan(pts)
            if len(pts) > 0:
                self.live_cloud_xyz   = pts
                self.live_cloud_frame = msg.header.frame_id

    # ────────────────────────────────────────────────────────────────────────────
    def publish_merged(self):
        if self.ground_cloud_xyz is None:
            self.get_logger().info(
                f'Waiting for {self.ground_topic}...', throttle_duration_sec=5.0
            )
            return
        if self.live_cloud_xyz is None:
            self.get_logger().info(
                f'Waiting for {self.live_topic}...', throttle_duration_sec=5.0
            )
            return

        # ── Ground cloud is already in output_frame (map) from RTAB-Map ────────
        ground = self.ground_cloud_xyz

        # ── Transform live scan to output_frame ─────────────────────────────────
        live_map = self._transform_points(self.live_cloud_xyz, self.live_cloud_frame)
        if live_map is not None:
            live_map = self._filter_nan(live_map)

        # ── Merge ───────────────────────────────────────────────────────────────
        if live_map is not None and len(live_map) > 0:
            merged = np.vstack([ground, live_map])
        else:
            merged = ground

        # Final safety NaN check
        merged = self._filter_nan(merged)
        if len(merged) == 0:
            self.get_logger().warn('Merged cloud is empty after NaN filter!')
            return

        out_msg = self._numpy_to_pc2(merged, self.output_frame)
        self.merged_pub.publish(out_msg)
        self.get_logger().debug(
            f'Published: {len(ground)} ground + '
            f'{len(live_map) if live_map is not None else 0} live = {len(merged)} total'
        )

    # ────────────────────────────────────────────────────────────────────────────
    def _transform_points(self, pts: np.ndarray, source_frame: str):
        if source_frame == self.output_frame:
            return pts  # Already in the right frame, no transform needed

        try:
            t: TransformStamped = self.tf_buffer.lookup_transform(
                self.output_frame, source_frame, rclpy.time.Time()
            )
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException,
                tf2_ros.ExtrapolationException) as e:
            self.get_logger().warn(f'TF lookup failed: {e}', throttle_duration_sec=2.0)
            return None

        tx = t.transform.translation.x
        ty = t.transform.translation.y
        tz = t.transform.translation.z
        qx = t.transform.rotation.x
        qy = t.transform.rotation.y
        qz = t.transform.rotation.z
        qw = t.transform.rotation.w

        R = np.array([
            [1 - 2*(qy**2 + qz**2), 2*(qx*qy - qz*qw), 2*(qx*qz + qy*qw)],
            [2*(qx*qy + qz*qw),     1 - 2*(qx**2 + qz**2), 2*(qy*qz - qx*qw)],
            [2*(qx*qz - qy*qw),     2*(qy*qz + qx*qw), 1 - 2*(qx**2 + qy**2)]
        ], dtype=np.float64)

        transformed = (R @ pts.T).T + np.array([tx, ty, tz])
        return transformed.astype(np.float32)

    @staticmethod
    def _filter_nan(pts: np.ndarray) -> np.ndarray:
        if pts is None or len(pts) == 0:
            return np.empty((0, 3), dtype=np.float32)
        valid = ~np.isnan(pts).any(axis=1) & ~np.isinf(pts).any(axis=1)
        return pts[valid]

    @staticmethod
    def _pc2_to_numpy(msg: PointCloud2):
        try:
            cloud = pc2.read_points(msg, field_names=('x', 'y', 'z'), skip_nans=True)

            # ROS 2 Jazzy: structured numpy array
            if isinstance(cloud, np.ndarray) and cloud.dtype.names:
                if len(cloud) == 0:
                    return None
                pts = np.column_stack([
                    cloud['x'].astype(np.float32),
                    cloud['y'].astype(np.float32),
                    cloud['z'].astype(np.float32)
                ])
                return pts

            # Older ROS 2: generator of tuples
            pts_list = list(cloud)
            if not pts_list:
                return None
            return np.array([[p[0], p[1], p[2]] for p in pts_list], dtype=np.float32)

        except Exception:
            import traceback
            traceback.print_exc()
            return None

    @staticmethod
    def _numpy_to_pc2(pts: np.ndarray, frame_id: str) -> PointCloud2:
        msg = PointCloud2()
        msg.header.frame_id = frame_id
        msg.height = 1
        msg.width  = len(pts)
        msg.is_dense     = True
        msg.is_bigendian = False
        msg.point_step   = 12
        msg.row_step     = 12 * len(pts)
        msg.fields = [
            PointField(name='x', offset=0,  datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4,  datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8,  datatype=PointField.FLOAT32, count=1),
        ]
        msg.data = pts.astype(np.float32).tobytes()
        return msg


def main(args=None):
    rclpy.init(args=args)
    node = CloudMergerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
