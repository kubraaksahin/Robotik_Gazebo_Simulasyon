#!/usr/bin/env python3
"""Menzil node'u (Soru 4).

Node, Gazebo'daki beş ışınlı taramayı tek bir HC-SR04 okumasına dönüştürür. Köprüden gelen
/ultrasonik/scan topic'ine (sensor_msgs/msg/LaserScan) abone olur ve /range topic'ine
sensor_msgs/msg/Range mesajı yayınlar; gerçek robotta da topic'in adı ve tipi aynıdır.
min_menzil, max_menzil ve gorus_acisi parametrelerinin değerleri config/gorev.yaml dosyasından gelir.

Görev belgesindeki REP 117 kuralı uygulanmalıdır: bir ışın min_menzil'in altındaysa -inf, aralıkta hiç ışın yoksa +inf yayınlanır.
"""


import math  # noqa: F401  (math.inf için gerekir)
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data  # köprüden gelen topic'lere bu profille abone olunmalıdır
from sensor_msgs.msg import LaserScan, Range  # noqa: F401

"""LaserScan (/ultrasonik/scan) mesajlarını REP 117 kurallarına göre
    Range (/range) mesajına dönüştüren düğüm.
    """
class MenzilDugumu(Node):
    def __init__(self):
        super().__init__("menzil_dugumu")
        self.declare_parameter("min_menzil", 0.02)
        self.declare_parameter("max_menzil", 2.0)
        self.declare_parameter("gorus_acisi", 0.2618)

        # Parametre değerlerini okuyoruz
        self.gorus_acisi = float(self.get_parameter('gorus_acisi').value)
        self.min_menzil = float(self.get_parameter('min_menzil').value)
        self.max_menzil = float(self.get_parameter('max_menzil').value)

        # Yayıncı: /range topic'ine sensor_msgs/msg/Range yayınlar
        self.range_pub = self.create_publisher(Range, '/range', 10)

        # Abone: Köprüden gelen /ultrasonik/scan topic'ine
        # qos_profile_sensor_data profiliyle abone olunur
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/ultrasonik/scan',
            self.scan_callback,
            qos_profile_sensor_data,
        )

    def scan_callback(self, msg: LaserScan):
            """Gelen LaserScan mesajındaki 5 ışını REP 117'ye göre işleyip Range yayınlar."""
            range_msg = Range()

            # Başlık, gelen tarama mesajınınkiyle birebir aynı olmalı
            range_msg.header = msg.header
            range_msg.radiation_type = Range.ULTRASOUND
            range_msg.field_of_view = self.gorus_acisi
            range_msg.min_range = self.min_menzil
            range_msg.max_range = self.max_menzil

            # NaN veya sonsuz olmayan sonlu ışınları ve aralık içi ışınları ayır
            cok_yakin_var = False
            gecerli_isinlar = []

            for r in msg.ranges:
                # NaN ve inf değerlerini atla
                if not math.isfinite(r):
                    continue

                # Bir ışın bile min_menzil'in altındaysa sonuç -inf olur
                if r < self.min_menzil:
                    cok_yakin_var = True
                    break

                # [min_menzil, max_menzil] aralığındaki ışınları topla
                if self.min_menzil <= r <= self.max_menzil:
                    gecerli_isinlar.append(r)

            # REP 117 değer ataması
            if cok_yakin_var:
                range_msg.range = -float('inf')
            elif gecerli_isinlar:
                range_msg.range = float(min(gecerli_isinlar))
            else:
                range_msg.range = float('inf')

            self.range_pub.publish(range_msg)

def main(args=None):
    rclpy.init(args=args)
    node = MenzilDugumu()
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
