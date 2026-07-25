import sys

import rclpy
from PyQt5.QtWidgets import QApplication

from .buffers import DataBuffer, CameraBuffer
from .ros_node import TopicMonitorNode
from .main_window import MainWindow
from .theme import setup_dark_palette


def main(args=None):
    rclpy.init(args=sys.argv if args is None else args)
    buf = DataBuffer()
    camera_buf = CameraBuffer()
    node = TopicMonitorNode(buf, camera_buf)

    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    setup_dark_palette(app)

    w = MainWindow(node, buf, camera_buf)
    w.show()

    exit_code = app.exec()
    if rclpy.ok():
        rclpy.shutdown()
    sys.exit(exit_code)
