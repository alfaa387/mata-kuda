import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String

from .yaw_filter import YawFilter


class YawFilterNode(Node):
    def __init__(self):
        super().__init__('yaw_filter_node')
        self.filter = YawFilter(threshold_deg=5.0)
        self.state = None

        self.create_subscription(Float32, '/robotis/open_cr/yaw', self._yaw_cb, 10)
        self.create_subscription(String, '/communication/robot_state', self._state_cb, 10)
        self.pub = self.create_publisher(Float32, '/mata_kuda/yaw_corrected', 10)
        self.get_logger().info('yaw_filter_node siap — publish ke /mata_kuda/yaw_corrected')

    def _yaw_cb(self, msg):
        h = self.filter.update(msg.data, self.state)
        self.pub.publish(Float32(data=h))

    def _state_cb(self, msg):
        self.state = msg.data.strip()


def main(args=None):
    rclpy.init(args=args)
    node = YawFilterNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
