from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QComboBox
)
import pyqtgraph as pg

from .widgets import DigitalDisplay, CameraDisplay


class YawPanel(QWidget):
    def __init__(self, on_type_changed, parent=None):
        super().__init__(parent)
        self._on_type_changed = on_type_changed

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        gb = QGroupBox('/robotis/open_cr/yaw')
        gbl = QVBoxLayout(gb)

        self.yaw_disp = DigitalDisplay('Yaw', '\u00b0')
        gbl.addWidget(self.yaw_disp)

        th = QHBoxLayout()
        th.addWidget(QLabel('Type:'))
        self.type_cb = QComboBox()
        self.type_cb.addItems(['Auto', 'Float32', 'Float64'])
        self.type_cb.currentTextChanged.connect(self._on_type_changed)
        th.addWidget(self.type_cb)
        th.addStretch()
        gbl.addLayout(th)

        self.yaw_plot = pg.PlotWidget()
        self.yaw_plot.setBackground('#0f0f23')
        self.yaw_plot.setLabel('left', 'Yaw', units='\u00b0')
        self.yaw_plot.setLabel('bottom', 'Time', units='s')
        self.yaw_plot.showGrid(x=True, y=True, alpha=0.3)
        self.yaw_curve = self.yaw_plot.plot(pen=pg.mkPen('#00ff88', width=2))
        gbl.addWidget(self.yaw_plot)

        layout.addWidget(gb)

    def update(self, data):
        self.yaw_disp.set_value(data['yaw'])
        if data['yaw_t']:
            self.yaw_curve.setData(data['yaw_t'], data['yaw_v'])

    def sync_type_combo(self, yaw_type):
        if yaw_type and self.type_cb.currentText() == 'Auto':
            self.type_cb.blockSignals(True)
            self.type_cb.setCurrentText(yaw_type)
            self.type_cb.blockSignals(False)


class ImuPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        gb = QGroupBox('/robotis/open_cr/imu')
        igl = QVBoxLayout(gb)

        dh = QHBoxLayout()
        self.roll_disp = DigitalDisplay('Roll', '\u00b0')
        self.pitch_disp = DigitalDisplay('Pitch', '\u00b0')
        dh.addWidget(self.roll_disp)
        dh.addWidget(self.pitch_disp)
        igl.addLayout(dh)

        al = QLabel('Angular Velocity (rad/s)')
        al.setStyleSheet('color: #8899aa; font-size: 11px; margin-top: 4px;')
        igl.addWidget(al)

        self.ang_plot = pg.PlotWidget()
        self.ang_plot.setBackground('#0f0f23')
        self.ang_plot.setLabel('left', 'Ang Vel', units='rad/s')
        self.ang_plot.setLabel('bottom', 'Time', units='s')
        self.ang_plot.showGrid(x=True, y=True, alpha=0.3)
        self.ang_x_curve = self.ang_plot.plot(pen=pg.mkPen('#ff4444', width=2), name='X')
        self.ang_y_curve = self.ang_plot.plot(pen=pg.mkPen('#44ff44', width=2), name='Y')
        self.ang_z_curve = self.ang_plot.plot(pen=pg.mkPen('#4488ff', width=2), name='Z')
        self.ang_plot.addLegend()
        igl.addWidget(self.ang_plot)

        accl = QLabel('Linear Acceleration (m/s\u00b2)')
        accl.setStyleSheet('color: #8899aa; font-size: 11px; margin-top: 4px;')
        igl.addWidget(accl)

        self.acc_plot = pg.PlotWidget()
        self.acc_plot.setBackground('#0f0f23')
        self.acc_plot.setLabel('left', 'Accel', units='m/s\u00b2')
        self.acc_plot.setLabel('bottom', 'Time', units='s')
        self.acc_plot.showGrid(x=True, y=True, alpha=0.3)
        self.acc_x_curve = self.acc_plot.plot(pen=pg.mkPen('#ff4444', width=2), name='X')
        self.acc_y_curve = self.acc_plot.plot(pen=pg.mkPen('#44ff44', width=2), name='Y')
        self.acc_z_curve = self.acc_plot.plot(pen=pg.mkPen('#4488ff', width=2), name='Z')
        self.acc_plot.addLegend()
        igl.addWidget(self.acc_plot)

        layout.addWidget(gb)

    def update(self, data):
        if data['roll']:
            self.roll_disp.set_value(data['roll'][-1])
            self.pitch_disp.set_value(data['pitch'][-1])
        if data['t']:
            self.ang_x_curve.setData(data['t'], data['ang_x'])
            self.ang_y_curve.setData(data['t'], data['ang_y'])
            self.ang_z_curve.setData(data['t'], data['ang_z'])
            self.acc_x_curve.setData(data['t'], data['acc_x'])
            self.acc_y_curve.setData(data['t'], data['acc_y'])
            self.acc_z_curve.setData(data['t'], data['acc_z'])


class CameraPanel(QWidget):
    def __init__(self, camera_buf, topic_name='/usb_cam_node/image_raw', parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.cam_disp = CameraDisplay(camera_buf, topic_name)
        layout.addWidget(self.cam_disp)
