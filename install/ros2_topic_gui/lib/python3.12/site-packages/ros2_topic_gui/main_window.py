import rclpy
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSplitter, QStatusBar, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer

from .theme import DARK_STYLESHEET
from .panels import YawPanel, ImuPanel, CameraPanel, BatteryPanel, RobotStatePanel, BallInfoPanel
from .field_view import FieldView


class MainWindow(QMainWindow):
    def __init__(self, node, buffer, camera_buf=None):
        super().__init__()
        self.node = node
        self.buffer = buffer
        self.camera_buf = camera_buf
        self.paused = False

        self.setWindowTitle('mata_kuda — AROC Localization Dashboard')
        self.setMinimumSize(1400, 800)
        self.setStyleSheet(DARK_STYLESHEET)

        central = QWidget()
        self.setCentralWidget(central)
        ml = QVBoxLayout(central)
        ml.setContentsMargins(10, 10, 10, 10)

        tb = QHBoxLayout()
        lbl = QLabel('mata_kuda — AROC Localization Dashboard')
        lbl.setStyleSheet('font-size: 15px; font-weight: bold; color: #00ccff;')
        tb.addWidget(lbl)
        tb.addStretch()

        self.pause_btn = QPushButton('Pause')
        self.pause_btn.clicked.connect(self.toggle_pause)
        tb.addWidget(self.pause_btn)

        clr = QPushButton('Clear')
        clr.clicked.connect(self.clear_plots)
        tb.addWidget(clr)
        ml.addLayout(tb)

        top_splitter = QSplitter(Qt.Horizontal)

        field_splitter = QSplitter(Qt.Vertical)
        self.field_view = FieldView()
        field_splitter.addWidget(self.field_view)

        if camera_buf is not None:
            self.cam_panel = CameraPanel(camera_buf)
            field_splitter.addWidget(self.cam_panel)

        top_splitter.addWidget(field_splitter)

        right_splitter = QSplitter(Qt.Vertical)

        self.yaw_panel = YawPanel(self.on_type_changed)
        right_splitter.addWidget(self.yaw_panel)

        self.imu_panel = ImuPanel()
        right_splitter.addWidget(self.imu_panel)

        self.batt_panel = BatteryPanel()
        right_splitter.addWidget(self.batt_panel)

        self.state_panel = RobotStatePanel()
        right_splitter.addWidget(self.state_panel)

        self.ball_panel = BallInfoPanel()
        right_splitter.addWidget(self.ball_panel)

        top_splitter.addWidget(right_splitter)

        top_splitter.setSizes([700, 400])
        ml.addWidget(top_splitter)

        sb = QStatusBar()
        self.status_lbl = QLabel('Initializing...')
        self.msg_lbl = QLabel('Messages: 0')
        sb.addWidget(self.status_lbl)
        sb.addPermanentWidget(self.msg_lbl)
        self.setStatusBar(sb)

        self.spin_timer = QTimer()
        self.spin_timer.timeout.connect(self._spin_ros)
        self.spin_timer.start(10)

        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh)
        self.timer.start(50)

    def _spin_ros(self):
        if self.node and rclpy.ok():
            rclpy.spin_once(self.node, timeout_sec=0.001)

    def closeEvent(self, event):
        self.spin_timer.stop()
        self.timer.stop()
        if self.node:
            self.node.destroy_node()
            self.node = None
        if rclpy.ok():
            rclpy.shutdown()
        event.accept()

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.setText('Resume' if self.paused else 'Pause')

    def clear_plots(self):
        self.buffer.clear_graphs()

    def on_type_changed(self, text):
        if text == 'Auto':
            return
        self.node.switch_yaw_type(text)

    def refresh(self):
        d = self.buffer.snapshot()

        self.msg_lbl.setText(f'Messages: {d["msg_count"]}')
        if d['yaw_type']:
            self.status_lbl.setText(f'Yaw: {d["yaw_type"]} | IMU: active')
        else:
            self.status_lbl.setText('Yaw: detecting... | IMU: active')

        self.yaw_panel.sync_type_combo(d['yaw_type'])

        if self.paused:
            return

        self.yaw_panel.update(d)
        self.imu_panel.update(d)
        self.batt_panel.update(d['voltage'])
        self.state_panel.update(d)
        self.ball_panel.update(d)
        self.field_view.update_view(d)
