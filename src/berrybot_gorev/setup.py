from glob import glob

from setuptools import find_packages, setup

package_name = "berrybot_gorev"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.xml")),
        ("share/" + package_name + "/config", glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Grup",
    maintainer_email="ogrenci@example.com",
    description="BSM450 vize: BerryBot depo turu",
    license="MIT",
    entry_points={
        "console_scripts": [
            "menzil_dugumu = berrybot_gorev.menzil_dugumu:main",
            "kurye = berrybot_gorev.kurye:main",
        ],
    },
)
