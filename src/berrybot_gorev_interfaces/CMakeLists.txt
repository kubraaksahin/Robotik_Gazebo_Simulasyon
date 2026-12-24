# cmake_minimum_required(VERSION 3.8)
# project(berrybot_gorev_interfaces)

# find_package(ament_cmake REQUIRED)
# find_package(rosidl_default_generators REQUIRED)

# TODO (Soru 3): grubunuzun mesaj ve servis dosyalarını msg/ ve srv/ klasörlerine yazın. Ardından
# aşağıdaki satırları yorumdan çıkarın ve dosya adlarını kendi adlarınızla değiştirin.
# rosidl_generate_interfaces(${PROJECT_NAME}
#   "msg/<Mesaj>.msg"
#   "srv/<Servis>.srv"
# )

# ament_export_dependencies(rosidl_default_runtime)
# ament_package()
#--------------------------------------------Yeni Kodlar-----------------------------


cmake_minimum_required(VERSION 3.8)
project(berrybot_gorev_interfaces)

# Derleme için gerekli temel ROS 2 paketleri
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Soru 3: msg/ ve srv/ klasörlerine eklediğimiz mesaj ve servis dosyalarını
# ROS 2 arayüz üreticisine (rosidl) tanıtıyoruz.
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/TurDurumu.msg"
  "srv/GorevAta.srv"
)

# Bu arayüzlerin diğer paketler (berrybot_gorev) tarafından kullanılabilmesi için dışa aktar
ament_export_dependencies(rosidl_default_runtime)
ament_package()