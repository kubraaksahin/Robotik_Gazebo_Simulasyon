# Robotik_Gazebo_Simulasyon
ROS 2 Jazzy ve Gazebo üzerinde çalışan bb_flamingo otonom kurye robotunun, bir depo ortamında (yesilirmak_5h.sdf) belirlenen sırayla istasyonlara uğrayıp ultrasonik sensörle pano mesafesi ölçtüğü, engellerde otomatik fren yapıp engel kalkınca devam ettiği ve başlangıç noktasına döndüğü simülasyon projesidir.
# Otonom Kurye Görevi 

Bu proje, **Bartın Üniversitesi BSM450 Robotik Sistemlere Giriş** dersi kapsamında geliştirilmiş ROS 2 Jazzy ve Gazebo tabanlı otonom kurye robotu simülasyonudur.

Robot (`bb_flamingo`), özel olarak modellenen depo ortamında (`yesilirmak_5h.sdf`) belirlenen sırayla istasyonlara uğrar, her istasyonda panoya dönerek ultrasonik sensör ile mesafe ölçümü yapar, yoluna çıkan engellerde güvenlik freni uygular ve başlangıç noktasına (`S (0, 0)`) geri döner.

---

## 🛠️ Kullanılan Teknolojiler ve Sistem Özellikleri

* **İşletim Sistemi:** Ubuntu 24.04.5 LTS (WSL2)
* **ROS 2 Dağıtımı:** Jazzy Jalisco
* **Simülasyon:** Gazebo Harmonic (`ros_gz_sim`)
* **Dil:** Python 3, XML (URDF/Xacro/SDF), YAML
* **Robot Modeli:** `bb_flamingo` (Diferansiyel sürüşlü)
* **Sensör:** HC-SR04 ultrasonik sensör simülasyonu (`LaserScan` → `sensor_msgs/Range`, REP 117 uyumlu)

---

## 📁 Proje Yapısı

```text
src/
├── berrybot_description/       # Robotun URDF/Xacro modeli ve fiziksel ölçüleri (olculer.xacro)
├── berrybot_bringup/           # Gazebo dünyası (yesilirmak_5h.sdf) ve köprü ayarları (gazebo_kopru.yaml)
├── berrybot_gorev_interfaces/  # Özel mesaj (TurDurumu.msg) ve servis (GorevAta.srv) tanımları
└── berrybot_gorev/             # menzil_dugumu, kurye düğümü, gorev.yaml, engel.sdf ve launch dosyası
```

---

## ⚙️ Robot ve Görev Parametreleri

* **Robot Ölçüleri (`olculer.xacro`):**
  * Tekerlek yarıçapı ($r$): `0.030 m`
  * İz genişliği ($L$): `0.135 m`
  * Ultrasonik sensör ofseti (`ultrasonik_x`): `0.125 m`
* **Varsayılan İstasyon Sırası:** `C → B → A → S (0, 0)`
* **İstasyon Koordinatları:**

| İstasyon | X (m) | Y (m) | Pano Yönü (°) | Pano Uzaklığı $d$ (m) |
| :---: | :---: | :---: | :---: | :---: |
| **A** | `0.60` | `-0.55` | `-90.0` | `0.42` |
| **B** | `0.95` | `0.60` | `90.0` | `0.40` |
| **C** | `1.65` | `-0.30` | `90.0` | `0.50` |

* **Kontrol & Güvenlik Parametreleri (`gorev.yaml`):**
  * `v_max`: `0.1 m/s` (`v_ust_sinir`: `0.2 m/s`)
  * `w_max`: `0.8 rad/s`
  * `varis_toleransi`: `0.06 m`
  * `yon_toleransi_derece`: `3.0°`
  * `bekleme_suresi`: `2.0 s`
  * `durma_mesafesi`: `0.12 m`
  * `yavaslama_mesafesi`: `0.32 m`
  * `durum_hz`: `5.0 Hz`

---

## 🚀 Kurulum ve Çalıştırma

### 1. Ortam Değişkenleri (Her yeni terminalde)
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=10
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
```

### 2. Derleme
```bash
cd ~/vize_ws
colcon build
source install/setup.bash
```

### 3. Tam Tur Kaydı Başlatma (Opsiyonel — Launch öncesinde)
```bash
ros2 bag record -o kayit /odom /range /ultrasonik/scan /cmd_vel /tur_durumu
```

### 4. Simülasyonu Başlatma
```bash
ros2 launch berrybot_gorev gorev.launch.xml
```

### 5. Engel Testi (Farklı bir terminalde)
```bash
ros2 run ros_gz_sim create -world yesilirmak_5h -name engel -file ~/vize_ws/src/berrybot_gorev/config/engel.sdf -x 0.9 -y -0.15 -z 0.075
```

---

## 🔧 Çalışma Anında Servis ve Parametre Kullanımı

* **Yeni rota atama (`/gorev_ata`):**
```bash
# Geçerli rota
ros2 service call /gorev_ata berrybot_gorev_interfaces/srv/GorevAta "{istasyonlar: ['A', 'C']}"

# Geçersiz rota (reddedilir)
ros2 service call /gorev_ata berrybot_gorev_interfaces/srv/GorevAta "{istasyonlar: ['X']}"
```

* **Hız parametresini canlı değiştirme:**
```bash
ros2 param set /kurye v_max 0.15
ros2 param get /kurye v_max
```
*(Not: `0 < v_max < 0.2` koşulu sağlanmazsa değişiklik reddedilir.)*

---

## 📊 Deneysel Sonuçlar (`ros2 bag` Analizi)

| Metrik | Değer |
| :--- | :--- |
| **Kayıt Süresi** | `95.05 s` |
| **Toplam Mesaj Sayısı** | `9076` |
| **Tekerlek Maks. Doğrusal Açısal Hızı (`teker_vmax`)** | `3.333 rad/s` |
| **Yerinde Dönüş Hızları (`teker_wmax_sag` / `sol`)** | `+1.800 / -1.800 rad/s` |
| **Beklenen Pano Mesafeleri** | A: `0.295 m`, B: `0.275 m`, C: `0.375 m` |
| **Ölçülen Pano Mesafeleri** | A: `0.359 m`, B: `0.316 m`, C: `0.360 m` |
| **Engel Testi Minimum Mesafe (`durma_min`)** | `0.086 m` |
