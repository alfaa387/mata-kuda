from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSplitter, QStatusBar, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer

from .theme import DARK_STYLESHEET
from .panels import YawPanel, ImuPanel, CameraPanel


class MainWindow(QMainWindow):
    def __init__(self, node, buffer, camera_buf=None):
        super().__init__()
        self.node = node
        self.buffer = buffer
        self.camera_buf = camera_buf
        self.paused = False

        self.setWindowTitle('ROS 2 Topic Monitor')
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(DARK_STYLESHEET)

        central = QWidget()
        self.setCentralWidget(central)
        ml = QVBoxLayout(central)
        ml.setContentsMargins(10, 10, 10, 10)

        tb = QHBoxLayout()
        lbl = QLabel('ROS 2 Topic Monitor')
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

        sp = QSplitter(Qt.Horizontal)

        self.yaw_panel = YawPanel(self.on_type_changed)
        sp.addWidget(self.yaw_panel)

        self.imu_panel = ImuPanel()
        sp.addWidget(self.imu_panel)

        if camera_buf is not None:
            self.cam_panel = CameraPanel(camera_buf)
            sp.addWidget(self.cam_panel)
            sp.setSizes([400, 400, 400])
        else:
            sp.setSizes([550, 550])
        ml.addWidget(sp)

        sb = QStatusBar()
        self.status_lbl = QLabel('Initializing...')
        self.msg_lbl = QLabel('Messages: 0')
        sb.addWidget(self.status_lbl)
        sb.addPermanentWidget(self.msg_lbl)
        self.setStatusBar(sb)

        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh)
        self.timer.start(50)

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.setText('Resume' if self.paused else 'Pause')

    def clear_plots(self):
        self.buffer.clear()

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
