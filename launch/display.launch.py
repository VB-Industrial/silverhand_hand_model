import subprocess

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def _is_true(value):
    return value.lower() in {"1", "true", "yes", "on"}


def _launch_setup(context, *args, **kwargs):
    model_path = LaunchConfiguration("model").perform(context)
    body_color = LaunchConfiguration("body_color").perform(context)
    finger_color = LaunchConfiguration("finger_color").perform(context)
    use_joint_state_gui = LaunchConfiguration("use_joint_state_gui").perform(context)
    use_rviz = LaunchConfiguration("use_rviz").perform(context)
    rviz_config = PathJoinSubstitution(
        [FindPackageShare("silverhand_hand_model"), "rviz", "silverhand_hand.rviz"]
    ).perform(context)
    xacro_executable = FindExecutable(name="xacro").perform(context)

    urdf_content = subprocess.check_output(
        [
            xacro_executable,
            model_path,
            f"body_color:={body_color}",
            f"finger_color:={finger_color}",
        ],
        text=True,
    )
    robot_description = {"robot_description": urdf_content}
    nodes = []

    joint_state_parameters = [
        robot_description,
        {
            "publish_default_positions": True,
            "rate": 10.0,
        },
    ]

    if _is_true(use_joint_state_gui):
        nodes.append(
            Node(
                package="joint_state_publisher_gui",
                executable="joint_state_publisher_gui",
                name="joint_state_publisher_gui",
                parameters=joint_state_parameters,
                output="screen",
            )
        )
    else:
        nodes.append(
            Node(
                package="joint_state_publisher",
                executable="joint_state_publisher",
                name="joint_state_publisher",
                parameters=joint_state_parameters,
                output="screen",
            )
        )

    nodes.append(
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[robot_description],
            output="screen",
        )
    )

    if _is_true(use_rviz):
        nodes.append(
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                arguments=["-d", rviz_config],
                output="screen",
            )
        )

    return nodes


def generate_launch_description():
    default_model_path = PathJoinSubstitution(
        [FindPackageShare("silverhand_hand_model"), "urdf", "silverhand_hand.urdf.xacro"]
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "model",
                default_value=default_model_path,
                description="Absolute path to the gripper xacro file.",
            ),
            DeclareLaunchArgument(
                "body_color",
                default_value="0.0 0.15 0.85 1",
                description="RGBA color for the gripper body.",
            ),
            DeclareLaunchArgument(
                "finger_color",
                default_value="0.85 0.85 0.88 1",
                description="RGBA color for the gripper fingers.",
            ),
            DeclareLaunchArgument(
                "use_joint_state_gui",
                default_value="false",
                description="Launch joint_state_publisher_gui instead of joint_state_publisher.",
            ),
            DeclareLaunchArgument(
                "use_rviz",
                default_value="true",
                description="Launch RViz together with the model publishers.",
            ),
            OpaqueFunction(function=_launch_setup),
        ]
    )
