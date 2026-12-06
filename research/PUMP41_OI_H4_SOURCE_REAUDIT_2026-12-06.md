# PUMP41 — OI/H4 veri erişimi yeniden denetimi (2026-12-06)

## Amaç
PUMP40 sonrasında yeni bir özellik testi başlatmadan önce, PUMP09 planındaki H1 tarihsel open-interest (OI)/metrics ve H4 küçük-orta işlem boyutu dağılımı için mevcut GitHub Actions artifact'lerinde daha küçük, doğrudan kullanılabilir veri olup olmadığını yeniden kontrol etmek.

## Yöntem
- Yalnızca araştırma branch'indeki repo ağacı ve Actions artifact metadata'sı incelendi.
- Hiçbir artifact ZIP'i indirilmedi; piyasa verisi indirilmedi.
- PUMP_MASTER_LOG 9. bölümdeki zaman etiketi, ilk yayınlanma ve schema belirsizlikleri; 10.174–10.175 H4 envanteri; 10.176–10.177 funding point-in-time kararı esas alındı.
- PUMP32/PUMP33/PUMP34 kapalı holdout'larına dokunulmadı.

## Bulgular
1. İncelenen mevcut Actions artifact listesinde H1 OI/metrics için açıkça tanımlanmış, küçük ve point-in-time doğrulanmış bir geçmiş seri artifact'i görünmüyor. Önceki 9.24 ve 10.176 kayıtlarında da REST OI endpoint'inin yalnızca güncel snapshot verdiği; tarihsel metrics arşivinde alan birimi, ölçüm aralığı, timestamp semantiği ve ilk yayınlanma zamanının doğrulanmadığı kayıtlı.
2. H4 için uygun mevcut kompakt dosyada küçük/orta trade-size bandı ve inter-arrival ham işlem satırları yok. 10.174–10.175 kayıtlarında ilgili birleşik raw artifact'in 162,307,282 byte, eski raw arşivlerin yaklaşık 856 MB olduğu; indirme yapılmadığı ve H4'ün NOT TESTED / DATA BLOCKED kaldığı zaten doğrulanmış.
3. Bu yeni envanterde en küçük ilgili mevcut artifact'ler PUMP37 basis (728,413 byte), PUMP35 BTC-relative (~1.96 MB) ve PUMP36 market-basket (~9.17 MB); bunlar OI history veya ham trade-size kayıtları değildir. PUMP36, PUMP38/PUMP40 geliştirme sıralama testlerinde kullanılmıştır; bağımsız OOS olarak yeniden kullanılamaz.
4. PUMP14 forward24h artifact'leri çok sayıda olsa da önceki PUMP39 envanterinde METIS pair diagnostics olarak sınıflandırılmıştır; PUMP32 ile aynı doğal event/control feature paneli veya OI/aggTrades kaynağı oldukları gösterilmemiştir. Bu nedenle etiket/veri aileleri karıştırılmadı.

## Karar
- **H1 tarihsel OI: BLOCKED / NOT TESTED.** Bu aşamada yeni OI tahmin testi yapılmadı. Eski arşiv satırlarının karar anında erişilebilir olduğu kanıtlanmadan timestamp'leri karar anına join etmek look-ahead leakage riski taşır.
- **H4 trade-size dağılımı: BLOCKED / NOT TESTED.** Mevcut kompakt veri yeterli değil; büyük ZIP'i yalnızca keşif için indirmek veri/alan politikasına aykırı.
- Bu bir özellik başarısızlığı veya negatif performans sonucu değildir; veri uygunluğu ve point-in-time doğrulaması eksikliğidir.
- Yeni indirme: **0 byte**. ZIP indirme/çıkarma: **yok**. Feature hesaplama/model/threshold tuning: **yok**.
- PUMP38 sıralama skoru PUMP40'ta FAIL/NO PROMOTION olarak kaldı; canlı tarayıcı PUMP32 değişmedi.
- PUMP32/PUMP33/PUMP34 holdout'ları kapalı; emir/işlem yok; MEAFLOW72 ve ana/default branch değişmedi.

## Yeniden açma koşulu
H1 için timestamp + birim + ölçüm penceresi + gerçek ilk-erişilebilirlik kanıtı olan OI/metrics örneği; H4 için PUMP24–PUMP27 geliştirme anchor'larına ait küçük partition edilmiş raw aggTrades slice veya H4-ready kompakt tablo bulunmalı. İlgili dosyanın byte boyutu ve kapsaması indirmeden önce doğrulanmalı.
