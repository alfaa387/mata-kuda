from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QComboBox
)
from PyQt5.QtCore import Qt
import pyqtgraph as pg

from .widgets import DigitalDisplay, CameraDisplay, BatteryWidget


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
        yaw_val = data.get('yaw_corrected', data.get('yaw'))
        self.yaw_disp.set_value(yaw_val)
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


class BatteryPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        gb = QGroupBox('/robotis/status')
        gbl = QVBoxLayout(gb)
        self.batt = BatteryWidget()
        gbl.addWidget(self.batt)
        gbl.addStretch()
        layout.addWidget(gb)

    def update(self, voltage):
        self.batt.set_voltage(voltage)


class CameraPanel(QWidget):
    def __init__(self, camera_buf, topic_name='/usb_cam_node/image_raw', parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.cam_disp = CameraDisplay(camera_buf, topic_name)
        layout.addWidget(self.cam_disp)


class RobotStatePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        gb = QGroupBox('Robot State')
        gbl = QVBoxLayout(gb)

        self.state_label = QLabel('WAITING')
        self.state_label.setAlignment(Qt.AlignCenter)
        self.state_label.setStyleSheet(
            'color: #888888; font-size: 18px; font-weight: bold; '
            'background-color: #1a1a2e; border: 2px solid #334466; '
            'border-radius: 8px; padding: 10px;'
        )
        gbl.addWidget(self.state_label)

        self.info_label = QLabel('Waiting for /communication/robot_state...')
        self.info_label.setStyleSheet('color: #667788; font-size: 10px;')
        self.info_label.setAlignment(Qt.AlignCenter)
        gbl.addWidget(self.info_label)

        gbl.addStretch()
        layout.addWidget(gb)

    def update(self, data):
        raw_state = data.get('robot_state')
        if raw_state is None:
            self.state_label.setText('---')
            self.state_label.setStyleSheet(
                'color: #888888; font-size: 18px; font-weight: bold; '
                'background-color: #1a1a2e; border: 2px solid #334466; '
                'border-radius: 8px; padding: 10px;'
            )
            self.info_label.setText('Waiting for /communication/robot_state...')
            return

        state = raw_state.upper()
        colors = {
            'NORMAL': ('#00ff88', '#1a3a2a'),
            'WALK': ('#00aaff', '#1a2a3a'),
            'KICK': ('#ff4444', '#3a1a1a'),
            'RECOVER': ('#ffaa00', '#3a2a1a'),
            'STOP_JALAN': ('#888888', '#2a2a2a'),
        }
        fg, bg = colors.get(state, ('#888888', '#1a1a2e'))

        self.state_label.setText(state)
        self.state_label.setStyleSheet(
            f'color: {fg}; font-size: 18px; font-weight: bold; '
            f'background-color: {bg}; border: 2px solid {fg}; '
            'border-radius: 8px; padding: 10px;'
        )
        self.info_label.setText(f'State published by GoNasional')


class BallInfoPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        gb = QGroupBox('Ball Info')
        gbl = QVBoxLayout(gb)

        self.dist_label = QLabel('Distance: ---')
        self.dist_label.setStyleSheet('color: #ffcc00; font-size: 14px; font-weight: bold;')
        gbl.addWidget(self.dist_label)

        self.raw_label = QLabel('Raw center: ---')
        self.raw_label.setStyleSheet('color: #8899aa; font-size: 11px;')
        gbl.addWidget(self.raw_label)

        self.filtered_label = QLabel('KF filter: ---')
        self.filtered_label.setStyleSheet('color: #44aaff; font-size: 11px;')
        gbl.addWidget(self.filtered_label)

        self.head_pan_label = QLabel('Head pan: ---')
        self.head_pan_label.setStyleSheet('color: #8899aa; font-size: 11px;')
        gbl.addWidget(self.head_pan_label)

        self.status_label = QLabel('Status: no detection')
        self.status_label.setStyleSheet('color: #ff4444; font-size: 11px;')
        gbl.addWidget(self.status_label)

        gbl.addStretch()
        layout.addWidget(gb)

    def update(self, data):
        dist = data.get('ball_distance')
        raw = data.get('ball_raw')
        filtered = data.get('ball_filtered')
        head_pan = data.get('head_pan')
        detected = data.get('ball_detected', False)

        if dist is not None:
            self.dist_label.setText(f'Distance: {dist:.1f} cm')
        else:
            self.dist_label.setText('Distance: ---')

        if raw is not None:
            self.raw_label.setText(f'Raw center: ({raw[0]}, {raw[1]})')
        else:
            self.raw_label.setText('Raw center: ---')

        if filtered is not None:
            self.filtered_label.setText(f'KF filter: ({filtered[0]:.1f}, {filtered[1]:.1f})')
        else:
            self.filtered_label.setText('KF filter: ---')

        if head_pan is not None:
            self.head_pan_label.setText(f'Head pan: {head_pan:.3f} rad')
        else:
            self.head_pan_label.setText('Head pan: ---')

        if detected:
            self.status_label.setText('Status: BALL DETECTED')
            self.status_label.setStyleSheet('color: #00ff88; font-size: 11px; font-weight: bold;')
        else:
            self.status_label.setText('Status: no detection')
            self.status_label.setStyleSheet('color: #ff4444; font-size: 11px;')
