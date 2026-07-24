from rclpy.node import Node
from std_msgs.msg import Float32, Float64
from sensor_msgs.msg import Imu, Image
from cv_bridge import CvBridge
import cv2


class TopicMonitorNode(Node):
    def __init__(self, buffer, camera_buf=None,
                 yaw_topic='/robotis/open_cr/yaw',
                 imu_topic='/robotis/open_cr/imu',
                 camera_topic='/usb_cam_node/image_raw'):
        super().__init__('topic_monitor_gui')
        self.buffer = buffer
        self.yaw_sub = None
        self.yaw_type = None
        self._yaw_f32_ok = False
        self._yaw_topic = yaw_topic
        self._camera_topic = camera_topic

        self.imu_sub = self.create_subscription(
            Imu, imu_topic, self._imu_cb, 10)
        self._start_yaw_detection()

        if camera_buf is not None:
            self.camera_buf = camera_buf
            self._bridge = CvBridge()
            self.cam_sub = self.create_subscription(
                Image, camera_topic, self._cam_cb, 1)
        else:
            self.camera_buf = None

    def _start_yaw_detection(self):
        self.get_logger().info('Auto-detecting yaw type (Float32)...')
        self.yaw_type = 'Float32'
        self.yaw_sub = self.create_subscription(
            Float32, self._yaw_topic, self._yaw_cb_32, 10)
        self._detect_timer = self.create_timer(2.0, self._check_yaw_type)

    def _yaw_cb_32(self, msg):
        self._yaw_f32_ok = True
        self.buffer.update_yaw(msg.data, 'Float32')

    def _yaw_cb_64(self, msg):
        self.buffer.update_yaw(msg.data, 'Float64')

    def _check_yaw_type(self):
        self._detect_timer.cancel()
        if not self._yaw_f32_ok:
            self.get_logger().info('Float32 no data, trying Float64...')
            self.yaw_type = 'Float64'
            self.destroy_subscription(self.yaw_sub)
            self.yaw_sub = self.create_subscription(
                Float64, self._yaw_topic, self._yaw_cb_64, 10)

    def switch_yaw_type(self, new_type):
        if new_type == self.yaw_type:
            return
        self.get_logger().info(f'Manual switch yaw type: {new_type}')
        self.yaw_type = new_type
        self.buffer.clear_yaw()
        self.destroy_subscription(self.yaw_sub)
        if new_type == 'Float32':
            self.yaw_sub = self.create_subscription(
                Float32, self._yaw_topic, self._yaw_cb_32, 10)
        else:
            self.yaw_sub = self.create_subscription(
                Float64, self._yaw_topic, self._yaw_cb_64, 10)

    def _imu_cb(self, msg):
        self.buffer.update_imu(msg)

    def _cam_cb(self, msg):
        if self.camera_buf is not None:
            try:
                frame = self._bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
                _, jpeg_bytes = cv2.imencode('.jpg', frame)
                self.camera_buf.update(jpeg_bytes.tobytes(), msg.header.stamp)
            except Exception as e:
                self.get_logger().error(f'Camera convert error: {e}')
