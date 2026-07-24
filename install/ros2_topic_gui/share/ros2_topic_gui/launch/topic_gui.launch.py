from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='ros2_topic_gui',
            executable='topic_gui',
            name='topic_monitor_gui',
            output='screen',
            parameters=[LaunchConfiguration('params', default='')],
        ),
    ])
