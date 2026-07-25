import math
from PyQt5.QtCore import QMutex, QMutexLocker


ROBOT_STATE_NORMAL = "NORMAL"
ROBOT_STATE_WALK = "WALK"
ROBOT_STATE_KICK = "KICK"
ROBOT_STATE_RECOVER = "RECOVER"
ROBOT_STATE_STOP = "Stop_Jalan"

STATE_COLORS = {
    ROBOT_STATE_NORMAL: "#00ff88",
    ROBOT_STATE_WALK: "#00aaff",
    ROBOT_STATE_KICK: "#ff4444",
    ROBOT_STATE_RECOVER: "#ffaa00",
    ROBOT_STATE_STOP: "#888888",
}


class GoStateBuffer:
    def __init__(self):
        self.mutex = QMutex()
        self.robot_state = None
        self.ball_raw = None
        self.ball_filtered = None
        self.ball_distance = None
        self.head_pan = None
        self.ball_detected = False

    def set_robot_state(self, state):
        with QMutexLocker(self.mutex):
            self.robot_state = state

    def set_ball_raw(self, cx, cy):
        with QMutexLocker(self.mutex):
            if cx is not None and cy is not None:
                self.ball_raw = (cx, cy)
                self.ball_detected = True
            else:
                self.ball_raw = None

    def set_ball_filtered(self, x, y):
        with QMutexLocker(self.mutex):
            if x is not None and y is not None:
                self.ball_filtered = (x, y)
            else:
                self.ball_filtered = None

    def set_ball_distance(self, dist):
        with QMutexLocker(self.mutex):
            self.ball_distance = dist

    def set_head_pan(self, rad):
        with QMutexLocker(self.mutex):
            self.head_pan = rad

    def snapshot(self):
        with QMutexLocker(self.mutex):
            return {
                "robot_state": self.robot_state,
                "ball_raw": self.ball_raw,
                "ball_filtered": self.ball_filtered,
                "ball_distance": self.ball_distance,
                "head_pan": self.head_pan,
                "ball_detected": self.ball_detected,
            }


class BallWorldCalculator:
    def __init__(self):
        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_heading = 0.0

    def set_robot_pose(self, x, y, heading_rad):
        self.robot_x = x
        self.robot_y = y
        self.robot_heading = heading_rad

    def ball_relative(self, distance_cm, head_pan_rad):
        bearing = self.robot_heading + head_pan_rad
        dx = distance_cm * math.sin(bearing)
        dy = distance_cm * math.cos(bearing)
        return dx, dy

    def ball_world(self, distance_cm, head_pan_rad):
        dx, dy = self.ball_relative(distance_cm, head_pan_rad)
        wx = self.robot_x + dx
        wy = self.robot_y + dy
        return wx, wy
