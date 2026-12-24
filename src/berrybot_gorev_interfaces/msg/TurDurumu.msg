# G10 - Durum mesajı (topic: /tur_durumu, yayın hızı: 5 Hz)
# Sıralama ve veri tipleri görev belgesindekiyle birebir aynı olmalıdır.

string siradaki        # Gidilen veya ölçülen istasyonun adı (hedef yoksa "")
string durum           # Robotun anlık durumu: bekliyor, yolda, engel, hizalaniyor, olcuyor, bitti
uint32 ugranan         # Şu ana kadar tamamlanan (uğranan) istasyon sayısı
float32 on_mesafe      # Ultrasonik sensörden okunan anlık ön mesafe (metre)
float32 pano_okumasi   # İstasyondaki pano okuması (henüz ölçülmediyse NaN)