# PUMP14 — Düzeltilmiş dakika-onset olay/kontrol analizi (2026-12-05)

## Veri ve deney kapsamı

- Kaynak: Binance USD-M Futures günlük aggTrades; FUSDT, LPTUSDT, PORTALUSDT, ZEREBROUSDT.
- Maliyet kapısı: 50 MB.
- Tam 8+8 aday örneklemin 64 arşivi HEAD denetiminde 143.676.998 byte (143,677 MB) çıktı; indirme yapılmadı.
- Özellik değerlerine bakılmadan her sembolden en düşük arşiv maliyetli bir çift seçildi. Aktif 4 olay + 4 kontrol için 32 günlük arşiv 49.621.858 byte (49,622 MB) tuttu.
- Run 47541951755, Artifact 15941269218: 32/32 arşiv indirildi; her gerçek boyut HEAD Content-Length ile eşleşti; SHA-256 üretildi. Artifact 51.954.185 byte, 90 gün saklama.
- Yeni indirme yapılmadan, aynı artifact tekrar kullanılarak düzeltilmiş analiz çalıştırıldı: Run 47542747681, Artifact 15942485824 (17.978 byte; 90 gün).

## Kritik zaman hizalama düzeltmesi

Saatlik panelin zaman etiketi mumun kapanış zamanıdır. Önceki analiz dakikalık eşik geçişini saatlik zaman etiketinden SONRA aradığı için geçişi kaçırıp sonraki tekrar geçişi yakalıyor, olay sonrasındaki fiyat hareketini yanlışlıkla olay öncesi özelliklere katıyordu. Bu nedenle önceki PUMP14 ilk analiz çıktısı geçersizdir ve kullanılmamalıdır.

Düzeltme:
1. Olay referansı, saatlik etiket zamanından 24 saat önceki kapanış.
2. İlk dakika yüksek fiyat geçişi, saatlik etiket zamanından önceki 24 saat içinde aranır.
3. Geçişin ilk kez saatlik etiketin hemen önceki 60 dakikasında olması zorunludur.
4. Kontrol, kendi referans kapanışından sonraki 48 saat boyunca ve kontrol etiketinden önceki 24 saat boyunca aynı +20% eşiğini hiç aşmamalıdır.
5. Kontrol karar zamanı, olayın saatlik etiket-kapanışından gerçek dakika-onset'e kadar geçen süre kadar geriye hizalanır.
6. Özellik pencereleri gerçek dakika-onset'ten önce biter; karar anı ile olay onset arasındaki dakika farkı gerçek lead time olarak raporlanır.

## Olay-kontrol doğrulaması

| Coin | Saatlik etiket zamanı | Gerçek ilk +20% dakika-onset | Etiket/onset farkı | Kontrol karar zamanı | Durum |
|---|---|---|---:|---|---|
| FUS | 2026-09-18 16:00 UTC | 2026-09-18 15:08 UTC | 52 dk | 2026-08-22 05:08 UTC | Geçerli |
| LPT | 2026-10-10 07:00 UTC | 2026-10-10 06:22 UTC | 38 dk | 2026-10-06 09:22 UTC | Geçerli |
| PORTAL | 2026-04-18 06:00 UTC | 2026-04-18 05:38 UTC | 22 dk | 2026-05-07 07:38 UTC | Geçerli |
| ZEREBRO | 2026-04-16 07:00 UTC | 2026-04-16 06:42 UTC | 18 dk | — | Kontrol geçersiz |

ZEREBRO kontrolü, 2026-04-10 08:01 UTC'de kendi 24 saatlik referansına göre +20% eşiğini daha önce aştığı için dışlandı. Böylece 4 aday eşleşmeden 3 geçerli eşleşme kaldı.

## Onset öncesi 6 saatlik akış karşılaştırması

Rush proxy: aynı milisaniye ve aynı agresör yönünde en az iki aggTrade satırının quote hacmi. Orijinal emir ID'si olmadığı için bu, gerçek emir kümesi değil vekil ölçüdür.

| Coin | 6h agresör buy imbalance (olay) | Kontrol | 6h rush imbalance (olay) | Kontrol |
|---|---:|---:|---:|---:|
| FUS | +10,54% | -3,20% | +11,80% | -7,48% |
| LPT | +5,80% | +3,31% | +17,94% | +4,10% |
| PORTAL | -5,51% | -4,20% | -3,07% | -3,85% |

Rush imbalance farkı FUS ve LPT'de pozitif, PORTAL'da neredeyse sıfır/ters yönde. Tek bir yön tüm coinlerde çalışmıyor.

## Erken karar-zamanı testi: keşif hipotezi

Aday: 3 saatlik lookback içinde rush imbalance >= +8%. Bu eşik mevcut küçük örneklemden sonra keşif amacıyla seçildi; önceden kayıtlı veya doğrulanmış üretim kuralı değildir.

| Gerçek onset'e kalan süre | Olaylarda alarm | Kontrollerde alarm |
|---:|---:|---:|
| 15 dk | 2/3 | 0/3 |
| 30 dk | 2/3 | 0/3 |
| 60 dk | 2/3 | 0/3 |
| 180 dk | 1/3 | 0/3 |
| 360 dk | 0/3 | 1/3 |
| 720 dk | 2/3 | 1/3 |

60 dakika öncesi 2/3 olay ve 0/3 kontrol sonucu umut verici bir keşif işaretidir; fakat yalnızca üç bağımsız eşleşme vardır. Fisher exact tek yönlü p-değeri 0,20; istatistiksel kanıt değildir. Aynı eşik 360 ve 720 dakika ufuklarında kararlı değildir. Bu nedenle 6–12 saat erken uyarı başarısı iddia edilemez.

## Karar

**INCONCLUSIVE — küçük örneklemde sınanmaya değer bir aday var, fakat genellenebilir erken sinyal kanıtı yok.**

- PUMP14'ün ilk, zaman hizalaması hatalı analizi geçersiz sayıldı.
- Düzeltilmiş analiz 3/4 geçerli eşleşme üzerinde çalıştı.
- 3h rush imbalance >=8% kuralı 15–60 dakika önce 2/3 olay ve 0/3 kontrol gösterdi; p=0,20 ve n=3 nedeniyle üretime alınmayacak.
- Sonraki test, aynı kuralı değiştirmeden bağımsız olay/kontrol örnekleminde ve tüm zamanlarda rolling snapshot olarak doğrulamalı; sembol başına bir örneklemin ötesine geçmeli.
- MEAFLOW72 ana stratejisi, PUMP12 ve PUMP13 değişmedi.

## Kod ve artifact indeksi

- Analiz betiği: research/pump14_event_control_analyze.py
- Yeniden işleme workflow'u: .github/workflows/pump14-reprocess-existing.yml
- Ham veri workflow'u: .github/workflows/pump14-event-control.yml (yalnızca elle çalıştırılır; doğru analiz betiğini çağırır)
- Ham veri koşusu: https://github.com/MeaAi/mea/actions/runs/47541951755
- Düzeltilmiş analiz koşusu: https://github.com/MeaAi/mea/actions/runs/47542747681
