# PUMP15 — Telegram hedef coinini erken sıralama araştırma planı

**Durum:** Ön kayıt / veri erişim denetimi bekliyor  
**Tarih:** 2026-12-05  
**Kaynak dal:** research/pump14-microstructure-sample  
**Ana strateji etkisi:** Yok. MEAFLOW72, PUMP12 ve PUMP13 değişmez.

## 1. Araştırma sorusu

Telegram'da önceden planlanan bir pump oturumunda, coin adı açıklanmadan önce, kanalın geçmiş pump hedefleri ve her aday coinin geçmiş piyasa özellikleri kullanılarak hedef coini üst sıralara taşıyabilir miyiz?

Bu, genel piyasadaki her pump'ı bulma modeli değildir. Yalnızca Telegram koordinasyonlu/planlı pump olayları için tamamlayıcı bir hedef-coin sıralama sistemi olabilir.

## 2. Veri envanteri ve indirme sınırı

- Hu et al. (SIGMOD 2023) public repository: https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency
- Küçük olay günlüğü: Data/Telegram/Labeled/PD_logs_cleaned.txt (75.476 byte); 1.335 satır, 1.003 Binance satırı, 96 Binance kanalı, 144 hedef coin, 2019-01-01–2022-01-18 UTC.
- Repo README 709 organize pump olayı raporluyor. Olay günlüğü, kanal/oturum/coin/borsa/zaman alanlarını sağlıyor.
- TargetCoinPrediction kodu ve özellik metadata'sı yaklaşık 13,77 MB. Tüm repo yaklaşık 1,036 GB; Telegram ham mesajları yaklaşık 884,5 MB. Bunlar indirilmeyecek.
- Hazır train/test arşivleri Google Drive'da listeleniyor; gerçek boyut ve erişim henüz doğrulanmadı. Bu kontrol yapılmadan indirme yok.
- PumpSense 2026 repo'sunun tam mesaj verisi yaklaşık 2,129 GB; tam veri indirmesi reddedildi. 3,85 MB küçük kanal alt kümesi ayrı bir veri denetiminde incelendi.

## 3. Önceden hesaplanan basit baseline

Aynı Telegram kanalındaki yalnızca önceki Binance pump hedeflerinin frekansına göre sıralama:

| Metrik | İsabet |
|---|---:|
| HR@1 | 2,32% (21/907) |
| HR@3 | 6,28% (57/907) |
| HR@5 | 8,71% (79/907) |
| HR@10 | 13,12% (119/907) |
| HR@20 | 18,52% (168/907) |

İlk kanal olayı geçmiş hedef içermediğinden 907 karar değerlendirildi. Bu yalnızca frekans baseline'ıdır; ML modeli değildir.

## 4. Özellikler

İlk model yalnızca karar anında bilinen verileri kullanacak:

1. Aday coin başına 1/3/6/12/24/36/48/60/72 saatlik geçmiş return, fiyat ve hacim.
2. Binance spot taker-buy base/quote hacmi; agresör buy/sell akışı.
3. Kanalın geçmiş hedef coin dizisi ve geçmiş olay özellikleri.
4. Gerekirse 3 gün önceki market cap / sosyal metrikler; ilk sürümde opsiyonel ve eksik veri denetimine bağlı.

Önceki çalışmanın 1m piyasa pencereleri pump zamanından 30 dakika önce bitiyor. İlk karşılaştırma aynı 30 dakika tamponu koruyacak; 15/60/180 dakika tamponları ayrı deney olarak ön kayda alınmadan test edilmeyecek.

## 5. Kritik sızıntı ve yeniden üretim düzeltmeleri

Hu kodunda zaman bazlı split var; ancak gen_feature.py mean/std normalizasyonunu split öncesinde pozitif ve negatif verinin tamamından hesaplıyor. Bu, test dağılım bilgisini eğitim ön işlemine taşır. Yeniden kurulumda:

- Train/validation/test kronolojik ayrılacak; aynı kanal+timestamp karar grubu tek split'te kalacak.
- Normalizasyon, eksik değer doldurma ve kategori/vocabulary eşlemeleri yalnızca train üzerinde fit edilecek.
- Test zamanında yalnızca daha önce gözlenmiş kanal olayları sequence'e girecek.
- Aday coin listesi, ilgili tarih ve borsada gerçekten listeli olan coinlerden oluşturulacak.
- Negatif adaylar hedef coin ile aynı karar anına bağlanacak; geleceğe bakarak seçilmeyecek.
- Mümkünse 72h özellik pencereleri çakışan örneklerde purge uygulanacak.
- Her model için seed ve dosya hash'leri kaydedilecek.

## 6. Değerlendirme

Birincil metrikler: HR@1, HR@3, HR@5, HR@10, MRR ve kanal bazında performans. Ayrıca test dönemi, kanal başına olay sayısı, aday coin sayısı, veri kapsamı ve yeni/önceden görülmemiş ticker oranı raporlanacak.

Karşılaştırmalar:
- Aynı kanalın geçmiş hedef frekansı baseline'ı.
- Basit geçmiş-sequence modeli.
- Piyasa özellikleri modeli.
- Sequence + piyasa özellikleri birleşik modeli.

Makaledeki HR@K sonuçları bizim veri/split/aday evrenimizle doğrudan kıyaslanmayacak. Başarı, yalnızca aynı test örneklerinde kendi baseline'ımızı geçmesiyle değerlendirilecek.

## 7. Ön kabul kapıları

- Train/test veri arşivlerinin boyutu ve erişimi netleşmeden büyük veri indirme yok.
- Önce küçük event log ve metadata ile aday evreni/olay eşleşmeleri denetlenecek.
- HR@K artışı yalnızca bir kanalda veya tek bir coin ailesinde yoğunlaşıyorsa genellenebilir başarı sayılmayacak.
- Model, gerçek piyasa +20% erken uyarısı değildir; önce Telegram hedef coin sıralamasında bağımsız OOS başarısı göstermelidir.
- Hiçbir model canlı alarm veya emir üretmeyecek.

## 8. Kaynaklar

- Hu et al., Sequence-Based Target Coin Prediction for Cryptocurrency Pump-and-Dump, ACM SIGMOD 2023: https://doi.org/10.1145/3588686
- Kod/veri: https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency
- PumpSense (ICBC 2026) mesaj-seviyesi tespit: https://doi.org/10.1109/icbc67748.2026.11575494
