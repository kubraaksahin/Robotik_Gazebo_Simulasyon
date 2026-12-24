#!/usr/bin/env python3
"""Kurye node'u (Soru 5).

Node, BerryBot'u istasyonlara sırayla götürür, her istasyonda panoya olan uzaklığı ölçer ve turun
sonunda başlangıç noktasına döner.

/odom (nav_msgs/msg/Odometry) ve /range (sensor_msgs/msg/Range) topic'lerine abone olur. /cmd_vel'e
(geometry_msgs/msg/Twist) 20 Hz'de, durum topic'ine ise grubunuzun mesaj tipiyle grup bilgilerindeki
hızda yayınlar. Rota servisinin tipi ve adı grup bilgilerinde verilmiştir. Parametreler aşağıda
bildirilmiştir; değerleri config/gorev.yaml dosyasından gelir.

Durum alanına aşağıdaki sözcükler yazılmalıdır:
  bekliyor → yolda ⇄ engel → hizalaniyor → olcuyor → yolda … → (başlangıçta) bitti
"""
# TODO: gereken mesaj ve servis tiplerini içe aktarın (Twist, Odometry, Range, grubunuzun arayüzleri
#       ve SetParametersResult).
import math  # noqa: F401
import statistics

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data  # noqa: F401  /odom köprüden, /range menzil node'undan gelir; ikisine de bu profille abone olunmalıdır.
from rcl_interfaces.msg import SetParametersResult

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Range

# Grup arayüzleri
from berrybot_gorev_interfaces.msg import TurDurumu
from berrybot_gorev_interfaces.srv import GorevAta

def aci_normalize(aci: float) -> float:
    """Açıyı [-pi, pi] aralığına getirir."""
    return math.atan2(math.sin(aci), math.cos(aci))



class Kurye(Node):
    def __init__(self):
        super().__init__("kurye")
        # Her istasyonun adı, x'i, y'si ve pano yönü ayrı listelerde aynı sırayla verilir.
        # Başlangıç noktası (S) bu listelere yazılmaz.
        self.declare_parameter("istasyon_adlari", ["A", "B", "C"])
        self.declare_parameter("istasyon_x", [0.6, 0.95, 1.65])
        self.declare_parameter("istasyon_y", [-0.55, 0.6, -0.3])
        self.declare_parameter("pano_yon_derece", [-90.0, 90.0, 90.0])
        self.declare_parameter("istasyon_sirasi", ["C", "B", "A"])
        self.declare_parameter("v_max", 0.1)
        self.declare_parameter("v_ust_sinir", 0.2)
        self.declare_parameter("w_max", 0.8)
        self.declare_parameter("varis_toleransi", 0.06)
        self.declare_parameter("yon_toleransi_derece", 3.0)
        self.declare_parameter("bekleme_suresi", 2.0)
        self.declare_parameter("durma_mesafesi", 0.12)
        self.declare_parameter("yavaslama_mesafesi", 0.32)
        self.declare_parameter("durum_hz", 5.0)
        # TODO: abonelikleri, yayıncıları, servisi, parametre callback'ini ve iki zamanlayıcıyı kurun
        #       (denetim döngüsü 20 Hz'de, durum yayını durum_hz hızında çalışır).

    # TODO: odometri callback'i. Yaw açısı kuaterniyondan atan2(2(w·z + x·y), 1 − 2(y² + z²)) ile bulunur.
    # TODO: menzil callback'i. Gelen değer +inf ya da -inf olabilir.
    # TODO: denetim döngüsü (durum makinesi) ve /cmd_vel yayını.
    # TODO: durum mesajının yayınlanması.
    # TODO: rota servisi. Yanıt, rotanın kabul edilip edilmediğini ve gerekçesini bildirir.
    # TODO: v_max değişikliğini doğrulayan parametre callback'i.

        adlar = list(self.get_parameter("istasyon_adlari").value)
        xs = list(self.get_parameter("istasyon_x").value)
        ys = list(self.get_parameter("istasyon_y").value)
        yonler = list(self.get_parameter("pano_yon_derece").value)

        self.istasyonlar = {}
        for ad, x, y, yon_deg in zip(adlar, xs, ys, yonler):
            self.istasyonlar[ad] = (float(x), float(y), math.radians(float(yon_deg)))

        self.v_max = float(self.get_parameter("v_max").value)
        self.v_ust_sinir = float(self.get_parameter("v_ust_sinir").value)
        self.w_max = float(self.get_parameter("w_max").value)
        self.varis_toleransi = float(self.get_parameter("varis_toleransi").value)
        self.yon_toleransi = math.radians(float(self.get_parameter("yon_toleransi_derece").value))
        self.bekleme_suresi = float(self.get_parameter("bekleme_suresi").value)
        self.durma_mesafesi = float(self.get_parameter("durma_mesafesi").value)
        self.yavaslama_mesafesi = float(self.get_parameter("yavaslama_mesafesi").value)
        self.durum_hz = float(self.get_parameter("durum_hz").value)

        # Rota ve Durum Değişkenleri 
        self.rota = list(self.get_parameter("istasyon_sirasi").value)
        self.hedef_indeks = 0
        self.s_donus = False  # True ise başlangıç noktası S(0,0)'a döner

        self.odom_geldi = False
        self.range_geldi = False
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.menzil = float("inf")

        self.durum = "bekliyor"
        self.teslim_sayisi = 0
        self.pano_okumasi = float("nan")
        self.bekleme_baslangic = None
        self.olcum_degerleri = []

        # Yayıncılar
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10) # (robota hız komutu yayınlar)
        self.durum_pub = self.create_publisher(TurDurumu, "/tur_durumu", 10) # (robootun o anki durumunu verir)

        # Abonelikler (qos_profile_sensor_data ile) 
        self.odom_sub = self.create_subscription(
            Odometry, "/odom", self.odom_callback, qos_profile_sensor_data
        )
        self.range_sub = self.create_subscription(
            Range, "/range", self.range_callback, qos_profile_sensor_data
        )

        # Servis (GorevAta)
        self.gorev_srv = self.create_service(GorevAta, "/gorev_ata", self.gorev_callback)

        # Dinamik Parametre Callback (Soru 5g)
        self.add_on_set_parameters_callback(self.parametre_callback)

        # Zamanlayıcılar 
        # Denetim döngüsü: 20 Hz (0.05 s)
        self.create_timer(0.05, self.denetim_dongusu)
        # Durum mesajı yayını: durum_hz hızında
        durum_periyot = 1.0 / self.durum_hz if self.durum_hz > 0 else 0.5
        self.create_timer(durum_periyot, self.durum_yayinla)

    def odom_callback(self, msg: Odometry):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        # Kuaterniyondan yaw açısı hesabı
        self.yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z),
        )
        self.odom_geldi = True

    def range_callback(self, msg: Range):
        self.menzil = msg.range
        self.range_geldi = True
        # Ölçüm aşamasındaysak geçerli menzil değerlerini biriktir
        if self.durum == "olcuyor":
            if math.isfinite(msg.range):
                self.olcum_degerleri.append(msg.range)

    def parametre_callback(self, params):
        """(g) 0 < v_max <= v_ust_sinir değilse değişikliği reddeder."""
        for p in params:
            if p.name == "v_max":
                yeni_v = float(p.value)
                if 0.0 < yeni_v <= self.v_ust_sinir:
                    self.v_max = yeni_v
                    return SetParametersResult(successful=True)
                else:
                    return SetParametersResult(
                        successful=False,
                        reason=f"v_max (0, {self.v_ust_sinir}] araliginda olmali",
                    )
        return SetParametersResult(successful=True)

    def gorev_callback(self, request, response):
        """(f) Yeni rota servisi: bos / bilinmeyen / tamam kontrolü."""
        yeni_liste = list(request.istasyonlar)

        if len(yeni_liste) == 0:
            response.kabul = False
            response.gerekce = "bos"
            return response

        for ad in yeni_liste:
            if ad not in self.istasyonlar:
                response.kabul = False
                response.gerekce = "bilinmeyen"
                return response

        # Liste geçerli -> hemen yeni rotaya geç
        self.rota = yeni_liste
        self.hedef_indeks = 0
        self.s_donus = False
        self.bekleme_baslangic = None
        self.olcum_degerleri = []
        self.durum = "yolda" if (self.odom_geldi and self.range_geldi) else "bekliyor"

        response.kabul = True
        response.gerekce = "tamam"
        return response

    def aktif_hedef(self):
        # Şu anki hedefi (ad, x, y, pano_yon_rad) olarak döndürür.
        if self.s_donus:
            return ("", 0.0, 0.0, 0.0)  # S(0, 0), +x yönü (0 rad)
        if self.hedef_indeks < len(self.rota):
            ad = self.rota[self.hedef_indeks]
            x, y, yon = self.istasyonlar[ad]
            return (ad, x, y, yon)
        return None

    def denetim_dongusu(self):
        cmd = Twist()

        # İlk /odom ve /range gelmeden başlama
        if not (self.odom_geldi and self.range_geldi):
            self.durum = "bekliyor"
            self.cmd_pub.publish(cmd)
            return

        hedef = self.aktif_hedef()
        if hedef is None:
            self.durum = "bitti"
            self.cmd_pub.publish(cmd)
            return

        ad, hx, hy, hyon = hedef
        dx = hx - self.x
        dy = hy - self.y
        mesafe = math.hypot(dx, dy)

        # 1. Bekleme / Ölçüm durumu
        if self.durum == "olcuyor":
            simdi = self.get_clock().now().nanoseconds / 1e9
            if (simdi - self.bekleme_baslangic) >= self.bekleme_suresi:
                if self.olcum_degerleri:
                    self.pano_okumasi = float(statistics.median(self.olcum_degerleri))
                self.teslim_sayisi += 1
                self.hedef_indeks += 1
                self.olcum_degerleri = []
                self.bekleme_baslangic = None
                if self.hedef_indeks >= len(self.rota):
                    self.s_donus = True
                self.durum = "yolda"
            self.cmd_pub.publish(cmd)
            return

        # 2. Hedefe varıldıysa -> Hizalanma (pano yönü veya S'de +x yönü)
        if self.durum == "hizalaniyor" or mesafe < self.varis_toleransi:
            hata_yon = aci_normalize(hyon - self.yaw)
            if abs(hata_yon) <= self.yon_toleransi:
                # Hizalanma tamam
                if self.s_donus:
                    self.durum = "bitti"
                else:
                    self.durum = "olcuyor"
                    self.bekleme_baslangic = self.get_clock().now().nanoseconds / 1e9
                    self.olcum_degerleri = []
                self.cmd_pub.publish(cmd)
                return
            else:
                self.durum = "hizalaniyor"
                w = 1.5 * hata_yon
                cmd.angular.z = max(-self.w_max, min(self.w_max, w))
                self.cmd_pub.publish(cmd)
                return

        # 3. Hedefe sürüş (P denetim)
        hedef_aci = math.atan2(dy, dx)
        aci_hata = aci_normalize(hedef_aci - self.yaw)

        # Açısal hız hesabı
        w = 1.8 * aci_hata
        cmd.angular.z = max(-self.w_max, min(self.w_max, w))

        # Açı farkı 30 dereceden büyükse yerinde dön
        if abs(aci_hata) > math.radians(30.0):
            cmd.linear.x = 0.0
            self.durum = "yolda"
        else:
            # İleri hız (P denetim)
            # hedefe yaklaştıkça yumuşakça yavaşlar
            v = min(self.v_max, 0.5 * mesafe)

            # (d) Güvenlik / Engel kontrolü (-inf engel anlamına gelir)
            m = self.menzil
            dd = self.durma_mesafesi
            dy_m = self.yavaslama_mesafesi

            if (m == -float("inf")) or (m < dd):
                v = 0.0
                self.durum = "engel"
            elif dd <= m < dy_m:
                carpan = (m - dd) / (dy_m - dd)
                v = max(0.02, v * carpan)
                self.durum = "yolda"
            else:
                self.durum = "yolda"

            cmd.linear.x = min(self.v_max, v)

        self.cmd_pub.publish(cmd)

    def durum_yayinla(self):
        # (e) TurDurumu mesajını durum_hz hızında yayınlar.
        msg = TurDurumu()
        msg.durum = self.durum
        hedef = self.aktif_hedef()
        if hedef is not None and self.durum != "bitti":
            msg.siradaki = hedef[0]  # S'ye dönerken "" olur
        else:
            msg.siradaki = ""
        msg.ugranan = self.teslim_sayisi
        msg.on_mesafe = float(self.menzil)
        msg.pano_okumasi = float(self.pano_okumasi)
        self.durum_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = Kurye()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        # ros2 launch ile başlatılan bir node'a Ctrl+C iki kez ulaşır (terminalden ve launch'tan).
        # Kapanış sırasında gelen ikinci sinyal hata izi yazdırmasın diye burada yakalanır.
        try:
            node.destroy_node()
            rclpy.try_shutdown()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
