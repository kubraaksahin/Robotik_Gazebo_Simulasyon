#!/usr/bin/env python3
"""BerryBot'un ölçülerini olculer.xacro'dan okur, türetilen değerleri yazar ve tutarlılıklarını denetler.

Betik ROS gerektirmez, yalnız Python'un standart kütüphanesini kullanır. Robot ölçülüp değerler
olculer.xacro'ya yazıldıktan sonra çalıştırılırsa geometri hataları paket derlenmeden fark edilir.

Çalışma alanının kökünden ya da başka bir ölçü dosyası verilerek çalıştırılabilir:
    python3 src/berrybot_description/araclar/olcu_denetle.py
    python3 olcu_denetle.py başka/olculer.xacro

Kurallarda base_link'in aks ortasında olduğu ve z ekseninin yukarı baktığı kabul edilir.
  1. Tekerlekler gövdeye gömülmez (iz_genisligi >= govde_en + teker_genislik).
  2. Sarhoş teker zemine değer; base_link'e göre z'si r_sarhoş - r_teker'dir.
  3. Sarhoş teker gövdenin altına sığar (2 r_sarhoş <= gövde taban yüksekliği).
  4. Ultrasonik sensör gövdenin önündedir (ultrasonik_x - boy/2 >= gövde ön yüzü).
  5. Ağırlık merkezi aks ile sarhoş teker arasındadır; robot ne öne ne arkaya devrilir.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

VARSAYILAN = Path(__file__).resolve().parents[1] / "urdf" / "olculer.xacro"
XACRO = "{http://www.ros.org/wiki/xacro}"


def oku(yol):
    kok = ET.parse(yol).getroot()
    d = {}
    for e in kok.iter(XACRO + "property"):
        deger = e.get("value")
        if deger is not None and re.fullmatch(r"-?\d+(\.\d+)?", deger.strip()):
            d[e.get("name")] = float(deger)
    return d


def kutu_I(m, x, y, z):
    return (m / 12 * (y * y + z * z), m / 12 * (x * x + z * z), m / 12 * (x * x + y * y))


def silindir_I(m, r, l):
    return (m / 12 * (3 * r * r + l * l), m / 12 * (3 * r * r + l * l), m / 2 * r * r)


def kure_I(m, r):
    return (0.4 * m * r * r,) * 3


def main():
    yol = Path(sys.argv[1]) if len(sys.argv) > 1 else VARSAYILAN
    p = oku(yol)
    gerekli = ["teker_yaricap", "teker_genislik", "iz_genisligi", "govde_boy", "govde_en", "govde_yukseklik",
               "govde_x", "govde_taban_yukseklik", "sarhos_yaricap", "sarhos_x", "ultrasonik_x",
               "ultrasonik_yukseklik", "ultrasonik_boy", "ultrasonik_en", "ultrasonik_kalinlik",
               "govde_kutle", "teker_kutle", "sarhos_kutle", "ultrasonik_kutle"]
    eksik = [g for g in gerekli if g not in p]
    if eksik:
        raise SystemExit("eksik özellik: " + ", ".join(eksik))
    r, b = p["teker_yaricap"], p["iz_genisligi"]
    aks = r
    govde_z = p["govde_taban_yukseklik"] + p["govde_yukseklik"] / 2 - aks
    sarhos_z = p["sarhos_yaricap"] - aks
    ult_z = p["ultrasonik_yukseklik"] - aks

    print(f"Dosya: {yol}")
    print("Türetilen konumlar (base_link'e göre, m):")
    print(f"  base_joint z (aks yüksekliği)   = {aks:+.4f}")
    print(f"  tekerlekler y                   = ±{b / 2:.4f}")
    print(f"  gövde merkezi (x, z)            = ({p['govde_x']:+.4f}, {govde_z:+.4f})")
    print(f"  sarhoş teker (x, z)             = ({p['sarhos_x']:+.4f}, {sarhos_z:+.4f})")
    print(f"  ultrasonik (x, z)               = ({p['ultrasonik_x']:+.4f}, {ult_z:+.4f})")

    print("Eylemsizlik (kg·m², Ixx Iyy Izz; silindir kendi ekseninde):")
    for ad, I in [("gövde", kutu_I(p["govde_kutle"], p["govde_boy"], p["govde_en"], p["govde_yukseklik"])),
                  ("teker", silindir_I(p["teker_kutle"], r, p["teker_genislik"])),
                  ("sarhoş", kure_I(p["sarhos_kutle"], p["sarhos_yaricap"])),
                  ("ultrasonik", kutu_I(p["ultrasonik_kutle"], p["ultrasonik_boy"], p["ultrasonik_en"],
                                        p["ultrasonik_kalinlik"]))]:
        print(f"  {ad:10} " + "  ".join(f"{v:.3e}" for v in I))

    kutleler = [(p["govde_kutle"], p["govde_x"]), (2 * p["teker_kutle"], 0.0),
                (p["sarhos_kutle"], p["sarhos_x"]), (p["ultrasonik_kutle"], p["ultrasonik_x"])]
    M = sum(m for m, _ in kutleler)
    x_ag = sum(m * x for m, x in kutleler) / M
    print(f"Toplam kütle {M:.3f} kg, ağırlık merkezi x = {x_ag:+.4f} m (aks 0, sarhoş teker {p['sarhos_x']:+.4f})")

    sorun = 0

    def kural(ad, kosul, aciklama):
        nonlocal sorun
        print(f"  [{'tamam' if kosul else 'SORUN'}] {ad}: {aciklama}")
        sorun += not kosul

    print("Kurallar:")
    kural("tekerlek-gövde", b >= p["govde_en"] + p["teker_genislik"] - 1e-9,
          f"iz {b:.3f} >= gövde eni + teker eni {p['govde_en'] + p['teker_genislik']:.3f}")
    kural("sarhoş zeminde", abs((aks + sarhos_z) - p["sarhos_yaricap"]) < 1e-9,
          f"sarhoş merkezi zeminden {aks + sarhos_z:.4f} = r_sarhoş {p['sarhos_yaricap']:.4f}")
    kural("sarhoş gövde altında", 2 * p["sarhos_yaricap"] <= p["govde_taban_yukseklik"] + 1e-9,
          f"2 r_sarhoş {2 * p['sarhos_yaricap']:.3f} <= taban {p['govde_taban_yukseklik']:.3f}")
    on_yuz = p["govde_x"] + p["govde_boy"] / 2
    kural("ultrasonik önde", p["ultrasonik_x"] - p["ultrasonik_boy"] / 2 >= on_yuz - 1e-9,
          f"sensör arka yüzü {p['ultrasonik_x'] - p['ultrasonik_boy'] / 2:.4f} >= gövde önü {on_yuz:.4f}")
    kural("devrilmez", 0.0 < x_ag < p["sarhos_x"],
          f"0 < x_ağırlık {x_ag:.4f} < sarhoş {p['sarhos_x']:.4f}")
    print(f"Sonuç: {'bütün kurallar tamam' if not sorun else f'{sorun} kural sağlanmadı'}")

    # Aynı /cmd_vel komutunun sağ ve sol tekerlekte hangi hızlara karşılık geldiği bir örnekle gösterilir.
    v, w = 0.2, 1.0
    v_sag, v_sol = v + w * b / 2, v - w * b / 2
    print(f"Örnek /cmd_vel v = {v} m/s, ω = {w} rad/s: v_sağ = {v_sag:.3f}, v_sol = {v_sol:.3f} m/s; "
          f"ω_sağ = {v_sag / r:.2f}, ω_sol = {v_sol / r:.2f} rad/s; dönüş yarıçapı v/ω = {v / w:.2f} m")
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main())
