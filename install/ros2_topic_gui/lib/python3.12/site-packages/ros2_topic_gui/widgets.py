import time

from PyQt5.QtWidgets import (
    QFrame, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QGroupBox,
    QSizePolicy, QProgressBar
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap


class DigitalDisplay(QFrame):
    def __init__(self, title, unit='', parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        self.setStyleSheet('''
            DigitalDisplay {
                background-color: #1a1a2e;
                border: 2px solid #16213e;
                border-radius: 8px;
                padding: 4px;
            }
        ''')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(0)

        self.title = QLabel(title)
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet('color: #8899aa; font-size: 11px;')
        layout.addWidget(self.title)

        self.value = QLabel('---')
        self.value.setAlignment(Qt.AlignCenter)
        self.value.setFont(QFont('Monospace', 22, QFont.Bold))
        self.value.setStyleSheet('color: #ff4444; font-size: 22px;')
        layout.addWidget(self.value)

        self.unit = QLabel(unit)
        self.unit.setAlignment(Qt.AlignCenter)
        self.unit.setStyleSheet('color: #667788; font-size: 11px;')
        layout.addWidget(self.unit)

    def set_value(self, val):
        if val is None:
            self.value.setText('---')
            self.value.setStyleSheet('color: #ff4444; font-size: 22px;')
        else:
            self.value.setText(f'{val:.2f}')
            self.value.setStyleSheet('color: #00ff88; font-size: 22px;')


class CameraDisplay(QWidget):
    def __init__(self, camera_buf, topic_name='/usb_cam_node/image_raw', parent=None):
        super().__init__(parent)
        self.camera_buf = camera_buf
        self._last_seq = -1
        self._fps_counter = 0
        self._fps_time = time.time()
        self._fps = 0.0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        gb = QGroupBox(topic_name)
        gbl = QVBoxLayout(gb)

        self.image_label = QLabel('No camera feed')
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet('''
            QLabel {
                background-color: #0a0a1a;
                border: 1px solid #334466;
                border-radius: 4px;
                color: #667788;
                font-size: 13px;
            }
        ''')
        self.image_label.setMinimumSize(320, 240)
        self.image_label.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding)
        gbl.addWidget(self.image_label)

        self.info_label = QLabel('Waiting for camera...')
        self.info_label.setStyleSheet('color: #667788; font-size: 10px;')
        gbl.addWidget(self.info_label)

        layout.addWidget(gb)

        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh)
        self.timer.start(33)

    def refresh(self):
        jpeg_bytes, stamp, seq = self.camera_buf.snapshot()
        if jpeg_bytes is None:
            self.info_label.setText('Waiting for camera...')
            return

        if seq == self._last_seq:
            return
        self._last_seq = seq

        pixmap = QPixmap()
        if not pixmap.loadFromData(jpeg_bytes):
            return

        label_size = self.image_label.size()
        pixmap = pixmap.scaled(
            label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(pixmap)

        self._fps_counter += 1
        now = time.time()
        elapsed = now - self._fps_time
        if elapsed >= 1.0:
            self._fps = self._fps_counter / elapsed
            self._fps_counter = 0
            self._fps_time = now

        w = pixmap.width()
        h = pixmap.height()
        self.info_label.setText(
            f'{w}x{h}  |  FPS: {self._fps:.1f}')


class BatteryWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        self.setMinimumWidth(180)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        th = QHBoxLayout()
        self.title_lbl = QLabel('Battery')
        self.title_lbl.setStyleSheet('color: #8899aa; font-size: 11px; font-weight: bold;')
        th.addWidget(self.title_lbl)
        th.addStretch()
        self.volt_lbl = QLabel('---')
        self.volt_lbl.setFont(QFont('Monospace', 14, QFont.Bold))
        self.volt_lbl.setStyleSheet('color: #ff4444;')
        th.addWidget(self.volt_lbl)
        layout.addLayout(th)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(12)
        self.progress.setStyleSheet('''
            QProgressBar {
                background-color: #1a1a2e;
                border: 1px solid #334466;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                border-radius: 3px;
            }
        ''')
        layout.addWidget(self.progress)

        bh = QHBoxLayout()
        self.pct_lbl = QLabel('0%')
        self.pct_lbl.setStyleSheet('color: #667788; font-size: 10px;')
        bh.addWidget(self.pct_lbl)
        bh.addStretch()
        self.status_lbl = QLabel('')
        self.status_lbl.setStyleSheet('font-size: 10px;')
        bh.addWidget(self.status_lbl)
        layout.addLayout(bh)

    def set_voltage(self, volt):
        if volt is None:
            self.volt_lbl.setText('---')
            self.volt_lbl.setStyleSheet('color: #ff4444;')
            self.progress.setValue(0)
            self.pct_lbl.setText('0%')
            self.status_lbl.setText('')
            return

        self.volt_lbl.setText(f'{volt:.2f}V')

        pct = max(0, min(100, int((volt - 11.1) / (16.8 - 11.1) * 100)))
        self.progress.setValue(pct)
        self.pct_lbl.setText(f'{pct}%')

        if volt >= 16.8:
            color = '#ff0000'
            bar_color = '#ff0000'
            status = 'CRTT'
        elif volt >= 14.8:
            color = '#00ff88'
            bar_color = '#00cc66'
            status = 'NGAENGGG'
        elif volt >= 12.6:
            color = '#ffcc00'
            bar_color = '#ffaa00'
            status = 'bare minimum'
        elif volt >= 12.0:
            color = '#ff8800'
            bar_color = '#ff6600'
            status = 'medium rare'
        else:
            color = '#ff4444'
            bar_color = '#ff3333'
            status = 'habis'

        self.volt_lbl.setStyleSheet(f'color: {color};')
        self.status_lbl.setText(status)
        self.status_lbl.setStyleSheet(f'color: {color}; font-size: 10px;')
        self.progress.setStyleSheet(f'''
            QProgressBar {{
                background-color: #1a1a2e;
                border: 1px solid #334466;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {bar_color};
                border-radius: 3px;
            }}
        ''')
