cmake_minimum_required(VERSION 3.8)
project(berrybot_description)

find_package(ament_cmake REQUIRED)

# Bu pakette derlenecek kod yoktur; dosyalar yalnız install/ altına kopyalanır.
# Pakete yeni bir klasör (örneğin meshes) eklenirse bu listeye de yazılmalıdır.
install(
  DIRECTORY urdf launch rviz
  DESTINATION share/${PROJECT_NAME}/
)

ament_package()
