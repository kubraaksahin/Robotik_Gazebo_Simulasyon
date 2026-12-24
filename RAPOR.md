# Terminalde bu kodları çalıştırdım;
#


# BerryBot Otonom Kurye Görevi Raporu (G10)

## 1. Kullanılan Sistem ve Parametreler
- **ROS 2 Dağıtımı:** Jazzy
- **Dünya:** `yesilirmak_5h.sdf`
- **Robot Modeli:** `bb_flamingo`
- **İstasyon Sırası:** C → B → A → S (0, 0)
- **Robot Ölçüleri (`olculer.xacro`):** `teker_yaricap = 0.030 m`, `iz_genisligi = 0.135 m`, `ultrasonik_x = 0.125 m`
- **Görev Parametreleri (`gorev.yaml`):** `istasyon_x = [0.6, 0.95, 1.65]`, `istasyon_y = [-0.55, 0.6, -0.3]`, `v_max = 0.1 m/s`, `w_max = 0.8 rad/s`, `varis_toleransi = 0.06 m`, `yon_toleransi_derece = 3.0°`, `bekleme_suresi = 2.0 s`, `durma_mesafesi = 0.12 m`, `yavaslama_mesafesi = 0.32 m`, `durum_hz = 5.0 Hz`

## 2. Tekerlek Açısal Hız Hesapları
Diferansiyel sürüş kinematiği $\omega_{\text{teker}} = (v \pm \omega \cdot L / 2) / r$ kullanılarak hesaplanmıştır. Düz gidişte ($v = 0.1\text{ m/s}$, $\omega = 0$) her iki tekerlek $3.333\text{ rad/s}$ ile döner. Yerinde dönüşte ($v = 0$, $\omega = 0.8\text{ rad/s}$) sağ tekerlek $+1.800\text{ rad/s}$, sol tekerlek $-1.800\text{ rad/s}$ açısal hız alır.

## 3. Tam Tur Kaydı (`ros2 bag`)
Kayıt `launch` işleminden önce çalışma alanı kökünde başlatılmış ve turun ortasında `engel.sdf` ile engel testi yapılarak tamamlanmıştır.

- **Kayıt klasörü / dosyası:** `kayit` (`kayit_0.mcap`, `mcap`)
- **Dosya boyutu:** 3.5 MiB
- **Toplam süre:** 95.05 s (`95.049437120 s`)
- **Toplam mesaj sayısı:** 9076

| Topic | Mesaj Tipi | Mesaj Sayısı |
| :--- | :--- | :---: |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 1578 |
| `/odom` | `nav_msgs/msg/Odometry` | 3946 |
| `/range` | `sensor_msgs/msg/Range` | 1579 |
| `/tur_durumu` | `berrybot_gorev_interfaces/msg/TurDurumu` | 394 |
| `/ultrasonik/scan` | `sensor_msgs/msg/LaserScan` | 1579 |

## 4. Pano Ölçümleri ve Değerlendirme
Beklenen pano mesafeleri, istasyon merkezi ile pano ön yüzü arasındaki mesafeden pano yarı kalınlığı (`0.01 m`) ve `ultrasonik_x` (`0.125 m`) çıkarılarak bulunmuştur (`pano_a`: `0.295 m`, `pano_b`: `0.275 m`, `pano_c`: `0.375 m`). Kayıtta ölçülen değerler (`A`: `0.359 m`, `B`: `0.316 m`, `C`: `0.360 m`) beklenen değerlere oldukça yakındır; aradaki birkaç santimetrelik fark, robotun `varis_toleransi` (`0.06 m`) içinde durmasından ve `yon_toleransi_derece` (`3.0°`) kaynaklı küçük açı sapmalarından kaynaklanmaktadır.

## 5. Engel Testi ve `durma_min` Analizi
Tur sırasında robotun yolu üzerine `engel.sdf` (`0.1 m`) eklendiğinde robot durmuş, kutu kaldırıldıktan sonra görevine devam etmiştir. Kayıttaki en küçük `/range` değeri `0.086 m` olup `durma_mesafesi` (`0.120 m`) değerinden `0.034 m` daha düşüktür; bu fark, engelin doğrudan robotun önüne eklenmesi, sensörün örnekleme aralığı ve fren komutu verildiği andaki robotun eylemsizliğinden kaynaklanmaktadır.

## 6. Karşılaşılan Sorunlar ve Çözümleri
- `berrybot.urdf.xacro` içindeki robot adı `bb_flamingo` yapılarak `gazebo_kopru.yaml` ile eşleştirildi.
- `kurye` düğümünde `durum_hz` parametresi `DOUBLE` tipine (`5.0`) çekildi.

teker_vmax: 3.333
teker_wmax_sag: 1.800
teker_wmax_sol: -1.800
pano_beklenen: A 0.295 B 0.275 C 0.375
pano_olculen: A 0.359 B 0.316 C 0.360
durma_min: 0.086