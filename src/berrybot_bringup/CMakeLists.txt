cmake_minimum_required(VERSION 3.8)
project(berrybot_bringup)

find_package(ament_cmake REQUIRED)

# Bu pakette derlenecek kod yoktur; launch ve köprü ayarı, dünya ve RViz ayarı install/ altına kopyalanır.
install(
  DIRECTORY launch config worlds rviz
  DESTINATION share/${PROJECT_NAME}/
)

ament_package()
