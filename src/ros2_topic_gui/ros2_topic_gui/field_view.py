import math
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QGraphicsEllipseItem, QGraphicsRectItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import pyqtgraph as pg

from .yaw_filter import YawFilter

FIELD_W = 450
FIELD_H = 300
COLS = 6
ROWS = 4
COL_W = FIELD_W / COLS
ROW_H = FIELD_H / ROWS

GOAL_HALF = 30
GOAL_DEPTH = 15
PENALTY_HALF = 65
PENALTY_DEPTH = 45

Z_FIELD = -100
Z_GRID = -90
Z_MARKINGS = -80
Z_ZONE_TEXT = -70
Z_ROBOT = 10
Z_BALL = 20
Z_TEXT = 50


class FieldView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        gb = QGroupBox("Field View")
        gbl = QVBoxLayout(gb)

        self.plot = pg.PlotWidget()
        self.plot.setAspectLocked(True)
        self.plot.setLabel("left", "", units="cm")
        self.plot.setLabel("bottom", "", units="cm")
        self.plot.setRange(
            xRange=[-FIELD_W / 2 - 45, FIELD_W / 2 + 45],
            yRange=[-FIELD_H / 2 - 30, FIELD_H / 2 + 30],
        )
        self.plot.getAxis("left").setStyle(showValues=True)
        self.plot.getAxis("bottom").setStyle(showValues=True)
        self.plot.setBackground("#f0f0f0")

        self._draw_field()

        self.robot_arrow = self.plot.plot(pen=pg.mkPen("#e63946", width=3))
        self.robot_arrow.setZValue(Z_ROBOT)

        self.robot_dot = self.plot.plot(
            pen=None, symbol="o", symbolSize=10,
            symbolBrush="#e63946", symbolPen=None,
        )
        self.robot_dot.setZValue(Z_ROBOT + 1)

        self.robot_heading = self.plot.plot(
            pen=pg.mkPen("#e63946", width=2, style=Qt.DashLine),
        )
        self.robot_heading.setZValue(Z_ROBOT - 1)

        self.ball_dot = self.plot.plot(
            pen=None, symbol="o", symbolSize=14,
            symbolBrush="#f4a261",
            symbolPen=pg.mkPen("#e76f51", width=2),
        )
        self.ball_dot.setZValue(Z_BALL)

        self.ball_line = self.plot.plot(
            pen=pg.mkPen("#f4a261", width=1, style=Qt.DashLine),
        )
        self.ball_line.setZValue(Z_BALL - 1)

        self.info_text = pg.TextItem(
            text="Menunggu data...",
            color=(100, 100, 100), anchor=(0, 1),
        )
        self.info_text.setPos(-FIELD_W / 2, FIELD_H / 2 + 15)
        self.info_text.setZValue(Z_TEXT)
        self.plot.addItem(self.info_text)

        self.state_text = pg.TextItem(
            text="State: ?", color=(150, 150, 150), anchor=(1, 1),
        )
        self.state_text.setPos(FIELD_W / 2, FIELD_H / 2 + 15)
        self.state_text.setZValue(Z_TEXT)
        self.plot.addItem(self.state_text)

        self.heading_text = pg.TextItem(
            text="Heading: ---", color=QColor(255, 200, 100), anchor=(0, 0),
        )
        self.heading_text.setPos(-FIELD_W / 2, -FIELD_H / 2 - 25)
        self.heading_text.setZValue(Z_TEXT)
        self.heading_text.setFont(QFont("Monospace", 10))
        self.plot.addItem(self.heading_text)

        self.yaw_filter = YawFilter()
        self._robot_heading_rad = 0.0
        self._last_fields = {}
        self._last_ball_bx = None
        self._last_ball_by = None

        gbl.addWidget(self.plot)
        layout.addWidget(gb)

    def _zone_number(self, col, row):
        return (row + 1) + col * ROWS

    def _zone_from_pos(self, x, y):
        hw = FIELD_W / 2
        hh = FIELD_H / 2
        col = int((x + hw) // COL_W)
        row = int((y + hh) // ROW_H)
        col = max(0, min(COLS - 1, col))
        row = max(0, min(ROWS - 1, row))
        return self._zone_number(col, row)

    def _draw_field(self):
        hw = FIELD_W / 2
        hh = FIELD_H / 2

        field_bg = QGraphicsRectItem(-hw, -hh, FIELD_W, FIELD_H)
        field_bg.setPen(pg.mkPen(None))
        field_bg.setBrush(pg.mkBrush("#2d6a4f"))
        field_bg.setZValue(Z_FIELD)
        self.plot.addItem(field_bg)

        border = pg.PlotCurveItem(
            x=[-hw, hw, hw, -hw, -hw],
            y=[-hh, -hh, hh, hh, -hh],
            pen=pg.mkPen("white", width=3),
        )
        border.setZValue(Z_MARKINGS)
        self.plot.addItem(border)

        gc = pg.mkPen("#40916c", width=1, style=Qt.DashLine)

        for c in range(1, COLS):
            x = -hw + c * COL_W
            line = pg.PlotCurveItem(x=[x, x], y=[-hh, hh], pen=gc)
            line.setZValue(Z_GRID)
            self.plot.addItem(line)

        for r in range(1, ROWS):
            y = -hh + r * ROW_H
            line = pg.PlotCurveItem(x=[-hw, hw], y=[y, y], pen=gc)
            line.setZValue(Z_GRID)
            self.plot.addItem(line)

        center_line = pg.PlotCurveItem(
            x=[0, 0], y=[-hh, hh],
            pen=pg.mkPen("white", width=2),
        )
        center_line.setZValue(Z_MARKINGS)
        self.plot.addItem(center_line)

        center_circle = QGraphicsEllipseItem(-30, -30, 60, 60)
        center_circle.setPen(pg.mkPen("white", width=2))
        center_circle.setZValue(Z_MARKINGS)
        self.plot.addItem(center_circle)

        center_dot = QGraphicsEllipseItem(-3, -3, 6, 6)
        center_dot.setPen(pg.mkPen(None))
        center_dot.setBrush(pg.mkBrush("white"))
        center_dot.setZValue(Z_MARKINGS)
        self.plot.addItem(center_dot)

        for side, sign in [("left", -1), ("right", 1)]:
            if sign == -1:
                goal = QGraphicsRectItem(-hw, -GOAL_HALF, GOAL_DEPTH, GOAL_HALF * 2)
                penalty = QGraphicsRectItem(-hw, -PENALTY_HALF, PENALTY_DEPTH, PENALTY_HALF * 2)
                pm_x = -hw + PENALTY_DEPTH / 2
            else:
                goal = QGraphicsRectItem(hw - GOAL_DEPTH, -GOAL_HALF, GOAL_DEPTH, GOAL_HALF * 2)
                penalty = QGraphicsRectItem(hw - PENALTY_DEPTH, -PENALTY_HALF, PENALTY_DEPTH, PENALTY_HALF * 2)
                pm_x = hw - PENALTY_DEPTH / 2
            goal.setPen(pg.mkPen("white", width=3))
            goal.setZValue(Z_MARKINGS)
            self.plot.addItem(goal)

            penalty.setPen(pg.mkPen("white", width=2))
            penalty.setZValue(Z_MARKINGS)
            self.plot.addItem(penalty)

            pm = QGraphicsEllipseItem(pm_x - 4, -4, 8, 8)
            pm.setPen(pg.mkPen(None))
            pm.setBrush(pg.mkBrush("white"))
            pm.setZValue(Z_MARKINGS)
            self.plot.addItem(pm)

        for c in range(COLS):
            for r in range(ROWS):
                cx = -hw + c * COL_W + COL_W / 2
                cy = -hh + r * ROW_H + ROW_H / 2
                zn = self._zone_number(c, r)
                ti = pg.TextItem(text=str(zn), color=(180, 220, 180),
                                 anchor=(0.5, 0.5))
                ti.setPos(cx, cy)
                ti.setZValue(Z_ZONE_TEXT)
                ti.setFont(QFont("Monospace", 10))
                self.plot.addItem(ti)

    def update_view(self, go_snap):
        if go_snap is None:
            return
        self._last_fields = go_snap
        self._redraw()

    def _redraw(self):
        snap = self._last_fields
        yaw = snap.get("yaw", 0) or 0
        ball_dist = snap.get("ball_distance") or 0
        head_pan = snap.get("head_pan") or 0
        ball_raw = snap.get("ball_raw")
        ball_filtered = snap.get("ball_filtered")
        robot_state = snap.get("robot_state") or "?"

        heading_deg = self.yaw_filter.update(yaw, robot_state)
        raw_heading = self.yaw_filter.raw_heading

        self._robot_heading_rad = math.radians(heading_deg)
        self.display_heading = heading_deg

        self._draw_robot(heading_deg)
        self._draw_ball(ball_dist, head_pan, ball_raw, ball_filtered)
        self._update_info(robot_state, ball_dist, ball_raw, ball_filtered, heading_deg, raw_heading)

    def _draw_robot(self, heading_deg):
        cx, cy = 0.0, 0.0
        length = 20
        angle = math.radians(heading_deg)
        tip_x = cx + length * math.sin(angle)
        tip_y = cy + length * math.cos(angle)
        left_x = cx + length * 0.5 * math.sin(angle + 2.5)
        left_y = cy + length * 0.5 * math.cos(angle + 2.5)
        right_x = cx + length * 0.5 * math.sin(angle - 2.5)
        right_y = cy + length * 0.5 * math.cos(angle - 2.5)

        self.robot_arrow.setData(
            [left_x, tip_x, right_x, left_x],
            [left_y, tip_y, right_y, left_y],
        )
        self.robot_dot.setData([cx], [cy])

        hl = 25
        hx = cx + hl * math.sin(angle)
        hy = cy + hl * math.cos(angle)
        self.robot_heading.setData([cx, hx], [cy, hy])

    def _draw_ball(self, distance, head_pan, ball_raw, ball_filtered):
        if distance is None or distance <= 0 or distance > 600:
            self.ball_dot.setData([], [])
            self.ball_line.setData([], [])
            return

        heading = self._robot_heading_rad
        bearing = heading + (head_pan or 0)
        bx = distance * math.sin(bearing)
        by = distance * math.cos(bearing)

        if abs(bx) > FIELD_W / 2 or abs(by) > FIELD_H / 2:
            angle_to_ball = math.atan2(by, bx)
            max_x = FIELD_W / 2 * 0.85
            max_y = FIELD_H / 2 * 0.85
            t = min(max_x / (abs(bx) + 1), max_y / (abs(by) + 1))
            bx *= t
            by *= t

        self.ball_dot.setData([bx], [by])
        self.ball_line.setData([0, bx], [0, by])
        self._last_ball_bx = bx
        self._last_ball_by = by

    def _update_info(self, state, distance, ball_raw, ball_filtered, heading, raw_heading):
        self.state_text.setText(f"State: {state}")
        state_colors = {
            "WALK": (0, 170, 255),
            "KICK": (230, 57, 70),
            "RECOVER": (255, 170, 0),
            "NORMAL": (0, 180, 100),
        }
        self.state_text.setColor(state_colors.get(state, (150, 150, 150)))

        display_deg = heading % 360
        if display_deg > 180:
            display_deg -= 360
        suffix = " [locked]" if self.yaw_filter.frozen else ""
        self.heading_text.setText(f"Heading: {display_deg:.1f}°{suffix}")

        lines = []
        if distance and self._last_ball_bx is not None:
            lines.append(f"Jarak bola: {distance:.0f} cm")
            zone = self._zone_from_pos(self._last_ball_bx, self._last_ball_by)
            lines.append(f"Ball Zone: {zone}")
        else:
            lines.append("Jarak bola: ---")
        if ball_raw:
            lines.append(f"Raw: ({ball_raw[0]}, {ball_raw[1]})")
        if ball_filtered:
            lines.append(f"KF:  ({ball_filtered[0]:.0f}, {ball_filtered[1]:.0f})")
        if not ball_raw and not distance:
            lines.append("Menunggu data...")
        self.info_text.setText("\n".join(lines))
