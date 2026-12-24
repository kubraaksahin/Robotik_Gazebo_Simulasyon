# Vize başlangıç paketi

Bu klasörde iki paket bulunur. İkisi de bilerek eksik bırakılmıştır ve grubunuzun görev belgesine göre tamamlanmalıdır.

| Paket | Hazır olanlar | Sizin ekleyecekleriniz |
|---|---|---|
| `berrybot_gorev` | node iskeletleri; iki giriş noktası tanımlanmış `setup.py`; boş launch dosyası; parametre adları yazılmış, değerleri boş bırakılmış parametre dosyası | node'ların kodu, launch dosyası, grup bilgilerinizdeki değerler |
| `berrybot_gorev_interfaces` | `CMakeLists.txt`, `package.xml` | `msg/` ve `srv/` dosyaları, `rosidl_generate_interfaces` satırı |

BerryBot paketleri (`berrybot_description`, `berrybot_bringup`) bu zip'te yoktur; bu paketler URDF ve TF dersinde verilmiştir. Robot modeli, URDF ve TF quizinde grubunuzun kendi BerryBot'unu (ya da kendi robotunu) ölçerek düzenlediği modeldir. Bu iki paket çalışma alanındaki `src/` klasörüne, bu klasördeki iki paketin yanına kopyalanmalıdır. Dünya dosyası `berrybot_bringup/worlds/` klasörüne yazılmalıdır.

Paketler çalışma alanının kökünde şu komutlarla derlenmelidir:

```bash
colcon build
source install/setup.bash
```

Başlangıç paketi bu hâliyle de derlenir. Ancak arayüz paketine `msg/` ve `srv/` dosyaları eklenmeden node'lar arayüzleri içe aktaramaz ve `ModuleNotFoundError` hatası verir. Bu nedenle önce Soru 3 tamamlanmalıdır.
