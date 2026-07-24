from setuptools import find_packages, setup
from glob import glob

package_name = 'ros2_topic_gui'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='aroc1',
    maintainer_email='aroc1@todo.todo',
    description='ROS 2 Topic Monitor GUI',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'topic_gui = ros2_topic_gui.main:main',
        ],
    },
)
