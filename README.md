# mata_kuda — AROC Localization Dashboard

ROS 2 GUI dashboard for monitoring humanoid soccer robot localization. Integrates with [GoNasional](https://github.com/anomalyco/BismilahNasional) robot soccer system to display real-time field view, IMU, yaw, battery, robot state, and ball information.

## Features

- **Field View** — RoboCup-style soccer field with:
  - Green field, white border, center line, center circle
  - 6×4 grid with 24 numbered zones (zigzag from bottom-left)
  - Goal boxes (inside field), penalty areas, penalty marks
  - Robot position marker (red triangle + heading dash line)
  - Ball position (orange dot + dashed line from robot)
  - Ball distance and zone overlay
- **Yaw monitor** — real-time graph + digital display, auto-detect Float32/Float64
- **IMU monitor** — Roll/Pitch digital display, 3-axis angular velocity + acceleration graphs
- **Battery meter** — voltage, percentage bar, status labels (_NGAENGGG_, _bare minimum_, _medium rare_, _habis_)
- **Robot State badge** — color-coded: NORMAL (green), WALK (blue), KICK (red), RECOVER (orange)
- **Ball Info panel** — distance, raw pixel coords, Kalman-filtered coords, head pan angle, detection status
- **Camera feed** — live USB camera with FPS counter
- **Dark theme** — cyberpunk-style dark palette

## ROS 2 Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/robotis/open_cr/yaw` | `Float32` / `Float64` | Robot heading (auto-detected) |
| `/robotis/open_cr/imu` | `Imu` | Orientation, angular velocity, linear acceleration |
| `/robotis/status` | `StatusMsg` | Battery voltage parsing |
| `/communication/robot_state` | `String` | GoNasional state (`NORMAL`, `WALK`, `KICK`, `RECOVER`, `Stop_Jalan`) |
| `/obj_detect` | `String` | Ball raw pixel center (`cx,cy`) |
| `/Hasil/Filter` | `String` | Kalman-filtered ball position (`x,y`) |
| `/vision/jarak_kamera` | `Float32` | Ball distance in cm |
| `/robotis/goal_joint_states` | `JointState` | Head pan joint angle |
| `/usb_cam_node/image_raw` | `Image` | Camera feed |

## Field Layout

Field dimensions: 450 × 300 cm, grid cell size 75 × 75 cm.

```
     4    8   12   16   20   24
     3    7   11   15   19   23
     2    6   10   14   18   22
     1    5    9   13   17   21
```

- Goal: 60 × 15 cm at center of each end line (inside field)
- Penalty area: 130 × 45 cm
- Penalty marks: white dots at center of each penalty area (radius 4 cm)

## Dependencies

- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Python 3
- `rclpy`, `sensor_msgs`, `std_msgs`, `cv_bridge`, `robotis_controller_msgs`
- `python3-pyqt5`, `python3-pyqtgraph`
- `python3-opencv`

## Build & Run

```bash
cd mata_kuda
colcon build --packages-select ros2_topic_gui
source install/setup.bash
ros2 run ros2_topic_gui topic_gui
```

Or with launch file:

```bash
ros2 launch ros2_topic_gui topic_gui.launch.py
```

For live data, run alongside GoNasional:

```bash
# Terminal 1
ros2 run GoNasional goNas

# Terminal 2
ros2 run GoNasional vision

# Terminal 3
ros2 run ros2_topic_gui topic_gui
```

## Architecture

```
ros2_topic_gui/
├── main.py          — Entry point, initialises rclpy + PyQt5 app
├── main_window.py   — Main window layout, timers, refresh loop
├── field_view.py    — RoboCup field rendering, robot/ball drawing, zone calc
├── panels.py        — YawPanel, ImuPanel, BatteryPanel, RobotStatePanel, BallInfoPanel
├── widgets.py       — DigitalDisplay, CameraDisplay, BatteryWidget
├── buffers.py       — DataBuffer (thread-safe, timeout logic), CameraBuffer
├── ros_node.py      — ROS 2 subscribers + callbacks
├── go_state.py      — GoNasional constants, GoStateBuffer, BallWorldCalculator
└── theme.py         — Dark palette and stylesheet
```

## License

MATA KUDA
