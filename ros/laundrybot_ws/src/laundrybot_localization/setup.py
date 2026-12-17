from setuptools import find_packages, setup

package_name = "laundrybot_localization"
nodes = ("dummy_encoder", "odometry_node", "aruco_localization", "aruco_detector", "route_recorder")

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/ekf.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Luv Gupta",
    maintainer_email="maintainer@example.invalid",
    description="Wheel odometry, marker localization and route recording.",
    license="Unspecified",
    extras_require={"test": ["pytest"]},
    entry_points={"console_scripts": [f"{node} = {package_name}.{node}:main" for node in nodes]},
)
