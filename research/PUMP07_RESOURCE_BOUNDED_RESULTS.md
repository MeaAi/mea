# PUMP-07 kaynak-kısıtlı 4 coin çıkarım ve karşılaştırma raporu

**Tarih:** 2026-12-03  
**Branch:** `research/pump07-early-accumulation`  
**Kaynak manifest:** `research/PUMP07_RESOURCE_BOUNDED_MANIFEST.json`  
**Actions run:** 47198806906  
**Artifact:** 15772106813 — `pump07-resource-bounded-features`  
**Çıkarım commit'i:** `f4d1458f55d440596679fdff06fc2bfc54f58f09`

## 1. Çıkarım sonucu ve veri QA

GitHub Actions test işi ve gerçek veri çıkarma işi başarıyla tamamlandı. 4 coin için manifestteki 8 olay + 8 kontrol olmak üzere **16 anchor penceresinin tamamı** üretildi.

- Her pencere 2.880 satır / 48 saat 1m bar içeriyor.
- 16/16 pencerede zaman damgaları arasında kesinti yok; her satır aralığı 60.000 ms.
- 16/16 pencerede `size_tail_ready=1`; eşik geçmişi hazır.
- 36 sembol-ay partition'ı kronolojik olarak işlendi; coin başına rolling p95/p99 histogram durumu süreç boyunca korundu.
- QA: `all_windows_complete=true`, `anchors_with_complete_48h=16`, `expected_anchor_count=16`.
- Ham ZIP arşivleri artifact'e alınmadı; yalnızca 16 gzip CSV özellik penceresi ve QA JSON saklandı.
- Artifact boyutu: 3.381.675 byte; artifact 30 gün saklanacak.

Bu PASS yalnızca veri çıkarma/QA içindir; sinyal başarısı değildir.

## 2. Doğru eşleştirme yöntemi

Her olay, manifestteki aynı coin ve aynı yıl için tanımlanmış kontrolüyle eşleştirildi. Toplam örneklem **8 eşleştirilmiş olay-kontrol çifti** (4 coin × 2 yıl) içerir. 16 anchor, 16 bağımsız eşleştirilmiş çift değildir.

| Coin | Yıl | Olay UTC | Kontrol UTC |
|---|---:|---|---|
| USELESSUSDT | 2025 | 2025-12-02 17:00 | 2025-12-11 15:00 |
| USELESSUSDT | 2026 | 2026-06-26 13:00 | 2026-04-29 10:00 |
| MUBARAKUSDT | 2025 | 2025-11-15 19:00 | 2025-10-29 18:00 |
| MUBARAKUSDT | 2026 | 2026-07-31 07:00 | 2026-07-17 10:00 |
| CATIUSDT | 2025 | 2025-07-15 21:00 | 2025-09-30 17:00 |
| CATIUSDT | 2026 | 2026-08-08 18:00 | 2026-07-04 15:00 |
| THETAUSDT | 2025 | 2025-10-12 20:00 | 2025-10-27 11:00 |
| THETAUSDT | 2026 | 2026-10-20 17:00 | 2026-10-08 15:00 |

Tüm zamanlar UTC'dir. Etiket, PUMP-02'deki mekanik 24h +20% ileri fiyat eşiğidir; küratörlü pump olayı değildir.

## 3. Olay-kontrol karşılaştırması

Aşağıdaki tabloda her ufuk, anchor'dan hemen önceki son 6/12/24/48 saati kapsar. “Olayda yüksek” sütunu, aynı coin-yıl çiftinde olay penceresi değerinin kontrol penceresinden yüksek olduğu çift sayısıdır. `p95/p99 notional payı`, ilgili kuyruk notional'ının aynı penceredeki toplam aggTrade notional'ına oranıdır; bu nedenle mutlak hacimden daha normalize bir ölçüdür.

| Önceki pencere | p95 notional payı yüksek | p99 işlem sayısı/dk yüksek | p99 notional payı yüksek | p99 notional/dk yüksek |
|---|---:|---:|---:|---:|
| 6 saat | 7/8 | 7/8 | 5/8 | 6/8 |
| 12 saat | 6/8 | 6/8 | 5/8 | 6/8 |
| 24 saat | 7/8 | 5/8 | 5/8 | 5/8 |
| 48 saat | 7/8 | 6/8 | 5/8 | 6/8 |

Ek bulgular:
- Olay pencerelerinde toplam quote hacmi/dakika, 6/12/24/48 saat ufuklarında sırasıyla 7/8, 6/8, 6/8 ve 6/8 çiftte daha yüksekti. Bu, mutlak p95/p99 kuyruk sayılarının bir bölümünün genel aktivite artışını yansıtıyor olabileceğini gösterir.
- p95 notional payının olayda yüksek olma oranı 6 saatte 7/8, 12 saatte 6/8, 24 ve 48 saatte 7/8. Bu, bu küçük örneklemde en tutarlı normalize edilmiş farktır.
- p99 notional payı yalnızca 5/8 çiftte olay lehine; 12/24/48 saatte medyan olay/kontrol oranı sırasıyla yaklaşık 1,16 / 1,10 / 1,05. Üst kuyruk notional payında güçlü ayrışma yok.
- Taker buy share olay lehine tutarlı değildi: 6/12/24/48 saatte sırasıyla 6/8, 3/8, 5/8, 5/8 çift.
- Whale notional payı olaylarda daha iyi değildi; olay penceresinde 6/12 saatte hiçbir çiftte, 24/48 saatte yalnızca 1/8 çiftte daha yüksek. Önceki whale/imbalance testleriyle uyumlu biçimde bu kol desteklenmedi.

## 4. Yorum ve karar

**Karar: INCONCLUSIVE — zayıf/aday bir p95 kuyruk-pay ipucu var, doğrulanmış erken uyarı yok.**

Özellikle p95 notional payı 8 çiftin 6–7'sinde olay penceresinde daha yüksek. Ancak:
1. Örneklem yalnızca 8 eşleştirilmiş çifttir ve dört coinle sınırlıdır.
2. 6/12/24/48 saat ufukları aynı 48 saatlik pencerelerden türetilmiştir; birbirinden bağımsız testler değildir.
3. Mutlak kuyruk sayıları toplam piyasa aktivitesiyle birlikte artmaktadır.
4. p99 notional payı neredeyse yazı-tura düzeyindedir.
5. Henüz eşik/kural tanımlanıp bağımsız kronolojik OOS örnekleminde precision, recall, PR-AUC, coin-gün başına yanlış alarm ve lead-time ölçülmedi.

Bu nedenle p95 sonucu “pump'ı önceden yakalıyor” diye sunulamaz. Mevcut aşamada yalnızca bir sonraki, önceden kayıtlı doğrulama deneyine taşınabilecek hipotezdir.

## 5. Sonraki adım

1. P95 notional payı için mevcut sonuçlardan eşik optimize edilmemeli. Yeni deneyden önce tek bir aday kural ve eşik yöntemi önceden kaydedilmeli; eşik yalnızca eğitim döneminde belirlenmeli.
2. Daha geniş, bağımsız ve kronolojik örneklem kullanılmalı. Orijinal 8 coinlik manifest korunmalı; 4,984 GB indirme maliyeti nedeniyle kaynak sınırı aşılmadan yeni alt örneklem/partition planı önceden kaydedilmeli.
3. Olay/kontrol eşleştirmesi coin-yıl ve manifest kimliğiyle sabitlenmeli. OOS döneminde eşik ayarı yapılmamalı.
4. P95 payı, p99 payı ve genel hacim/işlem aktivitesi birlikte raporlanmalı; p95 etkisi genel hacim artışından ayrıştırılamıyorsa hipotez reddedilmeli.
5. OOS metrikleri: precision, recall, PR-AUC, coin-gün başına yanlış alarm, uyarı lead-time dağılımı ve sembol/likidite katmanı tutarlılığı.

**MEAFLOW72 etkisi:** Yok. Ana stratejiye, ana dala veya işlem kurallarına hiçbir değişiklik yapılmadı.
