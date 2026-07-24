AROC Humanoid Robot Localization

ROS2-based localization system for humanoid soccer robots using IMU,
computer vision, and sensor fusion for real-time robot pose estimation.

------------------------------------------------------------------------

Overview

AROC Humanoid Robot Localization is a localization framework developed
for the ROBOTIS OP3 humanoid soccer robot.

The system combines data from multiple sensors to estimate: - Robot
orientation - Robot heading (Yaw) - Object position - Object distance -
Robot localization state

This package supports autonomous navigation, walking control, and
decision-making systems for humanoid soccer robots.

------------------------------------------------------------------------

Features

IMU Based Orientation

-   Receive IMU data from OpenCR
-   Quaternion to Euler conversion
-   Real-time yaw estimation
-   Heading angle monitoring

Vision Localization

-   Object detection
-   Ball tracking
-   Object coordinate estimation
-   Distance calculation using camera parameters

ROS2 Integration

-   Publisher and subscriber nodes
-   Standard ROS2 messages
-   Modular robot software integration

Localization GUI

Displays: - Robot position - Robot heading direction - Object location -
Distance information - Localization status

------------------------------------------------------------------------

Hardware

-   ROBOTIS OP3 Humanoid Robot
-   ROBOTIS OpenCR Controller
-   USB Camera
-   IMU Sensor

------------------------------------------------------------------------

Software Requirements

-   Ubuntu 24.04 LTS
-   ROS2 Jazzy
-   Python 3
-   OpenCV
-   NumPy
-   ROS2 Python packages

------------------------------------------------------------------------

ROS2 Topics

IMU Input

Topic: /robotis/open_cr/imu

Message: sensor_msgs/msg/Imu

Vision Detection

Topic: /obj_detect

Message: std_msgs/msg/String

Camera Distance

Topic: /vision/jarak_kamera

Message: std_msgs/msg/Float32

Localization Output

Topic: /localization/pose

Message: geometry_msgs/msg/Pose2D

Yaw Output

Topic: /robotis/open_cr/yaw

Message: std_msgs/msg/Float32

------------------------------------------------------------------------

Localization Algorithm

Yaw is calculated from quaternion orientation:

yaw = atan2(2(wz + xy), 1 - 2(y² + z²))

Distance estimation:

Distance = (Focal Length × Object Real Size) / Pixel Size

------------------------------------------------------------------------

Applications

-   Humanoid soccer robots
-   Autonomous walking
-   Ball searching
-   Robot positioning
-   Field navigation
-   Game strategy system

------------------------------------------------------------------------

Future Development

-   Kalman Filter sensor fusion
-   Particle Filter localization
-   Field landmark recognition
-   Multi robot localization
-   RoboCup SPL localization support

------------------------------------------------------------------------

Developer

AROC Robotics Team

Humanoid Soccer Robot Development

------------------------------------------------------------------------

License

MIT License
