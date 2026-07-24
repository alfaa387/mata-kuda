import time
import math
from collections import deque

from PyQt5.QtCore import QMutex, QMutexLocker


class DataBuffer:
    def __init__(self, maxlen=1000):
        self.mutex = QMutex()
        self.maxlen = maxlen
        self.start_time = time.time()
        self.clear()

    def clear(self):
        self.yaw = None
        self.yaw_type = None
        self.yaw_t = deque(maxlen=self.maxlen)
        self.yaw_v = deque(maxlen=self.maxlen)
        self.imu = None
        self.t = deque(maxlen=self.maxlen)
        self.roll_v = deque(maxlen=self.maxlen)
        self.pitch_v = deque(maxlen=self.maxlen)
        self.ang_x = deque(maxlen=self.maxlen)
        self.ang_y = deque(maxlen=self.maxlen)
        self.ang_z = deque(maxlen=self.maxlen)
        self.acc_x = deque(maxlen=self.maxlen)
        self.acc_y = deque(maxlen=self.maxlen)
        self.acc_z = deque(maxlen=self.maxlen)
        self.msg_count = 0
        self.start_time = time.time()

    def clear_yaw(self):
        self.yaw_t.clear()
        self.yaw_v.clear()

    def update_yaw(self, value, type_str):
        with QMutexLocker(self.mutex):
            self.yaw = value
            self.yaw_type = type_str
            now = time.time() - self.start_time
            self.yaw_t.append(now)
            self.yaw_v.append(value)
            self.msg_count += 1

    def update_imu(self, msg):
        with QMutexLocker(self.mutex):
            self.imu = msg
            now = time.time() - self.start_time
            q = msg.orientation
            roll = math.atan2(
                2.0 * (q.w * q.x + q.y * q.z),
                1.0 - 2.0 * (q.x * q.x + q.y * q.y),
            )
            pitch = math.asin(
                max(-1.0, min(1.0, 2.0 * (q.w * q.y - q.z * q.x)))
            )
            self.t.append(now)
            self.roll_v.append(math.degrees(roll))
            self.pitch_v.append(math.degrees(pitch))
            self.ang_x.append(msg.angular_velocity.x)
            self.ang_y.append(msg.angular_velocity.y)
            self.ang_z.append(msg.angular_velocity.z)
            self.acc_x.append(msg.linear_acceleration.x)
            self.acc_y.append(msg.linear_acceleration.y)
            self.acc_z.append(msg.linear_acceleration.z)
            self.msg_count += 1

    def snapshot(self):
        with QMutexLocker(self.mutex):
            return {
                'yaw': self.yaw,
                'yaw_type': self.yaw_type,
                'yaw_t': list(self.yaw_t),
                'yaw_v': list(self.yaw_v),
                't': list(self.t),
                'roll': list(self.roll_v),
                'pitch': list(self.pitch_v),
                'ang_x': list(self.ang_x),
                'ang_y': list(self.ang_y),
                'ang_z': list(self.ang_z),
                'acc_x': list(self.acc_x),
                'acc_y': list(self.acc_y),
                'acc_z': list(self.acc_z),
                'msg_count': self.msg_count,
            }


class CameraBuffer:
    def __init__(self):
        self.mutex = QMutex()
        self.jpeg_bytes = None
        self.stamp = None
        self.seq = 0

    def update(self, jpeg_bytes, stamp):
        with QMutexLocker(self.mutex):
            self.jpeg_bytes = jpeg_bytes
            self.stamp = stamp
            self.seq += 1

    def snapshot(self):
        with QMutexLocker(self.mutex):
            return self.jpeg_bytes, self.stamp, self.seq
