# PUMP45 — canlı tarayıcıda fiyat ve +20% olay-eşiği gösterimi (2026-12-06)

## Amaç
Kullanıcının canlı günlüklerde aday coinlerin son fiyatını ve ulaşması beklenen hedef fiyatı görme isteği. Önceki PUMP deneyleriyle karşılaştırma yapıldı; PUMP38/PUMP40 skorları canlıya terfi ettirilmedi ve PUMP32/PUMP33 holdout'ları kapalı tutuldu.

## Kritik hedef-fiyat ayrımı
PUMP32/PUMP33 doğal olay etiketi, karar anından sonraki 48 saat içinde maksimum fiyatın en az +20% olmasıdır. Mevcut doğrulanmış veri/etiketler, her sinyal için beklenen maksimum fiyatı veya hedefe ulaşma olasılığını kalibre eden bağımsız bir model sağlamaz. Bu nedenle bu sürüm:
- Son tamamlanmış 1m kapanışını mevcut fiyat vekili olarak gösterir.
- `current_price * 1.20` değerini `target_price_20pct` olarak gösterir.
- Bu alanı açıkça `event_threshold_not_forecast` olarak etiketler.
- Tahmin olasılığı, güven skoru veya beklenen getiri iddia etmez.
- Emir/işlem açmaz.

## Uygulama
- Dosya: `research/pump_live_signal_scanner_target.py`
- Test: `research/test_pump_live_signal_scanner_target.py`
- Binance USD-M Futures public REST; API anahtarı gerekmez.
- USDT perpetual evrenini exchangeInfo'dan keşfeder.
- 1m klines üzerinden 1080 tamamlanmış mumun sürekliliğini denetler; açık mumları kullanmaz.
- PUMP32 kapısı: 12h return >=1.15%; 3h return < 0.5*12h return; 18h recovery from low >=3%.
- Sinyal CSV'sine son kapanış, +20% olay-eşiği fiyatı, 48h etiket ufku ve kullanılan üç özellik yazılır. Tarama özeti ayrı CSV'ye yazılır.

## Test sonucu
- İki sentetik fonksiyon testi çalıştırıldı: aday üretimi/hedef eşiği hesabı ve yetersiz geçmişi reddetme.
- Sonuç: 2/2 PASS.
- Bu testler yazılım mantığı/CSV hedef aritmetiği içindir; gerçek piyasa hedef-fiyat tahmininin doğruluğunu test etmez.
- Gerçek piyasa taraması bu çalışma kapsamında çalıştırılmadı; dolayısıyla canlı API/gerçek sembol çıktısı iddia edilmiyor.

## PUMP32 model kanıtı
PUMP32 bağımsız holdout (10.145): 14 olay / 70 kontrol; 8/14 recall (%57.1), 11/70 control FPR (%15.7), matched precision %42.1; Q3 FPR %25.0 ve Q4 FPR %26.7. PUMP32 FAIL / NOT LIVE-APPROVED olarak kalır. Bu kod PUMP32 kuralını yalnızca gözlem/scanner prototipi olarak uygular; sinyalin tahmin başarısını onaylamaz.

## Çalıştırma
```powershell
cd "D:\AIkod\CanlıSinyal"
python .\pump_live_signal_scanner_target.py --max-symbols 20 --once --verbose
```
Sürekli tarama:
```powershell
python .\pump_live_signal_scanner_target.py --max-symbols 20 --verbose
```
Çıktılar:
- `pump_live_output\pump_live_signals.csv`
- `pump_live_output\pump_live_scans.csv`

## Karar
**PASS — prototip kod ve sentetik testler. NOT PASS — tahmini hedef fiyat modeli.** Kullanıcı gerçek tahmin fiyatı istediği için bu +20% eşik fiyatı tahmin diye sunulmayacak. Sonraki araştırma, PUMP32/PUMP33 kapalı holdout'larını kullanmadan, karar-anı fiyatı + sonraki 48h maksimum fiyatı olan yeni kronolojik geliştirme/OOS veri kümesi oluşturup quantile/conditional target modelini kalibre etmek olmalı.

MEAFLOW72, default/main branch, PUMP32/PUMP33 holdout'ları değişmedi. Canlı tarayıcı mevcut dosyanın üzerine yazılmadı; yeni ayrı dosya eklendi.
