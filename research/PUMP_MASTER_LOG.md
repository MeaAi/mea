# PUMP ARAŞTIRMA ANA DEFTERİ
**Tek merkez kayıt / sürüm indeksi — 2026-12-03**

Bu dosya PUMP araştırmasının tek giriş noktasıdır. Yeni deney, veri denetimi, sonuç, hata düzeltmesi ve kararlar önce bu deftere işlenir. Ayrıntılı teknik raporlar ayrı dosyalarda kalabilir; bu defter her birine bağlantı verir. Böylece ayrıntı dosyaları çoğalsa da araştırma geçmişi tek yerden izlenir.

**Koruma kuralı:** MEAFLOW72 ana stratejisi ve ana dalı bu araştırmanın dışındadır. PUMP deneyleri yalnızca `research/pump07-early-accumulation` gibi araştırma dallarında yürütülür. Başarısız deney ana stratejiye taşınmaz.

## 1. Genel karar ölçütleri

- Amaç: yükseliş/pump hareketini gerçekleşmeden önce tespit edebilen, yanlış alarmı düşük bir erken uyarı sistemi araştırmak.
- 6/12/24/48 saatlik uyarı iddiası, her zaman aralığı için ayrı ve kronolojik OOS kanıt gerektirir. 15–60 dakikalık sonuç, 6–48 saat başarısı sayılmaz.
- Veri yalnızca karar anında bilinen geçmişi kullanır. Eşikler, normalizasyon, özellik seçimi ve model ayarları gelecek veriden etkilenemez.
- Sınıf dengesizliğinde accuracy tek başına kabul edilmez. Precision, recall, PR-AUC, coin-gün başına yanlış alarm, lead-time dağılımı ve veri kapsamı raporlanır.
- Yeni fikir, önceki olumsuz deneylerin yeniden adlandırılmış hâli olamaz.
- MEAFLOW72 için kabul edilen çift şart (net getiri artacak ve maksimum düşüş azalacak) PUMP araştırmasına otomatik olarak uygulanmaz; PUMP bir erken uyarı araştırmasıdır, işlem stratejisi değildir.

## 2. Sürüm ve deney sicili

| Sürüm / deney | Konu | Sonuç / durum | Karar |
|---|---|---|---|
| PUMP-01 | İlk basit izleme/uyarı kuralı | 2026 OOS olay-kontrol karşılaştırmasında olaylardan önce uyarı görülme oranı kontrollerden düşük | Başarısız temel çizgi; tekrar kullanılmayacak |
| PUMP-02 | 911 USDT sembollü olay/kontrol etiket veri kümesi ve etiketleme | 33.108 olay, 59.688 kontrol, 17.037 aylık 1h dosya; 2024-01–2026-10; başarısız dosya yok. Etiketler küratörlü pump değil, mekanik ileri fiyat eşiği geçişleri | Etiket kaynağı; tahmin başarısı anlamına gelmez |
| PUMP-03 | Önceki işlem simülasyonu | Simülasyon sermayeyi neredeyse tamamen kaybetti | Reddedildi; ana stratejiye alınmadı |
| PUMP-04 | Ayrı PUMP denemesi / sürüm geçmişi | Mevcut birleşik araştırma notlarında doğrulanmış bağımsız pozitif OOS sonuç bulunmuyor | Yeni iddia üretmeden önce eski kayıtlar kontrol edilmeli |
| PUMP-05 | Önceki işlem simülasyonu | Simülasyon sermayeyi neredeyse tamamen kaybetti | Reddedildi |
| PUMP-06 | Önceki işlem simülasyonu | Simülasyon sermayeyi neredeyse tamamen kaybetti | Reddedildi |
| PUMP-07 | Geçmişe dönük büyük aggTrade işlemlerinin coin-kendi-geçmiş p95/p99 kuyruklarına göre sıklığı, yönü ve sürekliliği | 3 sembol, 6 olay + 6 eşleştirilmiş kontrol pilotu tamamlandı. Ham p99 işlem sayısı 48h/24h'de 5/6 çiftte yüksek; normalize edilmiş p99 işlem payı sırasıyla 4/6, 3/6, 3/6, 2/6; p99 notional payı tüm ufuklarda 3/6 | Zayıf ön işaret; kanıtlanmış erken uyarı değil. Geniş OOS örneklem öncesi terfi yok |

### PUMP-02 OOS temel çizgi — PUMP-01 kuralı

2026 OOS, eşleştirilmiş kontrol karşılaştırması:

| Etiket | Olay uyarı oranı | Kontrol uyarı oranı | Olay/kontrol |
|---|---:|---:|---:|
| 24h +20% | 19,85% (797/4.015) | 37,53% (2.404/6.405) | 0,529 |
| 24h +50% | 14,50% (124/855) | 42,96% (247/575) | 0,338 |
| 24h +100% | 8,93% (20/224) | 33,98% (35/103) | 0,263 |
| 7d +20% | 16,47% (922/5.599) | 24,82% (3.060/12.331) | 0,664 |
| 7d +50% | 10,66% (150/1.407) | 30,54% (357/1.169) | 0,349 |
| 7d +100% | 4,98% (23/462) | 42,65% (87/204) | 0,117 |

Bu oranlar gözlemsel uyarı sıklığıdır; lead-time veya işlem kârlılığı testi değildir.

## 3. PUMP-07 pilotunun sabit kayıtları

### Veri kapsamı
- Kaynak: Binance Vision USD-M Futures aylık klines + aggTrades arşivleri.
- 26 sembol-ay arşivi için HEAD metadata denetimi: 52/52 arşiv ve 52/52 CHECKSUM erişilebilir; tahmini sıkıştırılmış toplam 1.773.527.170 byte (~1,774 GB). Bu HEAD denetimidir, arşiv indirme değildir.
- Daha verimli 9 adet ardışık iki-ay çıkarım işi: tahmini indirme 804.782.867 byte (~0,805 GB; tekrar eden aylar dâhil).
- 9 çıkarım işinin tamamı başarılı; ham arşivler Actions artifact olarak tekrar saklanmadı, yalnızca sıkıştırılmış özellik dosyaları ve QA raporları tutuldu.
- 30 günlük p95/p99 eşiği, önceki 30 tamamlanmış UTC gününden hesaplanır. Önceki kodda eşik hazırlığı bir gün geç başlıyordu; sınır düzeltildi ve 1000RATSUSDT 2026-04/05 yeniden çıkarıldı. Yeniden çıkarım başarılı.
- Veri QA başarısı, tahmin başarısı değildir.

### Pilot örneklem
| Sembol | Olay UTC | Eşleştirilmiş kontrol UTC |
|---|---|---|
| MAVIAUSDT | 2025-09-11 10:00 | 2025-07-24 06:00 |
| MAVIAUSDT | 2026-02-26 12:00 | 2026-02-12 08:00 |
| WIFUSDT | 2025-02-14 10:00 | 2025-02-21 16:00 |
| WIFUSDT | 2026-01-04 13:00 | 2026-01-18 23:00 |
| 1000RATSUSDT | 2025-02-04 01:00 | 2025-01-22 12:00 |
| 1000RATSUSDT | 2026-04-15 20:00 | 2026-05-02 01:00 |

Bütün etiketler mekanik 24h +20% ileri fiyat hareketidir. Kontroller PUMP-02'deki eşleştirilmiş kontrol satırlarından seçilmiştir.

### Pilot metrikleri
| Geriye bakış | Olayda p99 işlem/saat daha yüksek | Olayda p99 işlem payı daha yüksek | Olayda p99 notional payı daha yüksek |
|---|---:|---:|---:|
| 48h | 5/6 | 4/6 | 3/6 |
| 24h | 5/6 | 3/6 | 3/6 |
| 12h | 4/6 | 3/6 | 3/6 |
| 6h | 4/6 | 2/6 | 3/6 |

Yorum: Mutlak büyük işlem sıklığında küçük bir işaret var; normalizasyonla zayıflıyor. Büyük işlem hacim payı kontrolleri ayırt etmiyor. Pilot örneklemi küçük ve seçilmiş olduğundan evrensel sonuç çıkarılamaz.

## 4. Önceden denenmiş / tekrar edilmeyecek hipotezler

Aşağıdakiler daha önce denenmiş ve olumsuz ya da anlamlı OOS üstünlük göstermemiştir. Yeni isimle yeniden sunulmayacak:
- OBI, OFI ve OBI+OFI uyumu.
- Taker quote imbalance / basit alıcı-satıcı dengesizliği.
- Whale buy/sell imbalance, sabit 100k USDT whale kovaları, whale share.
- 5/15/60 dakikalık flow/absorption, maker absorption ve maker trade-through.
- Basit PUMP-01 watch kuralı.
- PUMP-03/05/06 işlem simülasyonları.

PUMP-07'nin büyük tekil aggTrade boyutlarının coin-kendi-geçmiş p95/p99 kuyruklarına göre ölçülmesi bu eski basit imbalance testleriyle aynı şey değildir; fakat pilotta henüz yeterli kanıt yoktur.

## 5. Dosya ve rapor indeksi

- [PUMP-07 araştırma planı](PUMP07_RESEARCH_PLAN.md) — hipotez, veri kaynakları, sızıntı önlemleri ve kabul kapıları.
- [PUMP-07 pilot sonuçları](PUMP07_PILOT_RESULTS.md) — 6 olay/6 kontrol karşılaştırması ve karar.\n- [PUMP-07 kaynak-kısıtlı sonuç raporu](PUMP07_RESOURCE_BOUNDED_RESULTS.md) — 4 coin, 8 olay-kontrol çifti, 16 pencere QA ve 6/12/24/48h özellik karşılaştırması.
- [PUMP-07 PUMP-02 etiket/artifact denetimi](PUMP07_EVENT_ARTIFACT_AUDIT_2026-12-03.md) — olay/kontrol dosyasının kapsamı ve eski PUMP-01 OOS sonuçları.
- [PUMP-07 veri saklama ve sonraki test planı](PUMP07_RAW_RETENTION_AND_NEXT_TEST.md) — 856 MB retained artifact, depolama sınırları, örneklem ve veri indirme planı.
- [PUMP-07 pipeline](binance_public_pipeline.py) — Binance arşiv indirme, checksum, 1m feature ve geçmişe dayalı eşik üretimi.
- [PUMP-07 arşiv boyutu denetimi](pump07_pilot_archive_size_audit.py) — 26 partition için HEAD metadata kontrolü.
- [PUMP-07 retained artifact QA](pump07_retained_artifact_qa.py) — arşiv ve özellik QA.
- [PUMP-07 sentetik testler](test_pump07_size_tail.py) — parser/rolling-tail birim testleri.
- [PUMP-07 Actions iş akışları](../.github/workflows/) — QA, arşiv boyutu, feature extraction ve warmup düzeltme replay işleri.

## 6. GitHub Actions / artifact kayıtları

| İş | Run / Artifact | Durum / not |
|---|---|---|
| PUMP-07 parser sentetik testleri | Run 47156267863, 47163993653 | Önceki başarılı test koşuları |
| Retained artifact replay QA | Run 47163993610 | Başarılı; eski BTC May–Jun 2024 arşivini yeniden indirmeden kullandı |
| PUMP-07 archive HEAD size audit | Run 47179310645 / Artifact 15760583439 | Başarılı; 52/52 erişilebilir; 1,774 GB tahmini |
| PUMP-07 9-job feature extraction | Run 47180787897 | 9/9 iş başarılı; kompakt özellik artifact'leri |
| 1000RATS warmup düzeltme replay | Run 47181750223 / Artifact 15764780199 | Başarılı; kompakt çıktı ~5,51 MB; 2027-01-02'de sona erer |
| PUMP-02 event/control artifact | Run 47056813203 / Artifact 15701271584 | 33.108 olay, 59.688 kontrol; 911 sembol audit |

Artifact'ler süreli depolanır; süresi dolan artifact'lere kalıcı kayıt gibi güvenilmez. Önemli sonuçlar bu deftere ve küçük Markdown raporlarına yazılır. Ham veri ZIP'leri Git'e commit edilmez. Kullanıcı onayı olmadan artifact silinmez.

## 7. Sıradaki iş / devam planı

1. Bu ana defter, PUMP araştırmasının tek kayıt kapısı olarak güncel tutulacak.
2. PUMP-07 pilotundan sonra daha geniş örneklem için PUMP-02 etiket dosyasından, özellik değerlerine bakmadan, coin likiditesi ve yıl bazında tabakalı olay-kontrol listesi hazırlanacak.
3. Her olay/kontrol için gereken 30 günlük eşik geçmişi + 48 saat özellik penceresi ve tüm sembol-ay partition'ları manifestte listelenecek.
4. Manifestten önce yeni Binance arşivleri indirilmeyecek; HEAD boyut tahmini ve toplam indirme sınırı raporlanacak.
5. İlk genişletilmiş testte aynı p95/p99 özellikleri korunacak; yeni feature seçimi pilot sonuçlarına bakıp sonradan optimize edilmeyecek.
6. OOS ayrımı kronolojik olacak; etiket pencereleri çakışıyorsa purge uygulanacak. Sonuçlar sembol ve likidite katmanlarına göre de verilecek.
7. Geniş testte de normalize edilmiş özellikler ayrışmazsa PUMP-07 hipotezi reddedilecek; başarısız fikir farklı isimle tekrar denenmeyecek.

## 8. Güncelleme protokolü

Her yeni kayıt şu formatta eklenir:
- Tarih ve deney kimliği
- Sürüm/branch ve commit SHA
- Hipotez ve önceden belirlenmiş metrik
- Veri kaynağı, kapsamı, eksik veriler ve artifact/run kimliği
- Sonuç tablosu ve belirsizlik
- PASS / FAIL / INCONCLUSIVE kararı
- Ana stratejiye etkisi (varsayılan: yok)
- Bir sonraki adım

**Son ana karar (2026-12-03):** PUMP-07 araştırmada kalacak. 6 olay/6 kontrol pilotu yalnızca küçük ham p99 işlem-sıklığı ipucu verdi; normalize edilmiş p99 pay ve notional payı ayrıştırıcı değil. MEAFLOW72 değişmedi.


## 9. Genişletilmiş PUMP-07 örneklem — ön kayıt (2026-12-03)

Ana defterdeki sonraki aşama başlatıldı. Örneklem, PUMP-02 etiket dosyasından PUMP-07 özelliklerine bakılmadan seçildi:
- Yalnızca 24h +20% olayları ve bunlara bağlı eşleştirilmiş kontroller.
- 2025 ve 2026'nın her ikisinde de en az bir eşleştirilmiş olayı bulunan semboller arasından, PUMP-02 kapsam satır sayısına göre dört eşit tabaka oluşturuldu.
- Her tabakadan seed=707 ile iki sembol seçildi (toplam 8 sembol).
- Her sembol-yıl grubunda zaman sıralı olayların medyanı seçildi; kontrol zamanı PUMP-02 eşleşmesinden alındı.
- Her olay ve kontrol için 78 günlük geçmiş penceresi (30 günlük eşik geçmişi + 48 saatlik sinyal penceresi ve takvim hazırlığı) kapsanacak.
- Toplam 16 olay + 16 kontrol = 32 anchor; ilk manifestte 73 benzersiz sembol-ay partition'ı var.
- Semboller: USELESSUSDT, AIOUSDT, MUBARAKUSDT, PNUTUSDT, CATIUSDT, OMUSDT, THETAUSDT, EGLDUSDT.
- Bu, daha önceki 3 sembol/6 olay pilotundan ayrı ve daha geniş bir keşif örneklemidir. Henüz hiçbir piyasa arşivi indirilmedi.

Ön kayıt ve denetim dosyaları:
- [Genişletilmiş örneklem manifesti](PUMP07_EXPANDED_SAMPLE_MANIFEST.json)
- [HEAD-only boyut denetim kodu](pump07_expanded_archive_size_audit.py)
- [Boyut denetimi iş akışı](../.github/workflows/pump07-expanded-size-audit.yml)

### 9.1. Arşiv erişilebilirliği ve indirme boyutu denetimi — tamamlandı

- GitHub Actions Run [47183702793](https://github.com/MeaAi/mea/actions/runs/47183702793), Artifact `15765555405`; yalnızca HTTP HEAD + CHECKSUM erişim kontrolü yaptı, arşiv indirmedi.
- 73 sembol-ay partition'ı için 146 arşiv kontrolü yapıldı: 144 HTTP 200, 2 HTTP 404.
- 404 olanlar yalnızca AIOUSDT / 2025-07 aylık 1m klines ve aggTrades arşivleri; CHECKSUM uçları da 404. Bu ay eksik veriyle sessizce doldurulmayacak.
- Erişilebilir arşivlerin bilinen toplam sıkıştırılmış boyutu 4.984.328.789 byte (~4,984 GB, decimal). Bu miktar indirme tahminidir; henüz indirme yapılmadı.
- Coin bazında erişilebilir arşiv boyutları: PNUTUSDT 2,847 GB; OMUSDT 0,738 GB; USELESSUSDT 0,372 GB; AIOUSDT 0,305 GB (eksik Temmuz hariç); EGLDUSDT 0,218 GB; CATIUSDT 0,215 GB; THETAUSDT 0,150 GB; MUBARAKUSDT 0,139 GB.
- Boyutun yaklaşık %57'si tek başına PNUTUSDT arşivlerinden geliyor. 5 GB indirme, geçici depolama ve tekrar eden ayların yönetimi için mevcut planla verimli değil.
- Karar: **INCONCLUSIVE / indirme beklemede.** Veri arşivleri indirilmedi. Özellik değerlerine bakarak örneklem değiştirmek yok. Bir sonraki adım, yalnızca önceden tanımlı kapsam ve etiket ölçütleriyle daha küçük bir örneklem/partition tasarımı yapmak; gerekiyorsa AIOUSDT 2025-07 eksikliğini tasarımdan açıkça çıkarmak ve seçim kurallarını yeni manifestte tekrar önceden kaydetmek. Orijinal manifest korunacak.

**MEAFLOW72 etkisi:** Yok; ana strateji ve ana dal değiştirilmedi.


### 9.2. Kaynak-kısıtlı alt örneklem — yeni ön kayıt

Orijinal 8 coinlik manifest korunarak ayrı, daha düşük indirme maliyetli bir alt örneklem oluşturuldu:
- Her bir özgün kapsam tabakasından, yalnızca HEAD denetiminde ölçülen arşiv byte toplamı daha düşük olan coin seçildi.
- Seçim PUMP-07 özelliklerine, sinyal değerlerine veya olay öncesi performansa bakılmadan yapıldı.
- Seçilen coinler: USELESSUSDT (1. tabaka), MUBARAKUSDT (2.), CATIUSDT (3.), THETAUSDT (4.).
- Aynı orijinal olay/kontrol zamanları korunuyor: 8 olay + 8 eşleştirilmiş kontrol = 16 anchor.
- Gerekli kapsam 36 coin-ay partition'ı / 72 aylık arşiv ve CHECKSUM kontrolüdür.
- Parent audit verisine göre bu alt örneklemin bilinen arşiv toplamı 876.126.350 byte (~0,876 GB); 4 coinin tüm ilgili arşivleri 200 ve CHECKSUM uçları da 200 döndürdü.
- Bu, tam 8 coinlik örneklemin yerine geçmez; kaynak-kısıtlı keşif pilotudur. İstatistiksel güç ve genellenebilirlik daha düşüktür; sonuçlar bu sınırlamayla raporlanacaktır.

Yeni ön kayıt: [PUMP07_RESOURCE_BOUNDED_MANIFEST.json](PUMP07_RESOURCE_BOUNDED_MANIFEST.json), commit `a64659b3dd4d128d2059c1a80103636fd496f42a`.

**Sonraki teknik adım:** yalnızca bu 4 coinlik manifest için ayrı HEAD-only doğrulama çalıştırılacak; ardından 0,876 GB tahmini tekrar teyit edilirse indirme/özellik çıkarımı iş akışı hazırlanacak. Orijinal 8 coinlik manifest değiştirilmeyecek.


### 9.3. Kaynak-kısıtlı 4 coin örneklemi — HEAD-only doğrulama tamamlandı

- Ayrı denetim betiği: `research/pump07_resource_bounded_size_audit.py`; ayrı GitHub Actions iş akışı: `.github/workflows/pump07-resource-bounded-audit.yml`.
- Run [47186374183](https://github.com/MeaAi/mea/actions/runs/47186374183) başarılı; Artifact `15764133239` (5.686 byte; 2027-01-02'ye kadar saklanacak).
- 4 sembol, 8 olay + 8 eşleştirilmiş kontrol, 78 günlük lookback ve 36 benzersiz sembol-ay partition'ı doğrulandı.
- 72 aylık arşiv kontrolünün tamamı ve bunlara ait 72 CHECKSUM kontrolünün tamamı HTTP 200: **72/72 arşiv + checksum çifti başarılı; erişilemeyen/bilinmeyen çift 0**.
- HEAD Content-Length toplamı **876.126.350 byte (~0,876 GB decimal)**; önceki parent audit tahminiyle birebir aynı.
- Bu çalışma yalnızca HTTP HEAD metadata ve CHECKSUM uçlarını kontrol etti; **hiçbir piyasa arşivi indirilmedi**.
- Karar: **PASS — veri erişimi ve boyut ön koşulu sağlandı.** Bu PASS tahmin sinyalinin kalitesine ilişkin değildir.
- Sonraki adım: 78 günlük geçmişi, önceki 30 tamamlanmış UTC gününden hesaplanan p95/p99 eşik durumunu ve olay/kontrol anchor pencerelerini koruyacak şekilde küçük, ardışık iki-ay indirme/özellik çıkarım işleri hazırlamak. Ham ZIP'ler kalıcı artifact olarak tutulmayacak; yalnızca kompakt özellikler ve QA saklanacak. İlk veri indirmesinden önce pipeline'ın mevcut akış ve depolama davranışı gözden geçirilecek.

**MEAFLOW72 etkisi:** Yok. Ana strateji ve ana dal değiştirilmedi.

### 9.4. İndirme öncesi pipeline incelemesi — teknik kapı

HEAD denetim artifact'i yeniden açılıp JSON içeriği doğrulandı:
- Toplam: **876.126.350 byte** (decimal 0,876 GB); 36 partition, 72/72 arşiv+CHECKSUM HTTP 200.
- Coin bazında kesin HEAD Content-Length toplamı:
  - USELESSUSDT: 371.952.368 byte (~372,0 MB)
  - MUBARAKUSDT: 139.475.658 byte (~139,5 MB)
  - CATIUSDT: 215.006.256 byte (~215,0 MB)
  - THETAUSDT: 149.692.068 byte (~149,7 MB)
- Toplamlar dört coin için de JSON artifact'indeki 72 kayıt üzerinden yeniden toplandı; 876.126.350 byte ile birebir eşleşti.

Pipeline kod incelemesi:
1. Mevcut `binance_public_pipeline.py` tek çalıştırmada en fazla iki ay kabul ediyor.
2. `load_aggtrades(..., size_state)` aynı Python süreci içinde aylar arasında geçmiş histogram durumunu koruyabiliyor. Mevcut sentetik test `test_month_file_boundary_preserves_rolling_history` bu davranışı doğruluyor.
3. Ancak aylar ayrı GitHub Actions işleri/süreçleri olarak çalıştırılırsa `size_state` yeniden başlar. Böyle bir parçalama 30 günlük geçmiş p95/p99 eşiklerini bozabilir.
4. Mevcut ana akış her ayın tamamı için geniş dakikalık özellik dosyası yazar; istenen çıktı ise sadece önceden tanımlı olay/kontrol anchor'larının 48 saatlik sinyal pencereleridir.
5. Bu nedenle şu anki workflow doğrudan 36 partition indirmesi için güvenli kabul edilmedi.

Karar: **İNDİRME BEKLEMEDE — teknik düzeltme gerekli.** Veri kaynağı ve boyut denetimi PASS; fakat çıkarım tasarımı henüz PASS değil. Bir sonraki iş, her coin'in gerekli aylarını tek kronolojik süreçte işleyen, 30 günlük rolling histogram durumunu aylar boyunca koruyan, yalnızca anchor öncesi 48 saatlik dakikaları yazan ve her arşivi checksum doğrulamasından sonra geçici cache'den silen ayrı bir PUMP-07 çıkarım betiği + sentetik sınır testleri hazırlamaktır. Tüm 78 günlük geçmiş, eşik warm-up için işlenmeye devam edecek; yalnızca çıktı penceresi daraltılacaktır.

**MEAFLOW72 etkisi:** Yok. Ana strateji ve ana dal değiştirilmedi.

### 9.5. Kaynak-kısıtlı çıkarım kodu — ilk sürüm hazır, test kapısı açık

- Yeni betik: `research/pump07_resource_bounded_extract.py`.
- Yeni sentetik test: `research/test_pump07_resource_bounded_extract.py`.
- Yeni workflow: `.github/workflows/pump07-resource-bounded-extract.yml`.
- İşleyiş: Her coin'in gerekli ayları kronolojik sırayla aynı süreçte işler; `size_state` aylar arasında korunur. Eşik geçmişi için anchor başına tam 78 günlük arşiv kapsamı işlenir; çıktı yalnızca anchor öncesi 48 saatlik (2.880 adet 1m bar) penceredir.
- Her aylık klines ve aggTrades arşivi SHA-256 CHECKSUM doğrulamasından sonra işlenir ve geçici cache'den silinir. Saklanacak çıktılar yalnızca 16 anchor penceresinin gzip CSV özellikleri ve QA JSON raporudur.
- QA, her pencerenin 2.880 ardışık dakika içerdiğini zorunlu tutar; eksik veya kopuk pencere varsa süreç başarısız olur.
- İlk kod incelemesinde önemli bir kapsam düzeltmesi yapıldı: ilk taslak yalnızca 48 saatlik pencerenin aylarını kapsıyordu; 30 günlük eşik geçmişi için manifestteki 78 günlük geçmiş ayları da kapsayacak şekilde düzeltildi. Sentetik test bu 78 günlük farkı doğrulamak üzere güncellendi.
- Dosyalar araştırma dalına commit edildi: betik `ee95fc33736f149e591d7cd37e0d449790bf2db3`, test `c5105e02dcd2aba0dfe60bd0137730b1e5025629`, workflow `3e0e773a428ba3e5ffd81df5e5328ea141a0cb25`.
- **Henüz GitHub Actions test sonucu alınmadı; veri indirme başlatılmadı.** Bu nedenle kod henüz test PASS sayılmıyor. Workflow'un test işi başarıyla tamamlanmadan 876 MB indirme aşamasına geçilmeyecek.

Karar: **INCONCLUSIVE — kod hazır, otomatik test onayı bekleniyor.** MEAFLOW72 etkisi yok.


### 9.6. Kod denetimi düzeltmeleri — test çalıştırması hâlâ beklemede

- 9.5'te eklenen çıkarım betiği ve sentetik test yeniden satır-satır incelendi. Her iki dosyada da Python kaynak koduna yanlışlıkla literal `\\n` karakter dizisi girmişti; bunlar gerçek satır sonlarıyla düzeltildi.
- Arşiv temizliği sertleştirildi: `P.archive()` checksum indirme/doğrulaması sırasında hata verip dosya yolunu döndürmese bile beklenen ZIP, `.CHECKSUM` ve `.part` yolları `finally` bloğunda temizlenir.
- Her coin için anchor kümesinin boş veya yinelenen olması reddedilir.
- QA beklenen anchor sayısını manifestteki olay/kontrol çiftlerinden hesaplar; sabit 16 sayısına bağımlı değildir.
- Düzeltme commit'leri: betik `5e60af89ca4c9bb9c4109e6b69510388f1d9bc2b`; sentetik test `979d4fcf102bdf661167505f20304c5d0570891a`.
- Bu commit'ler için GitHub Actions push run sorgusu boş döndü. Mevcut GitHub araç bağlantısında workflow_dispatch çağrısı yapabilen bir işlem de bulunamadı. Bu nedenle py_compile/unittest sonucu henüz yok; kod **PASS değildir**.
- Veri indirme hâlâ başlatılmadı. Sonraki kapı: gerçek bir Actions test run'ı elde etmek; py_compile ve iki test modülünün tamamı PASS olmadan veri indirmemek.

**Karar:** INCONCLUSIVE — statik kod düzeltmeleri commit edildi, otomatik çalıştırma doğrulaması bekleniyor. **MEAFLOW72 etkisi:** Yok.


### 9.7. İlk gerçek çıkarım denemesi ve ay aralığı düzeltmesi — devam ediyor

- Sentetik doğrulama: GitHub Actions Run [47195779262](https://github.com/MeaAi/mea/actions/runs/47195779262) ve [47195784993](https://github.com/MeaAi/mea/actions/runs/47195784993) başarılı. Python 3.12 `py_compile` ve iki test modülünde toplam 5/5 test PASS.
- İlk gerçek çıkarım Run [47198626443](https://github.com/MeaAi/mea/actions/runs/47198626443), test işi PASS olduktan sonra extraction aşamasında durdu. Hata: `P.months_between()` YYYY-MM metinleri döndürürken betik bunları datetime sanıp `.strftime()` çağırıyordu. Bu hata ilk sembolün başında, arşiv indirmesi başlamadan oluştu.
- Düzeltme: ay aralığı metinleri doğrudan küme içine alındı; kronolojik ve bitiş ayı dâhil aralık için sentetik test eklendi.
- Düzeltme commit'leri: betik `a006b2c9e3a2e56d57b3d70395fba5ac0a7c7c6b`; test `d0423e1703d42a80dcfcdeb073e917519fbb76ab`.
- Sonraki Actions Run [47198806906](https://github.com/MeaAi/mea/actions/runs/47198806906): test işi PASS; extraction işi başlatıldı ve son kontrol anında çalışıyordu. Bu çalışma için henüz başarı/başarısızlık ve artifact sonucu yok.
- İlk başarısız denemede arşiv indirilmedi. İkinci denemede gerçek veri indirme/çıkarım başladı; tamamlanmadan özellik sonuçları raporlanmayacak.

**Karar:** IN PROGRESS — extraction sonucu bekleniyor. MEAFLOW72 etkisi yok.


### 9.8. Kaynak-kısıtlı çıkarım tamamlandı ve olay-kontrol özellik karşılaştırması

- GitHub Actions Run [47198806906](https://github.com/MeaAi/mea/actions/runs/47198806906) tamamlandı: test işi başarılı, gerçek extraction işi başarılı.
- Extraction commit'i: `f4d1458f55d440596679fdff06fc2bfc54f58f09`.
- Artifact: `pump07-resource-bounded-features`, ID `15772106813`, boyut 3.381.675 byte; 30 gün süreli.
- QA özeti: 16/16 anchor tamam; her pencerede 2.880 kesintisiz 1m satır; `size_tail_ready=1`; 36 sembol-ay partition'ı işlendi; `raw_archives_retained=false`. Ham ZIP'ler artifact'e alınmadı.
- Karşılaştırma, manifestteki aynı coin ve aynı yıl olay-kontrol eşleştirmesiyle yapıldı: 4 coin × 2 yıl = **8 eşleştirilmiş çift**. 16 anchor, 16 bağımsız çift değildir.
- Son 6/12/24/48 saatlik pencerelerde olay tarafında p95 notional payı 7/8, 6/8, 7/8, 7/8 çiftte daha yüksekti. p99 notional payı ise tüm ufuklarda yalnızca 5/8 çiftte daha yüksekti.
- p99 işlem sayısı/dakika olaylarda sırasıyla 7/8, 6/8, 5/8, 6/8 çiftte yüksekti; ancak toplam quote hacmi/dakika da 7/8, 6/8, 6/8, 6/8 çiftte yüksekti. Bu nedenle mutlak kuyruk sayıları genel aktivite artışından ayrıştırılmış değildir.
- Taker buy share tutarlı ayrışmadı; whale notional share olaylarda üstünlük göstermedi.
- Tam metrikler, örneklem ve sınırlamalar: [PUMP-07 kaynak-kısıtlı sonuç raporu](PUMP07_RESOURCE_BOUNDED_RESULTS.md).
- **Karar: INCONCLUSIVE.** p95 notional payı aday bir araştırma ipucu; yalnızca 8 çiftteki gözlemsel fark, bağımsız OOS erken uyarı kanıtı değildir. P99 payı ve yön bilgisi doğrulamayı desteklemiyor.
- Sonraki aşama: eşik veya kuralı bu küçük örneklem üzerinde optimize etmeden, bağımsız ve daha geniş kronolojik örneklem için ön kayıt hazırlamak. P95 payı genel hacim artışından ayrıştırılmalı; precision, recall, PR-AUC, coin-gün başına yanlış alarm ve lead-time ölçülmeli. 4,984 GB'lık orijinal 8 coin örneklemi doğrudan indirilmeden önce yeni kaynak-kısıtlı örneklem/partition tasarımı ve HEAD maliyet kontrolü yapılmalı.
- **MEAFLOW72 etkisi:** Yok. Ana stratejiye ve ana dala dokunulmadı.



### 9.9. PUMP-08 — P95 notional payı ana hipotez olarak seçildi (2026-12-03)

- Kullanıcı kararı: PUMP araştırmasında P95 notional payı ile devam edilecek. P99 ana sinyal olmayacak; yalnızca ikincil tanısal karşılaştırma olarak tutulacak.
- Yeni ön kayıt planı: [PUMP-08 P95 doğrulama planı](PUMP08_P95_VALIDATION_PLAN.md), commit `31b871d76a3fa934065cfa92197162919bacff4e`.
- P95 özelliği sabitlendi: bireysel aggTrade quote notional'ı, yalnızca önceki 30 tamamlanmış UTC gününden hesaplanan sembole özgü P95 eşiğiyle karşılaştırılır; eşiği aşan işlemlerin quote notional toplamı, aynı penceredeki toplam aggTrade quote notional'ına bölünür. Çok saatli pencere payı, dakika paylarının ortalaması değil, toplam kuyruk notional / toplam notional oranıdır.
- Önceki 8 çiftlik pilotta eşik/kural optimizasyonu yapılmayacak. Yeni örneklem PUMP-02 etiketlerinden, özellik değerlerine bakılmadan ve önceden kaydedilmiş likidite/kapsam tabakalarıyla seçilecek.
- 2025 geliştirme, 2026 kronolojik OOS holdout olarak ayrılacak; 2026 üzerinde ayar yapılmayacak. Örtüşen etiket pencereleri purge edilecek.
- Kritik karıştırıcı kontrolü: toplam quote hacmi, işlem sayısı ve gerçekleşen volatilite. P95 özelliği bunların ötesinde bilgi eklemiyorsa hipotez reddedilecek.
- Precision/recall/PR-AUC ve coin-gün başına yanlış alarm yalnızca sürekli, tam zaman damgalı coin-gün kapsaması ve 2025'te dondurulmuş alarm kuralı varsa raporlanacak. Sadece örneklenmiş olay/kontrol pencerelerinden bu metrikler iddia edilmeyecek.
- **Durum: PRE-REGISTERED DESIGN.** Henüz yeni örneklem manifesti oluşturulmadı, yeni piyasa arşivi indirilmedi ve PUMP-08 tahmin testi çalıştırılmadı. Sıradaki adım PUMP-02 etiket artifact'inden yalnızca etiket/kapsam bilgisiyle aday envanteri çıkarmak; ardından manifest ve HEAD-only byte denetimi yapmak.
- **MEAFLOW72 etkisi:** Yok. Ana stratejiye veya ana dala hiçbir değişiklik yapılmadı.


### 9.10. PUMP-08 bağımsız etiket örneklemi ve HEAD-only audit başlatıldı (2026-12-04)

- PUMP-02 event/control artifact'i (Run 47056813203, Artifact 15701271584) indirildi ve yerel olarak yalnızca etiket/kapsam alanları incelendi. Artifact SHA-256: `259e4438b4dd3522091d2af8a6c5e03ac4a75ab2016ea59c56a6fc81a45a548d`.
- Seçim hedefi: 24h +20% ilk eşik geçişi, en az bir bağlı eşleştirilmiş kontrolü olan sembol-yıl olayları. 2025 ve 2026'nın her ikisinde uygun olayı olan semboller kullanıldı.
- Önceki PUMP-07 örneklemlerinde kullanılan 11 sembol dışlandı. Kalan 397 sembol, PUMP-02 saatlik kapsama satır sayısına göre dört eşit sayılı tabakaya ayrıldı. Seed=707 ve SHA256 sıralamasıyla her tabakadan dört sembol seçildi (16 coin).
- Her coin-yıl için kronolojik ortanca uygun olay seçildi; o olaya bağlı kontrollerden SHA256 ile deterministik tek kontrol seçildi. Hiçbir PUMP-07/P95/P99 özellik değeri veya sonuç metriği seçimde kullanılmadı.
- Örneklem: 16 sembol, 32 olay-kontrol çifti, 64 anchor. Semboller: FUSDT, ZKJUSDT, MITOUSDT, ZORAUSDT, ZEREBROUSDT, PIPPINUSDT, HIVEUSDT, GPSUSDT, PORTALUSDT, 1000PEPEUSDT, ALICEUSDT, PIXELUSDT, LPTUSDT, STXUSDT, CYBERUSDT, WLDUSDT.
- Manifest: [PUMP08_SAMPLE_MANIFEST.json](PUMP08_SAMPLE_MANIFEST.json), commit `03db40570ac68c8b9092f9501029fde9bbd13784`.
- HEAD-only denetim kodu: `research/pump08_p95_size_audit.py`, commit `48c9d9d4a373ea258866b850f36487d1250bb54d`. Workflow: `.github/workflows/pump08-p95-size-audit.yml`, commit `bf9016eb5ef5c7ad29cd980d5ed8f1702ebe77e6`.
- Ön manifest hesaplaması: 140 benzersiz sembol-ay partition'ı ve 280 arşiv/checksum HEAD kontrolü. Bu sayı indirme değildir; gerçek byte toplamı ve erişilebilirlik Actions denetimiyle doğrulanacak.
- GitHub Actions Run [47202575341](https://github.com/MeaAi/mea/actions/runs/47202575341) başlatıldı; son kayıt anında HEAD denetimi sürüyor. Henüz hiçbir piyasa ZIP arşivi indirilmedi.
- Sonraki kapı: HEAD denetimi tamamlanınca 404/eksik ayları ve toplam byte maliyetini incelemek. Bütçe/erişilebilirlik uygun değilse veri indirmeden önce manifesti yalnızca önceden tanımlı kapsama/byte kurallarıyla daraltmak; özellik sonuçlarına göre seçim değiştirmemek.- **MEAFLOW72 etkisi:** Yok; ana stratejiye ve ana dala dokunulmadı.
### 9.11. PUMP-08 aylık arşiv HEAD denetimi — erişim PASS, indirme ertelendi (2026-12-04)

- GitHub Actions Run [47202575341](https://github.com/MeaAi/mea/actions/runs/47202575341) tamamlandı; job `audit` başarılı.
- Artifact: `pump08-p95-size-audit`, ID `15772482878`, 19.202 byte; SHA-256 `be2f89e7a7bc94008e3f1fd1477b6fa653b2ea36b47ed2169b58908782e57ed9`.
- Denetim kapsamı: 16 coin, 32 olay anchor'ı, 32 kontrol anchor'ı, toplam 64 anchor; 140 sembol-ay partition'ı.
- 280 arşiv + CHECKSUM çifti kontrol edildi; **280/280 çiftin ikisi de HTTP 200**, erişilemeyen/bilinmeyen çift 0.
- HEAD Content-Length toplamı **8.349.373.836 byte (~8,349 GB decimal)**. Bunun 8.141.142.769 byte'ı aggTrades (~8,141 GB; toplamın yaklaşık %97,5'i), 208.231.067 byte'ı 1m klines (~0,208 GB).
- En büyük sembol maliyetleri: 1000PEPEUSDT 2,586 GB; PIPPINUSDT 0,812 GB; WLDUSDT 0,730 GB; FUSDT 0,584 GB; ZEREBROUSDT 0,550 GB.
- Bu çalışma yalnızca HEAD ve CHECKSUM metadata kontrolüdür. **Hiçbir piyasa ZIP'i indirilmedi.**
- Ayrıntılı rapor: [PUMP-08 aylık arşiv denetimi](PUMP08_ARCHIVE_AUDIT_2026-12-04.md), commit `9c73225d432e57b4a3990c64d61481757a2d14d4`.
- Karar: **ERİŞİLEBİLİRLİK PASS; EXTRACTION BEKLEMEDE.** 8,349 GB sıkıştırılmış maliyet, özellikle tam aylık aggTrades arşivleri nedeniyle yüksek. Veri indirmeden önce yalnızca önceden sabitlenmiş anchor'ların 78 günlük geçmiş günlerini hedefleyen günlük arşiv tasarımı için ayrı HEAD boyut denetimi yapılacak. Örneklem ve özellikler byte maliyetine/özellik değerlerine bakarak değiştirilmeyecek.
- P95 notional share birincil özellik, P99 yalnızca ikincil tanısal karşılaştırma olarak kalır. PUMP-08 tahmin sonucu henüz yok; 2025 geliştirme / 2026 kronolojik OOS ayrımı değişmedi.
- **MEAFLOW72 etkisi:** Yok; ana strateji ve ana dal değiştirilmedi.


### 9.12. PUMP-08 günlük aggTrades arşiv denetimi başlatıldı (2026-12-04)

- Aylık aggTrades arşivlerinin 8,141 GB maliyeti nedeniyle, aynı 64 anchor ve 78 günlük geçmişi koruyarak yalnızca gereken UTC günlerinin günlük aggTrades ZIP'lerini denetleyen HEAD-only betik eklendi.
- Betik: `research/pump08_daily_aggtrades_size_audit.py`, commit `ef72d5ffb0223df53bcbf156cf2d23e3712a9d9a`.
- Workflow: `.github/workflows/pump08-daily-aggtrades-audit.yml`, commit `78feebef91ab9ab437b4dfa3cb3da5784d07e1b5`.
- Günlük arşiv tasarımı, klines tarafını değiştirmiyor; 0,208 GB aylık klines kapsamı ayrı tutulacak. Bu aşamada yalnızca günlük aggTrades arşivlerinin erişilebilirliği ve sıkıştırılmış byte maliyeti ölçülüyor.
- GitHub Actions Run [47205470487](https://github.com/MeaAi/mea/actions/runs/47205470487) başladı; son kontrol anında HEAD denetimi sürüyordu. Henüz sonuç/artifact yok ve hiçbir piyasa ZIP'i indirilmedi.
- Sonraki kapı: günlük denetim tamamlanınca erişim oranı, günlük aggTrades toplam byte'ı ve 0,208 GB klines ile birleşik maliyet raporlanacak. Günlük arşivlerin eksik olması veya maliyetin yeterince düşmemesi hâlinde extraction başlamayacak.
- **MEAFLOW72 etkisi:** Yok.


### 9.13. PUMP-08 günlük aggTrades HEAD denetimi — erişim PASS, extraction ertelendi (2026-12-04)

- GitHub Actions Run [47205470487](https://github.com/MeaAi/mea/actions/runs/47205470487) başarıyla tamamlandı.
- Artifact: `pump08-daily-aggtrades-size-audit`, ID `15777320126`, 230.056 byte; SHA-256 `0634b3407e5bde7496fbfbe24a035d4dd9d81647e381b2bdbe86655450e468c9`.
- Denetim 16 sembol, 64 anchor ve 78 günlük geçmişi kapsadı. 3.483 benzersiz sembol-gün için günlük aggTrades ZIP + CHECKSUM çifti kontrol edildi; **3.483/3.483 çiftte her iki endpoint HTTP 200**, eksik/bilinmeyen 0.
- Günlük aggTrades sıkıştırılmış boyutu **6.644.288.766 byte (~6,644 GB decimal)**. Önceden denetlenen aylık 1m klines boyutu 208.231.067 byte; toplam tahmini indirme **6.852.519.833 byte (~6,853 GB)**.
- Aylık aggTrades arşivlerine göre (~8,141 GB) günlük yöntem yalnızca ~1,497 GB / %18,4 tasarruf sağlıyor; buna karşılık 3.483 günlük dosya ve checksum isteği var. HEAD audit yaklaşık 30 dakika sürdü.
- Ayrıntılı rapor: [PUMP-08 günlük aggTrades denetimi](PUMP08_DAILY_AGGTRADES_AUDIT_2026-12-04.md), commit `8cdc571beb88b070134b1e90ee6901fe6741ad7a`.
- Karar: **ERİŞİLEBİLİRLİK PASS; EXTRACTION ERTELENDİ.** 6,853 GB ve binlerce dosya indirme/parse yükü, mevcut 45 dakikalık workflow bütçesiyle güvenli/gerçekçi değil. Ham aggTrades indirilmedi.
- Sonraki adım: örneklemi, anchor'ları, 30 tamamlanmış UTC günlük P95 eşiğini ve 6/12/24/48h kesin P95 notional share tanımını değiştirmeden, daha az ham veriyle tam özellik hesaplayabilecek bir yöntem araştırılacak. Yaklaşım yaklaşık değer üretirse birincil P95 özelliği yerine kullanılamaz. Tam ve düşük hacimli bir yöntem bulunamazsa çok GB'lık indirme öncesinde kullanıcıdan onay alınacak.
- P95 birincil; P99 ikincil tanısal; 2025 geliştirme / 2026 OOS. PUMP-08 tahmin sonucu henüz yok.
- **MEAFLOW72 etkisi:** Yok.


### 9.14. PUMP-08 veri penceresi düzeltmesi — 78 gün yerine matematiksel minimum (2026-12-04)

- Özellik tanımı yeniden denetlendi: 48 saatlik anchor-öncesi skor penceresindeki en eski dakika için P95 eşiği, önceki 30 tamamlanmış UTC takvim gününden hesaplanır. Dolayısıyla gerekli günlük arşiv aralığı anchor UTC tarihinden 32 gün öncesi ile anchor tarihi arasıdır (33 tarih, iki uç dahil); 78 günlük tarih farkı gereksiz aşırı indirmeydi.
- Manifest `lookback_days: 78` → `32` olarak düzeltildi. Commit `546a92e1377d30a7f0307a01e6a0cac299fc62c4`. Coinler, olay/kontrol timestamp'leri, deterministik seçim, etiketler, P95 tanımı ve 2025/2026 ayrımı değişmedi.
- Validasyon planı bu matematiksel gerekçeyle güncellendi; commit `667668f942e5e79e06cab6bb1bd730395d209a8e`.
- Tamamlanmış 78 günlük HEAD audit'inin metadata kayıtları düzeltilmiş 33 günlük aralığa filtrelendi: **1.813 benzersiz sembol-gün**, 3.141.824.590 byte aggTrades (~3,142 GB); aylık 1m klines 208.231.067 byte ile birleşik tahmin **3.350.055.657 byte (~3,350 GB)**. Bu, 78 günlük günlük-aggTrades tahmininden %52,7 daha düşük. Hesap yalnızca HEAD Content-Length verilerinden; henüz piyasa arşivi indirilmedi.
- Ayrıntılı düzeltme raporu: [PUMP-08 veri penceresi düzeltmesi](PUMP08_DATA_WINDOW_CORRECTION_2026-12-04.md), commit `96417b3cce45b1a74321d8c8dd4efcdbd01833a4`.
- Düzeltilmiş manifesti bağımsız doğrulayan yeni HEAD-only işler: günlük aggTrades [47211255664](https://github.com/MeaAi/mea/actions/runs/47211255664), aylık klines [47211255199](https://github.com/MeaAi/mea/actions/runs/47211255199). Sonuçları henüz bekleniyor.
- Karar: veri kapsamı matematiksel olarak daraltıldı; extraction henüz başlamadı. İki taze denetim tamamlanıp extractor disk/süre stratejisi kontrol edilmeden 3,350 GB veri indirilmez.
- P95 birincil, P99 ikincil tanısal. **MEAFLOW72 etkisi yok.**


### 9.15. PUMP-08 exact-window extraction authorized and started (2026-12-04)

- Kullanıcı 3,350,055,657 byte (~3,350 GB decimal) birleşik HEAD tahmini için açık onay verdi.
- Exact 32-day-offset / 33-date kapsamı için yenilenen HEAD-only workflow'ları başarıyla tamamlandı: daily aggTrades Run [47211255199](https://github.com/MeaAi/mea/actions/runs/47211255199), monthly archive audit Run [47211255664](https://github.com/MeaAi/mea/actions/runs/47211255664). Her iki job da başarılı.
- PUMP-08 günlük aggTrades extractor eklendi: `research/pump08_p95_daily_extract.py`, commit `f63cdf6d758c110e3ff8ea42e8d0054799acbbdf`.
- İzole GitHub Actions workflow eklendi: `.github/workflows/pump08-p95-extract.yml`, commit `ae7abd12b5b6c31d921ed0c0115b9a6085c1751c`.
- Extraction Run [47214859488](https://github.com/MeaAi/mea/actions/runs/47214859488) başlatıldı; son kontrolde job `extract` çalışıyordu. Bu çalışma günlük aggTrades ZIP'lerini indirip SHA-256 CHECKSUM doğrulaması yapar, P95 eşiklerini yalnızca önceki 30 tamamlanmış UTC gününden kurar, ham ZIP ve checksum dosyalarını işleme sonrası siler.
- Çıktı tasarımı: 6/12/24/48 saatlik anchor-exclusive P95 notional share, P95-tail quote notional, toplam quote notional, aggTrade sayısı ve QA. Ham arşivler artifact'e dahil edilmez.
- Önemli sınırlama: bu workflow henüz kârlılık testi değildir. Artifact tamamlanıp QA doğrulanmadan hiçbir PUMP-08 ilişki/başarı sonucu açıklanmayacak. Sonraki analizde 2025 development ve 2026 chronological OOS eşleşmeleri, hacim/işlem sayısı aktivite tabanlarına karşı incelenecek.
- **MEAFLOW72 etkisi:** Yok; yalnızca `research/pump07-early-accumulation` dalında değişiklik yapıldı.


### 9.16. PUMP-08 daily aggTrades extraction and first paired comparison (2026-12-04)

- Extraction Run [47214859488](https://github.com/MeaAi/mea/actions/runs/47214859488) completed successfully; artifact `pump08-p95-features`, ID `15782616175`, 125,226 bytes, SHA-256 `b05f3128ba94d9a7ca55523d9ae75a1898e7c8e81890ce87c259f4d0b6cc347e`.
- Artifact QA: 16 symbols, 64 anchors, 32 symbol-year event/control pairs, 1,813 daily aggTrades archives; total actual compressed aggTrades bytes **3,141,824,590 (~3.142 GB)**. Feature CSV has 256 rows (64 anchors × 4 horizons). Raw ZIPs were not retained.
- All feature shares were non-null; range 0.233–0.828. Observed active-trade minutes range 350–2,880 per window; this is activity minutes, not missing-minute coverage, because no-trade minutes contribute zero to quote-notional numerator and denominator.
- Preliminary paired comparison, event minus matched control, 2026 OOS (n=16):
  - 6h: event higher 6/16; median paired difference -3.52 percentage points; exact two-sided sign test p=0.4545.
  - 12h: 5/16; median paired difference -3.34 pp; p=0.2101.
  - 24h primary: 6/16; median paired difference -3.71 pp; p=0.4545.
  - 48h: 5/16; median paired difference -2.15 pp; p=0.2101.
- 2025 development direction was also weak: event higher 7/16, 7/16, 8/16, 8/16 respectively; median paired differences were -1.10, -0.83, -0.67, -0.71 pp.
- Activity baseline at primary 24h: total aggTrade quote notional was higher at event anchors in 14/16 OOS pairs; aggTrade count higher in 13/16. However P95 notional share was higher only 6/16. This suggests raw activity increase is not the same as increased P95-tail concentration; confounder adjustment is still required.
- Preliminary decision: **NO PASS / no predictive evidence in the initial paired comparison.** Do not promote or use as an alert. Formal final decision waits for minute-kline realized-volatility and activity-baseline validation; do not tune thresholds or change sample.
- Kline baseline extractor added: `research/pump08_kline_baseline_extract.py`, commit `00c5bc58a3b9a0318cefe6eea88a2119cf6a672e`; workflow `.github/workflows/pump08-kline-baseline.yml`, commit `2fe11ec25d9d58f73fcec1c5841b15c4647fad9b`.
- Kline baseline Run [47224685836](https://github.com/MeaAi/mea/actions/runs/47224685836) started. It will calculate exact 6/12/24/48h 1m close-to-close realized volatility with completeness checks. This uses the previously approved monthly-kline portion of the data budget; it does not re-download aggTrades.
- **MEAFLOW72 impact:** none; all changes remain on the PUMP research branch.


### 9.17. PUMP-08 P95 final validation — FAIL (2026-12-04)

- Kline realized-volatility baseline Run [47224685836](https://github.com/MeaAi/mea/actions/runs/47224685836) completed successfully; artifact `pump08-kline-baseline`, ID `15782808208`.
- QA: 16 symbols, 64 anchors, 56 monthly kline archives, 256 rows (64 anchors × 4 horizons). All 256 rows have zero missing closes; P95/kline join matched 256/256 rows.
- 2026 chronological OOS (16 matched pairs): P95 share event higher 6/16, 5/16, 6/16, 5/16 for 6/12/24/48h; median paired differences -3.52, -3.34, -3.71, -2.15 percentage points. Exact two-sided sign-test p-values 0.4545, 0.2101, 0.4545, 0.2101.
- 2025 development: event higher 7/16, 7/16, 8/16, 8/16; median paired differences -1.10, -0.83, -0.67, -0.71 pp. Thus no positive median P95-share effect in either period.
- 2026 OOS activity baseline: realized volatility event higher 13/16, 14/16, 14/16, 14/16; total quote notional higher 12/16, 11/16, 14/16, 13/16; aggTrade count higher 12/16, 13/16, 13/16, 12/16. At primary 24h, volatility and total notional were each higher 14/16, trade count 13/16, while P95-tail share was higher only 6/16.
- No multivariable adjusted model is claimed as reliable with only 16 OOS pairs. The preregistered primary paired comparison fails the consistent OOS association / incremental activity-baseline criterion. No 2026 tuning and no sample changes were made.
- Final report: [PUMP-08 P95 final validation](PUMP08_P95_FINAL_VALIDATION_2026-12-04.md), commit `4352609d8ac9ee74adaded54bb6d9ee586d4be28`.
- **Decision: FAIL for this registered P95 notional-share early-warning hypothesis in this sample.** Do not use as an alert, promote, or repackage this same feature under another name. Any genuinely new hypothesis requires separate preregistration and independent validation.
- **MEAFLOW72 impact:** none; main strategy and main branch remain unchanged.


### 9.18. PUMP-09 trade-size distribution transition — literature review and plan (2026-12-04)

- PUMP-08 P95-tail share remains **FAIL**; no retuning/relabeling of that failed feature.
- Literature review: tick-by-tick crypto research reports stealth trading may appear in medium/small trade sizes (Finance Research Letters, 2024, https://doi.org/10.1016/j.frl.2023.104909); a multi-exchange study documents temporal clustering and intraday timing of crypto jumps (Digital Finance, 2024, https://doi.org/10.1007/s42521-024-00116-1).
- Binance USDⓈ-M aggTrades are compressed: same-price/same-taking-side trades within roughly 100 ms are aggregated; RPI orders are not separately tagged. Do not infer unique whale/participant identities from these records. Source: https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
- Proposed distinct question: whether the composition and arrival rate of trade-size bands (medium through extreme, thresholds from prior 30 completed UTC days only), together with completed-1m jump clustering/acceleration, shifts before upward events beyond activity baselines. This is not a single P95 share.
- PUMP-07 P99 and simple flow results remain weak and will not be repackaged. Candidate bands/features and safeguards are listed in [PUMP-09 plan](PUMP09_TRADE_SIZE_DISTRIBUTION_PLAN_2026-12-04.md), commit `8397c2af6fbb2fe7f8bb3a6d663a37ab2b163e0d`.
- Critical validation limitation: 2026 PUMP-08 OOS was already inspected; any PUMP-09 analysis on those anchors is exploratory/diagnostic, not an untouched holdout. Confirmatory evaluation requires a frozen prospective holdout (e.g. future 2027 coin-days) with continuous coverage.
- Raw aggTrades were not retained after PUMP-08; re-computing distribution bands would require another extraction/download. Exact-window prior compressed size was ~3.142 GB, but fresh cost may differ. **No extraction, download, code, or test started; wait for explicit user approval of new data budget.**
- **MEAFLOW72 impact:** none; main strategy and main branch unchanged.


### 9.19. PUMP-09 kapsamlı plan revizyonu — derivatives + cross-market (2026-12-04)

- Kullanıcı yeni veri indirme/test onayı vermedi; talep önce daha kapsamlı araştırma planı hazırlanması yönünde. Bu nedenle hiçbir yeni piyasa verisi indirilmedi ve test başlatılmadı.
- Önceki PUMP-09 taslağının aggTrades boyut dağılımına fazla odaklandığı tespit edildi. Binance Vision USD-M Futures arşiv kataloğunda `metrics` (OI/long-short istatistikleri), `fundingRate`, `markPriceKlines`, `indexPriceKlines`, `premiumIndexKlines` ve standart piyasa verileri bulunduğu için plan genişletildi. Resmî kaynaklar: https://github.com/binance/binance-public-data ve https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
- Yeni öncelik sırası: H1 OI artışı/fiyat tepkisi (OI tek başına yön göstermez); H2 funding/premium/crowding; H3 futures-spot ve coinler arası fiyat keşfi/yayılımı; H4 çoklu işlem-boyutu bantları (ikincil); H5 jump clustering (yalnızca tamamlanmış geçmiş barlar).
- OBI/OFI, whale imbalance, maker absorption, PUMP-01, PUMP-03/05/06, PUMP-07 P99/directional flow ve PUMP-08 P95 aynı isimle veya farklı adla tekrar edilmeyecek. Order-book imbalance/depth primary test dışı bırakıldı.
- Önemli sınırlamalar plana eklendi: REST OI history yalnızca son bir ay; tarihsel testte Vision metrics arşivleri ve gerçek dosya QA gerekli. aggTrades 100ms same-price/same-side agregasyonudur; yatırımcı kimliği/whale kimliği değildir. Tarihsel liquidation snapshot mevcut varsayılmayacak. Dosya yayın gecikmeleri, timestamp birimleri, delisted coin coverage ve non-commercial veri lisansı denetlenecek.
- Validasyon düzeltmesi: 2025/2026 PUMP-08 anchor'ları görülmüş olduğundan yeni parametre araması için untouched OOS sayılamaz. Kesin doğrulama, kural dondurulduktan sonra sürekli coin-day kapsamlı ileriye dönük holdout ile yapılmalı.
- Yeni plan: [PUMP-09 comprehensive research design](PUMP09_TRADE_SIZE_DISTRIBUTION_PLAN_2026-12-04.md), commit `4b3a499d6fbc0f965502ea16d3d77456ef128e77`.
- Sonraki adım yalnızca Stage 0: sıfır indirme ile arşiv HEAD/checksum/şema/byte ve kapsam denetimi. Yeni indirme veya extraction için kullanıcıdan ayrıca onay alınacak.
- **MEAFLOW72 etkisi:** yok; ana strateji ve ana dal değiştirilmedi.


### 9.20. PUMP-09 Stage 0 HEAD-only inventory implementation and Binance metrics data-quality review (2026-12-04)

- PUMP-09 planına uygun olarak veri indirmeden arşiv erişilebilirliği/byte envanteri için izole script ve workflow eklendi:
  - Script: `research/pump09_stage0_archive_inventory.py`, commit `6bc59de8eaeedd9922db973aa53daf1f09367638`.
  - Workflow: `.github/workflows/pump09-stage0-inventory.yml`, commit `87da8a5808e93e339582c870cddf4fbc9e6d8024`.
  - Plan güncellemesi: commit `f96b35431e5677562c88ff0eaee850bcf3c2a8ee`.
- Envanter yalnızca fizibilite örneklemi: PUMP-08 önceden sabitlenmiş dört coverage stratum'undan ilk sembol (FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT), toplam 16 event/control anchor. Bu örneklem yeni tahmin testi veya doğrulama OOS'u değildir.
- HEAD-only kapsamı: metrics günlük ZIP+CHECKSUM (anchor tarihi ve önceki 32 takvim günü); 1m USD-M futures/spot/mark/index/premium klines (48h lookback için ilgili üç UTC tarih); fundingRate aylık ZIP+CHECKSUM (anchor ayı ve önceki ay). Status, Content-Length, Last-Modified ve ETag kaydedilir.
- Script piyasa ZIP'lerini indirmez. ZIP içeriği okunmadığı için kolon/şema doğrulaması **yapılmaz**; şema denetimi ancak ayrıca onaylanmış küçük bir örnek extraction ile mümkündür.
- Kod commit'lerinden sonra matching Actions run/artifact henüz doğrulanamadı. Bu nedenle **envanter sonucu yoktur**; erişim oranı veya toplam byte iddiası yapılmıyor.
- Güncel Binance Public Data README, günlük dosyaların ertesi gün; aylık dosyaların ayın ilk pazartesi günü yayımlandığını belirtiyor: https://github.com/binance/binance-public-data/blob/master/README.md
- Binance public-data issue #491 açık; USD-M metrics `create_time` ölçüm/etiketleme semantiğinin 2026-06-25'te 5 dakika kaydığı ve ardışık dosyalarda aynı etiketli satır oluştuğu iddiasını kanıtlarıyla sunuyor. Issue #509 OI miktar birimi, timestamp ve arşiv yayın kökenini; #513 long/short alanlarının tanımı, popülasyonu ve gerçek zamanlı erişilebilirliğini soruyor. Bunlar açık veri tanımı sorularıdır; Binance tarafından teyit edilmiş düzeltme olarak kabul edilmedi:
  - https://github.com/binance/binance-public-data/issues/491
  - https://github.com/binance/binance-public-data/issues/509
  - https://github.com/binance/binance-public-data/issues/513
- Araştırma kuralı: ertesi gün yayımlanan arşiv satırı, kendi `create_time` etiketinde canlı olarak biliniyordu varsayılmayacak. Tarihsel OI/funding özelliği ancak gözlem zamanı, ölçüm penceresi, birim ve gerçek yayın gecikmesi doğrulanırsa canlı uyarı özelliği sayılabilir.
- **Hiçbir piyasa ZIP'i indirilmedi; tahmin testi çalıştırılmadı.** Yeni indirme/extraction için ayrıca kullanıcı onayı gerekir.
- **MEAFLOW72 etkisi:** yok; yalnızca PUMP araştırma dalı değişti.


### 9.21. PUMP-09 Stage 0 first HEAD inventory results (2026-12-04)

- First Stage 0 run: GitHub Actions run `47242662990`; artifact `15792465116`; artifact ZIP SHA-256 `eac11075db3f194738205f11486c06f8cdbd5beded0d686b8cd1f8aab954b6f3`.
- JSON artifact downloaded and parsed. It reports 724 unique archive/CHECKSUM pairs across 4 pre-registered feasibility symbols and 16 event/control anchors:
  - 709 pairs HTTP 200/200.
  - 15 pairs HTTP 404/404.
  - Zero market ZIP downloads; this was a HEAD-only metadata audit.
  - Known compressed size for existing archives: 12,170,682 bytes (~12.17 MB).
- By type: metrics 461/461; USD-M futures 1m klines 48/48; markPriceKlines 48/48; indexPriceKlines 48/48; premiumIndexKlines 48/48; monthly fundingRate 23/23; spot daily 1m klines 33/48.
- All 15 missing pairs were spot daily archives:
  - FUSDT: 2025-10-08, 2025-10-09, 2025-10-10.
  - ZEREBROUSDT: 2025-06-07 to 2025-06-09; 2025-06-20 to 2025-06-22; 2026-07-17 to 2026-07-19; 2026-09-02 to 2026-09-04.
- Do not yet classify these as missing spot history: monthly spot archives may exist. Follow-up script commit `020168f2e8d3a19fbd8a7fb79d5a262e76300c25` adds HEAD-only checks for corresponding monthly spot kline files. Its result is pending and must not be invented.
- HEAD audit confirms archive availability and declared sizes only; it does not validate ZIP integrity against checksum contents, CSV schema, timestamp units or observation semantics. No archive bytes were downloaded or inspected.
- Workflow API status remained `in_progress` after artifact creation; this is recorded as an Actions status anomaly. Artifact itself was successfully retrieved and parsed.
- Plan results update commit: `258f2b8004b8e1561a96bc81a4f0c62d0d4f0e35`.
- **No prediction test ran; MEAFLOW72 remains untouched.**


### 9.22. PUMP-09 Stage 0 monthly spot fallback results (2026-12-04)

- Follow-up workflow run `47243144996` completed successfully on branch `research/pump07-early-accumulation`; artifact `15793415151`, 46,067 bytes, SHA-256 `859e30f222d8491510c3e84dd468e05a79bd9661285ed53219dcb7cbfd4ca961`. The Actions API now reports `completed / success`.
- Combined HEAD-only inventory: 737 unique archive/CHECKSUM pairs; 734 HTTP 200/200; 3 HTTP 404/404. Known compressed bytes across all existing archive entries: 22,293,314 bytes (~22.29 MB). This includes the previously counted 12.17 MB daily/other inventory plus 10,122,632 bytes of existing monthly spot archives.
- Monthly spot fallback: 13 symbol-month pairs checked; 10/13 archive+CHECKSUM pairs HTTP 200/200; 3/13 HTTP 404/404. The three missing monthly archives are ZEREBROUSDT 2025-06, 2026-07 and 2026-09.
- Consequence for daily gaps: FUSDT 2025-10 monthly spot archive exists, so its missing daily files (Oct 8–10) may be recoverable from the monthly ZIP. ZEREBROUSDT daily gaps in June 2025, July 2026 and September 2026 have no matching monthly archive in this metadata check (12 missing daily dates total). Archive presence does not prove those exact candles are complete; archive members/schema were not inspected.
- By-kind monthly spot: 10 available archives, 10,122,632 known compressed bytes. No market ZIP downloaded; all checks were HEAD/checksum metadata only. Schema, timestamp semantics and candle completeness remain unverified.
- Script follow-up commit: `020168f2e8d3a19fbd8a7fb79d5a262e76300c25`. Plan updated with results; MEAFLOW72 unchanged.
- Next gate: determine whether a low-volume, separately approved sample download/extraction is worth the cost to inspect schema and validate the FUSDT monthly archive recovery plus missing ZEREBRO periods. Do not start download/extraction without explicit user approval.


### 9.23. PUMP-09 public documentation timestamp/schema audit (2026-12-04)

- Continued without downloading/extracting market data. Read Binance's official public-data README: https://github.com/binance/binance-public-data/blob/master/README.md
- Confirmed official README statement: Spot timestamps from 2025-01-01 onward are microseconds. Its USD-M Futures kline example uses millisecond timestamps. This creates a concrete cross-market alignment hazard for 2025+ Spot/Futures features; pipeline must normalize timestamps by dataset/source and validate exact candle open/close boundaries before joining.
- Official README also states daily archives are published the next day and monthly archives on the first Monday. Historical archive availability is not equivalent to real-time feature availability.
- The README's documented examples do not specify the historical USD-M `metrics` archive's complete schema, OI units, time-window semantics or precise publication latency. Those remain unresolved and cannot be filled by assumptions or third-party field descriptions.
- Decision: Stage 0 metadata audit is complete, but Stage 1 feature construction is blocked until either a separately approved minimal archive inspection verifies the schema/timestamp/availability rules, or an authoritative source fully resolves them. No ZIP downloaded; no test run; no prediction claim.
- MEAFLOW72 untouched.


### 9.24. PUMP-09 historical OI API availability audit (2026-12-04)

- Checked current official Binance USDⓈ-M Futures Market Data documentation for `/futures/data/openInterestHist` and `/fapi/v1/openInterest`: https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
- Official `openInterestHist` endpoint exposes periods including 5m through 1d, but states that only the latest **one month** of data is available. It also states that intervals with no trades may be omitted and are not backfilled. Therefore this REST endpoint cannot serve as a historical validation/reconstruction source for the 2025–2026 event windows in PUMP-09.
- The present OI endpoint returns current open interest and a transaction-time field; it is not a historical intraday series. Do not substitute current OI for past values or use current REST results to validate old archive rows.
- Consequence: historical metrics archive is the only candidate among these public Binance sources for older 5-minute OI statistics, but the archive's field units, measurement interval, timestamp labeling and first-publication time remain unresolved. A delayed daily archive cannot be treated as point-in-time live data solely from its row timestamp.
- Decision unchanged: no Stage 1 OI/funding feature test until archive schema and point-in-time availability are established. No market ZIP downloaded, no extraction, no prediction test. MEAFLOW72 untouched.


### 9.25. PUMP-09 metrics timestamp discontinuity evidence review (2026-12-04)

- Re-opened public Binance Public Data issue #491 and related questions #509/#513 after the API availability audit:
  - #491: https://github.com/binance/binance-public-data/issues/491
  - #509: https://github.com/binance/binance-public-data/issues/509
  - #513: https://github.com/binance/binance-public-data/issues/513
- Issue #491 presents a detailed community reproduction of a USD-M metrics labeling discontinuity at 2026-06-25: daily archive labels reportedly switch from end-of-period to start-of-period, causing duplicate 00:00 labels across adjacent files and a 5-minute shift. The report claims cross-symbol checks and comparison with public aggTrades/OI snapshots. This is substantive empirical evidence, but it remains an open community issue—not an official Binance correction or authoritative specification.
- The official USD-M REST documentation describes historical openInterestHist timestamps as end-of-period, while the archive issue reports changed behavior after 2026-06-25. This disagreement means a single global timestamp offset is unsafe.
- Conservative data rule: do not blindly shift or deduplicate metrics rows. Preserve raw timestamp and archive date; flag the 2026-06-25 boundary; if metrics are later inspected, compare the two same-labeled rows and align each column/window separately against independent records. Do not use an inferred correction as a live feature until point-in-time availability is established.
- The related #509/#513 questions still leave native OI units, field-specific aggregation intervals, long/short population definitions, archive/API mapping, revision lineage and first-publication time unresolved in the reviewed public material.
- Decision: metrics-based Stage 1 remains blocked. This evidence strengthens the reason to avoid treating metrics timestamps as reliable labels without validation. No market ZIP downloaded/extracted; no prediction test; MEAFLOW72 untouched.


### 9.26. PUMP-09 partial coin coverage accepted for exploratory research (2026-12-04)

- User clarified that the research may continue even if some coins lack complete data. Updated PUMP-09 execution policy from an all-symbol completeness mindset to feature-specific coverage cohorts.
- For each feature, include only symbol-time rows with all required source fields valid. Futures-only candidates do not require Spot; Spot/Futures basis requires both. Missing values remain null/excluded, never zero-filled.
- Record coverage by symbol/date/source/feature, event/control counts after exclusions, continuous coin-days, and potential survivorship/liquidity bias. Separate exploratory available-data findings from confirmatory claims.
- Existing 4-symbol/16-anchor Stage 0 sample remains metadata feasibility only; PUMP-08 anchors are already inspected and cannot be presented as untouched OOS. This sample alone does not establish a general predictor.
- Next action: inspect/reuse already-existing repository/project data and produce a coverage manifest before considering any additional archive download. This is not authorization to download or extract market ZIPs.
- Metrics-based H1/H2 remain blocked by unresolved schema/time-label/point-in-time availability. Kline-only H3/H5 may be explored if existing data already covers the required interval and timestamps validate.
- Plan updated: `research/PUMP09_TRADE_SIZE_DISTRIBUTION_PLAN_2026-12-04.md`, commit `05dea2de67992a9206f8f319e22ac596b0914431`.
- No new market data downloaded or extracted; no prediction test run yet. MEAFLOW72 untouched.


### 9.27. Existing repository data inventory and reuse decision (2026-12-04)

- Inspected the current research branch Git tree (metadata only; no file download). It contains a tracked `ETHUSDT_5m.csv` of 23,808,806 bytes, prior research JSON/report outputs, PUMP-07 manifests/reports, and PUMP-08 manifests/reports.
- PUMP-07 resource-bounded pilot already produced feature windows for 4 symbols (USELESSUSDT, MUBARAKUSDT, CATIUSDT, THETAUSDT): 8 matched event/control pairs, 16 anchor windows, each 48h/1m with complete timestamps. This can be reused for exploratory comparisons; it is not an independent broad-universe or continuous coin-day dataset.
- PUMP-08 expanded sample used 16 symbols / 32 matched event-control pairs (64 anchors) and its P95 notional-share hypothesis formally FAILED. Do not reuse it as a positive result or re-run P95 under another name.
- PUMP-02 recovered label artifact covered 911 symbols and 2024-01 to 2026-10, but labels/control timestamps alone are not the candidate feature panel.
- Current PUMP-09 Stage 0 outputs are HEAD metadata inventories only. The repo tree does not show a retained continuous historical metrics/OI panel. Thus existing material is enough for label/anchor-level exploratory work and some kline diagnostics, but not yet enough to test historical OI/funding features broadly or estimate false alerts per coin-day.
- Decision: reuse existing feature artifacts/labels and the tracked ETH 5m file where applicable; exclude missing coin-days feature-wise. For any new candidate that requires metrics, first inspect whether a previously generated Actions artifact already contains the needed raw/feature data; do not download a market ZIP until the user explicitly approves.
- No market ZIP downloaded/extracted and no new prediction test run during this inventory. MEAFLOW72 untouched.


### 9.28. GitHub Actions retained artifact availability check (2026-12-04)

- Queried the repository Actions artifact inventory (metadata only; no artifact ZIP downloaded or extracted) to verify which existing research outputs remain available for reuse.
- Current PUMP-09 Stage 0 combined archive inventory: artifact `15793415151`, 46,067 bytes, created 2026-12-04, expires 2027-01-03. The earlier first-run inventory artifact `15792465116` is also listed, 45,300 bytes, expires 2027-01-03.
- PUMP-08 existing outputs remain available: `pump08-p95-features` artifact `15782616175` (125,226 bytes), `pump08-kline-baseline` artifact `15782808208` (7,927 bytes), plus archive/size audit artifacts. Their expiration is 2027-01-02. These are already-inspected data/results; P95 is formally failed and must not be rerun/rebranded.
- PUMP-07 resource-bounded feature artifact `15772106813` (3,381,675 bytes) and retained raw+features artifact `15764460338` (856,434,148 bytes) remain listed; raw+features artifact expires 2027-03-03. The compact feature artifact expires 2027-01-02. These are candidates for reuse, subject to artifact contents and checksum verification when opened.
- This is only an artifact-list/availability audit. It does not establish the artifact's internal schema, feature coverage, or whether every file needed for PUMP-09 is present. No market data ZIP was downloaded; no extraction or prediction test was run.
- Next step: reuse the compact PUMP-07/PUMP-08 feature outputs and existing ETH 5m data to draft a **feature-by-feature coverage matrix** (source, symbols, date span, event/control/coin-day coverage, missingness, permitted exploratory use). Open only the minimum required existing artifact(s) to verify their internal contents. If that matrix shows a genuine gap, report the exact missing bytes and request approval before any new market archive download.
- MEAFLOW72 untouched.


### 9.29. PUMP-07 compact artifact content/coverage verification (2026-12-04)

- Retrieved existing compact artifact `15772106813` (3,381,675 bytes) from Actions and inspected its ZIP directory plus `qa_report.json`; this reused a retained research artifact and did not download any new market archive.
- Internal contents: 16 gzip CSV feature windows + QA JSON. Four symbols: USELESSUSDT, MUBARAKUSDT, CATIUSDT, THETAUSDT. QA confirms 16/16 expected anchors, 16/16 complete 48h windows, each exactly 2,880 one-minute rows; total 46,080 rows. The source extraction processed 36 symbol-month partitions.
- Verified available columns: OHLC, base/quote volume, trade count, kline taker-buy fields, aggTrade buy/sell base/quote/count, p95/p99 tail count/notional and directional tail fields, plus previously tested OFI and fixed-whale fields. These are **event/control windows only**, not continuous coin-day coverage.
- Coverage decision by feature family:
  - Kline price/volume/realized-volatility diagnostics: present for 4 symbols × 16 anchors × 48h; exploratory only. No broad continuous universe or false-alert/coin-day denominator.
  - AggTrade rate/side/tail descriptors: present in the same event/control windows; use only for QA/descriptive reuse. Prior simple imbalance/whale/OFI branches remain excluded; PUMP-08 P95 notional-share is FAIL and must not be rerun/relabelled.
  - H4 medium/small size bands and inter-arrival/burstiness: not present as retained feature columns; the compact file contains only threshold-tail summaries. Raw trade records were not retained in this compact artifact.
  - Historical OI/metrics, funding, premium/mark/index, spot/futures basis, and continuous cross-coin panel: not present in this artifact. Stage 0 HEAD metadata is not a substitute for actual feature rows.
- QA confirms continuity inside the 16 extracted windows, but it does not establish coverage between anchors. Therefore the current existing data can support descriptive event-window diagnostics only; it cannot validate a general early-warning model or false alerts per coin-day.
- Decision: reuse this artifact for coverage/diagnostic work; do not rerun failed P95/OFI/whale/imbalance hypotheses. No new market ZIP downloaded, no prediction test run. MEAFLOW72 untouched.


### 9.30. PUMP-09 feature-by-feature existing-data coverage matrix (2026-12-04)

- Created `research/PUMP09_EXISTING_DATA_COVERAGE_MATRIX_2026-12-04.md`, commit `0a48d27eb09d0cd19a896452325cabd65d5db609`.
- Matrix maps retained PUMP-07/PUMP-08 outputs, PUMP-02 labels, Stage 0 inventory and tracked ETH 5m file to PUMP-09 H1–H5. It separates event-window descriptive coverage from continuous coin-day coverage and identifies exactly which feature families remain blocked.
- Final reuse decision: current retained data is enough for limited event-window price/volume diagnostics and previously documented results, but not enough for a new broad early-warning predictor, historical OI/funding validation, or false alerts per coin-day. H4 medium/small trade-size distribution/inter-arrival features are not in the compact artifact.
- No new market archive downloaded/extracted and no prediction test run. MEAFLOW72 untouched.


### 9.31. PUMP-09 H5 jump-clustering diagnostic preregistered (2026-12-04)

- Created `research/PUMP09_H5_JUMP_CLUSTERING_DIAGNOSTIC_PLAN_2026-12-04.md`, commit `bdcb6cffc2c170300b134ed4c1342992ade7cc10`.
- Chosen next step reuses only the already-inspected PUMP-07 compact feature artifact `15772106813` (3.38 MB); no new market ZIP or raw+features artifact is authorized or needed for this diagnostic.
- Frozen exploratory features: rolling robust-scale jump count/intensity, final-hour versus prior-five-hour acceleration, directional jump asymmetry, and absolute-return concentration. Primary descriptive comparison is 6h jump intensity; 1h/12h/24h and other features are secondary.
- Design preserves the original 4-symbol / 8 matched event-control pair sample, requires strict pre-anchor candles, trailing-only robust scaling, and complete timestamp/label QA. No threshold sweep, model fitting, or use of excluded P95/OFI/whale/imbalance features.
- Important limitation: this remains an event/control-window diagnostic only. It cannot estimate false alerts per coin-day or establish a deployable early-warning model. Positive findings would require independent continuous coin-day validation.
- Execution status: **plan only; diagnostic has not yet been run**. No new market data downloaded/extracted. MEAFLOW72 untouched.


### 9.32. PUMP-09 H5 jump-clustering exploratory diagnostic completed (2026-12-04)

- Created `research/PUMP09_H5_JUMP_CLUSTERING_DIAGNOSTIC_RESULTS_2026-12-04.md`, commit `e67727ac5a245599f86840fc6e74fce0e536aad3`.
- Reused existing compact artifact `15772106813` (3,381,675 bytes). No new market archive downloaded/extracted.
- QA: 16/16 windows, 2,880 unique minutes each, 46,080 rows total; every window begins exactly 48h before its anchor and ends with the last candle closing exactly at the anchor. Primary and secondary scoring windows had complete trailing robust-scale observations.
- Frozen primary endpoint (6h jump intensity, 3× trailing 6h robust scale): event higher in 5/8 matched symbol-year comparisons; median paired difference +0.02917 jumps/minute; exact two-sided sign-test p=0.7266.
- Secondary horizons: 1h 4/8 higher (median +0.01667/min, p=1.0000); 12h 5/8 higher (median +0.01597/min, p=0.7266); 24h 4/8 higher (median -0.00208/min, p=1.0000).
- Direction was not consistent across symbols; both USELESSUSDT comparisons were negative and MUBARAKUSDT 2026 was negative. Acceleration ratio was unstable when prior-five-hour jump counts were sparse.
- Decision: **H5 is NOT validated as an early-warning signal**; do not use as live alert, tune on same anchors, or repeat under alternate thresholds. This is a small selected event/control sample and cannot estimate false alerts per coin-day.
- Next defensible route: obtain a continuous coin-day panel for a frozen universe before evaluating any genuinely new early-warning feature family. Historical OI/funding remains blocked pending schema/timestamp/first-publication validation. No further market ZIP download proposed. MEAFLOW72 untouched.


- Integrity addendum: downloaded compact ZIP SHA-256 recorded in the result report as `f52b560c54fb7a8aa66117f0efa441525e75a966262acf60a4f4e473581be5ae`; no prior expected ZIP digest was registered for an independent comparison. ZIP extraction and internal QA/schema checks succeeded. Result report amended in commit `71f1d3c0ade03c00254f490353f8bf57123c5013`.


### 9.33. PUMP-09 Actions storage and reuse audit (2026-12-04)

- Created `research/PUMP09_STORAGE_AND_REUSE_AUDIT_2026-12-04.md`.
- Paginated Actions artifact inventory across three pages: 277 artifacts, total **2,657,492,190 bytes (~2.657 GB decimal / 2.475 GiB)**.
- Three unexpired `pump07-binance-raw-and-features` artifacts were found: IDs `15753020839` (856,378,936 bytes), `15764460338` (856,434,148 bytes), and `15761619900` (856,434,148 bytes). Combined 2,569,247,232 bytes (~2.569 GB), about 96.7% of listed Actions artifact bytes.
- These are Actions artifact storage figures, not normal Git repository size or a complete account-wide quota reading.
- Storage policy: no more duplicate raw+features uploads; reuse existing valid artifacts; retain only compact features/manifests/QA/reports for new experiments; raw ZIPs ephemeral after checksum validation by default. No existing artifact was deleted.
- PUMP-08's 3.350 GB estimate is not to be pursued because the P95 hypothesis was subsequently rejected; do not rerun it.
- Next action is a no-download source/schema audit to identify the smallest possible OI/metrics/funding schema sample and exact byte estimate. No market ZIP downloaded, no prediction test run, MEAFLOW72 untouched.


### 9.34. PUMP-09 public market-data temporal integrity review (2026-12-04)

- Created `research/PUMP09_MARKET_DATA_TEMPORAL_INTEGRITY_REVIEW_2026-12-04.md`.- Reviewed Binance public-data issues #491 and #513 plus official archive/API documentation.
- Issue #491 reports USD-M metrics timestamp convention changing on 2026-06-25 and reportedly flipping back on 2026-11-16, with duplicate/conflicting labels and up to 5-minute causal alignment risk. Issue #513 requests unresolved field definitions, measurement timing, first-publication availability and missing-value semantics. Both were open at review time; these are community-reported findings, not official Binance-confirmed corrections.- Decision: historical USD-M metrics/OI/ratios remain BLOCKED for causal prediction until per-file temporal convention and first-availability are validated. Funding settlement history also remains blocked as a pre-settlement predictor until first-publication timing is established.
- Kline-only analysis remains the lowest-risk candidate, but must use a continuous coin-day panel and source-specific timestamp normalization. Binance README documents Spot timestamps from 2025-01-01 in microseconds while USD-M futures examples use milliseconds.- Next step: HEAD-only byte audit for a tiny schema/timing sample bracketing 2026-06-24/25 and 2026-11-15/16 plus one earlier anomalous date. No ZIP download before exact bytes are reported and the smallest sample is justified. If timing cannot be established, exclude metrics from the historical predictor.
- No market ZIP downloaded, no feature test run, no artifact deleted, MEAFLOW72 untouched.


### 9.35. PUMP-09 minimal HEAD-only source inventory started (2026-12-04)

- Triggered existing `.github/workflows/pump09-stage0-inventory.yml` on commit `41f761435f6ede0758b773913d474de3796973de`.
- Workflow run: `47408268472` (https://github.com/MeaAi/mea/actions/runs/47408268472).
- Scope is metadata-only HEAD requests for a small pre-registered sample across four PUMP-08 coverage strata, including daily metrics, 1m klines, mark/index/premium klines, spot klines, and monthly funding archive/checksum pairs. The script does not download ZIP bodies; it records Content-Length, status, Last-Modified and ETag.
- At log time, checkout and Python setup completed; HEAD-only inventory step was still running. No results or byte totals claimed yet.
- This sample is feasibility-only and does not validate metrics schema or temporal semantics. Any actual ZIP/schema inspection requires a separate byte estimate and explicit next-step approval.
- No market ZIP downloaded; no artifact deleted; MEAFLOW72 untouched.


### 9.36. PUMP-09 Stage 0 HEAD-only archive inventory completed (2026-12-04)

- Workflow [47408268472](https://github.com/MeaAi/mea/actions/runs/47408268472) completed successfully on branch `research/pump07-early-accumulation`, commit `41f761435f6ede0758b773913d474de3796973de`.
- Four pre-registered coverage strata were sampled: FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT; 16 anchors. A total of 737 unique archive/CHECKSUM pairs were checked by HTTP HEAD.
- 719 pairs returned HTTP 200; 18 missing pairs were all Spot (15 daily + 3 monthly; FUSDT 2025-10-08/09/10 and ZEREBROUSDT 2025-06, 2026-07, 2026-09). Futures-only features are unaffected; Spot-dependent rows must be excluded, not zero-filled.
- Estimated ZIP Content-Length total across checked families: **22,297,006 bytes (~22.30 MB)**. Breakdown: USD-M metrics 5.153 MB; USD-M 1m klines 2.403 MB; mark/index/premium 3.369 MB combined; daily Spot 1.213 MB; monthly Spot 10.123 MB; funding 0.035 MB. These are HEAD estimates, not downloaded market data.
- Workflow artifact `15880646110` contains the 46,067-byte metadata report; artifact SHA-256 `39d8658bac32b66bd2ccbbd79f48ba8acc9e59a7847ec841f6649436f9254506`. Inventory explicitly reports `downloaded_market_zip_count=0`. No market ZIP body was downloaded and no existing artifact was deleted.
- Report: [PUMP09_STAGE0_HEAD_ONLY_INVENTORY_RESULTS_2026-12-04.md](PUMP09_STAGE0_HEAD_ONLY_INVENTORY_RESULTS_2026-12-04.md), commit `369529ed797463ab04edd67f39473745460322b1`.
- Decision: **PASS for metadata availability/size only**. It does not validate schemas, metrics timestamp semantics, first-publication availability, or predictive value. Metrics/OI and funding remain blocked for causal prediction. The cheapest clean sampled source is USD-M 1m klines (~2.40 MB), but current retained event-window data should be reused first; this sample is not a continuous coin-day panel.
- Next gate: prepare a narrowly scoped Futures-kline-only continuous coin-day panel plan, with frozen universe/date coverage and a fresh HEAD estimate. No ZIP download until the exact scope and size are reported and separately approved. Do not add Spot, metrics, funding, mark/index/premium by default.
- MEAFLOW72 main strategy and branch untouched.


### 9.37. PUMP-09 continuous coin-day panel scope frozen (2026-12-04)

- Plan: [PUMP09_CONTINUOUS_COIN_DAY_PANEL_PLAN_2026-12-04.md](PUMP09_CONTINUOUS_COIN_DAY_PANEL_PLAN_2026-12-04.md), commit `f47274a36abe7c93c2242a5d8e40f4f683c4ed99`.
- Purpose: measure within-symbol false alerts per coin-day on continuous data, rather than relying only on selected event/control windows.
- Frozen feasibility cohort: FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT (one pre-registered symbol from each of four PUMP-08 coverage strata); USD-M Futures 1m daily klines only; 2025-01-01 through 2026-12-03 inclusive (702 days per symbol; maximum 2,808 ZIPs and 2,808 checksum endpoints).
- Stage 0 observed 48 daily Futures kline ZIPs totalling 2,402,908 bytes (~50,061 bytes/file). Linear estimate for 2,808 files is ~140.6 MB, with activity/listing variation expected. This is a planning estimate, not measured total and not download authorization.
- Explicit exclusions: Spot, metrics/OI, funding, aggTrades, mark/index/premium and order book. No model/test/tuning in this stage.
- Next action: run a frozen-scope HEAD + CHECKSUM-only byte/coverage audit; report per-symbol available days, gaps, longest continuous run, exact Content-Length totals. ZIP bodies must not be downloaded.
- Missing archives remain unavailable, never zero-filled. Four symbols are feasibility-only and cannot establish universe-wide false-alert performance. 2025/2026 anchors already inspected remain exploratory, not untouched OOS.
- No market ZIP downloaded; no artifact deleted; MEAFLOW72 untouched.


### 9.38. PUMP-09 continuous panel HEAD audit launched (2026-12-04)

- Script: `research/pump09_continuous_panel_head_audit.py`, commit `7ffb53d7a98befffdeee4b7c91dacdbcbb950055`.
- Workflow: `.github/workflows/pump09-continuous-panel-head-audit.yml`, run [47409368842](https://github.com/MeaAi/mea/actions/runs/47409368842), job ID `145308433050`, commit `8b9b67b2b556cb1d4ad9435ea63d3e983aa32716`.
- At log update: checkout and Python setup succeeded; the HEAD-only daily archive coverage/byte audit was still in progress. Artifact upload had not started.
- The script checks 2,808 Futures 1m daily ZIPs and their checksum endpoints using HTTP HEAD only. It does not request ZIP bodies; no schema is inspected.
- No market ZIP downloaded, no artifact deleted. Result totals are not yet known; do not treat the ~140.6 MB extrapolation as measured.

### 9.39. PUMP-09 continuous coin-day panel HEAD audit completed (2026-12-04)

- Workflow [47409368842](https://github.com/MeaAi/mea/actions/runs/47409368842) completed successfully; job 145308433050; workflow commit `8b9b67b2b556cb1d4ad9435ea63d3e983aa32716`.
- Frozen scope unchanged: FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT; Binance Vision USD-M Futures daily 1m klines; 2025-01-01 through 2026-12-03 (702 days/symbol); 2,808 possible ZIP + CHECKSUM pairs.
- Result: **2,639/2,808 pairs available (93.98%); 169 missing pairs**. All 169 missing dates returned HTTP 404 for both ZIP and CHECKSUM.
- Known ZIP Content-Length total: **127,939,362 bytes (~127.94 MB decimal)**. This replaces the earlier ~140.6 MB extrapolation with an observed HEAD metadata total.
- Per symbol:
  - FUSDT: 534/702 days (76.068%); missing 2025-01-01 through 2025-06-17 (168 days); longest run 534 days, 2025-06-18–2026-12-03; 26,556,402 bytes.
  - ZEREBROUSDT: 701/702 (99.858%); missing 2025-01-01; longest run 701 days, 2025-01-02–2026-12-03; 35,739,102 bytes.
  - PORTALUSDT: 702/702 (100%); longest run 702 days; 35,413,458 bytes.
  - LPTUSDT: 702/702 (100%); longest run 702 days; 30,230,400 bytes.
- FUSDT's initial gap may reflect its listing/availability start, but this audit does not verify historical listing date; do not assert pre-listing without independent evidence.
- Actions artifact `15881596115` (168,008 bytes; expires 2027-01-03), SHA-256 `6906a8ed237c1fbc3af778c9a32799af2217c48ee9d9c227342ce287a0aba437`.
- Detailed report: [PUMP09_CONTINUOUS_COIN_DAY_PANEL_HEAD_AUDIT_RESULTS_2026-12-04.md](PUMP09_CONTINUOUS_COIN_DAY_PANEL_HEAD_AUDIT_RESULTS_2026-12-04.md), commit `48e25ef8e8bd82fe3b7d82ab2c7733c7e1df1c30`.
- Decision: **PASS for metadata availability/byte sizing only; INCONCLUSIVE for data validity and prediction.** ZIP bodies were not downloaded/opened, so schema, timestamp semantics, minute continuity and CSV integrity remain unverified. No feature/model/threshold test was run. Missing dates must not be zero-filled.
- Next gate: independently verify FUSDT's historical listing date; retain the frozen cohort and do not select replacements based on outcome performance. A separate explicit approval is required before downloading any market ZIP bodies. If approved, verify checksums and minute-level QA before feature generation.
- No market ZIP downloaded; no artifact/raw data deleted. **MEAFLOW72 untouched.**

### 9.40. FUSDT initial coverage gap verified as pre-listing (2026-12-04)

- Follow-up source check found Binance's official announcement for FUSDT USDⓈ-M perpetual launch: 2025-06-18 at 12:45 UTC ([Binance announcement](https://www.binance.com/en/support/announcement/detail/9801625522154e098d73b8245ad70646)).
- Therefore the 168 unavailable daily archive/checksum pairs from 2025-01-01 through 2025-06-17 are **pre-listing**, not unexplained missing trading history. FUSDT's 2025-06-18 daily file is present but contains only the post-launch portion of that UTC day, so it is a partial first day.
- Coverage interpretation: FUSDT's post-listing daily archive coverage is 534/534 available dates through 2026-12-03; its first date is partial. Do not count pre-listing dates as missing market observations, and do not treat the first date as a complete 24-hour coin-day.
- Detailed result report amended to include this official listing-date verification; no data download or feature test performed.
- Source: Binance Support announcement, published 2025-06-18; contract launch time 12:45 UTC.
- No market ZIP downloaded; no artifact deleted. MEAFLOW72 untouched.

### 9.41. ZEREBROUSDT launch-date verification; no post-listing archive gaps (2026-12-04)

- Binance's official announcement confirms ZEREBROUSDT USDⓈ-M perpetual launch at 2025-01-02 14:00 UTC ([Binance announcement](https://www.binance.com/en/support/announcement/detail/2e58ae9924344fbf878fcd559bfdec81)).
- The only missing ZEREBROUSDT daily archive/checksum pair, 2025-01-01, is pre-listing. Its first daily archive on 2025-01-02 is present but covers only the post-launch portion of that UTC day.
- Combined with the official FUSDT launch confirmation (2025-06-18 12:45 UTC; section 9.40), all 169 missing dates in the original 2,808-pair calendar are now explained as pre-listing dates: FUSDT 168 days and ZEREBROUSDT 1 day.
- **Post-listing archive availability is 100% across all four symbols** through 2026-12-03: FUSDT 534/534 dates, ZEREBROUSDT 701/701, PORTALUSDT 702/702, LPTUSDT 702/702. The first UTC day for FUSDT and ZEREBROUSDT is partial, not a complete 24-hour coin-day.
- Detailed results report amended; no data ZIP downloaded and no prediction/feature test run.
- No market ZIP downloaded; no artifact deleted. MEAFLOW72 untouched.

### 9.42. PUMP-10 continuous panel QA + first baseline rules pre-registered (2026-12-04)

- New experiment branch: research/pump07-early-accumulation; script research/pump10_download_qa_baseline.py; workflow .github/workflows/pump10-download-qa-baseline.yml.
- Scope fixed at 2,639 post-listing Binance USD-M Futures daily 1m ZIPs for FUSDT, ZEREBROUSDT, PORTALUSDT and LPTUSDT through 2026-12-03. HEAD measured compressed total: 127,939,362 bytes. ZIPs download only to ephemeral Actions runner; no raw ZIPs committed.
- Each ZIP is checked against .CHECKSUM; minute timestamps must be unique, ordered and exactly 60 seconds apart within/across archives. First UTC listing day is partial and explicitly flagged.
- First transparent diagnostic rules pre-registered: trailing 6h quote-volume vs prior 720h rolling p95; 7d drawdown >=15%; 30d drawdown >=30%; and combinations of drawdown with volume p95 / 6h recovery band [-2%,+5%]. Not a rerun of rejected OBI/OFI, whale imbalance, or PUMP-08 P95 notional-share hypothesis.
- Labels: future maximum high >=20% from each hourly close over 6/12/24/48h; current bar excluded. Past-only rolling baselines; 24h per-symbol alert cooldown. 2025 exploratory, 2026 chronological holdout, but no claim of untouched confirmatory OOS because earlier 2026 anchors were examined.
- Two early Actions attempts failed immediately on CSV header/schema assumptions; no valid test result is attributed to them. Parser/schema and forward-label alignment were corrected. Corrected run 47412547730 was in progress when logged.
- Detailed preregistration: PUMP10_CONTINUOUS_PANEL_BASELINE_PLAN_2026-12-04.md, commit ac5018224cd1bd269e2f44e4a7464a06b35f410a.
- QA failure stops all performance calculations. If QA passes, first results remain exploratory; overlapping positive hours are not independent pump events. Event-level clustering, lead-time and uncertainty estimates are required before any promotion.
- No raw archive committed; no old artifact deleted; MEAFLOW72 untouched.


### 9.43. PUMP-10 continuous panel QA + exploratory rule results (2026-12-04)

- Workflow [47412547730](https://github.com/MeaAi/mea/actions/runs/47412547730) completed successfully on `research/pump07-early-accumulation`. Artifact `15884941676` (`pump10-continuous-panel-qa-baseline`, 9,903,208 bytes; expires 2027-01-03).
- Downloaded 2,639 Binance Vision USD-M Futures daily 1m ZIPs, **127,939,362 bytes (~127.94 MB)**; all 2,639 SHA256 checks passed. Total 3,798,555 minute rows; 0 missing hourly bars; QA PASS. First UTC day for FUSDT/ZEREBROUSDT is partial due to listing time. Raw ZIPs were ephemeral and not committed.
- 48h 2026 temporal holdout: `decline15_volume_p95` 65 alerts / 17 true / 48 false, precision 26.2%, false alerts 0.0358 per coin-day; `decline15_recovery_volume` 38 / 10 / 28, precision 26.3%, false alerts 0.0209 per coin-day; `decline30_volume_p95` 46 / 8 / 38, precision 17.4%, false alerts 0.0284 per coin-day; plain `volume_p95` 169 / 31 / 138, precision 18.3%, false alerts 0.103 per coin-day.
- 24h 2026: `decline15_recovery_volume` 38 alerts / 8 true / 30 false, precision 21.1%, false alerts 0.0223 per coin-day; `decline15_volume_p95` 65 / 11 / 54, precision 16.9%, false alerts 0.0402 per coin-day.
- 48h 2025 exploratory: `decline15_volume_p95` precision 32.0% (24/75), false alerts 0.0395/coin-day; `decline15_recovery_volume` 29.5% (13/44), false alerts 0.0240/coin-day.
- Plain drawdown rules produced very high alert volume and false-alert rates. Combined decline+volume/recovery rules reduce alert burden, but ~74% of the best 2026 48h alerts are still false. This is hourly alert-level scoring; overlapping positive hours are not independent pump events. 2026 is temporal holdout but not untouched confirmatory OOS because earlier anchors were examined.
- Detailed report: [PUMP10_CONTINUOUS_PANEL_BASELINE_RESULTS_2026-12-04.md](PUMP10_CONTINUOUS_PANEL_BASELINE_RESULTS_2026-12-04.md), commit `750211bac0414619d02c1bb7a8c8194301660c8a`.
- Decision: **QA PASS; preliminary screening complete; no validated early-warning model / no live-signal promotion.** Next: fixed event-level clustering, alert-to-event coverage and lead-time distribution, uncertainty intervals, using existing artifact only; no new market download or threshold tuning. MEAFLOW72 untouched; no artifact deleted.


### 9.44. PUMP-10 event-level evaluation pre-registered (2026-12-04)

- Created [PUMP10_EVENT_LEVEL_EVALUATION_PLAN_2026-12-04.md](PUMP10_EVENT_LEVEL_EVALUATION_PLAN_2026-12-04.md), commit `c1be177bedb05d9abd01abbb334f9bc03d82b4d0`.
- Reuse existing PUMP-10 artifact `15884941676`; no new market ZIP download. Frozen rules and 24h cooldown remain unchanged.
- Event definition fixed as maximal contiguous runs of existing positive future-price labels. Alert qualifies as early hit only if strictly before episode onset and within the target horizon; one alert matches at most one episode.
- Planned metrics: episode recall, matched-alert precision, unmatched alerts/coin-day, lead-time median/IQR, per-symbol counts and episode run lengths. No tuning or rule changes.
- Important limitation: contiguous positive-label runs are mechanical, not curated ground-truth pump events; long runs may represent persistent regimes. 2026 is not untouched confirmatory OOS. If episode definition is dominated by long runs, mark INCONCLUSIVE rather than revise thresholds in this test.
- MEAFLOW72 untouched; no artifact deleted.


### 9.45. PUMP-10 event-level diagnostic completed (2026-12-04)

- Executed the preregistered [event-level plan](PUMP10_EVENT_LEVEL_EVALUATION_PLAN_2026-12-04.md) using existing artifact `15884941676`; no market ZIP download and no threshold tuning.
- 2026 48h: `decline15_volume_p95` hit 17/147 label episodes (11.6% recall), matched-alert precision 26.2%, 48 unmatched alerts / 0.0358 coin-day, median lead 20h; `decline15_recovery_volume` hit 10/147 (6.8%), matched-alert precision 26.3%, 28 unmatched / 0.0209 coin-day, median lead 29h. Plain `decline15` hit 69/147 (46.9%) but matched-alert precision only 13.8% and 0.322 unmatched alerts/coin-day.
- 2026 24h: `decline15_volume_p95` hit 14/116 episodes (12.1%); `decline15_recovery_volume` hit 6/116 (5.2%). Plain `decline15` hit 54/116 (46.6%) but matched-alert precision 10.8% and 0.333 unmatched alerts/coin-day.
- Label-run diagnostic: 2026 median episode length 6.5h (24h label) / 5h (48h); maxima 65h / 113h. Contiguous positive-label runs are mechanical episodes, not curated pump-event ground truth; long runs can represent persistent regimes.
- Detailed report: [PUMP10_EVENT_LEVEL_DIAGNOSTIC_RESULTS_2026-12-04.md](PUMP10_EVENT_LEVEL_DIAGNOSTIC_RESULTS_2026-12-04.md), commit `d4549a285682e72d2008bcffa76aca48ab40d1b8`.
- Decision: **INCONCLUSIVE as a validated pump-warning model; diagnostic rejects current rules for promotion.** Combined rules have low episode recall (~5–12% in 2026); plain drawdown rules catch more episodes but false/unmatched alerts remain excessive. Do not tune against these same episodes. Next defensible direction is a separately preregistered, independently curated pump-event definition/event study or a genuinely untouched forward period. MEAFLOW72 untouched; no artifact deleted.


### 9.46. PUMP-11 independent Telegram event benchmark — Stage 0 launched (2026-12-04)

- Public source audited: [SystemsLab-Sapienza/pump-and-dump-dataset](https://github.com/SystemsLab-Sapienza/pump-and-dump-dataset), `pump_telegram.csv`; README describes symbol, group, UTC date/hour and exchange, and notes actual pump onset may differ from announcement by up to 120 seconds.
- File audit: 1,110 rows, 372 symbols, 2017-07-05 through 2021-01-18; 520 Binance rows; 338 unique symbol/date/hour/exchange anchors after collapsing 182 group-level duplicate rows; 85 Binance symbols; 37 distinct calendar months (289 unique SYMBOLBTC/month partitions). This differs from some paper summaries (902 unique operations); retain the raw source and report the dedup rule rather than silently reconciling.
- Created [PUMP11_TELEGRAM_EVENT_BENCHMARK_STAGE0_PLAN_2026-12-04.md](PUMP11_TELEGRAM_EVENT_BENCHMARK_STAGE0_PLAN_2026-12-04.md), commit `861b79c32eedb142121cae7fb41d1145252ea980`.
- Added HEAD-only audit script `research/pump11_telegram_event_stage0_audit.py` and workflow `.github/workflows/pump11-telegram-event-stage0.yml`; script commit `e9f9112949c1f1b3068e9aac09c909ed946fc0d0`, workflow commit `fd50a1388d4d467a8aeb01719ba240f327987e88`.
- Run [47424416743](https://github.com/MeaAi/mea/actions/runs/47424416743) started; at log time HEAD-only archive/checksum step was in progress. It checks 37 unique monthly Spot 1m kline archives for SYMBOLBTC; **no market ZIP body is downloaded**. Await exact available/missing pairs and measured Content-Length before any download decision.
- Benchmark class is coordinated pump announcements, not natural spontaneous pumps; event-only windows cannot estimate false alerts per coin-day. Next stage requires separate approval after Stage 0 byte/coverage report. MEAFLOW72 untouched; no existing artifacts deleted.


### 9.47. PUMP-11 public event-source CSV audit documented (2026-12-04)

- Created [PUMP11_TELEGRAM_EVENT_SOURCE_AUDIT_2026-12-04.md](PUMP11_TELEGRAM_EVENT_SOURCE_AUDIT_2026-12-04.md), commit `ced9d8e2398869a532d41e4b7dfd5be28b69be52`.
- The source CSV is 36,788 characters; 1,110 rows, 372 symbols, 2017-07-05–2021-01-18. Exchange counts: Binance 520, Yobit 276, Cryptopia 210, Bittrex 102, Kucoin 2. Deduped Binance anchors: 338, 182 duplicate group rows, 85 symbols, 37 distinct calendar months (289 unique symbol-month partitions).
- The published paper's 902-operation figure is not directly comparable to raw CSV symbol/date/hour/exchange dedup counts; discrepancy retained for source QA.
- Stage 0 workflow [47424416743](https://github.com/MeaAi/mea/actions/runs/47424416743) completed successfully. It is HEAD-only; no market ZIP body downloaded. Results are recorded in [PUMP11_TELEGRAM_EVENT_STAGE0_RESULTS_2026-12-04.md](PUMP11_TELEGRAM_EVENT_STAGE0_RESULTS_2026-12-04.md).
- MEAFLOW72 untouched; no artifact deleted.


### 9.48. PUMP-11 Stage 0 archive metadata completed (2026-12-04)

- Workflow [47424416743](https://github.com/MeaAi/mea/actions/runs/47424416743) completed successfully; artifact `15888633615` (`pump11-telegram-event-stage0`, 12,377 bytes, expires 2027-01-03).
- HEAD-only audit checked 289 unique Binance Spot 1m `SYMBOLBTC` symbol-month partitions: 285 archive/checksum pairs available, 4 missing (YOYOWBTC: 2018-05, 2019-08, 2020-05, 2020-11; both archive and checksum 404). Available ZIP Content-Length sum: **185,266,927 bytes = 185.267 MB decimal (~176.6 MiB)**.
- **Market ZIP bodies downloaded: 0.** This result is metadata only.
- Count correction: 37 refers to distinct calendar months; correct unique symbol-month partitions are 289. Earlier PUMP-11 source-audit wording was corrected.
- Result report: [PUMP11_TELEGRAM_EVENT_STAGE0_RESULTS_2026-12-04.md](PUMP11_TELEGRAM_EVENT_STAGE0_RESULTS_2026-12-04.md), commit `0abc6660a8067face7fa7ce8ea27a3afe49a6350`.
- Decision: do not start download automatically. Request approval or narrow the archive scope first; compressed size is ~185.27 MB and extracted/intermediate space will be larger. This dataset is coordinated Telegram pump announcements, not natural pump ground truth and cannot alone estimate false alerts per coin-day. MEAFLOW72 untouched; no data/artifact deleted.


### 9.49. PUMP-11 daily archive size audit started (2026-12-04)

- Created `research/pump11_telegram_event_daily_head_audit.py`, commit `8c84126ce5ff32dbcbe6c8afba8b705343483ffa`, and workflow `.github/workflows/pump11-telegram-event-daily-head.yml`, commit `97918e8bcf8ffb141992d14aacd41d23573f6d90`.
- Daily archive scope is fixed, not outcome-dependent: for each unique Binance `SYMBOLBTC` event-date, check UTC dates `event-2`, `event-1`, `event`, `event+1`. This covers up to 48h pre-announcement features and a 24h post-event response window.
- HEAD only for daily 1m Spot archive ZIP and `.CHECKSUM`; no market ZIP body download.
- Workflow run [47426036620](https://github.com/MeaAi/mea/actions/runs/47426036620) is running. Exact daily archive count, coverage, and byte total are pending.
- PUMP-11 remains coordinated Telegram announcement research, not natural pump ground truth; no live signal conclusion. MEAFLOW72 untouched; no data deleted.


### 9.50. PUMP-11 daily archive metadata audit completed (2026-12-04)

- Workflow [47426036620](https://github.com/MeaAi/mea/actions/runs/47426036620) completed successfully; artifact `15891936656` (`pump11-daily-head-audit`, 48,076 bytes, expires 2027-01-03).
- Fixed window: event UTC date -2, -1, 0, +1, per unique Binance `SYMBOLBTC` event-date; 318 unique symbol-event dates.
- 1,267 unique pair/date daily archive/checksum pairs requested; 1,251 available, 16 missing (HTTP 404, all YOYOWBTC around 2018-05-10..13, 2019-08-06..09, 2020-05-12..15, 2020-10-30..2020-11-02).
- Available daily ZIP Content-Length total: **28,456,972 bytes = 28.457 MB decimal (~27.14 MiB)**, versus monthly Stage 0 total 185,266,927 bytes. Estimated compressed-size reduction **84.64%**.
- **Market ZIP bodies downloaded: 0.** Daily result is metadata only; extracted/temporary space will exceed compressed size.
- Detailed report: [PUMP11_TELEGRAM_EVENT_DAILY_HEAD_RESULTS_2026-12-04.md](PUMP11_TELEGRAM_EVENT_DAILY_HEAD_RESULTS_2026-12-04.md), commit `d217583ee5521ffe55863714cd575d3d60ab57c4`.
- Decision: daily archives are the efficient candidate, but download/extraction/features remain gated by explicit approval. Missing YOYOW windows excluded/incomplete, no replacement or imputation. Event dataset is coordinated Telegram announcements; no false-alert-per-coin-day estimate or natural-pump generalization.
- MEAFLOW72 untouched; no existing data/artifacts deleted.


## 9.51 PUMP-11 günlük arşiv indirme ve SHA256 doğrulama hattı — 2026-12-05

- Kullanıcı, önceki aşamada hesaplanan yaklaşık 28.457 MB günlük Binance arşivlerinin indirilip doğrulanması yönündeki devam talebini verdi.
- İndirme/doğrulama betiği eklendi: `research/pump11_telegram_event_daily_download.py`.
  - 338 tekilleştirilmiş Binance duyuru ankrajından 1.267 pair/gün isteğini üretir.
  - Önceki HEAD denetiminde 1.251 arşiv+checksum çifti erişilebilir, 16 YOYOWBTC günü 404 idi.
  - Arşiv ZIP gövdelerini indirir; Binance `.CHECKSUM` SHA256 değerini doğrular; ZIP CRC ve CSV üyesini kontrol eder.
  - Doğrulanan ham ZIP'leri `out/pump11_daily/raw/` altında korur; manifest ve özet üretir. Ham dosyalar Git deposuna commit edilmez, Actions artifact olarak 30 gün saklanır.
- Workflow eklendi: `.github/workflows/pump11-telegram-event-daily-download.yml`.
- Commitler: betik `c59618f52b53774d2cd42f59cd6f565b812304d2`; workflow `5a7d6d16a9b4de7cff8f6eaf922cc3c80200defa`.
- **Durum: indirme henüz çalıştırılmadı.** Bağlı GitHub işlemleri workflow_dispatch başlatma eylemi sunmuyor; commit ile push tetiklenmesi de bu bağlantı üzerinden oluşmadı. Yerel çalışma ortamında dış ağ DNS erişimi bulunmadığından alternatif doğrudan indirme yapılamadı.
- Sonuç olarak şu an indirilen ham ZIP sayısı 0; SHA256 doğrulaması yapılmış arşiv sayısı 0. Önceki 28.457 MB değeri HEAD Content-Length toplamıdır, gerçekleşmiş indirme değildir.
- Sonraki işlem: GitHub Actions içinden bu workflow için **Run workflow** çalıştırılmalı. Çalışma tamamlandığında manifest, doğrulama sayısı, eksik/hatalı arşivler ve gerçek indirilen byte toplamı incelenmeden özellik/olay analizi başlatılmayacak.


### 9.52. PUMP-11 günlük Binance arşivleri indirildi ve yapısal QA tamamlandı (2026-12-05)

- İlk indirme denemesi [47429982962](https://github.com/MeaAi/mea/actions/runs/47429982962), 1.251 arşiv doğru doğrulandığı hâlde beklenen 16 HTTP 404'ü hata saydığı için artifact yüklemeden başarısız olmuştu.
- Düzeltme commit'i: `61f174651014d16085acfed3f534521c2f84034e`. 404 artık yeniden denenmeden beklenen eksik partition olarak kaydediliyor; diğer HTTP/checksum/ZIP hataları hâlâ işi başarısız kılıyor.
- Başarılı workflow: [47433843838](https://github.com/MeaAi/mea/actions/runs/47433843838). Artifact `15894582659`, `pump11-daily-raw-sha256-verified`, 28,093,776 byte; 2027-01-03'e kadar saklanır.
- 1.267 istekten 1.251 arşiv SHA-256 + ZIP CRC + CSV üyesi doğrulandı; 16 beklenen 404, sıfır diğer hata. Ham ZIP toplamı 28,456,972 byte (28.457 MB).
- Artifact yerel olarak da incelendi: 1.251 iç ZIP'in tümü açıldı; her birinde tek CSV, 12 kolonlu Binance Spot kline şeması. Toplam 1,794,616 dakika satırı. Timestamp'ler UTC dakika hizalı, dosya içinde artan ve istenen UTC güne ait. OHLC tutarsızlığı ve negatif hacim yok.
- 1.223/1.251 dosya 1.440 satır içeriyor. 28 dosyada çok dakikalı zaman boşluğu var; teorik 1,801,440 dakika yuvasının 6,824'ünde satır yok. Binance Spot kline arşivleri işlem olmayan aralıkları atlayabildiğinden bu boşluklar sıfır fiyatlı mum olarak doldurulmayacak. En büyük gözlenen aralık 601 dakika.
- 16 YOYOWBTC eksik günü, beş duyuru ankrajını etkiliyor (2018-05-12 iki grup/saat, 2019-08-08, 2020-05-14, 2020-11-01). Bu beş ankraj dışarıda bırakılacak. Kalan **333/338 (%98.52)** Binance duyuru ankrajı ve 314 sembol-olay tarihi dört günlük arşiv kapsamına sahip.
- Ayrıntılı rapor: [PUMP11_TELEGRAM_EVENT_DAILY_DOWNLOAD_QA_2026-12-05.md](PUMP11_TELEGRAM_EVENT_DAILY_DOWNLOAD_QA_2026-12-05.md), commit `2ce276d6e92bb963abc744ada70a87907a17661b`.
- Karar: **PASS** veri indirme/kriptografik bütünlük/CSV şeması/timestamp/OHLCV yapısal QA için; **INCONCLUSIVE** tahmin başarısı için. Henüz özellik/model testi yok. Telegram duyurusu doğal pump başlangıcıyla aynı kabul edilmeyecek; bu olay-kümesi tek başına coin-gün başına yanlış alarm oranı vermez.
- Sonraki kapı: önceden sabitlenmiş, yalnızca duyuru öncesi veriyi kullanan küçük bir olay çalışması; işlem olmayan dakikalar eksik gözlem kalacak, beş YOYOW ankrajı dışarıda, aynı sembolde yakın duyurular train/test sızıntısı yaratmayacak. Yanlış alarm ölçümü için ayrıca kontrol zaman pencereleri gerekir.
- Önceki 9.51 kaydındaki “indirme henüz çalıştırılmadı” durumu, o kayıt anında doğruydu ancak sonrasında otomatik push tetiklemesiyle workflow başladı ve yukarıdaki şekilde tamamlandı. **MEAFLOW72 untouched; no raw data/artifact deleted.**


### 9.53. PUMP-11 duyuru-öncesi olay penceresi çalışması ön kaydı (2026-12-05)

- Sabit plan: [PUMP11_TELEGRAM_EVENT_STUDY_PLAN_2026-12-05.md](PUMP11_TELEGRAM_EVENT_STUDY_PLAN_2026-12-05.md), commit `e39689af42c4b91bc037c070122f180c2769d37b`.
- Kod: `research/pump11_telegram_event_study.py`; workflow: `.github/workflows/pump11-telegram-event-study.yml`; workflow commit `e34bc148b89a06de04dc5e5b4fbbc2c38e980db7`.
- Girdi olarak yalnızca doğrulanmış PUMP-11 artifact'i `15894582659` (run `47433843838`) kullanılır; yeni piyasa arşivi indirilmez.
- Duyuru zamanı UTC kabul edilir. 6/12/24/48 saatlik pre-event pencereler `[event_time-horizon, event_time)`; duyuru dakikası ve sonrası sinyal girdisine girmez.
- Önceden sabitlenen özellikler: quote volume, işlem sayısı, taker-buy quote share, fiyat getirisi, high/low range, yalnızca ardışık gözlenen dakika kapanışlarından realized volatility, gözlenen bar sayısı ve maksimum zaman aralığı; 6/12/24 saatlik aktivite hızlanması komşu önceki pencereyle kıyaslanır.
- 1/6/24 saat post-event kapanış/yüksek getirileri yalnızca sonuç tanımlayıcılarıdır, sinyal özelliği değildir.
- Eksik dakika barları fiyatla doldurulmaz; eksik arşivli beş YOYOW ankrajı dışlanır. Beklenen tam örneklem 333 duyuru / 314 sembol-olay tarihi.
- Bu geçişte model, eşik optimizasyonu, train/test iddiası, precision/recall veya coin-gün başına yanlış alarm iddiası yoktur. Aynı sembolde yakın duyurular bağımsız örnek kabul edilmez.
- Workflow run `47436831574` başlatıldı; artifact indirme ve özellik çıkarımı sonucu bekleniyor.


### 9.54. PUMP-11 duyuru-öncesi olay çalışması tamamlandı — yalnızca tanımlayıcı sonuç (2026-12-05)

- Workflow [47436949350](https://github.com/MeaAi/mea/actions/runs/47436949350) başarılı. Özellik artifact `15894497640` (96,573 byte), özet artifact `15896101316` (624 byte); ikisi de 2027-01-03'e kadar saklanır.
- İlk çalışma parser'ın ZIP içinde gereksiz ikinci ZIP katmanı araması nedeniyle başarısız oldu; düzeltme commit'i `5608fdfca675981321451d2f73855c600dcdd63d`. Başarılı çalışmada aynı ön kayıtlı özellikler kullanıldı.
- Örneklem: 338 Binance Telegram duyuru ankrajından 333 tam kapsamlı ankraj, 314 sembol-olay tarihi ve 84 sembol. Eksik YOYOW arşivleri nedeniyle 5 ankraj dışarıda.
- Duyurudan önceki son 6 saatin quote-volume medyanı, önceki 6 saate göre **2.28x**; 179/332 (%53.9) olayda oran en az 2x. İşlem sayısı medyanı 2.01x. 12h quote-volume oranı 1.89x; 24h oranı 1.24x. Taker-buy quote share medyanı 6h'de %53.4, 24h'de %50.1.
- Duyuru sonrası 24h maksimum high getirisi medyanı +%16.54; 148/333 (%44.4) olay +%20 high, 54/333 (%16.2) olay +%50 high gördü. Buna karşılık 24h close getirisi medyanı -%2.79 ve yalnızca 9/333 (%2.7) olay +%20 veya üzerinde kapandı. Geçici high ile sürdürülebilir kapanış ayrımı önemlidir.
- 66/84 sembolde tekrarlanan duyuru var; 249 aynı-sembol olay aralığının 19'u 48 saatten, 29'u 7 günden kısa. Gözlemler bağımsız değil.
- Ayrıntılı rapor: [PUMP11_TELEGRAM_EVENT_STUDY_RESULTS_2026-12-05.md](PUMP11_TELEGRAM_EVENT_STUDY_RESULTS_2026-12-05.md), commit `82b28505fbfcf9985736f62d28c88e514b82fd64`.
- Karar: **INCONCLUSIVE — erken uyarı doğrulaması değil.** Aktivite artışı duyuru öncesi özellikle son 6–12 saatte belirgin; ancak eşleştirilmiş kontrol pencereleri yok. Bu nedenle false alert/coin-day, precision, recall, PR-AUC veya 24–48h lead-time iddiası çıkarılamaz. Bu örneklemde 30 günlük baseline bulunmadığından P95/P99 da hesaplanmadı.
- Sonraki adım: aynı semboller için UTC saat ve haftanın günü eşleştirilmiş, duyuru pencerelerinden arındırılmış kontrol zamanları tasarlamak; önce HEAD-only erişim ve boyut denetimi yapmak. Veri gövdeleri indirilmeden kapsam ve byte tahmini raporlanacak.
- MEAFLOW72 untouched; ham veri/artifact silinmedi.


### 9.55. PUMP-11 eşleştirilmiş kontrol pencereleri — HEAD-only ön kaydı ve denetimi başlatıldı (2026-12-05)

- Ön kayıt: [PUMP11_CONTROL_WINDOW_PLAN_2026-12-05.md](PUMP11_CONTROL_WINDOW_PLAN_2026-12-05.md), commit `31540bea2d29872bc4a537264ab80cf516a1b19b`.
- Tasarım: her Binance sembol-olay tarihi için aynı sembolde, aynı haftanın günü ve aynı UTC saatinde bir kontrol günü; aday uzaklıkları ±14, ±21, …, ±91 gün. Aynı sembolde bilinen duyuruların ±7 günü dışlanır; kontrol günleri yeniden kullanılmaz ve aynı sembolde seçilen kontroller en az 7 gün aralıklı olur.
- Her kontrol adayı için event-2, event-1, event, event+1 günlerinin günlük Spot 1m ZIP ve CHECKSUM uçları yalnızca HEAD ile sorgulanır. ZIP gövdesi indirilmez.
- Aday seçimi yalnızca takvim/duyuru çakışması ve arşiv metadata erişilebilirliğine dayanır; fiyat/hacim sonuçları kullanılmaz.
- Kod `research/pump11_control_head_audit.py`; workflow `.github/workflows/pump11-control-head-audit.yml`; workflow commit `c4e14fe34ee295ef06e76779cd31945f061e9424`.
- HEAD-only çalışma otomatik başlatıldı; eşleşen kontrol sayısı ve toplam byte tahmini bekleniyor. Veri gövdesi indirme yok.


### 9.56. PUMP-11 eşleştirilmiş kontrol tarihleri HEAD denetimi tamamlandı; kontrollü indirme başlatıldı (2026-12-05)

- HEAD-only audit workflow [47437372551](https://github.com/MeaAi/mea/actions/runs/47437372551) başarılı; artifact `15896254952` (`pump11-control-head-audit`, 17,656 byte; 2027-01-03'e kadar saklanır).
- Kaynakta 338 tekilleştirilmiş Binance duyuru ankrajı ve 318 sembol-olay tarihi var. Dört YOYOWBTC tarihi, bilinen eksik arşivleri nedeniyle kontrol eşleştirmesi alamadı. Önceki olay çalışmasının tam kapsamlı 314 olay biriminin **314/314'ü (%100)** kontrol tarihiyle eşleşti.
- 314 eşsiz kontrol sembol-tarihi seçildi. Her kontrol için dört UTC günlük arşiv: toplam **1.256/1.256 ZIP + CHECKSUM çifti HTTP 200**.
- Tahmini sıkıştırılmış kontrol verisi **26.479.679 byte = 26.480 MB decimal**. HEAD aşamasında ZIP gövdeleri indirilmedi.
- Tasarım: aynı sembol, aynı haftanın günü, aynı duyuru UTC saati; aday uzaklığı ±14, ±21, …, ±91 gün; aynı sembolde bilinen duyuruya ±7 gün yakın adayları dışlama; kontrol tarihini tekrar kullanmama ve seçilen kontroller arasında en az 7 gün. Seçim fiyat/hacim sonuçlarına bakmadan yapıldı.
- Kod: `research/pump11_control_head_audit.py`; HEAD workflow: `.github/workflows/pump11-control-head-audit.yml`; HEAD workflow commit `c4e14fe34ee295ef06e76779cd31945f061e9424`.
- Offset dokümantasyonundaki ±90/±91 uyumsuzluğu düzeltildi; güncel plan [PUMP11_CONTROL_WINDOW_PLAN_2026-12-05.md](PUMP11_CONTROL_WINDOW_PLAN_2026-12-05.md), commit `48b0932308789aa622fab816e577c258a8ecd12b`.
- Sadece seçilmiş 314 kontrol tarihinin 1.256 ZIP'ini indiren, SHA-256/ZIP CRC/CSV/OHLCV/timestamp QA yapan ayrı betik ve workflow eklendi: `research/pump11_control_daily_download.py`, `.github/workflows/pump11-control-daily-download.yml`. Kod commit `1c901c6bc645485f363e659e06f4f2fd0684af58`; workflow commit `a36225ada7ca56b82507774821fcb1c30d2c01f8`.
- Kontrollü indirme workflow [47440212138](https://github.com/MeaAi/mea/actions/runs/47440212138) başlatıldı; son kontrol anında indirme/QA adımı `in_progress`. Artifact henüz hazır değil; gerçek indirilen byte ve QA sonucu bekleniyor. Ham ZIP'ler Git'e commit edilmeyecek, 30 günlük Actions artifact olarak korunacak.
- Sonraki adım: indirme QA'sını doğrula; başarılıysa aynı olay çalışması özelliklerini kontrol pencerelerine uygula ve eşleştirilmiş farkları sembol kümelenmesiyle raporla. Bu aşamada da model/threshold optimizasyonu yapılmayacak.
- Karar: **PASS** kontrol tarihi eşleştirmesi ve arşiv erişilebilirliği için; indirme QA'sı ve olay-kontrol farkları henüz beklemede. Telegram duyuruları doğal pump ground truth değildir.
- MEAFLOW72 untouched; hiçbir mevcut ham veri veya artifact silinmedi.


### 9.57. PUMP-11 eşleştirilmiş olay-kontrol karşılaştırması — tamamlandı

- Kontrol indirme workflow [47440212138](https://github.com/MeaAi/mea/actions/runs/47440212138) **success**. Artifact `15897711881` (`pump11-control-raw-sha256-verified`, 25.972.455 byte; 2027-01-03'e kadar saklanır).
- **1.256/1.256** kontrol günlük ZIP'i SHA-256, ZIP CRC, tek CSV üyesi, 12 kolonlu Binance kline şeması, UTC zaman damgası, OHLC ve hacim QA'sını geçti; başarısız arşiv 0.
- Doğrulanmış ham ZIP toplamı **26.479.679 byte (26,480 MB)**; **1.802.728** dakika satırı. Teorik dakika yuvalarından **5.912** satır yok; intra-file timestamp gap toplamı **3.901 dakika**. Eksik mumlar doldurulmadı.
- Olay örnekleminin **333 duyuru satırı / 314 sembol-olay tarihi** için 333 kontrol özellik satırı üretildi. Her kontrol aynı sembol, aynı hafta günü ve aynı UTC duyuru saatine eşlendi. Aynı özellik formülleri ve [anchor-horizon, anchor) pencereleri kullanıldı; gelecek veri özelliklere girmedi.
- Ana sonuçlar (satır medyanları): 6h quote-volume acceleration olay **2,28x**, kontrol **1,13x**; 6h trade-count acceleration **2,01x / 1,17x**; 12h quote-volume **1,89x / 1,16x**; 12h trade-count **1,58x / 1,07x**.
- Birden fazla duyuru saati olan sembol-tarihleri bağımsız saymamak için tarih düzeyinde medyan alındı; 84 sembol kümesiyle 5.000 tekrarlı bootstrap yapıldı. Olay-kontrol medyan farkları ve %95 sembol-küme bootstrap aralıkları:
  - 6h quote acceleration: +0,825x [0,563; 1,197], olay > kontrol 215/313 tarih.
  - 6h trade acceleration: +0,659x [0,493; 0,900], 222/313.
  - 12h quote acceleration: +0,702x [0,458; 0,955], 219/314.
  - 12h trade acceleration: +0,489x [0,318; 0,626], 218/314.
- Ayrıntılı rapor: [PUMP11_MATCHED_EVENT_CONTROL_RESULTS_2026-12-05.md](PUMP11_MATCHED_EVENT_CONTROL_RESULTS_2026-12-05.md), commit `efc4cc658ead8ce98c77ec53b7c263ac19864ac6`.
- Yorum: Eşleştirilmiş örneklemde olay öncesi 6h/12h aktivite ivmesi kontrol tarihlerinden belirgin biçimde yüksek. Ancak olaylarda fiyat zaten yükselmişti (medyan +4,37% / 6h ve +5,26% / 24h); bu yüzden ivmenin pump öncülü mü yoksa başlamış fiyat hareketine/koordineli duyuruya tepki mi olduğu ayrışmıyor. Telegram duyurusu doğal pump başlangıcı değildir.
- Karar: **PASS** yalnızca bu veri kümesinde betimleyici olay-kontrol ayrışması için; **INCONCLUSIVE** gerçek doğal pump erken uyarısı, lead-time, precision/recall, yanlış alarm oranı ve işlem kârlılığı için. Eşik optimizasyonu veya model eğitimi yapılmadı.
- Sonraki kapı: fiyatın zaten yaptığı hareketi kontrol eden, geniş coin-zaman negatif tabanlı ve kronolojik OOS bölümlü doğal pump/forward-return veri seti tasarlamak. Bu örneklemde eşik ayarı yapılmayacak.
- MEAFLOW72 untouched; ana strateji/ana dal değiştirilmedi, önceki ham veri veya artifact silinmedi.


### 9.58. PUMP-12 ileriye dönük sabit-kural shadow doğrulama planı — ön kayıt (2026-12-05)

- PUMP-10'un dört coinlik 2026 ölçümleri ve PUMP-11'in Telegram duyuru sınırlamaları birlikte değerlendirildi. Aynı tarihsel örneklemde yeniden eşik denemek yerine, iki PUMP-10 kuralı sabitlenerek ileriye dönük gölge doğrulama planı yazıldı.
- Plan: [PUMP12_PROSPECTIVE_SHADOW_VALIDATION_PLAN_2026-12-05.md](PUMP12_PROSPECTIVE_SHADOW_VALIDATION_PLAN_2026-12-05.md), commit `85b33a35a831c183c3f66ebb7d3d8ce2b02af32b`.
- Sabit cohort: FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT; 2026-12-06 00:00 UTC–2027-06-03 23:00 UTC (180 gün).
- Sabit adaylar: `decline15_volume_p95` ve `decline15_recovery_volume`; PUMP-10 tanımları, geçmişe dönük 720 saatlik P95 hacim eşiği, saat kapanışı ve coin başına 24 saat cooldown değiştirilmeyecek.
- Birincil hedef: sinyal saatinden sonraki 48 saatte +20% maksimum high; pozitif saatler ardışık olay bölümlerine birleştirilecek. Precision, episode recall, eşleşmeyen sinyal/coin-gün, lead-time ve coin bazında sonuçlar raporlanacak.
- Önce yalnızca HEAD + CHECKSUM metadata denetimi yapılacak; gerçek ZIP indirme öncesinde kapsam ve kesin byte miktarı raporlanacak. Bu plan kapsamında henüz piyasa verisi indirilmedi, canlı alarm açılmadı.
- Ön kayıt kararı: **NO VALIDATED SIGNAL**. Bu yalnızca dört coinlik prospektif shadow testtir; 20'den az bağımsız olay oluşursa sonuç INCONCLUSIVE sayılacak. Eşik ayarı, sembol değiştirme veya erken durdurma yapılmayacak.
- MEAFLOW72 untouched; ana strateji/ana dal değiştirilmedi, ham veri veya artifact silinmedi.


### 9.59. PUMP-12 sabit kurallar tarihsel regression replay — tamamlandı (2026-12-05)

- Kullanıcı isteğiyle PUMP-12'nin iki sabit kuralı, mevcut PUMP-10 hourly feature artifact'i `15884941676` üzerinden bağımsız kodla tekrar hesaplandı. Yeni piyasa ZIP'i indirilmedi; eşikler veya kurallar değiştirilmedi.
- Teknik replay **PASS**: 2025/2026 alert, episode, hit, precision, recall, unmatched alert/coin-day ve median lead-time metrikleri kayıtlı PUMP-10 event-level raporuyla eşleşti.- 2026 sonuçları:
  - `decline15_volume_p95`: 65 alarm, 147 episode, 17 hit; episode recall **%11,56**, matched-alert precision **%26,15**, 48 eşleşmeyen alarm, **0,0358/coin-gün**, medyan lead **20 saat**.
  - `decline15_recovery_volume`: 38 alarm, 147 episode, 10 hit; episode recall **%6,80**, matched-alert precision **%26,32**, 28 eşleşmeyen alarm, **0,0209/coin-gün**, medyan lead **29 saat**.- 2026 dönemi daha önce incelenmiş olduğundan untouched OOS değildir. Bu tekrar yeni predictive evidence sayılmaz; yalnızca uygulama/regression kontrolüdür.
- Ayrıntılı rapor: [PUMP12_FROZEN_RULE_HISTORICAL_REGRESSION_2026-12-05.md](PUMP12_FROZEN_RULE_HISTORICAL_REGRESSION_2026-12-05.md), commit `53937e92cd74e273fd79b9fd6122ab1176c6a9cd`.
- PUMP-12'nin ileriye dönük 180 günlük dönemi **2026-12-06 00:00 UTC'de başlayacak**; henüz başlamadığı için ileri dönem performansı ölçülemedi. Sabit kurallar ve ön kayıt değiştirilmedi.- Karar: **PASS** teknik replay; **NO PROMOTION** performans açısından. İki kural da pozitif episode'ların çoğunu kaçırıyor.
- Yeni market ZIP indirme: 0; artifact silme: 0; canlı alarm: kapalı. MEAFLOW72 untouched.


### 9.60. PUMP-12 kural bileşenleri ablation testi — tamamlandı (2026-12-05)

- Mevcut PUMP-10 feature artifact'i `15884941676` yeniden kullanıldı (yaklaşık 9,5 MB indirilmiş artifact; 3.798.555 saatlik satır, FUSDT/ZEREBROUSDT/PORTALUSDT/LPTUSDT). Yeni piyasa ZIP'i indirilmedi.
- PUMP-12'nin iki kuralı değiştirilmeden, yalnızca bileşen katkısını anlamak için iki sabit kontrol koşulu eklendi: yalnızca P95 hacim ve yalnızca %15 drawdown. Bu eşik araması değildir; geçmiş veri ablation tanısıdır.
- 2026:
  - Yalnız P95: 169 alarm, 147 episode, 36 hit; recall %24,49, precision %21,30, 133 eşleşmeyen alarm, 0,0992 eşleşmeyen alarm/coin-gün, medyan lead 14,5h.
  - Yalnız drawdown15: 500 alarm, 69 hit; recall %46,94, precision %13,80, 431 eşleşmeyen alarm, 0,3216/coin-gün, medyan lead 11h.
  - Rule 1 (drawdown15 + P95): 65 alarm, 17 hit; recall %11,56, precision %26,15, 48 eşleşmeyen alarm, 0,0358/coin-gün, medyan lead 20h.
  - Rule 2 (Rule 1 + ret6h [-2%, +5%]): 38 alarm, 10 hit; recall %6,80, precision %26,32, 28 eşleşmeyen alarm, 0,0209/coin-gün, medyan lead 29h.
- 2025 keşif döneminde de aynı yönlü trade-off görüldü: Rule 1 P95-only'ye göre precision'ı %31,51'den %36,00'ya yükseltirken recall'ı %22,33'ten %13,11'e düşürdü; Rule 2 recall'ı %5,83'e indirdi.
- Yorum: %15 düşüş filtresi alarm yükünü belirgin azaltıp precision'ı sınırlı artırıyor, fakat pozitif episode'ların çoğunu kaçırıyor. Recovery filtresi daha da seçici, fakat recall daha düşük. P95-only ve drawdown-only yalnızca ablation referanslarıdır; yeni aday olarak terfi ettirilmedi.
- Önceki PUMP-10 kayıtlı Rule 1/2 metrikleri bu replay'de yeniden üretildi. 2026 daha önce incelenmiş olduğundan untouched OOS değildir; sonuçlar ileriye dönük kanıt sayılmaz.
- Ayrıntılı rapor: [PUMP12_HISTORICAL_ABLATION_RESULTS_2026-12-05.md](PUMP12_HISTORICAL_ABLATION_RESULTS_2026-12-05.md), commit `76418f7c96e819d1cf51e72d1ac6e47310f17b74`.
- Tekrarlanabilir kod: `research/pump12_historical_ablation.py`, commit `9326ee25645010a2f7275190c254b293d035de06`.
- Karar: **NO PROMOTION**. İki kayıtlı kural sabit kalıyor. Prospektif gözlem 2026-12-06 00:00 UTC'de başlayacak; bu ablation otomatik veri toplayıcı veya canlı alarm kurmadı. Prospektif testin operasyonel sayılması için ayrıca test edilmiş veri toplama hattı gerekiyor.
- Yeni market ZIP indirme: 0; eşik/kural değişikliği: 0; artifact silme: 0; canlı alarm: kapalı. MEAFLOW72 untouched.


### 9.61. PUMP-12 prospektif shadow collector kurulumu ve kaynak doğrulaması (2026-12-05)

- İlk saatlik REST collector workflow'u [47498273788](https://github.com/MeaAi/mea/actions/runs/47498273788) teknik olarak derlendi ancak Binance USD-M Futures REST endpoint'i GitHub-hosted runner bölgesinden HTTP 451 döndürdü. Bu çalışmada veri kaydedilmedi; gerçek ileri test başlamadı.
- Alternatif kaynak: Binance Vision USD-M Futures daily 1h kline ZIP + CHECKSUM. Aynı dört sembol, aynı hourly OHLCV alanları, aynı iki sabit kural, aynı P95/drawdown/recovery/cooldown; sinyal eşikleri değişmedi. Arşiv günlük kapanıştan sonra erişildiği için sinyaller günlük gecikmeyle kronolojik olarak yeniden kurulacak; bu live intraday alert değildir.
- Günlük workflow .github/workflows/pump12-prospective-shadow.yml default main üzerinde schedule edildi: her gün 04:17 UTC, önceki UTC gününü işler. GitHub schedule default branch gerektirdiği için workflow tanımı main'de; script ve veri checkout/push yalnızca research/pump07-early-accumulation branch'inde. MEAFLOW72 stratejisi değiştirilmedi.
- Workflow run [47498393164](https://github.com/MeaAi/mea/actions/runs/47498393164) PASS: Python syntax, HEAD-only erişim ve 2026-12-03 için 4 sembollük checksum/CSV smoke. ZIP'ler: FUSDT 1,378 B; ZEREBROUSDT 1,417 B; PORTALUSDT 1,479 B; LPTUSDT 1,234 B; toplam 5,508 B. Her sembolde 24 saatlik bar, SHA256 doğrulandı; prospective data yazılmadı.
- Collector: research/pump12_daily_shadow_collector.py; hourly REST denemesi research/pump12_hourly_shadow_collector.py (başarısız kaynak prototipi, ileri testte kullanılmayacak).
- Günlük kaynak/parser smoke workflow [47498505978](https://github.com/MeaAi/mea/actions/runs/47498505978) PASS. Başlangıç tarihinden önceki 31 tam UTC günün (2026-11-04–2026-12-04) arşiv kapsamı/byte smoke testi workflow [47498593500](https://github.com/MeaAi/mea/actions/runs/47498593500) içinde çalışıyor; sonuç henüz alınmadı.
- Ön kayıt başlangıcı 2026-12-06 00:00 UTC. İlk gözlem günü 6 Aralık arşivi 7 Aralık 04:17 UTC workflow'unda işlenecek. Test, ilk günün 4 arşivi checksum doğrulanıp barlar/alertler research branch'e commit edilmeden “başladı” sayılmayacak.
- Prospektif günlük arşivler küçük; 2026-12-03 test partition toplam 5,508 B. Warm-up boyutu ve tam erişim doğrulaması sonuçlanınca kaydedilecek. Ham ZIP'ler Git'e saklanmayacak; yalnız compact hourly CSV, alert, manifest ve status dosyaları.
- MEAFLOW72 untouched; hiçbir ham veri/artifact silinmedi; canlı emir/alert yok.


### 9.62. PUMP-12 warm-up archive erişim denetimi — kısmi PASS / yayın gecikmesi (2026-12-05)

- Workflow [47498593500](https://github.com/MeaAi/mea/actions/runs/47498593500) başarıyla tamamlandı; collector syntax, HEAD audit ve 4 sembollük checksum/parser smoke PASS.
- 31 günlük warm-up denetiminde 124 olası günlük 1h ZIP'ten **120/124** arşiv indirildi ve SHA256 + CSV parser doğrulandı; toplam **161.181 byte**, **2.880 hourly row**. Eksik 4 arşivin tamamı 2026-12-04 FUSDT/ZEREBROUSDT/PORTALUSDT/LPTUSDT; Binance Vision daily arşivinin henüz yayımlanmamış olması nedeniyle HTTP 404 döndü. Bu bir veri hatası olarak gizlenmedi.
- İlk observation günü 2026-12-06 arşivi 2026-12-07 04:17 UTC'de işlenecek. O zamana kadar 2026-12-04 ve 2026-12-05 arşivleri yayınlanmış olmalı; ilk gerçek collector çalışması warm-up bootstrap'ını tekrar yapıp START öncesi 32 tam günü checksum doğrulamalı. Başlangıç P95 eşiği için 720 geçmiş saatlik qv6 dağılımı yeterli olmalıdır.
- Bu smoke testte warm-up CSV'si yazılmadı ve ileri dönem verisi kaydedilmedi. Prospektif test henüz başlamadı. İlk günlük collector başarısız olursa 6 Aralık gözlemi missing/unavailable olarak kaydedilecek, sıfırla doldurulmayacak.
- MEAFLOW72 untouched; raw ZIP'ler repoya commit edilmedi; live alert/order yok.


### 9.63. PUMP-12 outcome tail, backfill ve final evaluator — plan/kod güncellemesi (2026-12-05)

- Birincil hedef 48h future-high olduğu için 180 günlük sinyal dönemi 2027-06-03 23:00 UTC'de bitse de son sinyallerin etiketini çözmek için **2027-06-04 ve 2027-06-05** saatlik barları ayrıca toplayacağız. Bu iki günde sinyal üretimi yok; yalnız outcome tail.
- Collector, günlük workflow gecikmesi/hatası durumunda en erken eksik observation gününü seçerek kronolojik backfill yapacak. Eksik gün sıfır mumla doldurulmayacak.
- Final evaluator eklendi: research/pump12_shadow_evaluate.py. 24h secondary ve 48h primary label, episode eşleştirme, alert precision, episode recall, unmatched alert/coin-day, lead-time median/IQR, coin bazında coverage raporlayacak. Tail saatleri sinyal denominator'ına dahil edilmeyecek.
- Plan güncellendi: [PUMP12_PROSPECTIVE_SHADOW_VALIDATION_PLAN_2026-12-05.md](PUMP12_PROSPECTIVE_SHADOW_VALIDATION_PLAN_2026-12-05.md), commit 8ffb28b0a96a953109857ba460f31e6313df22d1 (warm-up correction) ve eb7061e83481ef6de87d68dc0ab9e010a7e4edbb (outcome tail/backfill).
- Bu kod değişiklikleri henüz ilk prospective daily collection ile çalıştırılmadı. İlk veri günü 2026-12-06; 6 Aralık arşivi 7 Aralık'ta işlenecek. Prospektif test sonuçları yok.
- MEAFLOW72 untouched; no live alerts/orders; no raw ZIPs committed.


### 9.64. PUMP-12 son collector/evaluator doğrulaması — PASS; ileri gözlem beklemede (2026-12-05)

- Workflow [47499163840](https://github.com/MeaAi/mea/actions/runs/47499163840) başarılı tamamlandı. Güncel collector ve final evaluator Python syntax kontrolü PASS; HEAD, 4 coin parser/SHA256 smoke PASS.
- Önceki run [47498929979] sırasında HEAD isteğinde bağlantı reset oldu. Collector'a 4 denemeli exponential retry eklendi; bu run'da kaynak doğrulaması başarıyla tamamlandı.
- Warm-up smoke: 31 günlük test aralığında 124 arşivden **120/124** kullanılabilir; **161.181 B** ve 2.880 hourly rows checksum/parser doğrulandı. Dört eksik dosya 2026-12-04 tarihine ait; günlük archive henüz yayınlanmadığı için beklenen 404. 2026-12-05 arşivi de henüz tamamlanmış değil.
- İlk gerçek collector run 2026-12-07 04:17 UTC'de 2026-12-06'yı işleyecek; warm-up'ı 2026-11-04–2026-12-05 tam aralığı için tekrar indirip SHA256 doğrulayacak. Bu aralık o tarihte yayınlanmış olmalı. Eğer 4 coin × 32 gün bootstrap tam değilse ilk gözlem günü commit edilmez ve test başlangıcı PASS sayılmaz.
- Sinyal penceresi 180 gün (2026-12-06–2027-06-03); son 48h outcome tail için 2027-06-04 ve 2027-06-05 bars alınacak, bu günlerde alert üretilmeyecek. Evaluator 24h/48h label ve coin-day/lead metrics için hazır; final evaluator henüz gerçek data üzerinde çalıştırılmadı.
- Prospektif observations saved: **0**; alerts: **0**; live orders: **0**. Testin başlangıcı 2026-12-06 UTC olarak sabit; bu setup/validation değil, actual prospective result. MEAFLOW72 untouched.


### 9.65. PUMP-12 warm-up off-by-one correction — code fixed; 32-day smoke required (2026-12-05)

- Final collector review found that both warm-up loops used an exclusive stop date of `START - 1 day`, which included 2026-11-04 through 2026-12-04 (31 days), not the intended 32 days through 2026-12-05.
- Fixed `research/pump12_daily_shadow_collector.py` on `research/pump07-early-accumulation`: warm-up smoke now iterates through `START` exclusively (32 days); first-run bootstrap also includes 2026-12-05; manifest records `warmup_days: 32`.
- The previous 120/124 archive result is retained as the 31-day partial smoke only. It does not satisfy the pre-start requirement. Need a fresh 128/128 archive checksum/parser smoke before accepting the first prospective day.
- Plan amended in `research/PUMP12_PROSPECTIVE_SHADOW_VALIDATION_PLAN_2026-12-05.md`. No prospective data or alerts were generated by this correction. MEAFLOW72 untouched; no live alerts/orders.


### 9.66. PUMP-12 warm-up smoke enforced as collection gate (2026-12-05)

- The 32-day warm-up smoke now fails the workflow unless all **128/128** symbol-day archives are available and checksum/parser-valid; a missing archive is no longer reported as a green smoke test.
- Default-branch workflow `pump12-prospective-shadow.yml` now runs this smoke on scheduled collection while `research/data/pump12/warmup.csv` is absent. The collector/bootstrap step follows only after smoke passes. Once the warm-up file is committed, repeated smoke downloads are skipped.
- The workflow change on `main` also triggers the existing push validation, which includes syntax, source, parser/SHA, and 32-day warm-up smoke. Workflow run result must be checked before declaring validation complete.
- No prospective data or alerts generated by these workflow changes. MEAFLOW72 untouched; live alerts/orders remain off.


### 9.67. PUMP-12 32-day gate execution — FAIL/CORRECTLY BLOCKED by unpublished archives (2026-12-05)

- Workflow run [47506921680](https://github.com/MeaAi/mea/actions/runs/47506921680) on the workflow change completed with failure at the warm-up smoke. Syntax, HEAD-only check and the 2026-12-03 checksum/parser sample passed.
- Corrected 32-day smoke result: **121/128 archives**, 2,904 hourly rows, 162,562 ZIP bytes. Seven unavailable archives were: ZEREBROUSDT/PORTALUSDT/LPTUSDT for 2026-12-04 and all four symbols for 2026-12-05; each returned HTTP 404. No prospective observations were written. This is an expected archive-publication gate, not a signal result.
- The failure confirms the gate prevents collection with incomplete warm-up. Retry at the next scheduled run after daily archives publish; require 128/128. The 2026-12-06 prospective day remains not started as of this log entry.
- MEAFLOW72 untouched; no raw archive data retained in repo; live alerts/orders off.


### 9.68. PUMP-12 warm-up gate rerun — still blocked by archive publication (2026-12-05)

- Rerun job [145642602969](https://github.com/MeaAi/mea/actions/runs/47506921680) completed **FAIL** at step 6, warm-up archive coverage. Syntax, HEAD-only source validation, and 2026-12-03 sample checksum/parser checks passed.
- Updated 32-day smoke: **123/128** archive files, **2,952 hourly rows**, **165,319 ZIP bytes**. Five missing/unavailable files: ZEREBROUSDT 2026-12-04, and FUSDT/ZEREBROUSDT/PORTALUSDT/LPTUSDT 2026-12-05; all returned HTTP 404. Compared with the earlier attempt, two additional archives became available; five remain unpublished.
- The collection/bootstrap steps were skipped; no warm-up CSV or prospective observations were written. This is a correct fail-closed gate, not a model/signal failure.
- Do not repeatedly rerun on the same day; next meaningful check is the next scheduled workflow after daily archives publish. Require **128/128** before proceeding. First prospective day 2026-12-06 remains unprocessed/not started.
- MEAFLOW72 untouched; no raw ZIPs committed; live alerts/orders off.


### 9.69. PUMP-12 warm-up all-or-nothing gate removed — partial coverage supported (2026-12-05)

- Kullanıcı kararı: yalnızca birkaç günlük arşiv yayımlanmadı diye prospektif test iptal edilmeyecek; 128/128 warm-up arşiv zorunluluğu kaldırıldı.
- Collector artık 32 günlük warm-up arşivlerini sembol-gün bazında bağımsız indirip doğrular; bulunanlar kullanılır, bulunmayanlar eksik olarak manifestte kalır. Eksik mumlar sıfırla doldurulmaz.
- Veri sızıntısı/yanlış pencere oluşmaması için özellikler timestamp sürekliliği ister: 6h hacim/getiri yalnızca ardışık saatlerde; 7 günlük drawdown yalnızca kesintisiz 168 saatlik pencerede hesaplanır. P95, önceki 720 takvim saati içindeki geçerli 6h pencerelerinden hesaplanır.
- Her sembol için P95 başlangıcında en az 240 geçerli 6h pencere aranır. Bir sembolde bu asgari geçmiş yoksa yalnızca o sembolün sinyali yeterli geçmiş oluşana kadar kullanılamaz; tüm test iptal edilmez.
- Warm-up smoke artık 128/128 şartı koymaz; mevcut arşiv sayısını, eksik sembol-günleri ve sembol başına geçerli pencere sayısını raporlayan tanı kontrolüdür.
- Workflow'daki 128/128 bloklayıcı kapı kaldırıldı. Sabit cohort, kurallar, P95, cooldown, 180 günlük gözlem penceresi ve outcome etiketleri değişmedi.
- Bu commit henüz Actions üzerinde doğrulanmadı. Prospektif test, ilk gözlem gününün checksum doğrulanıp commit edilmesiyle başlayacak. MEAFLOW72 untouched; canlı emir yok.


### 9.70. PUMP-12 son warm-up günü eksikse 31 günlük fallback (2026-12-05)

- Kullanıcı netleştirdi: 32 günlük warm-up aralığının son günü (2026-12-05) yayımlanmamışsa test 31 günlük önceki dönemle devam etsin; yalnız bu nedenle test iptal edilmesin.
- Collector smoke ve ilk bootstrap manifestine `31-day-fallback` modu eklendi. Son warm-up tarihi, sembol başına gerçekten mevcut takvim günü sayısı, son mevcut tarih ve geçerli kesintisiz 6h pencere sayısı raporlanacak.
- 2026-12-04 gibi daha eski bir sembol-gün de eksikse o coin için 31 gün varmış gibi gösterilmeyecek; fiili kapsama raporlanacak. En az 240 geçerli 6h pencere koşulu korunur. Yeterli geçmişi olmayan coin geçici olarak sinyal dışı kalır; diğer coinler çalışır.
- Eksik mumlar doldurulmaz; zaman boşluğunu aşan feature pencereleri üretilmez. PUMP-12'nin sabit sinyal tanımları, P95, coin listesi ve 180 günlük dönem değişmez.
- MEAFLOW72 untouched; canlı emir yok.



### 9.71. PUMP-12 31-day fallback Actions doğrulaması — PASS (2026-12-05)

- Workflow run [47517094589](https://github.com/MeaAi/mea/actions/runs/47517094589) başarıyla tamamlandı (**SUCCESS**). Python compile, HEAD-only kaynak kontrolü, örnek Binance Vision arşiv parser/SHA256 kontrolü ve warm-up smoke adımlarının tamamı PASS.
- Warm-up smoke sonucu: **31-day-fallback**; 128 beklenen arşivin **124/128** tanesi mevcut ve doğrulandı. Eksik olan dört dosyanın tamamı yalnızca son warm-up günü **2026-12-05** için (FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT). Daha eski sembol-gün eksiği yok.
- Her sembolde 31 takvim günü (2026-11-04–2026-12-04), sembol başına 744 saat / toplam **2,976 hourly rows**; ZIP toplamı **166,736 bytes**. Her coin için **739** geçerli kesintisiz 6h penceresi; gerekli minimum **240**. Dört coin de P95 başlangıcı için yeterli.
- Böylece kullanıcının istediği “son gün eksikse 31 günle devam et” kuralı gerçek Actions ortamında doğrulandı. Önceki mesajdaki ZEREBRO 2026-12-04 eksikliği artık geçerli değil; bu çalıştırmada o arşiv de mevcut.
- Bu workflow bir validation/push koşusudur: prospective collection adımı **SKIPPED**, warm-up CSV/alert/observation yazılmadı. Prospektif test henüz başlamadı; başlangıç tarihi 2026-12-06 UTC olarak sabit. İlk gerçek gözlem, tamamlanmış günün arşivi yayımlandıktan ve kolektör tarafından commit edildikten sonra başlayacak.
- MEAFLOW72 ve ana stratejiye dokunulmadı. Canlı alarm/emir yok.


### 9.72. PUMP-13 recovery-momentum ablation — exploratory candidate, not promoted (2026-12-05)

- New isolated branch: `research/pump13-recovery-momentum`, created from `research/pump07-early-accumulation`. PUMP-12 frozen rules, default branch, and prospective shadow workflow were not modified.
- Reused artifact `15884941676` (9,903,208-byte ZIP); no new market data download. Hourly feature panel: 63,310 rows, FUSDT/ZEREBROUSDT/PORTALUSDT/LPTUSDT, 2025-01-01 through 2026-12-04 (FUSDT begins 2025-06-18).
- Research review: market-buy order surges are reported as strong **pump-onset detection**, not necessarily pre-pump prediction (ACM 2023, `The Doge of Wall Street`). Scheduled Telegram-pump studies report up to 60-minute pre-announcement prediction, but are not directly comparable to organic pump forecasting (Fantazzini & Xiao 2023; Hu et al. SIGMOD 2023). A 2025 JFQA study documents run-ups followed by rapid reversals, motivating a risk-aware TP/SL label. A 2026 JFM study supports order flow for broader crypto return prediction, not direct pump event prediction.
- Candidate frozen from training window 2025-01-01..2025-09-30: PUMP-12 Rule 1 (`drawdown_7d <= -15%` and `qv_6h >= prior P95`) AND `ret_7d >= 2025 training q90`. Threshold **+17.6444%**. Validation window 2025-10-03..2025-12-31 (48h purge); holdout 2026-01-01..2026-12-04. Alert cooldown 24h per symbol.
- 2026 holdout: Rule 1 65 alerts, 13/65 (+20% before -10%), 17/147 positive episodes matched, 26.2% matched-alert precision. Rule 2 38 alerts, 9/38 risk-aware wins, 10/147 episodes matched, 26.3% precision. Candidate 26 alerts, **11/26 (42.3%)** risk-aware wins, 10/147 episodes matched, **38.5%** matched-alert precision, 6.8% episode recall, median lead 19h (Rule 2: 29h).
- Non-overlapping close-entry +20% TP/-10% SL replay, one open trade per symbol: Rule 1 61 trades (13 TP/21 SL/27 time), mean +1.19%, PF 1.30; Rule 2 36 trades (9 TP/10 SL/17 time), mean +2.08%, PF 1.60; candidate 26 trades (11 TP/14 SL/1 time), mean +3.17%, PF 1.59. With illustrative 0.20% round-trip cost: candidate mean +2.97%, PF 1.54; not actual user fee estimate. No funding/slippage model.
- Candidate concentration: FUSDT 2 trades (1 TP/1 SL, mean +5.0%); PORTALUSDT 13 (4 TP/9 SL, mean -0.77%); ZEREBROUSDT 11 (6 TP/4 SL/1 time, mean +7.48%); LPTUSDT 0. Almost all aggregate gain came from ZEREBROUSDT; not cross-coin robust. Candidate's 2025 validation was only 7 trades (5 TP/2 SL), too small to prove reliability.
- One-hour taker-buy ratio / 6h buyer imbalance filters did not produce stable holdout improvement. ExtraTrees exploratory classifier did not improve risk-adjusted outcomes; buyer-flow features had low feature importance, while 30d drawdown and 24h realized volatility dominated.
- Decision: retain as research candidate only; **do not promote to live or replace PUMP-12**. It reduced alerts and improved matched-alert precision, but did not increase episode recall over Rule 2, had similar PF, later timing than desired, and profits were concentrated in one symbol. Current hourly panel cannot test L2 book depletion / second-level aggressive order bursts.
- Next experiment: small targeted 1m/aggTrade and shallow-L2 sample for the same four coins around event and matched-control windows; measure aggressive-buy acceleration, multi-level OFI, depth depletion, spread expansion and price impact. Keep PUMP-12 prospective shadow unchanged.
- Files: `research/PUMP13_RECOVERY_MOMENTUM_ABLATION_2026-12-05.md`; `research/pump13_recovery_momentum_ablation.py`.
- MEAFLOW72 untouched; no live alerts/orders.


### 9.73. PUMP-14 microstructure pilot — sample protocol recorded; data test pending (2026-12-05)

- New isolated branch: `research/pump14-microstructure-sample`, branched from PUMP-13. PUMP-12 frozen rule/workflow and MEAFLOW72 were not changed.
- Reopened existing hourly artifact `15884941676` (ZIP 9,903,208 bytes; expanded feature CSV 28,875,466 bytes). No new market data was downloaded.
- Existing label-panel candidate windows identified for targeted sampling: FUSDT 2026-09-09; ZEREBROUSDT 2026-10-12; PORTALUSDT 2026-11-25; shared recent positive-label window 2026-12-02..2026-12-04 across FUSDT/LPTUSDT/PORTALUSDT (ZEREBRO nearby). These are mechanical future-high label episodes, **not verified manipulation events** and not actual pump-onset timestamps.
- Recorded a pre-data protocol: event windows plus regime-matched non-event controls; Binance USD-M Futures aggTrades first; compute aggressive-buy quote acceleration, buyer/seller quote imbalance (correct aggressor direction), trade-size concentration, arrival-rate acceleration, short-horizon price impact/volatility. L2 depth depletion requires synchronized prospective depth stream and will not be inferred from aggTrades.
- Leakage controls: only information available at signal timestamp; event-level grouped splits; purge overlapping labels; report per-symbol results, false positives, precision/recall and lead time against price-defined onset; no tuning on final windows.
- Download gate: HEAD Content-Length for exact coin-day archives first; combined compressed cap 50 MB; skip unknown-length files; retain raw archives and SHA256 manifest. No raw data deleted.
- At the time of entry, protocol was recorded and data testing was pending. This was superseded by entry 9.74 below. PUMP-12 prospective shadow remains unchanged; no live alerts/orders.
- Report: [PUMP-14 microstructure pilot plan](PUMP14_MICROSTRUCTURE_SAMPLE_PLAN_2026-12-05.md).


### 9.74. PUMP-14 aggTrades pilot — archive/feature pipeline completed; no robust early signal yet (2026-12-05)

- Completed workflow run [47536155790](https://github.com/MeaAi/mea/actions/runs/47536155790) on branch `research/pump14-microstructure-sample`. Fixed two pipeline issues and reran successfully: missing runner-side manifest, then Binance CSV header parsing (`transact_time` was being read as a data value).
- Downloaded all 24 pre-audited Binance USD-M Futures daily aggTrades ZIPs. Combined compressed size **12,180,431 bytes (12.18 MB / 11.62 MiB)**, under the 50 MB cap. Each actual size matched HEAD Content-Length. SHA-256 recorded for all raw files.
- Raw ZIPs + hashes + feature CSVs retained in Actions artifact `pump14-raw-aggtrades-and-features` (artifact ID `15939447791`, 90-day retention) and downloaded to the active working file area. No raw data committed to Git.
- Generated 1m/5m aggressive buy/sell quote volume, quote-volume, trade count, buyer imbalance, top-1%-trade share proxy, close/high/low/return; daily summary and UTC coverage/checksum tables. Corrected aggressor side: `is_buyer_maker=true` indicates aggressive sell, not buy.
- Descriptive anchor-day check (not event/control test): quote volume on anchor day vs preceding 24h was FUSDT 1.73x, ZEREBRO 4.36x, PORTAL 2.25x. But pre-anchor buy imbalance was inconsistent; last 6h: FUSDT +3.93%, ZEREBRO -13.19%, PORTAL +1.36%. Anchor-day imbalance was negative for all three (-3.79%, -1.78%, -3.03%). This does **not** support a consistent aggressive-buy accumulation rule.
- Selected anchors are mechanical label-derived dates, not verified pump onsets. FUSDT/ZEREBRO did not reach +20% relative to prior sampled close in these windows; PORTAL first crossed +20% relative to prior sampled close on 2026-12-02 02:25 UTC, several days after its Nov 25 anchor. Therefore this is descriptive feature inspection, **not** precision/recall, profitability, or validated predictive testing.
- Decision: no robust early-warning signal established; do not promote or alter PUMP-12. Next: reconstruct price-defined onsets from hourly panel, match non-event controls, evaluate 1m/5m features at fixed lead times with episode/symbol grouping and strict timestamp cutoff. L2 depth remains untested and requires prospective synchronized depth capture.
- Report: [PUMP-14 aggTrades pilot results](PUMP14_AGGTRADES_PILOT_RESULTS_2026-12-05.md); workflow: [PUMP-14 aggTrades pipeline](../.github/workflows/pump14-aggtrades-pilot.yml).
- MEAFLOW72 untouched; no live alerts/orders.


### 9.75. PUMP-14 label correction and event/control follow-up (2026-12-05)

- Corrected 9.74: the three original sampled anchors (FUSUSDT 2026-09-09, ZEREBROUSDT 2026-10-12, PORTALUSDT 2026-11-25) **did not** cross +20% relative to the preceding 24h close within their sampled 48h windows. They were not valid event-onset examples. The earlier statement that PORTAL first crossed +20% on Dec 2 02:25 UTC is incorrect and superseded.
- Minute-level verification from the existing artifact: PORTALUSDT on 2026-12-04 crossed +20% relative to Dec 3 23:59 close (0.01068; threshold 0.012816) at 06:45 UTC. At 06:30, 15m quote volume was ~3.70M, ~39.8x trailing 24h 15m median; buyer imbalance -3.1%, 15m return +8.8%, 1h return +9.5%. At 06:45, 15m quote volume ~7.52M, 15m return +15.4%, 1h return +26.5%: late onset/acceleration detection, not pre-move.
- Exploratory rule (15m volume ratio >=3, aggressive-buy imbalance >=+10%, 15m return <=+5%; also 1h return <=+5%) produced one alert in the usable sample: PORTAL 2026-12-03 03:00 UTC, ratio 3.81x, imbalance +23.2%, 15m return +1.0%, 1h return +1.3%. Max subsequent high within 48h was only **+12.3% from signal close**, below +20% trade target. No positive trade hit.
- Prepared 8 price-defined +20% events (2 per symbol) and 8 same-symbol controls, matched by rank proximity in 7d drawdown, 24h volatility, 6h quote volume and 24h return. Some matches are imperfect; all will be reported. 64 daily archives (each pair -1 to +2 days) have been listed in the expanded workflow with a 50 MB HEAD size gate.
- Expanded workflow run [47536960721](https://github.com/MeaAi/mea/actions/runs/47536960721) failed before HEAD audit because pandas was unavailable in the audit step. The audit was fixed to use Python standard library in commit `b946e98b7b0f632d03ce037bafa574cf49a7f502`; it has **not yet run**. Current GitHub connection can commit/read/rerun existing jobs but does not expose workflow dispatch, and app-generated commits do not trigger push workflows. No expanded-sample data has been downloaded.
- Follow-up report: [PUMP-14 event/control follow-up](PUMP14_EVENT_CONTROL_FOLLOWUP_2026-12-05.md). Expanded workflow: [event/control aggTrades workflow](../.github/workflows/pump14-event-control.yml).
- Decision: the observed high-volume burst is not yet a successful early-warning signal. Continue with the expanded event/control sample when the workflow can be run; do not optimize toward a positive conclusion or promote the signal. PUMP-12 and MEAFLOW72 unchanged; no live alerts/orders.


### 9.76. PUMP-14 same-millisecond rush-trade proxy — directional event, control false positive (2026-12-05)

- Reopened raw nested aggTrades for PORTALUSDT 2026-12-04 event and controls Nov 25, Dec 2, Dec 3. Since Binance aggTrades omit original order IDs, same-millisecond/same-aggressor clusters (>=2 rows) are explicitly a **rush-trade proxy**, not exact order reconstruction.
- In the 1h before Dec 4 06:45 UTC +20% crossing: total quote volume 3.571M, overall buyer imbalance -3.3%; rush-proxy buy quote 0.850M vs sell 0.645M, rush imbalance +13.7%.
- Controls: Nov 25 1h rush imbalance +29.0% despite no +20% target; Dec 2 -21.9%; Dec 3 -57.1%. Thus positive rush-buy imbalance alone false-alarms in a non-event control. Dec 2 also had very large quote volume without +20% from signal close within 48h.
- Interpretation: combined volume acceleration + burst concentration + short-term price momentum may detect **onset**, but the current case is already up ~9.5% over 1h by 06:30 and has a -3.1% aggressive buyer imbalance at that 15m burst. Not yet an early accumulation signal or profitable +20% entry.
- Updated report: [PUMP-14 event/control follow-up](PUMP14_EVENT_CONTROL_FOLLOWUP_2026-12-05.md).
- Expanded 8-event/8-control archive workflow is prepared and the audit code corrected, but it has not been executed due the connected GitHub action interface lacking workflow dispatch. Do not report its data/results as completed. Continue when execution is possible.
- No changes to PUMP-12, main strategy, or MEAFLOW72; no live alerts/orders.


### 9.77. PUMP-14 event/control workflow corrected for rush-trade features (2026-12-05)

- Rewrote `.github/workflows/pump14-event-control.yml` after inspection found the earlier automated text edit had misplaced the standard-library audit block. The corrected file now has: stdlib-only manifest + HEAD size audit; 50 MB gate; archive size verification; per-minute features; same-millisecond/same-side rush-trade proxy; event/control lead-time summaries; raw ZIP + SHA256 artifact retention.
- The analysis step now marks an event invalid if no minute-level +20% crossing is found within its 48h outcome window, and a control invalid if it does cross.
- Latest workflow commit: `3fe0b215e155ce1d655203f1a28ad34ca6ce10b8`. It has **not been executed**. The GitHub app connection here has no workflow-dispatch action; app-created commits do not start push workflows. Manual dispatch page: [Run PUMP14 event/control test](https://github.com/MeaAi/mea/actions/workflows/pump14-event-control.yml).
- No conclusion is drawn from the unexecuted expanded sample. Continue when the workflow is dispatched; do not alter PUMP-12 or MEAFLOW72.


## 10. PUMP14 mikro yapı olay-kontrol deneyi — etiket düzeltmesi ve veri kapısı (2026-12-05)

- Yeni dal: research/pump14-microstructure-sample. PUMP12/PUMP13 ve MEAFLOW72 ana stratejisine dokunulmadı.
- Önceki pilotta anchor olarak seçilen FUS 2026-09-09, ZEREBRO 2026-10-12 ve PORTAL 2026-11-25 tarihlerinin sonraki 48 saatinde +20% fiyat eşiği oluşmadığı 1m veride kontrol edildi (maksimum ileri yüksek fiyatlar sırasıyla yaklaşık +4,7%, +8,8%, +8,1%). Bu tarihler gerçek etiketli olay olarak kullanılmayacak.
- Önceki rapordaki PORTAL 2026-12-02 02:25 +20% geçişi ifadesi hatalıdır. Doğrulanan gerçek eşik geçişi PORTAL 2026-12-04 06:45 UTC'dir. 06:30 civarındaki 15m hacim ~3,70m USDT (önceki 24h medyanının 39,8x'i), 15m getiri +8,8% idi; bu onset'e yakın tespit olup erken uyarı başarısı sayılmaz.
- PORTAL ön-eşik penceresinde toplam agresör buy imbalance 1h -2,3%, 6h -2,7%, 24h -7,5%; aynı-ms/agresör yönü en az iki aggTrade satırı rush proxy imbalance 1h +13,7%, 6h +4,8%. Fakat 2026-11-25 non-event penceresinde aynı 6h rush proxy +18,6% olduğundan bu özellik tek başına ayırt edici değildir.
- 2026-12-03 03:00 UTC keşif alarmı (volume_ratio>=3, buy_imbalance>=10%, ret_15m<=5%) sonrası 48h maksimum ileri high +12,3%; +20% hedefi yakalanmadı.
- Genişletilmiş örneklem ön kaydı: FUS, LPT, PORTAL, ZEREBRO için 8 fiyat-eşiği olay + 8 kontrol; gerekli 64 günlük aggTrades arşivi. Olaylar manipülasyon teyidi değildir; mekanik 24h önceki close referansına göre sonraki 48h +20% high etiketidir.
- İlk workflow run 47537356651 (commit 3fe0b215e155ce1d655203f1a28ad34ca6ce10b8) teknik olarak tamamlandı ancak manifest CSV satır sonundaki CR nedeniyle 64 HEAD isteğinin tamamı malformed URL hatası verdi. all_head_200=False, 0 byte raporu gerçek boyut değildir. Download ve feature adımları atlandı; yeni arşiv indirilmedi.
- CRLF/LF düzeltmeleri yapıldı; son workflow düzeltme commit'i cceee253a1dcfdbb1dacc78c2dbeae420be34460. Bu commit sonrası başarılı HEAD koşusu henüz doğrulanmadı; Actions sayfasından workflow_dispatch gerekir: https://github.com/MeaAi/mea/actions/workflows/pump14-event-control.yml
- Ayrıntılı durum raporu: [PUMP14 olay-kontrol durum raporu](PUMP14_EVENT_CONTROL_STATUS_2026-12-05.md).
- Karar: **INCONCLUSIVE**. Veri indirme ve analiz başlamadı. 64/64 HEAD 200 ve toplam <=50MB kapısı geçilmeden indirme yok. Sonraki analizde olay ve kontrol geçerliliği dakika verisinde yeniden doğrulanacak; eşleşmelerden biri geçersizse tüm çift çıkarılacak.
- MEAFLOW72 etkisi: yok.


### 10.1. Workflow düzeltmesi — eşleşme bütünlüğü ve son kod (2026-12-05)

- Manifest yazımı LF satır sonuna sabitlendi; Bash HEAD ve download aşamalarında URL sonundaki CR karakteri temizleniyor.
- HEAD aşamasında artık 64 arşiv için gerçek URL denetimi yapılabilecek; önceki 0 byte değeri kullanılabilir boyut tahmini değildir.
- Analiz kodu olay ve kontrolü ayrı ayrı etiketleyip tek taraflı geçerli eşleşmeleri tutmayacak şekilde düzeltildi: olayın 48h içinde +20% crossing yapması ve kontrolün aynı koşulda crossing yapmaması birlikte zorunlu. Eşlerden biri başarısızsa çiftin tamamı çıkarılır.
- Özellik karşılaştırması yalnızca geçerli çiftler üzerinde 1/3/6/12/24h pencerelerinde yapılır.
- Son workflow commit'i: 0c6c6cbe330ed0dfc7148fae5c833aa1a657c2da. Bu kodun Actions koşusu henüz yok; HEAD denetimi ve veri indirme durumu hâlâ beklemede.


### 10.2. Arşiv boyutuna göre maliyet-kısıtlı örneklem — ön kayıt (2026-12-05)

- Run 47541793534 / Artifact 15941641949: CRLF düzeltmesi sonrası 64/64 günlük aggTrades arşivi HTTP 200 ve Content-Length ile doğrulandı.
- Tam 8 olay + 8 kontrol örnekleminin 64 benzersiz arşiv boyutu 143.676.998 byte (143,677 MB); 50 MB indirme kapısı nedeniyle **hiçbir arşiv indirilmedi**.
- Özellik/flow değerlerine bakılmadan, yalnızca arşiv boyutu minimizasyonuyla her sembolden en düşük maliyetli bir çift seçildi: FUS 2026-09-18 / 2026-08-22; LPT 2026-10-10 / 2026-10-06; PORTAL 2026-04-18 / 2026-05-07; ZEREBRO 2026-04-16 / 2026-04-10.
- Yeni aktif örneklem 4 olay + 4 kontrol = 8 anchor; 32 benzersiz günlük arşiv; audit dosyasından hesaplanan toplam 49.621.858 byte (49,622 MB). Bu alt örneklem keşif amaçlıdır; güç/genellenebilirlik sınırlıdır.
- Workflow pairs.csv dört çifte daraltıldı. Yeni HEAD-only doğrulaması henüz tamamlanmadı; indirme ancak 32/32 HTTP 200 ve toplam <=50.000.000 byte doğrulanırsa başlar.
- Karar: **INCONCLUSIVE / indirme beklemede**. Bu seçim, performans ölçütlerine bakılarak yapılmadı. MEAFLOW72 etkisi yok.


### 10.3. Dakika-onset hizalama düzeltmesi ve ilk geçerli karşılaştırma (2026-12-05)

- Run 47541951755 / Artifact 15941269218: 4 coin, 4 olay + 4 kontrol, 32 günlük aggTrades arşivi; toplam gerçek sıkıştırılmış veri 49.621.858 byte. Tüm indirmeler HEAD Content-Length ile eşleşti; SHA-256 üretildi.
- İlk analizde kritik hizalama hatası bulundu: saatlik panelin zaman etiketi mum kapanış zamanı olmasına rağmen dakika crossing etiketten sonra aranmıştı. Bu, gerçek ilk geçişi kaçırıp sonraki crossing'i yakalıyor ve olay sonrasındaki fiyatı yanlışlıkla olay öncesi pencerelere sokuyordu. İlk PUMP14 analiz tablosu geçersiz sayıldı.
- Düzeltme: olay ilk crossing'i saatlik etiket zamanından önceki 24h içinde bulur ve crossing'in önceki 60 dakika içinde olmasını şart koşar. Kontrol kendi referansından önceki 24h + sonraki 48h boyunca +20% crossing içermemelidir. Kontrol karar zamanı olayın etiket-onset farkı kadar geriye hizalanır.
- Düzeltilmiş analiz Run 47542747681 / Artifact 15942485824; yeni Binance arşivi indirmeden önceki ham veri artifact'i tekrar kullanıldı. Analiz betiği: research/pump14_event_control_analyze.py; reprocess workflow: .github/workflows/pump14-reprocess-existing.yml.
- Dakika onset doğrulaması: FUS 15:08 UTC (etiket 16:00; 52 dk fark), LPT 06:22 (etiket 07:00; 38 dk), PORTAL 05:38 (etiket 06:00; 22 dk). ZEREBRO olay onset'i 06:42 (etiket 07:00; 18 dk) olsa da eşleşmiş kontrol 2026-04-10 08:01 UTC'de kendi +20% eşiğini aştığı için kontrol geçersiz; çift çıkarıldı. 4 çiftten 3'ü geçerli.
- 3h lookback rush imbalance >=8% keşif eşiği, gerçek onset'ten 15/30/60 dk önce 2/3 olayda ve 0/3 kontrolde görüldü. 180 dk öncesi 1/3 vs 0/3; 360 dk 0/3 vs 1/3; 720 dk 2/3 vs 1/3. Fisher exact tek yönlü p=0,20; örneklem n=3 ve eşik post-hoc olduğundan istatistiksel kanıt değil.
- Onset öncesi 6h rush imbalance olay/kontrol: FUS +11,80% / -7,48%; LPT +17,94% / +4,10%; PORTAL -3,07% / -3,85%. PORTAL ters yönlü olduğu için coinler arası tutarlılık henüz yok.
- Karar: **INCONCLUSIVE — 15–60 dk ufkunda test edilmeye değer keşif adayı var; üretim sinyali veya 6–12h erken uyarı iddiası yok.** Bir sonraki adım aynı kuralı değiştirmeden bağımsız ve daha büyük örneklemde rolling karar anlarıyla doğrulamak.
- Ayrıntılı rapor: [PUMP14 düzeltilmiş olay-kontrol sonuçları](PUMP14_CORRECTED_EVENT_CONTROL_RESULTS_2026-12-05.md).
- MEAFLOW72 / PUMP12 / PUMP13 etkisi: yok.


### 10.4. PUMP14 bağımsız ikinci örneklem — ön kayıt (2026-12-05)

Amaç: Düzeltilmiş ilk örneklemde keşfedilen 3h lookback rush imbalance >=8% adayını değiştirmeden, farklı olay/kontrol tarihlerinde doğrulamak. Eşik ve karar ufukları sonuçlara bakılarak ayarlanmayacak.

Örneklem seçim ölçütleri:
- Aynı dört coin, 2026 içinde ilk-cross saatlik olayları.
- Her olay için aynı coinde 7–21 gün aralığında, olayın 24h referansından önceki 24h + sonraki 48h içinde +20% crossing olmayan kontrol.
- Kontrol saatlik quote hacmi olay saatine yakın olacak şekilde seçildi.
- Önceki PUMP14 örneklemindeki olay/control tarihlerinden ayrı.
- Seçim sinyal/rush özelliklerine bakılarak yapılmadı.

| Coin | Olay etiketi UTC | Kontrol etiketi UTC |
|---|---|---|
| FUSDT | 2026-04-07 01:00 | 2026-04-26 01:00 |
| LPTUSDT | 2026-08-22 05:00 | 2026-09-04 06:00 |
| PORTALUSDT | 2026-06-24 06:00 | 2026-07-04 21:00 |
| ZEREBROUSDT | 2026-06-17 16:00 | 2026-06-29 07:00 |

Önceden sabitlenen test:
- Gerçek dakika onset, saatlik etiket kapanışından önceki 60 dakika içinde aranacak.
- Kontrol, kendi 24h referansına göre önceki 24h ve sonraki 48h boyunca +20% crossing içermeyecek.
- Rush proxy aynı milisaniye + aynı agresör yönünde en az iki aggTrade satırı.
- Ana aday: trailing 3h rush imbalance >= +8%.
- Ölçüm: gerçek onset'e 15, 30, 60, 180, 360, 720 dakika kala event/control hit sayıları.
- Eşik değiştirme veya yeni özellik seçimi yok; başarısız sonuç da kaydedilecek.
- 32 günlük arşiv için HEAD toplamı <=50.000.000 byte ve tüm URL'ler 200 değilse indirme yapılmayacak.

Durum: Ön kayıt tamamlandı; HEAD denetimi/indirme henüz çalıştırılmadı. MEAFLOW72 etkisi yok.


### 10.5. İkinci bağımsız örneklem — sonuç ve aday kuralın güncellenmesi (2026-12-05)

- Run 47543118297 / Artifact 15942775261: 32 arşiv HEAD 200; toplam 42.556.531 byte (42,557 MB); indirme ve SHA-256 doğrulaması başarılı.
- Dakika-onset doğrulaması: FUS 2026-04-07 00:39 (etiket 01:00, 21 dk), LPT 2026-08-22 04:50 (etiket 05:00, 10 dk), ZEREBRO 2026-06-17 15:47 (etiket 16:00, 13 dk) geçerli. PORTAL 2026-06-24 için ilk crossing önceki 60 dakikada bulunmadı; olay eşleşmesi çıkarıldı. Üç geçerli çift kaldı.
- İlk keşif kuralı 3h rush imbalance >=8% ikinci örneklemde 15/30 dk kala 1/3 olay ve 1/3 kontrol; 60 dk kala 1/3 olay ve 0/3 kontrol. İlk örneklemdeki 2/3–0/3 sonucu tekrarlanmadı; bu eşik kuralı reddedildi/üretime alınmayacak.
- Farklı ve daha sürekli bir bulgu: 6h lookback rush imbalance, olay ile eşleşmiş kontrol arasında 15 dk karar ufkunda ikinci örneklemde 3/3 pozitif; 30 dk ufkunda 3/3 pozitif; 60 dk ufkunda 2/3 pozitif.
- İlk ve ikinci örneklem birleştirildiğinde (6 geçerli çift): 6h rush imbalance olay-kontrol farkı 15 dk ufkunda 6/6 pozitif; 30 dk ufkunda 5/6; 60 dk ufkunda 4/6. Bu sonuç çoklu pencere/ufuk taramasından sonra görüldüğü için post-hoc keşiftir; istatistiksel doğrulama veya gerçek zamanlı alarm başarısı değildir.
- Yeni ön kayıt adayı: trailing 6h rush imbalance sürekli değişkeni; birincil karar zamanı gerçek onset'ten 15 dk önce, ikincil 30 ve 60 dk. Ana ölçüt eşleşmiş olay-kontrol farkının yönü ve medyanıdır; >=8% eşiği yalnızca ikincil raporlanacak, eşik değiştirilerek optimize edilmeyecek.
- Sonraki bağımsız örneklem: FUS 2026-03-17 03:00 / 2026-04-02 01:00; LPT 2026-09-18 15:00 / 2026-09-04 13:00; PORTAL 2026-08-02 18:00 / 2026-07-17 20:00; ZEREBRO 2026-08-09 04:00 / 2026-08-22 06:00. Kontroller aynı coin içinde 7–21 gün aralığında, +20% crossing içermeyen ve olay saatlik quote hacmine yakın adaylardan seçildi.
- Üçüncü örneklem için ön kayıt: 6h rush imbalance'da olay-kontrol farkı 15 dk ufkunda birincil; 30/60 dk ikincil. En az 3 geçerli çiftte median fark >0 ve çiftlerin en az 75%'inde fark pozitif olması keşif devamı için geçici eşik; tek başına üretim kabulü değildir. 32 arşiv için 50 MB HEAD kapısı korunur.


### 10.6. Üçüncü bağımsız örneklem — 6h yönlü rush hipotezi reddi, burstiness adayı (2026-12-05)

- Run 47543548019 / Artifact 15942458662: 32/32 arşiv HTTP 200; toplam 16.726.471 byte (16,726 MB); gerçek boyutlar doğrulandı.
- Dört eşleşmenin tamamı geçerli: FUS onset 02:45 (etiket 03:00; 15 dk), LPT 14:40 (etiket 15:00; 20 dk), PORTAL 17:26 (etiket 18:00; 34 dk), ZEREBRO 03:29 (etiket 04:00; 31 dk).
- Ön kayıtlı 6h rush imbalance birincil hipotezi üçüncü örneklemde 15 dk ufkunda yalnızca 2/4, 30 dk ufkunda 2/4, 60 dk ufkunda 2/4 eşleşmede olay-kontrol farkı pozitifti. Ön kayıt eşiği >=3/4 sağlanmadı; bu aday birincil sinyal olarak reddedildi.- Yeni keşif: trailing 3h rush_quote_share (aynı-ms/same-side cluster quote / toplam quote) olay-kontrol farkı üçüncü örneklemde 15/30/60 dk ufuklarının her birinde 4/4 pozitifti. İlk iki örneklemle birleştirildiğinde 60 dk ufkunda 9/10, 30 dk ufkunda 8/10, 15 dk ufkunda 8/10 pozitif fark görüldü.
- Bu özellik de çok sayıda lookback/lead kombinasyonu tarandıktan sonra seçildi; post-hoc keşiftir, istatistiksel doğrulama değildir. Rush proxy gerçek emir ID'si içermez.
- Karar: yönlü 6h rush imbalance hipotezi reddedildi. 3h rush_quote_share 60 dk ufkunda bir sonraki bağımsız örneklemde sınanmaya değer adaydır; henüz üretim sinyali değildir.
### 10.7. Dördüncü örneklem — burstiness adayının ön kaydı (2026-12-05)

Birincil aday: trailing 3h rush_quote_share. Birincil karar zamanı gerçek dakika onset'inden 60 dk önce; ikincil ufuklar 30 ve 15 dk. Ölçüt: her eşleşmede olay değeri - kontrol değeri; dördüncü örneklemde en az 3/4 pozitif eşleşme ve medyan fark >0 ise keşif devam edecek. Eşik optimizasyonu yapılmayacak.
| Coin | Olay etiketi UTC | Kontrol etiketi UTC |
|---|---|---|
| FUSDT | 2025-09-11 04:00 | 2025-09-18 04:00 |
| LPTUSDT | 2025-06-24 14:00 | 2025-06-07 16:00 |
| PORTALUSDT | 2025-06-24 06:00 | 2025-06-12 08:00 |
| ZEREBROUSDT | 2025-04-10 02:00 | 2025-04-02 03:00 |

Kontroller aynı coinde 7–21 gün aralığında, saatlik quote hacmi yakın ve saatlik panelde 24h önce +48h sonra +20% crossing içermeyen zamanlardan seçildi. Dakika onset ve kontrol geçerliliği tekrar doğrulanacak. 32 arşiv için 50.000.000 byte HEAD kapısı korunur. Bu örneklem 2025 dönemindendir; 2026 testlerinden ayrı tutulacaktır.


### 10.7.1. Dördüncü örneklem maliyet düzeltmesi (2026-12-05)

- İlk dördüncü örneklem HEAD denetimi Run 47544051470 / Artifact 15941914112: 32/32 HTTP 200 fakat toplam 118.926.651 byte (118,927 MB). 50 MB kapısı nedeniyle **hiçbir arşiv indirilmedi**.
- FUS 2025-09-11 / 2025-09-18 çifti, yüksek arşiv boyutu nedeniyle çıkarıldı. Aynı seçim ölçütlerini sağlayan ve saatlik quote hacmi yakın alternatif FUS 2025-10-10 22:00 / 2025-10-26 23:00 seçildi; saatlik panelde olay ilk crossing'i aynı kapanış saatinde, kontrol 24h öncesi +48h sonrası crossing içermiyor.
- Aktif örneklem artık FUS 2025-10-10 / 2025-10-26; LPT 2025-06-24 / 2025-06-07; PORTAL 2025-06-24 / 2025-06-12; ZEREBRO 2025-04-10 / 2025-04-02. Yeni HEAD denetimi zorunlu; 50 MB aşılırsa indirme yok.


### 10.7.2. Dördüncü örneklem ikinci maliyet düzeltmesi (2026-12-05)

- FUS 2025-10-10 / 2025-10-26 alternatifiyle ikinci HEAD denetimi Run 47544188082 / Artifact 15943340315 toplam 99.301.364 byte çıktı; indirme yapılmadı.
- Bu FUS çiftinin 8 arşivinden 71.667.808 byte tek başına FUS'a aitti; yüksek arşivli kontrol günleri nedeniyle çıkarıldı.
- Yeni FUS adayı: 2025-09-21 13:00 / 2025-09-29 15:00. Saatlik panelde olay ilk crossing'i saatlik etikette, kontrol 24h önce +48h sonra crossing olmadan; 7–21 gün ve benzer aktivite seçim şartlarını karşılıyor. Yeni HEAD denetimi bekleniyor.


### 10.8. Dördüncü bağımsız örneklem — 3h rush_quote_share ön kaydı (2026-12-05)

Amaç: İlk üç örneklemde keşfedilen trailing 3h rush_quote_share özelliğini, daha önce kullanılmamış 2025 olay/kontrol tarihleri üzerinde değiştirmeden sınamak. Bu, PUMP14'ün dördüncü bağımsız eşleştirilmiş örneklemidir.

Önceden sabitlenen değerlendirme:
- Birincil özellik: karar anından önceki 3 saatte (aynı milisaniye + aynı agresör yönü, en az iki aggTrade satırı) rush cluster quote toplamı / toplam quote hacmi.
- Birincil karar ufku: gerçek 1m +20% onset'inden 60 dakika önce; ikincil ufuklar 30 ve 15 dakika.
- Keşif devamı için geçici eşik: 60 dk ufkunda en az 3/4 eşleşmede olay rush_quote_share > kontrol ve medyan eşleşmiş fark >0. Bu eşik üretim kabulü değildir.
- Olay onset'i saatlik etiket kapanışından önceki 60 dakikada, 24h önceki kapanışın +20% high eşiğini ilk kez geçtiği dakika olarak doğrulanacak. Kontrol, kendi 24h referansına göre -24h ile +48h aralığında aynı eşiği geçmemeli. Geçersiz eşleşmenin iki tarafı da çıkarılacak.
- Rush proxy emir ID'si değildir; aynı-ms/same-side aggTrade küme vekilidir. Olay etiketleri de manipülasyon teyidi değil mekanik fiyat eşikleridir.
- 32 günlük arşiv için HEAD denetimi yapılacak; tüm URL'ler 200 olmalı ve toplam sıkıştırılmış boyut <=50.000.000 byte olmalı. Kapı geçilmezse indirme yapılmayacak.

| Coin | Olay etiketi UTC | Kontrol etiketi UTC |
|---|---|---|
| FUSDT | 2025-09-21 13:00 | 2025-09-29 15:00 |
| LPTUSDT | 2025-06-24 14:00 | 2025-06-07 16:00 |
| PORTALUSDT | 2025-06-24 06:00 | 2025-06-12 08:00 |
| ZEREBROUSDT | 2025-04-10 02:00 | 2025-04-02 03:00 |

Durum: Örneklem ve sabit kural workflow'a yazıldı; workflow henüz çalıştırılmadı. GitHub bağlantısında workflow_dispatch eylemi bulunmadığından Actions sayfasından elle başlatma gerekiyor: https://github.com/MeaAi/mea/actions/workflows/pump14-event-control.yml. Yeni arşiv indirilmiş veya sonuç elde edilmiş gibi raporlanmayacak.

Ana PUMP12/PUMP13 kuralları, MEAFLOW72 ve ana strateji değişmedi. Canlı alarm/emir yok.


### 10.9. Yeni literatür taraması — Telegram mesajı ve Hawkes işlem yoğunluğu (2026-12-05)

Bu tarama, PUMP14 mikro-yapı deneyinden ayrı iki olası veri yolunu değerlendirdi:

1. **Telegram koordinasyon mesajları:** PumpSense (ICBC 2026) çalışması 39 Telegram grubundan 283.017 mesaj ve 2.246 elle doğrulanmış pump başlangıç duyurusu içeren mesaj-seviyesi veri/kod yayımlıyor. Makale, LightGBM için F1=0,79 ve BGE-M3 için F1=0,83 raporluyor; fakat görev, pump başlangıç duyurusunu tespit etmek ve coin/borsa adını çıkarmak. Bu skorlar pump başlamadan saatler önce fiyat tahmini veya işlem kârlılığı değildir. Kod/veri deposu: https://github.com/AhmedMahrous00/icbc_2026_reproducibility ; makale: https://doi.org/10.1109/icbc67748.2026.11575494 . README, chat_data/ içindeki mesaj verisini ve API kullanmadan rapor üretebilen tekrar üretim betiğini doğruluyor.

2. **Önceden hedef coin tahmini:** Hu ve diğerlerinin 2023 ACM çalışması 2019–2022 döneminde Telegram'da organize edilmiş 709 olayı inceleyip kanal geçmişi dizilerinden planlanmış pump hedef coinini önceden tahmin etmeyi hedefliyor; açık kod/veri: https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency . Bu problem tanımı, yalnızca başlangıç duyurusunu algılamaktan erken uyarı hedefine daha yakın. Ancak planlı Telegram pump'ları tüm piyasa yükselişlerinin alt kümesidir; genellenebilir piyasa sinyali diye sunulmayacak.

3. **Hawkes / rejim değiştiren işlem yoğunluğu:** Fabre & Muni Toke (2026), Markov-modulated Hawkes process ile yüksek frekanslı kripto işlemlerinde anormal trade burst'lerini/manipülasyon şüphesini tespit ediyor. Bu çalışma burst'leri tespit etmeye yönelik; önceden fiyat tahmini veya belirli lead-time başarısı iddia etmiyor. Tam metin erişimi kısıtlı görünüyor. DOI: https://doi.org/10.1080/1351847X.2026.2624485 . Bu yöntem, PUMP14'teki aynı-ms cluster vekilinden daha istatistiksel bir olay yoğunluğu modeli olabilir; ancak önce dördüncü bağımsız örneklem bitirilecek.

4. **Piyasa-only volatilite/hacim anomali yolu:** Karbalaii (2026), düşük likiditeli Poloniex coinlerinde EWMA + volatiliteye göre filtreleme yaklaşımını Telegram teyitli olaylara karşı inceliyor; etiketler eksik olduğu için pozitif-unlabeled değerlendirme öneriyor. Bu, PUMP-12'nin mevcut coin-kendi-geçmiş P95 yaklaşımından farklı bir aday olabilir; ancak borsa/coin evreni farklı ve henüz doğrudan Binance USD-M verisine taşınamaz. DOI: https://doi.org/10.1504/IJBC.2026.154761 .

**Veri/etiket uyarısı:** PumpSense mesaj pencereleri 11 mesajı, merkez mesajın 5 öncesi + 5 sonrası olarak kuruyor. Bu nedenle yayımlanan pencere örneklerini canlı erken uyarı için doğrudan kullanmak gelecek mesaj sızıntısı yaratır. Canlıya uygun testte her karar anında yalnızca o ana kadar yazılmış mesajlar kullanılmalı; zaman bazlı bölme korunmalı. Makaledeki %1 civarı pozitif sınıf oranı da gerçek sınıf dengesizliğini vurguluyor.

**Karar:** Telegram veri yolu yüksek potansiyelli ayrı araştırma kolu olarak kaydedildi; henüz indirme veya model eğitimi yapılmadı. Öncelik sırası: (a) PUMP14 dördüncü bağımsız örneklemi değişmeden tamamlamak; (b) PumpSense ve Hu veri setlerinin lisans/indirilebilir boyut/mesaj zaman damgası ve hedef coin kapsamını doğrulamak; (c) yalnızca geçmiş mesajlarla planlı hedef coin tahmini için ayrı PUMP15 ön kaydı hazırlamak. Hawkes modeli, 2025–2026 mikro-yapı örneklemi üzerinde sonraki aday olarak saklanacak. PUMP12/PUMP13 ve MEAFLOW72 değişmedi.


### 10.8. Dördüncü örneklem — burstiness adayının ilk bağımsız doğrulaması (2026-12-05)

- İlk FUS 2025-09-11 / 2025-09-18 denemesi 118,927 MB; ikinci FUS 2025-10-10 / 2025-10-26 denemesi 99,301 MB çıktı ve ikisinde de indirme kapısı doğru biçimde durdurdu.
- Son FUS 2025-09-21 / 2025-09-29 alternatifiyle Run 47544306215 / Artifact 15943315675: 32/32 arşiv HTTP 200, toplam 45.678.301 byte (45,678 MB); indirme ve analiz başarılı.
- Dört çiftin tamamı dakika verisinde geçerli: FUS onset 12:32 (etiket 13:00; 28 dk), LPT 13:16 (etiket 14:00; 44 dk), PORTAL 05:39 (etiket 06:00; 21 dk), ZEREBRO 01:46 (etiket 02:00; 14 dk).
- Ön kayıtlı 3h rush_quote_share birincil ölçüsü 60 dk ufkunda 4/4 eşleşmede olay-kontrol farkı pozitif; medyan fark +9,62 yüzde puan. 30 dk ufkunda 3/4, medyan +8,78 puan; 15 dk ufkunda 3/4, medyan +9,21 puan. 60 dk birincil keşif kriteri (>=3/4 ve median>0) karşılandı.
- Dört örneklem toplamında 14 geçerli çiftin 3h rush_quote_share olay-kontrol farkı 60 dk ufkunda 12/14, 30 dk ve 15 dk ufuklarında 11/14 pozitif. Bu toplam, post-hoc özellik taramasından sonra oluştuğundan doğrulayıcı p-değeri gibi yorumlanmayacak.
- Aynı veri üzerinde normalizasyon fikri: 3h rush_quote_share - 12h rush_quote_share. Olay-kontrol farkı 60 dk ufkunda 11/14, 30 dk ufkunda 10/14 pozitif. Bu türetilmiş özellik de post-hoc; beşinci örneklemde sabit test edilecek.
- Beşinci örneklem ön kaydı: primary = (trailing 3h rush_quote_share - trailing 12h rush_quote_share), karar anı onset'ten 60 dk önce; secondary = 30 dk. En az 3/4 geçerli çiftte event-control farkı pozitif ve medyan >0 ise keşif devam edecek. Mutlak eşik optimize edilmeyecek. 50 MB indirme kapısı korunacak.


### 10.9. Beşinci örneklem — burstiness hızlanma ölçüsünün ön kaydı (2026-12-05)

Önceki 14 geçerli eşleşmede 3h rush_quote_share - 12h rush_quote_share, 60 dk karar ufkunda 11/14, 30 dk ufkunda 10/14 eşleşmede olay-kontrol farkı pozitifti. Bu özellik post-hoc keşif olduğundan şimdi ayrı tarihlerde sabit test edilecek.

- Birincil özellik: trailing 3h rush_quote_share eksi trailing 12h rush_quote_share.
- Birincil karar zamanı: gerçek dakika onset'inden 60 dk önce; ikincil 30 dk.
- Birincil ölçüt: event-control farkının medyanı >0 ve en az 3/4 geçerli çiftte pozitif olması. Mutlak eşik ayarlanmayacak.
- Seçilen örneklem (saatlik panelde ilk crossing saat etiketi ve kontrol dışlama penceresi doğrulandı):

| Coin | Olay etiketi UTC | Kontrol etiketi UTC |
|---|---|---|
| FUSDT | 2025-10-02 11:00 | 2025-09-25 10:00 |
| LPTUSDT | 2026-04-10 15:00 | 2026-04-26 12:00 |
| PORTALUSDT | 2026-06-20 02:00 | 2026-06-08 04:00 |
| ZEREBROUSDT | 2026-04-08 04:00 | 2026-04-27 04:00 |

- Dakika onset ve kontrol geçerliliği yeniden doğrulanacak. 32 arşiv için HEAD 200 ve toplam <=50.000.000 byte şartı; aşılırsa indirme yok.
- Karar: ön kayıt tamamlandı; sonuç görülmeden eşik/özellik değiştirilmeyecek.


### 10.10. Telegram veri kaynağı boyut/etiket ön denetimi — küçük Binance alt kümesi (2026-12-05)

PumpSense public GitHub deposunun recursive Git tree metadata'sı indirilen veri olmadan sayıldı:
- Tam repo tree: 25.432 dosya, 2.129.044.673 byte (~2,129 GB); bunun 25.416 dosyası chat_data altında ve toplam 2.128.566.821 byte. Bu nedenle tam repo klonlanmayacak.
- 1 MB veya daha küçük 13 kanalın CSV'leri seçilerek yalnızca uzaktan okundu; toplam 3.849.267 byte (~3,85 MB), 19.713 mesaj satırı, 156 etiketli pump duyurusu.
- Etiketli 156 olayın 112'si Binance, 18 PancakeSwap, 10 KuCoin, 8 Hotbit ve 8 Gate.io. Binance alt kümesi 8 kanala yayılıyor, 47 farklı hedef ticker içeriyor ve 2018-07-16 ile 2023-04-02 arasını kapsıyor.
- 112 Binance olayı kanal bazında: BINANCE_DAY 5; Binance Pump Time CZ 10; Binance Profit Signal 27; WHALE BINANCE GROUP PUMP 38; Crypto SignalT 17; Fat Cat Crypto 2; Bitmex Binance Whales Signals 7; Big Pump Signal 6.
- Aynı kanalda yalnızca geçmiş olayların hedef ticker frekansını kullanan basit walk-forward baseline (ilk olay/önceki geçmişi olmayanlar hariç, n=104): HR@1 3/104=2,88%; HR@3 12/104=11,54%; HR@5 22/104=21,15%; HR@10 32/104=30,77%. Bu basit baseline zayıf; model başarısı değildir.
- Karşılaştırma bağlamı: Hu et al. README'si 709 pump olayı için kendi farklı veri kümesinde SNN HR@1=25,3%, HR@5=47,1%, HR@10=59,9% raporluyor. Bu metrikler bizim küçük alt küme baseline'ıyla doğrudan karşılaştırılamaz; farklı veri, split ve model kullanılmıştır.
- PumpSense kod deposunun LICENSE dosyası MIT; ancak veri dosyalarının ayrıca lisans/yeniden kullanım koşulları netleştirilmeden ham mesajları MeaAi/mea içine kopyalamayacağız.

Karar: Telegram hedef-coin tahmini ayrı PUMP15 araştırma adayı olarak tutulacak. Tam PumpSense 2,13 GB verisi indirilmez. Önce Hu 2023'ün 709 olaylık ön işlenmiş train/test arşivlerinin gerçek boyutu ve lisans/formatı doğrulanacak; mümkünse yalnızca bu küçük model veri kümesi kullanılacak. Veri boyutu ve canlı zaman sızıntısı denetimi tamamlanmadan indirme veya eğitim yok. PUMP14'ün 2025 mikro-yapı doğrulaması paralel olarak sabit kalır.


### 10.9.1. Beşinci örneklem boyut optimizasyonu (2026-12-05)

- İlk HEAD denetimi Run 47544763316 / Artifact 15941989934: 32/32 HTTP 200, 52.439.786 byte (52,440 MB); 50 MB sınırını 2,44 MB aştığı için indirme yapılmadı.
- ZEREBRO 2026-04-08 / 2026-04-27 çifti 19,344 MB arşiv maliyeti nedeniyle çıkarıldı.
- Yerine ZEREBRO 2026-06-28 04:00 / 2026-07-07 06:00 seçildi. Saatlik panelde olay ilk crossing'i etiket saatinde; kontrol 24h önce +48h sonra crossing içermiyor. Yeni HEAD denetimi yapılacak.


### 10.11. Hu et al. (SIGMOD 2023) hedef-coin veri/kod denetimi — PUMP15 adayı (2026-12-05)

Kaynak: https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency ; çalışma: https://doi.org/10.1145/3588686 .

- Repo README: 2019-01-01–2022-01-15 döneminde Telegram'da gözlenen 709 P&D olayı ve 1.335 log örneği. PD_logs_cleaned.txt yalnızca 75.476 byte; TSV alanları kanal, oturum, coin, borsa, işlem çifti ve UTC zamanını içeriyor. Bu küçük log dosyası ayrı indirilebilir.
- Recursive repo metadata: tüm repo ~1.036 GB; TargetCoinPrediction/ kod + özellik kaynakları ~13,77 MB; Data/Telegram/Labeled/ ~137,04 MB; Data/Telegram/raw/ ~884,52 MB. Tam repo/raw mesaj arşivi indirilmeyecek.
- Modelin hedefi, belirli bir Telegram kanalında planlanan pump oturumu için hedef coin'i, duyuru anından önceki geçmişten sıralamak. Bu, PUMP hedefimize fiyat-only detection'dan farklı ve potansiyel olarak daha erken bir yol sunar; fakat yalnızca Telegram koordinasyonlu/planlı olaylara uygulanır.
- Özellik kodu, hedef coin ve negatif aday coinler için 1/3/6/12/24/36/48/60/72 saatlik Binance spot 1m fiyat/return/hacim/taker-buy quote özellikleri ile 3 gün öncesi market cap, sosyal metrikleri kullanıyor. Kanal geçmişindeki önceki pump coinleri ve özellikleri de sequence olarak ekleniyor. Özellikler event zamanından 30 dakika önce bitiriliyor; bu nedenle kağıttaki problem formülasyonu, pump başlamadan hedef coin sıralamasına uygundur.
- README'deki kendi veri/test tanımında SNN için HR@1=0,253; HR@5=0,471; HR@10=0,599 raporlanıyor. Bu, 709 olaylık farklı test düzeninin sonucu; bizim küçük PumpSense alt küme frekans baseline'ı ile kıyaslanamaz.
- Kod denetiminde önemli metodolojik risk: gen_feature.py zaman bazlı split uyguluyor (split timestamp 2021-05-09 civarı) fakat mean/std normalizasyonunu split'ten önce tüm pozitif+negatif veri üzerinde hesaplıyor. Bu, test dönemi dağılım bilgisini eğitim ön işleme aşamasına sızdırıyor. Ayrıca bu kodun güncel bağımlılıkları eski TensorFlow 1.x uyumluluğuna dayanıyor. Bu nedenle makaledeki HR skorlarını doğrulanmış ve sızıntısız OOS performans olarak doğrudan kabul etmeyeceğiz.
- Negatif örnekler, her pump zamanında borsada işlem gören diğer aday coinlerden kuruluyor; dolayısıyla HR@K, coin sıralama başarısıdır. Bu metrik tek başına 24h +20% event precision/recall veya işlem getirisi değildir.

Karar: PUMP15 için yüksek öncelikli araştırma adayı. İlk aşama yalnızca küçük 75 KB event log + 13,77 MB targetcoin kod/özellik metadata'sını incelemek; train/test arşivlerinin Google Drive boyutu ve erişimi henüz doğrulanmadı. Ham Telegram arşivleri (~884,5 MB) ve tam repo (~1,036 GB) indirilmeyecek. Eğer train/test arşivleri makul boyutta ve lisansı uygunsa, normalizasyon yalnızca train üzerinde fit edilerek kronolojik purge/walk-forward yeniden kurulum yapılacak. PUMP14 dördüncü örneklem kuralı değiştirilmedi.


### 10.12. Hu 2023 tam olay günlüğü üzerinde tarihsel hedef-coin frekans baseline'ı (2026-12-05)

Yalnızca 75.476 byte PD_logs_cleaned.txt uzaktan okundu; büyük Telegram ham mesaj arşivleri ve Binance 1m veri arşivleri indirilmedi.

- Dosyada 1.335 satır; Binance satırları 1.003; 96 Binance kanal; 144 farklı hedef coin; zaman aralığı 2019-01-01–2022-01-18 UTC.
- Her kanalda yalnızca daha önceki Binance pump hedeflerinin frekansına göre coin sıralayan basit walk-forward baseline hesaplandı. Aynı kanal+timestamp içindeki satırlar tek karar anı sayıldı; her kanalın geçmişi olmayan ilk kararı değerlendirme dışı. Değerlendirilen karar sayısı n=907.
- Sonuçlar: HR@1 21/907=2,32%; HR@3 57/907=6,28%; HR@5 79/907=8,71%; HR@10 119/907=13,12%; HR@20 168/907=18,52%.
- Bu baseline, hedef coin'in yalnızca geçmiş kanal sıklığıyla tahmin edilmesinin zayıf olduğunu gösteriyor. Hu SNN'nin README'de raporlanan HR@K sonuçları daha yüksek olsa da farklı aday evreni/örnekleme ve model kullanıldığı için doğrudan karşılaştırma yapılmaz.
- Bu testte hiçbir piyasa özelliği veya ML modeli eğitilmedi; sonuç, PUMP15'in basit karşılaştırma çizgisidir.

Karar: PUMP15 için gerçek bir baseline elde edildi. Sonraki adım, Hu'nun hazır train/test arşivleri makul boyutta ve kullanılabilir ise modelin zaman sızıntısı giderilmiş şekilde yeniden değerlendirilmesi; aksi durumda 1.003 Binance olay satırı için yalnızca 30 dk öncesinde biten, 1–72h fiyat/hacim özelliklerinden küçük bir bağımsız model kurulması. Negatif aday coinler ve veri kapsamı belirlenmeden büyük klines indirmesi yok. PUMP14 ön kayıtlı 2025 örneklemi değişmedi.


### 10.10. Beşinci örneklem — hızlanma ölçüsünün bağımsız doğrulaması (2026-12-05)

- Run 47544890668 / Artifact 15943002360: 32/32 arşiv HTTP 200; toplam 45.678.301 byte (45,678 MB); indirme ve SHA-256 doğrulaması başarılı.
- Dört eşleşmenin tamamı geçerli. Dakika onset: FUS 2025-10-02 10:57 (etiket 11:00; 3 dk), LPT 2026-04-10 14:04 (etiket 15:00; 56 dk), PORTAL 2026-06-20 01:33 (etiket 02:00; 27 dk), ZEREBRO 2026-06-28 03:57 (etiket 04:00; 3 dk).
- Ön kayıtlı primary özellik (3h rush_quote_share - 12h rush_quote_share) 60 dk karar ufkunda 3/4 eşleşmede pozitif event-control farkı ve medyan +3,47 yüzde puan; 30 dk 3/4 ve +2,80 puan; 15 dk 3/4 ve +2,18 puan. Beşinci örneklem kriteri (>=3/4 ve medyan >0) karşılandı.
- 18 geçerli çiftin toplamında bu özellik 60 dk ufkunda 14/18, 30 dk 13/18, 15 dk 12/18 pozitif fark verdi. 60 dk işaret testi p=0,0154; bu sonuç çoklu tarama sonrası ve dört coinle sınırlı olduğundan doğrulayıcı kanıt sayılmayacak.
- Mutlak aday eşik >=0,03 (3 yüzde puan) 60 dk ufkunda 7/18 olay ve 2/18 kontrol; 30 dk 7/18 ve 3/18. Bu eşik post-hoc; gerçek popülasyonda precision/false-alert oranı değildir.
- Karar: burstiness hızlanma özelliği tekrarlanabilir bir keşif adayıdır; henüz üretim sinyali değildir. Bir sonraki test, farklı sembollerde ve 24h ileri +20% hedefinde, aynı feature tanımını ve zaman sızıntısız pencereyi sabit tutarak doğrulamalı.

### 10.11. Altıncı örneklem — yeni semboller / 24h ileri hedef ön kaydı (2026-12-05)

Amaç: dört coinlik onset örnekleminin dışına çıkıp, PUMP-08'in daha önce sabitlenmiş PUMP-02 24h +20% event/control manifestinden dört yeni sembolle aynı burstiness feature'ını test etmek. PUMP-08 P95 sonucu tekrarlanmayacak; burada yeni mikro yapı özelliği sınanacak.

Seçilen yeni semboller ve PUMP-08 manifestindeki 2025 olay/kontrol çiftleri:
| Coin | Event anchor UTC | Matched control UTC |
|---|---|---|
| ZKJUSDT | 2025-11-02 12:00 | 2025-11-25 11:00 |
| ALICEUSDT | 2025-11-08 15:00 | 2025-12-03 14:00 |
| GPSUSDT | 2025-09-06 06:00 | 2025-09-22 06:00 |
| HIVEUSDT | 2025-07-03 00:00 | 2025-08-10 23:00 |

Önceden sabitlenen test:
- Hedef: anchor kapanışından sonraki 24h içinde high >= +20%.
- Event için ilk dakika crossing'in anchor'dan sonra 24h içinde bulunması; anchor'dan önceki 60m'de aynı referans eşiğin geçilmemesi zorunlu.
- Control için anchor'dan önceki 60m ile sonraki 24h boyunca aynı eşik geçilmemeli.
- Primary feature: trailing 3h rush_quote_share - trailing 12h rush_quote_share; primary decision anchor anı (0m), secondary decision 60m önce.
- Pencereler karar anından önce biter; future data feature'a girmez.
- 4 yeni sembol; 32 günlük arşiv; HEAD 200 ve <=50 MB kapısı.
- PUMP-08 manifestteki bu event/control anchorları önceki PUMP14 dört sembollük onset örnekleminde kullanılmadı. Seçim mikro yapı feature değerlerine bakılarak yapılmadı.


### 10.13. PUMP14 altıncı örneklem iş akışı düzeltmesi — 2026-12-05

- Altıncı örneklem ön kaydı korunmuştur: ZKJUSDT (2025-11-02 12:00 / 2025-11-25 11:00), ALICEUSDT (2025-11-08 15:00 / 2025-12-03 14:00), GPSUSDT (2025-09-06 06:00 / 2025-09-22 06:00), HIVEUSDT (2025-07-03 00:00 / 2025-08-10 23:00).
- Denetimde mevcut `.github/workflows/pump14-event-control.yml` dosyasının eski 2025 FUS/LPT/PORTAL/ZEREBRO çiftlerini kullandığı ve mevcut `research/pump14_event_control_analyze.py` dosyasının eski 48h olay/onset kuralını çalıştırdığı görüldü. Bu workflow altıncı örneklem için kullanılmayacak.
- Ayrı workflow eklendi: `.github/workflows/pump14-forward24h-new-symbols.yml`. HEAD-only arşiv denetimi, tüm 32 günlük arşivin HTTP 200 + Content-Length şartı, toplam <=50.000.000 byte indirme kapısı, indirilen ZIP boyut eşleşmesi ve SHA-256 üretimi içerir.
- `research/pump14_forward24h_analyze.py` yeni ön kayda göre güncellendi: son anchor öncesi close referansı; sonraki 24 saatte ilk 1m high >= +20%; anchor öncesi 60m'de eşik geçişi olmaması; kontrol için aynı 60m+24h penceresinde eşik geçişi olmaması; primary karar anchor, secondary anchor-60m; primary özellik trailing 3h rush_quote_share eksi trailing 12h rush_quote_share.
- Rush cluster tanımı aynı milisaniye + aynı agresör yönünde en az iki aggTrade satırı proxy'sidir; orijinal emir kimliği değildir.
- Yeni workflow ve analiz betiği commit edildi. Ancak bu oturumdaki GitHub bağlantısı workflow_dispatch çağrısı sunmadığından koşu başlatılamadı. **Henüz HEAD boyutu, indirme, checksum, pair-validity veya sinyal sonucu yok.** Kodun commit edilmesi testin çalıştığı anlamına gelmez.
- Sonraki adım: GitHub Actions sayfasından `PUMP14 new-symbol forward-24h validation` workflow'unu manuel başlatmak; koşu tamamlanınca audit artifact ve analiz çıktısını okumak. 50 MB kapısı aşılırsa indirme yapılmayacak; 3'ten az geçerli eşleşme kalırsa sonuç INCONCLUSIVE. Özellik/eşik bu örneklem görüldükten sonra değiştirilmeyecek.
- PUMP12 frozen shadow, PUMP13 ve MEAFLOW72 değiştirilmedi.

- Çalıştırma engeli giderildi: GitHub `workflow_dispatch` workflow dosyasını varsayılan `main` dalında aradığı için yalnızca araştırma dalındaki workflow API'de görünmüyordu. Aynı, yalnızca PUMP14 testini çalıştıran manuel launcher `.github/workflows/pump14-forward24h-new-symbols.yml` olarak `main` dalına eklendi (commit `4d166de8106e10a29f15448f1a6001147eba3b4b`). Bu commit yalnızca workflow dosyasıdır; MEAFLOW72 veya PUMP12/PUMP13 strateji/kod dosyalarına dokunulmadı. Workflow API'de active olarak doğrulandı (workflow ID 442224658). Bu oturumdaki GitHub araçlarında workflow-dispatch yazma çağrısı bulunmadığından run henüz başlatılamadı.


### 10.14. Altıncı örneklem ilk çalıştırması: workflow/analyzer uyuşmazlığı (2026-12-05)

- Run 47545576307 başarıyla tamamlandı; 32/32 arşiv HTTP 200, HEAD toplamı 33.371.559 byte (33,372 MB), indirme ve dosya boyutu eşleşmeleri başarılı; artifact 15943268231 (35.589.473 byte).
- Ancak log denetiminde kritik uygulama uyuşmazlığı bulundu: GitHub Actions, `main` dalındaki eski workflow gövdesini çalıştırmış; bu gövde araştırma dalındaki yeni `research/pump14_forward24h_analyze.py` betiğini çağırmamış, onun yerine workflow içine gömülü eski analiz kodunu yürütmüş. Bu nedenle çıkan 2/4 geçerli çift ve feature değerleri, ön kayıtlı analiz betiğinin sonucu olarak kabul edilmeyecek.
- İlk çalıştırmanın gömülü kodundaki ara çıktı: ZKJUSDT ve ALICEUSDT geçerli; GPSUSDT ve HIVEUSDT event tarafında 24h +20% hedefini sağlayamadığı için geçersiz. Eşleşme sayısı 2/4 olduğundan zaten INCONCLUSIVE olurdu; fakat workflow/analyzer uyuşmazlığı sebebiyle bu yalnızca teşhis çıktısıdır, geçerli deney sonucu değildir.
- Düzeltme: `main` dalındaki yalnızca workflow launcher dosyası, araştırma dalındaki ön kayıtlı workflow ile eşitlendi; böylece yeniden çalıştırma, checkout edilen araştırma dalındaki `pump14_forward24h_analyze.py` dosyasını `--pairs / --archives / --output` argümanlarıyla çağıracak. Main commit: `f886e639157985dab5c6593ea0437332d53184db`.
- Örneklem, feature, karar zamanı, hedef ve 50 MB kapısı değiştirilmedi. Eski run'ın ham arşivleri aynı tarihler için tekrar kullanılabilir; yeniden çalıştırmada tekrar indirme maliyeti/alanı oluşabilir. Sonraki run tamamlanmadan altıncı örneklem sonucu ilan edilmeyecek.
- MEAFLOW72, PUMP12 ve PUMP13 stratejilerine dokunulmadı.


### 10.15. Altıncı örneklem workflow otomasyonu düzeltmesi ve yeniden çalıştırma (2026-12-05)

- Düzeltilmiş workflow'un ilk tetiklenmesi Run 47552088440 ile gerçekleşti; doğru araştırma dalı checkout edildi ve ön kayıtlı analyzer çağrısı workflow içinde mevcut.
- Ancak audit adımı 0 satır okudu: manifest üretiminde CSV satır sonu ve shell/awk kaçışları çift kaçırıldığı için manifest tek satır kaldı; bu nedenle indirme ve analiz adımları güvenlik kapısı gereği atlandı. Bu koşudan hiçbir veri/sonuç çıkarılmadı.
- Hata düzeltildi: manifest CSV writer ve audit shell/awk satır sonu kaçışları tek ters eğik çizgiye indirildi. Main workflow commit: dc8fe93a5c35e81fa88c0b99add056dadaa55fdb. Workflow değişikliği push olayıyla Run 47552145450 (run #2) tetiklendi.
- Run #2'de kurulum ve 32 arşivlik HEAD audit adımı tamamlandı; indirme/checksum adımı şu anda çalışıyor. Analiz sonucu henüz yok. Run tamamlanınca audit toplamı, 32/32 HTTP durumu, arşiv checksum doğrulaması ve frozen analyzer çıktısı ayrı ayrı kontrol edilecek.
- Bu düzeltme yalnızca workflow otomasyonundadır; event/control eşleşmeleri, feature, zaman pencereleri ve hedef kuralları değiştirilmedi. İlk hatalı run ve ara artifact sonuç olarak kullanılmayacak.

### 10.16. Altıncı örneklem — düzeltilmiş kodla geçerli çalışma sonucu (2026-12-05)

Run 47552145450 / Artifact 15946546006; analyzer commit c55da85808b0eb79c69a7fd65b33aeddb9b1e99.

- 32/32 günlük Binance USD-M aggTrades arşivi HTTP 200; HEAD toplamı 33.371.559 byte (33,372 MB), 50 MB sınırının altında.
- 32 arşivin tamamı indirildi; her dosyanın gerçek boyutu HEAD Content-Length ile eşleşti; SHA-256 manifesti üretildi. Artifact 33.379.833 byte.
- Dondurulmuş analyzer gerçekten çalıştı; 45.975 dakikalık sembol satırı üretildi.
- Eşleşme geçerliliği: ZKJUSDT ve ALICEUSDT geçerli; GPSUSDT ve HIVEUSDT event tarafında anchor sonrası 24h içinde +20% high geçişi olmadığı için geçersiz. 2/4 geçerli çift kaldı; önceden belirlenmiş >=3 geçerli çift şartı sağlanmadı. Örneklem kararı: INCONCLUSIVE.
- İki geçerli çiftte primary (3h rush_quote_share - 12h rush_quote_share) event-control farkı ZKJ +22,2766 yüzde puan, ALICE +1,0255 yüzde puan; 2/2 pozitif, medyan +11,6510 yüzde puan. Secondary 60m öncesi 1/2 pozitif; medyan +8,8850 yüzde puan.
- Bu küçük ve geçerlilik eşiğini karşılamayan örneklemde 2/2 pozitif sonucu sinyal kanıtı değildir; precision/recall/false-alert oranı olarak yorumlanamaz. Eşik seçimi veya feature tuning yapılmadı.

### 10.17. Yedinci örneklem — yeni semboller, PUMP-08 önceden seçilmiş eşleşmeler (ön kayıt, 2026-12-05)

Altıncı örneklemdeki dört sembolden bağımsız yeni semboller seçildi. Kaynak PUMP-08 PUMP08_SAMPLE_MANIFEST.json; bu manifestte örneklem sembol/event/control seçimi feature değerlerine bakılmadan yapılmıştır. PUMP14 feature değerleri bu yeni seçimde kullanılmadı.

| Coin | Event anchor UTC | Matched control UTC |
|---|---|---|
| PIPPINUSDT | 2025-07-18 06:00 | 2025-08-01 22:00 |
| 1000PEPEUSDT | 2025-04-23 00:00 | 2025-04-30 13:00 |
| PIXELUSDT | 2025-09-11 07:00 | 2025-09-29 01:00 |
| STXUSDT | 2025-05-07 21:00 | 2025-05-21 04:00 |

Kurallar altıncı örneklemle aynıdır: last close strictly before anchor referansı; anchor sonrası 24h içinde ilk 1m high >= +20%; event için anchor öncesi 60m'de crossing yok; control için anchor öncesi 60m ve anchor sonrası 24h boyunca crossing yok; primary karar anchor, secondary anchor-60m; feature trailing 3h rush_quote_share - trailing 12h rush_quote_share. En az 3 geçerli eşleşme gereklidir. Feature/eşik değiştirilmeyecek. 32 arşiv HEAD audit toplamı <=50 MB ve tamamı HTTP 200 ise indirilecek; aksi halde veri indirmeden durulacak.

### 10.18. Yedinci örneklem veri boyutu kapısı ve batch düzeltmesi (2026-12-05)

- Dört yeni sembollü ilk audit: 32/32 HTTP 200, toplam 132.798.812 byte (132,799 MB). 50 MB indirme sınırı aşıldığı için hiçbir arşiv indirilmedi; analyzer çalışmadı. Bu bir sinyal sonucu değildir.
- Aynı ön kayıtlı eşleşmeler korunarak örneklem iki coinlik batch'lere ayrıldı. İlk batch PIXELUSDT + STXUSDT; event/control pencerelerini kapsayan gerekli günlük arşivler için offset -1,0,1 kullanılıyor. Pencereler 12h lookback + 24h forward olduğundan +2 günü gerekmiyor.
- Run 47553351880 ilk batch için başladı. Audit tamamlandı; indirme ve checksum adımı çalışıyor. Sonuç henüz yok. PIPPINUSDT + 1000PEPEUSDT ikinci batch olarak sonraki çalıştırmada değerlendirilecek.
- Özellik, eşleşme zamanları, +20% hedefi ve geçerlilik koşulları değiştirilmedi. İki batch çıktısı birleştirilmeden yedinci örneklem hakkında karar verilmeyecek.

### 10.19. Yedinci örneklem batch 1 sonucu ve batch 2 başlatma (2026-12-05)

Run 47553351880 / Artifact 15946483312. PIXELUSDT + STXUSDT batch:
- 12/12 günlük arşiv HTTP 200; 16.043.251 byte (16,043 MB). Dosya boyutları Content-Length ile doğrulandı; SHA256SUMS üretildi.
- Analyzer sonucu: 2 aday eşleşmeden 1 geçerli. PIXEL event +20% hedefini 26 dakikada gördü; control geçerli. STX event anchor sonrası 24h içinde hedefi görmedi ve eşleşme geçersiz.
- PIXEL primary karar anında 3h-minus-12h rush quote share farkı +0,015455 (yaklaşık +1,55 yüzde puan); event-control değerleri 0,035846 ve 0,020392. Secondary 60m öncesi fark -0,045005 (yaklaşık -4,50 yüzde puan).
- Bu batch tek geçerli eşleşme verdi; yedinci örneklem kararı için tek başına yeterli değil. PIPPINUSDT + 1000PEPEUSDT ikinci batch başlatılıyor. İki batch birleştirilmeden karar verilmeyecek.

### 10.20. Yedinci örneklem batch 2 boyut kontrolü ve ayrıştırma (2026-12-05)

- PIPPINUSDT + 1000PEPEUSDT birlikte audit edildi: 12/12 HTTP 200 fakat toplam 86.869.609 byte (86,870 MB); 50 MB sınırı nedeniyle indirme yapılmadı ve analyzer çalışmadı.
- İkinci batch tek sembole ayrıldı: PIPPINUSDT. 1000PEPEUSDT ayrı audit/çalıştırma olarak kalacak. Önceden belirlenen event/control zamanları ve analyzer sabit.

### 10.21. Yedinci örneklem PIPPIN tekli batch sonucu ve 1000PEPE audit (2026-12-05)

Run 47553593044 / Artifact 15946777414:
- 6/6 arşiv HTTP 200; toplam 5.786.376 byte (5,786 MB); indirme, dosya boyutu doğrulaması ve SHA-256 başarılı.
- PIPPINUSDT event anchor sonrası 24h içinde +20% hedefini görmedi; kontrol geçerli olsa da event geçersiz. 1 aday eşleşmeden 0 geçerli; sinyal özelliği karşılaştırılamadı.
- Şimdi 1000PEPEUSDT tek sembol olarak audit edilecek. Önceden kayıtlı event/control tarihleri ve analiz tanımı korunuyor.

### 10.22. Yedinci örneklem son veri kapısı ve sekizinci örneklem ön kaydı (2026-12-05)

- 1000PEPEUSDT tek sembol audit: 6/6 günlük arşiv HTTP 200, fakat 81.083.233 byte (81,083 MB); 50 MB sınırı nedeniyle indirme yapılmadı. Analyzer çalışmadı. Bu veri erişim sınırıdır, sinyal sonucu değildir.
- Yedinci örneklemde şimdiye kadar yalnız PIXEL eşleşmesi geçerli kaldı; STX ve PIPPIN event hedefi 24h içinde gerçekleşmedi. Bir geçerli eşleşme, önceden belirlenen >=3 şartını karşılamıyor; örneklem henüz INCONCLUSIVE.
- Yeni, bağımsız sekizinci örneklem önceden kaydedildi; seçim PUMP-08 manifestindeki feature-blind event/control seçimlerinden, önceki test coinleri dışarıda bırakılarak yapıldı: MITOUSDT (event 2025-12-26 16:00 UTC; control 2025-12-16 20:00 UTC), ZORAUSDT (event 2025-11-20 04:00 UTC; control 2025-12-17 10:00 UTC).
- Aynı PUMP14 frozen analyzer, +20% / 24h label, 60m pre-event exclusion, anchor ve -60m kararları, 3h-minus-12h rush_quote_share feature ve >=3 valid-pair kararı korunacak. Önce HEAD audit ve 50 MB kapısı; feature değerlerine göre seçim/tuning yok.

### 10.23. Sekizinci örneklem sonucu ve dokuzuncu örneklem ön kaydı (2026-12-05)

Run 47553742463 / Artifact 15947140628:
- 12/12 arşiv HTTP 200; 16.807.107 byte (16,807 MB). İndirme, Content-Length eşleşmesi ve SHA-256 tamamlandı.
- MITOUSDT geçerli: event +20% hedefi 37 dakikada gerçekleşti; control geçerli. ZORAUSDT event tarafında 24h hedefi görmedi; çift geçersiz. 2 aday çiftten 1 geçerli.
- MITO primary anchor farkı -0,044308 (yaklaşık -4,43 yüzde puan; event 0,018262, control 0,062570). Secondary 60m farkı +0,018848 (+1,88 yüzde puan). Dolayısıyla bu bağımsız örneklem anchor'da ana özelliği desteklemedi; tek eşleşme nedeniyle sonuç istatistiksel olarak yetersiz.
- Yedinci örneklemde PIXEL tek geçerli eşleşme verdi (+1,55 yüzde puan); STX ve PIPPIN geçersiz, 1000PEPE 81,083 MB olduğu için 50 MB kapısında indirilmedi. Yedinci örneklem >=3 geçerli çift koşuluna ulaşmadı.
- Altıncı örneklem 2/4 valid; sekizinci örneklem 1/2 valid. Bu yeni örneklemlerdeki anchor işaretleri birbiriyle tutarlı değil. Feature şu an üretim sinyali değil; daha fazla bağımsız çift gerekiyor.

### 10.24. Dokuzuncu örneklem — yeni tarihli eşleşmeler (ön kayıt, 2026-12-05)

PUMP-08 manifestinde daha önce kullanılmamış 2026 tarihli MITO ve ZORA olayları seçildi; seçim feature değerlerinden bağımsızdır:
| Coin | Event anchor UTC | Matched control UTC |
|---|---|---|
| MITOUSDT | 2026-07-21 19:00 | 2026-09-01 18:00 |
| ZORAUSDT | 2026-05-31 19:00 | 2026-05-06 04:00 |

Aynı PUMP14 frozen analyzer, +20% / 24h label, 60m exclusions, anchor ve -60m kararları, 3h-minus-12h rush_quote_share feature ve >=3 valid-pair kararı korunur. Önce 50 MB HEAD audit yapılır; feature/eşik tuning yok.

### 10.25. Dokuzuncu örneklem sonucu ve onuncu örneklem ön kaydı (2026-12-05)

Run 47553858593 / Artifact 15946524132:
- 12/12 arşiv HTTP 200; 6.676.532 byte (6,677 MB); download, Content-Length ve SHA-256 doğrulaması başarılı.
- MITOUSDT 2026 ve ZORAUSDT 2026 event anchor'larının ikisi de anchor sonrası 24h içinde +20% high hedefine ulaşmadı; iki kontrol geçerli. 0/2 geçerli eşleşme; feature karşılaştırması yapılamadı.
- Bu, PUMP-08'in etiketli event zamanları ile bu doğrulamada kullanılan Binance USD-M 1m high / last-close +20% tanımının uyuşmadığına dair bir uyarıdır. Etiket farkı veya veri tutarsızlığı araştırılmalı; bu iki gözlem sinyal negatifliği olarak sayılmamalı.
- Onuncu örneklem, manifestte daha önce kullanılmamış iki 2025 eşleşmesi: CYBERUSDT (event 2025-10-12 20:00; control 2025-10-01 07:00 UTC), WLDUSDT (event 2025-07-11 00:00; control 2025-08-29 14:00 UTC). Aynı frozen analyzer ve 50 MB kapısı uygulanacak.
### 10.26. Kritik olay-zamanı hizalama hatası bulundu; önceki yeni örneklem sonuçları geçersiz kılındı (2026-12-05)

- Kod incelemesinde PUMP-08 manifestindeki `event_utc` / `control_utc` alanlarının saatlik panel mum kapanış etiketleri olduğu, gerçek pump başlangıç zamanı olmadığı doğrulandı. `PUMP14_CORRECTED_EVENT_CONTROL_RESULTS_2026-12-05.md` içinde aynı veri ailesi için daha önce düzeltilmiş kural zaten belgelenmişti.
- Önceki `pump14_forward24h_analyze.py` yanlış biçimde label timestamp'i onset kabul edip referans kapanışı hemen öncesinden alıyor ve yalnız sonraki 24 saatte eşik arıyordu. Doğru yaklaşım: referans kapanışı label_time-24h civarından al; ilk +20% 1m-high crossing'i [label_time-24h,label_time] içinde bul; onset'in label kapanışından önceki son 60 dakikada olmasını şart koş; kontrolün [control_label-24h, control_label+48h) aralığında aynı eşiği aşmamasını şart koş; kontrol karar zamanını event label-to-onset offset'i kadar geriye hizala.- Bu nedenle 10.14–10.25 aralığındaki yeni forward-24h örneklem sonuçları (valid-pair sayıları ve feature farkları) **geçersiz / kullanılmamalı**. Bunlar hatalı etiket hizalamasının teşhis çıktılarıdır; pump sinyali lehine/aleyhine kanıt değildir. Ham arşivler silinmedi.
- Analyzer 5e1764e9b8bfa192382d9d705d6163f96b6600d9 commit'inde düzeltilmiştir. Workflow archive offsetleri (-2,-1,0,1,2) olarak genişletilmiştir; çünkü gerçek onset'in 24h label penceresi, onset öncesi 12h feature ve kontrol sonrası 48h negatiflik kontrolü daha geniş günlük kapsam gerektirir.
- Yeniden çalıştırma Run 47554162299 ile başlamıştır; önce 50 MB HEAD kapısı, ardından checksum ve düzeltilmiş analyzer çalışacaktır. Bu koşu tamamlanmadan yeni sonuç ilan edilmeyecek.
- Bu düzeltme hedefi veya feature'ı değiştirmez; yalnızca label/onset zaman hizalamasını PUMP14'ün önceden düzeltilmiş tanımıyla tutarlı hale getirir.
### 10.27. PUMP-02 gerçek event label semantiği doğrulandı; analiz ikinci kez düzeltildi (2026-12-05)

- `research/pump14_pump02_event_hour_analyze.py` kaynağı doğrudan incelendi. Doğru etiket: `event_time_utc` saatlik mumun OPEN zamanı; referans, 24 saat önce açılan saatlik mumun kapanışı (anchor-23h); önceki saat [anchor-1h,anchor) içinde eşik geçişi olmamalı; olay saati [anchor,anchor+1h) içinde ilk 1m high >=1.20*reference aranmalı.
- Kontrol aynı referans ve eşik kuralıyla önceki saat + mevcut saat boyunca crossing olmamasını gerektirir. Kontrol karar zamanı, olayın saatlik açılışından gerçek dakika onset'ine kadar olan offset kadar ileri kaydırılır (control_time + offset).
- 10.26'daki "hourly label close / previous 60m onset" düzeltmesi de PUMP-02 için doğru değildir; Run 47554162299 ve önceki 10.14–10.25 yeni sample analizleri geçersizdir. Hiçbiri sinyal kanıtı olarak kullanılmayacak.
- Analyzer şimdi PUMP-02 kaynağıyla birebir aynı label semantics'i kullanacak şekilde 89db3645f9d4104295c0cff95ff5dbc002ea1688 commit'inde güncellendi. Gerekli günlük veri penceresi (-1,0,1) offsetleridir; workflow yeniden buna ayarlandı.
- Yeniden test mevcut CYBER/WLD eşleşmelerinde aynı event/control timestamp'leri ve aynı feature ile çalıştırılacak. Sadece zaman etiketinin doğru yorumlanması düzeltildi; eşik/feature/örneklem seçimi değiştirilmedi.

### 10.28. PUMP-02 etiket semantiğiyle doğru hizalanmış örneklem sonucu ve 2026 OOS ön kaydı (2026-12-05)

Run 47554361571 / Artifact 15947545423:
- 12/12 arşiv HTTP 200; toplam 16.313.070 byte (16,313 MB). 12 ZIP indirildi, Content-Length eşleşti, SHA-256 üretildi.
- PUMP-02'nin saatlik OPEN timestamp kuralı uygulandı. CYBERUSDT: event label 2025-10-12 20:00 UTC; gerçek dakika onset 20:33 (33 dk offset); kontrol anchor 2025-10-01 07:33; event/control geçerli.
- WLDUSDT: event label 2025-07-11 00:00 UTC; gerçek dakika onset 00:56 (56 dk offset); kontrol anchor 2025-08-29 14:56; event/control geçerli.
- 2/2 eşleşme geçerli. Primary onset anında 3h-minus-12h rush_quote_share event-control farkları: CYBER +0,044751 (+4,48 yüzde puan), WLD +0,077278 (+7,73 yüzde puan); 2/2 pozitif, medyan +0,061015 (+6,10 yüzde puan).
- 60 dakika önce farklar: CYBER +0,023149 (+2,31 yüzde puan), WLD +0,123961 (+12,40 yüzde puan); 2/2 pozitif, medyan +0,073555 (+7,36 yüzde puan).
- Bu iki eşleşme PUMP14 hipotezini destekleyen keşif bulgusudur; n=2 olduğundan precision/recall veya üretim sinyali kanıtı değildir. Eşik ayarlanmadı. Daha büyük bağımsız kronolojik OOS örneklemi gerekir.
- 10.14–10.27'de PUMP08 örneklemi üzerinde hatalı zaman yorumu kullanan tüm ara forward analiz sonuçları geçersizdir; yalnız Run 47554361571, PUMP-02 koduyla aynı saatlik OPEN semantiğini kullandığı için geçerli sayılır.

### 10.29. On birinci örneklem — 2026 kronolojik OOS yeni olaylar (ön kayıt, 2026-12-05)

PUMP-08 manifestinin 2026 event/control çiftlerinden daha önce PUMP14'te test edilmemiş olay tarihleri seçildi; feature değerlerine bakılmadı:
| Coin | Event label UTC | Control label UTC |
|---|---|---|
| ZKJUSDT | 2026-02-13 06:00 | 2026-03-17 15:00 |
| HIVEUSDT | 2026-05-31 05:00 | 2026-04-19 00:00 |
| GPSUSDT | 2026-06-15 07:00 | 2026-05-15 18:00 |
| ALICEUSDT | 2026-07-06 02:00 | 2026-09-12 16:00 |

Aynı PUMP-02 hourly-open label doğrulaması, aynı 3h-minus-12h rush_quote_share feature, aynı onset-aligned control anchor ve aynı 0/60 dakika kararları kullanılacak. Dört eşleşme iki batch halinde çalıştırılabilir; batch sonuçları birleştirilmeden örneklem kararı verilmeyecek. 50 MB HEAD gate korunur.

### 10.30. On birinci örneklem 2026 OOS sonucu ve on ikinci örneklem ön kaydı (2026-12-05)

Run 47554473000 / Artifact 15946842853:
- 24/24 günlük arşiv HTTP 200; toplam 27.800.523 byte (27,801 MB). İndirme, Content-Length ve SHA-256 doğrulamaları başarılı.
- Dört eşleşmenin tamamı PUMP-02 hourly-open tanımına göre geçerli: ZKJ onset +33 dk; HIVE +14 dk; GPS +50 dk; ALICE +6 dk.
- Primary onset anında event-control feature farkları: ZKJ -1,05 pp; HIVE -2,08 pp; GPS -3,97 pp; ALICE +6,69 pp. Pozitif 1/4; medyan -1,57 pp.
- 60 dakika önce farklar: ZKJ -21,11 pp; HIVE -8,86 pp; GPS -4,00 pp; ALICE +3,28 pp. Pozitif 1/4; medyan -6,43 pp.
- Bu 2026 kronolojik OOS örneklemi 2025 CYBER/WLD keşif bulgusunu doğrulamadı. Birleştirilmiş altı doğru hizalanmış eşleşmede anchor'da 3/6 pozitif (medyan +1,71 pp), 60m önce 3/6 pozitif (medyan -0,84 pp). Küçük n nedeniyle istatistiksel/üretim iddiası yok; şu anki rush_quote_share acceleration özelliği güvenilir erken sinyal olarak doğrulanmadı.
- On ikinci örneklem, PUMP-08 manifestindeki yeni 2026 event/control çiftlerinden FUSUSDT (2026-04-07 00:00 / 2026-05-23 08:00 UTC) ve ZEREBROUSDT (2026-07-19 12:00 / 2026-09-04 12:00 UTC) olarak önceden seçildi. Aynı label, feature ve kontrol hizalaması kullanılacak; seçim feature-blind.

### 10.31. On ikinci örneklem sonucu ve on üçüncü örneklem ön kaydı (2026-12-05)

Run 47554596507 / Artifact 15947545860:
- 12/12 arşiv HTTP 200; 10.747.098 byte (10,747 MB). İndirme, Content-Length ve SHA-256 doğrulamaları başarılı.
- FUS ve ZEREBRO 2026 olay/kontrol eşleşmeleri PUMP-02 hourly-open tanımına göre 2/2 geçerli; onset offsetleri sırasıyla +39 ve +37 dakika.
- Primary onset farkları: FUS -2,16 pp; ZEREBRO -0,82 pp. Pozitif 0/2; medyan -1,49 pp.
- 60 dakika önce farklar: FUS -9,40 pp; ZEREBRO -0,18 pp. Pozitif 0/2; medyan -4,79 pp.
- Doğru hizalanmış 2026 OOS eşleşmeleri şu ana kadar 6/6 geçerli: ZKJ/HIVE/GPS/ALICE/FUS/ZEREBRO; anchor'da yalnız 1/6 pozitif, medyan -1,57 pp. 60m önce yalnız 1/6 pozitif, medyan -6,43 pp. 2025 CYBER/WLD geliştirme örneklemi 2/2 pozitifti; 2026 OOS bu ayrımı doğrulamıyor.
- Toplam 8 doğru hizalanmış eşleşmede anchor 3/8 pozitif, medyan -0,94 pp; 60m önce 3/8 pozitif, medyan -2,09 pp. Bu, rush_quote_share acceleration'ın şu haliyle genellenebilir erken sinyal olmadığı yönünde olumsuz kanıttır. Nihai ret kararı için bir ek ön kayıtlı OOS batch tamamlanacak.
- On üçüncü örneklem için yeni 2026 olayları: LPTUSDT (2026-01-24 10:00 / 2026-03-31 14:00 UTC), STXUSDT (2026-02-03 04:00 / 2026-03-21 23:00 UTC). Aynı tanımlar korunur.

### 10.32. On üçüncü örneklem sonucu ve on dördüncü örneklem çoklu-akış ön kaydı (2026-12-05)

Run 47554687514 / Artifact 15946679533:
- 12/12 arşiv HTTP 200; 14.759.190 byte (14,759 MB); indirme, Content-Length ve SHA-256 doğrulamaları başarılı.
- LPT ve STX 2026 event/control çiftleri 2/2 geçerli; onset offsetleri +30 ve +12 dakika.
- Primary onset farkları: LPT -13,32 pp; STX -3,77 pp. Pozitif 0/2; medyan -8,55 pp.
- 60 dakika önce farklar: LPT -8,11 pp; STX -1,47 pp. Pozitif 0/2; medyan -4,79 pp.
- 2026 OOS doğru hizalanmış örneklem toplam 8/8 geçerli eşleşmede yalnızca 1/8 pozitif; primary medyan yaklaşık -2,08 pp. 2025 geliştirme 2/2 pozitif olsa da OOS sonucu başarısız. PUMP14'ün rush_quote_share acceleration ana hipotezi üretim sinyali olarak reddedildi; bu, diğer akış özelliklerinin imkânsız olduğu anlamına gelmez.
- Yeni keşif paneli önceden kaydedildi: 3h/12h quote-volume acceleration, 3h/12h trade-count acceleration, 3h ve 12h taker-buy imbalance, 3h ve 12h rush imbalance, 3h/12h return, max-minute quote share ve ana rush_quote_share acceleration. Yalnız eşleştirilmiş farklar raporlanacak; eşik/kurala göre optimizasyon yok. Bu panel keşif amaçlıdır; yeni bağımsız örneklemde seçilen aday daha sonra ayrı OOS'ta doğrulanmalıdır.
- On dördüncü örneklem, manifestte kalan 2026 olayları: PORTALUSDT (2026-05-30 07:00 / 2026-05-21 04:00 UTC), CYBERUSDT (2026-02-18 00:00 / 2026-01-12 00:00 UTC), WLDUSDT (2026-08-22 04:00 / 2026-08-30 23:00 UTC). Aynı PUMP-02 label semantiği, onset-aligned control ve veri maliyet kapısı korunacak.

### 10.33. On dördüncü örneklem veri boyutu kapısı ve batch ayrıştırma (2026-12-05)

- PORTAL/CYBER/WLD üçlü örneklemi 18/18 HTTP 200; toplam 55.083.689 byte (55,084 MB). 50 MB indirme kapısı aşıldığı için veri indirilmedi ve analiz çalışmadı.
- Aynı ön kayıtlı örneklem üç tek-coin batch olarak çalıştırılacak; event/control timestamp'leri ve çoklu-akış tanımları değişmeyecek. Her batch için 50 MB HEAD kapısı ayrı uygulanır.
- İlk batch CYBERUSDT (event 2026-02-18 00:00 UTC; control 2026-01-12 00:00 UTC).

### 10.34. On dört örneklem öncesi 11 çiftlik çoklu-akış keşif paneli (2026-12-05)

Run 47555131077 / Artifact 15946824877; 5 mevcut artifact yeniden işlendi, yeni market verisi indirilmedi:
- 11/11 doğru hizalanmış event/control çifti geçerli; 66 günlük aggTrades ZIP yeniden kullanıldı.
- Ana rush_quote_share acceleration: onset'te 3/11 pozitif, medyan -2,08 pp; 60m önce 3/11 pozitif, medyan -4,00 pp. Bu aday başarısız.
- Diğer keşif özellikleri (eşik optimizasyonu yok): 3h rush imbalance onset'te 9/11 pozitif (medyan +5,60 pp); 12h rush imbalance onset'te 9/11 pozitif (medyan +8,78 pp). 2026 OOS alt kümesinde 12h rush imbalance onset'te 7/9 pozitif (medyan +7,12 pp), fakat 60m önce yalnız 5/9 pozitif (medyan +1,35 pp); 3h rush imbalance 60m önce 3/9 pozitif.
- 12h price return event-control farkı onset'te 11/11 pozitif; 60m önce 9/11 pozitif. Bu, hareketin başlamış/ilerliyor olabileceğini gösterir; tek başına erken uyarı değildir.
- Quote-volume acceleration OOS onset'te 7/9 pozitif, 60m önce 3/9; trade-count acceleration 6/9 ve 3/9. Büyük hacim artışı çoğunlukla onset'e yakın veya sonrasında ortaya çıkıyor.
- Bu panelde en dikkat çekici aday 12h rush imbalance; ancak 60m önceki OOS yönü zayıf ve 3h rush imbalance başarısız. Henüz erken uyarı kuralı yok.
- Yeni ön kayıt: aynı 11 eşleşmede karar lead zamanları 0,15,30,60,180,360,720 dakika olarak genişletilecek; aynı 3h/12h feature tanımları ve matched control hizalaması kullanılacak. Bu yalnızca lead-time keşfidir; yeni eşik veya sinyal kuralı seçilmeyecek. Genişletilmiş lead sonuçları sonrasında yeni bağımsız örneklemde doğrulama gereklidir.

### 10.35. Lead-time keşfi: 6–12 saatlik akış adayları (2026-12-05)

Run 47555312224 / Artifact 15946544910; aynı 11 valid eşleşmenin raw artifactleri yeniden işlendi, yeni veri indirilmedi:
- 2026 OOS alt kümesi n=9, karar lead grid 0/15/30/60/180/360/720 dakika.
- 12 saat önce (720m): 12h rush imbalance event-control farkı 8/9 pozitif, medyan +8,28 pp; 3h buy imbalance 6/9 pozitif, medyan +9,50 pp. 12h price-return farkı 5/9 pozitif, medyan +0,59 pp.
- 6 saat önce (360m): 12h buy imbalance 8/9 pozitif, medyan +4,96 pp; 12h rush imbalance 6/9 pozitif, medyan +6,67 pp.
- 3 saat önce (180m): 12h buy imbalance 7/9 pozitif, medyan +5,85 pp.
- 1 saat önce (60m): 12h rush imbalance 5/9 pozitif, medyan +1,35 pp; 3h rush imbalance 3/9 pozitif. Yani aday akış farkı 6–12h ufukta daha iyi, onset'e yaklaştıkça bozuluyor.
- Keşif adayları (henüz kural değil): (A) 6h lead'de trailing-12h taker-buy imbalance; (B) 12h lead'de trailing-12h rush imbalance; (C) 12h lead'de trailing-3h buy imbalance. Eşik yok, sinyal/precision/recall iddiası yok. Bu adaylar 2026 OOS içinde çoklu özellik/horizon taramasından çıktığı için post-hoc discovery'dir; yalnız önceden seçilmiş sample-14 ve yeni sample-15 bağımsız doğrulaması geçerse ilerletilecek.
- Sample-14'te PORTALUSDT ve WLDUSDT henüz test edilmedi; CYBERUSDT batch'i çalıştı. Bu iki yeni 2026 event/control çifti, aynı panel ve aynı lead grid ile adayları doğrulamak için kullanılacak.

### 10.36. On dördüncü örneklem PORTAL ara sonucu (2026-12-05)

Run 47555448572 / Artifact 15947522671:
- 6/6 arşiv HTTP 200; 26.589.205 byte (26,589 MB); download, Content-Length ve SHA-256 başarılı.
- PORTALUSDT 2026-05-30 07:00 event label ve 2026-05-21 04:00 control label geçerli; gerçek onset +16 dakika.
- Aday 12h rush imbalance farkı 12h lead'de +8,39 pp ile pozitif olsa da 6h lead'de -40,83 pp, 3h lead'de -14,09 pp, 60m lead'de -17,39 pp; 6h/3h/1h karar ufuklarında 12h taker-buy imbalance de negatif. Tek eşleşme nedeniyle kesin karar yok; fakat adayın zaman boyunca istikrarlı olmadığına dair olumsuz ara bulgu.
- Sample-14'ün son WLDUSDT eşleşmesi aynı analizle çalıştırılacak.

### 10.37. Sample-14 holdout ara sonucu ve sample-15 bağımsız 4-sembol ön kaydı (2026-12-05)

Sample-14:
- PORTALUSDT ve WLDUSDT iki yeni 2026 eşleşmesi; her ikisi de PUMP-02 hourly-open kurallarıyla geçerli.
- 12h lead'de trailing-12h rush imbalance event-control farkı PORTAL +8,39 pp, WLD +17,84 pp: 2/2 pozitif.
- 6h lead'de aynı özellik PORTAL -40,83 pp, WLD -7,54 pp: 0/2 pozitif. 3h lead'de de ikisi negatif.
- 6h lead'de trailing-12h taker-buy imbalance PORTAL -9,82 pp, WLD -3,29 pp: 0/2 pozitif. Dolayısıyla 6h buy-imbalance adayı desteklenmedi; 12h rush-imbalance adayı yalnızca 12h ufkunda desteklendi.
- Bu iki eşleşme yeni aday için bağımsız küçük holdout'tur; 2/2 tek başına yeterli değildir.

### 10.38. Sample-15 — yeni coinler, PUMP-02 tüm evreninden deterministik seçim (ön kayıt, 2026-12-05)

Kaynak: PUMP-08 parent artifact `pump02_event_controls.json` (911 sembol, 2024-01..2026-10). Önceki PUMP14 sembolleri tamamen dışarıda bırakıldı. 2026 24h +20% event/control eşleşmeleri, hourly-coverage satır sayısı quartile'larına ayrıldı; her quartile'dan `PUMP14S15|symbol|event_ts` SHA-256 sıralamasıyla bir event ve aynı eşleşmedeki kontrollerden deterministik SHA-256 sıralamasıyla bir kontrol seçildi. Seçim feature değerlerine bakılmadan yapıldı.

| Coin | Event label UTC | Control label UTC | Hourly coverage rows |
|---|---|---|---:|
| NBISUSDT | 2026-07-21 20:00 | 2026-09-23 19:00 | 3.803 |
| SAPIENUSDT | 2026-02-22 08:00 | 2026-01-19 00:00 | 10.495 |
| 1000000MOGUSDT | 2026-01-02 04:00 | 2026-01-25 18:00 | 17.364 |
| MAGICUSDT | 2026-04-03 10:00 | 2026-04-10 18:00 | 24.840 |

Ön kayıtlı doğrulama özellikleri: (A) trailing-12h rush imbalance, karar 12h önce; (B) trailing-12h taker-buy imbalance, karar 6h önce; (C) trailing-3h taker-buy imbalance, karar 12h önce. Lead grid 0/15/30/60/180/360/720m ve aynı matched control hizalaması korunur. Sadece eşleştirilmiş farklar raporlanacak; eşik veya işlem kuralı seçilmeyecek. En az 3 geçerli çift hedeflenir. 50 MB HEAD audit uygulanır.

### 10.39. Sample-15 sonuçları: aday akış farkı kısmen tekrarlandı; sample-16 ön kayıt (2026-12-05)

Run 47555862892 / Artifact 15947237985:
- 24/24 arşiv HTTP 200; 32.477.704 byte (32,478 MB); indirme, Content-Length ve SHA-256 başarılı.
- NBIS, SAPIEN, 1000000MOG, MAGIC: 4/4 event/control çifti geçerli.
- Aday A, trailing-12h rush imbalance, 12h lead: 3/4 pozitif; medyan +1,95 pp.
- Aday B, trailing-12h taker-buy imbalance, 6h lead: 3/4 pozitif; medyan +3,61 pp.
- Sample-14 holdout PORTAL/WLD ile birlikte yeni sembol doğrulamasında A 5/6 pozitif (PORTAL/WLD 2/2; sample-15 3/4); B sample-15 3/4, PORTAL/WLD 6h'de 0/2. A adayı daha iyi görünüyor, ancak n küçük ve eşik yok.
- 15 bağımsız 2026 OOS eşleşmesinde A 13/15 pozitif, medyan +5,27 pp. Bu keşif bulgusu umut verici; ancak alarm precision/recall değildir ve 15 olaydan genellenebilir üretim sistemi iddiası çıkarılamaz.

### 10.40. Sample-16 — tam evrenden yeni 2026 coinler (ön kayıt, 2026-12-05)

Parent label artifact `pump02_event_controls.json` içindeki 2026 24h +20% event/control çiftleri kullanıldı; önceki 20 sembol dışarıda bırakıldı. Saatlik coverage satır sayısı quartile'larından birer sembol seçildi; event ve kontrol seçimleri `PUMP14S16|symbol|event_ts/control_ts` SHA-256 sıralamasıyla deterministik yapıldı; feature değerleri kullanılmadı.

| Coin | Event label UTC | Control label UTC | Coverage rows |
|---|---|---|---:|
| EVAAUSDT | 2026-07-30 19:00 | 2026-09-09 03:00 | 9.446 |
| BLESSUSDT | 2026-03-14 08:00 | 2026-01-10 12:00 | 9.687 |
| TSTUSDT | 2026-05-03 08:00 | 2026-04-06 06:00 | 15.107 |
| RSRUSDT | 2026-08-21 20:00 | 2026-09-10 00:00 | 24.840 |

Ön kayıtlı aday A: trailing-12h rush imbalance, 12h lead; aday B: trailing-12h taker-buy imbalance, 6h lead. Aynı 0/15/30/60/180/360/720m lead grid, PUMP-02 hourly-open event/control label ve matched-control hizalaması kullanılacak. Eşik/işlem kuralı optimize edilmeyecek. 50 MB HEAD kapısı uygulanacak.

### 10.41. Sample-16 boyut kapısı ve tek-coin batch planı (2026-12-05)

- EVAA/BLESS/TST/RSR 4'lü batch: 24/24 arşiv HTTP 200, toplam 98.368.730 byte (98,369 MB); 50 MB sınırı nedeniyle hiçbir arşiv indirilmedi, analyzer çalışmadı.
- Dört eşleşme aynı feature-blind seçim olarak korunacak ve tek-coin batch'lerde audit/analiz edilecek. RSR muhtemelen yüksek veri hacimli olabilir; her sembol kendi 50 MB kapısından geçecek.
- İlk batch EVAAUSDT (2026-07-30 19:00 event; 2026-09-09 03:00 control UTC).

### 10.42. Sample-16 EVAA label doğrulama sonucu (2026-12-05)

Run 47556185037 / Artifact 15947961867:
- 6/6 arşiv HTTP 200; 10.423.255 byte (10,423 MB); download/checksum başarılı.
- EVAA event label 2026-07-30 19:00 UTC için önceki saat içinde aynı +20% eşiği 18:19'da zaten aşılmış. PUMP-02 event-hour analyzer kuralı gereği event geçersiz; kontrol geçerli. 0 geçerli eşleşme, feature karşılaştırması yapılmadı.
- Bu, parent label listesindeki event satırlarının tamamının PUMP14 minute-onset eşleşmesine uygun olmadığını gösterir. Yerine koyma yalnız label/onset geçerliliğiyle yapılacak; feature değerlerine bakılmayacak.
- Sample-16 ikinci batch BLESSUSDT: event 2026-03-14 08:00; control 2026-01-10 12:00 UTC.

### 10.43. Sample-16 BLESS sonucu (2026-12-05)

Run 47556283070 / Artifact 15947484541:
- 6/6 arşiv HTTP 200; 7.964.952 byte (7,965 MB); download/checksum başarılı.
- BLESS event/control 1/1 geçerli; onset +18 dk.
- Aday A (12h rush imbalance, 12h lead) farkı -8,44 pp: negatif.
- Aday B (12h taker-buy imbalance, 6h lead) farkı +4,67 pp: pozitif.
- Tek eşleşme nedeniyle karar yok; A adayı için çelişkili, B adayı için destekleyici ara gözlem. Sample-16 TSTUSDT sırada.

### 10.44. Sample-16 TST veri boyutu ve düşük-hacimli replacement listesi (2026-12-05)

- TSTUSDT tek sembol audit: 6/6 HTTP 200 fakat 77.902.339 byte (77,902 MB); 50 MB kapısı nedeniyle indirme/analiz yapılmadı.
- RSRUSDT de ilk 4'lü auditte 98,369 MB toplamın büyük kısmını oluşturabilecek yüksek hacimli semboldür; ayrı audit yapılmadan indirme yok.
- Sample-16'da BLESS geçerli ve korunuyor. EVAA label invalid; TST/RSR veri sınırını aşıyor. Yerlerine, parent label evreninden önce kullanılmamış ve coverage 5k–12k aralığında olan semboller, coverage bantları ve `PUMP14S16C` SHA-256 seçim sırasıyla feature-blind seçildi: BSBUSDT (2026-07-14 11:00 / 2026-07-04 08:00), BIRBUSDT (2026-07-31 10:00 / 2026-08-31 09:00), BARDUSDT (2026-01-15 18:00 / 2026-01-03 13:00), TACUSDT (2026-08-24 22:00 / 2026-09-23 14:00 UTC). Bunlar tek-coin batch'lerde çalıştırılacak.

### 10.45. Sample-16 BSB sonucu (2026-12-05)

Run 47556507683 / Artifact 15948241745:
- 6/6 arşiv HTTP 200; 41.688.541 byte (41,689 MB); download/checksum başarılı.
- BSB event/control 1/1 geçerli; onset +33 dk.
- Aday A (12h rush imbalance, 12h lead): +1,77 pp, pozitif.
- Aday B (12h taker-buy imbalance, 6h lead): +9,57 pp, pozitif.
- Tek eşleşme nedeniyle karar yok; BLESS ile birlikte sample-16'da aday B şu ana kadar 2/2 pozitif, A 1/2. Sıradaki BIRBUSDT.

### 10.46. Sample-16 BIRB sonucu (2026-12-05)

Run 47556584981 / Artifact 15948525098:
- 6/6 arşiv HTTP 200; 5.054.427 byte (5,054 MB); download/checksum başarılı.
- BIRB event/control 1/1 geçerli; onset +48 dk.
- Aday A (12h rush imbalance, 12h lead): -5,39 pp; negatif.
- Aday B (12h taker-buy imbalance, 6h lead): -4,15 pp; negatif.
- Sample-16 şu ana kadar BLESS/BSB/BIRB: A 1/3 pozitif, B 2/3 pozitif. Aday A'nın sample-15'teki yüksek oranı bu küçük bağımsız batch'te tekrarlanmadı; B adayı biraz daha tutarlı fakat henüz kanıt değil.
- Sıradaki BARDUSDT: event 2026-01-15 18:00; control 2026-01-03 13:00 UTC.

### 10.47. Sample-16 BARD label sonucu (2026-12-05)

Run 47556660444 / Artifact 15947737898:
- 6/6 arşiv HTTP 200; 18.926.203 byte (18,926 MB); download/checksum başarılı.
- BARD event label 2026-01-15 18:00 UTC'den hemen önceki saat içinde eşik 17:00'da zaten aşılmış; PUMP-02 prior-hour exclusion nedeniyle event invalid. Control valid. Feature karşılaştırması yapılmadı.
- Sample-16 geçerli çiftleri şu ana kadar BLESS, BSB, BIRB = 3; EVAA/BARD invalid, TST/RSR 50 MB kapısını aştı. Son ön kayıtlı TACUSDT eşleşmesi test edilecek.

### 10.48. Sample-16 sonuç özeti ve sample-17 ön kayıt (2026-12-05)

Sample-16 geçerli eşleşmeler BLESS, BSB, BIRB = 3/7 aday:
- Aday A (12h rush imbalance, 12h lead): BLESS -8,44 pp; BSB +1,77 pp; BIRB -5,39 pp. Pozitif 1/3, medyan -5,39 pp.
- Aday B (12h taker-buy imbalance, 6h lead): BLESS +4,67 pp; BSB +9,57 pp; BIRB -4,15 pp. Pozitif 2/3, medyan +4,67 pp.
- EVAA/BARD/TAC önceki saat exclusion nedeniyle invalid; TST tek sembol 77,90 MB, 50 MB kapısında indirilmedi; RSR dört-coin auditinde veri boyutu nedeniyle indirilmedi. Invalid ve data-cap gözlemleri sinyal sonucu sayılmaz.
- Sample-16, sample-15'teki 3/4 aday A/B tekrarını sağlamadı. Şu an iki aday da yeterli değil; B biraz daha tutarlı ama n=3.
- Sample-17 yeni, kullanılmamış 2026 coinlerden feature-blind deterministik seçim: SKUUUSDT (2026-10-28 13:00 / 2026-10-14 00:00 UTC), LITEUSDT (2026-10-28 21:00 / 2026-10-12 13:00), ELSAUSDT (2026-10-15 17:00 / 2026-10-06 11:00), XPINUSDT (2026-05-14 21:00 / 2026-06-26 13:00). Aynı aday A/B, 12h/6h lead, label doğrulama ve 50 MB kapısı korunur.

### 10.49. Sample-17 sonuçları ve sample-18 yeni evren ön kaydı (2026-12-05)

Run 47556837822 / Artifact 15948700149:
- 24/24 arşiv HTTP 200; 32.867.057 byte (32,867 MB); checksum doğrulandı.
- 4 adaydan 3 geçerli: SKUU, LITE, XPIN. ELSA, event label öncesi son saatte 16:58'de +20% eşiğini aşmış olduğundan prior-hour exclusion ile invalid.
- Aday A (12h rush imbalance, 12h lead): 2/3 pozitif; medyan +1,19 pp.
- Aday B (12h taker-buy imbalance, 6h lead): 2/3 pozitif; medyan +3,63 pp.
- Sample-16 + sample-17 toplam 6 valid: A 3/6, B 4/6. Bu küçük holdout ikisi için de karışık sonuç verdi.
- Tüm doğru hizalanmış 2026 OOS sample'ları (21 bağımsız coin/event eşleşmesi): A 15/21 pozitif, medyan +4,11 pp; B 15/21 pozitif, medyan +4,50 pp. Bunlar matched-pair yönsel ayrım oranlarıdır; precision/recall veya gerçek alarm başarı oranı değildir. Çoklu feature/horizon keşfi post-hoc olduğu için istatistiksel doğrulama sayılmaz.
- Sample-18, 2026 full-universe label evreninden daha önce kullanılmamış 4 coin: BILLUSDT (2026-06-29 18:00 / 2026-06-22 13:00 UTC), ENSOUSDT (2026-09-20 12:00 / 2026-09-01 04:00), TAKEUSDT (2026-02-11 13:00 / 2026-03-25 08:00), PROMPTUSDT (2026-02-23 00:00 / 2026-03-17 13:00). Seçim coverage quartile + SHA-256 deterministik, feature-blind. A ve B adayları, aynı label kuralları ve 0/15/30/60/180/360/720 lead grid ile test edilecek.

### 10.50. Sample-18 boyut kapısı ve tek-coin batch'lere ayrıştırma (2026-12-05)

- BILL/ENSO/TAKE/PROMPT 4'lü audit: 24/24 HTTP 200; toplam 58.720.145 byte (58,720 MB). 50 MB sınırı aşıldığı için indirme yapılmadı.
- Aynı ön kayıtlı dört eşleşme tek-coin batch'lerde çalıştırılacak; ilk BILLUSDT (2026-06-29 18:00 event; 2026-06-22 13:00 control UTC).

### 10.51. Sample-18 BILL label doğrulama sonucu (2026-12-05)

Run 47557161056 / Artifact 15947978397:
- 6/6 arşiv HTTP 200; 9.817.524 byte (9,818 MB); download/checksum başarılı.
- BILL event label öncesi saatte 17:30'da +20% eşiği zaten aşılmış; PUMP-02 prior-hour exclusion nedeniyle invalid. Control valid; feature hesaplanmadı.
- Sample-18 ikinci batch ENSOUSDT (2026-09-20 12:00 event; 2026-09-01 04:00 control UTC).

### 10.52. Sample-18 ENSO sonucu (2026-12-05)

Run 47557259750 / Artifact 15948223012:
- 6/6 arşiv HTTP 200; 8.303.092 byte (8,303 MB); download/checksum başarılı.
- ENSO event/control 1/1 geçerli; onset +11 dk.
- Aday A (12h rush imbalance, 12h lead): +8,20 pp, pozitif.
- Aday B (12h taker-buy imbalance, 6h lead): +2,45 pp, pozitif.
- Tek eşleşme; sadece destekleyici ara gözlem. Sample-18 sıradaki TAKEUSDT (2026-02-11 13:00 event; 2026-03-25 08:00 control UTC).

### 10.53. Sample-18 TAKE sonucu (2026-12-05)

Run 47557343130 / Artifact 15948760840:
- 6/6 arşiv HTTP 200; 29.498.403 byte (29,498 MB); download/checksum başarılı.
- TAKE event/control 1/1 geçerli; onset +45 dk.
- Aday A (12h rush imbalance, 12h lead): +17,70 pp, pozitif.
- Aday B (12h taker-buy imbalance, 6h lead): yaklaşık +0,01 pp, pratikte nötr.
- Sample-18 geçerli çiftler ENSO + TAKE = 2; A 2/2 pozitif, B 1/2 pozitif. Bu ara örneklem A'yı destekliyor ama n=2.
- Son sample-18 batch PROMPTUSDT (2026-02-23 00:00 event; 2026-03-17 13:00 control UTC).

### 10.54. Sample-18 tamamlandı; 24-pair OOS aday özeti (2026-12-05)

Sample-18 geçerli eşleşmeleri ENSO, TAKE, PROMPT = 3/4; BILL önceki saat crossing nedeniyle invalid.
- Aday A (trailing-12h rush imbalance, 12h lead): 3/3 event-control farkı pozitif; ENSO +8,20 pp, TAKE +17,70 pp, PROMPT +16,87 pp.
- Aday B (trailing-12h taker-buy imbalance, 6h lead): ENSO +2,45 pp, TAKE +0,01 pp (nötr), PROMPT +16,96 pp; 2/3 pozitif.
- Tüm 24 doğru hizalanmış 2026 OOS eşleşmesinde: A 18/24 pozitif, medyan fark +5,14 pp; B 18/24 pozitif, medyan +4,44 pp. Bu matched-pair win rate'dir; gerçek zamanlı alarm precision/recall değildir.
- İki aday da yeni örneklemde destek buldu, ancak mutlak eşik ve false-alert oranı henüz ölçülmedi. Sonraki testte 12h rush imbalance'ı coin'in kendi önceki 72 saatlik baseline'ına göre normalize eden feature önceden tanımlanacak; event ve matched control karar noktalarında rolling baseline medyan/MAD ve percentile karşılaştırılacak. Bu, live-alert'a dönüştürülebilirlik için gereklidir.

### 10.55. Sample-19 — 72h kişisel baseline normalizasyonu (ön kayıt, 2026-12-05)

12h rush imbalance adayını canlı uyarıya dönüştürülebilirlik açısından test etmek için yeni feature eklendi:
- Her karar anında trailing-12h rush imbalance hesaplanır.
- Aynı coin için karar anından önceki 72 saatte, 12 saatlik ve birbiriyle çakışmayan altı pencerenin rush imbalance değerleri baseline olur.
- Current 12h değer için baseline median, MAD tabanlı robust z-score ve empirical percentile hesaplanır. Baseline pencereleri karar anından önce biter; gelecek veri kullanılmaz.
- Yeni event/control çiftleri: BDXNUSDT (2026-01-03 08:00 / 2026-02-16 12:00 UTC), METUSDT (2026-04-21 23:00 / 2026-05-03 11:00), AIOUSDT (2026-03-02 17:00 / 2026-03-24 16:00), SKYAIUSDT (2026-08-02 10:00 / 2026-09-30 18:00). PUMP-02 parent label evreninden yeni semboller; coverage quartile + SHA-256 deterministic seçim, feature-blind.
- Ön kayıt: 12h lead'de event baseline z-score/percentile ile matched control z-score/percentile karşılaştırılacak. 6h lead'de aynı normalization ikincil. Aynı label semantics ve 50 MB audit. Tek coin batch'leri kullanılacak.

### 10.56. Sample-19 BDXN baseline-normalization sonucu (2026-12-05)

Run 47557671528 / Artifact 15948875754:
- 12/12 arşiv HTTP 200; 3.542.532 byte (3,543 MB); checksum başarılı.
- BDXN event/control 1/1 geçerli; onset +17 dk.
- 12h lead'de current 12h rush imbalance baseline percentile: event 100.0%, control 33.3%; paired percentile difference +66,7 pp. Robust z-score: event +1,28, control -0,39; paired z difference +1,67.
- 6h lead'de baseline percentile event 66,7%, control 66,7% (fark 0); z difference -0,13. Dolayısıyla baseline adayı yalnız 12h ufkunda desteklendi.
- Tek eşleşme; kesin sonuç yok. Sıradaki METUSDT (2026-04-21 23:00 event; 2026-05-03 11:00 control UTC).

### 10.57. Sample-19 MET baseline sonucu (2026-12-05)

Run 47557751826 / Artifact 15948243815:
- 12/12 arşiv HTTP 200; 9.187.289 byte (9,187 MB); checksum başarılı.
- MET event/control 1/1 geçerli; onset +38 dk.
- 12h lead'de baseline-normalized rush imbalance event z=+0,63 / percentile 66,7%; control z=+1,16 / percentile 83,3%; paired percentile difference -16,7 pp. Aday A bu ufukta başarısız.
- 6h lead'de event z=+1,48 / percentile 100%; control z=-1,29 / percentile 16,7%; paired percentile difference +83,3 pp. Aday B (12h taker-buy imbalance, 6h lead) +6,73 pp; destekleyici.
- Tek eşleşme nedeniyle karar yok. Sıradaki AIOUSDT (2026-03-02 17:00 event; 2026-03-24 16:00 control UTC).

### 10.58. Sample-19 AIO baseline sonucu (2026-12-05)

Run 47557836632 / Artifact 15948771827:
- 12/12 arşiv HTTP 200; 7.271.501 byte (7,272 MB); checksum başarılı.
- AIO event/control 1/1 geçerli; onset +34 dk.- 12h lead'de raw 12h rush imbalance farkı +20,03 pp; baseline percentile event 66,7%, control 16,7% (fark +50 pp); robust z farkı +1,41. Aday A desteklendi.
- 6h lead'de baseline percentile event 0%, control 50% (negatif); ancak 12h taker-buy imbalance farkı +3,91 pp. Aday B desteklendi.
- Tek eşleşme; kesin sonuç yok. Sıradaki SKYAIUSDT (2026-08-02 10:00 event; 2026-09-30 18:00 control UTC).

### 10.59. Sample-19 tamamlandı: 72h baseline ve 6h taker-buy adayları (2026-12-05)
Sample-19 dört eşleşmenin tamamı geçerli: BDXN, MET, AIO, SKYAI.
- Aday A: 12h rush imbalance'ın önceki 72h altı non-overlapping 12h pencereye göre baseline percentile/z-score farkı, karar 12h önce. Percentile farkları BDXN +66,7 pp; MET -16,7 pp; AIO +50 pp; SKYAI +33,3 pp. Pozitif 3/4, medyan +41,7 pp. Robust z farkları sırasıyla +1,67; -0,53; +1,41; +6,09 (3/4 pozitif).
- Aday B: trailing-12h taker-buy imbalance event-control farkı, karar 6h önce. BDXN +6,78 pp; MET +6,73 pp; AIO +3,91 pp; SKYAI +13,86 pp. 4/4 pozitif, medyan +6,76 pp.
- Bu sample'da B adayı daha tutarlı; A'nın coin-specific baseline normalizasyonu 3/4 pozitif. Yalnızca 4 yeni coin; henüz alarm precision/recall değil. Sample-20 ile bağımsız doğrulama sürecek.

### 10.60. Sample-20 — yeni coinlerde 72h baseline ve 6h taker-buy doğrulaması (ön kayıt, 2026-12-05)
Parent label evreninden daha önce kullanılmamış 2026 event/control çiftleri, coverage quartile + `PUMP14S20` SHA-256 deterministik seçimiyle feature-blind belirlendi:
| Coin | Event label UTC | Control label UTC | Coverage rows |
|---|---|---|---:|
| KATUSDT | 2026-10-24 03:00 | 2026-10-15 02:00 | 5.851 |
| HANAUSDT | 2026-07-20 08:00 | 2026-07-06 03:00 | 9.613 |
| CROSSUSDT | 2026-07-26 13:00 | 2026-08-29 08:00 | 11.486 |
| SXTUSDT | 2026-07-02 07:00 | 2026-07-25 08:00 | 13.144 |

Ön kayıtlı adaylar: A = 12h rush imbalance için önceki 72h altı non-overlapping 12h pencereden baseline percentile/z-score, karar 12h önce; B = trailing-12h taker-buy imbalance, karar 6h önce. Aynı PUMP-02 event-hour label, control alignment, 0/15/30/60/180/360/720 lead grid; her sembol ayrı batch, 50 MB kapısı.

### 10.50. Sample-18 4'lü audit ve batch bölme (2026-12-05)

Run 47557081944 / Artifact 15947164894:
- 24/24 archive HTTP 200; total 58.720.145 byte (58,720 MB), 50 MB cap aşılmış; download ve analysis atlandı.
- Sembol bazlı boyutlar: BILL 9.818 MB; ENSO 8.303 MB; PROMPT 11.101 MB; TAKE 29.498 MB.
- İlk üçlü BILL+ENSO+PROMPT = 29.222 MB; bu batch analiz edilecek. TAKE ayrı 29.498 MB batch olarak analiz edilecek. Eşleşmeler ve kurallar değişmiyor.

### 10.61. Sample-20 KAT sonucu (2026-12-05)

Run 47558068148 / Artifact 15948742346:
- 12/12 arşiv HTTP 200; 9.049.375 byte (9,049 MB); checksum başarılı.
- KAT event/control 1/1 geçerli; onset +19 dk.
- Aday A 12h lead baseline percentile event 33,3%, control 0% (fark +33,3 pp); robust z farkı +1,72. Raw 12h rush imbalance farkı +11,14 pp.
- Aday B 6h lead trailing-12h taker-buy imbalance farkı +4,75 pp. İki aday da pozitif.
- Tek eşleşme; sample-20 ikinci batch HANAUSDT (2026-07-20 08:00 event; 2026-07-06 03:00 control UTC).

### 10.62. Sample-20 HANA sonucu (2026-12-05)

Run 47558158474 / Artifact 15948890866:
- 12/12 arşiv HTTP 200; 7.581.506 byte (7,582 MB); checksum başarılı.
- HANA event/control 1/1 geçerli; onset +47 dk.
- Aday A 12h lead baseline percentile event 100%, control 33,3% (fark +66,7 pp); robust z farkı +1,96.
- Aday B 6h lead trailing-12h taker-buy imbalance farkı +14,07 pp.
- Tek eşleşme; iki aday da pozitif. Sample-20 sıradaki CROSSUSDT (2026-07-26 13:00 event; 2026-08-29 08:00 control UTC).

### 10.63. Sample-20 CROSS label doğrulama sonucu (2026-12-05)

Run 47558242569 / Artifact 15948014192:
- 12/12 arşiv HTTP 200; 9.643.484 byte (9,643 MB); checksum başarılı.
- CROSS event label'dan önceki saat içinde 12:43'te +20% eşiğini aşmış; event-hour onset 13:08 olsa da PUMP-02 prior-hour exclusion nedeniyle invalid. Control valid; feature sonucu kullanılmadı.
- Sample-20 sıradaki SXTUSDT (2026-07-02 07:00 event; 2026-07-25 08:00 control UTC).

### 10.64. Sample-20 SXT sonucu ve genel değerlendirme (2026-12-05)

Run 47558330901 / Artifact 15948209877:
- 12/12 arşiv HTTP 200; 10.403.652 byte (10,404 MB); checksum başarılı.
- SXT event/control 1/1 geçerli; event onset label'dan +42 dk.
- Aday A, 12h lead: 72h baseline percentile event/control 100%/100% (fark 0 pp); robust z farkı +1,02. Aday A percentile ayrımı sağlamadı.
- Aday B, 6h lead: trailing-12h taker-buy imbalance farkı -4,49 pp; negatif.
- Sample-20 geçerli çiftleri KAT, HANA, SXT = 3; CROSS prior-hour crossing nedeniyle invalid. Aday A percentile 2/3 pozitif (KAT/HANA), B 2/3 pozitif (KAT/HANA); SXT ikisini de doğrulamadı. Örneklem küçük ve çelişkili.
- Birleştirilmiş sample-19+20: 7 geçerli yeni çiftte A percentile 5/7 pozitif; B 6/7 pozitif. Bu yalnız matched-pair ayrışma ölçüsüdür; live alert precision/recall değildir. Threshold seçilmedi; sonraki adım daha geniş yeni coin holdout ve alarm seviyesinde false-positive ölçümüdür.

### 10.65. Sample-21 fixed-threshold validation ön kaydı (2026-12-05)

- Parent source: PUMP-02 artifact 15701271584, 2026 `watch=true` +20% event labels and linked controls. Previously used PUMP14 symbols excluded.
- 651 eligible event records / 305 symbols with at least five linked controls; coverage quartiles over eligible symbols, one event per quartile chosen by SHA-256 `PUMP14S21`, five controls by `PUMP14S21C`. No feature values used.
- Four selected episodes: SKRUSDT (2026-04-24 03:00, five controls), TUTUSDT (2026-03-23 05:00, five controls), POPCATUSDT (2026-01-02 14:00, five controls), ENJUSDT (2026-01-06 03:00, five controls). Exact anchors/control times in `PUMP14_SAMPLE21_FIXED_THRESHOLD_PLAN_2026-12-05.md`.
- Discovery samples 19–20 used only to set candidate thresholds, now frozen: A = 72h-baseline percentile of 12h rush imbalance >=0.8333 at 12h lead; B = trailing-12h taker-buy imbalance >=-0.05 at 6h lead; A-OR-B secondary combined rule. These thresholds will not be changed on sample21.
- Sample21 reports event-level recall and 5-controls-per-event false-alert rate; balanced precision is reported only for this deliberately matched sample, not natural market prevalence. No live alert or order.

### 10.66. Sample-21 SKR fixed-threshold holdout (2026-12-05)

Run 47558703062 / Artifact 15949145621:
- 33/33 archives HTTP 200; 26.250.231 byte (26,250 MB); checksums verified; 47.143 minute rows.
- SKR event and all five matched controls valid; event onset +10 minutes.
- Frozen A threshold (12h lead baseline percentile >=0.8333): event percentile 0.6667, no alert; controls 2/5 alerted. Event recall 0/1; control false-alert rate 2/5.
- Frozen B threshold (6h lead trailing-12h taker-buy imbalance >=-0.05): event value -0.0557, no alert; controls 3/5 alerted. Event recall 0/1; control false-alert rate 3/5.
- A-OR-B also missed event; 2/5 controls alerted. This first unseen event fails both thresholds and is a direct warning against promoting the discovery result.
- Continue unchanged thresholds on TUT, POPCAT and ENJ; no threshold adjustment based on SKR.

### 10.67. Sample-21 TUT label validation (2026-12-05)

Run 47558878431 / Artifact 15949171644:
- 20/20 archives HTTP 200; 4.999 MB; checksums successful.
- TUT event label invalid: +20% threshold had already crossed at 04:29, before the 05:00 event label open. All five controls individually valid, but the matched event/control set is excluded; no feature or alert result counted.
- Fixed thresholds remain unchanged. Continue with POPCATUSDT.

### 10.68. Sample-21 POPCAT label validation (2026-12-05)

Run 47558974518 / Artifact 15948629353:
- 18/18 archives HTTP 200; 6.129 MB; checksums successful.
- POPCAT event label invalid: prior-hour +20% crossing at 13:00, exactly one hour before the 14:00 label open. All five controls valid; event/control set excluded and no signal result counted.
- Continue unchanged thresholds on ENJUSDT, the fourth pre-registered symbol.

### 10.69. Sample-21 ENJ label validation (2026-12-05)

Run 47559091581 / Artifact 15948992026:
- 26/26 archives HTTP 200; 7.587 MB; checksums successful.
- ENJ event anchor 2026-01-06 03:00 did not contain a first +20% 1m high crossing in the required event hour; all five controls individually valid. Pair set excluded; no alert features counted.
- Across the original four pre-registered symbols, only SKR has a valid event episode (TUT and POPCAT prior-hour crossing; ENJ no crossing in event hour). Sample21 therefore remains INCONCLUSIVE for aggregate threshold evaluation. The fixed thresholds remain unchanged; label-only replacement episodes will be selected from the same coverage strata.

### 10.70. Sample-21 label-only replacement queue

Original sample21 had only one valid event episode (SKR). For failed strata, replacements were selected without inspecting feature values: next SHA-256-ranked unused 2026 watch=true event with >=5 linked controls in the same coverage quartile. Replacements: MUSDT (Q1, 2026-01-01 13:00), ZKUSDT (Q2, 2026-02-01 02:00), PYTHUSDT (Q3, 2026-02-14 08:00), each with five preselected controls. Full anchors in `PUMP14_SAMPLE21_FIXED_THRESHOLD_PLAN_2026-12-05.md`. Fixed thresholds A>=0.8333 at 12h and B>=-0.05 at 6h unchanged.

### 10.71. Sample-21 MUSDT label validation (2026-12-05)

Run 47559294741 / Artifact 15948759724:
- 14/14 archives HTTP 200; 12.068 MB; checksums successful.
- MUSDT event anchor 2026-01-01 13:00 had no +20% 1m high crossing in the required event hour; five controls valid. Event/control set excluded; no signal result.
- Same-stratum fallback: DEEPUSDT (2026-08-21 09:00 event; five preselected controls). Thresholds remain fixed.

### 10.72. Sample-21 selection-protocol correction

Audit found the first Sample-21 selector omitted mandatory parent label filters `h=24h` and `th=0.2`. SKR/TUT/POPCAT/ENJ/MUSDT/DEEP runs are retained as QA only and excluded from official Sample-21 statistics; SKR's threshold miss is exploratory, not counted. Corrected selection now filters both events and controls to `h=24h, th=0.2`, event year 2026, `watch=true`, >=5 linked controls, excludes all previously used symbols, and selects one event from each coverage quartile using `PUMP14S21FIX` and five controls via `PUMP14S21FIXC`, feature-blind. Corrected symbols: UAIUSDT, ALPINEUSDT, VINEUSDT, RLCUSDT. Exact anchors are in `PUMP14_SAMPLE21_FIXED_THRESHOLD_PLAN_2026-12-05.md`. Fixed alert thresholds unchanged (A>=0.8333 at 12h; B>=-0.05 at 6h).

### 10.73. Corrected Sample-21 UAI holdout (2026-12-05)

Run 47559587341 / Artifact 15949765548:
- 14/14 archives HTTP 200; 6.920 MB; SHA-256 verified; 20.079 minute rows.
- UAI event and all five controls valid; event onset +53 minutes.
- Frozen A (12h lead, baseline percentile >=0.8333): event percentile 0.50, no alert; one control alert (1/5). Event recall 0/1; control false-alert rate 20%.
- Frozen B (6h lead, trailing-12h taker-buy imbalance >=-0.05): event value -0.0342, alert; three controls alert (3/5). Event recall 1/1; control false-alert rate 60%; matched-sample precision 25%.
- A-OR-B also alerts event but 4/5 controls, false-alert rate 80%; balanced precision 20%.
- This one episode supports B recall but shows a high false-alert rate. Thresholds remain unchanged. Next corrected stratum-2 event ALPINEUSDT.

### 10.74. Corrected Sample-21 ALPINE holdout (2026-12-05)

Run 47559728796 / Artifact 15949890923:
- 25/25 archives HTTP 200; 10.007 MB; checksums verified.
- ALPINE event and all five controls valid; onset +47 minutes.
- Frozen A (12h baseline percentile >=0.8333): event percentile 1.00, alert; 2/5 controls alerted. Recall 1/1; control false-alert rate 40%; balanced precision 33.3%.
- Frozen B (6h taker-buy imbalance >=-0.05): event value +0.0173, alert; 2/5 controls alerted. Recall 1/1; control false-alert rate 40%; balanced precision 33.3%.
- A-OR-B: event alert; 3/5 controls alert. Recall 1/1; control false-alert rate 60%; balanced precision 25%.
- Corrected Sample-21 so far: UAI + ALPINE = 2 valid event episodes. A: 1/2 event recall, 3/10 control false alerts. B: 2/2 event recall, 5/10 control false alerts. A-OR-B: 2/2 event recall, 7/10 control false alerts. Small interim sample only; continue unchanged thresholds with VINE and RLC.

### 10.75. Corrected Sample-21 VINE holdout (2026-12-05)

Run 47559862181 / Artifact 15950095046:
- 19/19 archives HTTP 200; 4.045 MB; checksums verified.
- VINE event and all five controls valid; event onset +54 minutes.
- Frozen A (12h baseline percentile >=0.8333): event percentile 1.00, alert; 0/5 controls alerted. Recall 1/1; control false-alert rate 0%; balanced precision 100%.
- Frozen B (6h taker-buy imbalance >=-0.05): event value -0.0032, alert; 4/5 controls alerted. Recall 1/1; control false-alert rate 80%; balanced precision 20%.
- A-OR-B identical to B on this event: 4/5 control false alerts.
- Corrected Sample-21 so far (UAI, ALPINE, VINE; 3 valid events / 15 controls): A recall 2/3, controls 3/15 false alerts (20%), balanced precision 40%; B recall 3/3, controls 9/15 false alerts (60%), balanced precision 25%; A-OR-B recall 3/3, controls 11/15 false alerts (73.3%), balanced precision 21.4%.
- A is currently cleaner; B has higher event recall but unacceptable matched-control false-alert rate. One final pre-registered RLC event remains; thresholds unchanged.

### 10.76. Corrected Sample-21 RLC and final fixed-threshold holdout summary (2026-12-05)

Run 47560001861 / Artifact 15948778646:
- 13/13 archives HTTP 200; 5.019 MB; checksums verified.
- RLC event and all five controls valid; event onset +28 minutes.
- Frozen A (12h baseline percentile >=0.8333): event percentile 0.6667, no alert; 1/5 controls alert. Recall 0/1; control false-alert rate 20%.
- Frozen B (6h taker-buy imbalance >=-0.05): event value -0.0040, alert; 5/5 controls alert. Recall 1/1; control false-alert rate 100%.
- A-OR-B same as B: 5/5 controls alert.

Corrected Sample-21 final aggregate (4 valid event episodes, 20 matched controls; UAI, ALPINE, VINE, RLC):
| Rule | Event hits | Event recall | Control false alerts | Control FPR | Matched-sample precision |
|---|---:|---:|---:|---:|---:|
| A: baseline percentile >=0.8333 at 12h | 2/4 | 50% | 4/20 | 20% | 33.3% |
| B: taker-buy imbalance >=-0.05 at 6h | 4/4 | 100% | 14/20 | 70% | 22.2% |
| A OR B | 4/4 | 100% | 16/20 | 80% | 20.0% |
| A AND B (post-hoc exploratory only) | 2/4 | 50% | 2/20 | 10% | 50.0% |

Interpretation: B catches all four event episodes but fires on most controls; it is too noisy as a standalone alert. A is quieter but misses half the events. A-AND-B is the most selective post-hoc combination (2/4 events, 2/20 controls), but it was not pre-registered and must not be promoted; it becomes a new hypothesis for independent Sample-22 validation. These are 1:5 matched-sample rates, not natural-market precision, because the true prevalence of event windows is much lower and controls were deliberately sampled. No live signal or order.

### 10.77. Sample-22 conjunction validation ön kaydı

Sample-21'de A AND B conjunction post-hoc olarak 2/4 event recall ve 2/20 control false alerts (10%) verdi. Bunu overfit kabul ederek Sample-22'de bağımsız test edilecek; thresholds unchanged.
- Parent source 15701271584; event and control filters `h=24h, th=0.2`; 2026 `watch=true` events; >=5 linked controls; all previously used symbols excluded.
- 196 eligible event rows / 158 symbols. Coverage quartiles + SHA-256 `PUMP14S22` and `PUMP14S22C`, feature-blind.
- Four new episodes: TRIAUSDT (2026-04-21 23:00), DOLOUSDT (2026-02-20 02:00), GRASSUSDT (2026-02-25 16:00), NMRUSDT (2026-04-02 17:00), each with five linked controls. Exact anchors in `PUMP14_SAMPLE22_CONJUNCTION_VALIDATION_PLAN_2026-12-05.md`.
- Primary rule: A AND B; A = 72h baseline percentile >=0.8333 at 12h lead; B = trailing-12h taker-buy imbalance >=-0.05 at 6h lead. No threshold tuning; A, B and A-OR-B secondary metrics.

### 10.78. Sample-22 TRIA conjunction holdout (2026-12-05)

Run 47560220458 / Artifact 15948853622:
- 17/17 archives HTTP 200; 15.279 MB; checksums verified.
- TRIA event and all five controls valid; event onset +15 minutes.
- A (12h baseline percentile >=0.8333): event percentile 0.6667, no alert; 1/5 controls alert.
- B (6h taker-buy imbalance >=-0.05): event value -0.0370, alert; 2/5 controls alert.
- Primary A-AND-B missed event; 1/5 controls still alerted. B standalone recall 1/1, FPR 40%, matched precision 33.3%.
- First Sample-22 episode does not support conjunction; continue unchanged thresholds with DOLO, GRASS and NMR.

### 10.79. Sample-22 DOLO conjunction holdout (2026-12-05)

Run 47560354538 / Artifact 15949847304:
- 30/30 archives HTTP 200; 17.069 MB; checksums verified.
- DOLO event and all five controls valid; event onset +50 minutes.
- A (12h baseline percentile >=0.8333): event percentile 0.00, no alert; 2/5 controls alert.
- B (6h taker-buy imbalance >=-0.05): event value +0.0524, alert; 4/5 controls alert.
- Primary A-AND-B missed event; 2/5 controls alerted. B standalone recall 1/1, FPR 80%, matched precision 20%.
- Sample-22 interim (TRIA+DOLO): A 0/2 event recall, 2/10 control alerts; B 2/2 recall, 6/10 control alerts; AND 0/2 recall, 3/10 control alerts. Conjunction is not replicating its Sample-21 discovery yet. Continue GRASS and NMR without changes.

### 10.80. Sample-22 GRASS conjunction holdout (2026-12-05)

Run 47560518548 / Artifact 15949697135:
- 15/15 archives HTTP 200; 6.355 MB; checksums verified.
- GRASS event and all five controls valid; event onset +37 minutes.
- A (12h baseline percentile >=0.8333): event percentile 0.3333, no alert; 0/5 controls alert.
- B (6h taker-buy imbalance >=-0.05): event value -0.0457, alert; 2/5 controls alert.
- A-AND-B missed event and alerted on 0/5 controls. B standalone recall 1/1, FPR 40%, matched precision 33.3%.
- Sample-22 interim (TRIA, DOLO, GRASS): A 0/3 event recall, 3/15 controls; B 3/3 recall, 8/15 controls (53.3% FPR); AND 0/3 recall, 3/15 controls. Conjunction discovery has failed to replicate so far; one final NMR episode remains.

### 10.81. Sample-22 final conjunction failure

Run 47560650834 / Artifact 15949667448:
- 20/20 archives HTTP 200; 9.870 MB; checksums verified.
- NMR event and all five controls valid; onset +15m.
- A: event baseline percentile 0.50, no alert; 0/5 controls.
- B: event 6h taker-buy imbalance -0.0095, alert; 3/5 controls.
- A-AND-B missed event; 0/5 controls.
- Sample-22 final (TRIA, DOLO, GRASS, NMR; 4 events/20 controls): A 0/4 recall, 3/20 control FPR (15%); B 4/4 recall, 11/20 FPR (55%); A-AND-B 0/4 recall, 3/20 FPR (15%); A-OR-B 4/4 recall, 11/20 FPR (55%). The conjunction discovery did not replicate and is rejected as a signal candidate.

### 10.82. New candidate discovery: trailing-12h return at 6h lead

A feature audit of 15 prior valid event episodes (Samples 19–22; 7 discovery events + 8 independent holdout events) compared event snapshots against all matched controls. Candidate chosen on Sample-19/20 only:
- Feature: trailing-12h price return measured 6h before minute-level event onset.
- Frozen threshold selected on discovery to maximize recall while holding discovery control FPR <=30%: `return_12h >= +1.15%`.
- Discovery (7 events, 7 controls): 6/7 event recall (85.7%), 2/7 control FPR (28.6%), matched precision 75%; AUC 0.755.
- Independent Sample-21/22 holdout (8 events, 40 controls): 7/8 event recall (87.5%), 8/40 control FPR (20%), matched precision 46.7%; AUC 0.897.
- Same threshold at 12h lead yielded 60% holdout control FPR; at 3h lead 37.5%. The 6h horizon was best among tested.
- This is a price-momentum candidate, not a validated production signal. Matched precision is not natural-market precision; sample size is small. New independent Sample-23 is preregistered with no threshold changes.

### 10.83. PUMP23 LIGHTUSDT holdout (2026-12-05)

Run 47561084588 / Artifact 15949183571:
- 17/17 archives HTTP 200; 5.662 MB; checksums verified.
- LIGHT event and all five controls valid; event onset +19 minutes.
- Frozen threshold trailing-12h return >=+1.15% at 6h lead: event +9.75%, alert; 3/5 controls alert. Recall 1/1; control FPR 60%; matched precision 25%.
- First PUMP23 event is a noisy result; threshold unchanged. Continue PTBUSDT, SYSUSDT and SKLUSDT.

### 10.84. PUMP23 PTBUSDT holdout

Run 47561208628 / Artifact 15949229116:
- 31/31 archives HTTP 200; 33.059 MB; checksums verified.
- PTB event and all five controls valid; event onset +14m.
- Frozen trailing-12h return >=+1.15% at 6h lead: event +4.48%, alert; 1/5 controls alert. Recall 1/1; control FPR 20%; matched precision 50%.
- PUMP23 interim (LIGHT + PTB): 2/2 events alerted; 4/10 controls alerted (40% FPR); matched precision 33.3%. Threshold unchanged; SYS and SKL remain.


### 10.85. PUMP23 SYSUSDT holdout (2026-12-05)

Run 47563255245 / Artifact 15950673446:
- 30/30 archives HTTP 200; 6.443 MB; SHA-256 verified.
- SYS event and all five controls valid; onset +50 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return -1.0473%, no alert; 3/5 controls alert.
- Event recall 0/1; control FPR 60%; matched precision 0%.
- PUMP23 interim after LIGHT, PTB, SYS: 2/3 event recall; 7/15 controls alert (46.7%); matched precision 22.2%. Rule unchanged; final preregistered SKL episode remains.

### 10.86. PUMP23 SKLUSDT holdout and final summary (2026-12-05)

Run 47563376370 / Artifact 15951276416:
- 30/30 archives HTTP 200; 5.007 MB; SHA-256 verified.
- SKL event and all five controls valid; onset +39 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +4.1026%, alert; 2/5 controls alert.
- Event recall 1/1; control FPR 40%; matched precision 33.3%.

PUMP23 final (LIGHT, PTB, SYS, SKL; 4 valid events, 20 controls):
- Event hits 3/4 = 75% recall.
- Control alerts 9/20 = 45% control FPR.
- Matched-sample precision 3/(3+9) = 25%.
- Conclusion: the +1.15% trailing-12h return rule at 6h lead did not reproduce the earlier Sample-21/22 holdout quality (7/8 recall, 20% control FPR). It remains a research candidate, not an alert-ready signal. No threshold tuning on PUMP23; next validation must use a newly preregistered independent sample or abandon this candidate based on broader evaluation.

### 10.87. PUMP23 final; PUMP24 new-symbol validation preregistration (2026-12-05)

PUMP23 frozen rule result (trailing-12h return >=+1.15% at 6h lead): 3/4 events alerted (75% recall), 9/20 matched controls alerted (45% control FPR), matched-sample precision 25%. Not deployment-ready; threshold will not be tuned on these episodes.

PUMP24 will test the same rule on four previously unused symbols selected from parent artifact 15701271584, after filtering event/control labels to h=24h, th=0.2, 2026 watch=true, >=5 linked controls, and excluding symbols already used in the master log. Selection is feature-blind: symbols sorted by hourly coverage and divided into quartiles; SHA-256 key `PUMP24|symbol|event_ts` picks one event per quartile; controls sorted by `PUMP24C|symbol|event_ts|control_ts`. Threshold and 6h lead remain frozen. One symbol per run, 50 MB HEAD gate, event recall and 5-control FPR reported.

| Quartile | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---|---|---:|---|---|
| Q1 | CRWDUSDT | 3,495 | 2026-08-27 15:00 | 2026-08-17 10:00; 2026-07-28 13:00; 2026-08-17 15:00; 2026-07-24 13:00; 2026-08-13 13:00 |
| Q2 | PUFFERUSDT | 12,352 | 2026-03-09 04:00 | 2026-01-05 12:00; 2026-01-24 15:00; 2026-01-30 09:00; 2026-02-12 13:00; 2026-01-12 02:00 |
| Q3 | PENGUUSDT | 16,400 | 2026-02-25 21:00 | 2026-02-01 23:00; 2026-01-29 14:00; 2026-02-02 03:00; 2026-03-27 14:00; 2026-01-30 01:00 |
| Q4 | ARKMUSDT | 24,840 | 2026-08-22 03:00 | 2026-09-08 13:00; 2026-08-30 23:00; 2026-09-30 13:00; 2026-09-08 09:00; 2026-09-30 11:00 |

For PUMP24's 12h-return feature, only daily archive offsets -1, 0, +1 are required around each anchor; workflow archive range is reduced from -4..+1 to -1..+1 to limit downloads without changing the feature lookback or decision time.

### 10.88. PUMP24 CRWD label invalid; Q1 replacement selected (2026-12-05)

Run 47563600160 / Artifact 15951296811:
- 15/15 archives HTTP 200; 2.592 MB; checksums verified.
- CRWD event label 2026-08-27 15:00 UTC is invalid: +20% threshold was already crossed at 14:13, before the event anchor; all five controls valid. No alert result counted.
- Feature-blind Q1 replacement: next SHA-256-ranked unused eligible event BEATUSDT, event 2026-02-14 19:00 UTC; five controls 2026-01-28 18:00, 2026-01-30 02:00, 2026-01-26 12:00, 2026-01-29 15:00, 2026-01-26 18:00 UTC. Rule remains unchanged.

### 10.89. PUMP24 BEAT replacement holdout

Run 47563692170 / Artifact 15950279306:
- 10/10 archives HTTP 200; 16.361 MB; checksums verified.
- BEAT event and all five controls valid; event onset +36 minutes.
- Frozen rule trailing-12h return >=+1.15% at 6h lead: event return +5.2756%, alert; 2/5 controls alert.
- Event recall 1/1; control FPR 40%; matched precision 33.3%.
- PUMP24 currently one valid event. Next pre-registered Q2 symbol PUFFERUSDT (2026-03-09 04:00 event; five controls unchanged).

### 10.90. PUMP24 PUFFERUSDT holdout
Run 47563783842 / Artifact 15950629525:
- 18/18 archives HTTP 200; 6.134 MB; checksums verified.
- PUFFER event and all five controls valid; onset +58 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +6.2312%, alert; 2/5 controls alert.
- Event recall 1/1; control FPR 40%; matched precision 33.3%.
- PUMP24 interim (BEAT + PUFFER): 2/2 event recall; 4/10 controls alert (40% FPR); matched precision 33.3%. Continue unchanged to Q3 PENGUUSDT.
### 10.91. PUMP24 PENGUUSDT holdout

Run 47563878609 / Artifact 15951318299:
- 13/13 archives HTTP 200; 28.456 MB; checksums verified.
- PENGU event and all five controls valid; onset +36 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +8.4764%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this single episode.- PUMP24 interim (BEAT, PUFFER, PENGU): 3/3 event recall; 4/15 controls alert (26.7% FPR); matched precision 42.9%. Positive but small; final Q4 ARKM remains.

### 10.92. PUMP24 ARKMUSDT holdout and final summary (2026-12-05)

Run 47563976016 / Artifact 15950939280:
- 12/12 archives HTTP 200; 3.331 MB; checksums verified.
- ARKM event and all five controls valid; onset +24 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +6.7327%, alert; 1/5 controls alert.
- Event recall 1/1; control FPR 20%; matched precision 50%.

PUMP24 final: valid events BEAT, PUFFER, PENGU, ARKM = 4/4 alerts (100% event recall); controls alerted 5/20 (25% control FPR); matched-sample precision 4/(4+5)=44.4%. CRWD was invalid due prior-hour threshold crossing and excluded. This independent sample is encouraging compared with PUMP23, but n=4 and matched-control precision is not natural-market precision; no production/live alert claim. Rule remains frozen for another independent sample.

### 10.93. PUMP25 independent replication preregistration (2026-12-05)

PUMP24 frozen-rule result (4 valid events, 20 controls): 4/4 event recall, 5/20 control FPR, matched precision 44.4%. Encouraging but insufficient sample size. PUMP25 will repeat exactly the same rule, `trailing_12h_return >= +1.15%` at 6h lead; no threshold tuning.

Parent source artifact 15701271584; same filters `h=24h, th=0.2`, 2026 watch=true, >=5 linked controls; exclude every symbol already present in master log. Feature-blind selection uses hourly coverage quartiles and SHA-256 `PUMP25|symbol|event_ts`; five controls sorted by `PUMP25C|symbol|event_ts|control_ts`.

| Quartile | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---|---|---:|---|---|
| Q1 | JCTUSDT | 8,534 | 2026-09-30 16:00 | 2026-09-06 15:00; 2026-09-10 01:00; 2026-09-06 08:00; 2026-09-09 22:00; 2026-09-10 02:00 |
| Q2 | AVNTUSDT | 10,017 | 2026-03-12 00:00 | 2026-02-12 09:00; 2026-02-06 00:00; 2026-03-26 00:00; 2026-02-17 13:00; 2026-02-05 15:00 |
| Q3 | VANAUSDT | 16,427 | 2026-02-20 20:00 | 2026-03-16 04:00; 2026-03-29 05:00; 2026-03-17 16:00; 2026-03-16 00:00; 2026-03-29 09:00 |
| Q4 | OGNUSDT | 24,840 | 2026-03-11 18:00 | 2026-01-19 00:00; 2026-01-13 14:00; 2026-03-30 06:00; 2026-01-18 23:00; 2026-03-26 13:00 |

One symbol per run; offsets -1,0,+1; 50 MB archive cap; require >=3 valid event episodes for aggregate conclusion.

### 10.94. PUMP25 JCTUSDT holdout

Run 47564128844 / Artifact 15951229033:
- 10/10 archives HTTP 200; 5.192 MB; checksums verified.
- JCT event and all five controls valid; onset +47 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event +2.6731%, alert; 2/5 controls alert.
- Event recall 1/1; control FPR 40%; matched precision 33.3%. PUMP25 continues unchanged to AVNTUSDT.

### 10.95. PUMP25 AVNT label invalid; Q2 replacement selected (2026-12-05)

Run 47564202320 / Artifact 15951254089:
- 16/16 archives HTTP 200; 11.936 MB; checksums verified.
- AVNT event invalid: threshold crossed at 2026-03-11 23:26 before 2026-03-12 00:00 anchor; event onset +5m but prior-hour exclusion applies. All five controls valid; no signal result.
- Feature-blind Q2 replacement: next SHA-256-ranked unused event UBUSDT, event 2026-01-07 23:00 UTC; controls 2026-01-31 08:00, 2026-01-31 15:00, 2026-01-29 07:00, 2026-02-01 04:00, 2026-01-20 23:00 UTC. Rule unchanged.

### 10.96. PUMP25 UBUSDT replacement holdout

Run 47564321492 / Artifact 15950977746:
- 12/12 archives HTTP 200; 7.116 MB; checksums verified.
- UBUSDT event and all five controls valid; onset +26 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +4.2658%, alert; 1/5 controls alert.
- Event recall 1/1; control FPR 20%; matched precision 50%.
- PUMP25 interim (JCT + UBUSDT): 2/2 event recall; 3/10 controls alert (30% FPR); matched precision 40%. Continue unchanged to Q3 VANAUSDT.

### 10.97. PUMP25 VANAUSDT holdout

Run 47564408911 / Artifact 15951501052:
- 10/10 archives HTTP 200; 6.232 MB; checksums verified.
- VANA event and all five controls valid; onset +59 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +1.9918%, alert; 2/5 controls alert.
- Event recall 1/1; control FPR 40%; matched precision 33.3%.
- PUMP25 interim (JCT, UBUS, VANA): 3/3 event recall; 5/15 controls alert (33.3% FPR); matched precision 37.5%. Continue unchanged to Q4 OGNUSDT.

### 10.98. PUMP25 OGNUSDT holdout and final summary (2026-12-05)

Run 47564494636 / Artifact 15951575574:
- 16/16 archives HTTP 200; 6.611 MB; checksums verified.
- OGN event and all five controls valid; onset +50 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +0.5263%, no alert; 3/5 controls alert.
- Event recall 0/1; control FPR 60%; matched precision 0%.

PUMP25 final (JCT, UBUS, VANA, OGN; 4 valid events, 20 controls): event hits 3/4 (75% recall); control alerts 8/20 (40% FPR); matched-sample precision 3/(3+8)=27.3%. This does not reproduce PUMP24's 4/4 recall and 25% control FPR; rule remains unvalidated and will not be tuned on PUMP25. Proceed to a larger, independently selected PUMP26 sample to estimate stability.

### 10.99. PUMP26 larger independent validation preregistration (2026-12-05)

PUMP25 final: 3/4 event recall, 8/20 control FPR, matched precision 27.3%; it did not replicate PUMP24. PUMP26 will test the frozen `trailing_12h_return >= +1.15%` at 6h lead on 8 new event episodes (two per coverage quartile) and 40 matched controls. No threshold changes, no live alerts/orders.

Parent artifact 15701271584; filters `h=24h, th=0.2`, 2026 watch=true, >=5 linked controls; all symbols in master log excluded. Feature-blind SHA-256 selection key `PUMP26|symbol|event_ts`; five controls ordered by `PUMP26C|symbol|event_ts|control_ts`.

| Quartile | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---|---|---:|---|---|
| Q1 | CFGUSDT | 5,507 | 2026-09-07 03:00 | 2026-08-18 06:00; 2026-08-19 11:00; 2026-08-15 01:00; 2026-08-19 04:00; 2026-08-19 15:00 |
| Q1 | SPORTFUNUSDT | 6,923 | 2026-10-03 16:00 | 2026-10-31 03:00; 2026-10-29 23:00; 2026-10-31 02:00; 2026-10-30 00:00; 2026-10-31 01:00 |
| Q2 | ZKCUSDT | 9,874 | 2026-07-23 07:00 | 2026-07-14 01:00; 2026-09-24 00:00; 2026-08-09 18:00; 2026-08-06 13:00; 2026-09-15 14:00 |
| Q2 | ORDERUSDT | 9,612 | 2026-04-06 02:00 | 2026-05-21 10:00; 2026-05-17 00:00; 2026-05-23 00:00; 2026-05-26 01:00; 2026-05-21 09:00 |
| Q3 | SCRTUSDT | 17,029 | 2026-08-12 11:00 | 2026-07-19 07:00; 2026-08-03 09:00; 2026-07-28 12:00; 2026-08-03 07:00; 2026-08-03 08:00 |
| Q3 | GUSDT | 19,380 | 2026-06-23 12:00 | 2026-05-26 23:00; 2026-05-30 04:00; 2026-05-29 09:00; 2026-05-23 01:00; 2026-05-10 13:00 |
| Q4 | SNXUSDT | 24,840 | 2026-01-06 13:00 | 2026-01-31 18:00; 2026-02-02 03:00; 2026-01-31 17:00; 2026-01-31 19:00; 2026-01-31 14:00 |
| Q4 | WAXPUSDT | 24,840 | 2026-03-20 11:00 | 2026-01-17 12:00; 2026-01-24 00:00; 2026-01-18 00:00; 2026-01-23 05:00; 2026-01-22 13:00 |

One symbol per run, archive offsets -1/0/+1, 50 MB HEAD guard. Aggregate only valid event episodes; invalid label events are replaced within the same coverage stratum using the next feature-blind SHA-256 rank.

### 10.100. PUMP26 CFGUSDT holdout

Run 47564623616 / Artifact 15951243206:
- 10/10 archives HTTP 200; 4.753 MB; checksums verified.
- CFG event and all five controls valid; onset +16 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +2.8046%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this one episode. PUMP26 interim 1/1 event and 0/5 controls; continue to SPORTFUNUSDT.

### 10.101. PUMP26 SPORTFUNUSDT holdout

Run 47564705539 / Artifact 15951890265:
- 8/8 archives HTTP 200; 4.658 MB; checksums verified.
- SPORTFUN event and all five controls valid; onset +7 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +0.1151%, below threshold; no alert. 0/5 controls alert.
- Event recall 0/1; control FPR 0%. PUMP26 interim (CFG + SPORTFUN): 1/2 event recall; 0/10 control alerts. This is selective but misses one event; continue ZKC.

### 10.102. PUMP26 ZKCUSDT holdout

Run 47564771155 / Artifact 15950809150:
- 18/18 archives HTTP 200; 9.155 MB; checksums verified.
- ZKC event and all five controls valid; onset +2 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +3.6333%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this episode.
- PUMP26 interim (CFG, SPORTFUN, ZKC): 2/3 event recall; 0/15 control alerts. Continue to ORDERUSDT.

### 10.103. PUMP26 ORDERUSDT holdout

Run 47564873877 / Artifact 15950789183:
- 14/14 archives HTTP 200; 7.741 MB; checksums verified.
- ORDER event and all five controls valid; onset +2 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +0.8205%, below threshold; no alert. 1/5 controls alert.
- Event recall 0/1; control FPR 20%.
- PUMP26 interim (CFG, SPORTFUN, ZKC, ORDER): 2/4 event recall; 1/20 controls alert (5% FPR); matched precision 66.7%. Rule is selective but currently misses half the events; continue SCRT.

### 10.104. PUMP26 SCRTUSDT holdout

Run 47564978764 / Artifact 15950419293:
- 12/12 archives HTTP 200; 5.750 MB; checksums verified.
- SCRT event and all five controls valid; onset +2 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +3.3246%, alert; 3/5 controls alert.
- Event recall 1/1; control FPR 60%; matched precision 25%.
- PUMP26 interim (CFG, SPORTFUN, ZKC, ORDER, SCRT): 3/5 event recall (60%); 4/25 controls alert (16% FPR); matched precision 42.9%. Continue GUS.

### 10.105. PUMP26 GUSDT holdout

Run 47565067895 / Artifact 15951861350:
- 16/16 archives HTTP 200; 10.042 MB; checksums verified.
- GUS event and all five controls valid; onset +34 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return -3.8664%, no alert; 1/5 controls alert.
- Event recall 0/1; control FPR 20%.
- PUMP26 interim (CFG, SPORTFUN, ZKC, ORDER, SCRT, GUS): 3/6 event recall (50%); 5/30 controls alert (16.7% FPR); matched precision 37.5%. Continue SNX.

### 10.106. PUMP26 SNXUSDT holdout

Run 47565162056 / Artifact 15951193599:
- 8/8 archives HTTP 200; 2.408 MB; checksums verified.
- SNX event and all five controls valid; onset +26 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +2.7140%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this episode.
- PUMP26 interim after 7 events: 4/7 event recall (57.1%); 5/35 controls alert (14.3% FPR); matched precision 44.4%. Continue WAXP.

### 10.107. PUMP26 WAXPUSDT holdout and final summary (2026-12-05)

Run 47565240438 / Artifact 15951452481:
- 12/12 archives HTTP 200; 16.454 MB; checksums verified.
- WAXP event and all five controls valid; onset +5 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +14.9881%, alert; 4/5 controls alert.
- Event recall 1/1; control FPR 80%; matched precision 20%.

PUMP26 final (8 valid events, 40 controls):
- Event hits 5/8 = 62.5% recall.
- Control alerts 9/40 = 22.5% control FPR.
- Matched-sample precision 5/(5+9)=35.7%.
- Compared with PUMP24 (4/4, 25% FPR) and PUMP25 (3/4, 40% FPR), the rule is variable: recall moderate and false alarms still material. Not production-ready. PUMP27 will be another independent sample with same rule and feature-blind selection.

### 10.108. PUMP27 independent replication preregistration (2026-12-05)

PUMP26 final (8 valid events, 40 controls): 5/8 event recall (62.5%), 9/40 control FPR (22.5%), matched precision 35.7%. PUMP27 repeats the same frozen rule `trailing_12h_return >= +1.15%` at 6h lead on eight new event episodes and 40 controls. No threshold tuning.

Source artifact 15701271584; filter h=24h, th=0.2, 2026 watch=true, >=5 linked controls; exclude every symbol already used in the master log, including GUSDT from PUMP26. Feature-blind SHA-256 selection key `PUMP27|symbol|event_ts`; controls ordered by `PUMP27C|symbol|event_ts|control_ts`.

| Quartile | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---|---|---:|---|---|
| Q1 | MAGMAUSDT | 7,307 | 2026-08-19 19:00 | 2026-08-09 17:00; 2026-08-09 08:00; 2026-08-10 16:00; 2026-08-09 14:00; 2026-08-11 09:00 |
| Q1 | SENTUSDT | 8,436 | 2026-04-23 21:00 | 2026-05-18 20:00; 2026-05-26 07:00; 2026-05-18 19:00; 2026-05-26 12:00; 2026-05-26 09:00 |
| Q2 | SAHARAUSDT | 11,820 | 2026-04-25 12:00 | 2026-04-04 14:00; 2026-04-04 16:00; 2026-04-04 13:00; 2026-04-05 00:00; 2026-04-04 15:00 |
| Q2 | LAUSDT | 12,327 | 2026-01-01 00:00 | 2026-01-15 02:00; 2026-03-21 12:00; 2026-01-15 04:00; 2026-01-11 00:00; 2026-03-28 00:00 |
| Q3 | COSUSDT | 18,275 | 2026-02-28 22:00 | 2026-01-19 14:00; 2026-01-31 16:00; 2026-01-19 13:00; 2026-02-13 21:00; 2026-02-06 17:00 |
| Q3 | AEROUSDT | 16,714 | 2026-01-02 21:00 | 2026-01-31 17:00; 2026-02-14 12:00; 2026-02-12 13:00; 2026-01-31 19:00; 2026-01-31 18:00 |
| Q4 | CHRUSDT | 24,840 | 2026-04-03 00:00 | 2026-06-04 01:00; 2026-06-17 18:00; 2026-06-14 20:00; 2026-06-04 02:00; 2026-06-14 21:00 |
| Q4 | ZECUSDT | 24,840 | 2026-03-16 19:00 | 2026-03-30 00:00; 2026-01-30 18:00; 2026-01-25 19:00; 2026-01-21 14:00; 2026-01-30 01:00 |

One symbol per run, offsets -1/0/+1, 50 MB gate. Aggregate only valid event episodes; replacements remain feature-blind within quartile.

### 10.109. PUMP27 MAGMAUSDT holdout

Run 47565400166 / Artifact 15950814995:
- 8/8 archives HTTP 200; 24.932 MB; checksums verified.
- MAGMA event and all five controls valid; onset +31 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +1.5619%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this episode. Continue SENTUSDT.

### 10.110. PUMP27 SENTUSDT holdout

Run 47565490618 / Artifact 15952320038:
- 9/9 archives HTTP 200; 3.973 MB; checksums verified.
- SENT event and all five controls valid; onset +44 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +8.7515%, alert; 3/5 controls alert.
- Event recall 1/1; control FPR 60%; matched precision 25%.
- PUMP27 interim (MAGMA, SENT): 2/2 event recall; 3/10 controls alert (30% FPR); matched precision 40%. Continue SAHARA.

### 10.111. PUMP27 SAHARAUSDT holdout

Run 47565569806 / Artifact 15951911671:
- 7/7 archives HTTP 200; 9.773 MB; checksums verified.
- SAHARA event and all five controls valid; onset +36 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +3.4991%, alert; 5/5 controls alert.
- Event recall 1/1; control FPR 100%; matched precision 16.7%.
- PUMP27 interim (MAGMA, SENT, SAHARA): 3/3 event recall; 8/15 controls alert (53.3% FPR); matched precision 27.3%. High false alarm rate; continue LAUSDT.

### 10.112. PUMP27 LAUSDT holdout

Run 47565641213 / Artifact 15951747589:
- 15/15 archives HTTP 200; 7.755 MB; checksums verified.
- LA event and all five controls valid; onset +0 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return -0.6540%, no alert; 0/5 controls alert.
- Event recall 0/1; control FPR 0%.
- PUMP27 interim (MAGMA, SENT, SAHARA, LA): 3/4 event recall; 8/20 controls alert (40% FPR); matched precision 27.3%. Continue COS.

### 10.113. PUMP27 COSUSDT holdout

Run 47565736621 / Artifact 15952191899:
- 15/15 archives HTTP 200; 5.151 MB; checksums verified.
- COS event and all five controls valid; onset +57 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return -3.0675%, no alert; 2/5 controls alert.
- Event recall 0/1; control FPR 40%.
- PUMP27 interim (MAGMA, SENT, SAHARA, LA, COS): 3/5 event recall (60%); 10/25 controls alert (40% FPR); matched precision 23.1%. Continue AERO.

### 10.114. PUMP27 AEROUSDT holdout

Run 47565832880 / Artifact 15951633185:
- 11/11 archives HTTP 200; 8.278 MB; checksums verified.
- AERO event and all five controls valid; onset +27 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +4.5070%, alert; 1/5 controls alert.
- Event recall 1/1; control FPR 20%; matched precision 50%.
- PUMP27 interim after six episodes: 4/6 event recall (66.7%); 11/30 controls alert (36.7% FPR); matched precision 26.7%. Continue CHR.

### 10.115. PUMP27 CHRUSDT holdout

Run 47565924213 / Artifact 15951279890:
- 12/12 archives HTTP 200; 4.996 MB; checksums verified.
- CHR event and all five controls valid; onset +37 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +3.1847%, alert; 0/5 controls alert.
- Event recall 1/1; control FPR 0%; matched precision 100% for this episode.
- PUMP27 interim after seven episodes: 5/7 event recall (71.4%); 11/35 controls alert (31.4% FPR); matched precision 31.25%. Continue final Q4 ZECUSDT.

### 10.116. PUMP27 ZEC archive-size gate; Q4 replacement selected (2026-12-05)

Run 47566024372:
- 15/15 archives HTTP 200; compressed total 124,947,836 bytes (124.948 MB), above the 50 MB cap.
- No download and no analysis. ZEC is not a signal outcome.
- Feature-blind Q4 replacement: next SHA-256-ranked unused event METISUSDT, event 2026-01-14 19:00 UTC; controls 2026-02-18 02:00, 2026-02-18 01:00, 2026-03-31 11:00, 2026-03-04 21:00, 2026-03-23 11:00 UTC. Frozen rule unchanged.

### 10.117. PUMP27 METISUSDT holdout and final summary (2026-12-05)

Run 47566139386 / Artifact 15952530467:
- 15/15 archives HTTP 200; 6.078 MB; checksums verified.
- METIS event and all five controls valid; onset +35 minutes.
- Frozen trailing-12h return >=+1.15% at 6h lead: event return +0.4267%, below threshold; no alert; 1/5 controls alert.
- Event recall 0/1; control FPR 20%.

PUMP27 final (8 valid events, 40 controls; ZEC was size-capped and replaced by METIS):
- Event hits 5/8 = 62.5% recall.
- Control alerts 12/40 = 30.0% FPR.
- Matched-sample precision 5/(5+12)=29.4%.

Across PUMP24–PUMP27 (24 valid independent event episodes, 120 matched controls):
- Event hits 17/24 = 70.8% recall.
- Control alerts 34/120 = 28.3% FPR.
- Matched-sample precision 17/(17+34)=33.3%.
- Rule variability is material: PUMP24 4/4 with 25% control FPR; PUMP25 3/4 with 40%; PUMP26 5/8 with 22.5%; PUMP27 5/8 with 30%. This is not a validated live alert system. Next, use the 24 completed episodes as a development set to test a predeclared flow-confirmation filter, then validate the frozen combined rule on a new PUMP28 sample.


### 10.118. Resume note — timed-out conversation, Sample-18 audit and current next step (2026-12-05)

Recovered after message timeout:
- Sample-18 run `47557081944` completed successfully at workflow level, but only the size-audit step ran.
- 24/24 Binance daily aggTrades archives returned HTTP 200; total compressed size `58,720,145 bytes = 58.720 MB`.
- The pre-download 50 MB cap correctly set `proceed=false`; download, checksum, and analysis steps were skipped. This is **not** a signal failure or signal result.
- Artifact `15947164894` contains only the small audit outputs. BILL/ENSO/TAKE/PROMPT remain untested in this sample; no feature statistics may be inferred.
- Sample-18 was not completed because the archive group exceeded the cap. If revisited, run one or two matched pairs per batch and aggregate pair-level results under the same frozen rules; do not alter labels or select replacements by feature values.

Current project direction is newer than this PUMP14 sample: PUMP27 has been completed and logged in 10.117. Latest aggregate PUMP24–PUMP27: 24 valid event episodes + 120 matched controls; recall 17/24=70.8%, control FPR 34/120=28.3%, matched-sample precision 33.3%. This remains development-only, not live-validated. Next work must follow the latest PUMP27 closing note: develop a flow-confirmation filter on the 24 completed episodes, predeclare its exact rule, then test the frozen combined rule on a fresh PUMP28 sample. Do not resume old PUMP14 candidate features unless explicitly requested.


### 10.119. PUMP28 filter gate — previous flow conjunction already failed; do not reuse as candidate (2026-12-05)
Review of Sections 10.77–10.81 confirms the PUMP14 Sample-22 pre-registered A-AND-B flow conjunction has already failed independently:
- 4 valid event episodes / 20 matched controls.
- A-AND-B event recall 0/4; control alert rate 3/20=15%.
- A standalone B had 4/4 event recall but 11/20=55% control alerts; standalone A 0/4 recall.
Therefore the previously proposed A-AND-B is not a valid PUMP28 flow-confirmation filter and must not be retested as if untested.

PUMP24–PUMP27's 24 episodes remain the development set for a genuinely new flow-confirmation feature. Before PUMP28:
1. Retrieve/reconstruct event and control snapshots from the completed daily aggTrades runs/artifacts; retain only data strictly available at each 6h decision time.2. Evaluate flow features against the frozen PUMP23 return alert on those 24 episodes, but do not choose a threshold from the PUMP28 holdout.
3. If no filter reduces 28.3% control FPR without materially lowering 70.8% recall, proceed with the return rule alone as a fresh frozen replication, or reject it after PUMP28. No live alert/order.

Status: Sample-18 timeout audit has been recorded in 10.118. PUMP28 has not yet been launched; no false claim of a new test run.


### 10.120. PUMP27 artifact-based exploratory flow/activity filter test (2026-12-05)
After timeout recovery, eight PUMP27 per-episode artifacts were downloaded and the stored `snapshots.csv` files combined. At 6h lead, each event snapshot was deduplicated per symbol (the event row repeats once per matched control); all 40 matched controls retained. This is a reproducible exploratory analysis on PUMP27 only (8 events / 40 controls), not the full PUMP24–PUMP27 development set.

Frozen base signal: trailing-12h return >= +1.15% at 6h lead:
- Event alerts 5/8 = 62.5% recall.
- Control alerts 12/40 = 30.0% FPR.
- Matched-sample precision 29.4%.

Tested secondary confirmation candidates against the base signal:
- **Activity acceleration** = `4 × quote_volume_3h / quote_volume_12h` (3h volume vs average 3h volume in trailing 12h). At threshold >=1.0: event hits remain 5/8; control alerts fall 12/40 to 8/40 (30% → 20% FPR); matched-sample precision becomes 5/(5+8)=38.5%.
- Trade-count acceleration >=1.0 produced the same 5/8 event hits and 8/40 control alerts.
- Taker-buy imbalance >=0 at 6h: 3/8 event hits, 5/40 control alerts (12.5% FPR); recall loss too large for the current objective.
- Rush imbalance >=0: 3/8 event hits, 8/40 controls (20% FPR).
- The previous Sample-22 rush-baseline AND taker-buy conjunction remains rejected (10.119).

Interpretation: volume/trade-count acceleration is a **candidate non-directional activity confirmation**, not proof of large-wallet/capital flow. The >=1.0 threshold was compared within this PUMP27 subset, so treat the result as exploratory and threshold-selection biased. It is not selected for PUMP28 yet. Next retrieve the remaining PUMP24–PUMP26 artifact snapshots, run the same fixed calculation on all 24 episodes, and assess whether the 5/8 recall is maintained while control FPR improves. If not, discard it. No live alerts or orders.

### 10.121. Full PUMP24–PUMP27 development-set activity-filter evaluation and PUMP28 preregistration (2026-12-05)

Artifact-based evaluation combined 24 event episodes and 120 controls from PUMP24–PUMP27. At 6h lead:
- Base return alert (trailing-12h return >=+1.15%): 17/24 events (70.8%); 34/120 controls (28.3%); matched precision 33.3%.
- Base AND activity acceleration >=1.0, defined as 4 × quote_volume_3h / quote_volume_12h: 13/24 events (54.2%); 19/120 controls (15.8%); matched precision 40.6%.
- Filtered alerts retain 13 of the 17 base-rule event hits; 4 event hits are lost. Control alerts fall by 15. This is a meaningful false-alert reduction but recall loss is material. The rule is frozen only for the PUMP28 holdout; not production-approved.
- PUMP28 sample and exact thresholds are preregistered in `research/PUMP28_VOLUME_ACTIVITY_CONFIRMATION_PLAN_2026-12-05.md`. Eight feature-blind events, 40 matched controls, two events per coverage quartile; no threshold tuning on PUMP28.
- PUMP28 has not yet been run. Next action is execute each symbol batch through the archive-size gate, beginning KITEUSDT; no live alerts/orders.

### 10.122. PUMP28 KITE batch launch failure (2026-12-05)

- PUMP28 frozen plan created: `research/PUMP28_VOLUME_ACTIVITY_CONFIRMATION_PLAN_2026-12-05.md`, commit `5a93b5ba831b4a54f2076ae597ffae1fda4b7226`.
- New isolated research workflow added: `.github/workflows/pump28-flow-confirmation.yml`; it contains only PUMP28 archive audit/download/analyzer steps and does not modify MEAFLOW strategy code.
- Push attempts: runs `47567003233` and `47567058495` both failed before creating any job (GitHub API reports empty job list; workflow name displayed as file path). No archive audit, download, or KITE analysis ran. Treat as infrastructure/workflow syntax-registration failure, not a signal outcome.
- The workflow trigger was corrected to branch-scoped push + workflow_dispatch, but GitHub still produced no job. Further diagnose workflow registration/validation before changing the frozen sample. KITE remains first batch; no replacements or feature tuning.


### 10.123. PUMP28 workflow trigger diagnosis and retry (2026-12-05)

- Verified run IDs `47567003233` and `47567058495`: both completed with failure and GitHub Actions jobs API returned `total_count=0`; no audit/download/analyzer step ran. KITE has no PUMP28 result.
- Verified workflow `.github/workflows/pump28-flow-confirmation.yml` is active in GitHub Actions and contains the `forward-validation` job. The workflow run metadata displayed the file path as its name, indicating a workflow-registration/trigger parsing issue rather than a failed analysis job.
- Found PUMP28 plan and master log are on branch `research/pump14-microstructure-sample`; the default `main` branch does not contain this research log. MEAFLOW strategy files were not changed.
- Diagnostic fix committed as `004c7c8c8037e7005326ebd1d36f16b88773af8e`: removed the push `paths` filter while keeping the branch-scoped push trigger and `workflow_dispatch`. Frozen sample, thresholds, 50,000,000-byte gate, and PUMP28 plan were unchanged.
- Next verification: inspect the run created by this commit. If GitHub again creates zero jobs, add a minimal independent workflow validation job and/or move the workflow registration to the default branch without merging PUMP research results; do not interpret any trigger failure as PUMP signal evidence.


### 10.124. PUMP28 KITE first frozen batch — correct rule evaluation (2026-12-05)

- Workflow diagnosis: runs `47567003233`, `47567058495`, `47567113044`, `47568531152`, `47568542065`, and `47568560450` had no jobs. A minimal temporary smoke workflow succeeded (`47568561746`, job `145825882019`), proving the branch push trigger itself worked. The original large inline YAML was not being converted into jobs.
- Replaced the inline workflow with a minimal job and a separate bounded Python runner. Workflow job creation and full execution succeeded: run `47568618588`, job `145826058650`.
- QA: 9/9 Binance Vision daily aggTrades archives returned HTTP 200 with Content-Length; exact total `19,419,056 bytes` (~19.419 MB), below the 50,000,000-byte cap. All downloads matched HEAD byte counts, ZIP CRC checks passed, SHA-256 manifest generated. Artifact `15953247802` (90-day retention).
- Important invalid intermediate: first successful workflow run called the PUMP14 rush-quote-share analyzer only. That run is infrastructure-successful but **not a valid PUMP28 rule result**; its rush-feature metrics are excluded from PUMP28 decisions.
- Added `research/pump28_evaluate_frozen_rule.py` and wired it into `research/pump28_kite_batch.py`. Correct evaluation uses the preregistered 360-minute lead, base trailing-12h return >= 1.15%, activity acceleration `4 * quote_volume_3h / quote_volume_12h >= 1.0`, and combined BASE AND CONFIRMATION. No thresholds or sample changed.
- Corrected run `47568797438` completed successfully. Valid sample: 1 event, 5 controls. Base: event hit 1/1; controls alerted 5/5; matched precision 1/6 = 16.7%. Combined: event hit 1/1; controls alerted 5/5; matched precision 1/6 = 16.7%. The activity confirmation did not reduce control alarms in KITE; this is a negative result for this first single-event batch, not a PUMP28 aggregate conclusion.
- Batch decision: **INCONCLUSIVE/NEGATIVE FOR KITE**, no live alert/order, no production approval. Continue the preregistered holdout without changing thresholds; next event symbol remains GENIUSUSDT.
- Cleanup: automatic push runs are now scoped to the PUMP28 workflow and its two runner/evaluator files; temporary smoke workflow removed. MEAFLOW strategy code remains untouched.


### 10.125. PUMP28 GENIUS invalid; feature-blind Q1 replacement evaluated (2026-12-05)

- GENIUSUSDT event label 2026-06-19 15:00 had a +20% crossing at 14:34, before the required label hour. Five controls were individually valid, but the event/control set is excluded under the frozen PUMP-02 label semantics; no signal metrics counted. Archive audit was 10/10, 15,350,002 bytes (~15.350 MB).
- Replacement rule followed exactly: next SHA-256 rank within Q1 from the preregistered eligible pool, without inspecting signal features. Replacement event: `我踏马来了USDT`, 2026-03-29 07:00 UTC, key `PUMP28|symbol|event_ts` hash prefix `22e9ba96c0e7` (after KITE and GENIUS ranks). Controls selected by `PUMP28C|symbol|event_ts|control_ts`: 2026-03-05 16:00, 2026-03-18 03:00, 2026-03-18 11:00, 2026-03-12 09:00, 2026-03-18 10:00 UTC.
- Replacement run `47569180125` completed successfully; 12/12 archives passed HEAD, exact compressed total 16,545,360 bytes (~16.545 MB), under the 50 MB cap; size and ZIP CRC checks passed; artifact `15953511889`.
- Valid replacement sample: event onset 2026-03-29 07:06 UTC. At 6h lead, event trailing-12h return -1.876% (base threshold not met); activity acceleration 1.2066 (confirmation met). Base and combined each hit 0/1 events; each alerted 2/5 controls (40% FPR); matched precision 0/2 = 0%. This is a valid negative episode; not a production result.
- Q1 has now supplied KITE (valid) and the hash-ranked replacement (valid); GENIUS is invalid and excluded. Next preregistered Q2 event is AINUSDT (2026-06-25 16:00 UTC) with its five controls from the frozen plan. Thresholds remain unchanged.
- Runner/workflow labels are being made symbol-neutral; no MEAFLOW strategy edits, no live alerts/orders.


### 10.126. PUMP28 AIN invalid; Q2 feature-blind replacement selected (2026-12-05)

- AINUSDT event label 2026-06-25 16:00 had a +20% prior-hour crossing at 15:03, before the label open; the event hour crossed again at 16:56. All five controls were individually valid, but the event/control set is invalid under the frozen label rule and no signal metrics count. Archive audit: 9/9, 15,556,584 bytes (~15.557 MB), under cap.
- Q2 replacement follows the frozen SHA-256 rank: PUMPBTCUSDT, event 2026-03-19 01:00 UTC, key hash prefix `1044b945e767` (next Q2 candidate after AIN and ICNT). Controls ranked by `PUMP28C|symbol|event_ts|control_ts`: 2026-03-29 15:00; 2026-03-26 03:00; 2026-03-26 15:00; 2026-03-29 23:00; 2026-01-29 15:00 UTC.
- AIN run `47569333228` completed; 9/9 archives passed, 15.557 MB. It was a label-validity failure, not a signal miss. Next run will test PUMPBTCUSDT through the same archive-size and label-validation gates.
- PUMP28 remains a frozen holdout. No feature/threshold tuning, no live alerts/orders; MEAFLOW strategy unchanged.


### 10.127. PUMP28 PUMPBTC runner syntax issue and correction (2026-12-05)

- PUMPBTCUSDT batch launch run `47569447175` failed at Python parsing before any archive HEAD or download: replacement of the PAIRS block omitted the newline before `day_of`. No PUMPBTC data was downloaded and no signal metrics exist.
- Corrected the runner boundary (`]` followed by two newlines before `def day_of`) and will rerun the same frozen PUMPBTC event/control anchors and hash-ranked controls. No sample or threshold change.


### 10.128. PUMP28 PUMPBTC Q2 replacement result; advance to ICNT (2026-12-05)

- PUMPBTCUSDT replacement batch run `47569517844` completed successfully. Archive audit 12/12; exact compressed total 5,382,324 bytes (~5.382 MB), under the cap; size and CRC verification passed.
- Valid event onset 2026-03-19 01:04 UTC. At 6h lead, trailing-12h return = -2.8094% (base false), activity acceleration = 1.1438 (confirmation true). Base-only: 0/1 event hits, 1/5 control alerts. Combined: 0/1 event hits, 0/5 control alerts. No combined alerts, so matched precision is undefined; the filter removed the one control alarm but also missed the event. Negative/selective episode, not production evidence.
- Next frozen Q2 event is ICNTUSDT (2026-08-01 03:00 UTC); five controls remain exactly as in PUMP28 plan: 2026-07-06 15:00, 2026-09-30 08:00, 2026-07-07 11:00, 2026-08-22 05:00, 2026-07-07 13:00 UTC.
- No threshold or sample tuning; continue label validation and per-symbol 50 MB gate. No live alerts/orders; MEAFLOW unchanged.


### 10.129. PUMP28 ICNT valid episode; advance to Q3 DUS (2026-12-05)

- ICNTUSDT event 2026-08-01 03:00 UTC was label-valid (event onset 03:07; controls valid). Run `47569610333` completed successfully. Archive audit 13/13; exact compressed total 6,992,328 bytes (~6.992 MB), all size/CRC checks passed.
- At 6h lead: event trailing-12h return +0.2722% (< +1.15% base threshold); activity acceleration 1.3386 (confirmation true). Base and combined both missed event (0/1); one control alerted (1/5) under both rules. Matched precision 0/(0+1)=0%. Valid negative episode.
- Next preregistered Q3 event DUSUSDT, 2026-02-19 19:00 UTC; five controls are retained exactly from the frozen plan. No threshold changes or feature tuning.


### 10.130. PUMP28 DUS valid negative episode; advance to RPLUS (2026-12-05)

- DUSUSDT event 2026-02-19 19:00 UTC was label-valid; onset 19:51. Run `47569730478` completed successfully. Archive audit 12/12; exact compressed total 6,662,834 bytes (~6.663 MB), size/CRC checks passed.
- At 6h lead: trailing-12h return -1.5936% (base false), activity acceleration 1.0151 (confirmation true). Base and combined event hits 0/1; controls 0/5 under both. No alerts; matched precision undefined. Valid negative episode.
- Next preregistered Q3 event RPLUSUSDT, 2026-01-01 17:00 UTC, with five controls from the frozen plan. Continue unchanged.


### 10.131. PUMP28 RPLUS valid episode; advance to Q4 FET (2026-12-05)

- RPLUSUSDT event 2026-01-01 17:00 UTC was label-valid; onset 17:55. Run `47569850634` completed successfully. Archive audit 16/16; exact compressed total 4,176,290 bytes (~4.176 MB), all size/CRC checks passed.
- At 6h lead: trailing-12h return +3.2933% (base true); activity acceleration 0.3586 (confirmation false). Base: 1/1 event hit, 1/5 control alerts, matched precision 50%. Combined: 0/1 event hits, 1/5 control alerts, matched precision 0%. The confirmation filter rejected a real event and did not remove the base control alert.
- Next preregistered Q4 event FETUSDT, 2026-03-13 04:00 UTC, five controls as frozen in the plan. Thresholds remain unchanged.


### 10.132. PUMP28 FET positive episode; final Q4 SUPER batch (2026-12-05)

- FETUSDT event 2026-03-13 04:00 UTC was label-valid; onset 04:05. Run `47569966269` completed successfully. Archive audit 12/12; exact compressed total 10,618,067 bytes (~10.618 MB), all size/CRC checks passed.
- At 6h lead: trailing-12h return +7.1608% (base true); activity acceleration 1.7992 (confirmation true). Base and combined: 1/1 event hit, 0/5 control alerts; matched precision 100% for this single event/5-control batch. This is a positive episode, not evidence of general deployment precision.
- Final preregistered Q4 event SUPERUSDT, 2026-04-06 11:00 UTC, with five controls from the frozen plan. After this batch, compute the full valid PUMP28 aggregate without threshold tuning.


### 10.133. PUMP28 frozen holdout final aggregate and filter decision (2026-12-05)

- Final SUPERUSDT run `47570061897` completed successfully. Archive audit 9/9; exact compressed total 5,914,646 bytes (~5.915 MB), under the 50 MB cap; all downloaded sizes and ZIP CRC checks passed.
- SUPER event 2026-04-06 11:00 UTC was valid; onset 11:28. At 6h lead, trailing-12h return +2.2129% (base true), activity acceleration 0.7380 (confirmation false). Base: 1/1 event hit, 3/5 controls; combined: 0/1 event hit, 1/5 controls. Confirmation rejected the event and reduced control alarms by two.
- Valid event episodes (8) and controls (40), in frozen order: KITE, Q1 replacement `我踏马来了USDT`, Q2 replacement PUMPBTC, ICNT, DUS, RPLUS, FET, SUPER. Invalid label sets excluded: GENIUS (prior crossing 14:34 before 15:00 label) and AIN (prior crossing 15:03 before 16:00 label). Replacements followed the next SHA-256 rank in the same coverage quartile; no signal feature was used to select them.

Final counts:

| Rule | Event hits | Control alerts | Control FPR | Matched precision |
|---|---:|---:|---:|---:|
| Base return >= +1.15% | 4/8 (50.0%) | 13/40 (32.5%) | 32.5% | 4/(4+13)=23.5% |
| Base + activity accel >= 1.0 | 2/8 (25.0%) | 10/40 (25.0%) | 25.0% | 2/(2+10)=16.7% |

- Confirmation reduced control alerts by 3/40 (7.5 percentage points), but lost 2 of 4 base event hits and halved event recall from 50.0% to 25.0%. Matched precision fell from 23.5% to 16.7%. This fails the research acceptance condition: false-alert reduction is not worth the recall/precision deterioration.
- One positive episode (FET 1/1 event and 0/5 controls) does not override the aggregate failure. PUMP28 activity-confirmation filter is **REJECTED for live use**. Do not tune thresholds on this holdout or rerun it as a development set. PUMP24–PUMP27 development metrics remain separate; PUMP28 is now completed, with no live alerts/orders.
- Infrastructure repair is complete: valid jobs now schedule; workflow is symbol-neutral; automatic pushes are scoped to PUMP28 workflow/runner/evaluator; temporary smoke workflow removed. All PUMP28 planning, invalid-label exclusions, replacements, run outcomes, and final decision recorded in this branch. MEAFLOW strategy files were not changed.


### 10.134. PUMP29 robustness-validation plan preregistered (2026-12-06)

- PUMP28 is closed; its holdout cannot be used for tuning. Its 6h return-only rule had 4/8 event hits and 13/40 controls, while the earlier PUMP23 validation was materially stronger. Treat this as evidence of possible regime/sample instability, not as a reason to alter thresholds.
- Registered PUMP29 as a larger independent replication of the fixed PUMP23 base rule: trailing-12h return >= +1.15% exactly 6h before event onset. PUMP28 activity confirmation is explicitly excluded/rejected; no threshold or confirmation tuning.
- Sample protocol: 16 event symbols (4 per hourly-coverage quartile), five linked controls each; deterministic SHA-256 selection from parent artifact 15701271584; exclude all previously used PUMP14/PUMP23/PUMP24–27/PUMP28 symbols and QA. Selection must be feature-blind. Invalid labels replaced only by next hash-ranked candidate in same stratum.
- PUMP29 plan specifies 50 MB per-symbol archive cap, HEAD-before-GET, exact byte/CRC/SHA verification, no repo data files, raw artifacts retained, no forward fill, minute onset/prior-hour label validation, and no live alerts/orders.
- Acceptance gate preregistered: recall >=60%, control FPR <=20%, and no single symbol/stratum domination; require >=12 valid events, otherwise inconclusive. Matched precision must not be represented as natural-market deployment precision.
- Status: plan only. No PUMP29 sample manifest, download, or signal result exists yet. Implementation must generate/freeze manifest from parent artifact before archive requests. The GitHub connector can commit files but cannot dispatch Actions directly; a dedicated workflow must be implemented and triggered for execution.
- MEAFLOW strategy unchanged.


### 10.135. PUMP29 source artifact availability checked (2026-12-06)

- GitHub Actions artifact listing confirms parent artifact `15701271584`, `pump02-event-controls`, remains present and unexpired; reported compressed artifact size is 668,510 bytes.
- Artifact is not a repository file and the current GitHub connector cannot download/decompress binary Actions artifacts directly. Therefore the PUMP29 sample manifest has not yet been generated; no event/control selection or signal test was run.
- Implementation path: dedicated PUMP29 Actions job should retrieve this artifact with the workflow's read-scoped `GITHUB_TOKEN`, parse the event/control JSON, apply the preregistered feature-blind filters/hash ranking, freeze the manifest, then execute bounded HEAD/download/evaluation. Do not manually choose events or reuse PUMP28.
- This is a tooling dependency, not a negative/positive signal result. No live alerts/orders; MEAFLOW unchanged.


### 10.136. PUMP29 frozen sample manifest and workflow launched (2026-12-06)

- Downloaded and inspected parent PUMP02 Actions artifact `15701271584` (668,510-byte ZIP; contains `pump02_event_controls.json`). Sample generation was feature-blind: eligible 2026 `watch=true`, `h=24h`, `th=0.2`, >=5 linked controls; exclude symbols already in the master log and explicitly exclude the non-ASCII PUMP28 replacement `我踏马来了USDT`. Coverage strata selected 4 events each, SHA-256 ranking; 16 unique events / 80 controls.
- Frozen manifest committed as `research/PUMP29_SAMPLE_MANIFEST_2026-12-06.json`. Selected events: Q1 USUSDT, STARUSDT, POWERUSDT, 4USDT; Q2 XNYUSDT, ESPORTSUSDT, BASUSDT, NOMUSDT; Q3 GUNUSDT, JELLYJELLYUSDT, ALCHUSDT, AVAAIUSDT; Q4 RONINUSDT, ONEUSDT, XAIUSDT, THEUSDT. Exact event/control timestamps and SHA-256 ranks are in the manifest.
- Added PUMP29 runner and isolated GitHub Actions workflow. The workflow retrieves parent artifact run `47056813203`, validates the frozen manifest against parent records, performs HEAD-first archive sizing with -1/0/+1 day offsets, and enforces 50 MB per-symbol plus 250 MB global cap before download. If allowed, it downloads and verifies byte sizes, ZIP CRC and SHA-256, then runs the existing label validator and evaluates the unchanged 6h / +1.15% return rule.
- Run `47572677459` scheduled with a valid job. At log time the archive gate/evaluation was still running; no PUMP29 signal result is claimed until its output artifact is inspected.
- MEAFLOW untouched; no live alerts/orders.


### 10.137. PUMP29 first HEAD gate and feature-blind archive-cap replacement (2026-12-06)

- Run `47572677459` created a valid job and completed successfully. Artifact `15954866775` contains the manifest, pairs, and HEAD audit only. Audit: 176/176 archives returned HTTP 200; total compressed size 219,527,729 bytes (219.528 MB). No archives were downloaded because NOMUSDT alone exceeded the preregistered 50 MB per-symbol cap (62,306,474 bytes). This is a data-size stop, not a signal result.
- Before any signal values were evaluated, selected the next SHA-256-ranked unused candidate in Q2 using only the archive cap: TRUTHUSDT, 2026-02-09 12:00 UTC, rank hash prefix `a3ffbff5b233`; its five controls are in the updated manifest. The size-cap replacement rule was explicitly added to the PUMP29 plan. Sample remains 16 events / 80 controls.
- Updated frozen manifest commit `d3583d3e242e6b867e08f70d25792a574b3cc0e5`. New workflow run `47572828464` is queued to HEAD-audit the replacement manifest. No PUMP29 signal result yet; no live alerts/orders; MEAFLOW untouched.


### 10.138. PUMP29 first signal batch; two invalid event labels replaced (2026-12-06)

- Run `47572828464` completed successfully; artifact `15954892355`. Parent source was validated, 173/173 archives HEAD-verified, compressed total 164,997,871 bytes (164.998 MB), all symbols under 50 MB and total under 250 MB. Downloads passed size, ZIP CRC and SHA-256 checks; 186 files in artifact (173 daily archives plus outputs/manifest).
- First signal evaluation: 14 valid events / 70 controls; fixed 6h trailing-12h return >=+1.15% hit 13/14 (92.9% recall), control alerts 32/70 (45.7% FPR), matched precision 13/(13+32)=28.9%. Recall is high but false-alert rate exceeds preregistered <=20% acceptance; do not tune threshold. This is an interim result because two event labels were invalid, not a final 16-event sample.
- Invalid labels: USUSDT had a prior crossing at 07:35 before 08:00 label; ESPORTSUSDT crossed at 16:22 before 17:00 label. Per the frozen rule, excluded without counting their signals. Feature-blind same-stratum next-hash replacements frozen: Q1 ALLOUSDT (2026-09-19 17:00), Q2 XPLUSDT (2026-05-29 04:00), with five hash-ranked controls each. Updated manifest commit `6d89ab880054f47d9375b729a7f2bc528459ea35`; new run will validate labels and evaluate replacements.
- No live alerts/orders; MEAFLOW unchanged.


### 10.139. PUMP29 final frozen replication result (2026-12-06)

- Final run `47573259612` completed successfully; artifact `15954918083`. After the two feature-blind label replacements, all 16 event labels and all 80 controls were valid. HEAD: 180/180 archives, 174,834,713 compressed bytes (174.835 MB); every symbol was below 50 MB and total below 250 MB. Downloaded data passed byte-count, ZIP CRC and SHA-256 verification.
- Frozen return rule at 6h lead: trailing-12h return >= +1.15%. Final: 15/16 event hits (93.75% recall); 37/80 control alerts (46.25% FPR); matched-sample precision 15/(15+37)=28.85%.
- Per coverage quartile: Q1 4/4 events, 9/20 controls; Q2 4/4, 10/20; Q3 3/4, 3/20; Q4 4/4, 15/20. False alerts are concentrated in Q4 (75% control FPR), showing substantial coverage/regime heterogeneity.
- Decision: recall gate >=60% passed, but preregistered control FPR <=20% failed decisively. PUMP23 return-only candidate is NOT approved for live use. Do not tune on PUMP29 or use its holdout to choose a filter. PUMP29 is closed and must remain validation-only.
- Next development step: retrieve only existing PUMP24–PUMP27 feature snapshots/artifacts (not raw archives where avoidable), develop a distinct predeclared drawdown/recovery or price-path feature on that development set, and freeze a new rule before an independent PUMP30 holdout. Already tested activity acceleration, trade-count acceleration, taker-buy/rush imbalance, and Sample-22 conjunction must not be repeated as new discoveries.
- No live alerts/orders; MEAFLOW untouched.


### 10.140. PUMP24–PUMP27 development-only relative momentum feature test (2026-12-06)

- Reused 24 existing per-episode Actions artifacts (PUMP24–PUMP27); total artifact ZIPs downloaded 211,745,067 bytes (~211.745 MB). Extracted only snapshot and pair-validation CSVs; no raw market archives were added to the repo. Combined 24 valid events / 120 controls, 6h decision rows, events deduplicated.
- Base return rule: 17/24 event hits (70.8%), 34/120 controls (28.3%). New relative momentum candidate `return_3h < 0.5 * return_12h` AND base: 15/24 (62.5%) events, 23/120 (19.2%) controls, matched precision 39.5%. Retains 15/17 base hits, removes 11/34 base control alerts. Feature selected on development data only; PUMP29 return3h values were not inspected or used.
- Exploratory comparison: base AND return3h>=0 gave 11/24 events, 26/120 controls; base AND return3h<0 gave 6/24, 8/120. Both rejected for low recall. No threshold or feature tuning will occur on PUMP30.
- Candidate shows batch heterogeneity: PUMP24 4/4 events, 3/20 controls; PUMP25 3/4, 6/20; PUMP26 5/8, 8/40; PUMP27 3/8, 6/40. PUMP30 will be the independent validation.
- No live alerts/orders; MEAFLOW unchanged.


## Final PUMP30 result (2026-12-06)

Correct evaluator run `47574140831`, artifact `15955990634`: HEAD 133/133, 104,595,336 compressed bytes (104.595 MB), all per-symbol/global caps passed; downloaded data verified. Two invalid event labels (龙虾USDT prior crossing 21:55 before 22:00; SPKUSDT prior crossing 16:04 before 17:00) were excluded. Final valid sample: 10 events / 50 controls.

- Base: 7/10 event hits (70.0%), 16/50 controls (32.0% FPR).
- Frozen relative-momentum candidate: 7/10 (70.0%), 11/50 (22.0% FPR), matched precision 38.9%. It removed 5/16 base control alerts without losing a base event hit, but missed the <=20% FPR gate by 2 percentage points. Quartiles: Q1 1/2 events, 1/10 controls; Q2 2/2, 4/10 (40%); Q3 2/3, 5/15 (33.3%); Q4 2/3, 1/15 (6.7%). Candidate not approved for live use; PUMP30 is closed and no threshold was changed.
- Duplicate run `47574118733` used the initial base-only evaluator before the candidate code update; it is not the candidate result. Correct candidate run is `47574140831`. Minor reporting defect: gate_summary still printed PUMP29's 16/80 sample labels, but manifest/pairs and final valid counts were 12/60 selected, 10/50 valid; signal metrics above use the actual validated rows.


### 10.141. PUMP31 18h recovery-from-low candidate preregistered (2026-12-06)

- Development-only price-path reconstruction from PUMP24–PUMP27 raw aggTrades artifacts: 144 decision windows (24 events + 120 controls), trailing 18h high/low and last trade <= decision. No PUMP29/PUMP30 recovery feature values were used.
- New candidate selected on PUMP24–PUMP27: BASE `return_12h>=+1.15%` AND `recovery_18h_from_low>=4.0%`. Development: 16/24 event hits (66.7%), 20/120 controls (16.7% FPR), matched precision 44.4%; base 17/24 and 34/120. Threshold 4.0% fixed before PUMP31.
- PUMP31 is a separate 2025 event population: 16 event symbols / 80 controls, four per coverage quartile, SHA-256 feature-blind selection; excludes previously used PUMP14/PUMP23–PUMP30 symbols. Manifest `research/PUMP31_SAMPLE_MANIFEST_2026-12-06.json`; exact anchors frozen.
- Runner/workflow added: `research/pump31_runner.py`, `.github/workflows/pump31-18h-recovery.yml`. Workflow run `47574940232` is in progress. Data gate 50 MB per symbol / 250 MB total; 18h recovery calculated from raw trades with <=10m first/last gap, no forward fill. No live alerts/orders; MEAFLOW untouched.


### 10.142. PUMP31 final 18h recovery validation result (2026-12-06)

- Run `47574940232`, artifact `15956126056`: 180/180 archive HEADs, compressed total 173,093,208 bytes (173.093 MB); all per-symbol/global caps passed; download size, ZIP CRC and SHA-256 verified. Sample was 16 events / 80 controls, 2025 event population.
- Four event labels invalid by the PUMP-02 prior-hour crossing rule (FHE, RED, COOKIE, DF); 20 event/control pairs excluded. Final valid sample 12 events / 60 controls; no 18h feature windows missing and no >10m trade gaps.
- Base: 10/12 event hits (83.3%), 18/60 controls (30.0% FPR). Frozen recovery candidate `BASE AND recovery_18h_from_low>=4.0%`: 10/12 (83.3%), 13/60 (21.7% FPR), matched precision 43.5%. It removed 5/18 base control alerts without losing event hits, but missed the <=20% FPR gate by 1.7 pp; not live-approved.
- Quartiles: Q1 2/3 events, 2/15 controls (13.3%); Q2 2/2, 7/10 (70.0%); Q3 2/3, 4/15 (26.7%); Q4 4/4, 0/20. Strong coverage/regime heterogeneity; Q2 fails the <=40% quartile robustness gate.
- PUMP31 closed. Do not tune the 4% recovery threshold on this holdout. No live alerts/orders; MEAFLOW untouched.


### 10.143. PUMP32 combined price-path rule preregistered (2026-12-06)

- PUMP24–PUMP27 development comparison: BASE AND relative 3h/12h momentum AND 18h recovery-from-low >=3.0% produced 15/24 event hits (62.5%), 20/120 controls (16.7% FPR), matched precision 42.9%. Base was 17/24 and 34/120; relative-only 15/24,23/120; recovery-only at 4% 16/24,20/120. The combined 3% recovery threshold was selected only on the development set; no PUMP30/PUMP31 signal features were used to tune it.
- Frozen PUMP32 2025 event sample: 16 symbols / 80 controls, four events per coverage quartile, feature-blind SHA-256 selection; exclude all prior PUMP14/PUMP23–PUMP31 symbols. Manifest `research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json`.
- Added `research/pump32_runner.py` and `.github/workflows/pump32-combined-pricepath.yml`. Workflow `47575576826` is in progress. It uses HEAD-before-GET, 50 MB per-symbol / 250 MB total caps, raw 18h recovery computation with <=10m trade-gap quality check, no forward fill, and no live alerts/orders.
- PUMP31 result is recorded in 10.142: 12 valid events/60 controls, recovery-only 10/12 hits and 13/60 controls; FPR 21.7%, with Q2 70% control FPR. Not live-approved. PUMP32 is a fresh symbol holdout for the new conjunction; no threshold tuning on PUMP32.


### 10.144. Continuity checkpoint requested by user (2026-12-06)

- Confirmed the canonical `research/PUMP_MASTER_LOG.md` contains the PUMP29 final rejection (10.139), PUMP24–PUMP27 development-only relative momentum experiment (10.140), PUMP30 independent validation final result (section “Final PUMP30 result”), PUMP31 preregistration and final result (10.141–10.142), and PUMP32 preregistration (10.143). These are in the research branch `research/pump14-microstructure-sample`; not merged to default main.
- PUMP30: correct candidate run `47574140831`, artifact `15955990634`; 10 valid events / 50 controls, candidate 7/10 hits, 11/50 control alerts (22.0% FPR), fails <=20% gate; closed, not live-approved.
- PUMP31: run `47574940232`, artifact `15956126056`; 12 valid events / 60 controls, candidate 10/12 hits, 13/60 controls (21.7% FPR), and Q2 control FPR 70%; fails overall and quartile gates; closed, not live-approved.
- PUMP32: frozen combined price-path validation run `47575576826` is still in progress at checkpoint. Do not interpret preliminary values or change its thresholds. When it completes, record its final validated event/control counts, metrics, invalid labels, data-size audit, and decision in this same registry.
- No live alerts/orders; MEAFLOW main strategy remains untouched.



### 10.145. PUMP32 final independent combined price-path validation (2026-12-06)

- Frozen workflow run [47575576826](https://github.com/MeaAi/mea/actions/runs/47575576826) completed successfully; artifact `15955804299`. Frozen sample manifest: `research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json`. No threshold or feature tuning was performed on this holdout.
- HEAD archive gate: 167/167 requested archives accessible; exact compressed total 162,062,299 bytes (162.062 MB), below the preregistered 250 MB global cap and 50 MB per-symbol cap. Artifact includes the data QA/results and raw downloaded archives; repository raw-data files were not added.
- Label validation: 16 frozen event anchors / 80 controls planned. Two event labels were invalid under the prior-crossing rule and excluded, along with their 10 paired control rows: VVVUSDT, event label 2025-03-11 18:00 UTC (prior crossing 17:37); TNSRUSDT, 2025-05-08 23:00 UTC (prior crossing 22:36). Final valid set: 14 events / 70 controls; feature missing 0 events and 0 controls.
- Frozen candidate: base trailing-12h return >= +1.15% at 6h lead AND return_3h < 0.5 * return_12h AND recovery_18h_from_low >= 3.0%.
- Final candidate: 8/14 event hits (57.1% recall); 11/70 control alerts (15.7% FPR); matched-sample precision 8/(8+11)=42.1%. Base alone: 10/14 event hits (71.4%), 23/70 controls (32.9% FPR). Candidate removed 12/23 base control alerts but lost 2/10 base event hits.
- Quartiles (candidate event hits / valid events; control alerts / valid controls): Q1 1/4 and 1/20 (5.0%); Q2 2/3 and 1/15 (6.7%); Q3 4/4 and 5/20 (25.0%); Q4 1/3 and 4/15 (26.7%). Signal coverage and false-alert behavior are not robust across strata.
- Auxiliary frozen price-path diagnostics: primary paired feature positive in 41/70 pairs, median paired difference +0.00830; secondary positive in 40/70, median +0.00779. These are paired descriptive differences, not evidence of deployment-ready prediction.
- Decision: **FAIL / NOT LIVE-APPROVED.** Although aggregate control FPR is below 20%, candidate recall is below the preregistered 60% gate and Q3/Q4 control FPR exceeds 20%; it also loses 2 base event hits. PUMP32 is closed as a validation holdout. Do not tune this sample or use it as development data. No live alerts/orders.
- Next research step must be a genuinely new, development-only hypothesis or an explicit decision to stop this price-path family; do not continue adjusting the 3% recovery threshold against PUMP32. MEAFLOW72 main strategy and default branch remain untouched.



### 10.146. PUMP33 18h price-range confirmation preregistered and launched (2026-12-06)

- User clarified to continue the latest price-path work, not restart the already-tested Telegram target-coin research. PUMP32 remains a closed holdout; no PUMP32 signal values were used to select this feature or threshold.
- Reused existing PUMP24–PUMP27 development data (24 event symbols / 120 controls, 6h decision point). Frozen base+relative rule: `return_12h >= +1.15%` AND `return_3h < 0.5 * return_12h`. Development baseline for this rule: 15/24 event hits (62.5%), 23/120 control alerts (19.2%).
- New development-only feature: 18h price range `max(price)/min(price)-1`. Frozen confirmation: `range_18h >= 6.0%`. On PUMP24–PUMP27 development rows, base+relative+range>=6% yielded 15/24 events (62.5%) and 14/120 controls (11.7%); compared with relative-only, it removed 9 control alerts without reducing event hits. This is exploratory development performance, not independent validation; threshold 6% is now frozen.
- Independent sample manifest committed: `research/PUMP33_SAMPLE_MANIFEST_2026-12-06.json`. Feature-blind selection from previously unused 2024–2025 event symbols after excluding earlier research symbols including PUMP32; 14 unique events / 70 hash-ranked controls. Coverage strata are 3/4/3/4 events (Q1–Q4). No signal values used in selection. Minimum valid event count is 12; if label validation leaves fewer, result is inconclusive. No feature-based replacements.
- Runner/workflow committed: `research/pump33_runner.py`, `.github/workflows/pump33-range-confirmation.yml`. Uses the PUMP-02 label validator, HEAD-before-GET, 50 MB per-symbol / 250 MB total caps, size and ZIP CRC verification, SHA-256 manifest, and an 18h raw-trade range window requiring first/last trade gaps <=10m (no forward fill). Candidate is exactly base AND relative momentum AND 18h range>=6%; no extra threshold tuning. No live alerts/orders.
- Run `47577403605` started on push; job is currently evaluating the frozen sample. Record final label-valid counts, archive audit, candidate metrics, quartile robustness and pass/fail/inconclusive decision only after artifact inspection.
- PUMP32 remains closed and untouched; no PUMP33 result is claimed yet. MEAFLOW72 main strategy and default branch unchanged.

### 10.147. PUMP33 bağımsız 18h fiyat-aralığı doğrulaması — FAIL (2026-12-06)

- Ön kayıtlı workflow run [47577403605](https://github.com/MeaAi/mea/actions/runs/47577403605) başarıyla tamamlandı; job 145853769498, artifact 15956697634 (pump33-range-confirmation-validation, 184.607 MB). Artifact SHA-256: bfad09d820f455add3af8b53244ac49b57c2944fd98ba769f6a1fcae26ad0d06.
- Örneklem manifesti 14 olay / 70 kontrol idi. Label doğrulamasında SONICUSDT (2025-04-08 06:00 UTC; önceki eşik geçişi 05:00) ve EIGENUSDT (2025-04-23 05:00 UTC; önceki geçiş 04:58) olayları geçersiz bulundu; ön kayıt kuralı gereği bu iki olayla ilişkili 10 kontrol satırı da çıkarıldı. Nihai geçerli örneklem: 12 olay / 60 kontrol. Eksik 18h özellik penceresi: 0 olay / 0 kontrol.
- Veri kapısı: 153/153 arşiv HEAD başarılı; toplam sıkıştırılmış arşiv boyutu 184,304,730 byte (~184.305 MB). Sembol başına 50 MB ve toplam 250 MB sınırları sağlandı; indirilen arşivler boyut/CRC/SHA kontrollerinden geçti.
- Dondurulmuş aday: return_12h >= +1.15% AND return_3h < 0.5 * return_12h AND range_18h >= 6.0%.
- Nihai aday sonucu: 5/12 olay yakalama (%41.7 recall); 15/60 kontrol alarmı (%25.0 FPR); eşleştirilmiş örneklem precision %25.0. Karşılaştırma için yalnızca base+relative momentum: 6/12 olay ve 15/60 kontrol. Range filtresi bağımsız örneklemde tek bir kontrol alarmını dahi azaltmadı ve bir olay isabetini kaybettirdi.
- Coverage quartile: Q1 0/3 olay, 3/15 kontrol (%20.0); Q2 1/3, 4/15 (%26.7); Q3 1/2, 5/10 (%50.0); Q4 3/4, 3/20 (%15.0). Q3 belirgin zayıf; genel davranış tabakalar arasında istikrarlı değil.
- Ön kayıtlı kapı: en az 12 geçerli olay sağlandı; ancak recall >=60% ve kontrol FPR <=20% şartlarının ikisi de başarısız. Karar: FAIL / NOT LIVE-APPROVED. PUMP33 kapatıldı. PUMP33 holdout üzerinde eşik değiştirme veya yeni filtre seçme yapılmayacak.
- Geliştirme verisindeki 15/24 olay ve 14/120 kontrol sonucu bağımsız doğrulamada tekrarlanmadı; bu geliştirme metriği artık yalnızca keşif sonucu olarak kalır. PUMP33 sinyal değerleri yeni özellik/eşik ayarlamak için geliştirme verisi gibi kullanılmayacak.
- Sonraki adım: PUMP24–PUMP27 geliştirme verisinde, daha önce denenmiş flow/imbalance/acceleration hipotezlerini tekrarlamadan yeni bir hipotez geliştirmek; yeni örneklemden önce kuralı ve kabul kapılarını ön kayıtla dondurmak. PUMP32 ve PUMP33 holdout'ları kapalı kalacak. Canlı uyarı/emir yok; MEAFLOW72 ana stratejisi ve varsayılan dalı değişmedi.

### 10.148. PUMP24–PUMP27 geliştirme verisinde 18h kapanış-konumu taraması (2026-12-06)

- PUMP33 bağımsız holdout'u kapatıldıktan sonra yalnızca mevcut PUMP24–PUMP27 geliştirme tablosu kullanıldı; PUMP30–PUMP33 sinyal değerleri bu taramaya dahil edilmedi. Olay satırları sembol+event_onset bazında tekilleştirildi: 24 olay / 120 kontrol.
- Yeni tanımlayıcı: 18h kapanış konumu = (son fiyat - 18h minimum fiyat) / (18h maksimum fiyat - 18h minimum fiyat). Bu, aralık genişliğinden farklı olarak karar anındaki fiyatın gözlenen 18h aralığının hangi bölümünde kaldığını ölçer.
- Önceki base+relative kuralı referansı: 15/24 olay (%62.5), 23/120 kontrol (%19.2 FPR). Kapanış konumu >=0.50 eklenince 15/24 olay (%62.5), 22/120 kontrol (%18.3 FPR); yalnızca 1 kontrol alarmı azaldı, olay yakalama artmadı.
- Kapanış konumu >=0.60 eklenince 13/24 olay (%54.2), 16/120 kontrol (%13.3 FPR); yanlış alarm azalması karşılığında olay recall kabul eşiğinin altına indi. Daha yüksek eşikler recall kaybını büyütüyor.
- Karar: **NO PROMOTION / ZAYIF AYRIŞTIRMA.** 0.50 eşiği pratik olarak anlamlı bir iyileşme sağlamadı; bağımsız holdout'a taşınacak aday olarak dondurulmadı. 0.60 ve üstü eşikler recall kapısını karşılamadı. Bu sonuç yalnızca geliştirme keşfidir; OOS doğrulama değildir.
- Fiyat-yolu ailesinde şimdiye kadar göreli momentum, 18h recovery, 18h range ve kapanış-konumu denendi; PUMP32/PUMP33 holdout'ları kapalıdır. Yeni aşamada aynı özet fiyat ölçülerini yeniden eşikleyerek aramak yerine, ham 1m yol verisi mevcutsa path efficiency / yükseliş sürekliliği gibi önceden tanımlı farklı bir ölçü için veri kapsamı ve indirme maliyeti önce denetlenecek. MEAFLOW72 değişmedi; canlı uyarı/emir yok.

### 10.149. PUMP24–PUMP27 ham 1m fiyat-yolu sürekliliği taraması (2026-12-06)
- PUMP24–PUMP27 geliştirme örnekleminin 24 episode artifact'i yeniden kullanıldı; toplam artifact ZIP boyutu yaklaşık 211.7 MB. 24 sembol için 14,647,752 aggTrade satırı çözümlendi. Yeni piyasa arşivi indirilmedi; GitHub Actions artifact'leri kullanıldı.
- Her olay ve eşleştirilmiş kontrol için karar anından geriye 18 saatlik trade verisinden, UTC dakika son işlem fiyatı serisi üretildi. Forward-fill yapılmadı. 24/24 olay ve 120/120 kontrol penceresi mevcut; pencere başı/sonu boşluğu en fazla 1 dakika, ardışık gözlenen dakika kapanışları arasındaki en büyük boşluk 6 dakika.
- Yeni özellikler: 18h path efficiency = |net log return| / toplam mutlak ardışık dakika log getirileri; directional efficiency; pozitif dakika getiri payı; en uzun kesintisiz pozitif getiri koşusunun pencere uzunluğuna oranı. Referans kural base+relative momentum: 15/24 olay (%62.5), 23/120 kontrol (%19.2 FPR).
- Path-efficiency taraması: eşik >=0.02, 14/24 olay (%58.3) ve 20/120 kontrol (%16.7); recall kapısını kaçırdı. >=0.05, 7/24 ve 12/120; recall çok düşük. Olaylarda base+relative alt grubunun medyan path efficiency değeri 0.0498, kontrollerde 0.0566; ayrıştırıcı üstünlük göstermedi.
- Pozitif dakika payı taraması: >=0.48, 15/24 olay ve 22/120 kontrol; yalnızca bir kontrol alarmı azaldı. >=0.50, 14/24 olay (%58.3) ve 18/120 kontrol (%15.0); recall kapısını kaçırdı. Daha yüksek eşikler recall'ı hızla düşürdü. En uzun pozitif koşu oranı da kabul edilebilir recall ile anlamlı kontrol azalması üretmedi.
- Karar: **NO PROMOTION / ZAYIF AYRIŞTIRMA.** Ham 1m path efficiency ve basit pozitif-dakika sürekliliği, mevcut base+relative sinyaline pratik bir iyileştirme katmadı; bağımsız holdout için yeni aday dondurulmadı. Bu yalnızca geliştirme taramasıdır; OOS iddiası değildir.
- Veri/özellik çıktıları yerel analiz içindir; ham ZIP'ler repo'ya eklenmedi. PUMP32/PUMP33 holdout'ları kapalı ve değiştirilemez. Bir sonraki hipotez, yalnızca aynı 18h fiyat serisini farklı eşiklerle taramak yerine, karar anındaki likidite rejimi/işlem yapılabilirlik koşulunu fiyat-yolu ile birleştiren, önceden tanımlı ve daha önce denenmemiş bir ölçü olmalı. MEAFLOW72 değişmedi; canlı uyarı/emir yok.

### 10.150. PUMP32 iyileştirme isteği — geçmiş deney karşılaştırması ve güvenli geliştirme yolu (2026-12-06)

- Kullanıcı talimatı: Her yeni hipotez, testten önce bu ana defterdeki eski deneylerle karşılaştırılacak; PUMP32 kuralını iyileştirebilecek yeni eklemeler araştırılacak; tüm işler bu tek deftere kaydedilecek.
- Ana kayıt defteri 1–10.149 ve özellikle 10.120–10.149 aralığı yeniden tarandı. Tekrar edilmeyecek/yeniden adlandırılmayacak aileler: OBI/OFI ve taker/whale imbalance; CVD/flow/absorption; trade/volume acceleration ve rush; spread/depth/liquidity/tradability; volatility regime; 18h recovery, 18h range, close-location, path efficiency, positive-minute share ve longest positive run.
- PUMP32'nin bağımsız holdout sonucu 10.145'te sabit: 14 olay / 70 kontrol; 8/14 recall (%57,1), 11/70 FPR (%15,7), matched precision %42,1. Q3 FPR %25,0 ve Q4 FPR %26,7. PUMP32, eşik/özellik seçimi için kapalı holdout olarak kalacak; bu veride hiçbir yeni filtre denenmeyecek.
- OI/funding/premium ve futures-spot basis geçmişi 9. bölümde daha önce incelendi: HEAD metadata erişimi görülmüş olsa da OI metrics şeması, birim, zaman etiketi ve ilk yayınlanma gecikmesi doğrulanmadığı için nokta-zamanlı tahmin özelliği olarak BLOCKED. Bu aile, sırf PUMP32'yi iyileştirmek için doğrudan modele eklenmeyecek.
- Fiyat-yolu geliştirme seti PUMP24–PUMP27 üzerinde daha önce test edilen ayrı doğrulamalar: relative momentum (10.140), 18h recovery (10.141–10.142), recovery ile relative momentum kesişimi (10.143–10.145), 18h range (10.146–10.147), close-location (10.148), ham 1m path efficiency/süreklilik (10.149). Bunların bağımsız PUMP30–PUMP33 sonuçları başarısız/kararsız; PUMP32 ve PUMP33 kapalı.
- Yeni ve henüz test edilmemiş tek mantık hipotezi (özellik/threshold icat etmeden): iki-yollu geri çağırma kuralı — `BASE AND (RELATIVE_MOMENTUM OR RECOVERY_18H)`; burada BASE=`return_12h >= +1.15%`, RELATIVE=`return_3h < 0.5*return_12h`, RECOVERY=`recovery_18h_from_low >= 3.0%`. Bu, daha önce tek tek ve AND kesişimi test edilen onayları OR ile birleştirerek katı birleşik kuralın kaçırdığı olayları geri kazanıp kazanmadığını ölçer. Bu henüz deney sonucu değildir; aynı girdilerin yeni Boolean bileşimidir.- Ön kayıtlı değerlendirme yolu: yalnızca PUMP24–PUMP27 geliştirme verisinde bu tek kuralı hesapla; BASE, BASE+RELATIVE, BASE+RECOVERY ve BASE+RELATIVE+RECOVERY karşılaştırmalarını aynı 24 olay/120 kontrol satırında raporla. Eşik taraması yapılmayacak. Olay recall artışıyla birlikte FPR ve her PUMP24/25/26/27 alt grubu raporlanacak. Geliştirme sonucu kabul kapılarını karşılamazsa hipotez reddedilecek; PUMP32/PUMP33 verileri açılmayacak.
- Geliştirme sonucu yeterliyse kural PUMP34 için dondurulup daha önce kullanılmamış sembollerden feature-blind örneklemde bağımsız doğrulanacak. Kabul kapıları: en az 12 geçerli olay; recall >=60%; toplam kontrol FPR <=20%; her coverage quartile kontrol FPR <=40%; tek bir episode/stratum sonucu domine etmemeli.
- Bu kayıt anında OR-kuralı henüz hesaplanmadı; artifact'ler bu çalışma turunda yeniden indirilmedi. Yeni piyasa verisi indirilmedi. Canlı alarm/emir yok. MEAFLOW72 ana stratejisi ve varsayılan dalı değişmedi.


### 10.151. PUMP32 OR-kurtarma hipotezi sonucu ve tek yeni geliştirme testi ön kaydı (2026-12-06)

- 10.150'de ön kaydı yapılan `BASE AND (RELATIVE OR RECOVERY_18H)` kuralı, PUMP24–PUMP27'nin 24 olay / 120 kontrol geliştirme verisinde hesaplandı. Sabit eşikler: BASE `return_12h >= +1.15%`; RELATIVE `return_3h < 0.5*return_12h`; RECOVERY `recovery_18h_from_low >= 3.0%`.
- Hesap QA'sı: aynı artefaktlardan BASE sonucu 17/24 olay ve 34/120 kontrol; BASE+RELATIVE 15/24 ve 23/120; BASE+RELATIVE+RECOVERY 15/24 ve 20/120; BASE+RECOVERY(4%) 16/24 ve 20/120 çıktı. Bunlar 10.121, 10.140–10.145 kayıtlarındaki önceki geliştirme sonuçlarını aynen yeniden üretti. Böylece snapshot eşlemesi ve 6h karar zamanı doğrulandı.
- Yeni OR kuralı: 17/24 olay (%70,8) ve 33/120 kontrol (%27,5); matched precision 17/(17+33)=%34,0. PUMP32 geliştirme kuralına (15/24; 20/120; precision %42,9) göre iki ek olay yakaladı ama 13 ek yanlış alarm üretti. FPR kabul kapısı %20'yi aştığı için **REDDEDİLDİ**; PUMP32 holdout'a dokunulmadı.
- Sonraki tek, önceden tanımlanmış geliştirme hipotezi: `BASE AND (RELATIVE OR RECOVERY_18H) AND RANGE_18H >= 6%`. RANGE_18H, karar anından önceki 18 saatte `(max_trade_price - min_trade_price) / min_trade_price` olarak tanımlanır. Eşik %6, PUMP33 geliştirme denemesinde daha önce kullanılan sabit eştir; yeni eşik taraması yapılmayacak.
- Gerekçe: RANGE_18H, BASE+RELATIVE ile daha önce 15/24 olay ve 14/120 kontrol sonucunu vermişti (10.146–10.147). Bu yeni kombinasyon, OR-kuralının geri kazandığı olayları korurken yüksek fiyat aralığı olmayan gürültülü sinyalleri eleme olasılığını sınar. Bu, aynı bileşenlerin yeni Boolean bileşimidir; bağımsız doğrulama değildir.
- Test yalnızca PUMP24–PUMP27 geliştirme artefaktlarından yapılacak. Ham aggTrades 18h penceresinden min/max/son fiyat hesaplanacak; yetersiz pencere kapsaması olan satırlar işaretlenecek. Tüm karşılaştırmalar aynı geçerli satır kümesinde raporlanacak; eksik satır sessizce doldurulmayacak. Başarı koşulu recall >=60%, FPR <=20%; dört PUMP24–27 alt grubu ayrıca raporlanacak. Başarırsa kural PUMP34 için dondurulur; PUMP32/PUMP33 holdout'ları açılmaz.
- Bu kayıt anında yeni RANGE_18H birleşimi henüz hesaplanmadı. Yeni piyasa verisi indirilmedi; mevcut 24 artefakt kullanılıyor. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.152. PUMP24–PUMP27 geliştirme verisinde OR + 18h range kurtarma testi (2026-12-06)

- Ön kayıtlı kural 10.151'e göre, 24 mevcut episode artifact'i ve 24 olay / 120 kontrol üzerinde test edildi. 18h range `(max_trade_price/min_trade_price)-1`; karar anından geriye 18h ham aggTrades penceresinden hesaplandı. 24/24 olay ve 120/120 kontrol için 18h pencere başlangıcı kapsandı; yeni piyasa verisi indirilmedi. Artifact ZIP'leri mevcut GitHub Actions çıktılarıydı (toplam yaklaşık 211.745 MB); repo'ya ham veri eklenmedi.
- Önceki geliştirme kurallarının aynı satırlarda yeniden üretimi: BASE 17/24,34/120; BASE+RELATIVE 15/24,23/120; BASE+RELATIVE+RECOVERY>=3% (PUMP32 geliştirme kuralı) 15/24,20/120; BASE+RELATIVE+RANGE>=6% (PUMP33 geliştirme kuralı) 15/24,14/120.
- Ön kayıtlı yeni birleşim `BASE AND (RELATIVE OR RECOVERY>=3%) AND RANGE>=6%`: 16/24 olay (%66.7 recall), 21/120 kontrol (%17.5 FPR), matched precision 16/(16+21)=%43.2. PUMP32 geliştirme kuralına göre +1 olay isabeti ve +1 kontrol alarmı; precision farkı küçük (+0.3 puan). Bu, sınırlı geliştirme iyileşmesidir; büyük veya kanıtlanmış bir sıçrama değildir.
- PUMP24–PUMP27 alt grupları (olay isabeti / olay sayısı; kontrol alarmı / kontrol sayısı): PUMP24 4/4 ve 3/20 (%15 FPR); PUMP25 3/4 ve 4/20 (%20); PUMP26 5/8 ve 4/40 (%10); PUMP27 4/8 ve 10/40 (%25). PUMP27 zayıflığı devam ediyor; bu nedenle grup tutarlılığı kusursuz değil.
- Ön kayıtlı toplam geliştirme kapıları recall >=60% ve FPR <=20% sağlandı. Kural **PUMP34 için aday olarak dondurulabilir**, ancak PUMP33'te range filtresinin bağımsız doğrulaması başarısız olduğundan beklenti temkinli tutulmalı. Bu yeni OR+RANGE birleşimi, PUMP33'teki BASE+RELATIVE+RANGE kuralıyla aynı değildir; fakat bağımsız örneklemde yeniden sınanmadan canlıya uygun sayılamaz.
- PUMP32 ve PUMP33 holdout'ları kapalı kaldı; hiçbir değerleri geliştirmede kullanılmadı. Yeni OR hipotezi (10.151) reddedilmişti; bu test, önceden kaydedilen OR+RANGE bileşimidir. Hiçbir eşik taraması yapılmadı. Canlı alarm/emir yok; MEAFLOW72 ana stratejisi ve varsayılan dalı değişmedi.


### 10.153. PUMP34 bağımsız doğrulama örneklemi için kontrol-kapsamı düzeltmesi — ön kayıt (2026-12-06)

- PUMP34 için önceki PUMP29–PUMP33 kontrol filtresi aynen korunarak örneklem uygunluğu denetlendi: olay h=24h, th=0.2, watch=true; her olay için beş kontrolün de watch=true olması şartı. Önceden kullanılan tüm semboller dışlandıktan sonra bu katı koşulda yeni ve bağımsız 12+ olaylık örneklem kalmadı (2026'da yalnızca üç; 2025'te iki uygun sembol). Bu bir sinyal sonucu değil, örneklem bulunabilirliği engelidir.
- Bu nedenle PUMP34 için açıkça farklı ve daha geniş kontrol evreni ön kaydedildi: olaylar yine h=24h, th=0.2, watch=true; kontroller ise PUMP02 parent artefaktındaki aynı sembol/çeyrek, drawdown ve quote-volume eşleştirmeli beş non-event kontrol arasından seçilecek, kontrolün kendi watch bayrağı true/false olmasına bakılmayacak. Bu, kontrol evrenini genişletir; PUMP32'nin yalnızca watch-positive kontrollerle hesaplanan FPR'siyle doğrudan birebir kıyaslanamaz.
- Bu farkı görünür tutmak için PUMP34 raporu üç kontrol oranı verecek: tüm 80 kontrol üzerinde genel FPR; watch=true kontrol altkümesinde FPR; watch=false kontrol altkümesinde FPR. Böylece PUMP29–PUMP33 ile kıyaslanabilir watch-positive kontrol oranı da kaybolmayacak.
- Aday kural değişmeyecek: BASE AND (RELATIVE OR RECOVERY_18H>=3%) AND RANGE_18H>=6%; BASE return_12h>=+1.15%, RELATIVE return_3h<0.5*return_12h, RECOVERY son 18h dipten toparlanma, RANGE max/min-1. Eşik taraması yapılmayacak.
- Örneklem: 2026 olay popülasyonu; tüm ana defterde/önceki manifestlerde geçen semboller dışarıda; yalnızca daha önce kullanılmamış semboller; hourly coverage satır sayısına göre uygun unseen semboller dört quartile ayrılacak; her quartile'den dört sembol, toplam 16 olay / 80 kontrol. Olay seçimi SHA-256 PUMP34|symbol|event_ts; kontroller PUMP34C|symbol|event_ts|control_ts ile hash-rank; seçim feature-blind.
- PUMP02 parent artifact 15701271584 zaten mevcut; yalnızca bu küçük artefakt yeniden kullanılacak. Önce 50 MB/sembol ve 250 MB toplam HEAD boyut kapısı çalışacak; kapı aşılırsa veri indirme yapılmayacak. Label doğrulaması geçersiz olay ve onun beş kontrolünü birlikte çıkaracak; feature-based replacement yok. En az 12 geçerli olay şartı.
- Kabul kapıları: recall >=60%, genel kontrol FPR <=20%; ayrıca watch-positive ve watch-negative kontrol FPR ayrı raporlanacak; coverage quartile FPR <=40% ve tek bir sembol/stratum dominasyonu olmamalı. Matched precision doğal piyasa precision'ı olarak sunulmayacak.
- PUMP32/PUMP33 holdout'ları kapalı kalacak; geliştirme veya eşik seçimi için kullanılmayacak. Bu kayıt anında PUMP34 manifesti henüz oluşturulmadı, sinyal özelliği hesaplanmadı ve yeni piyasa arşivi indirilmedi. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.154. PUMP34 örneklemi donduruldu ve izole runner eklendi (2026-12-06)

- Feature-blind manifest oluşturuldu: research/PUMP34_SAMPLE_MANIFEST_2026-12-06.json; 16 olay / 80 eşleştirilmiş non-event kontrol, dört coverage quartile'de 4'er olay. Seçilen semboller: APR, BLUAI, FOLKS, ROBO; OG, HOLO, STBL, TA; MBOX, HEI, VIC, RARE; AXL, DOGE, STG, RVN (tam ticker ve timestamp manifestte).
- Manifest, PUMP02 parent artifact 15701271584 ile doğrulandı; olaylar h=24h, th=0.2, watch=true; her olay için beş kontrol kaydı mevcut. Kontrollerin watch bayrağı true/false ayrımı korunarak raporlanacak. Master defterde geçen ticker'larla 0 örtüşme bulundu; önceki PUMP24–PUMP33 manifestleri ve PUMP24–PUMP27 geliştirme sembolleri de exclusion listesine alındı (183 sembol; SHA-256 manifestte).
- Manifest commit: 765baaa3cc10c2c6dd3c79a28408629902dac5c2.
- İzole evaluator research/pump34_runner.py eklendi; commit 58b2ec0fbef673d368ab6842a37b0a72d73adb27. PUMP33'ün 18h ham trade range hesaplaması korundu; recovery-from-low aynı pencereden eklendi; frozen OR+RANGE mantığı kodlandı. Kontrol doğrulaması watch bayrağına göre dışlamıyor; genel, watch=true ve watch=false FPR ayrı hesaplanıyor. 50 MB/sembol ve 250 MB toplam HEAD-before-GET kapısı, ZIP CRC ve SHA-256 kontrolleri korunuyor.
- Bu aşamada henüz PUMP34 archive HEAD kapısı çalışmadı; hiçbir yeni piyasa arşivi indirilmedi ve sinyal metrikleri hesaplanmadı. Workflow dosyası bir sonraki committe eklenecek. PUMP32/PUMP33 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.155. PUMP34 bağımsız doğrulama workflow'u başlatıldı (2026-12-06)

- İzole workflow .github/workflows/pump34-or-range-validation.yml eklendi; commit 17982287a0da590ff425f79a3a2b459a4568c27a. Run 47583613212, job 145873473348.
- Başlangıç QA: branch checkout, Python 3.11, PUMP02 parent artifact indirme ve pandas/numpy kurulumu başarılı. Şu an frozen sample doğrulama ve HEAD-before-GET archive gate adımı çalışıyor. Henüz HEAD toplamı, indirme veya sinyal sonucu yok.
- Manifest ve kural donduruldu; sample/threshold değişikliği yapılmayacak. PUMP32/PUMP33 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.156. PUMP34 ilk HEAD kapısı: DOGEUSDT boyut sınırını aştı; Q4 replacement (2026-12-06)

- Run 47583613212 / artifact 15959351943 tamamlandı. 202/202 günlük aggTrades arşivinin HEAD isteği başarılı; toplam sıkıştırılmış boyut 184,301,591 byte (184.302 MB). Ancak DOGEUSDT arşivleri 58,393,236 byte ile sembol başına 50 MB sınırını aştı. Bu nedenle workflow ön kayıt kuralı gereği hiçbir arşivi indirmedi; sinyal metriği hesaplanmadı.
- Yalnızca HEAD boyut bilgisi kullanılarak, aynı Q4 coverage stratum'unda SHA-256 sırasındaki bir sonraki uygun ve daha önce kullanılmamış sembol POLYXUSDT seçildi (event_ts 1773738000000; coverage_rows 24840; PUMP34 event hash 3a6c2c112064). Beş kontrol, PUMP34C hash sırasıyla seçildi. Sinyal/fiyat özellikleri incelenmedi.
- DOGEUSDT boyut nedeniyle PUMP34 örnekleminden çıkarıldı ve tekrar seçilmemek üzere excluded set'e eklendi. Güncel manifest hash/count güncellenecek; örneklem 16 olay / 80 kontrol ve quartile başına 4 olay olarak korunacak.
- Karar: **DATA-CAP REPLACEMENT ONLY**; bu bir sinyal sonucu değildir. PUMP32/PUMP33 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.157. PUMP34 Q4 replacement manifest güncellendi ve tekrar HEAD kapısına gönderildi (2026-12-06)

- DOGEUSDT çıkarıldı; POLYXUSDT eklendi. Güncel event anchor 1773738000000, beş hash-ranked kontrol manifestte. POLYX selection SHA-256 tam değeri parent artifact ile yeniden hesaplanıp doğrulandı.
- Güncel manifest commitleri: replacement 809ddc6a3db04b896407cd7ed53651e5c88d65f8; exact hash düzeltmesi 28b70406d5dc27eddbbd75537ecd735a0001a60c. Exclusion set 184 sembol; hash a952e79b8ea3884750681a1ec473ae3398de75c6194f254a99161f81cec5425a.
- Yeni HEAD kapısı run 47583836861 başlatıldı. Manifest güncellemesinin ilk commitinden ikinci bir run 47583817703 de oluştu; ikisi de sinyal hesabı yapmadan yalnızca aynı güncel manifest için HEAD boyut kontrolü çalıştıracak. İlk DOGE'lu run 47583613212 yalnızca HEAD kapısında durdu; hiçbir piyasa arşivi indirmedi.
- PUMP34 sample 16 olay / 80 kontrol; DOGE size-cap nedeniyle excluded. Henüz PUMP34 sinyal metriği yok. PUMP32/PUMP33 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.158. PUMP34 workflow concurrency koruması ve duplicate run yönetimi (2026-12-06)

- PUMP34 workflow'a concurrency group eklendi; commit d5e8edd863e1fc5a24db642d91be6fcbe873d836. Amaç sonraki PUMP34 push'larının aynı sample için eşzamanlı archive indirmesini engellemek.
- Bu ayar eklenmeden önce iki run zaten başlamıştı: 47583817703 ve 47583836861. Bunlar hâlâ in_progress görünüyordu. Yeni workflow commit'iyle run 47584090168 başlatıldı; bu run güncel, hash'i düzeltilmiş POLYX manifestini kullanacak ve bundan sonra canonical PUMP34 execution olarak izlenecek. Önceki run'lar aynı frozen sample için duplicate altyapı denemeleridir; ayrı örneklem/bağımsız kanıt sayılmayacak.
- Önceki run'lar concurrency ayarı eklenmeden başladığından otomatik iptal edilmediler; duplicate kaynak kullanımı riski not edildi. Run 47584090168'in HEAD sonucu görülmeden yeni bir workflow/manifest değişikliği yapılmayacak.
- Henüz hiçbir PUMP34 sinyal metriği yok. PUMP32/PUMP33 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.159. PUMP34 bağımsız doğrulama sonucu — OR + recovery + 18h range REDDEDİLDİ (2026-12-06)

- Canonical corrected-manifest run: 47583836861 / job 145874168526 / artifact 15959638355. Manifest artifact içinde POLYXUSDT ve tam SHA-256 doğrulandı; DOGEUSDT yok. 202/202 archive HEAD başarılı; compressed total 147,342,359 byte (147.342 MB), tüm semboller 50 MB ve toplam 250 MB kapısının altında. 202 archive indirildi; ZIP CRC ve SHA-256 doğrulaması tamamlandı. Raw data yalnızca Actions artifact içinde, repo'ya eklenmedi.
- Label QA: 16 planlı olaydan 14'ü geçerli; HEIUSDT ve STGUSDT event etiketleri label saatinden önceki +20% crossing nedeniyle geçersiz. AXLUSDT'de bir kontrol önceki/current-hour crossing nedeniyle geçersiz. Toplam 11 pair satırı çıkarıldı; analizde 14 olay ve 69 kontrol kaldı. Feature coverage eksikliği 0 olay / 0 kontrol.
- Frozen aday kural: BASE AND (RELATIVE OR RECOVERY_18H>=3%) AND RANGE_18H>=6%. Sonuç: olay isabeti 8/14 (%57.1 recall); tüm kontrol alarmı 21/69 (%30.4 FPR); matched precision 8/(8+21)=%27.6 (doğal piyasa precision'ı değildir). Watch-positive kontroller: 6/22 (%27.3 FPR); watch-negative kontroller: 15/47 (%31.9 FPR).
- Karşılaştırmalar aynı 14/69 geçerli satırda: BASE-only 10/14 event ve 26/69 control alarmı (%37.7 FPR); BASE+RELATIVE 5/14 ve 16/69; frozen OR+RANGE 8/14 ve 21/69. Aday, base'e göre iki olay kaybedip beş kontrol alarmı azaltıyor; kabul kapılarını karşılamıyor.
- Quartile: Q1 4/4 event, 4/20 control (%20.0 FPR); Q2 2/4, 7/20 (%35.0); Q3 2/3, 5/15 (%33.3); Q4 0/3, 5/14 (%35.7). Q4'te hiç olay yakalanmadı; quartile robustness başarısız.
- Sonuç: **PUMP34 OR+RANGE adayı REDDEDİLDİ; canlıya alınmayacak.** PUMP32 holdout'u hâlâ kapalıdır; PUMP34 sonucuna bakarak eşik veya filtre ayarı yapılmayacak. Bu test, PUMP32'yi iyileştirmek için geliştirme verisinde görülen küçük artışın bağımsız örneklemde genellenmediğini gösterdi. Başka yeni hipotez ancak önce ana defterle karşılaştırılıp geliştirme verisinde ön kayıtla sınanacak.
- Duplicate workflow'lar: 47583817703 de tamamlandı (artifact 15959961165) ve aynı sample'ın duplicate execution'ıdır; bağımsız kanıt değildir. 47584090168 concurrency ayarı eklendikten sonra başlatılmış duplicate run olarak hâlâ in_progress; sonuçları ayrı örneklem sayılmayacak. Canonical sonuç 47583836861'dir.
- Canlı alarm/emir yok; MEAFLOW72 ana sürümü ve varsayılan dalı değişmedi.


### 10.160. PUMP32 için BTC'ye göre fazla getiri hipotezi — geliştirme testi ön kaydı (2026-12-06)

- Önceki deney denetimi: 10.1–10.159 içinde aynı-coin relative momentum (return_3h / return_12h), recovery-from-low, range, close-location, path efficiency, rush/burstiness, OBI/OFI, CVD, trade-count/volume acceleration ve liquidity/tradability aileleri test edilmiş. BTC benchmark'a göre excess return / coin-specific strength özelliği bulunmadı. Bu, PUMP30/32'deki aynı coin'in kendi 3h/12h getirileriyle kıyaslanmasıyla aynı özellik değildir. Futures-spot basis ve OI/funding H3/H1/H2 yolları veri-zamanı/availability nedeniyle BLOCKED; bu test onlara dayanmaz.
- Literatür gerekçesi: Zaremba et al. (2021), kripto kısa vadeli getiri etkilerinin likiditeye göre momentum veya reversal olabildiğini gösteriyor (https://doi.org/10.1016/j.irfa.2021.101908); Guo et al. (2024), Binance coinleri arasında gecikmeli diğer-coin getirilerinin hedef coin getirilerini öngörebildiğini raporluyor (https://doi.org/10.1016/j.jedc.2024.104863); Mercik et al. (2025) likidite/risk/geçmiş getiri etkileşimlerini buluyor (https://doi.org/10.1016/j.irfa.2024.103809). Bunlar pump-onset tahmini kanıtı değil; yalnızca cross-asset benchmark hipotezine gerekçe.
- Sabit özellik: decision_time (event/control onset'ten 360 dk önce) anında altcoinin mevcut snapshot trailing_12h_return değeri eksi BTCUSDT USD-M Futures 5m kline getirisi. BTC return: decision_time'dan önce kapanmış son 5m mumun close'u / decision_time-12h'den önce kapanmış son 5m mumun close'u - 1. Mum close_time <= karar zamanı şartı; tamamlanmamış mum kullanılmayacak; ileri veri/forward-fill yok. excess_12h = alt_return_12h - BTC_return_12h.
- Tek ön kayıtlı ek koşul: PUMP32 geliştirme kuralı BASE (alt_return_12h >= +1.15%) AND RELATIVE (alt_return_3h < 0.5*alt_return_12h) AND RECOVERY (18h dipten toparlanma >=3%) AND EXCESS_12H > 0. Başka eşik taraması, alternatif BTC lookback veya ikinci koşul yok.
- Yalnızca PUMP24–PUMP27 geliştirme seti kullanılacak: 24 olay / 120 kontrol. PUMP32/PUMP33/PUMP34 bağımsız holdout'ları açılmayacak. Aynı 24/120 satırda PUMP32 geliştirme kuralı (15/24 olay,20/120 kontrol) referans olarak yeniden hesaplanacak. Olay recall, genel FPR ve PUMP24/25/26/27 alt grup metrikleri raporlanacak.
- BTC verisi: yalnızca Binance USD-M Futures BTCUSDT 5m daily klines; Spot/metrics/funding/mark/index/aggTrades yok. Önce ilgili UTC günlerin HEAD-only denetimi; toplam sıkıştırılmış boyut <=50 MB ve tüm URL'ler HTTP 200 ise indir. Aksi halde dur. En az 20/24 olay ve 100/120 kontrol için 12h BTC getirisi üretilemezse test inconclusive.
- Geliştirme kabul kapısı: yeni kural recall >=60% ve FPR <=20% sağlamalı; ayrıca BASE+RELATIVE+RECOVERY referansına kıyasla ya en az iki kontrol alarmı azaltırken olay isabetini en fazla bir düşürmeli, ya da kontrol alarmını en fazla iki artırırken en az iki ek olay yakalamalı. Aksi halde reddet; PUMP35 bağımsız doğrulamaya geçme. Bu, geliştirme kapısıdır, canlı onayı değildir.
- Bu kayıt anında BTC kline HEAD yapılmadı, veri indirilmedi ve özellik hesaplanmadı. PUMP34 sonucu (10.159) kapalıdır ve bu geliştirme hesabına katılmayacak. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.161. PUMP35 BTC-relative geliştirme veri seti ve evaluator hazır (2026-12-06)

- PUMP34 duplicate run 47584090168 tamamlandı (artifact 15959788398, 147.465 MB). Aynı 16/80 sample ve aynı kuralın duplicate execution'ıdır; canonical 47583836861 sonucunu değiştirmez ve bağımsız kanıt değildir.
- PUMP35 geliştirme anchors CSV research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv oluşturuldu; commit 470b9d2e46c1c71d7430b608092e83919cb16898, WAXPUSDT satır adı düzeltmesi commit 5eee97ef31f6e8ac8625e9898d1c57634c7dec42. 144 anchor: 24 event + 120 control, PUMP24–PUMP27 grupları; return_3h, return_12h ve 18h recovery mevcut artifactlerden üretildi. CSV yeniden okundu; PUMP32 geliştirme baseline QA'sı 15/24 olay ve 20/120 kontrolü aynen verdi.
- İzole runner research/pump35_btc_relative_dev_runner.py eklendi; commit 5f9431e3f0da0fe6f37adf04f8b5b3b08a6dfc3b; baseline exact-count assertion eklemesi commit cc7c989e52deeb74450182d3b957e0edbc8426a9. Yalnız BTCUSDT USD-M 5m daily kline kullanacak; 140 UTC günün HEAD-only boyut denetimi, toplam 50 MB kapısı, sonra ZIP CRC/SHA doğrulaması. Son tamamlanmış 5m mum close_time'ı karar anı ve karar-12h için ayrı ayrı <= koşuluyla seçilecek.
- Kural sabit: PUMP32 development rule AND (altcoin trailing-12h return - BTC trailing-12h return >0). Eşik taraması yok; PUMP24–PUMP27 dışında hiçbir veri kullanılmayacak. En az 20/24 olay ve 100/120 kontrol kapsanmalı; PUMP32 baseline aynı geçerli satırlarda karşılaştırılacak.
- Bu kayıt anında BTC kline HEAD yapılmadı, hiçbir yeni BTC verisi indirilmedi ve excess-return metriği hesaplanmadı. PUMP34 kapalıdır; PUMP32/PUMP33 holdout'ları açılmadı. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.162. PUMP35 BTC-relative development workflow başlatıldı (2026-12-06)

- Workflow .github/workflows/pump35-btc-relative-dev.yml commit 7de080b65d6d655ae4265424adb49cbe7724fa59 ile eklendi. Run 47584738504 / job 145877022407.
- Checkout ve Python kurulumu başarılı; pandas/numpy kurulum adımı çalışıyor. Ardından 140 günlük BTCUSDT 5m kline HEAD-only kapısı çalışacak. Henüz HEAD sonucu, veri indirme veya BTC excess-return metriği yok.
- PUMP35 yalnızca PUMP24–PUMP27 development anchors kullanır. PUMP32/PUMP33/PUMP34 holdout verileri kullanılmayacak. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.163. PUMP35 BTC excess-return geliştirme sonucu — PUMP32'ye artımlı fayda yok (2026-12-06)

- İlk run 47584738504 / artifact 15959479138 başarılı. 140/140 BTCUSDT USD-M 5m günlük kline arşivi HEAD başarılı; toplam 1,916,006 byte (1.916 MB); tüm dosyalar indirildi, CRC/SHA doğrulandı. BTC feature coverage 24/24 olay ve 120/120 kontrol; eksik yok.
- Aynı 144 satırda PUMP32 development baseline QA: 15/24 olay (%62.5 recall), 20/120 kontrol (%16.7 FPR). Ön kayıtlı yeni kural (PUMP32 AND excess_12h>0) yine 15/24 ve 20/120 verdi; hiçbir alarmı filtrelemedi, hiçbir olayı eklemedi. Bu nedenle BTC-relative >0 koşulu PUMP32'ye artımlı fayda sağlamadı.
- Dağılım tanısı: tüm 24/120 satırda excess_return AUC 0.784; medyan event excess +2.955%, control excess -0.262%. Ancak yalnızca PUMP32'nin zaten pozitif verdiği altkümede AUC 0.573; dolayısıyla özellik tüm örneklemde ayrım gösterse de PUMP32 sinyalleri arasında zayıf ek bilgi taşıyor.
- Ön kayıt dışı, yalnızca tanısal eşik kontrolü (yeni holdout'a taşınmadı): excess>=+1% PUMP32 sinyallerinde 14/15 olay ve 19/20 kontrol; excess>=+2% 14/15 olay ve 16/20 kontrol. Tam örneklemde +2% kuralı 14/24 olay (%58.3 recall) ve 16/120 kontrol (%13.3 FPR) olur; recall <60% kapısını kaçırır. +0.75% eşiği 15/15 olayı korurken kontrol sayısını azaltmadı. Dolayısıyla basit eşik, mevcut kabul kapıları altında PUMP32'yi iyileştirmiyor; eşik taraması üretim/holdout kararı için kullanılmayacak.
- Sample alt grupları (yeni >0 kuralı baseline ile aynı): PUMP24 4/4 olay, 3/20 kontrol; PUMP25 3/4, 5/20; PUMP26 5/8, 6/40; PUMP27 3/8, 6/40. İlk runner özetinde pandas .sample method/column çakışması nedeniyle alt grup satırları 0/0 görünmüştü; bu bir raporlama bug'ıydı, ham anchors_with_btc.csv verisi doğru. Düzeltme commit deb30eb34f9a2cd40935d8f67b08c89b8769509b; tekrar raporlama run 47584945905 queued. Feature/threshold/sample değişmedi.
- Sonuç: **BTC excess>0 PUMP32 filtresi REDDEDİLDİ; PUMP36 bağımsız doğrulaması başlatılmayacak.** PUMP32/PUMP33/PUMP34 holdout'ları geliştirme için kullanılmadı. BTC raw klines yalnızca Actions artifact'te tutuldu, repo'ya eklenmedi. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.164. PUMP32 için çoklu-varlık piyasa medyanına göre excess-return hipotezi — geliştirme ön kaydı (2026-12-06)

- Ana defter karşılaştırması: PUMP35 BTC-only excess_12h>0 testi PUMP32 sinyallerinin hiçbirini filtrelemedi; PUMP32 pozitif altkümesinde BTC excess AUC 0.573 kaldı (10.163). Bu nedenle BTC tek başına benchmark olarak reddedildi. 10.1–10.163 içinde ETH/BNB/SOL/XRP/DOGE ile eşit ağırlık/medyan piyasa faktörü veya çoklu-varlık excess return test edilmemiş. Aynı-coin relative momentum testleri bu hipotezin yerine geçmez.
- Araştırma dayanağı: Guo et al. (2024) Binance coinleri arasında diğer coinlerin gecikmeli getirilerinin hedef coin getirileri için öngörü bilgisi taşıdığını raporluyor (https://doi.org/10.1016/j.jedc.2024.104863); Mercik et al. (2025) geçmiş getiri, risk ve likidite etkileşimlerinin önemini buluyor (https://doi.org/10.1016/j.irfa.2024.103809). Bunlar pump-onset tahmini kanıtı değil; yalnızca piyasa sepeti benchmark'ı için gerekçe.
- Sabit basket: BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT, DOGEUSDT USD-M Futures 5m klines. Her karar zamanında, her coin için son tamamlanmış 5m mumun close_time'ı <= decision_time; 12h önce için de close_time <= decision_time-12h. Her coinin trailing-12h getirisi hesaplanacak; basket benchmark bu altı getirinin medyanı. Target event/control sembolleri bu altı coinden biri değil.
- Sabit feature: market_median_return_12h = median(BTC,ETH,BNB,SOL,XRP,DOGE 12h returns); excess_market_12h = alt_return_12h - market_median_return_12h. Tek ek koşul: PUMP32 development rule AND excess_market_12h > 0. Başka lookback, ağırlık, eşik veya alternatif basket denemesi yok.
- Yalnız PUMP24–PUMP27 development anchors (24 olay/120 kontrol) kullanılacak. PUMP32 baseline 15/24 olay,20/120 kontrol aynı satırlarda yeniden doğrulanacak. PUMP34/PUMP32/PUMP33 holdout'ları kullanılmayacak. En az 20/24 olay ve100/120 kontrol feature coverage; kabul kapısı recall>=60%, FPR<=20% ve önceki PUMP32 dev kuralına göre ya en az 2 kontrol alarmı azaltırken en fazla 1 olay kaybetme ya da en az 2 ek olay yakalarken en fazla 2 kontrol alarmı ekleme.
- Veri planı: BTC 5m günlük arşivleri PUMP35 artifact 15959479138'den yeniden kullanılacak; yalnız ETH, BNB, SOL, XRP, DOGE arşivleri HEAD ile denetlenecek. Toplam yeni compressed data <=25 MB, aksi halde dur. HEAD 200 ve byte counts doğrulandıktan sonra indir; ZIP CRC/SHA doğrula. PUMP35 result >0 threshold test ve multi-basket test ayrı kalacak.
- Bu kayıt anında yeni coinlerin HEAD denetimi/indirmesi yapılmadı ve sepet özelliği hesaplanmadı. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.165. PUMP35 raporlama düzeltmesi ve PUMP36 çoklu-varlık testinin başlatılması (2026-12-06)

- PUMP35 ilk düzeltme run'ında kontrol alt grubu sütun referansı da pandas DataFrame.sample method çakışmasına takıldı. Her iki event/control alt grup filtresi valid["sample"] olarak düzeltildi; commit 4fcb8a080cb3174626dbf7e9dfa9d18e4bc26a8b. Tekrar raporlama run 47585149736 / job 145878333793 (in_progress); veri ve eşikler değişmedi.
- PUMP36 çoklu-varlık medyan benchmark runner research/pump36_market_basket_dev_runner.py eklendi; commit 06b84a358327f2e68a047f2efbb7e27303eac5f2; kullanılmayan BTC-only ara alanı temizlendi commit 1810d8e49e3f36892b109209a234f3b808b07eee. Workflow .github/workflows/pump36-market-basket-dev.yml commit efc3a750a5131442c3b0ab76c59da96952022f7c.
- PUMP36 run 47585202517 queued. BTCUSDT 5m arşivleri PUMP35 run 47584738504 artifact'inden tekrar kullanılacak; yalnız ETH/BNB/SOL/XRP/DOGE 5m daily klines için 140 gün HEAD denetimi yapılacak. Yeni veri kapısı 25 MB; aşılırsa indirme yok. Tek kural PUMP32 dev rule AND (alt_return_12h > altı-coin piyasa medyanı).
- Henüz PUMP36 HEAD sonucu, yeni coin indirmesi veya sinyal metriği yok. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.166. PUMP35 son raporlama QA'sı tamamlandı (2026-12-06)

- Doğru subgroup filtresiyle son run 47585149736 / job 145878333793 / artifact 15960715339 başarılı. 24/24 olay,120/120 kontrol BTC feature coverage; overall PUMP32 baseline ve BTC-excess>0 sonuçları değişmedi: 15/24 olay,20/120 kontrol.
- Düzeltilmiş PUMP24–PUMP27 alt grupları: PUMP24 4/4 olay,3/20 kontrol; PUMP25 3/4,5/20; PUMP26 5/8,6/40; PUMP27 3/8,6/40. Önceki raporlama bug'ı tamamen giderildi. PUMP35 BTC-only filtresi reddedilmiş durumda; holdout yok.


### 10.167. PUMP36 çoklu-varlık piyasa medyanı PUMP32'ye artımlı fayda sağlamadı (2026-12-06)

- Run 47585202517 / job 145878506794 / artifact 15960815175 başarılı. BTC arşivleri PUMP35 artifact'inden yeniden kullanıldı; ETH/BNB/SOL/XRP/DOGE için 700/700 5m günlük archive HEAD başarılı, toplam yeni veri 9,027,552 byte (9.028 MB); CRC/SHA doğrulandı. Feature coverage 24/24 olay ve 120/120 kontrol.
- PUMP32 baseline aynı geliştirme satırlarında 15/24 olay (%62.5),20/120 kontrol (%16.7 FPR). Yeni koşul PUMP32 AND (alt_return_12h > median(BTC,ETH,BNB,SOL,XRP,DOGE 12h returns)) yine 15/24 ve20/120 verdi; hiçbir sinyal filtreden geçmedi/elenmedi. Genel excess AUC 0.7705, yalnız PUMP32 pozitif altkümesinde AUC 0.5333; medyan excess event +2.781%, control -0.0454%.
- PUMP24 4/4 olay,3/20 kontrol; PUMP25 3/4,5/20; PUMP26 5/8,6/40; PUMP27 3/8,6/40. BTC-only PUMP35 ile aynı sonuçlar.
- Sonuç: **çoklu-varlık piyasa medyanı da PUMP32'ye artımlı değer katmadı; reddedildi.** BTC-only ve geniş sepet benchmark filtreleri PUMP32 için kapatıldı. Aynı feature family için yeni eşik/benchmark varyasyonu açılmayacak. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.167. PUMP36 çoklu-varlık piyasa medyanı PUMP32'ye artımlı fayda sağlamadı (2026-12-06)

- Run 47585202517 / job 145878506794 / artifact 15960815175 başarılı. BTC arşivleri PUMP35 artifact'inden yeniden kullanıldı; ETH/BNB/SOL/XRP/DOGE için 700/700 5m günlük archive HEAD başarılı, toplam yeni veri 9,027,552 byte (9.028 MB); CRC/SHA doğrulandı. Feature coverage 24/24 olay ve 120/120 kontrol.
- PUMP32 baseline aynı geliştirme satırlarında 15/24 olay (%62.5),20/120 kontrol (%16.7 FPR). Yeni koşul PUMP32 AND (alt_return_12h > median(BTC,ETH,BNB,SOL,XRP,DOGE 12h returns)) yine 15/24 ve20/120 verdi; hiçbir sinyal filtreden geçmedi/elenmedi. Genel excess AUC 0.7705, yalnız PUMP32 pozitif altkümesinde AUC 0.5333; medyan excess event +2.781%, control -0.0454%.
- PUMP24 4/4 olay,3/20 kontrol; PUMP25 3/4,5/20; PUMP26 5/8,6/40; PUMP27 3/8,6/40. PUMP35 BTC-only ile aynı PUMP32 sinyal sayıları.
- Sonuç: **çoklu-varlık piyasa medyanı da PUMP32'ye artımlı değer katmadı; reddedildi.** BTC-only ve geniş sepet benchmark filtreleri PUMP32 için kapatıldı. Aynı feature family için yeni eşik/benchmark varyasyonu açılmayacak. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.168. PUMP32 için futures-spot basis genişlemesi hipotezi — HEAD-only ön kayıt (2026-12-06)

- Ana defter karşılaştırması: PUMP-09 H3 (9.19, 9.26, 9.34) futures-spot fiyat keşfi/basis ailesini planladı fakat Spot coverage ve 2025+ microsecond timestamp normalizasyonu nedeniyle predictive test yapılmadı; bu hipotez TESTED değil, BLOCKED durumundaydı. Aynı-coin momentum, BTC-only excess ve 6-coin market median testleri farklıdır; basis change test edilmedi. PUMP-09 Stage 0 yalnız dört sembolde spot 1m HEAD metadata'sı verdi ve 15 günlük spot gap buldu; 5m target-symbol kapsamı henüz ölçülmedi.
- Literatür gerekçesi: Chi et al. (2023), kripto vadeli işlemlerinde basis faktörünü güçlü kesitsel getiri sinyali olarak raporluyor (https://doi.org/10.1002/fut.22425). 2026 Binance spot-perpetual fiyat keşfi notu perpetual'ın spot'u ılımlı ölçüde önde götürdüğünü, fakat zero-fee spot dönemlerinde yönün tersine dönebildiğini raporluyor (https://tommasozeri.github.io/research/btc-perp-spot-price-discovery/). Bu bulgular pump-onset tahmini kanıtı değildir; yalnızca basis genişlemesi hipotezine gerekçe.
- Tek sabit özellik: basis(t)=ln(futures_close(t)/spot_close(t)); basis_change_3h=basis(t)-basis(t-3h). Her iki bacak aynı tamamlanmış 5m close_time sınırında hizalanacak. Karar zamanı event/control onset'ten 360 dk önce; t için close_time<=decision_time, t-3h için close_time<=decision_time-3h. Futures close, mevcut PUMP24–PUMP27 aggTrades arşivinden aynı close_time'a kadar son işlemle; Spot close, 5m daily kline'dan alınacak. Spot 2025+ timestamp microseconds, USD-M aggTrades milliseconds; normalize etmeden join yapılmayacak. 10 dakika üzeri stale close invalid.
- Tek ek koşul: PUMP32 development rule AND basis_change_3h>0 (perpetual premium son 3 saatte genişlemiş). Başka horizon, basis level, z-score veya eşik taraması yok.
- Yalnız PUMP24–PUMP27 development anchors (24 olay/120 kontrol); PUMP32/PUMP33/PUMP34 holdout'ları kapalı. Kabul kapısı recall>=60%, FPR<=20% ve PUMP32 development baseline'a göre ya en az 2 kontrol alarmı azaltıp en fazla 1 olay kaybetme ya da en az 2 olay kazanıp en fazla 2 kontrol alarmı ekleme.
- Bu aşamada yalnız mevcut PUMP24–PUMP27 raw artifact'lerinden futures 5m close anchor'ları türetilecek ve gerekli Spot 5m günlük ZIP'leri için HEAD-only erişim/byte envanteri yapılacak. ZIP body indirilmeyecek. En az 20/24 olay ve100/120 kontrol için Spot arşivleri erişilebilir ve toplam compressed size <=25 MB ise exact size/coverage kullanıcıya raporlanıp ayrıca download onayı istenecek. Bu koşullar yoksa test durdurulacak.
- Bu kayıt anında futures close anchor'ları henüz çıkarılmadı, Spot HEAD yapılmadı, yeni veri indirilmedi. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.169. PUMP37 futures fiyat anchor'ları mevcut artifactlerden çıkarıldı; Spot HEAD-only denetimi başlatıldı (2026-12-06)

- Mevcut PUMP24–PUMP27 raw aggTrades Actions artifact'leri yeniden kullanıldı; yeni futures/spot ZIP indirilmedi. 24 sembolün 144 anchor'ı (24 event/120 control) için aynı tamamlanmış 5m close_time sınırında futures son-trade fiyatları çıkarıldı. Eksik futures fiyatı 0; maksimum stale gap end=4.22 dk, start=1.27 dk; tümü 10 dk sınırının altında.
- Compact anchor CSV: research/PUMP37_BASIS_FUTURES_ANCHORS.csv, commit 3d05f5fccb6c7050f70d0281c54738f8c6362c6e. Spot 5m daily archive için 112 unique symbol/day çifti (224 ZIP/CHECKSUM HEAD isteği) gerekiyor.
- HEAD-only script research/pump37_spot_basis_head_audit.py commit 2c8be337e1fab8703719e3041dd51392903df8e6; workflow .github/workflows/pump37-spot-basis-head.yml commit 07121d7e88ebed29108ef2a0e61ebd6605191ea3; run 47585698301.
- Script ZIP body indirmez; yalnızca erişim, Content-Length, Last-Modified ve checksum endpoint erişimini denetler. Spot 2025+ microsecond timestamp'leri ancak indirme onayı verilirse ms'ye normalize edilip futures ile aynı 5m close_time'da karşılaştırılacak.
- Bu aşamada Spot HEAD sonucu yok; yeni piyasa verisi indirilmedi. 20/24 event ve100/120 control coverage ile toplam <=25 MB kapısı geçilirse exact size/coverage kullanıcıya sunulup indirme için ayrıca onay istenecek. Canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.170. PUMP37 Spot 5m HEAD-only sonucu — kapsam kapısı başarısız, indirme yapılmadı (2026-12-06)

- Run 47585698301 / job 145880061865 / artifact 15960446243 başarılı. 112 unique symbol/day Spot 5m ZIP + CHECKSUM çifti HEAD ile denetlendi. ZIP 74/112 HTTP 200; CHECKSUM 74/112 HTTP 200. 38/112 günlük arşiv çifti 404; toplam mevcut compressed ZIP boyutu yalnızca 709,130 byte (0.709 MB). ZIP body indirilmedi.
- Kullanılabilir tam anchor kapsamı 16/24 event ve 80/120 control. Spot verisi olmayan sekiz sembol: AEROUSDT, BEATUSDT, JCTUSDT, MAGMAUSDT, ORDERUSDT, PUFFERUSDT, SPORTFUNUSDT, UBUSDT. Diğer 16 sembolün gerekli günleri mevcut.
- Ön kayıtlı PUMP37 gate 20/24 event ve100/120 control gerektiriyordu; 16/24 ve80/120 ile geçilmedi. Bu nedenle PUMP37 Spot ZIP'leri indirilmedi ve basis metriği hesaplanmadı. 0.709 MB küçük olsa da, bu mevcut protokol altında yalnızca 16/80 available-case exploratory analizine dönüşebilir; confirmatory kabul veya canlı onay veremez.
- Kullanıcının önceki partial-coverage tercihiyle uyumlu olabilecek tek devam yolu, protokolü açıkça exploratory 16 event/80 control available-case olarak değiştirmek ve indirme için ayrıca onay almaktır. Bu değişiklik yapılmadan veri indirilmeyecek.
- PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.171. PUMP37 exploratory partial-coverage scope authorized (2026-12-06)

- User explicitly authorized: record the scope change and continue with the PUMP37 exploratory test using the existing 0.709 MB Spot 5m archive inventory, despite the preregistered 20/24 event + 100/120 control coverage gate not being met.
- Scope is now strictly available-case exploratory: use only anchors whose required Spot daily ZIP + checksum files were HEAD-confirmed (prior audit: 16/24 events, 80/120 controls; 0.709 MB total ZIP bodies). Do not fabricate/impute missing symbols or lower the original confirmatory gate retroactively.
- Approved next actions: download only the HEAD-confirmed Spot ZIP/checksum pairs, verify HTTP availability, checksum and ZIP integrity, normalize 2025+ Spot kline timestamps from microseconds to milliseconds, align to completed 5m close_time with <= decision boundaries and <=10-minute staleness, and calculate basis_change_3h=ln(F_end/S_end)-ln(F_start/S_start) for valid available-case rows. Report coverage and metrics separately by PUMP24/PUMP25/PUMP26/PUMP27 and event/control.
- This exploratory scope does not constitute independent validation, holdout access, threshold tuning, or live trading approval. No holdout data will be opened; no live alert/order; MEAFLOW72 unchanged.
- At this entry, user approval recorded; artifact body download and basis calculation are authorized but not yet completed.


### 10.172. PUMP37 Spot futures-basis exploratory result — filter rejected (2026-12-06)

- Authorized run 47631027421 / job 146023361540 succeeded; artifact 15978934316 (`pump37-spot-basis-exploratory`, 728,413 bytes). Runner commit 32ded15ced1d8b014ef7c47c3cfb146a675759ed; workflow commit f5dce913da7e4e2fc93f902bd27a4d1cc7646923; final triggering runner commit 115ad5c1987d259f6c013c2897dcca5e52a7fd68.
- Downloaded exactly 74 HEAD-confirmed Spot 5m ZIPs, 709,130 bytes total (0.709 MB), plus checksum text. All SHA-256 checksums and ZIP CRCs passed. 96 available-case anchors (16 event,80 control) all produced valid basis rows; zero stale/missing closes; max spot close age 0 minutes. 2025+ microsecond timestamps normalized to milliseconds. Completed 5m close_time boundaries were aligned with <= and the preregistered 10-minute freshness rule.
- Fixed feature: basis_change_3h = ln(F_end/S_end)-ln(F_start/S_start). No threshold/horizon sweep. Positive basis change: 3/16 events (18.75%) and 45/80 controls (56.25%); median change events -0.0003991, controls +0.0000363.
- Same 96 rows PUMP32 baseline: 9/16 event hits (56.25% recall),15/80 control alerts (18.75% FPR). Candidate PUMP32 AND basis_change_3h>0: 2/16 events (12.5% recall),11/80 controls (13.75% FPR). It removes 4 control alerts but loses 7 event hits, failing the preregistered incremental-benefit gate and recall>=60% requirement. Candidate fires 13 total rows (2 events,11 controls).
- By sample, candidate vs baseline: PUMP24 1/2 events,1/10 controls vs 2/2,1/10; PUMP25 0/2,2/10 vs 1/2,3/10; PUMP26 1/6,2/30 vs 5/6,5/30; PUMP27 0/6,6/30 vs 1/6,6/30.
- Decision: **PUMP37 basis_change_3h>0 filter REJECTED for PUMP32 development rule.** Do not threshold-tune this same hypothesis on these rows; do not open holdouts. The exploratory available-case result is not independent validation and not live approval. PUMP32/PUMP33/PUMP34 holdouts remain closed; no live alert/order; MEAFLOW72 unchanged.


### 10.173. Next PUMP32 development direction after PUMP37 rejection (2026-12-06)

- PUMP37 is closed as a failed incremental filter; no sign inversion, alternate basis horizon, or threshold tuning will be run on the same 16/80 exploratory sample.
- Prior PUMP09 design identifies H4 trade-size distribution (small/medium size bands and rate composition) as a distinct, not-yet-evaluated diagnostic. This is not a rerun of P95 tail share, OBI/OFI, simple taker imbalance, whale buckets, trade-count/volume acceleration, or jump-clustering H5.
- Before any H4 test, perform a no-download artifact/source inventory to determine whether the required raw trade-size rows for PUMP24–PUMP27 anchors already exist and can be selectively extracted. Current Actions inventory shows the PUMP32 combined pricepath artifact 15955804299 is 162,307,282 bytes; do not download this whole artifact until contents and a smaller extraction route are verified. Keep raw data ephemeral and avoid repository data files.
- Any eventual H4 test must use a fixed prior-30-completed-UTC-day per-symbol size-band definition, strict decision-time cutoff, PUMP24–PUMP27 development anchors only, and a single preregistered candidate rule. Report incremental changes against same-row PUMP32 baseline. No holdout, threshold sweep, or live promotion.
- At this entry, no H4 source was opened/downloaded, no feature computed, and no new market ZIP requested. This is the next data-efficiency gate, not a test result. PUMP32/PUMP33/PUMP34 holdouts closed; no live alerts/orders; MEAFLOW72 unchanged.


### 10.174. PUMP09 H4 trade-size source inventory — large-artifact download blocked (2026-12-06)

- No-download inventory continued from 10.173. The only currently identified artifact candidate for PUMP32 combined pricepath validation is artifact **15955804299**, reported size **162,307,282 bytes (162.307 MB decimal / about 154.8 MiB)**.
- Artifact metadata alone does not expose its internal file list, row schema, symbol/date partitioning, or whether a selective extraction endpoint exists. The GitHub Actions artifact download endpoint returns the ZIP as a whole; no validated server-side member/range extraction route has been established in this session.
- Decision: **do not download the 162.3 MB ZIP just to inspect it**. This is a data-efficiency stop, not a negative H4 feature result. H4 trade-size distribution remains **NOT TESTED / SOURCE BLOCKED**; no trade-size feature was computed, no threshold or model was fitted, and no market data was downloaded.
- Next permissible route: locate a smaller existing per-symbol/per-day aggTrades artifact or a repository-held compact trade-size table, verify its exact size and coverage first, and then use only PUMP24–PUMP27 development anchors. If no smaller route can be confirmed, close H4 as unavailable rather than pulling the full artifact. PUMP32/PUMP33/PUMP34 holdouts remain closed; no live alert/order; MEAFLOW72 unchanged.


### 10.175. PUMP09 H4 mevcut kompakt veri ve raw-artifact kapsaması doğrulandı (2026-12-06)

- Ana defterdeki 9.29/9.30/9.33 veri tekrar-kullanım kayıtları tekrar incelendi. Kompakt event-window artifact **15772106813** (3,381,675 byte; ~3.382 MB) yalnız 4 sembol × 16 anchor × 48 saat (46,080 1m satır) içeriyor; ZIP içeriği ve QA daha önce denetlenmiş.
- Kompakt dosyada OHLC/volume/trade-count ve P95/P99 tail özetleri bulunuyor; **küçük/orta trade-size bandı ve inter-arrival H4 sütunları yok**. Raw trade kayıtları bu kompakt artifact'e aktarılmamış. Bu nedenle H4 mevcut kompakt veriyle hesaplanamaz.
- Raw PUMP07 artifact'leri 856,378,936 / 856,434,148 / 856,434,148 byte (her biri ~856 MB) olarak önceki storage audit'te listelenmiş; PUMP24–PUMP27 combined pricepath artifact'i de 162,307,282 byte. Bu kaynakların tamamını sırf H4'ü oluşturmak için indirmek, mevcut küçük-veri politikasına göre uygun değil. Herhangi bir raw artifact bu aşamada indirilmedi.
- Karar: **H4 halen NOT TESTED / DATA BLOCKED**; bu bir feature rejection değil. H4 için mevcut küçük/kompakt dataset'te yeterli raw trade-size granularity yok ve eldeki raw artifact'ler büyük. H4'ü yeniden açmak için ancak küçük, önceden partition edilmiş raw-trade slice veya H4-ready compact table bulunursa devam edilecek. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok; MEAFLOW72 değişmedi.


### 10.176. PUMP09 H2 funding-rate point-in-time gate — historical archive not admitted as live predictor (2026-12-06)

- Official Binance Public Data README states daily archives become available the next day and monthly archives at the first Monday of the month. USD-M fundingRate is a monthly archive family; therefore a completed monthly ZIP is retrospective and was not available at each row's fundingTime. A backtest that reads the whole monthly ZIP at an earlier decision timestamp would introduce publication-time leakage.
- Official USD-M REST documentation for GET /fapi/v1/fundingRate defines fundingTime and settled fundingRate/associated markPrice; this identifies the settlement timestamp, but the reviewed documentation does **not** guarantee the exact first-publication/availability latency at that timestamp. The archive's monthly release schedule is not evidence that a live predictor could access each value immediately at settlement.
- Public-data issue #519 (opened 2026-10-16) explicitly requests clarification on whether funding archive calc_time/last_funding_rate map to REST fundingTime/fundingRate and whether funding_interval_hours refers to the interval ending or beginning at settlement; no authoritative response was verified in this audit. Issue #500 (2026-09-20) reports verified funding archives containing rows after several symbols' announced settlement times; treat such post-settlement rows as archive-quality contamination, not valid live inputs.
- Stage 0 previously HEAD-checked the sampled fundingRate archives: 23 archive/checksum pairs, all 200, estimated total ZIP bytes 35,376 (~0.035 MB). This proves low download cost and endpoint availability only; it does not solve publication timing, settlement mapping, or delisted-contract boundary quality. No funding ZIP was downloaded or parsed in this step.
- Decision: **H2 fundingRate is NOT TESTED / POINT-IN-TIME BLOCKED** as a historical early-warning predictor. Do not compute a backtest feature by simply joining monthly archive rows to earlier event timestamps. To unblock, collect a prospective, timestamped public REST funding-rate stream with local receive-time and exchange fundingTime, verify settlement mapping and latency, and then evaluate only rows actually received by the decision cutoff. No live alert/order is authorized; this is data capture for research only.
- PUMP32/PUMP33/PUMP34 holdouts remain closed; no threshold sweep; MEAFLOW72 unchanged.


### 10.177. PUMP09 H2 funding point-in-time source audit and prospective capture protocol (2026-12-06)

- Official Binance Public Data README says daily archives appear next day and monthly archives at the first Monday of the month; fundingRate is monthly. This makes the completed monthly ZIP retrospective, not a record that was available at each internal settlement timestamp. Source: https://github.com/binance/binance-public-data (web audit 2026-12-06).
- Official USD-M REST `GET /fapi/v1/fundingRate` returns `fundingTime`, `fundingRate`, and associated `markPrice`; reviewed documentation does not promise exact first-publication latency. Source: https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
- Public issue #519 asks about mapping archive `calc_time/last_funding_rate` to REST settlement fields and the meaning of `funding_interval_hours`; issue #500 reports archive rows beyond announced settlement for migrated contracts. These are community reports, not official correction; they justify strict contract-boundary QA. Sources: https://github.com/binance/binance-public-data/issues/519 and https://github.com/binance/binance-public-data/issues/500.
- Stage 0 previously checked 23 funding archive/checksum pairs, all reachable, estimated total 35,376 bytes (~0.035 MB). This is only HEAD availability; no funding ZIP was downloaded or parsed in this turn.
- Created protocol: `research/PUMP09_FUNDING_PROSPECTIVE_CAPTURE_PLAN_2026-12-06.md`, commit `9d71237d19b16137f1f69f1f9ff9fa7f0a6712bd`. It specifies receive-time logging, bounded prospective pilot, archive/REST settlement mapping, 30-day warm-up, causal feature cutoff and QA. It is **protocol only**; no collector/workflow deployed, no API polling or market data download.
- Decision: funding H2 remains **NOT TESTED / POINT-IN-TIME BLOCKED**. Historical monthly funding cannot be joined as if available at its internal fundingTime; no funding predictor was computed. To proceed, the user must authorize a prospective data-collection pilot separately. This is not permission for alerts/orders.
- PUMP32/PUMP33/PUMP34 holdouts closed; no threshold sweep; MEAFLOW72 unchanged.


### 10.178. PUMP37 sonuç kodu ve doğrulanmış kapsam ekranı için kalıcı tekrar erişim (2026-12-06)

- Kullanıcı, PUMP37'nin doğrulanmış durumunu gösteren görseldeki sonuçları ve bunları üreten kodu ileride yeniden bulabilmek üzere saklamamı istedi.
- Görseldeki özet: Spot arşivleri **74/112 erişilebilir**; toplam mevcut arşiv boyutu **0.709 MB**; olay kapsamı **16/24**; kontrol kapsamı **80/120**.
- Görseldeki 74/112, 0.709 MB ve 16/24 + 80/120 kapsam rakamlarını üreten HEAD-only rapor betiği: [`research/pump37_spot_basis_head_audit.py`](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/research/pump37_spot_basis_head_audit.py), Git blob SHA `2adb8f310e4248b3b34b74fd904ca6e9b888eae7`. Bu betik ZIP gövdelerini indirmez; yalnız HEAD ile erişim ve boyut ölçer. Ardından gelen hesaplama betiği [`research/pump37_spot_basis_exploratory.py`](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/research/pump37_spot_basis_exploratory.py), Git blob SHA `a0dcb2c5a6dcf582933f2eddad53c8643fbd56bb`, onaylı ZIP'leri indirip boyut/SHA-256/ZIP CRC doğrular; 96 available-case satırını oluşturur ve PUMP32 baseline ile sabit PUMP37 adayını karşılaştırır.
- Tekrar erişim/runbook: [`research/PUMP37_REPRODUCE_VERIFIED_RESULT.md`](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/research/PUMP37_REPRODUCE_VERIFIED_RESULT.md). Orijinal başarılı Actions run: [47631027421](https://github.com/MeaAi/mea/actions/runs/47631027421); sonuç artifact: [15978934316](https://github.com/MeaAi/mea/actions/runs/47631027421/artifacts/15978934316).
- Runbook; giriş anchor dosyasını, HEAD audit artifact ID'sini, baseline artifact ID'sini, çıktıları ve sonuçları listeler. Kod ve runbook araştırma branch'inde saklandı; ana/default branch'e ve MEAFLOW72'ye dokunulmadı.
- Sonuç kararı değişmedi: PUMP37 basis filtresi reddedildi. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; canlı alarm/emir yok.


### 10.179. PUMP38 aday sıralaması ilk tarihsel pilotu — canlıya terfi yok (2026-12-06)

- Kullanıcının isteği: canlı tarayıcı PUMP32 sinyallerini en güçlü adaydan başlayarak sıralasın; puanlama önce GitHub'daki geçmiş veriyle test edilsin.
- Önceki kayıtlar incelendi; PUMP32/PUMP33/PUMP34 bağımsız holdout'ları kapalı tutuldu. PUMP35 BTC-only, PUMP36 multi-market excess ve PUMP37 basis filtreleri zaten test edildi ve PUMP32'ye artımlı fayda göstermedi / reddedildi. Bu filtreler yeniden denenmedi.
- Küçük veri kullanımı: mevcut PUMP36 Actions artifact 15960815175 (8.8 MB) yeniden açıldı; `anchors_with_market_basket.csv` içinden 24 event + 120 control = 144 satır kullanıldı. Yeni piyasa verisi indirilmedi.
- PUMP32 geliştirme kuralı aynı satırlarda uygulandı: return_12h>=1.15%, return_3h<0.5*return_12h, recovery_18h>=3%. 35 aday anchor oluştu: 15 event +20 control; olay oranı 42.9%.
- Keşif sıralaması: her PUMP24/PUMP25/PUMP26/PUMP27 tarama grubu içinde üç feature percentile rank'inin eşit ortalaması: yüksek recovery_18h, yüksek excess_market_12h, düşük return_3h/return_12h oranı. Bu bir sıralama skoru; ek filtre değil.
- Sonuç: grup başına ilk 3 aday 8/12 event (66.7%); ilk 5 aday 10/20 event (50.0%). Grup sonuçları tutarsız: PUMP24 3/3 top-3 ve 4/5 top-5; PUMP25 1/3 ve 2/5; PUMP26 3/3 ve 3/5; PUMP27 1/3 ve 1/5. Tüm 35 PUMP32 adayının taban oranı 15/35=42.9%.
- Aynı coinler birden fazla anchor'da yer alabilir; 12'lik top-3 seçimi çok küçük ve bağımsız olmayan örneklem. Sonuç **INCONCLUSIVE**, canlı sıralama için PASS değil. Skor canlı tarayıcıya eklenmedi.- Rapor: `research/PUMP38_RANKING_PILOT_2026-12-06.md`, commit `fddd8ac1c6bfdeb102d1e7b2e48a3d6341d0dfc8`.
- Sonraki adım: yeni veri indirmeden mevcut PUMP14/PUMP24–PUMP27 geliştirme kayıtlarında daha geniş, kronolojik ve sembol-sızıntısı kontrol edilmiş örneklem bulunup bulunmadığını denetle; skor geliştirme bölümü ve sonraki dönem doğrulama bölümü ayrı olsun. Yeterli örneklem yoksa PUMP38 canlıya terfi etmeyecek.
- MEAFLOW72 ve ana dal değişmedi; holdout'lar kapalı; canlı alarm/emir yok.


### 10.180. PUMP39 sıralama veri envanteri — geçerli OOS veri bloğu (2026-12-06)

- PUMP38 sonrası uygun geçmiş kaynaklar denetlendi. PUMP36 artifact 15960815175 (8.8 MB; 24 event/120 control, PUMP24–PUMP27) PUMP38'de zaten kullanıldığı için bağımsız OOS değildir.
- PUMP34 artifact 15959961165 (147.5 MB; 14 valid event/69 control) master logda kapalı holdout kapsamındadır; PUMP38 score tuning/validation için kullanılmadı. PUMP34'ün kendi OR/range sonucu 8/14 event ve 21/69 control; quartile event hits Q1 4/4, Q2 2/4, Q3 2/3, Q4 0/3. Bu skor sıralaması doğrulaması değildir.
- PUMP14 forward24h artifact 15952530467 (6.1 MB; METIS pair diagnostics) PUMP32 ile aynı tam doğal fiyat-event/control feature tablosu değildir; karıştırılmadı.- PUMP11'in 333 event anchor/314 matched control verisi Telegram announcement etiketlidir, doğal +20% fiyat pump etiketi değildir; hedef karışmasını önlemek için kullanılmadı.
- PUMP32/PUMP33/PUMP34 holdout'ları kapalı kaldı; hiçbiri açılıp tuning yapılmadı.
- Karar: **DATA-BLOCKED** — açık ve bağımsız, PUMP32 ile aynı doğal fiyat-event etiketine sahip geniş OOS sıralama örneklemi bu denetimde bulunamadı. PUMP38'in 144 satırlık geliştirme tablosu bağımsız doğrulama olarak tekrar kullanılmayacak.
- Yeni araştırma tasarımı: feature-blind örneklem; karar anı features only; forward 24/48h yalnız label; kronolojik train/OOS; symbol/event purging; hedef en az 30 bağımsız event +150 control. Bu hedef, mevcut veri sayısı değildir.
- Ön kayıtlı terfi kapısı: OOS Top-5 event precision, PUMP32 aday taban oranına göre >=1.5x lift; en az 30 OOS event; her kronolojik dilimde pozitif lift; false alerts/coin-day raporu; sembol/olay kümeleri arasında purging. Gate sağlanmazsa canlı sıralama yok.
- Ayrıntılı rapor: `research/PUMP39_RANKING_DATA_INVENTORY_2026-12-06.md`, commit `30a432aa15d3943c4b93793a18d1cf5086960440`.
- Canlı scanner değiştirilmedi; hiçbir emir/işlem açılmadı. MEAFLOW72 ve ana/default branch değişmedi.


### 10.181. PUMP40 PUMP38 skorunun grup-dışı sağlamlık testi — canlıya terfi reddedildi (2026-12-06)
- PUMP38 skorunu yeniden ağırlıklandırmadan sınamak için aynı PUMP36 geliştirme artifact'i 15960815175 (9,170,291 byte) tekrar kullanıldı; yeni piyasa verisi indirilmedi. Bu bağımsız OOS değildir; yalnızca grup-dışı sağlamlık kontrolüdür.
- 144 anchor satırında PUMP32 kapısı 35 aday üretti (15 event/20 control; 18 benzersiz sembol). Her turda bir PUMP24–PUMP27 grubu dışarıda bırakıldı; percentile dağılımları diğer üç grubun PUMP32 adaylarından öğrenildi ve dış gruba uygulandı. Üç sabit özellik: recovery_18h yüksek, excess_market_12h yüksek, return_3h/return_12h düşük; eşit ağırlık.
- Grup-dışı top-3: PUMP24 3/3, PUMP25 0/3, PUMP26 3/3, PUMP27 1/3; toplam **7/12 (58.3%)**. Top-5: sırasıyla 4/5, 2/5, 3/5, 1/5; toplam **10/20 (50.0%)**. PUMP25/PUMP27'de zayıflık, PUMP24/PUMP26'da yüksek sonuç görüldü; grup tutarlılığı yok.
- Aday anchor'lar 18 benzersiz coin'e ait; aynı coin farklı anchor'larda tekrar ediyor. Sembol başına en yüksek skorlu satır tutulduğunda gruplardaki benzersiz aday sayısı 4/4/6/4'e düşüyor ve event/control label çatışması 3/3/2/1 sembolde görülüyor. Bu nedenle anchor Top-K oranı canlı tekil coin Top-K precision'ı değildir.
- Karar: **FAIL / NO PROMOTION**. PUMP38 skoru canlı sıralamaya eklenmeyecek; aynı 144 satırda yeni ağırlık/eşik araması yapılmayacak. PUMP39 DATA-BLOCKED kararı değişmedi; yeni feature-blind, kronolojik ve symbol/event purged örneklem olmadan sıralama terfi etmeyecek.
- Ayrıntılı rapor: `research/PUMP40_RANKING_ROBUSTNESS_CHECK_2026-12-06.md`.
- Canlı scanner ve PUMP32 kuralı değiştirilmedi; holdout'lar kapalı; emir/işlem yok; MEAFLOW72 ve ana/default branch değişmedi.


### 10.182. PUMP41 OI/H4 kaynaklarının yeniden envanteri — veri engeli sürüyor (2026-12-06)

- PUMP40 sonrası, PUMP09 planındaki H1 tarihsel OI/metrics ve H4 küçük-orta trade-size dağılımı için repo ağacı ve mevcut Actions artifact metadata'sı yeniden denetlendi. Yalnız metadata/önceki doğrulanmış raporlar kullanıldı; hiçbir ZIP indirilmedi.
- H1 OI için küçük ve point-in-time doğrulanmış geçmiş seri artifact'i bulunamadı. 9.24 ve 10.176 kayıtlarındaki engeller geçerli: REST OI yalnızca güncel snapshot; metrics arşivinde alan birimi, ölçüm penceresi, timestamp semantiği ve ilk yayınlanma zamanı çözülmüş değil.
- H4 kompakt veride küçük/orta trade-size bantları ve inter-arrival raw rows yok. 10.174–10.175'teki 162,307,282 byte birleşik raw artifact ve ~856 MB eski arşivler sırf keşif için indirilmedi.
- Küçük mevcut PUMP35/PUMP36/PUMP37 artifact'leri OI/aggTrades raw veri seti değildir. PUMP36 zaten PUMP38/PUMP40 geliştirme testlerinde kullanıldı; bağımsız OOS gibi tekrar kullanılamaz. PUMP14 diagnostics da aynı doğal event/control feature paneli olduğu kanıtlanmadığı için karıştırılmadı.
- Karar: **H1 OI BLOCKED / NOT TESTED; H4 trade-size BLOCKED / NOT TESTED.** Bu performans reddi değildir; veri şeması ve point-in-time erişilebilirlik kanıtı eksikliğidir. Yeni indirme 0 byte; feature/model/threshold testi yok.
- Ayrıntılı rapor: `research/PUMP41_OI_H4_SOURCE_REAUDIT_2026-12-06.md`, commit `1f7f548f51a30baf89de646e89667725369fae63`.
- PUMP38 skoru PUMP40 FAIL/NO PROMOTION olarak kaldı; canlı PUMP32 scanner değişmedi. PUMP32/PUMP33/PUMP34 holdout'ları kapalı; emir/işlem yok; MEAFLOW72 ve ana/default branch değişmedi.


### 10.183. PUMP42 H4 trade-size arşiv denetimi — sınırlı edinim kapısı kuruldu (2026-12-06)

- Kullanıcı, önceki testleri tekrar etmeden araştırmaya devam edilmesini ve canlı tarayıcıda en uygun aday coin'in üstte gösterilmesini istedi. PUMP38/PUMP40 sıralama skoru NO PROMOTION kararında kaldı; canlı PUMP32 scanner değiştirilmedi.
- PUMP09 H4 hipotezi önceki deneylerle karşılaştırıldı. PUMP07/PUMP08 P95/P99 ve büyük-tail akışı ile PUMP14 buy/sell imbalance, işlem sayısı ve large-trade concentration tekrar edilmeyecek. H4'ün küçük/orta trade-size quantile band dağılımı, bant bazlı count/notional hızları ve inter-arrival dispersion testi ayrı kalıyor.
- Kaynak örneklem sabitlendi: `research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv`; PUMP32 gate (12h return >=1.15%, 3h return < 12h return'ın %50'si, 18h low recovery >=3%) ile beklenen 35 anchor = 15 event +20 control. Kod sayımlar uyuşmazsa durur.
- Araştırma dalına `research/pump42_h4_size_head_audit.py` ve `.github/workflows/pump42-h4-size-audit.yml` eklendi. Her anchor öncesindeki 30 tamamlanmış UTC gün için sembol/gün aggTrades arşivleri tekilleştirilerek HEAD-only boyut/kapsam denetimi yapılacak. 100,000,000 byte üst sınırı belirlendi; eksik arşiv, bilinmeyen boyut veya limit aşımı indirmeyi durduracak.
- Bu kayıt anında workflow run sonucu doğrulanmadı; dolayısıyla HEAD denetimi tamamlandı, ZIP indirildi veya H4 feature testi yapıldı denemez. Yeni veri indirme: 0 byte. Durum **IMPLEMENTATION COMMITTED / AUDIT PENDING / FEATURE TEST NOT RUN**.
- Ayrıntılı rapor: `research/PUMP42_H4_AGGTRADES_BOUNDED_AUDIT_2026-12-06.md`.
- Sonraki adım: workflow çalışmasını doğrula; yalnızca tam kapsam ve <=100 MB ise ZIP'leri indir, boyut/SHA-256/ZIP CRC kontrolü yap, ardından H4 feature testini uygula. Sonuç yalnızca keşifsel geliştirme kanıtıdır; bağımsız kronolojik ve sembol/olay purged OOS olmadan canlı sıralamaya eklenmeyecek.
- PUMP32/PUMP33/PUMP34 holdout'ları kapalı; PUMP38/PUMP40 kararları değişmedi; MEAFLOW72 ve ana/default branch değişmedi; canlı emir/işlem yok.



### 10.184. PUMP42 H4 aggTrades HEAD denetimi tamamlandı — 30 günlük veri indirmesi boyut nedeniyle durduruldu (2026-12-06)

- GitHub Actions run `47661870111` başarıyla tamamlandı; artifact `15993411543` alındı ve manifest incelendi.
- Dondurulmuş PUMP32 aday seti: 35 anchor (15 event, 20 control). 30 tamamlanmış UTC gün için 811 tekil sembol/gün aggTrades arşivi gerekli.
- Kapsam: 811/811 HTTP 200; eksik arşiv yok. Toplam sıkıştırılmış veri `577,699,337` byte = 577.699 MB (~550.9 MiB).
- Önceden belirlenen indirme sınırı 100,000,000 byte idi. Toplam bu sınırın 5.78 katı olduğundan **DOWNLOAD BLOCKED BY SIZE** kararı verildi. Hiçbir aggTrades ZIP gövdesi indirilmedi (ham piyasa verisi indirme: 0 byte); yalnızca 9,945 byte denetim artifact'i alındı.
- Sonuç, veri kaynağı ve kapsama uygunluğunu doğrular; özellik performans testi değildir. Durum: **AUDIT COMPLETE / FULL 30-DAY COVERAGE / DOWNLOAD BLOCKED / FEATURE TEST NOT RUN**.
- 30 günlük protokolü sessizce 3/7 güne indirmek doğru olmayacağından, kısa lookback ancak ayrı ve açıkça etiketlenmiş hipotez olarak ayrıca HEAD denetiminden geçirilebilir. Tam 30 gün için ~578 MB ham arşiv indirmek istenirse önce kullanıcı onayı gerekir.
- Ayrıntı: `research/PUMP42_H4_AGGTRADES_AUDIT_RESULT_2026-12-06.md`. Önceki kurulum raporu: `research/PUMP42_H4_AGGTRADES_BOUNDED_AUDIT_2026-12-06.md`.
- PUMP32 scanner/sıralaması değiştirilmedi; PUMP38/PUMP40 NO PROMOTION; kapalı holdout'lar kullanılmadı; MEAFLOW72/default branch değişmedi; emir/işlem yok.


### 10.185. PUMP42B 7 günlük H4 denemesi — kapsam QA hatası düzeltildi, tam veri boyut nedeniyle engellendi (2026-12-06)
- Önceki deneylerle karşılaştırma korundu: PUMP07/PUMP08 P95/P99 tail share ve PUMP14 alım-satım dengesi/işlem sayısı/büyük işlem yoğunluğu tekrar edilmedi. H4 hedefi küçük/orta trade-size quantile bantları, bant count/notional hızları ve inter-arrival dispersion.
- İlk 7 günlük HEAD denetimi 209 sembol-gün arşivi, 209/209 HTTP 200 ve 83,998,133 byte gösterdi. Bu kapsam yalnızca karar gününden önceki 7 UTC tarihini içeriyordu; trailing 6h özellik penceresi için karar gününün kısmi arşivi eksikti.
- İlk extraction geçici olarak 83,998,133 byte ZIP indirdi; 209/209 SHA-256 sidecar ve ZIP CRC kontrolleri geçti. ZIP'ler işleme sonrası silindi, ham veri tutulmadı. Ancak karar-günü arşivi olmadığı için yalnızca 12/35 satır (3 event, 9 control) recent-6h verisi üretebildi. Bu 12 satır geçersiz/incomplete QA çıktısıdır; H4 performans kanıtı, model girdisi veya sıralama için kullanılmayacak.
- Kapsam hatası giderildi: 7 tamamlanmış UTC gün quantile geçmişi + karar gününün kısmi arşivi gerektiği doğrulandı. Düzeltilmiş HEAD audit 238/238 arşiv HTTP 200, eksik 0; toplam 121,626,295 byte (121.626 MB) gösterdi.
- 100,000,000 byte cap nedeniyle corrected extraction guard indirmeyi durdurdu; corrected-scope ham ZIP indirme 0 byte. Audit run 47663505622, artifact 15993647320; extraction run 47663515520 cap guard'da durdu. İlk geçersiz QA artifact 15992994907.
- Karar: H4 7-day NOT COMPLETED / DATA BLOCKED. Bu feature rejection değildir; geçerli tam kapsam testi yapılamadı. 121.6 MB indirme için cap yükseltme onayı olmadan devam edilmeyecek. 3 günlük gibi kısa lookback ayrı hipotezdir ve yeni HEAD-only denetim gerektirir.
- Ayrıntılı rapor: [PUMP42B 7-day H4 audit and QA](PUMP42B_H4_7DAY_AUDIT_AND_QA_2026-12-06.md).
- PUMP32 canlı tarayıcı değişmedi; PUMP38/PUMP40 no-promotion; kapalı holdout'lar, default branch ve MEAFLOW72 dokunulmadı; emir/uyarı eklenmedi.

### 10.186. PUMP42C — 3 tamamlanmış gün + karar günü kısmi arşiv H4 testi (2026-12-06)
- Kullanıcı onayıyla PUMP42B'nin 7 günlük yerine geçmeyen ayrı 3-day varyantı açıldı. Önceki PUMP07/PUMP08 P95/P99 tail ve PUMP14 imbalance/count/large-trade testleri tekrar edilmedi. Önceki kapsam hatası düzeltildi: quantile geçmişi karar anından önceki 3 tamamlanmış UTC gün; trailing 6h ölçümü için karar gününün kısmi arşivi eklendi.
- Dondurulmuş PUMP32 adayları: 35 (15 event, 20 control), 18 sembol. 121 benzersiz sembol-gün arşivi HEAD 121/121 HTTP 200; eksik yok. Tahmini ve gerçek sıkıştırılmış indirme 76,066,529 byte (76.067 MB), 100 MB sınırının altında.
- 121/121 arşiv Binance SHA-256 sidecar ve ZIP CRC doğrulamasını geçti. ZIP'ler geçici olarak indirildi, parse sonrası silindi; ham ZIP tutulmadı. Özellik kapsamı 35/35 geçerli (15 event, 20 control).
- Özellikler: önceki 3 günden P50/P80/P95 qty bantları; trailing 6h small/medium/large/extreme count/hour, quote share, small+medium quote share ve inter-arrival CV. Karar zamanına eşit veya sonrasındaki işlemler dışarıda bırakıldı.
- Keşifsel event/control sonuçları (event median / control median; AUC; iki yönlü Mann-Whitney p): small count/hour 814.67/655.92; 0.593; 0.3593. medium count/hour 691.83/487.58; 0.523; 0.8285. small quote share 0.0300/0.0269; 0.563; 0.5375. medium quote share 0.1554/0.1504; 0.523; 0.8285. small+medium quote share 0.2008/0.1908; 0.543; 0.6769. small inter-arrival CV 1.6655/1.5321; 0.653; 0.1294. medium CV 1.7509/1.8203; 0.467; 0.7515. large CV 1.9935/2.0227; 0.467; 0.7515. extreme CV 1.9326/2.1299; 0.497; 0.9867.
- Dilim tutarlılığı zayıf: small count/hour AUC PUMP24/25/26/27 sırasıyla 0.833/0.467/0.533/0.333; small+medium quote share AUC 0.167/0.733/0.400/0.944. Small inter-arrival CV en yüksek genel AUC 0.653 olsa da p=0.1294 ve örneklem küçük. Ağırlık/eşik/composite skor ayarlanmadı.
- Karar: **H4 3-day exploratory tamamlandı, PROMOTION YOK.** Geliştirme örneklemi PUMP24–PUMP27 tekrar kullanıldı; bağımsız OOS değildir, PUMP39 terfi kapısını (>=30 bağımsız OOS event +150 control, purging, her kronolojik dilimde pozitif lift, top-5 precision >=1.5x base) karşılamaz. PUMP32 canlı tarayıcı değişmedi.
- Workflow run 47664213789; artifact 15994062122; SHA-256 b2524f1dcf7945e8ee017398ed23fcde3b53e7ae24e6457e41f1cb61b698b233. Ayrıntılı rapor: [PUMP42C H4 3-day test](PUMP42C_H4_3DAY_TEST_2026-12-06.md).
- PUMP38/PUMP40 no-promotion, kapalı holdout'lar, default branch ve MEAFLOW72 dokunulmadı; emir/işlem/uyarı eklenmedi.


### 10.187. PUMP43 — H4 small inter-arrival CV için ileriye dönük doğrulama protokolü (2026-12-06)

- PUMP42C sonucu ve mevcut altyapı yeniden incelendi. PUMP42C small inter-arrival CV AUC 0.653, p=0.1294; ancak 35 geliştirme anchor'ı (15 event/20 control), PUMP24–PUMP27 kökenli ve dilim tutarlılığı zayıf. Bağımsız OOS kanıtı değildir.
- PUMP12 daily/hourly shadow collector kodları kontrol edildi: dört sabit sembol için hourly kline/hacim topluyor; aggTrades küçük-qty inter-arrival CV üretmiyor. Bu altyapı H4 doğrulaması gibi kullanılamaz.
- PUMP09 dört sembollü 1m kline panelinin önceki HEAD audit'i 127,939,362 byte (127.94 MB) ölçmüştü; 100 MB sınırının üstünde ve farklı veri/feature ailesi. O denetimde ZIP gövdeleri indirilmemişti. Bu kaynak PUMP43 için uygun/bağımsız aggTrades doğrulaması değildir.
- Yeni hipotez tekrarları önlendi: PUMP07/PUMP08 P95/P99 tail share ve PUMP14 imbalance/count/large-trade concentration yeniden denenmeyecek. PUMP43 yalnızca küçük-qty inter-arrival CV'nin point-in-time, ileriye dönük bağımsız sınamasını tanımlar.
- Protokol: önceki 3 tamamlanmış UTC günden quantity band'leri; karar anından önceki trailing 6h aggTrades zaman aralıkları; hem PUMP32 tetiklenen kararlar hem sonuçtan bağımsız ön-kayıtlı kontroller; future 24h/48h yalnız label; timestamp/coverage/NA disiplini; kronolojik split ve symbol/event purging. PUMP39 terfi kapısı (>=30 bağımsız OOS event +150 control, Top-5 precision >=1.5x base, her kronolojik dilimde pozitif lift, false alerts/coin-day) korunuyor.
- Durum: **PROTOCOL ONLY / NOT TESTED**. Hiçbir workflow deploy edilmedi, aggTrades ZIP indirilmedi, veri toplanmadı. Önce feature-blind symbol/control sampling frame ve HEAD-only boyut/kapsam denetimi yapılmalı; 100,000,000 byte sınırı aşılırsa kullanıcıdan ayrı onay alınmadan indirme yok.
- Ayrıntılı rapor: `research/PUMP43_PROSPECTIVE_H4_INTERARRIVAL_VALIDATION_PROTOCOL_2026-12-06.md`, commit `3813a15bbf66c623c2fa5829c2cec56eae80498d`.
- PUMP32 canlı scanner ve sıralama değişmedi; PUMP38/PUMP40 no-promotion; PUMP32/PUMP33/PUMP34 holdout'ları kapalı; ana/default branch ve MEAFLOW72 dokunulmadı; emir/işlem/uyarı yok.


### 10.188. PUMP44 — PUMP43 ileriye dönük gözlem evreni sabitlendi (2026-12-06)

- Ana kayıt defteri ve PUMP08/PUMP32 örnek manifestleri tekrar karşılaştırıldı. PUMP08 manifesti 4 eşit-count hourly coverage diliminden SHA-256 ile seçilmiş 16 sembol içeriyor; `feature_values_used: false`. Bu sembol listesi yalnızca ileriye dönük gözlem çerçevesi olarak kullanıldı.
- Dondurulan evren: Stratum 1 FUSDT/ZKJUSDT/MITOUSDT/ZORAUSDT; Stratum 2 ZEREBROUSDT/PIPPINUSDT/HIVEUSDT/GPSUSDT; Stratum 3 PORTALUSDT/1000PEPEUSDT/ALICEUSDT/PIXELUSDT; Stratum 4 LPTUSDT/STXUSDT/CYBERUSDT/WLDUSDT.
- Kritik ayrım: PUMP08'in geçmiş 24h olay etiketleri PUMP32 doğal +20%/48h tanımıyla aynı değil. PUMP08 geçmiş event/control etiketleri PUMP43'e taşınmayacak. PUMP24–PUMP27 geliştirme satırları ve kapalı PUMP32/PUMP33/PUMP34 holdout'ları dışarıda.
- Kontrol karar saatleri, gelecekteki getirilerden bağımsız olarak symbol+UTC-hour+frozen-seed deterministik hash ile seçilecek; aday/olay pencerelerinin 48h çevresi kontrollerden çıkarılacak. Predictor yalnızca 3 tamamlanmış UTC gün quantile geçmişi ve karar anından önceki trailing 6h aggTrades zamanlarını kullanacak. Yetersiz veri NA kalacak.
- Sonraki adım: 16 sembol x 4 UTC archive date (3 tamamlanmış gün + başlangıç gününün kısmi arşivi), en fazla 64 sembol-gün anahtarı için HEAD-only audit. ZIP indirme yok; toplam >100,000,000 byte veya bilinmeyen/eksik boyut varsa dur.
- Durum: **FRAME FROZEN / HEAD AUDIT NOT RUN / NO DOWNLOAD**. Workflow deploy edilmedi, veri indirilmedi, canlı scanner değişmedi.
- Ayrıntılı rapor: `research/PUMP44_PROSPECTIVE_SYMBOL_FRAME_2026-12-06.md`, commit `50c4eeedea46f487ded2470229fa87521c8a23ba`.


### 10.189. PUMP44 — 16 sembol ileriye dönük evren için HEAD-only arşiv denetimi (2026-12-06)

- Önceki kayıtlarla karşılaştırma: PUMP07/PUMP08 P95/P99 tail share, PUMP14 imbalance/count/large-trade concentration ve PUMP42C H4 feature testleri tekrar edilmedi. Bu adım yalnızca PUMP43/PUMP44 ileriye dönük küçük-qty inter-arrival CV hipotezinin veri kaynağı/kapsam/boyut fizibilite denetimidir.
- Dondurulmuş 16 sembol, 3 tamamlanmış UTC gün (2026-12-03/04/05) + 2026-12-06 aynı-gün kısmi arşivi için 64 archive URL ve 64 `.CHECKSUM` sidecar HEAD ile kontrol edildi. Workflow run 47668484360 başarılı; 64/64 sorgu çifti işlendi.
- Sonuç: 42/64 archive HTTP 200; checksum sidecar 42/64 HTTP 200. 22 çift HTTP 404: 2026-12-06 için 16 sembolün tamamında aynı-gün partial daily ZIP bulunamadı; ayrıca ZKJUSDT ve MITOUSDT için 2026-12-03/04/05 tamamlanmış günlük arşivlerinin 6'sı da 404.
- Mevcut 14 sembolün 3 tamamlanmış gün arşivleri 42/42 mevcut; bilinen toplam Content-Length 86,216,595 byte (86.217 MB), 100,000,000 byte cap altında. Ancak bu miktar yalnızca erişilebilir 14 sembolün tamamlanmış günlerini kapsar; eksik semboller ve karar-günü trailing 6h verisi çözülmedi.
- ZIP gövdeleri indirilmedi (0 byte). Feature extraction, prospective observation veya OOS test yapılmadı. Bu bir sinyal performans testi değil, veri erişimi/protokol fizibilite sonucudur.
- Karar: **PUMP44 FULL FRAME BLOCKED / NO DOWNLOAD.** Günlük Binance Vision arşivinde aynı-gün partial varsayımı geçersiz. Trailing 6h pre-decision verisi için timestamp-bounded aggTrades REST/stream toplama yöntemi ayrı tanımlanmalı. ZKJUSDT/MITOUSDT sessizce değiştirilmemeli; 16 sembollük frame'de missing olarak tutulmalı. 14 sembole indirgeme de bu aşamada yapılmadı.
- Sonraki adım: günlük arşivleri yalnızca üç tamamlanmış gün quantity-band geçmişi için kullanmak; trailing 6h'ı timestamp-bounded kaynakla toplamak; eksik sembol ve NA politikasını koruyarak düzeltilmiş kaynak/kapsam için yeniden HEAD/volume denetimi yapmak. 100 MB cap için onay olmadan indirme yok.
- Ayrıntılı rapor: `research/PUMP44_HEAD_ONLY_AUDIT_RESULT_2026-12-06.md`, commit `1a56f53a5e64bb44d8ecd4bebab2ac2b2bfe4729`. Artifact ID 15995706226; SHA-256 `4f2d39c742eee494767454e0f596040c5d41525467e469679018a4cc978aa374`.
- PUMP32 canlı scanner/sıralaması değiştirilmedi; PUMP38/PUMP40 no-promotion; PUMP32/PUMP33/PUMP34 holdout'ları kapalı; default branch ve MEAFLOW72 dokunulmadı; emir/işlem/uyarı yok.


### 10.152. PUMP45 — canlı günlükte fiyat + olay-eşiği fiyatı gösterimi (2026-12-06)

- Kullanıcının talebi: canlı aday coinlerin mevcut fiyatını ve hedef fiyatını loglarda görmek; test edilmiş son kodu almak.
- Eski kayıt kontrolü: PUMP38/PUMP40 sıralama skoru canlıya terfi etmedi; PUMP32 bağımsız holdout 10.145'te FAIL/NOT LIVE-APPROVED; PUMP33 bağımsız holdout 10.147'de FAIL/NOT LIVE-APPROVED. Kapalı holdout'lar açılmadı.
- Kritik semantik: PUMP32 olay etiketi, karar anından sonraki 48 saatte maksimum fiyatın >=+20% olmasıdır. Bu etiket tek başına beklenen maksimum fiyatı veya hedefe ulaşma olasılığını öğretmez. Yeni scanner `current_price * 1.20` değerini `target_price_20pct` olarak loglar; `target_kind=event_threshold_not_forecast`. Bu bir model tahmini değil, PUMP olay tanımındaki +20% eşiğidir. Tahmin olasılığı/güven skoru yazılmaz.
- Yeni ayrı kod: `research/pump_live_signal_scanner_target.py`; sentetik test: `research/test_pump_live_signal_scanner_target.py`; rapor: `research/PUMP45_LIVE_TARGET_THRESHOLD_SCANNER_2026-12-06.md`.
- Kod, Binance USD-M public REST'ten USDT perpetual evrenini alır; son 1080 tamamlanmış 1m mumda süreklilik denetler; PUMP32 kuralını (12h >=1.15%, 3h < yarım 12h, 18h low recovery >=3%) uygular; son kapanış ve +20% eşik fiyatını CSV'ye yazar. Emir yok.
- İki sentetik fonksiyon testi 2/2 PASS (aday tespiti/hedef aritmetiği; yetersiz geçmişin reddi). Bu, yazılım testi olup gerçek piyasa tahmin doğruluğu veya canlı API çalıştırma kanıtı değildir.
- Durum: **PASS — prototip kod/sentetik test. NOT PASS — gerçek tahmini hedef fiyat modeli.** Canlıda tahminmiş gibi sunulmayacak. Mevcut scanner dosyası üzerine yazılmadı; yeni dosya olarak eklendi.
- Branch: `research/pump14-microstructure-sample`; commit zinciri scanner `6f27e96db9c02f0de6ab7a94fc2fb0a8c8710bac`, test `11aea75e038820f1beda1327bcd27e06a47a3c0b`, rapor commit'i `9366a871f5e19c6496ef34d90433fc25e47b39d2`. MEAFLOW72 ve default/main branch değişmedi; PUMP32/PUMP33 holdout'ları kapalı.



### 10.190. PUMP46 — cross-crypto lead–lag spillover hipotezi ön kayıt (2026-12-06)

- Yeni fikir seçilmeden önce PUMP35, PUMP36, PUMP37, PUMP09 H5, PUMP14 ve PUMP42C kayıtları/kodları karşılaştırıldı. PUMP35 BTC ile aynı karar anındaki 12h getiriyi; PUMP36 altcoin ile altı varlığın aynı karar anındaki 12h medyanını kıyaslıyor. PUMP37 basis değişimi; PUMP09 H5 tek coinin kendi içindeki jump clustering; PUMP14/42C ise işlem akışı ve trade-size özellikleri. Bunların hiçbiri sabit lider coinlerin **gecikmeli** getirilerinin başka bir altcoinin sonraki hareketini öngörmesini test etmiyor.
- Literatür taraması: Guo, Sang, Tu & Wang (Journal of Economic Dynamics and Control, 2024), Binance verisinde diğer coinlerin gecikmeli getirilerinin hedef coin getirileri için tahmin bilgisi taşıdığını, adaptive LASSO/PCA sağlamlık sonuçlarını raporluyor. Bu çalışma organik +20%/48h pump başarısını kanıtlamaz; yalnızca yeni hipotez için gerekçe sağlar. DOI: https://doi.org/10.1016/j.jedc.2024.104863.
- PUMP46 ön kayıt: sabit liderler BTC/ETH/BNB; tamamlanmış 5m mumlar; birincil pencere karar öncesi 60m; özellik = liderlerin medyan 60m getirisi eksi hedef altcoinin 60m getirisi. 15m ve 180m yalnızca önceden belirlenmiş ikincil tanı ölçümleri; eşik taraması yok. Sonuç etiketi karar sonrasındaki 48h içinde +20% maksimum high.
- İlk geliştirme değerlendirmesi yalnızca PUMP35'in dondurulmuş 144 anchor'ında (24 event/120 control) yapılabilir; bağımsız OOS diye sunulmayacak. PUMP36'nın mevcut lider fiyat arşivleri yeniden kullanılacak; eksik 5m barlar için önce HEAD/byte audit yapılacak. PUMP32 gate ile tek başına ve pozitif lead–lag spread birleşimi karşılaştırılacak. Kapalı PUMP32/PUMP33/PUMP34 holdout'ları açılmayacak.
- Durum: **NEW HYPOTHESIS / PLAN ONLY / NOT TESTED**. Bu kayıtta piyasa özelliği hesaplanmadı, indirme yapılmadı, canlı tarayıcı/uyarı/emir değiştirilmedi. Veri kapsamı, zaman hizası veya indirme limiti başarısızsa test duracak; lider seti veya pencere sessizce değiştirilmeyecek.
- Ayrıntılı plan: `research/PUMP46_CROSS_CRYPTO_LEAD_LAG_PLAN_2026-12-06.md`. Plan commit: 9c619877481d85d11da36ca3099c648f6128f6fc.
- MEAFLOW72, default branch ve ana strateji değişmedi.


### 10.191. PUMP47 — stablecoin borsa girişleri likidite darbesi hipotezi (2026-12-06)

- PUMP01–PUMP46 ana kayıt defteri ve repo ağacı tarandı. PUMP07/08 P95/P99 tail share; PUMP14/PUMP28 trade-flow imbalance, buyer/seller, whale ve volume/activity confirmation; PUMP32/35/36 fiyat/relative-return; PUMP37 basis; PUMP42C trade-size/inter-arrival; PUMP41 OI ve PUMP09 funding kaynak engelleri önceki kayıtlarla karşılaştırıldı. Repo/master log içinde blockchain stablecoin transferlerinin bilinen borsa cüzdanlarına net akışı veya zincir üstü stablecoin likidite darbesi üzerine önceki PUMP testi bulunmadı. PUMP46 cross-crypto lagged-return fikri yeni ve henüz test edilmemiştir; PUMP47 ondan ayrı bir veri ailesidir.
- Literatür: Chi, Chu & Hao (2025 revizyonu), USDT'nin yatırımcı cüzdanlarından borsalara net girişlerinin BTC/ETH getirilerini çeşitli 1–6h ufuklarda pozitif öngördüğünü; ETH net girişlerinin ETH getirileriyle negatif ilişkili olduğunu bildiriyor (SSRN: https://ssrn.com/abstract=4630115). 2025 JIMF çalışması Ethereum tokenlarında exchange inflow/deposit baskısının negatif getiriyle, token kullanım yoğunluğunun pozitif getiriyle ilişkili olduğunu raporluyor (DOI: https://doi.org/10.1016/j.jimonfin.2025.103408). Bu sonuçlar doğrudan altcoin +20%/48h pump başarısı değildir.
- Ek uyarı: CryptoQuant'ın 2026 BTC incelemesi, tek günlük ham exchange inflow spike'larının tek başına zayıf ayırt edici olduğunu belirtiyor. Bu nedenle ham mutlak inflow tetikleyicisi kabul edilmeyecek; tarihsel kendi dağılımına göre normalize edilmiş netflow, akışın kalıcılığı ve cüzdan etiketi doğruluğu incelenecek (https://www.cryptoquant.com/blog/6afe506827da9460d2ae9545-Exchange-Netflow-When-Bitcoin-Inflows-Actually-Matter).
- Ön kayıt: birincil varlık USDT; USDC yalnızca tarihsel borsa cüzdan kapsamı doğrulanırsa ikincil. Feature, investor-wallet → known exchange wallet inflow minus outflow; karar anından önce gözlemlenmiş timestamp'ler; 1h/3h/6h ufukları (6h primary); kendi trailing dağılımına göre normalize. Hedef, uygun altcoinlerde sonraki 48h maksimum high >=+20% olayı. 911 USD-M sembol evrenine genelleme yapılmayacak; yalnızca doğrulanmış ERC-20/chain kapsamındaki semboller, diğerleri NA.
- İlk iş performans testi değil, kaynak/etiket/point-in-time fizibilite denetimi: transfer timestamp ve ilk erişim zamanı, exchange-wallet label kaynağı, token contract/decimals, wrapped/bridge, chain reorg, eksik kapsama, API/byte maliyeti. Tarihsel point-in-time veri ve etiket kalitesi doğrulanmazsa dur. Holdout'lar kapalı; eşik taraması yok.
- Karar: **PUMP47 HIGHER PRIORITY / FEASIBILITY AUDIT ONLY / NOT TESTED**. PUMP46 iptal edilmedi; PUMP47 kaynak fizibilitesi tamamlanana kadar önce incelenecek. Yeni veri indirilmedi, özellik hesaplanmadı, model/threshold testi yapılmadı, canlı scanner/alert/order değişmedi.
- Ayrıntılı plan: `research/PUMP47_STABLECOIN_EXCHANGE_INFLOW_PLAN_2026-12-06.md`; commit ef714dfdffa9ea6d835504a02c223b8663198fd4.
- MEAFLOW72 ve default branch değişmedi.


### 10.192. PUMP47 literature refinement — spot-only and point-in-time requirement (2026-12-06)

- Yeni literatür taraması PUMP47'nin ilk genel hipotezini daralttı. Chi, Chu & Hao (SSRN, 18 Aug 2025 revision; 2017–2023): USDT net exchange inflow BTC/ETH getirilerini 1–6h ufuklarda pozitif öngörüyor; ETH inflow ETH getirilerini negatif öngörüyor; BTC inflow BTC getirisi için çoğunlukla anlamlı değil. Bu çalışma altcoin +20%/48h pump hedefini test etmiyor (https://ssrn.com/abstract=4630115).
- 2025 JIMF çalışması (>180m Ethereum token transfer kaydı) token kullanım yoğunluğunun pozitif, tokenların borsalara giriş/deposit akışlarının negatif getiriyle ilişkili olduğunu bildiriyor. Bu, stablecoin funding inflow ile satılacak token depositini ayrı tutmayı gerektiriyor (https://doi.org/10.1016/j.jimonfin.2025.103408).
- CryptoQuant 2026 sağlayıcı analizi, izlediği stablecoin exchange rezervinin yaklaşık %94'ünün türev borsalarında teminat olarak bulunduğunu; geniş agregat inflow spike'larının BTC için 30 günlük ufukta baseline'ı net biçimde geçmediğini bildiriyor. Dolayısıyla tüm borsalara net inflow = spot alım gücü varsayımı reddedildi (https://cryptoquant.com/blog/6b045e0525900016f066580a-Stablecoin-Exchange-Reserves-What-the-Buying-Power-on-Exchanges-Really-Signals).
- Veri kalitesi: CryptoQuant API stablecoin flow endpoint'i wallet clustering güncellemeleri nedeniyle PIT doğruluğu sağlamadığını açıkça belirtiyor; sıkı tarihsel backtest için kabul edilmeyecek (https://userguide.cryptoquant.com/api/stablecoin-exchange-flows). Glassnode PIT exchange-netflow endpoint'i append-only/immutable tarihçe sunduğunu belirtiyor; fakat stablecoin/chain/interval desteği ve API erişimi ayrıca doğrulanmalı (https://docs.glassnode.com/basic-api/endpoints/pit). Dune CEX Flows 300+ entity/28 chain, hourly refresh, Aug 2022 başlangıç ve label'ın ilk sunulduğu tarihten itibaren PIT olduğunu; internal ve cross-CEX hareketleri ayrı sınıfladığını belirtiyor. Bu kaynak PUMP47 feasibility için ilk tercih; API/credit erişimi ve stablecoin kapsamı doğrulanmadı (https://dune.com/data/cex-flows).
- PUMP47 rafine kural: spot CEX external stablecoin netflow ana aday; derivatives netflow yalnızca teminat/volatilite bağlamı, tek başına yönsel bullish değil; cross-CEX/internal, mint/burn, bridge/wrapped ve treasury hareketleri ayrıştırılacak. Birincil USDT; USDC yalnızca PIT coverage varsa. Tamamlanmış 1h bucket; 1h primary, 3h/6h sabit ikincil. Özellikler: spot netflow / geçmiş 30d median absolute flow; yalnız geçmiş veriden robust z; dış kaynak cüzdan breadth; spot payı. Outcome +20% max high / 48h.
- Yeni karar: **PUMP47 TOP FEASIBILITY CANDIDATE, GENERAL AGGREGATE VERSION REJECTED; SPOT-ONLY PIT VERSION NOT TESTED**. PUMP47 plan dosyası bu gerekliliklerle güncellendi; commit 0f6435c30e7d35913faab3cc2fb25b64ac1b7ac2. Henüz veri indirme/özellik/test yok. PIT label veya historical spot-vs-derivatives sınıflaması doğrulanamazsa PUMP47 duracak ve PUMP46 sıradaki aday olacak.
- Ayrıntılı plan: `research/PUMP47_STABLECOIN_EXCHANGE_INFLOW_PLAN_2026-12-06.md`. MEAFLOW72/default branch değişmedi.


### 10.193. PUMP47 — ek kaynak denetimi ve hipotez daraltma (2026-12-06)

- Dune Stablecoins koleksiyonunun resmi dokümanı açılarak incelendi: 38 zincir; address-level 11 ekonomik fonksiyon kategorisi; transfer/activity-level 9 kategori (CEX, issuer, bridge, lending, DEX vb.). Ancak enriched tablolar Enterprise veri seti. Named-entity attribution (ör. belirli Coinbase sıcak cüzdanı) hâlen geliştirme aşamasında; entity etiketleri periyodik güncelleniyor ve zenginleştirilmiş etiketler pipeline run'larında yeniden hesaplanıyor. Bu ürünün strict historical PIT named-exchange label sağladığı varsayılamaz. Kaynak: https://dune.com/data/stablecoins.
- Dune CEX Flows ayrı ürün: 300+ exchange entity/28 chain; 28 Aug 2022 tarihinden saatlik geçmiş; label ilk sunulduğu tarihten itibaren PIT; internal/cross-CEX transferleri ayrı. Ancak tam PIT geçmiş API/Datashare ile ve sayfada Request access; fiyat/erişim ve stablecoin asset-level kapsama doğrulanmadı. Kaynaklar: https://dune.com/data/cex-flows ve https://dune.com/markets/cex-flows.
- CryptoQuant spot/derivatives aggregate stablecoin endpoint'i var; fakat kendi dokümanı PIT doğruluğu olmadığını söylüyor, bu nedenle historical OOS için kullanılamaz. https://userguide.cryptoquant.com/api/stablecoin-exchange-flows. Glassnode PIT endpoint dokümanı var; stablecoin asset + spot/derivatives ayrımı, plan entitlement ve tarihsel kapsam doğrulanmadı. https://docs.glassnode.com/basic-api/endpoints/pit.
- Literatür ilave: Ante, Fiedler & Strehle (2021), 1,587 adet >=$1m stablecoin transfer olayında BTC anormal getiri/hacim ve sender/receiver kategorilerine göre farklı etki bildiriyor; altcoin +20%/48h tahmini kanıtlamıyor. https://doi.org/10.1016/j.techfore.2021.120851. Kristoufek (2022) stablecoin arzı/market cap artışlarının çoğunlukla BTC/altcoin kazançlarını izlediğini, uzun vadede stablecoinlerin altcoinleri tetiklediği kanıtının olmadığını raporluyor; genel market-cap artışı trigger fikri reddedildi. https://doi.org/10.1186/s40854-022-00343-8.
- Sonuç: PUMP47 broad aggregate spot netflow bullish trigger fikri fazla kaba bulundu ve reddedildi. Yalnızca sender/receiver ekonomik kategori bazlı >=$1m on-chain transfer event-study hipotezi (unknown/whale, exchange, issuer/treasury yön matrisi; internal/cross-CEX/bridge/mint-burn ayrı) olası test adayı olarak tutuldu. Bu da PIT label erişimi ve veri maliyeti doğrulanana kadar **BLOCKED / NOT TESTED**. Kaynak erişimi doğrulanamazsa sıradaki test edilebilir hipotez PUMP46.
- PUMP47 plan güncellendi: `research/PUMP47_STABLECOIN_EXCHANGE_INFLOW_PLAN_2026-12-06.md`, commit 44c364237d05f8cb922f33343fea12226007b881. Hiçbir veri indirilmedi, özellik/test/canlı değişiklik yapılmadı. MEAFLOW72/default branch dokunulmadı.


### 10.194. PUMP48 — yatırımcı kaynaklı anormal ticker attention hipotezi (2026-12-06)

- PUMP_MASTER_LOG.md tam metninde Twitter/tweet/social/sentiment/attention araması yapıldı: önceki PUMP deney veya sonuç kaydı bulunmadı. PUMP11 Telegram scheduled-pump announcement/group-history target selection testidir; public Twitter/X investor-originated ticker mention zaman serisi değildir. Aynı şey olarak kabul edilmeyecek. PUMP11 doğal pump base-rate benchmark'ı değildir.
- Literatür: Maître, Pugachyov & Weigert, JBF 2025, 2018–2022 verisinde log investor ticker-tweet sayısı eksi trailing 30d ortalaması ile anormal dikkati ölçüyor; yatırımcı ticker tweetleri contemporaneous ve 1-day-ahead getirilerle pozitif ilişkili, official channel tweetleri aynı return predictability'yi göstermiyor. DOI https://doi.org/10.1016/j.jbankfin.2025.107518. Bu +20%/48h pump kanıtı değil.
- Ardia & Bluteau, IRFA 2024, 1,160 P&D olayı: pre-event abnormal tweet artışı ile abnormal return arasında pozitif anlamlı ilişki; cumulative abnormal tweetlerde 1 SD artış pre-event CAR'da 0.778% contemporaneous artışla ilişkili. Organize P&D event sample; organik pump tahmini değil. DOI https://doi.org/10.1016/j.irfa.2024.103479.
- Finance Research Letters 2024, 1,457 P&D olayında social-media buzz, düşük market cap/volume ve developer activity ile birlikte P&D görülme olasılığıyla ilişkili. DOI https://doi.org/10.1016/j.frl.2024.105861. Küçük/illiquid coin confounding riski açıkça kontrol edilecek.
- Ön kayıt: tamamlanmış saatlik investor-originated ticker mention log(1+count), geçmiş 30d same-coin baseline'a göre robust z; investor hesapları vs official/project hesapları ayrı; mention count ve unique author breadth ayrı. Telegram ve official posts primary feature dışında. Yalnız karar anında erişilebilir publication/first-seen timestamp. İlk aşamada sentiment modeli yok. Hedef +20% future max high / 48h; +10/+30 yalnız tanımlayıcı. PUMP48 tek başına, PUMP32 tek başına, birleşim ortak valid sample üzerinde kıyaslanacak.
- Veri fizibilitesi kapısı: tarihsel X/Twitter saatlik post timestamp, historical author/account classification, anchor symbol coverage, API/byte/credit maliyeti. Current bio/retrospective labels geçmişe taşınmayacak. Sadece günlük data varsa ayrı daily-only protokol; hourly early warning diye sunulmayacak. Erişim yoksa Telegram veya current dashboard ile ikame yok. Holdout kapalı.
- Karar: **PUMP48 STRONGEST NEW DIRECT-PUMP CANDIDATE / FEASIBILITY ONLY / NOT TESTED**; PUMP47 PIT exchange-flow erişimi engelli; PUMP46 cross-crypto return lead-lag ikinci planda. Sosyal veri indirilmedi, feature/test/canlı scanner değişmedi.
- Ayrıntılı plan: `research/PUMP48_INVESTOR_TICKER_ATTENTION_PLAN_2026-12-06.md`, commit f1cf017696e7478c5c3313ef3d70b46be1f0aa19.
- MEAFLOW72/default branch dokunulmadı.


### 10.195. PUMP49 — literatürde başarılı ayarların mevcut PUMP verisine eşlenmesi (2026-12-06)

- Fantazzini & Xiao (Econometrics 2023): 351 Binance/Pumpolymp P&D sinyali; en etkili kurulum orijinal dengesiz veri + Random Forest, 30s chunk, 60m rolling window, pump etiketi duyurudan 60m önceye genişletilmiş. RF 200 ağaç, max_depth 5. Rush order proxy: aynı milisaniyede gerçekleşen trade'leri grupla; mean/std rush-order hacmi, trade count std, volume mean/std, close price mean/std, hour/minute sin/cos. 3-sigma ile anormal hacim keşfi; olayların yaklaşık yarısında duyurudan önceki 1h'de belirgin abnormal volume. 50%, 0.18% (1–2m label prevalence), 2.6% (60m label prevalence) eşikleri incelendi; prevalence'e yakın eşik sensitivity'yi iyileştirdi. 24h pre-announcement daha kötü. ROC-AUC, H-measure, accuracy, sensitivity, specificity raporlandı; accuracy tek başına yanıltıcı. Kaynak https://www.mdpi.com/2225-1146/11/3/22.
- La Morgia et al.: 25s chunks + 7h rolling window RF F1 94.5%, precision 98.2%, recall 91.2% (kendi doğrulanmış P&D datasında); hızlı konfigürasyon 5s + 35m (önceki conference version'da 50m raporu var; sürümler birleştirilmeyecek). Rush-order mean/std, trade count, volume/price mean/std, chunk max/min price, cyclical time. Alarm cooldown 30m. Kaynak https://doi.org/10.1145/3561300 ve https://arxiv.org/abs/2105.00733.
- Maître et al. JBF 2025: abnormal investor ticker attention = log günlük ticker post sayısı - log trailing 30d mean; investor ticker posts contemporaneous/1-day-ahead returns ile ilişkili, official posts aynı etkiyi göstermiyor. Günlük return cross-section; saatlik +20%/48h pump doğrulaması değil. https://doi.org/10.1016/j.jbankfin.2025.107518.
- Ardia & Bluteau IRFA 2024: 1,160 organize P&D; 322 successful. 1m OHLCV/tweet, 2 gün öncesi–12h sonrası. Success label = event 5m volume, 2 günlük pencerenin en yüksek 3 hacim diliminden biri. Abnormal tweet = (tweet - training mean)/training std; abnormal return = actual 1m log return - expected training mean; +1 SD cumulative abnormal tweet, pre-event CAR'da +0.778% contemporaneous ilişki. https://doi.org/10.1016/j.irfa.2024.103479.
- Bizim 24 event/120 control örneklemimiz eşleştirilmiş; %16.7 event payı doğal canlı prevalansı değildir. Fantazzini & Xiao'nun %0.18 ve %2.6 probability thresholds değerleri onların scheduled-announcement etiketleme/prevalence tasarımına aittir; bizim +20%/48h hedefine kopyalanamaz. 50% de varsayılan kullanılmayacak.
- 1m candle verisi 25s/30s mikro yapı özelliklerini üretemez. aggTrades timestamp/ID/qty/price ile aynı-ms rush-order proxy gerekir. PUMP42C'nin 3 günlük/35 anchor kapsamı size-band ve inter-arrival CV testidir; tam rush-order mean/std + 30s/60m veya 25s/7h kombinasyonunu test etmiş sayılmaz. Ancak PUMP14/PUMP28 kodunda aynı-ms aggregation daha önce uygulanmış mı önce doğrulanmalı; teyitsiz tekrar yapılmayacak.
- Karar: **PUMP49 LITERATURE BENCHMARK ONLY**. En transfer edilebilir aday rush-order microstructure; önce PUMP14/PUMP28 exact code/result audit, sonra full anchor aggTrades coverage/byte audit. Model/threshold testi henüz yok. Önerilen metrikler recall, FPR, precision, PR-AUC, ROC-AUC, lift, false alerts/coin-day, median lead-time, cohort/symbol stability; calibration yalnız natural-prevalence chronological validation'da.
- Ayrıntılı rapor: `research/PUMP49_LITERATURE_BENCHMARK_CURRENT_DATA_2026-12-06.md`, commit 23e92fd07503b4c44d086620734cc2302355d159. MEAFLOW72/default branch değişmedi.


### 10.196. PUMP50 — PUMP49 mevcut aggTrades artifact kapsama denetimi (2026-12-06)

- PUMP49'un 24 event + 120 control örneklemi için mevcut Actions artifact'lerinin gerçek ham aggTrades kapsaması denetlendi.
- Artifact 15939447791 (`pump14-raw-aggtrades-and-features`), 14,150,848 byte / 14.151 MB. Yalnızca 4 sembol ve 25 sembol-gün içeriyor: FUS 7 gün, PORTAL 7 gün, ZEREBRO 7 gün, LPT 3 gün. İç manifestte raw daily aggTrades ZIP'leri ve 1m/5m türetilmiş CSV'ler var. Bu kapsam PUMP49'un 144 anchor'ı değil.
- Artifact 15941269218 (`pump14-event-control-aggtrades`), yaklaşık 51.95 MB. ZIP indirilmeden workflow run 47541951755 ve kaynak YAML incelendi: pairs.csv yalnızca FUS/LPT/PORTAL/ZEREBRO için 4 event + 4 control çifti tanımlıyor. PUMP49'un 24+120 örneklemini karşılamıyor.
- PUMP24–PUMP27/PUMP36'daki 144 satırlık kompakt geliştirme tablosu fiyat/market-basket feature'larıdır; raw aggTrades değildir. PUMP42C'nin 35 anchor / 3 gün raw aggTrades örneği ise small-size/inter-arrival CV çalışmasıdır; PUMP49'un 144 anchor tam mikro yapı geçmişi değildir.
- Dolayısıyla **PUMP49 için mevcut artifact'lerden tam aggTrades kapsaması doğrulanamadı**. Aynı-ms + aynı aggressor yönü rush proxy PUMP14'te zaten uygulandı; yeniden yeni hipotez gibi sunulmayacak.
- Yeni Binance market ZIP'i indirilmedi. Yalnızca önceden var olan 14.151 MB Actions artifact'i dosya/manifest incelemesi için indirildi. 51.95 MB artifact indirilmedi. 162.3 MB PUMP24–PUMP27 artifact'i de indirilmedi.
- Karar: **PUMP49 LITERATURE BENCHMARK ONLY / FEATURE TEST NOT RUN / DATA COVERAGE BLOCKED**. Sıradaki izinli adım: exact 24 event +120 control anchor symbol/timestamp manifestini dondurmak, seçilen lookback için unique symbol-day listesini üretmek ve yalnız HEAD ile HTTP status/content-length denetimi yapmak. Herhangi bir boyut bilinmiyorsa veya toplam 100,000,000 byte'ı aşarsa indirme yok; eşik/model testi yok.
- Ayrıntılı rapor: `research/PUMP50_PUMP49_AGGTRADES_COVERAGE_AUDIT_2026-12-06.md`. Yeni market data 0 byte; feature/model/threshold testi yok; holdout açılmadı; canlı scanner/alert/order değişmedi; MEAFLOW72/default branch unchanged.



### 10.197. PUMP51 — PUMP49 literature microstructure benchmark (2026-12-06)

- PUMP50 HEAD gate passed: 128/128 archive URLs HTTP 200 with known Content-Length; estimated total 90,688,921 bytes (90.689 MB), below the 100 MB cap.
- PUMP51 downloaded 128 aggTrades daily archives (actual 90,688,921 bytes); all 128 passed Binance .CHECKSUM SHA-256 and ZIP CRC. Raw ZIPs deleted after parsing; compact output artifact only (101,301 bytes). Frozen sample: 144 anchors, 24 events, 120 controls, 24 symbols. Leave-one-symbol-out CV (24 groups), Random Forest 200 trees/max_depth=5, original imbalance, no tuning.
- ROC-AUC / PR-AUC (AP): price-only baseline **0.7427 / 0.3683**; microstructure 30s/60m **0.5660 / 0.1946**; 25s/7h **0.5434 / 0.1993**; separate fast 5s/35m **0.5208 / 0.2433**. Combined with price features: 30s/60m **0.6955 / 0.2874**; 25s/7h **0.6969 / 0.2715**; 5s/35m **0.6830 / 0.2914**. Thus every rush-microstructure-only configuration underperformed the price-only baseline; adding these features also reduced both ROC-AUC and PR-AUC versus price-only.
- 5s/35m microstructure-only at diagnostic 0.5 threshold flagged only 3 rows (2 event, 1 control); despite 66.7% point precision, ROC-AUC was 0.5208 and top-20 precision 10%, so not robust. Threshold 0.5 is diagnostic only; 16.7% matched-sample event share is not live prevalence.
- PUMP32 deterministic rule on the same 144 rows: 35 candidates (15 event/20 control), precision 42.86%, recall 62.50%, control FPR 16.67%. This is a fixed-rule result, not equivalent to the cross-validated model metrics.
- Decision: **PUMP49 RUSH-ORDER MICROSTRUCTURE NO ADDED VALUE / NO PROMOTION**. No threshold sweep or tuning on the same sample; do not repeat same-ms grouping as novel. The sample is reused PUMP24–PUMP27 development data, not independent OOS; no live scanner/alert/order change.
- Workflow run 47677881937; result artifact 15999112809. Detailed report: `research/PUMP51_PUMP49_MICROSTRUCTURE_RESULTS_2026-12-06.md`. MEAFLOW72/default branch unchanged.



### 10.198. PUMP52 — Rose (@rose) Telegram yöntem denetimi (2026-12-06)

- Kullanıcının ekran görüntüsü: “Rose 🌹”, 84.5K abone. TeleAdda 6 Dec 2026 itibarıyla @rose için 84,516 abone bildiriyor; ana kanal ve RoseStreetTradingCollection bağlantıları eşleşiyor. Benzer isimli Rose Premium/Signals kanallarıyla karıştırılmayacak.
- Kamuya açık @rose post örneklerinde gözlenen yöntem aileleri: (1) 4h EMA25 çevresinde birikim + günlük direnç kırılımı; accumulation breakout sonrası daily retest; EMA200/MA200 ve ana trend direnci kırılımı; (2) 50+ günlük range, 500/600 günlük accumulation, U-shape/ascending triangle; (3) fiyat-OI yön ayrışması, Bitfinex long positioning azalması, ATH civarı max negative funding; (4) BTC'ye göre 30d/90d ve multi-month relative strength, mid/large-cap lider rotasyonu; (5) macro bull phase, Wave-5/S2/S3 kavramları; (6) market cap ve narrative/peer bağlamı.
- Kamuya açık örnekler tam mekanik sistem/entry/exit/stop veya doğrulanmış tam işlem defteri sunmuyor. Rose'un postları çoğunlukla kısa metin ve chart-image tabanlı discretionary analiz. Üçüncü taraf CryptoFlash'in 276-post incelemesi de birçok call'da entry/target/stop ve sistematik loss follow-up olmadığını iddia ediyor; bu bağımsız doğrulanmış performans kaydı değil.
- Master log taraması: EMA25/EMA200/MA200 kelimeleri önceki deneylerde yok; açık multi-timeframe EMA25 + daily resistance breakout/retest kuralı test edilmemiş. PUMP10/12/13 drawdown-volume-recovery/momentum; PUMP32/34/35 price momentum/recovery/range/BTC excess return ailelerini test etti; benzer ama aynı birleşik yapı değil. “retest” tek önceki kayıt PUMP28'de alakasız flow-filter notu. PUMP09 OI/funding aday aileleri veri schema/timestamp/PIT belirsizliği yüzünden bloke; OI/funding test edilmiş gibi sunulmayacak.
- Yeni aday PUMP52: daily EMA25 trend rejimi (EMA200/MA200 ayrı sabit variant); 4h EMA25 etrafında range compression; base-age 30–60d ve 180–600d kohortları ayrı; önceki barlardan hesaplanan daily resistance breakout ardından tamamlanmış retest hold; break-and-run ve break-and-retest ayrı entry; BTC-relative 30d/90d ve peer/narrative rank; market-cap/liquidity stratification. Outcome +20% future max high / 48h; +10/+30 descriptive. Metrikler recall/FPR/precision/false alerts per coin-day/median lead/return distribution/cohort stability. “S2/S3/wave5/cheap” gibi öznel etiketler objective PIT tanımı olmadan kullanılmayacak.
- Sıradaki adım yalnızca mevcut PUMP10/PUMP12 hourly panelin geçmiş uzunluğunu ve 30–600d base hesaplama kapsamasını denetlemek. Bilinen panel yalnızca 4 sembol, exploratory. PUMP24–27 144 anchor'ı PUMP32/35/49/51'de tekrar kullanıldı; untouched OOS değil. OI/funding veri sorunu çözülmeden indirilmeyecek.
- **Karar: PUMP52 DISTINCT PRICE-STRUCTURE HYPOTHESIS / NOT TESTED / INVENTORY FIRST.** Veri indirme yok; feature/model testi yok; holdout açılmadı; live scanner/alert/order değişmedi. MEAFLOW72/default branch unchanged.
- Ayrıntılı rapor: `research/PUMP52_ROSE_TELEGRAM_METHOD_AUDIT_2026-12-06.md`.


### 10.199. PUMP52 — Rose-style price-structure backtest (2026-12-06)

- Existing PUMP10 QA artifact `15884941676` inspected locally; no new data download. Hourly panel has 63,310 rows, 2,635 complete daily coin-bars, four symbols (FUS 533 days; LPT 701; PORTAL 701; ZEREBRO 700). 239 positive daily labels / 2,396 negative for future +20% high in 48h (9.07%); overlapping positive days are not independent events.
- Definitions: daily close > prior 20 completed daily-bar high; close > EMA25; optional EMA200; retest = within 5 completed daily bars low revisits breakout level within +1%, close >= level -0.5%, and above EMA25. Base compression caps: 30d/60d <=70%; longer 180–600d windows audited. 48h per-symbol cooldown.
- Results: 20d breakout + EMA25: 36 signals, 13 hits, precision 36.11%, positive-day recall 5.44%, control FPR 0.960%. **Plus EMA200: 15 signals, 7 hits, 8 false; precision 46.67%, recall 2.93%, control FPR 0.334%.** Retest + EMA25: 22 signals, 4 hits, precision 18.18%, recall 1.67%, FPR 0.751%. Breakout + 30d range<=70%: 11/2, 18.18%; +60d range<=70%: 7/2, 28.57%. Long base filters 180–600d sparse/empty. 4h EMA25 proximity <=3% poor (2/0); 4h rising no meaningful improvement.
- Best candidate temporal split with 48h cooldown: 2025 4 signals/2 hits (50%); 2026 11/5 (45.45%). 2026 base positive-day rate 107/1,348 = 7.94%; false alerts 6/1,348 = 0.00445 per coin-day. PUMP10 2026 decline15_recovery_volume reference: 10/38 precision 26.32%, 28 false / 1,340.17 coin-days = 0.02089 false per coin-day; comparison directional only because cooldown differs (24h vs 48h).
- Decision: **PUMP52 daily 20d breakout + EMA25 + EMA200 = promising development candidate / NOT VALIDATED / NO PROMOTION.** Retest did not improve; base-compression filters degraded or sparse. Variant inspection on this same four-symbol panel contaminates any claim of independent 2026 OOS. Next validation needs broad PIT universe, delisted symbols, chronological event/symbol purge, BTC-relative strength and market-cap/liquidity controls. BTC reference unavailable in current artifact; OI/funding remains blocked by PUMP09 PIT/schema issues.
- Reproduction script: `research/pump52_rose_structure_backtest.py`; report: `research/PUMP52_ROSE_STRUCTURE_BACKTEST_RESULTS_2026-12-06.md`. No live alert/order/scanner change; MEAFLOW72/default branch unchanged.


### 10.200. PUMP53 — PUMP45/PUMP32 + PUMP52 AND-gate (2026-12-06)

- Reopened exact PUMP45 scanner source and PUMP52 report/script. Key correction: PUMP45 has no ranking score; it alphabetically sorts USDT perpetual symbols, truncates to `--max-symbols`, then emits PUMP32 matches. +20% is `event_threshold_not_forecast`, not a forecast.
- Existing PUMP10 artifact 15884941676 has 63,310 hourly rows / 4 symbols / 2,635 daily bars, but not the 1m data needed for exact PUMP45 replication. PUMP32 proxy was therefore calculated hourly (12h close return >=1.15%; 3h return < half of 12h; 18h low recovery >=3%) and sampled at the last hourly close of each completed daily bar, synchronized to PUMP52. No new download.
- With 48h per-symbol cooldown: hourly PUMP32 proxy alone 462 signals / 47 hits / 415 false, precision 10.17%, positive-day recall 19.67%, control FPR 17.32%; PUMP52 alone 15 / 7 / 8, precision 46.67%, recall 2.93%, FPR 0.334%; **AND both 9 / 4 / 5, precision 44.44%, recall 1.67%, FPR 0.209%**; OR either 469 / 51 / 418, precision 10.87%, recall 21.34%, FPR 17.45%.
- AND gate did not improve PUMP52 precision (44.44% vs 46.67%); it removed 3 of 7 PUMP52 hits for only 3 fewer false alerts. No promotion. These are exploratory proxy metrics, not exact PUMP45 results: 4-symbol development panel, overlapping daily labels, PUMP52 panel reused, hourly approximation instead of PUMP45's exact 1m data.
- Decision: **PUMP53 AND-GATE NO IMPROVEMENT / NOT PROMOTED.** Exact next test needs synchronized 1m + daily data, broad PIT universe, fresh chronological event/symbol-purged sample. No threshold tuning, no holdout opened, no live scanner changes. MEAFLOW72/default unchanged.
- Report: `research/PUMP53_PUMP45_PUMP52_COMBINED_BACKTEST_2026-12-06.md`.



### 10.201. PUMP53 devamı — mevcut 1m/aggTrades artifact kapsam denetimi (2026-12-06)

- Actions artifact envanteri 442 kayıt üzerinden tarandı. PUMP14 adıyla çok sayıda event/control ve forward-validation artifact'i mevcut; ancak isimleri tek başına PUMP45/PUMP52 birleşik backtest veri kapsamını kanıtlamaz.
- Artifact 15939447791 `pump14-raw-aggtrades-and-features` indirildi (14,150,848 byte / 14.151 MB; önceden var olan Actions artifact'i, yeni piyasa verisi indirilmedi). ZIP içeriği: 25 sembol-gün; FUS 7 gün, PORTAL 7 gün, ZEREBRO 7 gün, LPT 3 gün. 1m/5m türetilmiş CSV'ler mevcut; raw daily aggTrades ZIP'leri de var.
- Bu artifact, PUMP45'in 18 saatlik **kesintisiz** Binance 1m kline penceresini birebir sağlamıyor: CSV'ler aggTrades'den türetilmiş ve işlem olmayan dakikaların tam kline dizisi olarak varlığı doğrulanmadı. Ayrıca 4 sembol ve 25 coin-gün, günlük EMA200 + 20 günlük breakout koşulunu güvenilir biçimde hesaplamak için yeterli geçmiş değil. Sembollerin seçilmiş event-anchor çevresindeki günleri olması da evren/örneklem yanlılığı yaratır.
- Ayrı PUMP14 forward-validation artifact 15950673446 (6,443,265 byte) incelendi: tek sembol SYSUSDT, 24 gün, 34,182 dakika satırı; PUMP-02 event/control eşleştirmesi için hazırlanmış, PUMP32/PUMP52 birleşik testinin geniş evreni değil.
- Dolayısıyla bu iki artifact, PUMP53'ün eksik kalan gerçek 1m + günlük EMA200 doğrulamasını kapatmıyor. Mevcut 14.151 MB artifact'in 1m CSV'lerini PUMP45 kline verisiymiş gibi kullanmak veya 4 coinlik seçilmiş pencereyi bağımsız doğrulama saymak metodolojik olarak hatalı olur.
- Karar: **PUMP53 EXACT REPLICATION DATA STILL BLOCKED.** Daha geniş point-in-time sembol evreni ve her sembol için en az 200 günlük günlük OHLCV geçmişi + sinyal öncesi 18 saat kesintisiz 1m kline gereklidir. Bu koşullar olmadan PUMP53/PUMP54 performans iddiası veya eşik optimizasyonu yapılmayacak. Yeni Binance market ZIP'i indirilmedi; canlı scanner/alert/order ve MEAFLOW72/default branch değiştirilmedi.


### 10.202. PUMP53 devamı — 1m PUMP32 kuralı küçük örneklem sanity-check (2026-12-06)

- Artifact 15939447791 içindeki 1m CSV'ler kontrol edildi: 25 coin-günün 23'ünde 1,440/1,440 dakika; PORTAL 2026-11-25 ve ZEREBRO 2026-10-10 günlerinde 1,439 dakika. Aynı sembolde ardışık günler birleştirilerek kesintisiz segmentler oluşturuldu; 48h gelecek pencere ve 18h geçmiş koşulu için en az 3,960 dakikalık segment şartı uygulandı.
- PUMP45/PUMP32 kodundaki kural birebir 1m fiyat serisine uygulandı: son 18 tamamlanmış dakikanın değil, **18 saatlik 1,080 mum penceresinin** en düşük low'una göre recovery >=3%; 12h close return >=1.15%; 3h close return < 12h return'in yarısı. Mevcut scanner kodundaki indeksler aynen kullanıldı.
- Yalnızca 7 kesintisiz segment 48h gelecek hedefiyle hesaplanabilir uzunluktaydı. Bu segmentlerde **1 sinyal** bulundu (PORTALUSDT, 2026-12-02 23:45 UTC); sonraki 48h maksimum high +13.16%, +20% etiketi yok. Bu, tek sinyalli ve seçilmiş event-anchor coin-günlerinden oluşan örneklem olduğundan precision/recall veya başarı oranı tahmini değildir.
- Bu test, PUMP53 saatlik proxy'nin yerine geçecek geniş validasyon değildir; yalnızca gerçek 1m formülünün mevcut küçük artifact üzerinde çalıştığını doğrulayan sanity-check'tir. PUMP52'nin günlük EMA25/EMA200 ve 20 günlük breakout koşulları için 200 günlük günlük geçmiş mevcut değil.
- Karar: **PUMP32 EXACT-1M SANITY CHECK ONLY / NO PERFORMANCE CLAIM.** PUMP53 birleşik sistem için aynı zaman damgalarında günlük 200+ bar geçmişi ve geniş PIT evreni sağlanmadan AND-gate yeniden hesaplanmayacak. Yeni market data indirilmedi; canlı scanner/alert/order ve MEAFLOW72/default branch değişmedi.


### 10.203. PUMP53 devamı — geniş Actions artifact envanteri ve veri uygunluğu denetimi (2026-12-06)

- Önceki 10.201–10.202 kayıtları ve ana defterdeki PUMP32/PUMP52 kısıtları esas alındı. 442 Actions artifact'inin beş sayfalı metadata envanteri yeniden tarandı; yeni market verisi indirilmedi.
- Büyük görünen PUMP32/PUMP33/PUMP34 artifact'lerinin workflow job adımları incelendi:
  - pump32-combined-pricepath-validation artifact 15955804299 (162,307,282 byte), run 47575576826
  - pump33-range-confirmation-validation artifact 15956697634 (184,606,842 byte), run 47577403605
  - pump34-or-range-validation artifact 15959961165 (147,464,574 byte), run 47583817703
  Her üç workflow da PUMP02 event/control artifact'ini indiriyor, frozen sample ve bounded archive download doğrulaması yapıyor, ardından anchor/range değerlendirmesi ve raw data/results upload ediyor. Bu büyük artifact'ler geniş ve kesintisiz coin-gün evreni olduğuna dair kanıt değildir; daha önce tanımlı event/control örnekleri çevresindeki veri paketleridir. PUMP53 için yeni bağımsız sürekli panel yerine kullanılamaz.
- PUMP37 Spot basis artifact'leri 15979886770 ve 15978934316 (her biri 728,413 byte) farklı feature ailesidir ve PUMP45'in tam 1m + PUMP52'nin 200+ günlük günlük OHLCV ihtiyacını karşılamaz. PUMP36 market-basket artifact'i 15960815175 (9,170,291 byte) BTC 5m arşivleri ve frozen development anchors üzerinde geliştirme testidir; PUMP53'ün geniş 1m/daily PIT paneli değildir.
- Envanterde çok sayıda pump14-forward24h-new-symbols artifact'i bulunuyor. Ancak isim ve boyut metadata'sı tek başına her sembolde kesintisiz 1m kline, 200+ günlük OHLCV geçmişi veya ortak karar timestamp'i kanıtlamaz. Bu nedenle bunlar uygun veri olarak varsayılmadı; mevcut kapsam denetimi sonucu değişmedi.
- Sonuç: PUMP53 exact replication için uygun, geniş, point-in-time ve kesintisiz 1m + daily panel mevcut Actions artifact'lerinden doğrulanamadı. Büyük event/control ZIP'lerini sırf boyutları büyük diye indirmek veri uygunluğu sağlamayacağı için indirme yapılmadı.
- Karar: **PUMP53 DATA STILL BLOCKED / NO NEW TEST / NO THRESHOLD TUNING.** Geçerli sonraki yol, yeni geniş PIT paneli oluşturmadan önce sembol-zaman evreni ve gerekli 200 günlük daily + 1m pencereyi açıkça manifestlemek, ardından yalnız HEAD/Content-Length ile maliyeti ölçmektir. 100,000,000 byte sınırı aşılırsa ayrıca onay olmadan indirme yok.
- Canlı PUMP32/PUMP45 scanner, uyarılar ve emirler değişmedi; PUMP32/PUMP33/PUMP34 holdout'ları açılmadı; default/main branch ve MEAFLOW72 dokunulmadı.


### 10.204. PUMP53 devamı — MEAFLOW-72 mevcut veri varlıkları ve yeniden kullanım denetimi (2026-12-06)
- Kullanıcı talebi üzerine PUMP tarafında yeni veri indirmek yerine `MeaAi/mea` deposunun `MEAFLOW-72`, `research/binance-data-pipeline` ve `main` dallarındaki mevcut dosyalar ile Binance veri edinim workflow/QA raporları incelendi.
- Git ağacı denetimi: `MEAFLOW-72` dalında ve `research/binance-data-pipeline` dalında ortak kalıcı piyasa veri dosyası olarak `ETHUSDT_5m.csv` bulundu; boyutu 23,808,806 byte (~23.81 MB). Dosya başlığı `timestamp,open,high,low,close,volume`; ilk kayıt 2021-12-31 21:00:00. Son timestamp bu denetimde doğrulanamadı. main dalında da aynı tek CSV veri dosyası var. Bu dosya ETHUSDT 5m OHLCV'dir; 1m aggTrades veya geniş sembol evreni değildir.
- `MEAFLOW-72/.github/workflows/binance-research.yml` ve `research/binance_public_pipeline.py` incelendi. Workflow, Binance Vision USD-M resmi aylık 1m klines + aggTrades arşivlerini ve 30 saniyelik BookDepth verisini edinip feature/QA üretmiş. `qa_report.json` açıkça 2024-05–2024-06, BTCUSDT/ETHUSDT/SOLUSDT kapsamasını doğruluyor. Her sembolde 2 ay 1m klines: Mayıs 44,640 ve Haziran 43,200 satır; tüm 6 sembol-ay için 1m missing-minute gap 0. AggTrades arşivleri aynı sembol-aylarda SHA256 ile doğrulanmış; ancak ham aggTrades boyutları çok büyük (sembol-ay başına yaklaşık 219–549 MB).
- Kritik saklama bulgusu: workflow son adımında `research-output` klasörünü `rm -rf` ile siliyor ve yalnızca küçük QA/feature/backtest JSON raporlarını `research-results/` içine commit ediyor. Workflow'da market-data ZIP/CSV feature'larını kalıcı artifact olarak upload eden bir adım yok. Bu nedenle 2024 Mayıs-Haziran 1m klines, aggTrades ve BookDepth verileri daha önce indirilmiş ve test edilmiş, fakat mevcut repo ağacında ham/feature dosyaları olarak saklanmıyor; QA raporları yalnızca manifest/özet bilgiyi koruyor.
- MEAFLOW-72 `research-results/orderflow_diagnostic.json`, `bookdepth_signal_diagnostic.json`, `report_strategy_backtest.json` gibi dosyalar da özet/sonuç JSON'larıdır; yeniden PUMP taraması için ham dakikalık serinin yerine geçmez. BookDepth raporu 30s snapshot'lardan türetilmiş 1m depth feature'larını tanımlar, ancak dosyalar workflow sonunda silinmiştir.
- Yeniden kullanım kararı: Kalıcı `ETHUSDT_5m.csv`, PUMP52 günlük EMA25/EMA200 ve 20-gün breakout hesapları için 5m'den günlük OHLCV türetme yönünden adaydır; önce son timestamp, kesintisizlik ve kolon/volume QA yapılmalıdır. Ancak tek sembol olması ve 5m frekansı nedeniyle PUMP45/PUMP32'nin exact 1m kuralını geniş evrende yeniden üretmez; aggTrades rush-order mikro yapısını da sağlamaz. Mayıs-Haziran 2024 1m/aggTrades/BookDepth veri kapsamı geçmişte var olmuş ama şu an kalıcı dosya olarak bulunamamıştır.
- Yeni veri indirilmedi (0 byte). Hiçbir PUMP eşiği veya model testi yapılmadı. Sıradaki adım, mevcut 23.81 MB ETHUSDT_5m.csv dosyasını salt-okunur QA ile doğrulamak ve PUMP52 için yalnızca bu tek sembollük geliştirme/yardımcı kullanımın sınırlarını belirlemek; PUMP45 exact test için yeniden indirme önermek yerine mevcut PUMP14/MEAFLOW kayıtlarında başka kalıcı 1m dosyası olup olmadığını ayrıca aramaktır.
- Canlı PUMP scanner/alert/order, MEAFLOW72 ana stratejisi ve default/main branch değiştirilmedi.


### 10.205. PUMP54 — PUMP32 exact 1m kuralının mevcut PUMP34 event/control arşivinde replay testi (2026-12-06)
- Kullanıcının devam talebi üzerine yeni piyasa verisi indirmek yerine mevcut GitHub Actions artifact 15959961165 (PUMP34; ZIP 147,464,574 byte) yeniden kullanıldı. Arşiv içindeki 202 sembol-gün aggTrades ZIP'i okundu; 286,921 işlem içeren dakika grubu, 16 sembol. Yeni market-data indirme: 0 byte.
- PUMP34 analiz dosyası yalnızca 14 benzersiz olay anchor'ı ve 69 geçerli eşleştirilmiş kontrol kararı içeriyor (manifestte başlangıçta 16 olay/80 kontrol seçilmişti; 2 olay ve 11 kontrol analiz çıktısına girmemiş). Değerlendirme kapsamı bu nedenle 14 olay + 69 kontrol ile sınırlıdır.
- PUMP32 sabit kuralı, karar anından önce tamamlanmış 1m trade-price barları üzerinde aynen uygulandı: 12h close return >=1.15%; 3h close return < 12h return'in yarısı; son 18h minimum low'dan recovery >=3%. İşlem olmayan dakikalar son işlem fiyatıyla ileri taşındı. Olay karar anı, PUMP34'ün ölçtüğü gerçek event-onset zamanından 360 dakika önce; kontrol karar anları PUMP34'teki onset-offset hizalamasından alındı. Eşik tuning yapılmadı.
- Sonuç: olay tarafında **5/14** anchor sinyal aldı (**%35.71 recall**); kontrol tarafında **14/69** sinyal aldı (**%20.29 control FPR**). Eşleştirilmiş örneklemde sinyal verilen 19 kararın 5'i olay olduğundan **%26.32 precision**. Olay ve kontrol kararları aynı coin-gün evreninden değildir; bu precision yalnızca bu seçilmiş eşleştirilmiş örneklem oranıdır, canlı prevalans tahmini değildir.
- Teknik sınırlama: PUMP34 raw arşivi Binance aggTrades'tir, resmi 1m kline değildir. OHLC trade kayıtlarından dakika bazında yeniden kuruldu; işlem olmayan dakikalar forward-fill edildi. Bu, trade-price tabanlı PUMP32 replay'idir; orijinal kline dosyasıyla bit düzeyinde eşitlik iddia edilmez. PUMP34 de önceden seçilmiş event/control anchor paketi olduğundan geniş sürekli evren OOS testi değildir.
- Karar: **PUMP32 RULE FAILS THE 60% EVENT-RECALL GATE ON THIS REPLAY (35.7%); CONTROL FPR 20.3%; NO PROMOTION.** Bu sonuç önceki PUMP32 8/14 (%57.1) örneklemiyle birleştirilmedi; farklı örneklem/protokol. Yeni eşik araması yapılmadı. Bir sonraki anlamlı test için daha geniş, sürekli ve point-in-time 1m kline evreni gerekir; mevcut artifact bu ihtiyacı karşılamaz.
- Canlı scanner/alert/order değişmedi; MEAFLOW72/default branch ve ana strateji değiştirilmedi. Ayrıntılı yeniden üretim bu kayıt girdisindeki tanım ve mevcut artifact 15959961165 ile sınırlıdır.


### 10.206. PUMP55 — PUMP52 arşivini yeniden indirip bağımsız kod yürütmesiyle tekrar üretme (2026-12-06)

- Kullanıcı talebi: "İndirip tekrar test et pump 52 yi". PUMP52'nin sabit Rose-style günlük fiyat yapısı kuralı korunarak mevcut PUMP10 continuous panel Actions artifact'i yeniden indirildi: artifact ID 15884941676, ZIP 9,903,208 byte (~9.90 MB). Dosya içeriği: hourly features, archive manifest, QA summary ve önceki rule metrics. Ham dakika arşivleri bu artifact içinde yok; yeniden indirilen dosya türetilmiş saatlik paneldir.
- Test kodu, kayıtlı `research/pump52_rose_structure_backtest.py` ile aynı hesaplama akışını bağımsız Python yürütmesinde yeniden kurdu: saatlik veriden yalnızca 24/24 bar içeren tam günlük OHLCV barları üretildi; prior-20-day high, günlük EMA25/EMA200, sonraki 48 saatin maksimum high hedefi ve sembol başına 48 saat cooldown hesaplandı. Sinyal sonrası +20% max-high etiketi kullanıldı. Threshold tuning yapılmadı.
- QA kapsamı tekrar doğrulandı: 63,310 hourly rows kaynak panel; 4 sembol (FUSDT, LPTUSDT, PORTALUSDT, ZEREBROUSDT); 2,635 tam günlük coin-bar; 239 pozitif ve 2,396 negatif günlük etiket; pozitif günlük oranı %9.07. Günlük karar aralığı 2025-01-03–2026-12-04 UTC.
- Sonuçların yeniden üretimi:
  - 20g breakout + close > EMA25: 36 sinyal, 13 hit, 23 false alert; precision %36.11, positive-day recall %5.44, control FPR %0.960.
  - 20g breakout + close > EMA25 + EMA200: 15 sinyal, 7 hit, 8 false alert; precision %46.67, positive-day recall %2.93, control FPR %0.334.
- Sonuçlar 2026-12-06 tarihli PUMP52 önceki raporuyla aynı. Bu, kod/hesaplama tekrarlanabilirliğini doğrular; yeni bağımsız piyasa örneklemi değildir. Yeniden indirilen ZIP aynı eski dört-sembollü türetilmiş paneldir; yeni coin veya yeni tarih piyasa verisi indirilmedi (0 byte yeni piyasa verisi). Dolayısıyla sonuç PUMP52'nin bağımsız OOS başarısını artırmaz ve dört sembol kapsamı/overlapping positive daily labels sınırlamaları devam eder.
- Karar: **PUMP52 REPLAY REPRODUCED / PROMISING DEVELOPMENT CANDIDATE ONLY / NOT VALIDATED.** EMA25+EMA200 varyantı yüksek precision fakat yalnızca 7/239 pozitif günlük etiketi yakalıyor; yüksek kaçırma oranı nedeniyle tek başına geniş erken uyarı çözümü değil. Yeni eşik araması yapılmadı. Sonraki geçerli adım, daha geniş sembol evreni ve delisted coin'leri içeren point-in-time günlük OHLCV paneli indirmek; indirme öncesi sembol/tarih manifesti ve toplam byte tahmini çıkarmak, 100,000,000 byte sınırını aşmamak.
- Canlı PUMP scanner/alert/order değişmedi; MEAFLOW72/default branch ve ana strateji değiştirilmedi. Sadece `research/pump14-microstructure-sample` dalındaki PUMP ana kayıt defterine bu replay sonucu eklendi.


### 10.207. PUMP53 birleşik sürüm — veri ve karar-zamanı ön kaydı (2026-12-06)

- Kullanıcı düzeltmesi: devam edilecek deney PUMP52 tek başına değil, **PUMP53 birleşik AND-gate** sürümüdür.
- Sabit mantık: PUMP32/PUMP45 exact 1m koşulu (12h return >=1.15%; 3h return < 0.5 × 12h return; 18h recovery >=3%) AND PUMP52 günlük koşulu (tamamlanmış günlük kapanış > önceki 20 tamamlanmış günlük high; close > EMA25 ve EMA200). Hedef, karar anından sonraki 48h içinde +20% maksimum high; PUMP32/PUMP52 kurallarının eşikleri değiştirilmeyecek.
- Örneklem adayı: mevcut `PUMP32_SAMPLE_MANIFEST_2026-12-06.json` içindeki 16 olay + 80 eşleştirilmiş kontrol. Bu örneklem daha önce PUMP32 için feature-blind ve coverage-quartile/seed yöntemiyle sabitlenmişti; PUMP53 için yeniden örneklem seçilmeyecek.
- Karar zamanı protokolü: her olay/kontrol anchor'ı için anchor'dan önceki en son tamamlanmış UTC günlük kapanışı kullanılacak. PUMP32 1m penceresi bu günlük kapanış timestamp'inde bitecek; PUMP52 daily EMA/breakout yalnızca aynı anda tamamlanmış günlük barları kullanacak. Gelecek/henüz kapanmamış günlük mum yok.
- Veri ihtiyacı: her sembol için EMA200 ısınma payı içeren günlük OHLCV; her karar zamanı için 1,080 tamamlanmış 1m mum ve sonraki 48h hedef penceresi. Günlük ve 1m Binance USD-M Futures Vision arşivleri için önce HEAD/Content-Length + checksum erişim manifesti çıkarılacak; yalnızca tüm zorunlu partition'lar erişilebilir ve toplam indirme <=100,000,000 byte ise indirme başlayacak. Üst sınır aşılırsa indirme duracak ve boyut/alternatif kapsam raporlanacak.
- Ölçüm: PUMP32 tek başına, PUMP52 tek başına ve AND birleşik sürümü aynı karar zamanları/aynı geçerli satırlar üzerinde karşılaştırılacak. Signals, hits, false alerts, precision, event recall, control FPR, sembol ve yıl kırılımı; eksik veri ve etiket geçersizliği ayrı raporlanacak. Olay/kontrol eşleştirilmiş precision doğal piyasa prevalansı diye sunulmayacak. 16/80 örneklem keşif doğrulamasıdır; bağımsız geniş evren OOS iddiası değildir.
- Mevcut önceki PUMP53 saatlik proxy sonucu (AND 9/4 hit, precision %44.44) yalnızca proxy karşılaştırmasıdır; yeni exact testin yerine geçmez.
- Durum: **PRE-REGISTERED / DATA NOT DOWNLOADED / EXACT TEST NOT RUN.** Bu oturumda Binance dış bağlantısı başarısız olduğundan ve GitHub Actions çalıştırma yetkisi bulunmadığından veri indirilmiş veya yeni test yapılmış gibi raporlanmayacak. Sonraki teknik adım: HEAD-only manifest + byte gate betiği ve manuel çalıştırılabilir Actions workflow oluşturmak.
- Canlı PUMP tarayıcısı/uyarı/emirleri, PUMP32/PUMP33 holdout'ları, MEAFLOW72 ve default/main branch değişmedi.


### 10.208. PUMP53 — HEAD-only veri ön kontrol altyapısı eklendi (2026-12-06)

- 10.207 ön kaydı ve örneklem manifesti yeniden okundu; yeni hipotez/threshold türetilmedi. PUMP53 sabit AND kuralı ve aynı 16 event + 80 control anchor'ı korunuyor.
- `research/pump53_preflight.py` eklendi. Betik manifestteki 96 anchor için anchor öncesi son tamamlanmış UTC günlük karar zamanını üretir; PUMP32 1m penceresi (1,080 tamamlanmış dakika + sonraki 48 saat) için Binance Vision günlük 1m ZIP'lerini, EMA200 ısınma geçmişi için karar ayını da kapsayan günlük 1d aylık ZIP'lerini yalnızca HTTP HEAD ile sorgular. Dosya başına HTTP durumu ve Content-Length kaydeder; erişilemeyen/boyutu ölçülemeyen dosya veya toplam 100,000,000 byte üstünde sonuçta başarısız çıkar. Piyasa verisi gövdesi indirmez.
- Manuel workflow `.github/workflows/pump53-preflight.yml` eklendi. GitHub Actions'ta elle başlatıldığında yalnızca HEAD denetimi yapıp `pump53-head-preflight` artifact'i üretir. Bu aşamada henüz indirme/backtest workflow'u değildir.
- Commitler: preflight script ilk ekleme `3dd8b11e6b3c26210772bcfa986c741e5bbc1128`; workflow `6cc78db0189996273c642393b2d974971e1f80b4`; günlük arşiv listesinde karar ayını da dahil eden düzeltme `5fdda070e9eab0bad3f687404507621cb619077b`. Tümü `research/pump14-microstructure-sample` dalında.
- Bu ortamda GitHub Actions dispatch yetkisi bulunmadığından workflow çalıştırılmadı; HEAD sonuçları, toplam byte tahmini ve arşiv erişilebilirliği henüz bilinmiyor. Yeni piyasa verisi indirilen byte: 0. Exact PUMP53 testi çalıştırılmadı.
- Sonraki kapı: kullanıcı GitHub → Actions → “PUMP53 exact combined validation preflight” → Run workflow ile HEAD denetimini başlatır. Artifact çıktısı alındıktan sonra yalnızca tüm zorunlu arşivler 200/Content-Length ile doğrulanır ve toplam <=100MB ise indirme + exact backtest aşaması açılacak; aksi halde kapsam daraltma için önce rapor sunulacak. Eşik tuning yok.
- Canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları, MEAFLOW72 ve default/main branch değiştirilmedi.


### 10.209. PUMP53 — 100 MB sınırı için kullanıcı açık izni ve arşiv indirme iş akışı (2026-12-06)

- Kullanıcı, gerekli veri 100,000,000 byte sınırını aşarsa bu kez indirmeye açıkça izin verdi. Önceki 10.207 sınırı bu deney için kullanıcı onayıyla kaldırıldı; yalnızca PUMP53'ün önceden kaydedilmiş 16 event + 80 control örneklemi ve gerekli 1m/daily arşivleri kapsamda.
- `research/pump53_preflight.py` artık `--cap-bytes 0` ile sınırsız boyut modunu destekliyor; HEAD denetimi tüm zorunlu dosyaları erişilebilir ve ölçülebilir bulmadan indirmeye geçilmiyor.
- `research/pump53_download.py` eklendi: yalnızca HEAD manifestinde listelenen ZIP'leri indirir; Content-Length eşitliğini, ZIP bütünlüğünü kontrol eder; her dosyanın byte ve SHA256 değerini `download_manifest.json` içine yazar.
- `.github/workflows/pump53-preflight.yml` güncellendi: manuel çalıştırıldığında önce HEAD denetimi, sonra erişim tamamsa sınırsız (kullanıcının izni kapsamında) arşiv indirme ve SHA256/ZIP doğrulaması yapar; `pump53-exact-source-data` artifact'ini yükler. Workflow timeout 180 dakika.
- İlgili commitler: uncapped preflight `d4dc93efcce855e097b5b364d87c10cd6cb47d49`; downloader `30d6cb4950bf1b488f8317783a6818fe4613c70b`; workflow indirme adımı `217e5d1150acad03b235ae4b5726076f900bb74a`.
- Bu oturumun GitHub bağlantısında Actions dispatch/runner başlatma aracı yok; workflow henüz çalıştırılmadı. Dolayısıyla gerçek Content-Length toplamı, indirilen byte, arşiv bütünlüğü ve backtest sonucu henüz mevcut değil. Bu aşama veri hazırlığıdır; exact PUMP53 backtest henüz koşulmadı.
- Sonraki adım: GitHub Actions'ta “PUMP53 exact combined validation preflight” iş akışını Run workflow ile başlatmak. Başarılı artifact indirildikten sonra PUMP53 exact runner uygulanıp aynı satırlarda PUMP32, PUMP52 ve AND karşılaştırması yapılacak. Kullanıcı izni bu araştırma verisi içindir; canlı emir/işlem yetkisi değildir.
- Canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları, MEAFLOW72 ve default/main branch değiştirilmedi.


### 10.210. PUMP53 preflight düzeltmesi — pre-listing daily arşivleri (2026-12-06)

- İlk otomatik Actions çalışması [47692072243](https://github.com/MeaAi/mea/actions/runs/47692072243) tamamlandı ancak başarısız oldu. HEAD audit 96 anchor için 340 arşiv istedi; ölçülen toplam 8.388.501 byte iken 161 adet 1d aylık arşiv 404 döndü. 1m arşivlerinde zorunlu eksik tespit edilmedi. Hiçbir piyasa verisi indirilmedi (0 byte).
- Kök neden: günlük EMA200 geçmişi için karar tarihinden 260 gün geriye gidilmesi, bazı coinlerin Binance USD-M'de listelenmesinden önceki aylık arşivleri de zorunlu sayıyordu. Bu, listing öncesi 404'leri gerçek veri boşluğu gibi ele alıyordu.
- Düzeltme: `research/pump53_preflight.py` commit `36ab6f387f73080ef2853d56f05c7e08f851577d`. HEAD sorguları 12 eşzamanlı iş parçacığıyla yürütülür. Bir sembolde ilk mevcut 1d aylık arşivden önceki 404 ayları açıkça `prelisting_daily_archives_skipped` olarak ayrılır; ilk mevcut aydan sonraki günlük arşiv boşlukları ve tüm gerekli 1m arşiv eksikleri hâlâ fatal kalır. Downloader yalnızca mevcut arşivleri alır.
- Workflow push path filtresi, preflight Python betikleri ve ana kayıt defteri değişikliklerini de kapsayacak şekilde güncellendi; commit `910e7227477d515df1b956750daada586437a2f4`. Böylece yeni düzeltme commit'i otomatik çalışmayı tetikler.
- Bu düzeltme EMA200 hesabında veri başlangıcını yapay olarak doldurmaz. Runner, karar anına kadar mevcut tamamlanmış günlük barları kullanacak; EMA200 için yetersiz geçmiş varsa anchor geçersiz sayılacak ve geçerli örneklem sayısından düşürülecek. Sonuçlar aynı geçerli anchor kümesinde karşılaştırılacak.
- Durum: **PREFLIGHT FIX COMMITTED / RETEST AUTO-TRIGGERED BY PUSH / NO MARKET DATA DOWNLOADED YET.** Önce yeni HEAD sonucu ve indirme boyutu doğrulanacak; ardından exact runner uygulanacak. Eşik, manifest ve anchor'lar değiştirilmedi.
- Canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları, MEAFLOW72, default/main branch değişmedi; hiçbir veri/artifact silinmedi.


### 10.211. PUMP53 exact kaynak verisi indirildi ve ilk frozen-anchor koşusu tamamlandı; metrik hesap hatası bulundu (2026-12-06)

- Başarılı Actions koşusu: [47693250344](https://github.com/MeaAi/mea/actions/runs/47693250344), commit `df59215083209a1446f0ec2a2c5815ffb2099c89`. HEAD preflight, arşiv indirme/ZIP doğrulama, exact runner ve artifact yükleme adımlarının tümü başarılı.
- Artifact: `pump53-exact-source-data`, 36,091,997 byte ZIP. İçerdiği HEAD manifestinde 340 arşiv isteği, 274 indirilecek arşiv, tahmini sıkıştırılmış veri 8,585,058 byte; prelisting 1d arşivleri kapsam dışı. İndirme manifesti ve ZIP bütünlüğü kontrolü workflow'da başarılı.
- İlk exact runner çıktısı: 96 manifest anchor'ının 40'ı geçerli, 56'sı geçersiz. Geçersiz 56 anchor'ın tamamı `insufficient_completed_daily_history_for_ema200`: 11 event + 45 control. Geçerli küme 5 event + 35 control. Bu eksik geçmişi sentetik veriyle doldurmadık.
- İlk JSON'daki `metrics()` fonksiyonunda kritik payda hatası tespit edildi: event_total/control_total yalnızca sinyal veren satırlardan sayılmış; bu nedenle ekranda görünen %100 recall/precision ve %0 FPR geçersizdi. Bu rakamlar sonuç olarak kullanılmayacak.
- JSON satırlarından bağımsız yeniden hesaplanan doğru ilk koşu metrikleri (yalnızca 40 geçerli anchor): PUMP32 12 sinyal, 2 event hit, 10 control false alert; precision %16.67, event recall 2/5=%40.0, control FPR 10/35=%28.57. PUMP52 0 sinyal; recall %0, control FPR %0, precision tanımsız. AND 0 sinyal; aynı şekilde precision tanımsız. Bu nedenle ilk örneklemde PUMP53 AND, PUMP32'ye kıyasla iyileşme göstermedi; PUMP52 filtresi sinyalleri tamamen kesti.
- Düzeltme commit'i `ddf103042db5c413f2e120bf9851ffe78585fa28`: precision = event hit / tüm sinyaller; recall paydası tüm geçerli event anchor'ları; control FPR paydası tüm geçerli control anchor'ları olarak düzeltildi. 48h cooldown raporu da aynı sabit valid-anchor denominatörlerini kullanıyor. Push yeni doğrulama koşusunu tetikler; düzeltilmiş JSON ayrıca doğrulanacak.
- Önemli metodolojik sınır: 40 geçerli anchor'ın yalnızca 5'i event. Bu alt küme 16/80 örneklemin temsilcisi değildir; EMA200 geçmişi olmayan yeni listelenmiş semboller dışarıda kalmıştır. Dolayısıyla PUMP53'ün genel performansı hakkında hüküm vermek için yetersizdir. Eşik tuning yapılmadı, manifest/anchor'lar değiştirilmedi.
- Canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları, MEAFLOW72, default/main branch değişmedi; ana stratejiye dokunulmadı.


### 10.212. PUMP53 exact validation v2 — independent validity scopes and 20-day breakout correction (2026-12-06)

- Başarılı GitHub Actions koşusu: [47696415303](https://github.com/MeaAi/mea/actions/runs/47696415303), run #13, commit `b4c6f15d475fee07ae465d1aff6ee7c521e77e3f`. Preflight, veri indirme/ZIP doğrulama, exact backtest ve artifact yükleme adımlarının tamamı SUCCESS.
- Veri: 96 sabit manifest anchor'ı; 340 arşiv kontrol edildi, 274 arşiv indirildi ve ZIP bütünlük kontrollerinden geçti. Sıkıştırılmış gerçek piyasa verisi toplamı 8,585,058 byte (~8.19 MiB). Zorunlu eksik/ölçülemeyen arşiv: 0. Artifact `pump53-exact-source-data`, 36,121,684 byte (artifact ZIP; piyasa verisi boyutundan farklıdır), ID `16006089645`.
- Runner düzeltmesi: PUMP32 minute+future validity, daily EMA200 geçmişinden bağımsız hesaplanıyor. Böylece PUMP32 için 96/96 anchor geçerli oldu. PUMP52 ve AND yalnızca daily EMA200 için yeterli geçmişi olan 40 anchor'da değerlendirildi; 56 anchor yalnızca daily scope için geçersiz (11 event + 45 control), nedeni `insufficient_completed_daily_history_for_ema200`.
- Ayrıca PUMP52 breakout koşulu düzeltildi: karar gününün kendi high'ı önceki-20-high referansından çıkarıldı; kapanış yalnızca önceki 20 tamamlanmış günlük mumun high maksimumunu aşmalı.
- PUMP32 (96 anchor: 16 event + 80 control):
  - Raw: 18 sinyal; 3 event hit, 13 control false alarm; precision %16.67, event recall %18.75, control FPR %16.25.
  - 48h sembol cooldown: 14 sinyal; 3 event hit, 9 control false alarm; precision %21.43, recall %18.75, control FPR %11.25; 4 sinyal cooldown ile elendi.
- PUMP52 (yalnızca 40 daily-valid anchor: 5 event + 35 control): 0 sinyal; recall %0, control FPR %0, precision tanımsız. AND (aynı 40 anchor): 0 sinyal.
- Aynı 40 anchor'da PUMP32 karşılaştırması: raw 12 sinyal, 2/5 event hit (recall %40), 10/35 control false (FPR %28.57), precision %16.67. 48h cooldown: 9 sinyal, 2 event hit, 7 control false; precision %22.22, recall %40, FPR %20.
- PUMP52 bileşen teşhisi (40 daily-valid anchor): prior-20 breakout 1/40 (1 event, 0 control); close>EMA25 6/40 (3 event, 3 control); close>EMA200 3/40 (0 event, 3 control). Bu nedenle birleşik PUMP52'nin 0 sinyal üretmesinde en dar boğaz prior-20 breakout koşuludur; EMA200 de bu örneklemde event tarafında hiç geçilmedi. Bu sayımlar yalnızca küçük daily-valid alt örneklem üzerinde tanısaldır.
- Sonuç: PUMP32, önceki koşudaki 40 anchor'a hapsolma sorunundan kurtuldu; ancak tüm sabit örneklemde recall %18.75 ve FPR %16.25 ile güçlü erken uyarı standardına ulaşmadı. Cooldown precision'ı %21.43'e yükseltirken recall'ı artırmadı. PUMP52/AND doğrulanmış aday değil; promote edilmedi. Eşik tuning yapılmadı ve frozen manifest değiştirilmedi.
- Tekrarlanabilirlik: sonuç JSON ve preflight/download manifestleri Actions artifact'inde saklandı; artifact ID `16006089645`, run `47696415303`. Branch `research/pump14-microstructure-sample` üzerinde çalışıldı.
- Güvenlik sınırı: default/main, canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları ve MEAFLOW72 değiştirilmedi; canlı işlem yapılmadı.


### 10.213. PUMP liquidity wall depletion / ask-depth breakout — ön kayıt ve veri erişim kapısı (2026-12-06)

- Kullanıcı talebiyle, eski deney sicili tarandı. OBI/OFI, taker imbalance, whale share, flow/absorption, maker absorption ve maker trade-through daha önce test edildi; bunlar yeniden çalıştırılmayacak. Emir defterindeki ask tarafı kümülatif derinliğin fiyat yukarı kırılmadan önce azalması/çekilmesi ve agresif alımların kalan derinliği tüketmesi ayrı hipotez olarak kaydedildi.
- Veri kaynağı araştırması: Binance Vision USD-M `bookDepth` günlük arşivleri yaklaşık 30 saniyede bir, mid-price çevresindeki ±0.2%, ±1%, ±2%, ±3%, ±4%, ±5% bantlarında kümülatif depth ve notional yayımlar. Bu, bireysel fiyat seviyelerini veya emir kimliğini vermez; dolayısıyla gerçek tekil likidite duvarı iptali/cancellation doğrudan gözlenemez. Bu deneyin ölçülebilir hipotezi **ask-side cumulative depth depletion / depth-notional divergence before upside break** olarak sınırlandırıldı. Ham L2/T_DEPTH ayrı whitelisted tarihsel veri erişimi gerektirir; genel ücretsiz arşivle tüm altcoinler için tick-level emir iptali iddiası kurulamaz.
- Dondurulmuş örneklem: `PUMP32_SAMPLE_MANIFEST_2026-12-06.json` aynen kullanılacak; 16 event + 80 control, 16 sembol. Yeniden örneklem seçilmeyecek. Her anchor için karar zamanı anchor'dan 360 dakika önce; özellik penceresi karar zamanından geriye 48 saat. 2026-12-06 verisi tarihsel holdout'a karıştırılmayacak.
- Önceden kaydedilecek özellik aileleri (eşik tuning yok): ask notional/depth değişimi ve trendi ±0.2% / ±1% / ±2% bantlarında; bid/ask depth ratio; ask-depth hızlı daralma + trade taker-buy notional artışı sıralaması; bandlar arası ayrışma (yakın bant tükenirken uzak bant sabit mi?). Fiyat breakout etiketi ayrı tutulacak. 30s örnekleme sebebiyle alt-saniye duvar iptali veya emir seviyesinde spoofing tespiti iddia edilmeyecek.
- İlk adım yalnızca HEAD-only veri erişimi ve toplam sıkıştırılmış byte tahminidir. Yeni betik `research/pump_liquidity_bookdepth_preflight.py`; workflow `.github/workflows/pump-liquidity-bookdepth-preflight.yml`. Kod commit'i `d8595d7a1605d955694d6974c16a0ead74012d41`; workflow commit'i `905d9ca2f74a1615fca5f5730b6729e27cf8e7bc`. Branch: `research/pump14-microstructure-sample`.
- HEAD preflight, 96 anchor'ın 48 saatlik lookback'inde gereken benzersiz sembol-gün `bookDepth` ZIP'lerini kontrol eder; henüz veri gövdesi indirmez. Erişilemeyen veya Content-Length ölçülemeyen partition varsa workflow başarısız olacak; eksik veri doldurulmayacak. Veri boyutu ve kapsama PASS olmadan feature/backtest aşamasına geçilmeyecek.
- Durum: **PRE-REGISTERED / HEAD-ONLY PREFLIGHT COMMITTED / MARKET DATA NOT DOWNLOADED / BACKTEST NOT RUN.** Push ile otomatik Actions tetiklenmesi bekleniyor; run/artifact sonucu ayrıca doğrulanacak.
- Karar sınırı: bookDepth bantları ask-side likidite azalmasının kaba proxy'sidir; tekil duvarın çekilmesini doğrudan ölçmez. Eğer bu proxy ayırt edici değilse, aynı özelliği başka adla tekrar denemek yerine hipotez reddedilecek. Canlı scanner/alert/order, default/main branch, PUMP32/PUMP33 holdout'ları ve MEAFLOW72 değiştirilmedi.


#### 10.213.1. bookDepth arşiv erişimi ve indirme boyutu — PASS (2026-12-06)

- Push-triggered GitHub Actions run [47698729899](https://github.com/MeaAi/mea/actions/runs/47698729899) SUCCESS; artifact `16008730029`, ZIP 2,914 byte.
- HEAD-only raporu yeniden indirildi ve JSON doğrudan incelendi: 96 anchor (16 event + 80 control), 48h lookback, 166 benzersiz sembol-gün partition'ı; **166/166 HTTP 200 ve Content-Length >0**; eksik/ölçülemeyen 0.
- Toplam sıkıştırılmış bookDepth arşivi tahmini **66,182,851 byte (~66.18 MB decimal)**. Bu yalnızca HEAD tahminidir; indirme henüz yapılmadı.
- Veri erişim kapısı PASS. Sonraki adım: aynı 166 arşivi indirip ZIP/CSV QA yapmak, her anchor'ın 48h karar-öncesi bookDepth serisini çıkarmak ve önceden kayıtlı depth-depletion özelliklerini hesaplamak. Veri indirme/çıkarma başarısızsa eksikler açıkça raporlanacak; anchor/threshold değiştirilmeyecek.
- Karar: **DATA ACCESS PASS / DATA NOT DOWNLOADED / FEATURE TEST NOT RUN.**


#### 10.213.2. İlk bookDepth veri koşusu — CSV timestamp ayrıştırma hatası; düzeltme gönderildi (2026-12-06)

- İlk feature-test Actions run [47699617890](https://github.com/MeaAi/mea/actions/runs/47699617890) workflow seviyesinde SUCCESS ve 166/166 ZIP indirildi/doğrulandı; sıkıştırılmış veri 66,182,851 byte (~66.18 MB), artifact ID `16008736152` (65,415,905 byte, 14 gün saklama).
- Ancak rapor QA kapısından geçmedi: `csv_rows=0`, tüm bantlarda geçerli anchor=0 ve tüm AUC=null. Bu nedenle koşu **TEST INVALID / NO PERFORMANCE RESULT** olarak sınıflandırıldı; sıfır AUC veya sinyal başarısızlığı değildir.
- Kök neden kaynak CSV şemasıyla parser uyuşmazlığı: `timestamp` alanı epoch-ms değil, `YYYY-MM-DD HH:MM:SS` UTC metni. Parser yalnızca sayısal timestamp kabul ettiği için her satırı sessizce atmış. Ek olarak arşivlerde gerçek yüzde bantları -5,-4,-3,-2,-1,+1,+2,+3,+4,+5; ±0.2 bandı yok. Test bandları mevcut veri şemasına göre ±1 ve ±2 olarak daraltıldı; bu, veri kaynağının yayımlamadığı bandı varsaymamak için gerekli şema düzeltmesidir, sonuçlara göre eşik tuning değildir.
- Düzeltme commit'i: `5abbf90217b94970d90b1bc3938f26ad565b9d52`. Timestamp parser metin zamanı UTC epoch-ms'e dönüştürüyor; ±1/±2 bantları ve ask/bid oranları hesaplanacak. Push-triggered yeni koşu bekleniyor.
- Dondurulmuş 16 event + 80 control manifesti, 360 dakika lead, 48h lookback ve özellik tanımları (mevcut bantlarda) korunuyor. Ham arşivler GitHub Actions artifact'inde saklandı; repoya 66 MB veri eklenmedi.
- Karar: **FIRST RUN INVALID DUE TO PARSER BUG / PARSER FIX COMMITTED / RETEST PENDING**. Canlı scanner/alert/order, default/main branch, MEAFLOW72 ve diğer holdout'lar değişmedi.


#### 10.213.3. Parser düzeltme denemesi — ikinci kodlama hatası ve syntax düzeltmesi (2026-12-06)

- İlk parser düzeltmesi commit'i `5abbf90217b94970d90b1bc3938f26ad565b9d52` sonrası Actions run [47700251183](https://github.com/MeaAi/mea/actions/runs/47700251183) başarısız oldu. Hata veri veya arşiv değil; otomatik metin değişiminde Python kaynak koduna gerçek satır sonları yerine literal `\\n` karakterleri yazılması nedeniyle SyntaxError oluştu. Feature hesaplaması başlamadı; artifact oluşmadı.
- Parser bloğu gerçek çok satırlı Python olarak yeniden yazıldı. Düzeltme commit'i `b14ef49bcfefc207dd3ea36cb97d81b0b903d927`. Bu commit için push-triggered Actions run henüz görünür değil; run durumu tekrar kontrol edilecek.
- Önceki arşiv artifact'i `16008736152` indirildi ve doğrudan incelendi: iç CSV timestamp örneği `2025-01-04 00:00:07`; yayımlanan yüzde bandları `-5,-4,-3,-2,-1,+1,+2,+3,+4,+5`. Böylece parser kök nedeni doğrulandı. Orijinal ham veri artifact'te mevcut, tekrar indirme boyutu gerekmeyebilir.
- Durum: **DATA DOWNLOAD/ZIP QA PASS / PARSER PATCHED / VALID FEATURE RUN PENDING**. Hiçbir performans sonucu açıklanmadı; manifest ve karar zamanı korunuyor.


#### 10.213.4. bookDepth frozen-sample feature testi — geçerli sonuç, hipotez desteklenmedi (2026-12-06)

- Düzeltmeler sonrası başarılı Actions run [47700317211](https://github.com/MeaAi/mea/actions/runs/47700317211), commit `b14ef49bcfefc207dd3ea36cb97d81b0b903d927`. Tüm adımlar SUCCESS. Artifact `pump-liquidity-bookdepth-test`, ID `16009176678`, 65,439,499 byte; 14 gün saklama. Artifact indirildi ve JSON bağımsız incelendi.
- Veri QA: 166/166 ZIP; 66,182,851 compressed bytes; CSV 4,655,040 satır; 96/96 anchor geçerli ve her biri ±1/±2 yüzde bantlarında 96/96 valid. 16 event +80 control; örneklem değişmedi. Karar zamanı anchor-360m, 48h lookback.
- En yüksek pozitif yönlü AUC'ler: +2% band notional son 1h/ilk 6h = 0.5984 (event median ratio 1.0093); +1% band notional son 1h/önceki 6h = 0.5836 (event/control median ratio 1.0047); +2% band notional son 1h/önceki 6h = 0.5820 (median ratio 0.9966). Bunlar zayıf ayrım; tek başına kullanılabilir sinyal eşiği değil.
- Doğrudan ask-side depth depletion ölçüleri güçlü değil: +1% ask depth son 1h/önceki 6h AUC 0.5461 (median ratio 0.9976); +2% AUC 0.5570 (median ratio 0.9919). Daha uzun kıyaslamada +1% AUC 0.2922, +2% AUC 0.3641; event medyanı kontrollerden düşük. Ask/bid depth ratio AUC +1%=0.4656, +2%=0.4633; event median oranları kontrol medyanından düşük (0.9441 ve 0.9328). Dolayısıyla olay öncesi ask duvarı/ask derinliği daralması beklenen yönde tutarlı bir ayırt edici sinyal vermedi.
- AUC'ler sürekli skorların sıralama ayırt ediciliğidir; bu ön kayıtlı tanı aşamasında eşik seçilmedi, hit/precision/recall/FPR üretilmedi. Küçük frozen sample (16 event) nedeniyle 0.58-0.60 AUC'yi genellenebilir performans saymıyoruz. Ayrıca 30s kümülatif bantlar tekil emir iptalini/kimliğini göstermez.
- Karar: **ASK-SIDE CUMULATIVE DEPTH DEPLETION HYPOTHESIS NOT SUPPORTED / NOT PROMOTED**. Aynı depth-depletion fikrini eşik değiştirerek yeniden test etmeyeceğiz. Ayrı bir sonraki aşama ancak farklı, önceden kaydedilmiş mekanizma (ör. fiyat hareketi ile birlikte notional replenishment/consumption asimetrisi) ve daha geniş bağımsız örneklemle gerekçelendirilebilir; eski OBI/OFI ve taker imbalance testleri tekrarlanmayacak.
- Koruma: yalnızca `research/pump14-microstructure-sample` branch; default/main, canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları ve MEAFLOW72 değişmedi. Ham veri repoya eklenmedi; artifact'te tutuluyor.


### 10.214. Maker liquidity wall lifecycle / price-level breakout — yeni hipotez, veri erişim kapısı (2026-12-07)

- Kullanıcı CryptoMe'nin AVAAI örneğini paylaştı: önce belirli bir fiyat seviyesinde yoğun maker likiditesinin fiyatı tekrar tekrar durdurduğu, ardından sonraki paylaşımda bu seviyenin kırılması sonrası fiyatın hızlandığı gösterilmiş. Araştırma hedefi, yalnızca kırılımı değil, kırılım öncesi duvar davranışını tespit etmektir.
- Önceki 10.213 deneyinden ayrım: 10.213, Binance bookDepth 30s kümülatif yüzde bantlarında ask-depth depletion ölçtü ve desteklenmedi. Yeni hipotez, belirli fiyat seviyesindeki L2 emir duvarlarının oluşumu, kalıcılığı, fiyat temasları, miktar yenilenmesi, tüketilmesi ve fiyat yaklaşırken çekilmesini ayrı olaylar olarak izlemektir. Aynı kümülatif band metrikleri yeniden denenmeyecek.
- Ön kayıtlı özellik aileleri: (1) duvar büyüklüğü / aynı tarafın yakın çevre derinliği; (2) duvarın yaşama süresi ve büyüklük değişimi; (3) fiyat-duvar mesafesi ve tekrar temas sayısı; (4) temas başına gerçekleşen işlem miktarı ile duvarın yenilenme/tüketilme oranı; (5) fiyat yaklaşırken duvarın iptal/çekilme oranı; (6) duvar seviyesi aşıldıktan sonra 5m/15m/1h/4h ileri getiri ve başarısız kırılım karşılaştırması. Duvar tanımı, sembolün geçmiş spread/tick-size ve yakın derinliğine göre normalize edilecek; eşikler örneklem sonuçlarına bakılarak seçilmeyecek.
- Veri kaynağı araştırması (2026-12-07): Binance Public Data bookDepth yalnızca 30s kümülatif bantlar verir; fiyat seviyesindeki duvar yaşam döngüsünü göstermez. Binance'in tarihsel Futures L2 T_DEPTH API'si whitelist gerektirir; yayımlanmış dokümantasyon BTCUSDT için yaklaşık 1s/20 seviye kapsamını belirtir ve veri boşlukları olabileceğini söyler. Bu, 16 coinlik frozen örneklemi karşılamaz. Tardis.dev incremental_book_L2 Binance USD-M Futures için tick-level L2 sunar; fakat CSV indirme ücretsiz erişimi yalnızca her ayın ilk günüyle sınırlıdır; tam anchor tarihleri için ücretli/erişimli veri gerekir. Kaynaklar: https://github.com/binance/binance-public-data ; https://docs.tardis.dev/downloadable-csv-files ; https://docs.tardis.dev/faq/data ; https://www.binance.com/en/support/announcement/detail/6811b3e0da104d77b6fb178e053b887c
- Frozen sample korunacak: PUMP32_SAMPLE_MANIFEST_2026-12-06.json (16 event +80 control, 16 sembol); anchor/decision time ve label tanımı değiştirilmeyecek. Ancak mevcut halka açık ücretsiz arşivler bu anchor'lar için gerekli L2 geçmişini sağlamıyor. Yalnızca bookDepth ile yapılacak bir çalışma, 10.213'ün tekrarı olur ve yeni hipotezi test etmiş sayılmaz.
- Durum: **HYPOTHESIS PRE-REGISTERED / HISTORICAL L2 ACCESS BLOCKED / NO NEW MARKET DATA DOWNLOADED / NO WALL-LIFECYCLE BACKTEST RUN**. Gerçek L2 dosyaları sağlanmadan veya yetkili veri erişimi bulunmadan performans sonucu üretilmeyecek. Alternatif olarak canlı L2 kaydı başlatılırsa ileriye dönük paper dataset oluşturulabilir; bu tarihsel PUMP anchor backtest'inin yerine geçmez.
- Koruma: yalnızca research/pump14-microstructure-sample; default/main, canlı scanner/alert/order, PUMP32/PUMP33 holdout'ları ve MEAFLOW72 değiştirilmedi. Ham veri indirilmedi/silinmedi.


#### 10.214.1. Dal kapsamı netleştirmesi (2026-12-07)

- Kullanıcı talimatı: maker likidite duvarı araştırması mevcut PUMP araştırma dalında ilerleyecek; PUMP kayıt defterinden ayrı/yeni bir branch oluşturulmayacak.
- Uygulama: yalnızca mevcut `research/pump14-microstructure-sample` dalı kullanılacak. Bu çalışma için yeni branch açılmayacak; ana dal, canlı sistemler ve MEAFLOW72 korunacak.


#### 10.214.2. L2 veri şeması ve test kapısı doğrulaması (2026-12-07)

- Tardis resmi `incremental_book_L2` şeması doğrulandı: exchange, symbol, timestamp (µs), local_timestamp (µs), is_snapshot, side, price, amount. `amount` delta değil, ilgili fiyat seviyesinin mutlak güncel miktarıdır; 0 seviye silinmesi demektir. İlk `is_snapshot=true` gelene kadar önceki buffered delta satırları atlanmalı; yeni snapshot geldiğinde defter tamamen resetlenmelidir. Birden fazla güncelleme aynı local_timestamp altında gruplanabilir. Kaynak: https://docs.tardis.dev/downloadable-csv-files/data-types (incremental_book_L2).
- Tardis ücretsiz CSV erişimi ayın ilk günü ile sınırlı. Dondurulmuş PUMP32 manifestindeki 16 event ve 80 kontrol anchor'ının hiçbiri ayın ilk gününde değil; bu yüzden ücretsiz örnek dosyalar frozen anchor'ların öncesindeki duvar geçmişini sağlayamaz. Bu örnekleri performans backtest'i diye kullanmak örneklem kaymasını yaratır.
- Binance kendi tarihsel Futures L2 T_DEPTH açıklaması, whitelist gerektirdiğini ve belgelenen mevcut kapsamın BTCUSDT yaklaşık 1s/20 seviye olduğunu, boşluklar bulunabileceğini belirtiyor. 16 altcoinli frozen sample için çözüm değil. Kaynak: https://github.com/binance/binance-public-data.
- Bu aşamada dış veri indirilmedi, kod/iş akışı eklenmedi ve duvar performans testi çalıştırılmadı. Test öncesi veri kapısı **BLOCKED** olarak tutuluyor. Doğru sonraki adım, Tardis erişim anahtarı/ücretli tarih aralığı veya kullanıcı tarafından sağlanan tarihsel L2 dosyalarıyla tam anchor kapsamasını sağlamak; alternatif ileriye dönük canlı L2 kaydı ayrı bir prospective dataset olur ve frozen historical backtest yerine geçmez.


#### 10.214.3. CryptoHFTData tarihsel L2 erişim pilotu (2026-12-07)

- Yeni kaynak bulundu: CryptoHFTData, `binance_futures` saatlik Zstandard sıkıştırılmış Parquet L2 dosyalarını ücretsiz, API anahtarsız tek-dosya REST indirmesiyle sağlıyor (dokümana göre 60 dosya/dakika; ücretsiz hesapla limitsiz). Geçmiş başlangıcı 2025-06-28. Şema: received_time, event_time, transaction_time, symbol, event_type, first_update_id, final_update_id, prev_final_update_id, last_update_id, side, price, quantity, order_count. Kaynaklar: https://www.cryptohftdata.com/datasets/crypto-orderbook-data ve https://www.cryptohftdata.com/docs/wire-format-binance-futures.
- Gerçek uçtan uca erişim doğrulandı: EPTUSDT 2025-07-11 18:00/19:00 UTC (event saati 19:00) ve 2025-07-01 23:00 / 2025-07-02 00:00/01:00 UTC (control 01:00) indirildi. 5 dosya toplam sıkıştırılmış 6.62MB; event-anchor saati 2.085MB /339,337 satır; control-anchor saati 1.738MB /231,732 satır. Parquet/Zstd açma ve tüm zorunlu kolonların varlığı doğrulandı. Raw `.parquet.zst` dosyaları artifact'ta korundu; repo'ya ham veri eklenmedi.
- İlk event continuity denetiminde 18:00 dosyasının son `final_update_id` değeri 19:00 dosyasının ilk `prev_final_update_id` değeriyle tam eşleşti: `7997458496582`. Bu iki saat arasında sequence bağlantısı tutarlı. Dört saatlik ilk pilotta event_type yalnızca `update`; snapshot satırı yok.
- Control saatlerinde ilk audit sırası/mesaj gruplama nedeniyle tutarsız çıktı verdi; bu sebeple continuity kontrolü `received_time` sıralı olarak tekrarlandı. Kontrolün son geçerli durumu henüz onaylanmadı. Sonraki Actions run `47705393603` bu düzeltmeyi çalıştırıyor; sonuç bekleniyor.
- **Henüz duvar ömrü / touch / replenish / pull / breakout ölçümü veya 16+80 backtest yapılmadı.** Dosyaların erişilebilir olması tek başına replay için yeterli değil: başlangıç snapshot/checkpoint'i ve saatler arası sequence devamlılığı şart. Snapshot olmayan veya sequence gap içeren pencere invalid sayılmalı; sentetik book state oluşturulmamalı.
- Durum: **HISTORICAL L2 SOURCE FOUND / EPT EVENT DATA ACCESS VERIFIED / CONTROL CONTINUITY AUDIT IN PROGRESS / NO WALL PERFORMANCE RESULT**. PUMP örneklemi, anchor'lar ve dal değişmedi.
- Pilot workflow run `47705206976` artifact `16010837603` (6,621,714 bytes, 14-day retention); sequence-sort retest run `47705393603`.


#### 10.214.4. CryptoHFTData 48h event/control coverage and corrected message-level sequence audit (2026-12-07)

- 48h bounded pilot run 47705493841 (code c9bf4d47e0cd557b7ac2641899d45d918378df72) and artifact-upload run 47705506120 (commit b5992276feaea725d1c55c37dd3ff5e455acb32b) completed successfully. Artifact 16011580211, 91,164,906 bytes ZIP; it contains 96 hourly .parquet.zst files plus report (48 event +48 control). Raw compressed market files total 92,320,483 bytes (40,610,702 event +51,709,781 control). No further market-data download was performed during re-audits; the retained artifact was reused.
- Coverage: event EPTUSDT 48/48 HTTP 200, 4,694,279 rows, snapshots 0; control EPTUSDT 48/48 HTTP 200, 7,032,467 rows, 118,216 snapshot rows across 13 hourly files (2025-06-30 01:00–13:00 UTC).
- Initial within-file mismatch totals (3 event / 385,301 control) were invalid as a message audit because the first grouping used received_time; one update's price-level rows may have differing receive timestamps. Re-audit code added in research/pump_l2_sequence_audit.py and .github/workflows/pump-l2-sequence-audit.yml; artifact-only workflow reused run 47705506120 with no market-data redownload. First artifact download workflow attempt failed due an escaped repository expression (runs 47918330676, 47918462965, no data/result); expression fixed.
- Corrected message identity deduplicates price-level rows by (first_update_id, final_update_id, prev_final_update_id) and treats the latest snapshot as a checkpoint. Successful re-audit run 47918826381, artifact 16104257133; script commit 122ada4bda76be00446a2e80bfeb69888eb50443.
- Corrected results: event window still has 0 snapshots and 3 sequence mismatches (2025-07-10 07:00: 1; 2025-07-10 10:00: 2); 47/48 hour boundaries chain, 0 cross-hour gap. Thus the 48h event window cannot be initialized from a snapshot inside the window and has sequence gaps; it is not replay-valid for wall lifecycle.
- Control window: 13 snapshot hours; after latest snapshot per file, 9 sequence mismatches remain (hours 2025-06-30 04–09, 12–14). One boundary was flagged at 10:00, but that hour contains a checkpoint snapshot; snapshot-vs-first-update ordering needs a final classification correction. This does not remove the 9 post-checkpoint sequence mismatches. Control is also not replay-valid for full-window book lifecycle.
- No wall age/touch/replenishment/pull/breakout features or event-control performance metrics were calculated. No signal success/failure or profitability claim. Decision: SOURCE DOWNLOAD PASS / 48h COVERAGE PASS / FULL L2 REPLAY QA FAIL-TO-VALIDATE (snapshot/gap issue) / WALL TEST NOT RUN.
- Next step: extend only the EPT event history backward from 2025-07-09 19:00 UTC to locate the nearest valid checkpoint and verify sequence continuity into the frozen 48h window. First perform bounded hourly coverage/size check; if a checkpoint cannot be found or a sequence gap remains without a later snapshot, mark the anchor invalid rather than synthesizing a book. Reuse existing 92.3 MB artifact; no duplicate download. Frozen sample/anchor unchanged.
- Safety: only research/pump14-microstructure-sample; no new branch. Default/main, PUMP32/PUMP33 holdouts, live scanner/alert/order, and MEAFLOW72 unchanged.


#### 10.214.5. Frozen-sample source coverage and decision-time correction (2026-12-07)

- Important timing correction to 10.214.4: the 48h pilot files were requested relative to the event/control anchor hour, not the frozen decision time (anchor − 360 minutes). For the actual wall-feature protocol, decision time is anchor − 6h and the required 48 completed hourly files are **anchor − 54h through anchor − 7h**. The previous EPT 48h download therefore serves only as provider/schema/sequence diagnostic; it is not the exact feature window. Its event data overlaps 42 required hours but includes 6 later hours; the control pilot is shifted 6h later than its required feature window. No features or backtest used those pilot windows.
- CryptoHFTData history begins 2025-06-28. The frozen PUMP32 manifest was checked feature-blind against the required 54h pre-anchor coverage. Eight event/control groups (ARC, BROCCOLI, VVV, 1000WHY, SWELL, MEW, TNSR, MAV) have all six anchor windows before source history and are unavailable. The remaining eight groups (OPEN, VELVET, ARIA, CUDIS, EPT, ACX, AI16Z, FXS) have 8 events +40 controls whose required windows start after source history. This is an availability-limited exploratory subset, not the full frozen 16+80 validation.
- A HEAD-only preflight was committed to the same branch: research/pump_l2_frozen_sample_preflight.py and .github/workflows/pump-l2-frozen-sample-preflight.yml; commits 02c2b579a664ff2db8b80005ef236dfa69378052 and d8f4568281e30f0922fa7e8d15178e83c238617b. It creates the exact 48h decision-time windows and checks unique hourly files; no data body is downloaded. Unique required partitions: 1,353 symbol-hour files. Run 47919342952 is in progress at this log update.
- Download gate remains 100,000,000 compressed bytes. If HEAD shows missing/unknown files or total above cap, no data download. No wall feature test or performance result has run.


#### 10.214.6. HEAD preflight false-negative; GET semantics probe (2026-12-07)

- Completed run 47919342952 / artifact 16105093763. Its 1,353 HEAD requests all returned HTTP 404; content length was unavailable (0 known bytes). This is **not** treated as proof that 1,353 objects are absent, because prior provider pilot downloaded valid objects via GET.
- Diagnosis: the HEAD-only preflight is method-incompatible or otherwise not validated for this provider endpoint. Its result is invalid for data availability and byte-size decisions. No L2 body was downloaded in that run; the 100 MB gate remains untouched.
- Added research/pump_l2_get_probe.py and .github/workflows/pump-l2-get-probe.yml to test three exact GETs: one known EPT pilot object, one EPT hour previously flagged by sequence QA, and one ACX target object. Run 47925548953 is executing at this update. Do not interpret HEAD 404s as exclusions; await GET probe before revising sample availability.


#### 10.214.7. GET probe passed; byte-range size preflight launched (2026-12-07)

- GET probe run 47925548953 / artifact 16108001051 returned HTTP 200 for all 3 objects: known EPT pilot object (383,063 bytes), EPT sequence-flagged hour (1,044,207 bytes), and ACX target hour (373,286 bytes). All responses had Content-Type application/zstd and Content-Length. Therefore the provider endpoint is valid with GET; the 1,353 HEAD 404s were a method artifact and must not be used as missing-file evidence.
- Provider response advertises Accept-Ranges: bytes. Replaced HEAD with Range: bytes=0-0 GET in research/pump_l2_frozen_sample_preflight.py. This requests only a byte-range and reads at most the range body, extracting total compressed object size from Content-Range. Full file bodies are not downloaded in this preflight.
- New range preflight run 47925707602 is running on the same branch. It will report exact availability and estimated compressed total for 1,353 unique required hours; the 100 MB full-download gate remains in force. No wall features/performance test yet.


#### 10.214.8. Byte-range preflight cancelled after download-cap breach (2026-12-08)

- Range GET preflight run 47925707602 (script commit 112e4c52be244f5da1225741791d9e5a23c5c545) was cancelled by the GitHub Actions operation at 2026-12-07 22:26:38 UTC, after approximately 45 minutes. Job log shows progress through 1,100/1,353 unique symbol-hour files; 0 HTTP errors were recorded in the processed subset.
- At cancellation, accumulated known compressed size was 870,367,155 bytes (~870.4 MB) for the first 1,100 files. The predeclared 100,000,000-byte cap had already been exceeded by a large margin before cancellation. This is a decisive **NO-GO for downloading the complete 1,353-file subset** under the current cap. The preflight did not finish the remaining 253 files, so complete per-file availability/total is still unknown; do not extrapolate a precise full total.
- No artifact was uploaded because cancellation occurred before the upload step. No full L2 bodies were downloaded in this run. Existing 92.3 MB pilot artifact remains diagnostic only.
- Next decision: do not rerun the full range audit or full download. Create a feature-blind, bounded selection of symbol-hour windows under the 100 MB cap (prefer stratified event/control and symbol coverage), audit only those files, and explicitly label the result as a reduced exploratory subset. Before wall lifecycle features, verify checkpoint and sequence validity; invalid anchors must be excluded by a predeclared QA rule. No wall feature or event/control performance result has yet been computed.
- Same branch only: research/pump14-microstructure-sample. Frozen original manifest unchanged; no new branch, no raw data commit, no live scanner/order changes, no MEAFLOW changes.


#### 10.214.9. User-authorized one-time full L2 data download (2026-12-08)

- User explicitly waived the prior 100,000,000-byte cap for this run only: “bu seferlik için yüz mb altında kalmana gerek yok”. The cap is therefore suspended for the one-time frozen-sample download; do not treat this as a permanent policy change.
- Range preflight run 47925707602 was cancelled at 1,100/1,353 after identifying 870,367,155 compressed bytes in the processed files, with 0 HTTP errors. It is clear the full set will exceed 100 MB; remaining files were not audited, so exact total is not yet known.
- Proceed with full GET download of all 1,353 required symbol-hour objects for the 8 history-eligible event groups and their 40 controls, using the original feature-blind frozen manifest and exact decision-time windows (anchor −6h; 48 completed bars anchor −54h through anchor −7h). Store raw files only in an ephemeral GitHub Actions artifact; never commit raw market data to the repository. Use same branch research/pump14-microstructure-sample.
- After download, verify all expected files, report HTTP failures and byte totals, then audit snapshot/checkpoint and update sequence continuity. Only QA-valid windows may enter wall lifecycle feature analysis. The full original 16+80 manifest remains frozen; 8 pairs excluded by provider-history start remain unavailable. This one-time exception authorizes data size only, not relaxed replay validity or performance claims.
- Current stage: full download authorized / workflow launch and artifact pending. No wall feature metrics or signal performance result yet.



#### 10.214.10. Full frozen L2 download completed; strict replay QA running (2026-12-08)

- Full-download workflow 47934618156 completed successfully. Artifact 16115436998, name `pump-l2-frozen-sample-full-data-onetime`, reported size 1,043,586,494 bytes. The downloader's report was included with the compressed raw files; raw L2 data remains in the temporary Actions artifact and was not committed.
- The artifact is larger than the GitHub connector's 512 MiB direct-download limit, so it cannot be materialized into this chat runtime. Instead, added `research/pump_l2_frozen_sample_full_qa.py` and `.github/workflows/pump-l2-frozen-sample-full-qa.yml` to download the prior run's artifact within GitHub Actions and perform QA there. Commits: `f2b3ea923fb79a1b5edeec16e0b8a752147bf4d1` (QA script), `5921dd5d64829fe2a320462ef5bc9af046eafdec` (workflow), `3831f8be033fc4beaae9a3e8fcba89520d2972fe` (push-trigger wiring).
- QA workflow run 47944863545 started successfully; it installs Parquet/Zstandard dependencies, fetches artifact 16115436998, then checks all 48-file windows for checkpoint presence, update sequence mismatches, hour-boundary gaps, and strict replay validity. At this log update it is still in progress; no QA counts are asserted yet.
- Strict replay rule: checkpoint/snapshot in the first hourly object, zero sequence mismatches after the latest snapshot, and no unresolved hour boundary gaps/unverifiable boundaries. This is deliberately conservative. Invalid windows will not be used for wall features; no book state will be synthesized.
- Next: retrieve compact QA report from run 47944863545; log exact valid/invalid anchor counts and failure reasons. Only then compute wall lifecycle features and event/control comparisons. No signal rule or profitability claim yet.
- Scope unchanged: same research branch, no raw data commit, no edits to main/MEAFLOW/live scanner/order execution. The user’s 100 MB waiver was one-time and applies only to the completed download.


#### 10.214.11. Cross-run artifact permission fix (2026-12-08)

- First artifact-side QA run 47944863545 failed at `actions/download-artifact@v4` with “Unable to download artifact(s): Not Found”; it did not begin parsing any L2 file and produced no QA or wall result.
- Diagnosis: the QA workflow token had repository contents read but lacked Actions artifact read permission. Updated workflow permissions to `actions: read` and `contents: read`; new QA run 47945023198 was automatically queued by the workflow-file push.
- This is an infrastructure/authentication failure only, not evidence about the L2 data or replay validity. Wait for the retry before deriving metrics.


#### 10.214.12. Push-trigger input default correction (2026-12-08)

- QA run 47945023198 also stopped at artifact download. The prior correction had added `actions: read`, but the workflow was push-triggered: `inputs.source_run_id` was empty for a push event, despite its `workflow_dispatch` default. Therefore download-artifact received no source run ID and returned Not Found.
- Updated the expression to use the explicit source run ID 47934618156 when `inputs.source_run_id` is empty. Latest artifact-side QA run: 47945096413. It has passed dependency installation and is currently downloading the 1.04 GB source artifact; replay QA has not started as of this entry.


#### 10.214.13. Full 48-anchor L2 strict replay QA result (2026-12-08)

- Artifact-side QA run 47945096413 completed successfully; QA artifact 16116532520. All 1,353/1,353 hourly Parquet-Zstandard objects downloaded, zero file errors, 48 anchor windows checked (8 event + 40 controls).
- Result: **0/48 strict replay-valid windows** under the current conservative checkpoint+sequence criteria. All 48 lack a usable snapshot at the first hourly file; only 4/48 contain any snapshots within their 48-hour windows, all four from EPT controls (14–19 snapshot-bearing hours each), but those four also contain sequence mismatches and hour-boundary gaps.
- Across windows: 33/48 have at least one post-latest-snapshot sequence mismatch; 8/48 have an hour-boundary gap; aggregate per-window mismatch count 122 (same underlying hourly data is reused across overlapping controls, so this is not 122 independent missing packets). 44/48 have zero snapshots anywhere in their feature window.
- No book state, wall size/lifetime/replenishment/pull metric, or pump-prediction performance was computed. The result is a data/replay integrity blocker, not evidence that liquidity walls fail as a trading hypothesis.
- Important next technical question: whether a valid earlier snapshot/checkpoint exists before each feature-window start and whether every intervening update can be chained to the first feature timestamp. The current 48-hour artifact does not include those earlier hours. Do not relax sequence validation or infer missing book states. Next step is a bounded, source-availability scan for pre-window checkpoints and a precise byte estimate before any additional large download; the one-time 100 MB waiver is consumed and is not standing authorization.
- Report artifact: `pump-l2-frozen-sample-strict-qa` (run 47945096413, artifact 16116532520). Raw data remains uncommitted.


#### 10.214.14. Bounded pre-window checkpoint scan launched (2026-12-08)

- Added `research/pump_l2_precheckpoint_24h_size_scan.py` and workflow `.github/workflows/pump-l2-precheckpoint-24h-size-scan.yml` on the same research branch.
- The scan probes only the 24 hourly objects immediately before each of the 8 eligible symbols' earliest feature-window start (up to 192 unique object keys). It requests byte-range metadata only; it does not download/commit raw data.
- It records source availability, exact compressed object sizes where the server returns Content-Range, missing objects, unknown sizes/errors, and whether the known total is below 100 MB. It does not start any further raw-data download. This respects that the prior 100 MB waiver was one-time only.
- Workflow run 47946291964 is in progress. No pre-window checkpoint availability or additional data-size claim until its report is returned.


#### 10.214.15. 24h pre-window source-size scan result (2026-12-08)

- Pre-window byte-range scan run [47946291964](https://github.com/MeaAi/mea/actions/runs/47946291964), artifact 16116237369, completed successfully.
- Eight history-eligible symbols; 24 hours immediately before each symbol's earliest required feature-window start; 192 unique hourly objects probed.
- All 192/192 objects returned available byte-range metadata. Missing 404: 0; unknown-size/errors: 0.
- Exact known compressed object-size sum: **163,334,412 bytes (163.334 MB decimal)**. This is metadata only; the scan read byte-range probes, not the market-data bodies.
- The prior 100 MB exception was explicitly one-time and is consumed. No further raw-data download was started. This scan establishes that the 24h pre-window extension exceeds the old cap; do not download these 192 objects without fresh explicit authorization.
- Interpretation: pre-window data is present, so the strict QA finding of 44/48 windows with no snapshot inside the 48h feature window does not by itself establish that no earlier checkpoint exists. It remains necessary to test whether an earlier snapshot can be chained through every intervening update. No book state or wall features have been reconstructed.
#### 10.214.16. Parquet footer-only checkpoint metadata scan launched (2026-12-08)

- Added research/pump_l2_precheckpoint_24h_footer_metadata.py and .github/workflows/pump-l2-precheckpoint-24h-footer-metadata.yml on the same research branch; script commit 66cb9384178ef0651d3926f999dad23e17dc83a4, workflow commit fc6a36d6d130e52cfec0b1bafcece118ede97392.
- The scanner uses HTTP byte-range requests and PyArrow Parquet footer metadata only. It blocks unbounded reads, does not request full object bodies, and records schema, row-group counts, and event_type min/max statistics to test for checkpoint/snapshot evidence in the 192 pre-window files.
- Workflow run [47947448988](https://github.com/MeaAi/mea/actions/runs/47947448988) is in progress. At launch it was installing PyArrow; no metadata counts or snapshot claim yet.
- This is a metadata-only diagnostic and does not authorize or perform another raw-data download. Even if footer statistics show snapshot presence, full lifecycle replay still requires strict update-sequence continuity; metadata evidence alone is not a valid reconstructed book.


#### 10.214.17. Footer metadata reader compatibility correction (2026-12-08)

- First footer scan run 47947448988 completed its workflow but produced no usable metadata: 0/192 Parquet files opened; all 192 returned PyArrow file-wrapper error "I/O operation on closed file". No range payload bytes were read and no market-data body was downloaded. This is a scanner implementation failure, not a source-data finding.- Updated the HTTP range reader to implement Python RawIOBase/readinto semantics while retaining the unbounded-read guard. Fix commit 548c0c899b735c1ffef212681568b6d15623b69d.
- Corrected rerun [47947654084](https://github.com/MeaAi/mea/actions/runs/47947654084) is still executing the metadata inspection step. No snapshot/checkpoint metadata result is claimed until its artifact is inspected.


#### 10.214.18. Sparse-footer reader redesign (2026-12-08)

- The RawIOBase compatibility rerun 47947654084 completed but still produced 0/192 metadata records; all files returned the same "I/O operation on closed file" wrapper error. This confirms that passing a custom Python file object into PyArrow is not a viable approach here. No HTTP range payload bytes were recorded and no full market-data object was downloaded.
- Replaced the custom seekable-file approach with a sparse in-memory Parquet envelope: the script fetches only the 4-byte PAR1 header, 8-byte trailer, and footer bytes via explicit HTTP Range requests; it then places those bytes at their original offsets in a zero-filled in-memory buffer and calls PyArrow read_metadata. Column chunks are never requested.
- Redesign commit: 56100cd6dec99c80d6b40023c2635e72febd58c9.
- Third attempt run [47947907930](https://github.com/MeaAi/mea/actions/runs/47947907930) is executing the metadata scan. It will report exact footer-only bytes and event_type statistics if successful. Until the artifact is inspected, no snapshot/checkpoint finding is asserted.

#### 10.214.19. Footer scan result: source objects are outer Zstandard streams (2026-12-08)

- Third metadata run [47947907930](https://github.com/MeaAi/mea/actions/runs/47947907930) completed successfully as a workflow, but data scan returned **0/192 Parquet metadata records**.
- All 192 pre-window objects begin with Zstandard frame magic `28 b5 2f fd`, not Parquet `PAR1`. The provider stores the whole .parquet.zst object as an outer Zstandard stream; Parquet footer byte offsets are not directly addressable from the compressed object.
- The scanner stopped at the 4-byte header probe per object (768 bytes total) and did not fetch full object bodies or Parquet footers. The previous sparse-Parquet assumption is invalid for these files.
- To inspect checkpoint events, the 163.334 MB compressed pre-window extension must be downloaded and decompressed (or a provider-side decoded/indexed endpoint must be found). The prior 100 MB permission was one-time and is consumed; no additional raw download was initiated. This L2 experiment is blocked pending a suitable smaller source or fresh explicit authorization.

#### 10.214.20. PUMP53 exact frozen-anchor validation and feature ablation (2026-12-08)

- Exact validation workflow [47947799015](https://github.com/MeaAi/mea/actions/runs/47947799015) completed. Data preflight: 96 anchors; 274 archives downloaded; 8,585,058 compressed bytes; no required archive unmeasured. Minute data valid for 96/96 anchors; daily EMA200 history valid for only 40/96 (5 event + 35 controls). Remaining 56 are excluded from daily comparisons, not counted as negative outcomes.
- Frozen criteria: PUMP32 signal = 12h return >=1.15%, 3h return < half of 12h, recovery from 18h low >=3%; outcome target = forward 48h high >=+20%. PUMP52 = daily close above prior 20-day high, EMA25 and EMA200.
- PUMP32 across all 16 event + 80 control anchors: event target hits 3/16 (18.75%); event signal count 5; controls alarmed 13/80 (16.25%); raw precision 3/18=16.7%. After 48h same-symbol cooldown: 3 event hits, 9 control alarms, 14 signals, precision 21.4%; cooldown removed 4 signals.
- On the common daily-valid cohort (5 events, 35 controls), PUMP32 signaled 2/5 events and 10/35 controls; both signaled events reached the +20% target. Event recall 40%, control false-positive rate 28.6%, hit-based precision 2/12=16.7%.
- PUMP52 strict confirmation: 0/5 events, 0/35 controls, zero signals. The daily filters separately passed: prior-20 breakout 1/5 events and 0/35 controls; above EMA25 3/5 events and 3/35 controls; above EMA200 0/5 events and 3/35 controls. The EMA200 filter alone eliminated all 5 daily-valid event anchors in this sample.
- Tested conjunction variants on common daily-valid anchors:
  - PUMP32 + prior-20 breakout: 0 event signals, 0 controls.
  - PUMP32 + EMA25: 1 event signal (target hit), 3 control signals; event recall 20% on the 5-event subset, control FPR 8.6%, hit-based precision 25%.
  - PUMP32 + EMA200: 0 event signals, 1 control signal.
  - PUMP32 + breakout AND EMA25: 0 signals.
  - PUMP32 + breakout OR EMA25: same as EMA25-only within PUMP32 (1 event, 3 controls).
- Conclusion: **PUMP53 hard AND confirmation does not improve this frozen sample; strict PUMP52 suppresses every event.** EMA25-only confirmation reduces control alarms but loses one of the two PUMP32 event hits; it is an exploratory trade-off, not a validated final rule. Small daily-valid event count (n=5) prevents generalization. No PUMP rule is promoted.
- This run was PUMP32/PUMP52 exact comparison, not the previously described PUMP45-ranking/PUMP52-confirmation design; do not claim PUMP45 has been validated by this run.


#### 10.214.21. PUMP32 signal outcome sensitivity and EMA25 cooldown (2026-12-08)

- Derived directly from the frozen PUMP53 result artifact; no market data downloaded, no anchors or PUMP32 thresholds changed.
- For the 18 PUMP32 signals (5 event-labelled, 13 controls), the 48h forward maximum reached:
  - +10%: 4/5 event signals; 1 control signal also reached +10%.
  - +15%: 4/5 event signals; 1 control signal also reached +15%.
  - +20%: 3/5 event signals; no control signal reached +20%.
  - +30%: 1/5 event signals; no control signal reached +30%.
  - These are conditional hit rates among PUMP32 event signals; full-manifest event capture is 4/16 at +10/+15, 3/16 at +20, and 1/16 at +30.
- PUMP32 + EMA25 (daily-valid subset only) had 4 signals: 1 event (which reached +20%) and 3 controls. Applying the already-tested 48h same-symbol cooldown reduced this to 2 signals: 1 event hit + 1 control alarm. On the 5-event/35-control daily-valid cohort this is 20% event capture, 1/35=2.9% control FPR, and 1/2=50% target-hit precision; on the full 16-event manifest the event capture is 1/16=6.25%.
- This variant reduces alarms in the small daily-valid subset but loses one of the two PUMP32 event signals and is highly sample-limited. It is not promoted or called a validated PUMP53 rule.


#### 10.214.22. PUMP53 status reconciliation / post-hoc ablation guard (2026-12-08)

- Prior PUMP53 proxy result 10.200 already tested hourly PUMP32 proxy AND PUMP52 on PUMP10's 4-symbol panel: 9 signals, 4 +20% hits, 5 false alerts; precision 44.44%, lower than PUMP52 alone (46.67%). It was exploratory and not exact PUMP45.
- PUMP45 implementation still has **no ranking score**; it alphabetically truncates the universe. PUMP38 score and PUMP40 group-out robustness both failed/no promotion. No score is eligible to be called "PUMP45 top-ranked coins".
- The exact PUMP32/PUMP52 run 10.214.20 was a preregistered PUMP53 AND-gate validation on the fixed 16 event/80 control manifest. The later EMA25/breakout/EMA200 ablations and target-threshold breakdowns in 10.214.20–21 are **post-hoc diagnostics on that validation sample**, not new independent tests. They must not be used to tune, promote, or select a live rule; no holdout is reopened and no further threshold/feature search on this manifest is permitted.
- Overall PUMP53 AND decision remains NO IMPROVEMENT / NOT PROMOTED, consistent with the earlier proxy test. Exact validation is constrained by 56/96 daily-invalid anchors; only 5 event + 35 control anchors support the daily comparison.
- Next valid PUMP45-ranking/PUMP52-confirmation experiment requires a newly preregistered, broad point-in-time dataset with exact 1m PUMP45 features, completed daily PUMP52 features, delisted symbols retained, and chronological event/symbol-purged evaluation. Existing 4-symbol PUMP10 development panel, PUMP32 fixed validation manifest, PUMP34 holdout, and PUMP38/PUMP40 score data are not eligible for further score tuning. Data inventory currently remains DATA-BLOCKED; do not download beyond approved limits or alter live scanner.


#### 10.214.23. Explicit one-time expanded L2 acquisition and replay-history extension (2026-12-08)

- User explicitly removed the prior download cap for this L2 wall-breakout test only and directed that enough historical data be acquired to fix replay integrity and obtain signal success/failure counts. This is a test-scoped authorization, not permission for unrelated PUMP or MEAFLOW downloads.
- Extended the frozen-sample downloader with 168 hours of pre-feature history per eligible symbol, retaining the original feature windows and storing raw files only in a temporary GitHub Actions artifact (not in the repository). Purpose: find a prior snapshot/checkpoint and chain all updates through the feature interval before calculating wall signals.
- First workflow attempt [47988955087](https://github.com/MeaAi/mea/actions/runs/47988955087) failed immediately due to a newline-escaping syntax error in the downloader; no files were downloaded. Corrected the syntax in commit d557a6bf942c1611c0fd50ff75ac9e9799abc4d7. The corrected push has triggered a new download run; no replay or signal result yet.
- Signal protocol to implement: reconstruct only from a verified snapshot/checkpoint plus continuous Binance update IDs; detect a near-price ask-wall pull/break for upward breakout; report each signal's forward 24h/48h target-hit and adverse outcome. Unverified book windows remain excluded. No successful/false signal counts are claimed in this entry.


#### 10.214.24. L2 wall-breakout replay and outcome test implementation (2026-12-08)

- Added `research/pump_l2_wall_breakout_test.py` and `.github/workflows/pump-l2-wall-breakout-test.yml`. The workflow waits for the expanded full-download run to complete successfully, downloads the temporary artifact, and emits only a compact results JSON artifact.
- Frozen signal definition: a near ask-side wall 0.15%–0.8% above mid, at least 4× median top-20 ask-level notional and at least $10,000 notional; signal when that wall is reduced by ≥70% within 180 seconds and mid crosses above its price. Same-symbol 6-hour cooldown.
- Outcome definition: Binance USD-M 1-minute candles after entry; +10% and +20% high-price targets within 48 hours; -10% adverse excursion before target counted as stop/failure; if target and stop occur in the same minute, resolve conservatively as stop. Candle request coverage was expanded to three 1,500-minute chunks to guarantee the full 48-hour horizon.
- The replay invalidates state on a sequence mismatch and resumes only at a subsequent snapshot. Signals are counted only inside the frozen event/control feature windows. These are preregistered implementation thresholds for this test, not a promoted PUMP rule. Results remain pending the expanded download and workflow execution.


#### 10.214.25. Wall-test workflow trigger correction (2026-12-08)

- Confirmed from GitHub Actions documentation that `workflow_run` will not start a workflow unless its workflow file is on the repository default branch. This research workflow is isolated to the PUMP research branch, so the initial chained trigger is not reliable.
- Changed the wall-test workflow to a branch push trigger guarded by a specific commit-message phrase, plus manual dispatch. After the expanded downloader finishes, the workflow file will be updated with that successful run ID and pushed with the exact trigger phrase; this will launch the test against the expanded artifact without using the old 48h-only artifact.
- No replay result or signal count yet.


#### 10.214.26. Downloader prehistory inclusion bug found and corrected (2026-12-08)

- Code inspection after launch found that the first 168h extension patch declared `earliest_by_symbol` but did not populate it or add prehistory keys to the file set. Run [47989029995](https://github.com/MeaAi/mea/actions/runs/47989029995) is therefore the original 1,353-file feature-window download only; it is not the expanded checkpoint-history dataset and must not be used for the wall replay test.
- Corrected the downloader to track each eligible symbol's earliest feature-window start and explicitly add 168 preceding hourly objects. The corrected expanded download is run [47989389208](https://github.com/MeaAi/mea/actions/runs/47989389208). This is the run that must be used for the test.
- The first run was not cancelled because the connected GitHub action set does not expose workflow cancellation. It is a redundant temporary download; its artifact will not be used. No test results yet.


#### 10.214.27. Explicit true/false signal report fields (2026-12-08)

- Updated the wall-test output to report event-window vs control-window signal counts, available outcomes, +20% true signals, no-+20% false/failed signals, and +20% precision explicitly, in addition to +10%/+20% hit and stop counts.
- This changes reporting only; the frozen wall criteria and outcome thresholds are unchanged. The expanded download run [47989389208](https://github.com/MeaAi/mea/actions/runs/47989389208) remains in progress.


#### 10.214.28. Expanded L2 partial-download diagnostics and replay correction (2026-12-08)

- Expanded 2,697-file run [47989389208](https://github.com/MeaAi/mea/actions/runs/47989389208) downloaded 2,456 files (1,796,772,523 compressed bytes) and reported 241 unavailable objects; the downloader exited before artifact upload, so this run cannot be used for replay. Eight of the original 16 event symbols were source-eligible (48 anchors); eight were excluded because requested history predates provider coverage.
- Corrected downloader to preserve partial data/report and configured artifact upload with `if: always()` so unavailable provider objects no longer discard the whole partial dataset. New run [48099231724](https://github.com/MeaAi/mea/actions/runs/48099231724) is underway with this artifact-preservation behavior.
- While cross-checking the prior strict QA code, found and fixed a replay bug in the wall test: snapshot checkpoint must use `final_update_id` from the grouped update-ID tuple, not a nonexistent `last_update_id`; removed the permissive bridge fallback and now require strict `pu == previous u` chain. The replay accepts partial file sets but still invalidates state at missing hours/gaps until a valid snapshot reanchors.
- No signal count or performance result yet. The failed 2,456-file attempt is not treated as a completed test.


#### 10.214.29. Expanded L2 run monitoring and trigger state (2026-12-08)

- Checked the intended partial-preservation download run [48099231724](https://github.com/MeaAi/mea/actions/runs/48099231724): it remains `in_progress`; its job is at the setup-complete state and the download step is still pending. No artifact is published yet. The duplicate run [48099208466](https://github.com/MeaAi/mea/actions/runs/48099208466) is also still in progress; neither has an artifact. No additional download was launched to avoid multiplying requests.
- Checked the wall-test trigger run [48099578442](https://github.com/MeaAi/mea/actions/runs/48099578442): it was `skipped` because the push did not satisfy the exact guarded commit-message phrase. This is a workflow trigger issue, not a failed signal test. Once the expanded artifact is available, correct the trigger phrase/path and launch replay against run 48099231724.
- No valid replay has started and no signal/outcome counts are available. Do not interpret the earlier strict replay 0/48 as the outcome of this expanded wall-breakout test; it was a source-coverage/checkpoint preflight only.


#### 10.214.30. Artifact and runner check; replay still blocked (2026-12-08)

- Rechecked expanded-download runs [48099231724](https://github.com/MeaAi/mea/actions/runs/48099231724) and [48099208466](https://github.com/MeaAi/mea/actions/runs/48099208466). Both remain `in_progress`, but GitHub job-step summaries still show the data-download step pending and no published artifacts. Job log endpoints currently return `BlobNotFound`, consistent with no available log stream yet; this does not establish a data-download failure or success.
- Reconfirmed the wall-test workflow expects artifact `pump-l2-frozen-sample-full-data-onetime` and default source run `48099231724`. The earlier wall-test trigger was skipped; no replay result JSON exists and no signal/outcome counts can be reported.
- Avoided launching a third download or storing raw L2 in the repository. Current blocker is the Actions run not advancing to the download step / publishing its artifact, not a signal-rule result. Continue monitoring these runs and start replay only after the artifact is present.


#### 10.214.31. Actions job state rechecked; no execution stream (2026-12-08)

- Rechecked run [48099231724](https://github.com/MeaAi/mea/actions/runs/48099231724), job [147593667464](https://github.com/MeaAi/mea/actions/runs/48099231724), and duplicate run [48099208466](https://github.com/MeaAi/mea/actions/runs/48099208466), job [147593583014](https://github.com/MeaAi/mea/actions/runs/48099208466). Both jobs remain in_progress; setup/checkout/Python setup completed, but the actual download step remains pending. Artifact lists are empty for both runs.
- Requested the job log for 147593667464; GitHub returned BlobNotFound (no downloadable log stream). This is a stalled/unobservable Actions job state, not evidence that the L2 data or strategy failed.
- The available GitHub connector exposes read/update and failed-job rerun operations but no workflow dispatch/cancel action. A third duplicate download would not solve the runner/job blockage and was not started. No raw data, replay, or signal outcome exists yet.
- Next viable recovery is to cancel these two stuck runs in GitHub Actions (Actions → each run → Cancel workflow), then launch a single clean downloader run after runner availability is restored; once its artifact appears, run the frozen wall replay. Until then report no result rather than inventing metrics.

#### 10.214.32. Expanded L2 artifact recovered; frozen wall replay launched (2026-12-09)

- Rechecked previously stalled expanded-download runs. Run [48099231724](https://github.com/MeaAi/mea/actions/runs/48099231724) completed successfully; job [147593667464](https://github.com/MeaAi/mea/actions/runs/48099231724) downloaded the expanded L2 dataset and uploaded artifact `pump-l2-frozen-sample-full-data-onetime`, artifact ID `16204006256`, size `1,798,246,595 bytes` (~1.798 GB), SHA-256 `bc466134c13988e88a560ed0d3b81bf13fe123f8f11f22d8c6e54074496421bc`. It expires 2026-12-15. Run `48099208466` also completed and produced a duplicate artifact `16199304262` of the same size; primary source is `48099231724`, so no second copy is used.
- Raw L2 remains only in temporary Actions artifacts; no raw data was committed to the repository. This acquisition is covered by the user's one-time L2 test authorization.
- Updated the existing wall-test workflow on this same branch with the primary source run ID and launched replay run [48176659876](https://github.com/MeaAi/mea/actions/runs/48176659876), job `147868376565`, commit `549a5c5c99d264bae49e5aea5b8af7c6372f0501`. Dependencies installed successfully. At log update, the workflow is downloading the artifact; replay, signal counts, and outcome evaluation are still pending.
- Frozen protocol and thresholds remain unchanged: near ask wall 0.15%-0.8% above mid, >=4x median top-20 ask-level notional and >=$10,000; wall quantity pulled >=70% within 180s and mid crosses above wall; 6h same-symbol cooldown. Outcomes: 48h +10%/+20% targets, -10% adverse stop, same-minute target/stop resolved as stop.
- Next step: wait for run `48176659876` to complete, inspect its compact results artifact, then record event/control signal counts, target hits, stops, precision, sequence-gap/snapshot coverage, and PASS/FAIL/INCONCLUSIVE decision. MEAFLOW72 and live scanner remain untouched.

#### 10.214.33. Expanded L2 download complete; strict book replay underway (2026-12-09)

- Replay workflow [48176659876](https://github.com/MeaAi/mea/actions/runs/48176659876), job `147868376565`: dependency installation and cross-run artifact download completed successfully. The 1.798 GB expanded artifact is now on the runner.
- The frozen replay step is currently `in_progress`; compact results artifact has not yet been uploaded. Therefore signal count, event/control split, target-hit outcomes, and precision remain pending. No result is inferred from workflow duration.
- No further download was launched. Continue monitoring run `48176659876`; once complete, inspect `pump-l2-wall-breakout-results` and append the exact metrics/decision. Existing raw artifacts remain temporary and uncommitted.

#### 10.214.34. Frozen L2 wall replay completed; result INCONCLUSIVE (2026-12-09)

- Replay run [48176659876](https://github.com/MeaAi/mea/actions/runs/48176659876) completed successfully at the workflow level. Downloaded compact artifact `pump-l2-wall-breakout-results`, artifact ID `16230866668` (878 bytes), SHA-256 `7fd4531cedffc7e478d5da5ffa727b93f8f19b7d83203215f6cf8e0be4f896fd`.
- Dataset diagnostics: 2,456 hourly files, 8 symbols. Only AI16ZUSDT (665 snapshots, 229 sequence gaps) and EPTUSDT (665 snapshots, 211 sequence gaps) had snapshots; six symbols had zero snapshots. All eight symbols report `valid_at_end=false`. Strict contiguous book coverage was not established.
- Signal output: 1 candidate, in control window (EPTUSDT, 2025-06-30 07:56:54.624 UTC), initial wall notional $18,011.34 and 32.27× median top-20 level notional. No event-window signal. The candidate's forward candle outcome request returned HTTP 451; `outcome_available=0`. Thus there are no evaluable true/false signals, no target hits or stop counts, and precision is undefined (reported placeholder 0.0 is not a valid measured precision).
- Decision: **INCONCLUSIVE / DATA-QUALITY FAIL — do not promote or trade this wall signal.** This is not evidence that the liquidity-wall hypothesis works or fails; replay ran, but strict L2 continuity and forward outcomes were not available. The 1 control candidate is unvalidated and cannot be counted as a false alarm without its outcome.
- Next research step: fix the forward-candle source/request path so it does not return HTTP 451, and obtain/verify snapshot-anchored continuous update-ID windows for eligible symbols. Then rerun the same frozen thresholds on the same PUMP branch; do not tune thresholds based on this invalid sample. Raw L2 stays in temporary artifact; no raw files committed. MEAFLOW and live scanner untouched.


#### 10.214.35. Forward-candle archive-source retry launched (2026-12-09)

- To address the HTTP 451 from the REST futures-kline endpoint without changing the frozen wall thresholds or claiming the L2 replay was valid, added `research/pump_l2_outcome_archive_retry.py`. It retrieves the original compact result and retries the EPTUSDT 48h outcome using Binance Vision official USD-M monthly 1m kline ZIP archives, requiring all 2,880 minutes to be present and contiguous before classifying target/stop.
- Added `.github/workflows/pump-l2-outcome-archive-retry.yml` on the same branch `research/pump14-microstructure-sample`. It downloads only the compact original result artifact (run `48176659876`), not the 1.8 GB raw L2, and uploads a compact retry report.
- Workflow run [48192431813](https://github.com/MeaAi/mea/actions/runs/48192431813) started. At log time the archive download/outcome step was in progress; no result is claimed yet.
- This retry can only resolve the one candidate's forward candle outcome. It cannot fix the original snapshot sequence gaps (AI16ZUSDT 229; EPTUSDT 211), create missing L2 snapshots for the other six symbols, or turn the test into a valid precision estimate. Keep overall L2 decision **INCONCLUSIVE / DATA-QUALITY FAIL** unless separate continuous L2 windows are obtained and replayed.
- No raw data committed. No new branch created. MEAFLOW and live scanner untouched.


#### 10.214.36. Binance Vision archive retry resolved the sole candidate outcome (2026-12-09)

- Archive retry workflow [48192431813](https://github.com/MeaAi/mea/actions/runs/48192431813) completed successfully. Compact artifact [16231218910](https://github.com/MeaAi/mea/actions/runs/48192431813) reports the official Binance Vision USD-M monthly 1m archives for EPTUSDT June and July 2025 downloaded successfully.
- The 48h forward window contains exactly 2,880 1-minute candles with continuous timestamps. Entry mid: 0.0045575; +10% threshold: 0.00501325; +20% threshold: 0.005469; -10% stop: 0.00410175.
- Outcome: **-10% stop touched first** at 2025-07-01 08:22 UTC (Unix ms 1751394120000); neither +10% nor +20% target was hit before the stop. Thus the sole observed candidate had a negative forward outcome, and it was in a preregistered control window, not an event window.
- This resolves the HTTP 451 candle-data blocker for this candidate. It does not repair the original L2 sequence gaps or create a valid continuous order book; therefore the overall L2 experiment remains **INCONCLUSIVE / DATA-QUALITY FAIL**, with one negative control candidate and no valid event signals. Do not compute or claim strategy precision from this one data-quality-invalid candidate, and do not tune thresholds from it.
- No raw L2 or candle archive committed; only the compact report artifact is retained temporarily. Same branch only; MEAFLOW and live scanner untouched.


### 10.214.37 — L2 sağlayıcı şema/süreklilik teşhisi hazırlandı (2026-12-09)
- Önceki karar: L2 ölçümü hâlâ **INCONCLUSIVE / DATA-QUALITY FAIL**; CryptoHFTData örneklerinde snapshot eksikliği ve sequence kopmaları çözümlenmeden eşik/strateji ayarı yapılmayacak.
- Bu adımda yalnızca küçük örneklemli sağlayıcı teşhisi hazırlandı; tam 1.8 GB indirme tekrarlanmadı, ham dosyalar repoya eklenmedi.
- Yeni teşhis betiği: `research/pump_l2_provider_schema_probe.py` (6 saatlik nesne: EPTUSDT, AI16ZUSDT ve snapshot eksikliği görülen iki karşılaştırma sembolü; parquet sütunları, event/type değerleri, snapshot alanları ve sequence alanlarının temel süreklilik özetini çıkarır).
- Geçici Actions artifact workflow: `.github/workflows/pump-l2-provider-schema-probe.yml`; 7 günlük saklama, kaynak parquet dosyaları yalnızca artifact içinde.
- Commitler: betik `3c8bf36543460babbefda953a565c31e42577383`; workflow `1f80fcb9e7e1a9b9842b6c5fdf0cd1692e4d4f45`.
- İlk commit-SHA workflow-run sorgusu sonuç döndürmedi; bu nedenle bu kayıt **betik/Workflow kurulumu** olarak işaretlenmiştir, veri teşhisi çalışmış gibi raporlanmamıştır. Bir sonraki adım: Actions çalışmasını doğrulamak; artifact oluşunca şemayı inceleyip parser/gerçek veri boşluğu ayrımını yapmak.
- Karar: L2 hipotez eşikleri değiştirilmedi; sonuç/sinyal/precision iddiası yok.


### 10.214.38 — L2 sıra kopukluğu sayımında olası parser hatası bulundu (2026-12-09)
- CryptoHFTData'nın resmi Binance Futures wire-format/dataset dokümanları doğrulandı: her L2 satırı bir **price-level** satırıdır; aynı mesajın update ID'leri çok sayıda bid/ask satırında tekrarlanır. Snapshot da birden fazla satıra bölünür; snapshot kimliği `event_time + last_update_id` ile tanımlanmalı. Update zinciri `prev_final_update_id == önceki mesajın final_update_id` koşuluyla, mesaj başına bir kez kontrol edilmelidir.
- Kaynak: https://www.cryptohftdata.com/docs/wire-format-binance-futures ve https://www.cryptohftdata.com/datasets/binance-orderbook-data (doküman erişimi 2026-12-09).
- Önceki rapordaki AI16Z 229 / EPT 211 sequence-gap sayıları **raw rows üzerinden sayıldıysa geçersiz olabilir**. Bu sayılar henüz düzeltilmiş ölçüm değildir; kesin yeniden hesaplanana kadar gap sayısı olarak kullanılmayacak.
- Teşhis betiği düzeltildi: `research/pump_l2_provider_schema_probe.py`, commit `1ee4c4092d93afab0ae8ca73994f320bf6bf90b3`. Artık parent mesajları ID alanlarıyla deduplicate ediyor, message-level `pu/u` sürekliliği ve snapshot-to-first-update anchor uyumunu kontrol ediyor. Endpoint resmi dokümana göre `/v1/download` olarak güncellendi.
- Workflow `pump-l2-provider-schema-probe.yml` commit ile yeniden tetiklenmeye çalışıldı; GitHub connector'ın commit-SHA run sorgusu yine boş döndürdü. Dolayısıyla betik henüz gerçek dosya çıktısı üretmiş olarak kabul edilmiyor.
- Karar: Bu yeni bulgu, önceki "sequence gaps" yorumunu geri çekmeye yeter; **veri kalitesi sonucu hâlâ inconclusive**, fakat artık öncelikli doğrulama raw-row gap sayısını message-level olarak yeniden hesaplamak. Eşikler ve sinyal mantığı değişmedi.


### 10.214.39 — L2 örnek dosyalarının Zstandard sarmalı tespit edildi; ilk gerçek parser koşusu düzeltildi (2026-12-09)
- Workflow run `48193310692` başarıyla tetiklendi ancak ilk parser koşusu Parquet magic/footer hatası verdi. Artifact `16233620127` incelendi: altı dosyanın tamamı `28 b5 2f fd` Zstandard frame magic'iyle başlıyor; dosyalar doğrudan Parquet değil, **Zstandard ile sıkıştırılmış Parquet**.
- İlk decompression düzeltme denemesi de `path.write_bytes(body)` satırını değiştirmediği için ham compressed body'yi yazmaya devam etti. Run `48195602725` bu nedenle aynı Parquet footer hatasıyla başarısız oldu. Bu bir kaynak verisi hatası değil, teşhis betiğindeki decompression çağrısının eksik kalmasıydı.
- Gerçek düzeltme commit'i: `96acdd371cdffeca266dd4877ef7020eda2df91d`; indirme sonrası `zstd.ZstdDecompressor().decompress(body)` ile decompress edilmiş byte'lar diske yazılıyor. Workflow bağımlılıklarına `zstandard` eklenmişti.
- Bu kayıt anında son commit için Actions run henüz görünür değildi; dolayısıyla message-level sequence sonuçları henüz elde edilmiş sayılmıyor.
- Karar: 229/211 row-level gap iddiaları hâlâ geçersiz/teyitsiz. Bir sonraki çalıştırma, decompress edilmiş 6 örnek dosyayı parse ederek event-type dağılımı, benzersiz snapshot/update mesaj sayısı, message-level `pu/u` zinciri ve snapshot anchor uyumunu raporlamalı. Eşikler değişmedi.


### 10.214.40 — Zstandard açılımı başarılı; mesaj sıralama kontrolü henüz geçerli değil (2026-12-09)
- Doğrulama workflow run: `48195741820` (success); artifact: `16233297101` (16,934,514 byte; 7 gün saklama). Altı dosyanın tamamı decompress edilip Parquet olarak okundu; beklenen alanların hiçbiri eksik değil.
- Örnek dosya özeti (satır / benzersiz mesaj):
  - EPTUSDT 2025-06-30 07: 323,854 satır; 12 snapshot / 56,481 update mesajı.
  - AI16ZUSDT 2025-06-30 07: 389,019 satır; 12 snapshot / 67,404 update mesajı.
  - EPTUSDT 2025-07-01 08: 50,554 satır; 0 snapshot / 14,623 update mesajı.
  - AI16ZUSDT 2025-07-01 08: 115,313 satır; 0 snapshot / 22,634 update mesajı.
  - ACXUSDT 2025-07-01 08: 30,515 satır; 0 snapshot / 13,165 update mesajı.
  - 1000WHYUSDT 2025-07-01 08: 26,450 satır; 0 snapshot / 13,382 update mesajı.
- Önemli metodoloji hatası: probe betiği benzersiz mesajları koruduktan sonra sequence kontrolünü kaynak satır sırasına göre yaptı; zaman alanına göre sıralamadı. Bu nedenle raporlanan `pu` uyuşmazlıkları (EPT 30 Haziran 37,654; AI16Z 30 Haziran 44,936; diğer saat dosyalarında 8,300–16,606) **geçerli gap sayısı değildir** ve veri bozukluğu kanıtı olarak kullanılamaz. Ayrıca snapshot anchor kontrolü de ilk kaynak-sıra update'ine göre yapıldığı için geçerli senkronizasyon testi değildir.
- Karar: Sıkıştırma/parser engeli çözüldü; L2 verisi henüz PASS/FAIL olarak sınıflandırılmadı. Bir sonraki düzeltme: benzersiz parent mesajları `event_time` ve `received_time` ilişkisini inceleyerek kronolojik sıralamak; aynı update kimlikli olası tekrarları ayıklamak; Binance USD-M diff-depth senkronizasyon kuralını (snapshot `lastUpdateId`, ilk event `U/u`, sonraki `pu == önceki u`) resmi protokole göre uygulamak. Bu doğrulama tamamlanana kadar eski EPT kontrol penceresi adayı ve tüm L2 performans sonuçları inconclusive kalır.
- L2 eşikleri dondurulmuş olarak kaldı: ask wall mid'in %0.15–0.80 üstünde; notional >=$10k ve top-20 ask medyanının >=4x'i; 180 saniyede >=%70 çekilme ve ardından mid'in wall seviyesini aşması. Yeni strateji sonucu veya eşik optimizasyonu yapılmadı.


### 10.214.41 — Kronolojik parent-message zinciri sıfır pu kopuğu gösterdi; snapshot kontrolü düzeltildi (2026-12-09)
- Workflow run `48201354397` (success), artifact `16235734911`; script commit `393021a35861030967eb2eca8a1fe0287740f289`.
- Altı dosyanın tümü açıldı; her dosyada benzersiz parent update mesajları `(U,u,pu)` üzerinden çıkarıldı. `event_time` ana sıralama, `transaction_time`, `received_time`, `U`, `u` deterministik tie-breaker olarak kullanıldı.
- Sonuç: altı dosyanın tamamında sıralı update mesajları arasında `pu != önceki u` sayısı **0**, final update ID'nin azaldığı adım sayısı **0**. Mesaj adetleri: EPT 30 Haziran 18,827; AI16Z 30 Haziran 22,468; EPT 1 Temmuz 14,623; AI16Z 1 Temmuz 22,634; ACX 13,165; 1000WHY 13,382.
- Snapshot kontrolünün ilk sürümü hatalı şekilde snapshot zamanından sonraki ilk timestamp mesajını seçiyordu. Binance prosedüründe önce `u < lastUpdateId` olan tampon mesajlar atılır; ilk kalan mesaj `U <= lastUpdateId <= u` koşulunu sağlamalıdır. Bu nedenle anchor kontrolü update-ID sırasına göre düzeltildi.
- Düzeltme commit'i `64feedf2dedbc2bddcd4688aafa1df88165aaf19`; workflow run `48201769807` (run 9) bu anchor düzeltmesini çalıştırıyor. Bu kayıt anında kurulum adımı tamamlandı, probe adımı bekleniyor; yeni anchor sonuçları henüz mevcut değil.
- Yorum: örneklenen altı saatte update zincirinin `pu/u` sürekliliği güçlü biçimde doğrulandı. Ancak iki sembolde 30 Haziran dosyasında snapshot mevcut; 1 Temmuz dosyalarında snapshot yok. Dolayısıyla tüm tarih aralığı için snapshot senkronizasyonu henüz kanıtlanmadı. Veri kalitesi genel PASS ilan edilmedi; tam L2 replay öncesi snapshot anchor ve saatler arası zincir devamlılığı doğrulanacak.
- Strateji eşikleri değiştirilmedi; henüz yeni performans metriği veya başarılı sinyal iddiası yok.


### 10.214.42 — Düzeltilmiş snapshot anchor testi 24/24 geçti (2026-12-09)
- Workflow run `48201769807` (success), artifact `16236776511`; kod commit'i `64feedf2dedbc2bddcd4688aafa1df88165aaf19`.
- Binance senkronizasyon prosedürüne uygun olarak her snapshot için `u < lastUpdateId` olan update mesajları atlandı; ilk `u >= lastUpdateId` mesajı seçilip `U <= lastUpdateId <= u` kontrol edildi.
- Sonuç: snapshot bulunan iki örnek dosyada EPTUSDT **12/12**, AI16ZUSDT **12/12** anchor uyumu; toplam **24/24**. Altı dosyanın tamamında update zinciri `pu` kopuğu **0**, final ID gerilemesi **0**.
- Düzeltme: 10.214.41 kaydındaki toplam update mesaj sayısı ve önceki ara yanıttaki toplam sayım hatalı yazılmıştı. Doğru toplam **105,099** (18,827 + 22,468 + 14,623 + 22,634 + 13,165 + 13,382); 108,099 değil.
- Sınır: 1 Temmuz 08 dosyalarının dördünde snapshot bulunmadığından bu dosyalar için anchor testi yapılamadı. Bu test yalnızca seçilen örnek saatleri doğrular; tüm 2,456 dosyaya genellenemez.
- Karar: Örneklenen dosyalar için L2 mesaj zinciri ve mevcut snapshot anchor'ları **PASS**. Veri kümesinin tamamı için genel PASS henüz verilmedi. Sonraki aşama, gerçek EPT kontrol penceresini ve aday pump/event pencerelerini kapsayan komşu saatleri dahil ederek saatler arası zinciri ve snapshot mevcudiyetini kontrol etmek; ardından sadece doğrulanmış aralıkta likidite duvarı replay'i yapmak. L2 eşikleri değişmedi; yeni performans sonucu yok.


### 10.214.43 — Komşu saatler için genişletilmiş L2 kalite taraması başlatıldı (2026-12-09)
- Genişletme commit'i `373bed30e09eb447835a1b5fbf17a100ef0f3939`; workflow run `48202009409` (run 10).
- Önceki altı örneğe ek olarak EPTUSDT/AI16ZUSDT için 30 Haziran 06:00 ve 08:00; ACXUSDT/1000WHYUSDT için 30 Haziran 07:00; dört sembol için 1 Temmuz 07:00 ve 09:00 saatleri taramaya eklendi. Amaç, EPT kontrol adayı çevresinde komşu saatlerin snapshot bulunurluğunu ve update ID zincirinin sürekliliğini kontrol etmek.
- Bu kayıt anında Actions kurulumu devam ediyor; probe sonucu henüz alınmadı. Sağlayıcıda bulunmayan dosyalar hata olarak raporlanacak; veri yokluğu geçerli sıfır mesaj sayısı gibi yorumlanmayacak.
- Eşikler değişmedi; performans replay'i henüz başlatılmadı.


### 10.214.44 — 20 saatlik L2 örneklemesi genişletildi; dosya içi zincir ve snapshot anchor PASS (2026-12-09)
- Genişletilmiş workflow run `48202009409` (run 10) başarıyla tamamlandı; artifact `16235318681` (57,733,453 byte; 7 gün saklama), commit `373bed30e09eb447835a1b5fbf17a100ef0f3939`.
- Örneklem 20 saatlik dosyadan oluşuyor: EPTUSDT ve AI16ZUSDT için 30 Haziran 06/07/08; ACXUSDT ve 1000WHYUSDT için 30 Haziran 07; dört sembolün tamamı için 1 Temmuz 07/08/09.
- Sonuç: **20/20 dosya** indirildi ve parse edildi; toplam **3,241,822 satır**, **347,257 benzersiz update mesajı**, **96 snapshot mesajı**. Snapshot bulunan sekiz dosyadaki anchor kontrolü **96/96** geçti. Her dosyada message-level `pu == önceki u` kontrolünde **0 kopukluk**, final update ID gerilemesinde **0** bulundu.
- Önemli sayım düzeltmesi: 10.214.43 ara raporundan sonraki kullanıcı yanıtında 339,075 update ve 120/120 anchor yazılmıştı; artifact JSON'un yeniden toplanması doğru değerleri 347,257 ve 96/96 olarak doğruladı. Bu kayıt doğru sayıları esas alır.
- Sınır: dosya içi PASS, saatler arası sınırın PASS olduğu anlamına gelmez. 1 Temmuz 07/08/09 dosyalarında snapshot yoktur; bunlar için anchor testi yapılamadı. Bu nedenle tüm 20 dosyanın zinciri henüz kesintisiz ilan edilmedi.
- Sonraki kontrol için commit `fa9f8a2b4ad3a98d288f173cdf1f284037e3c915`, workflow run `48202436278` (run 11) başlatıldı. Yeni sürüm aynı sembol/tarihte örneklenmiş ardışık saatlerin son `u` değeri ile sonraki saatin ilk `pu` değerini karşılaştırıyor; sonuç bekleniyor.
- L2 hipotez eşikleri dondurulmuş durumda: ask wall mid'in %0.15–0.80 üstünde; notional >=$10k ve top-20 ask medyanının >=4x'i; 180 saniyede >=%70 çekilme ve ardından mid'in wall seviyesini aşması. Bu kayıt bir strateji performans testi değildir; sinyal başarı/precision sonucu çıkarılmaz.


### 10.214.45 — 12 ardışık saat sınırında L2 update zinciri kesintisiz (2026-12-09)
- Workflow run `48202436278` (run 11), artifact `16237102696`; kod commit'i `fa9f8a2b4ad3a98d288f173cdf1f284037e3c915`.
- 20 saatlik örnek içinde aynı sembol/tarih için ardışık saat bulunan **12 sınırın 12'sinde** önceki saatin son `final_update_id` değeri, sonraki saatin ilk `prev_final_update_id` değeriyle birebir eşleşti: **12/12 PASS, 0 mismatch, 0 not-checked**.
- Kontroller EPTUSDT ve AI16ZUSDT 30 Haziran 06→07→08; EPTUSDT, AI16ZDT, ACXUSDT ve 1000WHYUSDT 1 Temmuz 07→08→09 aralıklarını kapsıyor. (Sembol adı: AI16ZUSDT.)
- Böylece örneklenen aralıklarda hem dosya içi `pu/u` sürekliliği hem de saatler arası devamlılık doğrulandı. 1 Temmuz dosyalarında snapshot bulunmadığından bu üç saatlik akışın başlangıç anchor'ı ayrı olarak kanıtlanmış değildir; 30 Haziran 06-08 EPT/AI16Z ve 30 Haziran 07 ACX/WHY snapshot'ları anchor'lıdır.
- Bu sonuç veri kalitesi PASS'idir; likidite duvarı sinyalinin performansı değildir. Sonraki aşama, snapshot ile order book'u yeniden kurup dondurulmuş ask-wall eşiklerini gerçek replay'de uygulamaktır. Eşikler değişmedi.


### 10.214.46 — İlk L2 replay denemesi geçersiz bulundu; price-level satır koruma hatası düzeltildi (2026-12-09)
- İlk gerçek replay workflow run `48202982328` (run 12), artifact `16236408277`; script commit'i `09d65b44b34441f5c65e9e1f76c4c48b6b9ceaae`.
- İlk çıktı dört sembolde 0 wall candidate / 0 signal gösterdi; ancak EPT replay'de 58,405 update mesajından yalnızca 395 geçerli mid gözlemi üretildi ve replay 3 saatlik pencerenin ilk yaklaşık 130 saniyesinde kaldı. Bu, piyasa davranışı değil, replay uygulaması hatası olduğuna işaret etti.
- Kök neden: mesaj zinciri için doğru olan `(U,u,pu)` parent-level dedup, order-book replay'de de kullanılmış; böylece bir update mesajının farklı `side/price/quantity` level satırları silinmişti. Book state eksik kaldı ve crossed-book filtreleri mesajların çoğunu dışladı.
- Karar: run 12'nin **0 candidate / 0 signal** sonucu strateji başarısızlığı olarak kullanılmayacak; performans karşılaştırmasına dahil edilmeyecek.
- Düzeltme: replay artık `(U,u,pu,side,price,quantity)` seviyesinde yalnızca gerçek mükerrer satırları ayıklıyor ve mesajın tüm price-level değişikliklerini uyguluyor. Best bid/ask ve büyük ask seviyeleri için heap/set tabanlı hızlandırma eklendi. Kod commit'i `2662cf64e6d714b0a2c5aa098da84fd5341d743b`; doğrulanmış yeniden replay workflow run `48203649608` (run 14) başladı.
- Dondurulmuş eşikler değişmedi. Geçerli replay sonucu gelmeden sinyal performansı hakkında hüküm verilmeyecek.


### 10.214.47 — İlk tam order-book replay: tek duvar çekilmesi bulundu, fakat pull/kırılım aynı update mesajında (2026-12-09)
- Workflow run `48203875665` (run 15), artifact `16236649150`; kod commit'i `81c393057b4de937c511b39a9c8e5711c86965f4`.
- Veri kalite sonuçları: 20/20 saatlik dosya, 3,241,822 satır, 347,257 benzersiz update mesajı; 96/96 snapshot anchor PASS; 12/12 komşu saat sınırı PASS; dosya içi pu kopuğu 0 ve ID gerilemesi 0.
- Replay dört snapshot-anchored aralığı kapsadı: EPTUSDT 3 saat (58,405 update), AI16ZUSDT 3 saat (66,752), ACXUSDT 1 saat (13,570), 1000WHYUSDT 1 saat (12,058). Toplam 150,785 update mesajının 150,785'inde geçerli mid üretildi; empty-book/crossed-book atlaması 0.
- Dondurulmuş eşiklerle 5 aday duvar bulundu: EPTUSDT 1, ACXUSDT 4, AI16ZUSDT 0, 1000WHYUSDT 0. Pull + mid crossing koşulunu karşılayan **tek tetik** EPTUSDT'de oluştu.
- EPTUSDT tetik ayrıntısı: 2025-06-30 07:56:54.502 UTC; duvar 0.004538; sinyal mid 0.0045575; başlangıç miktarı 3,960,639; kalan 0 (100% çekilme); duvar yaşı 134.799 saniye. 30 dakikada MFE +3.16%, MAE -0.022%; 60 dakikada MFE +3.52%, MAE -0.022%. Her iki ufukta da +10% hedef ve -10% stop görülmedi (NEITHER).
- Kritik sıralama sınırlaması: pull ve mid'in duvarı aşması **aynı update mesajında** gerçekleşti; aynı mesaj içindeki mikro-sıra kanıtlanamaz. Bu tetik kesin "önce çekilme, sonraki mesajda kırılım" olarak sınıflandırılmayacak. Dolayısıyla bu kayıtla başarılı sinyal sayısı henüz **0 kesin sinyal**; bir belirsiz/same-update olay var.
- Karşılaştırma: bu olay, daha önce kontrol penceresi olarak incelenen EPTUSDT 2025-06-30 07:56:54.624 civarındaki olaya yaklaşık 122 ms uzaklıkta. Önceki Binance 1m kline kontrolünde aynı kontrol penceresinde +10% hedef öncesi -10% stop görülmüştü; bu nedenle erken pump başarısı lehine kanıt değildir.
- Sonraki düzeltme: pull update ID'si kaydedilip kırılımın **daha sonraki ayrı update ID** içinde gerçekleşmesi şartı getirildi. Kod commit'i `5c1e69e18413f3f886d3bde08b24bb17fd7a57d0`; workflow run `48204573996` (run 16) sonuç bekliyor.
- Karar: Eşikler değiştirilmedi. Bu örneklemde L2 hipotezi henüz başarılı sinyal göstermedi; örneklem kontrol ağırlıklı ve sınırlı olduğu için nihai ret kararı da verilmedi. Bir sonraki aşama, kesin tetik çıkarsa aynı kuralla daha fazla tarih/sembolde PUMP event ve control pencerelerini test etmek.


### 10.214.48 — Aynı update içindeki pull/kırılım olayları kesin sinyalden çıkarılıyor (2026-12-09)
- Run 15 replay'inde bulunan tek EPTUSDT olayı, wall quantity'nin sıfıra indiği ve mid'in wall seviyesini aştığı **aynı parent update ID** içinde gerçekleşti. Bu nedenle bu iki olayın sırasını L2 kaydından ayırt etmek mümkün değil.
- Nihai sınıflandırmada aynı update içindeki olaylar başarılı sinyal sayılmayacak. Replay koduna `pulled_u` eklendi; kırılımın `u > pulled_u` olan daha sonraki ayrı update mesajında gerçekleşmesi şartı getirildi.
- Düzeltme commit'i `5c1e69e18413f3f886d3bde08b24bb17fd7a57d0`; workflow run `48204573996` (run 16) çalışıyor. Sonuç gelene kadar aynı-update olay **belirsiz**, kesin sinyal sayısı **0** kabul ediliyor.
- Bu değişiklik eşik optimizasyonu değildir; hipotezin nedensel sıralama şartını doğru uygulamak içindir.


### 10.214.49 — Strict pull-then-cross replay tamamlandı: 0 kesin sinyal (2026-12-09)
- Workflow run `48204573996` (run 16), artifact `16238015928`; kod commit'i `5c1e69e18413f3f886d3bde08b24bb17fd7a57d0`.
- Strict replay sonuçları: EPTUSDT (58,405 update) 1 aday duvar, 0 sinyal; AI16ZUSDT (66,752) 0 aday/0 sinyal; ACXUSDT (13,570) 4 aday/0 sinyal; 1000WHYUSDT (12,058) 0 aday/0 sinyal.
- Toplam 150,785 update mesajında 150,785 mid gözlemi üretildi; empty-book/crossed-book atlaması 0. Dondurulmuş koşullarla 5 wall candidate instance bulundu; kesin sinyal 0.
- EPTUSDT'deki tek pull+cross olayı aynı parent update ID içinde olduğundan strict `u > pulled_u` koşuluyla doğru biçimde elendi. Bu run'da sinyal outcome sample `n=0`; dolayısıyla precision/başarı oranı **hesaplanamaz (0/0)**. "0 sinyalin 0'ı doğru" şeklinde başarı oranı yazılmamalı; doğru ifade, henüz geçerli sinyal yok ve doğruluk ölçülemedi.
- Bu 8 saatlik replay yalnızca 4 snapshot-anchored aralık ve 5 wall candidate içeriyor; 0 kesin sinyal, hipotezin genel başarısızlığını kanıtlamaz, ancak mevcut örneklemde doğrulanmadığını gösterir.
- Sonraki iş: aynı eşikleri değiştirmeden daha geniş tarih/sembol evreninde snapshot-anchored L2 replay; pump event ve eşleştirilmiş control pencerelerini aynı yöntemle ölçmek. Eşik tuning veya canlı sinyal kuralı kabulü yok.


### 10.214.50 — PUMP32 strict L2 wall replay geniş örneklem başlatıldı (2026-12-09)
- Manifest `research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json` tekrar okundu: **16 event + 80 control** (96 anchor). Önceki sohbet özetindeki 8+40 sayısı hatalıydı; gerçek manifest bu kayıtta esas alınıyor.
- Veri, yeni ham indirme yapmadan mevcut tam örneklem artifact'inden kullanılacak: kaynak workflow run `47934618156`, artifact `16115436998` (~1.04 GB, 7 günlük saklama).
- Strict replay script: `research/pump_l2_pump32_strict_replay.py`; workflow: `.github/workflows/pump-l2-pump32-strict-replay.yml`; branch aynı `research/pump14-microstructure-sample`.
- Sabit eşikler korunuyor: ask wall +0.15–0.80%, notional ≥$10k ve ≥4× top-20 ask median, ≥70% pull (quantity ≤30%) en geç 180s, sonra ayrı parent update'te mid wall seviyesini geçer. Same-update pull/cross sinyali sayılmaz.
- Workflow run `48258008741` başladı; son kontrol anında artifact indirme adımındaydı. **Replay sonucu henüz yok; sinyal sayısı/başarı oranı yazılmayacak.**
- Sonuçlar geldiğinde event capture, control false alarm, window-level precision ve signal-level +20% before -10% 60m outcome ayrı raporlanacak. Ham artifact Git'e eklenmeyecek.


### 10.214.51 — Strict replay performans düzeltmesi (2026-12-09)
- İlk geniş replay run `48258008741` artifact'i başarıyla indirdi ve replay adımına geçti. İlk sürüm her update mesajında tüm ask seviyelerini taradığı için gereksiz yüksek hesaplama maliyeti oluşturuyordu.
- Eşik veya sinyal tanımı değiştirilmeden aday duvar taraması yalnızca mid'in +0.15%–+0.80% bandındaki ask fiyat seviyelerine daraltıldı; fiyat seviyesi indeksi `bisect` ile tutuluyor ve 50 dosyada bir ilerleme yazdırılıyor.
- Optimize edilmiş aynı test ikinci workflow run olarak başlatıldı: `48258239019`. İlk run `48258008741` de iptal edilemediği için halen paralel olabilir.
- Bu kayıt anında iki run da sonuç artifact'ini yayımlamamıştı; sinyal metrikleri henüz yok. Ham veri ve MEAFLOW değişmedi.


### 10.214.52 — PUMP32 geniş replay raporu: veri kapsamı nedeniyle geçersiz (2026-12-09)
- Optimize edilmiş workflow run `48258239019` (success), artifact `16261483107`; ilk run `48258008741` (success), artifact `16261562328`. İkisi de aynı script sürümünü/aynı per-file snapshot varsayımını çalıştırdı; run success yalnızca kodun tamamlandığını gösterir.
- Rapor artifact'i yeniden açılıp doğrulandı: manifest 16 event + 80 control; downloader'ın eligible subset'i 8 event + 40 control; 1,353 saatlik dosya; per-file replay status: 18 OK, 1,334 NO_SNAPSHOT, 1 PU_BREAK.
- 18 OK dosyanın tamamı EPTUSDT 2025-06-29 19:00–2025-06-30 12:00 UTC aralığındadır. Bu aralıkta 18 saatlik dosya ve 293,591 update mesajı replay edildi; dosya başına snapshot ile resetlemek, snapshot'sız ama update taşıyan saatleri hatalı şekilde dışarıda bıraktı. (Dosya mesaj toplamı: 16551+15413+15104+17063+15802+15482+14337+20734+16846+18513+13551+17661+17957+20774+19318+17533+9947+11005.)
- Raporun 0 event capture / 0 control alarm değerleri ve null precision / TP20 oranı performans sonucu olarak **GEÇERSİZ**: 1,353 dosyanın 1,335'i per-file snapshot şartı yüzünden replay edilmedi. Sinyal 0; precision ve signal-level TP20 rate tanımsız (0/0). Bu sonuç hipotez ret/başarı kanıtı değildir.
- Kök neden: `hour_replay()` her dosyada snapshot zorunlu kılıyor ve book'u her saat başında sıfırlıyor. Veri akışında snapshot olmayan saatlerde update mesajları bulunabiliyor; bunlar önceki doğrulanmış book state ve kesintisiz `pu/u` zinciri üzerinden taşınmalı. `NO_SNAPSHOT` boş order book olarak yorumlanmamalı.
- Sonraki düzeltme: symbol-level chronological replay; snapshot anchor'dan book'u başlat; ardışık saatlerde update state'ini taşı; parent update ID/pu zincirini saatler arası doğrula; gerçek gap/PU_BREAK olursa aralığı invalid işaretle ve sonraki geçerli snapshot'ta re-anchor et. Eşikler ve same-parent exclusion değişmeyecek. Yeni perform sonucu henüz yok.


### 10.214.53 — L2 replay saatler arasında book state taşıyacak şekilde yeniden yazıldı (2026-12-09)
- Eski per-hour snapshot şartı kaldırıldı. Yeni replay sembol bazında kronolojik saatlik dosyaları işler; ilk snapshot ile order book'u kurar, sonraki snapshot'sız saatlerde state'i korur ve parent update seviyesinde `pu == previous u` kontrolünü saat sınırları dahil sürdürür.
- Zincir koparsa mevcut segment geçersiz kılınır; sonraki snapshot'ta yeniden anchor açılır ve yeni segment başlatılır. Her segmentte aktif duvar adayları ve önceki mid sıfırlanır; segmentler arasında outcome fiyat yolu birleştirilmez.
- Tüm price-level satırları korunur; bid/ask best-price heap'leri ve sıralı ask-price dizisi kullanılır. Strict koşul korunur: duvar pull'u ve mid kırılımı ayrı parent update mesajlarında olmalı; ayrıca önceki mid < wall price <= yeni mid şartı geçerli.
- Kod commit'leri: `e4953a8` (ilk continuous replay), `25b5321` / `56a3265` / `55cf3d5` (indeks ve previous-mid düzeltmeleri). Son commit `55cf3d5` için workflow run `48278817409` başlatıldı; eski ara commit'lerdeki iki run da paralel olarak tamamlanabilir, ancak nihai değerlendirme yalnızca son kod commit'ini kullanan run üzerinden yapılacak.
- Bu kayıt anında yeni replay sonucu yok. Veri kapsamı/segment kapsaması raporu görülmeden event capture, control false alarm veya TP20 oranı hesaplanmış kabul edilmeyecek. Eşikler değiştirilmedi; ham veri Git'e eklenmedi.


### 10.214.54 — Replay metriklerine tam pencere kapsaması şartı eklendi (2026-12-09)
- Sembol bazlı replay raporu artık her event/control penceresini yalnızca tek ve kesintisiz L2 segmenti pencerenin başlangıcından sonuna kadar kapsıyorsa geçerli sayıyor. Kapsanmayan pencereler `PARTIAL_OR_GAP` olarak işaretleniyor ve event capture/control false alarm paydalarına dahil edilmiyor.
- +20% / -10% 60 dakika outcome ölçümü için sinyalden sonra tam 60 dakika aynı doğrulanmış segmentte veri bulunması zorunlu. Ufuk tamamlanmıyorsa `INCOMPLETE_60M` olarak raporlanıyor ve TP20 oranının paydasına dahil edilmiyor.
- Böylece kısmi L2 veri aralıkları ne sıfır sinyal gibi ne de başarısız fiyat yolu gibi sayılacak. Rapor hem toplam pencere hem tam kapsanan pencere sayılarını ve outcome sample n'ini gösterecek.
- Kod commit'i `078495247d3839f69427ff6704243eabd0719b7a`; workflow run `48279139505` (run 8) başlatıldı. Sonuç bekleniyor. Eşikler aynı; bu yalnızca kapsama/ölçüm doğruluğu düzeltmesidir.


### 10.214.55 — Run 8: replay kodu tamamlandı, veri pencereleri kapsanmadığı için performans testi geçersiz (2026-12-09)
- Nihai kod commit'i `078495247d3839f69427ff6704243eabd0719b7a`; workflow run `48279139505` başarıyla tamamlandı; rapor artifact `16275566716`.
- Kaynak: run `47934618156`, artifact `16115436998` (~1.04 GB). Manifest 16 event + 80 control; veri sağlayıcısının 2025-06-28 kaynak başlangıcı ve 6h lead + 48h lookback şartıyla 8 event + 40 control (8 sembol, 48 anchor) uygun bulundu. Toplam 1,353 saatlik dosya indirildi; 1,353/1,353 dosya okunabildi. Dosya okunabilirliği, L2 book başlangıcı ve pencere kapsaması anlamına gelmez.
- Kritik veri bulgusu: ACXUSDT, AI16ZUSDT, ARIAUSDT, CUDISUSDT, FXSUSDT, OPENUSDT ve VELVETUSDT dosyalarında 0 snapshot mesajı görüldü; bu 7 sembolde sırasıyla 236, 200, 174, 228, 164, 100 ve 102 dosya olmasına rağmen doğrulanmış order book başlatılamadı ve update'ler replay edilemedi. EPTUSDT'de 149 dosyada 209 snapshot ve 311,233 update mesajı replay edildi; 3 PU zincir kopması, 4 ayrı snapshot-anchored segment oluştu.
- Tam pencere kontrolü: 8/8 event penceresi ve 40/40 control penceresi `PARTIAL_OR_GAP`; tam kapsanan event=0/8, control=0/40. Sinyal=0; TP20/SL10 outcome sample n=0. Event capture, control false-alarm, window precision ve TP20-first oranı **tanımsız (0/0)**; bu bir strateji başarısızlık/başarı sonucu değildir.
- Run 8 raporunda tüm 1,353 dosyanın `OK` görünmesi yalnızca parquet okunabildiğini gösterir. Asıl kök sorun veri kapsamıdır: 7 sembolde başlangıç snapshot'ı yok; EPTUSDT'nin doğrulanmış segmentleri de event/control pencerelerinin 48 saatlik tam aralığını karşılamıyor. Snapshot olmayan update akışından book state uydurulmayacak.
- Karar: dondurulmuş L2 eşikleri değiştirilmedi; aynı veriyi tekrar replay etmek veya 0 sinyali performans sonucu gibi sunmak yapılmayacak. Bir sonraki adım, CryptoHFTData sağlayıcısında sembol/tarih bazında gerçek snapshot dosyalarının varlığını ve snapshot mesajlarının event_type/şema değerlerini hedefli doğrulamak; snapshot bulunmayan sembolleri yalnızca yeni geçerli başlangıç snapshot'ı sağlanırsa yeniden indirmek. Önceki 1.04 GB artifact tekrar indirilmeden bu veri sorunu çözülmeyecek.


### 10.214.56 — Update-only L2 dosyaları için boş kitaptan replay + warm-up düzeltmesi (2026-12-09)
- Run 8'in 7/8 sembolde snapshot bulamaması, dosyaların bozuk olduğu anlamına gelmiyor. CryptoHFTData'nın kendi replay açıklamasına göre eski Binance Futures saatlik dosyalarının birçoğu yalnızca update içerir; update satırı ilgili fiyat seviyesinin **yeni toplam miktarını** taşır. Boş book'tan update replay yapılabilir; ancak değişmemiş/henüz dokunulmamış derin seviyeler eksik kalır. Sağlayıcı, aktif bandın çoğu likit sembolde saniyeler içinde, daha sakin sembollerde birkaç dakika içinde yakınsadığını; tam derinliğin garanti olmadığını açıkça belirtiyor.
- Kaynak doküman: https://www.cryptohftdata.com/blog/missing-orderbook-snapshots (2026-09-11); ayrıca https://www.cryptohftdata.com/docs/rest-orderbook. Sağlayıcı dosya sırasının replay sırası olduğunu, update satırlarının yeniden timestamp'e göre sıralanmaması gerektiğini ve snapshot yarımlarının `event_time + last_update_id` ile gruplanmasını belirtiyor.
- Replay kodu bu nedenle düzeltildi: snapshot yoksa ilk update'te boş bid/ask book başlatılıyor; güncellenen fiyat seviyeleri exact replace/delete mantığıyla işleniyor; 10 dakikalık muhafazakâr warm-up boyunca duvar sinyali üretilmiyor. Sonraki mesajlarda `pu == previous u` zorunluluğu sürüyor. PU gap olursa segment kapatılıyor; sonraki update'te yeni boş-book segmenti açılıyor ve yeniden 10 dakika warm-up uygulanıyor. Gerçek snapshot görülürse book snapshot ile resetleniyor. Parquet satır sırası korunuyor; update mesajları timestamp'e göre yeniden sıralanmıyor ve aynı içerikli satırlar deduplikasyonla silinmiyor.
- Bu yaklaşım yalnızca güncellenmiş seviyeleri kesin bilir; henüz değişmemiş duvarların eksik olma riski vardır. Bu nedenle sonuç, snapshot tabanlı tam derinlik kanıtı gibi yorumlanmayacak; 10 dakikalık warm-up sonrası +0.15%–+0.80% bandında gözlemlenebilen seviyeler üzerinde bir **update-only L2 replay** olarak raporlanacak. 10 dakika araştırma için koruyucu operasyonel warm-up'tır; sağlayıcının her sembolde +0.80% bandı için kesin yakınsama garantisi değildir.
- Kod commit'i `4e347b0d0ca6fa5dd646ac5bf24f9c13fcf47c17`; aynı kaynak artifact `16115436998` ile yeni workflow run `48289547697` (run 9) otomatik başladı. Veri yeniden indirme/ham dosya commit'i yok; eşikler ve same-parent pull/cross dışlama kuralı değişmedi.
- Run 9 tamamlanınca önce segment/window coverage; ardından event capture, control false alarm, precision ve TP20/SL10 sonuçları raporlanacak. Warm-up ve eksik derinlik sınırlaması açıkça belirtilecek; 0/0 metrikler tanımsız kalacak.


### 10.214.57 — Run 9: update-only replay produced signals, but validation remains insufficient and results are negative on covered controls (2026-12-09)
- Workflow run `48289547697` (run 9) completed successfully; report artifact `16304025848`; code commit `4e347b0d0ca6fa5dd646ac5bf24f9c13fcf47c17`. Source artifact reused: run `47934618156`, artifact `16115436998`; no second raw-data download.
- Dataset: 8 eligible events + 40 controls; 1,353/1,353 hourly files parsed. Update-only replay now produced 480 strict signals across 7 symbols (ACX 202, AI16Z 105, ARIA 65, FXS 61, VELVET 23, CUDIS 18, OPEN 6; EPT 0). Strict wall pull/cross conditions were applied in this implementation, but update-only book incompleteness and chain diagnostics limit validity.
- Window coverage: full coverage only 0/8 event windows and 8/40 control windows. Event capture is undefined because no event window is covered. Of the 8 covered controls, 8 had ≥1 signal: observed control false-alarm = 8/8 = 100% on this small, overlapping covered-control subset. Reported window precision = 0/8 = 0% for covered windows (no event window covered, 8 control windows signaled). This is a negative/poor observed result, not a valid generalizable precision estimate.
- Signal outcome horizon: 478/480 signals (99.6%) lacked a complete same-segment 60-minute path; only 2 outcomes were evaluable. TP20_FIRST=0, SL10_FIRST=0, NEITHER_60M=2, INCOMPLETE_60M=478; TP20-first=0/2=0% on the tiny evaluable sample. The two complete signals had MFE/MAE +0.213%/-0.709% (ACX) and +0.705%/-0.347% (FXS), neither approaching +20% or -10% in 60 minutes.
- Major replay integrity diagnostic: update-chain breaks are excessive in several symbols, especially AI16ZUSDT (433,011 PU breaks / 6,740,155 update rows replayed, 433,012 segments), while other symbols also show segment fragmentation. This makes 60-minute outcome coverage collapse and suggests update grouping/order or provider stream semantics need targeted validation before accepting any signal/outcome. 10-minute warm-up did not solve continuity. Update-only L2 also lacks untouched depth; results are not snapshot-complete.
- Decision: do not accept PUMP32 L2 ask-wall as a validated positive rule. Run 9 shows high raw signal volume and 100% alarms in covered control windows, while event windows are not covered and outcome sample is only 2; performance remains **inconclusive/poor**, not a success. Do not tune thresholds on this invalidly covered sample. Next technical task is audit provider parquet row ordering, parent-update grouping, and `pu` chain semantics on a small hand-inspected sequence (including AI16Z) and verify timestamps/IDs before another full replay. Keep thresholds frozen; no further 1GB download until the chain logic is validated.


### 10.214.58 — Run 9 PU-break audit: replay ordering correction (2026-12-09)
- Run 9 (10.214.57) showed 433,011 PU breaks in AI16Z and 478/480 incomplete 60-minute outcomes. The frozen thresholds were not tuned; the update sequence was audited before any signal optimization.
- Existing provider schema/order probe for AI16ZUSDT 2025-06-30 07:00 UTC reports parent-message sequence ordered by exchange `event_time, transaction_time, received_time, U, u`: adjacent PU mismatches **0**, non-increasing final-ID steps **0**. The same diagnostic checked 12 cross-hour boundaries across four symbols and passed **12/12**. This conflicts with Run 9's replay using parquet row order and strongly indicates replay-order-induced fragmentation.
- Corrective implementation: group all rows into parent updates, then order parent messages deterministically by exchange event time, transaction time, received time, snapshot-before-update on exact timestamp ties, and update IDs. Preserve every price-level row and frozen PUMP32 thresholds; do not sort individual price-level rows or modify event/control definitions. This is a data/replay integrity correction, not a signal threshold change.
- Next: run the same source artifact and manifest with corrected ordering; report PU breaks/segment coverage first, then event capture, control false alarms, and 60m TP20-first/SL10-first outcomes. Do not accept the signal rule until the outcome sample and control comparison are adequate.


### 10.214.59 — Run 10 ordering fix verified; null timestamp guard added (2026-12-10)
- Run 10 (workflow `48357466780`) downloaded the same 1.04 GB source artifact and began replay. Exchange-time ordering reduced observed PU breaks sharply before a later schema edge case stopped the run: ACX 15 breaks / 3,083,457 update messages; AI16Z 13 / 7,173,153; ARIA 11 / 2,498,145; CUDIS 6 / 2,399,722. These residual counts are approximately one break per hourly file transition, not the prior hundreds of thousands of artificial breaks. No complete report was generated; this run is a technical validation only and has no signal performance metrics.
- Failure cause: some parent groups contain null (`NaN`) `transaction_time` or `received_time`; unconditional `int()` conversion raised `ValueError` at CUDIS. Corrected by falling back to `event_time` when transaction time is null, and to the selected transaction/event time when receive time is null. Same ordering, thresholds, parent grouping, and signal definition retained.
- Next: rerun the same source artifact with null-safe timestamp fallback. The raw source artifact is reused; no fresh raw-data download or new branch.


### 10.214.60 — Run 11: null-safe exchange-time replay tamamlandı; ask-wall kuralı olumlu doğrulanmadı (2026-12-10)
- Workflow run `48497776079` (Run 11) başarıyla tamamlandı; [run](https://github.com/MeaAi/mea/actions/runs/48497776079); rapor artifact `16410745390`. Kod commit'i `1c289ba4c33512e40f7b9f85f5d778a73e2e5b91`. Run 10'daki null timestamp hatası giderildi; aynı 1.04 GB kaynak artifact `16115436998` tekrar kullanıldı, yeni ham veri indirilmedi. 1,353/1,353 saatlik parquet dosyası okundu.
- Replay özeti (update mesajı / PU kopması / anchor segmenti / ham sinyal): ACXUSDT 3,083,457 / 15 / 16 / 202; AI16ZUSDT 7,173,153 / 13 / 14 / 107; ARIAUSDT 2,498,145 / 11 / 12 / 65; CUDISUSDT 2,399,722 / 6 / 7 / 18; EPTUSDT 2,964,517 / 15 / 225 / 53 (209 snapshot mesajı); FXSUSDT 4,749,845 / 8 / 9 / 61; OPENUSDT 1,320,845 / 1 / 2 / 6; VELVETUSDT 1,536,565 / 8 / 9 / 23. Toplam 535 ham sinyal.
- Pencere sonuçları: 8 uygun event ve 40 kontrol penceresi vardı. Tam kapsanan event penceresi 0/8; tam kapsanan kontrol penceresi 8/40. Kapsanan 8 kontrolün 8'inde sinyal görüldü; gözlenen kontrol yanlış alarm oranı 8/8 = %100 (yalnızca kapsanmış küçük alt küme). Event capture tanımsız; pencere precision raporlaması 0/8 = %0. Tam kapsama olmayan pencereler başarı/başarısızlık gibi sayılmadı.
- 60 dakika outcome: TP20_FIRST=0, SL10_FIRST=0, NEITHER_60M=3, INCOMPLETE_60M=532; toplam 535 sinyalin yalnızca 3'ü tam 60 dakika değerlendirilebildi. TP20-first 0/3 = %0; örneklem çok küçük. Event/control pencere kapsaması ve outcome kapsaması hâlâ yetersiz.
- Karar: Run 11 teknik olarak başarılı replay; ancak PUMP32 ask-wall sinyali **başarılı/validasyon almış bir kural değildir**. Exchange-time deterministik sıralama AI16Z'deki Run 9'un 433,011 yapay PU kopmasını 13'e indirdi; fakat gerçek veri segmentleri yine kısa/parçalı ve 532 sinyalin outcome'u eksik. Ayrıca kapsanan kontrollerde %100 alarm var, event pencerelerinin hiçbiri tam kapsanmıyor. Eşikler (ask wall +0.15%–+0.80%, >=$10k ve top-20 median ask notional'ın >=4x'i, <=180s içinde >=%70 pull, ardından ayrı parent update mesajında strict cross) değiştirilmedi.
- Sonraki adım: eşik optimizasyonu yapma. Önce veri/segment sürekliliği ve 60 dakikalık same-segment fiyat yolu kapsamasını düzeltmek gerekir; özellikle snapshot/başlangıç book kapsamı ve saatlik dosya sınırlarında parent-update/PU zinciri doğrulanmalı. Yeni tam replay, yalnızca bu kapsama sorunu için somut teknik düzeltme veya yeni geçerli veri kapsamı bulunduğunda yapılmalı. Bu deney PUMP master log'a işlendi.


### 10.214.61 — Run 11 sonrası segment süresi ve 60m outcome kapsama teşhisi (2026-12-10)
- Run 11'de 535 sinyalin 532'si INCOMPLETE_60M olduğundan eşik optimizasyonu yapılmadan önce kök neden ölçülüyor. Script'e sembol bazında L2 segment süreleri (min/median/P90/max, >=30m ve >=60m segment sayıları) ile sinyal sonrası 60 dakika boyunca herhangi bir segmentte mid gözlemi bulunması ve aynı segmentte kesintisiz bulunması sayımlarını ayrı veren teşhis eklendi.
- Farklı segmentlerden birleştirilen fiyat yolu yalnızca kapsama teşhisidir; PU kopukluğu veya eksik order-book aralığı nedeniyle **valid outcome** olarak kullanılmayacak. Asıl TP20/SL10 sınıflaması aynı segment şartını koruyor. Böylece kapsama açığının segment süresinden mi, sinyal zamanlarının segment sonuna yakınlığından mı kaynaklandığı ölçülecek.
- Kod commit'i `4ba0423541a7408c4d75d5d392f6fb2e410c47a1`; aynı kaynak artifact `16115436998` kullanılacak, yeni ham veri indirme yok. Otomatik workflow sonucu bekleniyor.


### 10.214.62 — Run 12 iptal: altı saatlik job sınırı ve parçalı replay düzeni (2026-12-11)
- Workflow run `48576986289` (Run 12) `cancelled` sonuçlandı. Job'ın 360 dakikalık zaman sınırı doldu; hata veri/şema istisnası değil. Kaynak artifact `16115436998` (1,043,586,494 byte) başarıyla indirildi ve checksum doğrulandı; yeniden ham veri üretimi/indirme yapılmadı.
- İptal anına kadar ACXUSDT (236 dosya; 3,083,457 update; 15 PU kopması; 16 segment; 202 sinyal), AI16ZUSDT (200; 7,173,153; 13; 14; 107), ARIAUSDT (174; 2,498,145; 11; 12; 65) ve CUDISUSDT (228; 2,399,722; 6; 7; 18) tamamlandı. EPT/FXS/OPEN/VELVET başlamadan job sonlandı. Run 12'de rapor dosyası final aşamada yazıldığı için kısmi segment teşhis raporu oluşmadı; artifact yükleme adımı dosya bulamadı.
- Kök neden: tek job içinde sekiz sembolün ardışık işlenmesi. Önceki Run 11'de de tam replay uzun sürmüştü. Bu yüzden aynı işi baştan tek job olarak tekrarlamak verimsiz ve 6 saat sınırına takılma riski yüksek.
- Düzeltme: script'e `PUMP_SYMBOLS` ile sembol filtresi ve `PUMP_REPORT_PATH` ile ayrı çıktı dosyası eklendi. Workflow dört bağımsız iki-sembollü matrix job'a bölünüyor: ACX/AI16Z, ARIA/CUDIS, EPT/FXS, OPEN/VELVET. `fail-fast: false` ve job başına 360 dakika korunuyor; her job kendi JSON raporunu ayrı artifact olarak yükleyecek. Böylece her parça bağımsız tamamlanıp saklanabilecek.
- Bilimsel sınırlar değişmedi: PUMP32 ask-wall eşikleri sabit; aynı segmentte tam 60m olmadan TP20/SL10 sonucu sınıflanmayacak. Segmentler arası mid birleştirme yalnızca kapsama teşhisi. Ham veri artifact'i aynı; yeni branch yok.
- Sonraki adım: parçalı replay'i çalıştır, dört artifact'i doğrula, sembol raporlarını birleştirerek segment süreleri ve outcome kapsama teşhisini hesapla; ardından bu sonucu PUMP master log'a ekle. Henüz pozitif sinyal başarısı iddia edilmiyor.



### 10.214.63 — Run 14 rapor hatası düzeltmesi ve araştırma dalı doğrulaması (2026-12-11)
- Run 14'ün dört grubunda ortak olan rapor aşaması tuple-unpack hatası doğrulandı. Segment aralığı üç değer `[start_ms, end_ms, mid_count]` içerdiğinden coverage döngüsü üçüncü elemanı da karşılayacak şekilde düzeltildi: `for seg,(lo,hi,_) ...`. Sinyal/coverage/outcome kuralları ve eşikler değişmedi.
- Düzeltme script'i `research/pump14-microstructure-sample` araştırma dalına da uygulandı; script content SHA `6fbd2bb6aaab44f1941cfe0209b5f1f88dfbde3e`. Ana stratejiye dokunulmadı.
- Workflow yalnızca bu araştırma dalındaki ilgili dosya push'larında otomatik çalışır; düzeltme sonrası run henüz doğrulanmadı. Aynı frozen kaynak artifact `16115436998` kullanılacak; yeni ham veri indirme yok.
- Run 14'ün sekiz sembolde ürettiği toplam 535 ham sinyal başarı sayılmaz. Yeni run tamamlanınca dört JSON artifact, tam pencere kapsaması ve same-segment 60m outcome birlikte değerlendirilecek.


### 10.214.64 — Düzeltme sonrası workflow tetikleme kontrolü (2026-12-11)
- Araştırma dalında workflow dosyasına yalnızca açıklama satırı eklenerek ilgili path-filter'ı karşılayan yeni push commit'i oluşturuldu: `87a8e6268d3abb5cadd3d54653fd04400ecdce8b`. Dal HEAD bu commit olarak doğrulandı; workflow GitHub API'de `active`.
- Bu commit için `push` event'li workflow run sorgusu boş döndü. Dolayısıyla yeni replay'in başladığına dair kanıt yok; Run 14'ün eski hatalı commit'ini rerun etmek doğru değil.
- Mevcut GitHub bağlantısında workflow dispatch veya Actions write/dispatch aracı bulunmuyor; görünen `fetch` aracı GET-only. Bu nedenle bu oturumdan `workflow_dispatch` çağrısı yapılamadı. Workflow YAML'de `workflow_dispatch` zaten etkin.
- Bilimsel durum değişmedi: 535 ham sinyal performans sonucu değildir; dört JSON raporu henüz yok; event/control tam kapsaması ve same-segment 60m TP20/SL10 outcome henüz hesaplanmadı. Kaynak artifact `16115436998` korunuyor, yeni ham veri indirilmedi ve eşikler değiştirilmedi.
- Sonraki zorunlu adım: GitHub Actions sayfasında **PUMP32 strict L2 ask-wall replay** workflow'unu `Run workflow` ile `research/pump14-microstructure-sample` dalında manuel başlatmak. Sonra bu yeni run'ın dört job/artifact'ini doğrula; başarılı değilse logları incele. Bu işlem yapılmadan performans sonucu veya başarı iddiası yok.


### 10.214.65 — Run 18 başlatıldı: tuple düzeltmesi sonrası dört parçalı L2 replay (2026-12-11)
- Düzeltme sonrası script dosyasına yalnızca doğrulama tetikleyici yorum satırı eklendi; çalışma mantığı değişmedi. Push commit: `b372c90a70b92be67a48c8e69628e2bf0709e8ca`.
- GitHub Actions Run 18 oluşturuldu: https://github.com/MeaAi/mea/actions/runs/48871010620 . Workflow dört matrix job'a ayrıldı; ilk durum sorgusunda ACX/AI16Z, ARIA/CUDIS ve EPT/FXS `in_progress`, OPEN/VELVET `queued`.
- Bu, Run 14'teki üç alanlı segment aralığı unpack düzeltmesinin gerçek workflow doğrulamasıdır. Kaynak artifact `16115436998` ve sabit sinyal eşikleri kullanılmaya devam ediyor; ham veri yeniden indirme talebi yok.
- Run 18 henüz tamamlanmadı; bu aşamada sinyal başarı/precision/TP20/SL10 sonucu raporlanamaz. Dört job tamamlanıp JSON artifact'leri doğrulanınca tam pencere kapsaması, segment süreleri ve same-segment 60m outcome hesaplanacak.


### 10.214.66 — Run 18 ikinci tuple hatası ve üç alanlı mid kaydı düzeltmesi (2026-12-12)
- Run 18 (48871010620) dört job'u tamamladı: ARIA/CUDIS ve OPEN/VELVET rapor üretti; ACX/AI16Z ve EPT/FXS rapor aşamasında hata verdi. Hatanın kökü all_mids kayıtlarının (timestamp, mid, segment) biçiminde üç alanlı olması; TP20/SL10 ve MFE/MAE hesaplarının iki alanlı (t,p) unpack etmesiydi (line 217).
- İki başarılı job'un JSON raporları da henüz performans sonucu olarak kabul edilmiyor: 112 sinyalin tamamı INCOMPLETE_60M sınıfında kaldı ve same-segment 60m outcome örneklemi 0 çıktı. Bunun nedeni aynı üç-alanlı kaydın TP/SL taramasında yanlış okunmasıdır; bu raporlar geçerli TP/SL testi değildir. Ayrıca bu iki grup raporunda event pencerelerinin hiçbiri FULL coverage değildi; kontrol penceresi kapsaması da kısmi kaldı. Bu veri-kapsama konusu sonraki raporlar birleştirilince ayrıca incelenecek.
- Script düzeltildi: TP/SL zamanları x[0], fiyat karşılaştırmaları ve MFE/MAE x[1] üzerinden yapılıyor; segment kimliği x[2] filtresi korunuyor. Böylece aynı-segment 60m kuralı ve eşikler değiştirilmedi. Script commit: f5ddc88a1e509397174c1d59c6fccca1e5222831; blob SHA fbf806908902ca9942183aa6b7bc9eb4bc37f0e6.
- Yeni otomatik doğrulama Run 48955393199 (https://github.com/MeaAi/mea/actions/runs/48955393199) oluşturuldu; dört matrix job başlatıldı. Kaynak frozen artifact 16115436998 aynı, yeniden ham veri indirme yok. Henüz başarı/precision/TP20/SL10 iddiası yok; dört yeni rapor tamamlanıp veri kapsaması denetlenmeden sinyal eşiği değiştirilmeyecek.


### 10.214.67 — Run 19 tam replay sonuçları: veri kapsaması yetersiz, performans kararı verilemez (2026-12-12)
- Run `48955393199` dört matrix job'un tamamında `success` ile bitti; dört JSON artifact alındı ve incelendi. Kaynak frozen L2 artifact `16115436998`; sekiz sembolde toplam 25,726,249 update mesajı işlendi. Sembol bazında ham sinyal: ACX 202, AI16Z 107, ARIA 65, CUDIS 18, EPT 53, FXS 61, OPEN 6, VELVET 23; toplam 535. Bunlar yalnızca ham tetik sayılarıdır.
- 60m aynı-segment outcome: `TP20_FIRST=0`, `SL10_FIRST=0`, `NEITHER_60M=3`, `INCOMPLETE_60M=532`; değerlendirilebilir örneklem yalnızca 3/535 (%0.56). Üç değerlendirilebilir sinyalde TP20 yok; bu örneklem başarı oranı kararı vermeye yetmez.
- Olay/kontrol pencere kapsaması: sekiz event penceresinin 0'ı FULL; 40 kontrol penceresinin yalnızca 8'i FULL. Bu sekiz kontrol penceresinin sekizinde de en az bir sinyal var; ancak event tarafı hiç kapsanmadığından event capture, false-alarm oranı ve precision karşılaştırması bilimsel olarak geçerli değildir. Raporun `event_capture=null` olması doğru; bunu 0% başarı diye yorumlamıyoruz.
- Dosya bütünlüğü: toplam 1,353/1,353 saatlik dosya OK, missing/invalid dosya 0. Buna rağmen L2 update zincirindeki PU kopmaları/segment parçalanması tam pencere ve 60m kapsamasını bozuyor. EPT özellikle sorunlu: 202 segment, median segment süresi yaklaşık 5 dakika; yalnızca 8 segment 60 dakikayı aşıyor. ACX/AI16Z/ARIA/CUDIS/FXS/VELVET'te de segment kopmaları var; OPEN daha uzun segmentlere sahip olmasına rağmen event penceresi kapsamı sağlanmadı.
- Sonuç: PUMP32 ask-wall kuralı ne başarılı ne başarısız olarak sınıflandırılabilir; bu run veri-kapsama doğrulamasında başarısızdır. Eşikler değiştirilmedi, ana sürüme dokunulmadı, yeni ham veri indirilmedi. Bir sonraki adım, aynı artifact içindeki event ve kontrol zaman aralıklarının gerçek L2 dosya/snapshot/PU zinciriyle neden kapsanmadığını incelemek; özellikle event pencerelerinin dosya listesine girip girmediğini, zaman aralığı sınırlarını ve segment reset nedenlerini teşhis etmek. Kapsama sorunu çözülmeden yeni performans/threshold optimizasyonu yapılmayacak.
- Run: https://github.com/MeaAi/mea/actions/runs/48955393199 .


### 10.214.68 — Run 19 pencere metriği düzeltmesi: saatlik dosya kapsaması ile yeniden sayım (2026-12-12)
- 10.214.67'deki `event_windows_covered=0` ve `control_windows_covered=8` değerleri performans kapsaması olarak yorumlanmamalı: replay rapor kodu 47 saatlik tüm pencerenin tek bir PU-segment içinde bulunmasını şart koşuyordu. PU kopması sonrası yeni segmentteki geçerli sinyalleri pencere sayımından dışarı atıyordu. Bu, event/control pencereleri için yanlış kapsama ölçütüdür; aynı-segment kuralı yalnızca sinyal sonrası 60m TP/SL outcome için korunmalıdır.
- Dört JSON artifact'in saatlik dosya adları tekrar denetlendi: 8/8 event penceresi ve 40/40 kontrol penceresinin tamamında beklenen 47/47 saatlik dosya mevcut ve dosya okuma durumu OK. Dolayısıyla event/control sinyalleri, zaman penceresi içinde tüm geçerli segmentlerden sayıldı; 60m outcome yine aynı segmentle sınırlı kaldı.
- Düzeltilmiş pencere sonuçları: event `7/8` sinyal yakalandı (%87.5); kontrol `33/40` pencerede sinyal var (%82.5 alarm oranı); pencere düzeyinde precision `7/(7+33)=%17.5`. Event pencerelerinde 65 sinyal satırı; kontrol pencerelerinin birleşiminde 454 farklı sinyal satırı; 16 sinyal herhangi bir event/control penceresi dışında. Kontrol pencereleri bazı sembollerde zaman olarak çakışabildiğinden 33/40 pencere oranı esas ölçüdür; sinyal sayıları tek başına bağımsız örneklem değildir.
- 65 event-window sinyalinin tamamı `INCOMPLETE_60M`. Tüm 535 sinyalde outcome `TP20_FIRST=0`, `SL10_FIRST=0`, `NEITHER_60M=3`, `INCOMPLETE_60M=532`; yalnızca 3/535 (%0.56) sinyal 60m aynı-segment sonucu için değerlendirilebilir. Bu üçü de TP20'ye ulaşmadı. Dolayısıyla yüksek event-window capture tek başına yeterli değil; kontrol alarm oranı da çok yüksek ve TP20 başarısı kanıtlanmış değil.
- Değerlendirme: mevcut ask-wall kuralı bu örneklemde event ve control pencerelerini ayırt edemiyor (87.5% vs 82.5%); pencere precision %17.5. Kural başarılı aday olarak kabul edilmedi. Eşik optimizasyonu henüz yapılmadı. Sonraki adım: event/control metrik hesaplama kodunu saatlik dosya kapsaması + segmentler arası sinyal toplama mantığına geçirmek; ardından sinyal sonrası 60m aynı-segment kapsamasını ayrı iyileştirmek. Ham L2 verisi yeniden indirilmedi.


### 10.214.69 — Binance canlı PUMP32 ileriye dönük doğrulama sistemi eklendi (2026-12-12)
- Kullanıcının talebiyle aynı PUMP araştırma dalına read-only Binance USD-M Futures canlı doğrulama sistemi eklendi; yeni dal açılmadı, MEAFLOW/main stratejiye dokunulmadı.
- Kod: `research/pump_binance_forward_validator.py`; workflow: `.github/workflows/pump-binance-forward-validation.yml`. Commit'ler: validator `cd0c5f0ed73cf9aafa4d1932119c0f56ce0037cb`, workflow `bbf878a375145b0a5033c67be361288d6800da99`.
- Binance public REST verisi kullanılır; API key ve emir gönderimi yoktur. Evren, USDT perpetual kontratlar içinden 24h quote-volume'a göre en yüksek hacimli ilk 20 semboldür. Her 60 saniyede son 1080 tamamlanmış 1m mum üzerinden mevcut PUMP32 kapısı uygulanır: 12h getiri >=1.15%, 3h getiri < 12h getirinin yarısı, 18h dipten toparlanma >=3%.
- Sinyal fiyatı, zaman damgası, özellikleri ve hedef/stop seviyeleri JSONL'e sabitlenir. Sonraki Binance 1m mumlarıyla 48 saat boyunca +20% hedef / -10% ters hareket ilk-temas sırası izlenir: TP20_FIRST, SL10_FIRST, BOTH_SAME_CANDLE veya EXPIRED_NEITHER. Aynı mumda iki bariyer temas ederse sıralama bilinmediği için belirsiz kaydedilir. +20% yalnızca geçmiş olay eşiğidir, tahmin değildir. Açık sinyaller takip eden oturumlarda JSONL'den devam ettirilir.
- Rapor dosyaları: `paper-results/pump_live_signals.jsonl`, `paper-results/pump_live_scans.jsonl`, `paper-results/pump_live_summary.json`. Workflow oturum sonu kayıtları aynı PUMP dalına commit eder. İlk otomatik push run ID `48979421762`, başlangıç durumu `queued`; henüz Binance sinyali veya canlı doğrulama sonucu yok.
- Operasyon sınırı: GitHub Actions oturumu varsayılan 60 dakika, workflow_dispatch ile 1–360 dakika arası; bu branch default branch olmadığı için GitHub schedule cron kullanılmadı. Bu nedenle kendiliğinden sonsuza kadar arka planda çalıştığı iddia edilmez; oturum bitince tekrar başlatılmalı veya sürekli servis için ayrı VPS gerekir.
- Bilimsel karar değişmedi: PUMP32 hâlâ canlı işlem onayı almış değildir. Bu kurulum yalnızca ileriye dönük, gerçek Binance fiyat yoluyla ölçüm başlatır. Sonraki adım Run `48979421762` kod/çalışma sonucunu denetlemek, varsa hataları düzeltmek ve sinyal/outcome sayılarını bu loga yazmaktır.


### 10.214.70 — PUMP32 canlı doğrulayıcıya L2 depth veri toplama eklendi (2026-12-12)
- Denetim sonucu: 10.214.69'da kurulan canlı PUMP32 doğrulayıcısı yalnızca Binance 1m klines kullanıyordu; canlı L2/order-book verisi toplamıyordu. Kullanıcı talebi üzerine eksik katman aynı PUMP araştırma dalında eklendi; MEAFLOW ve ana strateji değiştirilmedi.
- Yeni collector: `research/pump_binance_l2_forward_collector.py` (commit `4de7ee3c5da06a4b79c6a5a836ee775c249c2a28`). Binance USD-M Futures public WebSocket `@depth20@100ms` stream'lerini top-20 USDT perpetual evreninde dinler; her sembol için saniyede bir top-20 bid/ask snapshot örneği ve özellik satırı kaydeder.
- Kaydedilen L2 özellikleri: best bid/ask, mid, spread bps; top-5/10/20 bid ve ask notional; OBI top-5/10/20; mid etrafında ±0.10%, ±0.25%, ±0.50%, ±0.80% bid/ask depth ve imbalance; görünen en büyük bid/ask duvarının notional'ı, medyan seviye notional'ına oranı ve mid'e uzaklığı. Ham örneklenmiş top-20 seviyelerinin kendisi henüz JSONL'e yazılmıyor; mevcut collector özet özellikleri saklıyor. Bu nedenle bu katman tam depth-diff replay veya bireysel emir kimliği takibi değildir; partial-depth snapshot tabanlı canlı ölçümdür.
- Workflow `.github/workflows/pump-binance-forward-validation.yml` güncellendi (commit `cd570661c888030609d7ca3a81c0ae97f1201a60`): aynı oturumda L2 collector ve mevcut PUMP32 fiyat doğrulayıcısı paralel çalışır; ikisi de aynı top-volume sembol evrenini ve süreyi kullanır. Çıktılar `paper-results/pump_live_l2_1s.jsonl` ve collector log'udur; aynı PUMP dalına oturum sonunda commit edilir.
- PUMP32 outcome doğrulayıcısında ek doğruluk düzeltmesi (commit `b81b6e4d4fc48401e026cda809b0ee4d6e7e279b`): TP/SL sınıflaması artık yalnızca kapanmış 1m mumları kullanır; hâlen oluşmakta olan mumlar outcome'a dahil edilmez.
- Bu commit'ler canlı L2 verisinin gerçekten alındığını henüz kanıtlamaz. Yeni Actions run'ın WebSocket bağlantısı, kayıt satır sayısı, sembol kapsamı ve hata/reconnect sayısı doğrulanacak. Önceki run `48979421762` eski kodla başlamış olduğundan L2 topladığı varsayılmayacak.
- Bilimsel plan: L2 kayıtları PUMP32 sinyal zamanlarına sembol/zaman üzerinden bağlanacak; sinyal öncesi 1m/5m/15m L2 özellikleri, sinyal sonrası gerçek Binance fiyat sonucu ve aynı evrendeki sinyal üretmeyen kontrol anları karşılaştırılacak. OBI/OFI ve basit imbalance geçmişte olumsuz test edildiğinden yeniden adlandırılarak başarı adayı yapılmayacak; yeni L2 hipotezleri duvar boyutu/mesafesi, duvar çekilmesi, spread ve derinlik rejimi gibi ayrı ölçülebilir değişkenler olacak.
- Durum: kod ve workflow güncellendi; canlı veri toplama sonucu henüz bekleniyor. Eşikler henüz optimize edilmedi; mevcut PUMP32 kuralı frozen kalıyor. Performans artışı iddiası yok.


### 10.214.71 — L2 örneklerinde ham top-20 seviyeleri saklama ve sıkıştırma (2026-12-12)
- 10.214.70'teki collector'ın ilk sürümü L2 snapshot'lardan türetilen özellikleri kaydediyor, bid/ask fiyat-miktar seviyelerini saklamıyordu. Sonradan duvarın çekilmesi/yer değiştirmesi ve alternatif özellikleri yeniden hesaplayabilmek için her 1 saniyelik örnekte top-20 bid ve top-20 ask `[price, quantity]` seviyeleri de JSONL'e eklendi.
- Collector commit'i: `91358761fca28e2cf4a2b729158cd064a8d93458`.
- Workflow commit'i: `0cc9bcd273cf12cf66ac1dd0ee2b6647005ef1cb`; oturum sonunda ham örneklenmiş JSONL gzip ile sıkıştırılıp `paper-results/pump_live_l2_1s.jsonl.gz` olarak saklanacak. Bu, Git depolama maliyetini düşürür; 1s örnekleme yine de 100ms akışındaki tüm ara değişimleri saklamaz.
- Canlı L2 kapsamı: Binance USD-M partial-depth top-20 stream; tam depth-diff zinciri, tüm emir seviyeleri veya bireysel emir kimliği değildir. 1 saniyelik top-20 snapshots ile duvarların sürekliliği/çekilmesi yaklaşık olarak ölçülebilir; 100ms altı olaylar kaçabilir.
- Yeni kodun gerçek çalışma kanıtı henüz yok; en son workflow run tamamlanıp L2 gzip dosyası, satır/symbol sayısı, reconnect ve veri boşluğu QA'sı doğrulanacak. PUMP32 eşikleri değişmedi.


### 10.214.72 — L2 collector sıfır-veri koruması ve workflow tetikleyicisi (2026-12-12)
- Collector, oturum sonunda alınan geçerli L2 snapshot sayısını döndürür; sıfır kayıt alınırsa non-zero exit ile workflow'u başarısız yapar. Böylece yalnızca websocket bağlantı denemesi başarılıymış gibi raporlanmaz. Commit `916e32b59370adcdcf5ba48a89af9d04205b1359`.
- Workflow push path filtresine L2 collector dosyası eklendi; collector kodundaki sonraki düzeltmeler de canlı doğrulamayı tetikleyecek. Commit `eed114661e25101e265c70f45c2e6005bc0d0be1`.
- Güncel workflow run yeni commit sonrası kuyruğa alınır; önceki eski sürüm run'ı aynı concurrency grubunu kullanıyorsa yeni run onun bitmesini bekleyebilir. L2 toplama henüz gerçek run log'u ve dosyasıyla doğrulanmış değildir.


## 10.214.73 — kapsamlı canlı özellik kaydı ve mevcut koşunun yenilenmesi (2026-12-12T14:46:41.340Z)

- Kullanıcı talimatı: mevcut canlı çalışmayı durdurup eksik karar verilerini eklemek ve güncellenmiş sistemi yeniden başlatmak.
- Ön kontrol: Run 48981147625, branch `research/pump14-microstructure-sample`, SHA `eed114661e25101e265c70f45c2e6005bc0d0be1`, durum `in_progress`; işin canlı toplama adımı çalışıyordu.
- Eski PUMP32 kuralı aynen donduruldu: 12h >=1.15%, 3h < 12h getirisinin yarısı, 18h dipten toparlanma >=3%. Yeni veriler henüz sinyal kararına bağlanmadı.
- Scanner güncellemesi: her taramada her sembol için (sinyal ve sinyal dışı) özellik satırı; RSI14, ATR14%, 1h/4h gerçekleşen volatilite, 5m hacim ve önceki 30m ortalamasına oranı, 5m quote hacim ivmesi, 1h quote hacim, taker-buy quote oranı, OI, funding, mark/index primi, 1m kapanış zamanı ve BTC rejim bağlamı.
- Yeni çıktı: `paper-results/pump_live_features.jsonl`; sinyal, tarama özeti ve L2 snapshot dosyaları korunur. OI çağrısı sembol başına yapılır; hata/missing değerler sessizce doldurulmaz, tarama hata listesine yazılır.
- Workflow değişikliği: yeni özellik dosyasını commit eder; concurrency `cancel-in-progress: true` yapılarak aynı grup için yeni koşunun eski koşuyu iptal etmesi amaçlandı. Bu GitHub bağlantısında ayrı bir cancel/dispatch yazma eylemi sunulmadığından iptal, güncelleme push'u ile tetiklenecek concurrency davranışına bağlıdır.
- Veri sınırlaması: depth20@100ms hâlâ kısmi derinlik snapshot'ıdır; tam diff-depth/order-ID akışı değildir. Taker-buy oranı 1m kline taker-buy quote alanından türetilir; trade-level aggressor stream değildir.
- Test durumu: kaynak güncellemesi ve Actions koşusu başlatılmadan önce kod/çalışma zamanı QA kapısı beklemede. Özellik performansı hakkında henüz sonuç yok.
- MEAFLOW etkisi: yok; yalnızca `research/pump14-microstructure-sample` dalı.


### 10.214.74 — canlı özellik dosyası append optimizasyonu ve BTC ufku düzeltmesi (2026-12-12T14:47:57.537Z)
- İlk güncellemede özellik dosyası her taramada belleğe alınıp bütünüyle yeniden yazılıyordu. 6 saatlik üst sınırda gereksiz kümülatif disk yazımını önlemek için özellik satırları artık JSONL'e append edilir; toplam satır sayısı oturum başında bir kez okunup sayaçla ilerletilir.
- BTC rejim bağlamındaki 4h getiri alanı 6h serisine yanlış bağlanmıştı; ayrı 4h getiri hesaplanarak düzeltildi.
- Bu değişiklik veri karar eşiklerini değiştirmez; PUMP32 kuralı hâlâ dondurulmuştur.
- Yeni kaynak commit'i ile concurrency `cancel-in-progress: true` aynı gruptaki önceki güncellenmiş koşuyu iptal edip son sürümü başlatmalıdır. Önceki güncellenmiş koşunun iptal ve yeni koşunun başlangıç durumu Actions üzerinden ayrıca doğrulanacak.
- Henüz performans sonucu yok; bu kayıt yalnızca veri toplama altyapısı düzeltmesidir.


- Ek QA düzeltmesi: JSONL append satır sonu ayıracı kontrol edilip gerçek newline olarak düzeltildi (commit `6baab6f3dc6beb047eb79521550322341c61c256`). Özellik dosyası satırları artık tek tek geçerli JSONL kayıtları olarak yazılır.


### 10.214.75 — iptal ve güncel canlı koşunun doğrulanması (2026-12-12)
- Eski run `48981147625` tamamlandı: `cancelled`. İptal, workflow concurrency grubunda `cancel-in-progress: true` ile güncel sürüm push'u üzerinden gerçekleşti.
- Ara düzeltmeler sırasında açılan run'lar `48987404695` ve `48987524548` de daha yeni commit'ler tarafından iptal edildi; bunlar veri toplama sonucu sayılmaz.
- Son kaynak ve workflow SHA: `0456174c86c3bc475903818c11350d97a47b7766` (workflow); scanner son düzeltmesi `6baab6f3dc6beb047eb79521550322341c61c256`.
- Güncel canlı run: [48987593239](https://github.com/MeaAi/mea/actions/runs/48987593239), branch `research/pump14-microstructure-sample`, status `in_progress`. Checkout, Python kurulumu ve websockets kurulumu başarılı; canlı collector/validator adımı çalışıyor.
- Kodun Python başlatma aşamasına ulaştığı doğrulandı; gerçek Binance kayıtları, L2 satırları ve özellik dosyası ancak çalışma ilerledikçe/oturum sonunda kontrol edilecek.
- Yeni run varsayılan 60 dakika, 20 likit USDT perpetual + BTC bağlamı, PUMP32 ileri sonuç doğrulaması ve L2 partial-depth örneklemesi kullanır.
- Kapsam sınırı: bu sürüm RSI/ATR/volatilite/hacim/taker-buy/OI seviyesi/funding/mark-index primi ve BTC rejim alanlarını kaydeder. OI değişim geçmişi, liquidation stream'i ve tam trade-level aggTrade akışı henüz yoktur; L2 de tam diff-depth değil, 1s örneklenmiş top-20 partial-depth'tir. Bu alanlar sonradan veri gereksinimine göre eklenebilir; mevcut kayıtlar silinmez.
- PUMP32 sinyal eşiği değişmedi; yeni özellikler önce veri toplama ve sonradan olay/kontrol karşılaştırması içindir. Performans sonucu henüz yok.


### 10.214.76 — PUMP32 canlı koşu sonucu: Binance erişim engeli (2026-12-12)
- Run `48987593239` tamamlandı; conclusion `failure`. [GitHub Actions](https://github.com/MeaAi/mea/actions/runs/48987593239)
- 60 dakikalık oturumda 2.195 tarama döngüsü çalıştı; ancak her döngüde universe endpoint isteği `HTTPError 451` ile reddedildi.
- Özet: `symbols_scanned=0`, `total_signals=0`, `open_signals=0`, `feature_rows_total=0`. Dolayısıyla canlı PUMP32 hiç sinyal üretmedi; fakat bu, piyasa koşullarında sinyal oluşmadığı anlamına gelmez. Binance API'ye erişilemediği için hiçbir coin taranmadı.
- L2 collector exit status `1`; canlı L2 verisi de doğrulanamadı. Rapor yayınlama adımı ayrıca özellik dosyası hiç oluşmadığı için `git add paper-results/pump_live_features.jsonl` pathspec hatası verdi.
- Kök neden: GitHub-hosted runner'dan Binance USD-M API'ye HTTP 451 erişim reddi. Bu, strateji eşiği veya sinyal performans problemi değildir; ortam/erişim engelidir.
- Test durumu: başarısız altyapı denemesi; performans örneklemine dahil edilmeyecek. Sıfır sinyal = sıfır piyasa gözlemi.
- Sonraki gerekli iş: Binance'e erişebilen Türkiye dışı/uygun bir VPS veya başka yetkili çalışma ortamında aynı read-only collector'ı çalıştırmak; ayrıca sıfır veri durumunda özellik dosyası yoksa publish adımının hata vermemesini sağlamak. PUMP32 eşikleri değiştirilmeyecek.


### 10.214.77 — Binance REST endpoint failover ve rapor yayınlama hatasının düzeltilmesi (2026-12-12)
- 10.214.76'daki 451 hatasının ardından aynı PUMP dalında iki altyapı düzeltmesi yapıldı; PUMP32 sinyal eşikleri ve outcome tanımları değiştirilmedi.
- research/pump_binance_forward_validator.py ve research/pump_binance_l2_forward_collector.py: USD-M public REST istekleri artık Binance'in resmi fapi.binance.com ile fapi1–fapi4 alternatif hostlarını sırayla dener. Her host başarısız olursa hata açıkça raporlanır; sessizce boş veri/sinyal üretilmez.
- .github/workflows/pump-binance-forward-validation.yml: olmayan opsiyonel JSONL/L2 dosyalarına doğrudan git add çağrısı kaldırıldı; yalnızca mevcut dosyalar stage edilir. Böylece 451 nedeniyle dosya oluşmaması asıl hata sonrasında ikinci bir publish hatasına dönüşmez. Yinelenen path filtresi de temizlendi.
- Commitler: validator f257e9812a5304b6549d0627ff171213a8855313; L2 collector 789a743c81df9483c6192afcf644731fa644adf3; workflow ddfc49e9f5b349633e428934dc2725bc096ee5fd.
- Bu commitler push ile yeni Actions koşusunu tetikler. Sonraki doğrulama kapısı: runner'ın hangi REST hostuna erişebildiği, gerçek taranan sembol sayısı, feature satırları, L2 snapshot sayısı ve 451/diğer hata sayısı. Henüz başarılı canlı veri alındığı iddia edilmez.
- Sınır: alternatif REST hostları da aynı coğrafi erişim politikasına takılırsa GitHub-hosted runner sorunu çözülmüş sayılmaz; bu durumda Binance erişimi doğrulanmış bir self-hosted VPS/runner gerekir. Kullanıcı onayı olmadan ücretli sunucu satın alınmaz veya kurulmuş gibi gösterilmez.


### 10.214.78 — PUMP32 canlı doğrulama sonucu: sinyal yok, veri erişimi başarısız (2026-12-12)
- Run `49004687026` tamamlandı; conclusion `failure`. [GitHub Actions](https://github.com/MeaAi/mea/actions/runs/49004687026).
- 60 dakikalık oturum: 91 tarama döngüsü, her döngü için hedef 20 sembol; fakat gerçekte `symbols_scanned=0`, `feature_rows_total=0`, `total_signals=0`, `open_signals=0`.
- `pump_live_summary.json` oturum aralığını 2026-12-12 17:35:41–18:35:42 UTC olarak doğruluyor. `pump_live_scans.jsonl` kayıtlarında tüm Binance USD-M REST hostları için boş/JSON olmayan yanıt (`JSONDecodeError`) ve oturum sonunda `HTTP 429 Too Many Requests` hataları görülüyor. L2 collector da exchangeInfo isteğinde başarısız.
- Sonuç yorumu: sıfır sinyal, PUMP32 eşiklerinin piyasada karşılanmadığını göstermez; sıfır sembol tarandığı için bu oturum piyasa performansı örneklemine alınmayacak. Sinyal yokluğu veri erişim engelinden kaynaklanıyor.
- PUMP32 eşikleri değiştirilmedi; emir/işlem yürütülmedi. Bir sonraki geçerli canlı test için Binance public REST erişimi çalışan bir runner/ortam gerekir.


## 10.214.79 — Railway ertelendi; GitHub Actions üzerinde devam kararı (2026-12-12)

- Kullanıcı tercihi: Şimdilik Railway/VPS dağıtımı yapılmayacak; PUMP çalışmaları mevcut GitHub Actions altyapısında sürdürülecek.
- Doğrulanan workflow: `.github/workflows/pump-binance-forward-validation.yml`, aynı `research/pump14-microstructure-sample` dalında.
- Workflow tetikleyicileri yalnızca ilgili dosyalara `push` ve manuel `workflow_dispatch`; `schedule` tetikleyicisi bulunmuyor. Dolayısıyla şu an kendi kendine sürekli/7-24 tarama yapmıyor.
- Önceki doğrulanmış 60 dakikalık çalışma 49004687026, Binance REST erişim/429 hataları nedeniyle sıfır sembol taramıştı. Bu nedenle yeni piyasa sinyali hakkında sonuç üretmedi.
- Karar: Railway'e geçiş yok. PUMP32 eşikleri sabit kalacak; GitHub Actions tarafında Binance erişim/429 sorunu giderilmeden başarısız aynı koşuyu tekrarlamak anlamlı değil. Bir sonraki iş, GitHub runner üzerinden erişim ve istek sıklığı sorununu çözmek; ardından kontrollü doğrulama çalıştırmak. Otomatik emir yok, MEAFLOW ana stratejisine etki yok.


## 10.214.80 — GitHub runner için Binance erişim preflight'ı (2026-12-12)

- Kullanıcı talimatı: Binance erişim sorununu çöz ve tarayıcıyı çalıştır.
- Son başarısız canlı run 49004687026 logları yeniden incelendi: her döngüde /fapi/v1/exchangeInfo çağrısı önce JSON olmayan yanıt, ardından HTTP 429 aldı; 91 döngüde symbols_scanned=0, feature_rows_total=0. L2 collector da REST universe çağrısında kaldı. Daha önce 10.214.76'da aynı GitHub-hosted runner ortamı için HTTP 451 erişim reddi kaydedilmişti.
- Önemli protokol bulgusu: Binance, USD-M Futures WebSocket yollarını 2026'da /public ve /market olarak ayırdı; mevcut L2 collector eski kök /stream URL'sini kullanıyor. Resmî market stream örnekleri wss://fstream.binance.com/market/stream, depth stream örnekleri wss://fstream.binance.com/public/stream biçiminde. Kaynak: Binance USD-M Futures WebSocket migration duyurusu (2026-03-06) ve Market Streams dokümanı.
- Test amacıyla yalnızca aynı PUMP dalında kısa bağlantı preflight'ı eklendi: research/pump_binance_connectivity_probe.py. REST exchangeInfo, güncel market ticker WebSocket ve public depth WebSocket ayrı ayrı sınanacak. Probe, REST başarısızsa REST'e bağlı taramayı başlatmayacak; böylece 60 dakika boyunca sıfır sembol döngüsü tekrarlanmayacak.
- Workflow geçici olarak 5 dakikalık connectivity preflight'a çevrildi; gerçek sinyal taraması bu tanılama koşusunda çalıştırılmıyor. Push commit'i 4e468049cb8f75766413707dcd08ecc7e7c4f544; probe dosyası commit'i c456b159e995db034ff577e182bb9ad975804a4a.
- Bu aşama henüz Binance erişiminin düzeldiği anlamına gelmez. Sonraki adım, Actions preflight loglarından REST/market WS/depth WS erişimlerini ayrı ayrı doğrulamak. WS erişimi varsa REST bağımlılığını kaldıran stream-temelli scanner tasarlanabilir; ikisi de erişilemiyorsa GitHub-hosted runner'da Binance kaynağıyla canlı tarama mümkün değildir ve izinli başka çalışma ortamı/veri kaynağı gerekir.
- PUMP32 eşikleri aynen sabit; otomatik emir yok; MEAFLOW'a dokunulmadı.


## 10.214.81 — Binance GitHub runner bağlantı testi sonucu (2026-12-12T19:34Z)

- Connectivity preflight run 49016888318 başarıyla tamamlandı: https://github.com/MeaAi/mea/actions/runs/49016888318
- Runner bölgesi westus. Binance USD-M REST exchangeInfo isteği HTTP 451 döndürdü (erişim reddi); bu nedenle REST tabanlı PUMP32 validator bu runner üzerinde başlatılmadı.
- Aynı runner'dan yeni Binance WebSocket yolları erişilebilir: USD-M market ticker stream başarılı, tek mesajda 163 ticker kaydı; USD-M public depth stream başarılı, BTCUSDT için top-20 bid/ask toplam 40 seviye.
- Sonuç: sorun yalnızca REST rate-limit değil; GitHub-hosted runner -> Binance USD-M REST erişimi bölgesel/politika engeline takılıyor. Ancak WebSocket market ve depth kanalları erişilebilir. Eski L2 collector'ın URL'si de güncel /public stream route'una geçirilmelidir.
- Uygulanabilir yol: REST bağımlılığını kaldıran WebSocket tabanlı scanner. 24h ticker WS ile sembol evreni seçilebilir; 1m kline WS ile PUMP32 için 18 saatlik kapalı mum geçmişi oluşturulabilir. Ancak ilk geçerli sinyal hesaplaması için 1080 dakikalık (18 saat) kesintisiz mum geçmişi gerekir. GitHub-hosted tek job üst sınırı 6 saat olduğundan bu warm-up'ın oturumlar arasında güvenilir biçimde sürdürülmesi ve boşlukların doğrulanması ayrıca tasarlanmalıdır; aksi halde sinyal üretildiği iddia edilmeyecek.
- Bu nedenle şu anda gerçek PUMP sinyal taraması hâlâ çalışmıyor; yalnızca bağlantı preflight'ı başarılı. Bir sonraki uygulama adımı WebSocket-only scanner + kalıcı candle buffer ve kesinti QA'sıdır. PUMP32 eşikleri değiştirilmedi, emir yok, MEAFLOW'a dokunulmadı.


## 10.214.82 — Gerçek PUMP32 WebSocket sinyal tarayıcısına geçiş (2026-12-12)

- Kullanıcı talimatı netleştirildi: yalnızca bağlantı preflight'ı değil, gerçek sinyal aranacak. Önceki 5 dakikalık preflight workflow'u gerçek tarayıcı ile değiştirildi.
- Yeni dosya: `research/pump_binance_ws_signal_scanner.py`; commit `1ef92febcf9a1d9f94f3d0bb830b1972c8940372`. Workflow commit'i `d0824e445288fdb82b1c073512fb602d6002184c`.
- Tarayıcı Binance USD-M Futures'in erişilebilir `/market/stream` WebSocket kanalından `!ticker@arr` ile en yüksek 24h quote-volume'lü USDT sembollerini seçer; ardından seçilen sembollerin `@kline_1m` akışlarına bağlanır. Sadece kapanmış 1 dakikalık mumlar değerlendirilir. REST ve API anahtarı kullanılmaz; emir gönderimi yoktur.
- PUMP32 koşulları değişmedi: 12h getiri >=1.15%; 3h getiri < 12h getirisinin yarısı; 18h dipten toparlanma >=3%. Her sembolde 1080 kesintisiz kapalı mum gereklidir. Mum boşluğu tespit edilirse ilgili sembolün tamponu sıfırlanır; boşluk üzerinden sinyal hesaplanmaz.
- Workflow varsayılan 360 dakika (GitHub-hosted runner'ın izin verdiği azami süre) ve 20 sembol tarayacak; sinyaller, tarama heartbeat kayıtları, özet ve sıkıştırılmış mum tamponu aynı PUMP dalına yayınlanır.
- Önemli sınırlama: yeni oturum boş mum tamponuyla başlar. İlk 18 saatlik warm-up bu 6 saatlik job içinde tamamlanamaz; dolayısıyla bu ilk oturumda PUMP32 sinyali üretilebilmesi beklenmez. Bu oturumun amacı canlı veri akışını gerçekten almak, sembol bazında mum sürekliliğini ölçmek ve tamponu oluşturmaktır. Oturumlar arasında süreklilik doğrulanmadan saklanan tampon otomatik olarak geçerli kabul edilmeyecek.
- Uygulama/test durumu: scanner ve workflow GitHub'a yazıldı; Actions run henüz bu kayıt anında doğrulanmadı. Bu nedenle henüz sinyal bulunduğu veya taramanın başarılı veri topladığı iddia edilmiyor. Sonraki kontrol Actions job logları ve `pump_ws_summary.json` üzerinden yapılacak.
- PUMP32 eşikleri değiştirilmedi; MEAFLOW ana sürümüne dokunulmadı; PUMP dışı dal açılmadı.


## 10.214.83 — WebSocket sinyal tarama koşusu başlatıldı (2026-12-12T19:38Z)

- Scanner workflow run `49017269675`: https://github.com/MeaAi/mea/actions/runs/49017269675
- Job `150770240770`: checkout, Python kurulumu ve websockets bağımlılığı başarılı; gerçek `pump_binance_ws_signal_scanner.py` adımı çalışır durumda. Henüz tamamlanmadı; job log endpoint'i çalışma sırasında henüz indirilebilir değildi.
- Bu nedenle henüz canlı mum sayısı, sinyal adedi veya sinyal başarısı raporlanamaz. Sinyal bulunduğu iddia edilmiyor.
- Kritik mühendislik kısıtı tekrar not edildi: tarayıcı her oturuma boş tamponla başlıyor; 1080 kesintisiz kapalı mum (18 saat) gereksinimi tek 6 saatlik GitHub-hosted job'da tamamlanamaz. Bu koşu canlı akışı doğrulayıp tampon oluşturabilir; tek başına geçerli PUMP32 sinyali üretemez. Geçerli sinyal araması için REST'siz tarihsel mum backfill'i veya oturumlar arası kesintisiz veri devamlılığı ayrıca çözülmelidir.
- PUMP32 kuralı değişmedi; bu oturumdaki hiçbir boş/veri eksik durumu başarısız sinyal olarak sayılmayacak.


## 10.214.84 — Anlık PUMP32 sinyal loglayıcısı ve geçmiş mum backfill'i (2026-12-12)

- Kullanıcı talebi: sinyal bulunduğunda tarama oturumunun bitmesini beklemeden anında loga yazılması; sembol/token, sinyal anındaki fiyat, hedef fiyat ve hedefe yüzde artışın gösterilmesi; 18 saatlik canlı beklemenin kaldırılması.
- Yeni dosya: `research/pump32_live_signal_logger.py`; commit `562bea742614125e052c74b4ad8c3233fa6660ee`. Yerel kullanıcı dosyası: `pump32_live_signal_logger.py`.
- Kod, en yüksek 24h quote-volume'lü USDT USD-M sembollerini WebSocket ticker akışından seçer. Her sembol için USD-M `/fapi/v1/klines` endpoint'inden tek istekte 1.082 adet 1m mum çekerek son 1.080 kapanmış mumu (18h) başlangıçta doldurmayı dener; açık mum dışarıda bırakılır. Böylece kullanıcının kendi bilgisayarında Binance REST erişimi varsa 18 saat beklemeden PUMP32 hesaplanabilir. REST erişimi başarısızsa önceki oturumdan saklanan, sürekliliği kontrol edilmiş mum tamponu kullanılır; yeterli geçmiş yoksa sinyal uydurulmaz.
- Sinyal koşulu yalnızca kapanmış 1m mumlarda değerlendirilir. Sinyal yakalandığı anda `pump_ws_signals.jsonl` ve okunabilir `PUMP32_LIVE_SIGNALS.log` dosyalarına append + flush yapılır; tarama bitişi beklenmez. Satırda sembol, canlıya en yakın kapanış fiyatı, +20% hedef fiyatı, hedef artış yüzdesi, -10% stop fiyatı ve PUMP32 metrikleri bulunur. Durum `UNVALIDATED`; ileriye dönük 48h sonuç doğrulaması ayrı kalır.
- Workflow `.github/workflows/pump-binance-forward-validation.yml` yeni dosyayı çalıştıracak ve okunabilir logu da branch'e yayınlayacak şekilde güncellendi; workflow commit'i `4b8df521dbb3b03a041ee3fd24024f03a16210c4`. GitHub runner'da REST HTTP 451 daha önce doğrulandığından, GitHub tarafında backfill başarısız olabilir; kod bunu kayda geçirir ve varsa kayıtlı mum tamponunu kullanır. Bu, yerel dosyanın kullanıcı bilgisayarındaki REST erişimiyle çalışmasıyla aynı şey değildir.
- Kullanım: `python -m pip install websockets==15.0.1` ardından `python pump32_live_signal_logger.py --minutes 360 --max-symbols 20`. Çıktılar `paper-results/` altında; sinyaller oluştuğu anda `PUMP32_LIVE_SIGNALS.log` içine yazılır.
- Test durumu: Python dosyası yerel ortamda `py_compile` ile sözdizimi kontrolünden geçti. Bu kayıt anında yeni GitHub Actions koşusunun sinyal bulduğu henüz doğrulanmadı; herhangi bir gerçek sinyal bulunduğu iddia edilmiyor. GitHub tarafında REST backfill'in HTTP 451 nedeniyle çalışmaması beklenebilir; ilk job sonucu ayrıca incelenecek.
- PUMP32 eşikleri değişmedi; otomatik emir yok; MEAFLOW'a dokunulmadı; yeni PUMP dalı açılmadı.


## 10.214.85 — GitHub canlı tarayıcı ile yerel dosyanın ayrıştırılması (2026-12-12)

- Kullanıcı netleştirdi: kendi bilgisayarında çalıştırması için verilen Python dosyası GitHub Actions içinde çalıştırılmayacak; GitHub araştırması ayrı olarak devam edecek.
- Önceki workflow'un yanlışlıkla `research/pump32_live_signal_logger.py` dosyasını çalıştırdığı tespit edildi. Bu dosya artık GitHub Actions workflow'unun tetikleyicisi veya çalıştırdığı komut değil.
- Workflow düzeltildi: yalnızca `research/pump_binance_ws_signal_scanner.py` bağımsız GitHub WebSocket tarayıcısı çalıştırılacak. Sinyal/scan/summary/candle çıktıları aynı PUMP dalında tutulacak. Yerel logger'ın okunabilir log dosyası GitHub workflow yayın adımlarından çıkarıldı.
- Düzeltme workflow commit'i: 6f0da2699cec2e07e81456cae6e2841dcdacc174. Aynı concurrency grubu `cancel-in-progress: true` olduğundan yeni push ile eski, yanlış komutu çalıştıran workflow'un iptal edilmesi beklenir; iptal durumu ayrıca doğrulanacaktır.
- Önceki yanlış workflow run `49020997735` / job `150782442534`, bu kayıt sırasında hâlâ çalışıyordu. Bu koşudan sinyal veya başarılı canlı tarama sonucu kabul edilmeyecek.
- Bağımsız scanner'ın bilinen kısıtı değişmedi: ilk çalışmada boş tamponla başlar ve sembol başına 1080 kesintisiz kapanmış 1m mum ister. 6 saatlik GitHub job süresi içinde tek başına 18 saatlik warm-up tamamlanamaz. Bu nedenle geçmiş mumları REST'siz ve doğrulanabilir şekilde temin etme/oturumlar arası devamlılık çözülmeden geçerli PUMP32 sinyali beklenmemeli; heartbeat ve veri sürekliliği gerçek sonuç olarak raporlanacak.
- PUMP32 eşikleri sabit; otomatik emir yok; yerel dosya ile GitHub canlı tarayıcısı ayrı; MEAFLOW'a dokunulmadı; yeni dal açılmadı.


### 10.214.85 ek doğrulama
- Yanlış dosyayı çalıştıran eski Actions run `49020997735`, workflow düzeltmesinden sonra `cancelled` durumuna geçti. Job `150782442534`; scanner adımı iptal edildi. Bu koşu sonuç havuzuna alınmadı.
- Düzeltme commit'inin ardından yeni push tetiklemesi ayrıca kontrol edilecek; yeni run tamamlanmadan canlı veri veya sinyal başarısı iddia edilmeyecek.


## 10.214.86 — PUMP32 sinyal doğrulama ve canlı tarama yeniden başlatıldı (2026-12-12)

- Kullanıcının talimatı: sinyal üreten PUMP32'yi GitHub üzerinden çalıştır; hata çıkarsa düzelt ve çalışmayı sürdür.
- Dondurulmuş PUMP32 birleşik kuralı için tarihsel örnek doğrulama workflow'u tetiklendi: run `49023802805`, workflow `pump32-combined-pricepath.yml`. Kaynak PUMP02 artifact `15701271584` mevcut ve süresi dolmamış olarak doğrulandı. Bu test 16 olay / 80 kontrol manifestini, Binance USD-M aggTrades arşivlerini, veri bütünlüğünü ve PUMP32 birleşik sinyalini değerlendirir.
- Aynı anda bağımsız canlı WebSocket scanner run `49023413919` çalışmaya devam ediyor. Bu canlı koşu yerel `pump32_live_signal_logger.py` dosyasını çalıştırmaz; yalnızca `pump_binance_ws_signal_scanner.py` kullanır.
- Tarihsel doğrulama ve canlı tarama farklı amaçlardır: ilk çalışma PUMP32 kuralının dondurulmuş örnek üzerindeki sinyal yakalama/yanlış alarm performansını ölçer; ikinci çalışma gerçek zamanlı piyasa akışında sinyal arar. Sonuçlar birbiri yerine kullanılmayacak.
- PUMP32 eşikleri değiştirilmedi; otomatik emir yok; yerel dosya GitHub iş akışına bağlanmadı; yalnızca mevcut PUMP dalı kullanıldı.


### 10.214.86 ek: ilk çalıştırmada veri ayrıştırıcı hatası bulundu ve düzeltildi
- `pump32_runner.py` içindeki 18h recovery arşiv okuyucusu `transact_time` adlı CSV alanını bekliyordu. Binance USD-M aggTrades günlük CSV'si ve mevcut PUMP14 doğrulayıcı ise 6. alanı `timestamp` olarak okuyor. Bu alan uyuşmazlığı gerçek veri indirme sonrasında recovery hesaplamasını durdurabilirdi.
- Kod, aynı dalda canonical PUMP14 CSV ayrıştırma düzeniyle düzeltildi: ilk 7 kolon okunuyor, `timestamp` ve `price` sayısala çevriliyor, geçerli satırlar kullanılıyor. Eşik veya sinyal tanımı değiştirilmedi.
- Düzeltme commit'i: `711ad950ffa7571bc86a22a24c6782e3458aef0b`. Yeni doğrulama run'ı: `49023882012`. İlk run `49023802805` ayrı izleniyor; eski sürümün hata sonucu, düzeltilmiş run'ın sonucu yerine kullanılmayacak.


## 10.214.87 — PUMP32 tarihsel doğrulama tamamlandı; canlı tarayıcı izleniyor (2026-12-12)

- Düzeltilmiş tarihsel doğrulama run `49023882012` başarıyla tamamlandı; job `150791689574`. Binance USD-M aggTrades arşiv CSV zaman damgası ayrıştırma hatası giderildikten sonra 167/167 arşiv erişilebilir/indirilebilir bulundu; sıkıştırılmış toplam veri 162.062 MB.
- Kaynak örnek: 16 olay / 80 kontrol. Etiket/örnek geçerlilik filtresi sonrası 14 olay ve 70 kontrol değerlendirmeye girdi; 10 olay ve 10 kontrol çifti geçersiz etiket eşleşmesi nedeniyle dışlandı. Özellik verisi eksik olay/kontrol yok.
- Dondurulmuş PUMP32 temel kuralı: olay yakalama 10/14 (%71.43); kontrol alarmı 23/70 (%32.86 FPR).
- Dondurulmuş birleşik aday (temel + 3h return < 0.5×12h return + 18h dipten toparlanma >=3%): olay yakalama 8/14 (%57.14); kontrol alarmı 11/70 (%15.71 FPR); eşleştirilmiş precision %42.11. Bu precision, doğal piyasadaki deployment precision değildir. Kural kabul edilmiş/final ilan edilmedi.
- Dilim sonuçları: Q1 olay 1/4, kontrol 1/20 (FPR %5); Q2 olay 2/3, kontrol 1/15 (FPR %6.67); Q3 olay 4/4, kontrol 5/20 (FPR %25); Q4 olay 1/3, kontrol 4/15 (FPR %26.67). Dengesizlik/örneklem küçüklüğü nedeniyle ek doğrulama gerekir.
- Artifact: `pump32-combined-pricepath-validation`, ID `16638047004`, 162,307,282 bytes; 90 gün saklama.
- Ayrı canlı WebSocket tarayıcı run `49023413919`, job `150790270147`, bu kayıt anında hâlâ `in_progress`; scanner adımı çalışıyor, yayın/artifact adımı henüz başlamadı. Bu nedenle canlı sinyal bulunduğu doğrulanmadı. İlk tarayıcı boş mum tamponuyla başlıyor; 18h/1080 kapalı mum geçmişi sağlanmadan PUMP32 canlı sinyali üretilemez. Kullanıcının sinyal geldiği anda token, canlı fiyat ve hedef fiyat/yüzde artışını loglama talebi korunuyor; tarayıcı çıktısı geldiğinde ayrıca denetlenecek.
- Yerel `pump32_live_signal_logger.py` GitHub Actions içinde çalıştırılmadı; MEAFLOW'a dokunulmadı; yeni dal açılmadı; otomatik emir yok; PUMP32 eşikleri değişmedi.


### 10.214.87 ek — canlı scanner warm-up tasarım engeli (2026-12-13 00:11 TRT)
- Canlı run `49023413919` / job `150790270147` yeniden kontrol edildi: `in_progress`; kurulum ve WebSocket istemcisi adımları başarılı; scanner adımı çalışıyor; henüz artifact veya yayınlanmış sinyal kaydı yok.
- Workflow `timeout-minutes: 360` ve scanner varsayılan `--minutes 360`; scanner ise her oturumda tüm sembol tamponlarını boş `deque` ile başlatıyor ve sinyal için 1080 kesintisiz kapalı 1m mum (18h) istiyor. 6 saatlik tek oturumda hiçbir sembol `ready` olamaz. Bu nedenle mevcut run, bağlantı sağlıklı olsa da geçerli PUMP32 sinyali üretemez; bu durum piyasa sinyali yokluğu olarak yorumlanmayacak.
- Scanner kapanışta mum tamponunu `paper-results/pump_ws_candles.json.gz` olarak kaydediyor fakat başlangıçta bu dosyayı geri yüklemiyor. Oturumlar arası süreklilik eksikliği kod seviyesinde doğrulandı.
- Mevcut 6h koşu, 6 saatlik mum tamponunu kaydedebilmesi için tamamlanmaya bırakılacak; bu sırada `cancel-in-progress: true` nedeniyle scanner/workflow dosyasına commit atıp mevcut koşuyu iptal etmeyeceğiz. Tampon kaydedildikten sonra aynı dalda kalıcı mum tamponunu yükleyen ve kesintisiz zaman damgası kontrolü yapan düzeltme uygulanacak; sonraki oturumlar veriyi biriktirerek 18h eşiğine ulaşabilecek. Düzeltme sonrasında manuel/tekrarlı workflow koşusu gerekecek; otomatik emir yok.


## 10.214.88 — 6 saatlik canlı koşu iptal edildi; kalıcı checkpoint ve katı devam kontrolü eklendi (2026-12-13)

- Önceki run `49023413919` / job `150790270147` son durumu yeniden incelendi: job `cancelled`; scanner adımı 6 saatlik süre sonunda `The operation was canceled` ile kesildi. WebSocket evren seçimi başarılıydı (20 sembol seçildi), ancak scanner'ın normal kapanış bölümü çalışmadı. `paper-results/pump_ws_candles.json.gz` kapanışta yazıldığı için GitHub'a mum tamponu commit edilmedi; artifact listesi de boştu. Önceki koşudan 18 saatlik geçmiş birikmiş kabul edilmeyecek.
- Kök neden doğrulandı: mum tamponu yalnızca 360 dakikalık ana döngü bittikten sonra diske yazılıyordu. GitHub job timeout/cancellation durumunda publish adımı çalışsa bile checkpoint dosyası bulunmuyordu.
- `research/pump_binance_ws_signal_scanner.py` güncellendi: 30 saniyede bir atomik gzip checkpoint; başlangıçta checkpoint yükleme; önceki sembol evrenini koruma; dosya içi mumların 60.000 ms ardışıklık kontrolü; yeni canlı kapanmış mumun son kayıttan tam +60.000 ms gelmesi şartı. Herhangi bir boşlukta ilgili sembol tamponu sıfırlanır; sentetik mum eklenmez ve boşluk üzerinden sinyal hesaplanmaz. Son kapanışta da checkpoint yazılır.
- Workflow `.github/workflows/pump-binance-forward-validation.yml` güncellendi: scanner süresi varsayılan 359 dakika, job timeout 360 dakika; böylece normal bitiş ve publish için bir dakikalık pay bırakılır. Candle checkpoint commit'i yeni push tetikleyicisine eklendi; `cancel-in-progress: false` ile ardışık koşular birbirini kesmeden sıraya alınır. Böylece koşular arasında checkpoint taşınabilir.
- Önemli sınır: runner geçişinde 1 dakikalık mum kaçarsa katı kontrol tamponu sıfırlar. Dolayısıyla bu değişiklik veri kaybını gizlemez ve tek başına 18 saat kesintisiz geçmiş garantisi vermez; ilk yeni run ve ardışık handoff loglarıyla gerçek devamlılık doğrulanacak. Sinyal yalnızca 1080 ardışık kapanmış mum olduğunda üretilebilir.
- Kod ve workflow commit'leri: scanner `a7ed0a646aa8e8d7016d88a7d5b9c9f58b72042b`; workflow `66ae2e4caf9ff3e5568f0b3dd3ffe6b16fd77fa7`. İki dosya yalnızca `research/pump14-microstructure-sample` dalında değiştirildi. PUMP32 eşikleri aynı; otomatik emir yok; yerel logger GitHub workflow'una bağlanmadı; MEAFLOW ana dalına dokunulmadı.
- Sonraki adım: push tetiklemeli yeni Actions run'ın `STATE_EMPTY_NEW_UNIVERSE` veya `STATE_RESTORED` başlangıcını, heartbeat `ready_symbols`/buffer uzunluklarını, checkpoint commit'ini ve sonraki koşuda gap-reset sayısını incelemek. İlk 1080-bar hazır sembol oluşmadan canlı sinyal başarısı raporlanmayacak.


## 10.214.89 — Checkpoint düzeltmesi sonrası ilk Actions denemesi ve yeniden başlatma (2026-12-13)

- Scanner düzeltmesinden sonra ilk push tetiklemeli run `49100139849`, workflow dosyası güncellemesinden önceki eski workflow tanımını yakaladığı için `DURATION=360` ile başladı; yeni scanner'ın güvenli üst sınırı 359 olduğundan argüman doğrulamasında hemen başarısız oldu. Bu bir piyasa/veri hatası değildir.
- Workflow güncellemesinin ardından yeni run `49100142896` başladı. Job `151036198377`; checkout, Python kurulumu ve websockets bağımlılığı başarılı; scanner adımı şu anda çalışıyor. Bu koşu 359 dakikalık süreyi kullanır; henüz canlı mum veya sinyal sonucu yok.
- Kod/workflow değişiklikleri önceki kayıtta belirtilen commit'lerde duruyor: scanner `a7ed0a646aa8e8d7016d88a7d5b9c9f58b72042b`, workflow `66ae2e4caf9ff3e5568f0b3dd3ffe6b16fd77fa7`. İlk başarısız run `49100139849`; geçerli takip run'ı `49100142896`.
- Sıradaki doğrulama: run `49100142896` logunda `STATE_EMPTY_NEW_UNIVERSE` / `STATE_RESTORED`, heartbeat ve 30 saniyelik checkpoint davranışı; normal bitişte publish adımının checkpoint'i dala yazması. Sonraki push tetiklemeli koşuda `STATE_RESTORED` ve mum zamanlarının tam +60.000 ms devam etmesi ayrıca doğrulanacak. Bir dakikalık boşlukta buffer sıfırlanması beklenen korumadır.
- PUMP32 eşikleri değişmedi; henüz canlı sinyal yok; otomatik emir yok; MEAFLOW ana dalı değişmedi.


## 10.214.90 — İlk checkpoint'li canlı oturum tamamlandı; 18h geçmiş henüz hazır değil (2026-12-14 kontrolü)

- GitHub Actions run `49100142896` tamamlandı: job `151036198377`, sonuç `success`; scanner 359 dakika çalıştı ve publish adımı başarılı oldu.
- Yayınlanan `paper-results/pump_ws_summary.json`: 20 sembol, 663.323 WebSocket mesajı, 7.180 kapanmış kline olayı; her sembolde 359 mum; `ready_symbols=0`; `gap_events=0`; `signals_detected=0`. Sinyal JSONL dosyası oluşmamış; doğrulanmış canlı PUMP32 sinyali yok.
- `paper-results/pump_ws_candles.json.gz` gerçekten branch'e yazıldı (298.345 byte); `pump_ws_scans.jsonl` de yayımlandı. Son heartbeat 2026-12-13 16:46:02 UTC: 20 sembolde tampon 359'a ulaşıyor, hazır sembol 0.
- Job ve veri toplama başarılı; fakat bu yalnızca ilk 359 dakikalık mum geçmişini oluşturdu. 1080 ardışık mum gereksinimi nedeniyle henüz PUMP32 hesaplaması yapılabilecek seviyeye gelinmedi.
- Önemli handoff problemi: workflow dosyası `cancel-in-progress: false` olsa da GitHub Actions'ın `GITHUB_TOKEN` ile workflow içinden yaptığı checkpoint commit/push, yeni bir `push` workflow çalışması tetiklemez. Dolayısıyla checkpoint branch'e yazılmış olsa da otomatik ikinci koşu başlamadı. Ayrıca mevcut katı +60.000 ms devam kontrolü, yeni runner açılana kadar en az bir mum aralığı kaçarsa tamponu sıfırlar; bu durumda 359 mum korunamaz. Bu, mevcut tasarımın çözülmemiş noktasıdır.
- Bu nedenle `STATE_RESTORED` ve ardışık 1080 mum henüz doğrulanmış değildir. Bir sonraki adım, oturumlar arasında boşluk oluşmadan runner handoff veya doğrulanabilir eksik mum backfill mekanizması tasarlamak; mevcut haliyle sıradan ardışık 6h job'ların 18h geçmişi biriktirdiğini iddia etmemektir.
- PUMP32 eşikleri değiştirilmedi; 0 sinyal, piyasanın sinyal vermediği anlamına gelmez çünkü tarayıcı hiçbir sembolde 1080 mum hazır hale gelmedi. Otomatik emir yok; MEAFLOW ana sürümüne dokunulmadı; aynı PUMP dalı kullanılıyor.


## 10.214.91 — REST backfill tekrarının elenmesi ve örtüşmeli WebSocket handoff prototipi (2026-12-14)

- Önceki kayıtlar yeniden denetlendi: PUMP84'te USD-M `/fapi/v1/klines` ile 1.082 mumluk başlangıç backfill'i zaten uygulanmıştı; GitHub-hosted runner'da HTTP 451 nedeniyle kullanılabilir değildi. PUMP76/PUMP77/PUMP78 bağlantı denemelerinde de Binance REST erişim engeli doğrulanmıştı. Bu nedenle aynı REST backfill yöntemi tekrarlanmadı.
- PUMP32 canlı tarayıcı kuralı ve 1080 ardışık kapanmış 1m mum şartı değiştirilmedi. Binance WebSocket akışı kullanılmaya devam ediyor; sentetik mum yok, otomatik emir yok.
- Yeni handoff tasarımı: 359 dakikalık oturum bitmeden 3 dakika önce (ilk push smoke testinde 2 dakika önce) 30 saniyelik atomik checkpoint'in 45 saniyeden yeni olması bekleniyor; checkpoint ayrı Git worktree üzerinden aynı dala aktarılıyor; ardından `workflow_dispatch` ile sonraki 359 dakikalık runner başlatılıyor. Her workflow run için benzersiz concurrency grubu kullanılıyor; böylece yeni runner eski oturum bitmeden başlayıp WebSocket bağlantısını devralabiliyor. Yeni oturumun ilk mumu yine tam +60.000 ms olmalı; değilse mevcut scanner güvenli biçimde tamponu sıfırlıyor.
- Workflow izinleri `contents: write` ve `actions: write` olarak ayarlandı. Push ile başlayan ilk doğrulama oturumu 5 dakika; sonraki dispatch oturumları 359 dakika çalışacak şekilde yapılandırıldı. Amaç ilk smoke testte zincirleme dispatch ve checkpoint devamlılığını ölçmek.
- İlk iki prototip run (`49353189415`, `49353273404`) shell satır devamı kaçışlarının iki ters eğik çizgi olarak yazılması nedeniyle scanner argüman hatasıyla başarısız oldu; piyasa verisi veya PUMP32 kuralı test edilmedi. Hata loglarda `unrecognized arguments: \\\\\\\\ ` ve publish döngüsünde shell syntax error olarak doğrulandı.
- Kaçışlar tek ters eğik çizgiye düzeltildi. Düzeltilmiş workflow commit'i `8aef3fe221b6e95927db11301c814e4644d96c3c`; yeni smoke run `49353348136` başladı. Bu kayıt yazılırken run henüz tamamlanmadığından WebSocket bağlantısı, handoff checkpoint commit'i ve workflow_dispatch başarısı doğrulanmış sayılmıyor.
- Başarı ölçütü: run logunda scanner başlangıcı ve WebSocket heartbeat; `HANDOFF_DISPATCHED`; ikinci run'ın `workflow_dispatch` olayıyla başlaması; yeni run'da `STATE_RESTORED` ve sembol başına ardışık mum zaman damgalarının sürmesi. Bu doğrulamalar olmadan 18 saatlik geçmişin biriktiği veya canlı sinyal bulunduğu söylenmeyecek.
- Değişiklikler yalnızca `research/pump14-microstructure-sample` dalında yapıldı. MEAFLOW ana sürümüne dokunulmadı.


### 10.214.91 ek — ilk handoff smoke sonucu ve final checkpoint çakışması (2026-12-14)

- Düzeltilmiş smoke run `49353348136` scanner adımını gerçekten çalıştırdı: 20 sembolde Binance WebSocket bağlantısı başarılı; 8.712 mesaj ve 100 kapanmış kline işlendi. Eski checkpoint 1.507 dakika geride olduğundan 20 sembolün tamamında beklenen `CANDLE_GAP_RESET` oluştu; oturum sonunda her sembolde 5 ardışık mum vardı, `ready_symbols=0`, `signals_detected=0`. Bu kısa smoke test sinyal testi değildir.
- Handoff checkpoint commit'i `ac7aef2f1bf96d888ef8516192430dcfa8cfb990` başarıyla push edildi. Ardından GitHub API üzerinden workflow dispatch başarılı oldu; ikinci uzun run `49354000224` (event=`workflow_dispatch`) 17:56:43 UTC'de, checkpoint commit'inden yaklaşık 2 saniye sonra başladı. Böylece yeni runner'ın eski runner bitmeden başlatılması ve otomatik dispatch mekanizması doğrulandı.
- İlk run `49353348136` scanner/handoff adımı başarıyla bitti; ancak final publish adımı başarısız oldu. Neden: eski runner, handoff'tan sonra kendi daha eski/ayrı gzip checkpoint'ini son commit'e ekledi ve yeni checkpoint commit'i `ac7aef2` üzerine rebase sırasında binary conflict oluştu. Bu, yeni runner'ın handoff checkpoint'ini bozmadı; fakat eski run'ın scan/summary/signal raporlarını publish edemedi.
- Düzeltme workflow'a işlendi: başarılı handoff sonrası `HANDOFF_DONE=true` işaretleniyor ve eski runner final publish sırasında candle checkpoint'i tekrar commit etmiyor. Yalnızca scan, summary ve varsa signal JSONL yayınlanıyor. Böylece yeni runner'ın checkpoint'i eski runner tarafından geriye alınmıyor. Bu düzeltme commit'i `833408257cfa726f6c49ec05d9bf4fb09aebb7e8`; workflow ayrıca push ile yalnızca `PUMP32_START:` commit mesajlarında tarayıcıyı başlatacak koşulla korundu.
- Workflow güncellemesi sırasında yanlışlıkla başlayan kısa duplicate run `49354708225`, tek seferlik cancel job run `49354922390` ile başarıyla iptal edildi. Cancel job başarılı; duplicate uzun oturum başlatılmadı.
- Uzun run `49354000224` hâlâ çalışıyor. Bu run, final-publish düzeltmesinden önceki workflow tanımıyla başlamış olduğundan kendi final publish aşamasında aynı eski-checkpoint çakışmasını yaşaması olası; buna rağmen bir sonraki handoff'u başlatma adımı çalışırsa zincir devam edebilir. Bir sonraki workflow_dispatch run, güncel workflow tanımını kullanacak.
- Yeni uzun run'ın başlangıç logları iş sürerken API'den okunamadı; bu nedenle `STATE_RESTORED`, ilk mum devamlılığı ve 18h/1080 mum eşiğine ilerleme henüz doğrulanmış değil. Şu ana kadar doğrulanmış canlı PUMP32 sinyali yok.


### 10.214.91 son kontrol — duplicate iptali ve güncel workflow korumaları

- Duplicate bootstrap run `49354708225` iptal edildi; iptal işi `49354922390` başarıyla tamamlandı. Böylece ikinci bir gereksiz 359 dakikalık zincir oluşmadı.
- Güncel workflow commit'i `9c658f670d90b1d98cd94817ecf56772c1af4a02`: özel `PUMP32_CANCEL:` mesajıyla yalnızca bir defalık duplicate-cancel işi çalıştırılabiliyor; normal push olayları `PUMP32_START:` mesajı taşımıyorsa scanner job'ı atlanıyor. Workflow_dispatch zinciri bu koşuldan etkilenmiyor.
- Final publish düzeltmesi commit'i `833408257cfa726f6c49ec05d9bf4fb09aebb7e8`: handoff başarılıysa eski runner final candle checkpoint'ini yeniden commit etmiyor. Böylece bir sonraki runner'ın daha güncel gzip checkpoint'i korunuyor. Bu workflow sürümü mevcut run `49354000224` başladıktan sonra commit edildi; dolayısıyla mevcut run eski workflow snapshot'ını kullanır. Ondan sonra dispatch edilecek run güncel sürümü alacaktır.
- Son durum: run `49354000224` event=`workflow_dispatch`, job `151882721386`; checkout, Python kurulumu ve WebSocket istemcisi kurulumu başarılı, scanner/handoff adımı `in_progress`. Çalışan job logları henüz indirilebilir olmadığından `STATE_RESTORED` ve ilk yeni mumun +60.000 ms devamı teyit edilmedi.
- Şu ana kadarki tek tamamlanmış kısa piyasa akışı smoke testinde 20 sembol, 8.712 WS mesajı, 100 kapanmış kline, 20 beklenen stale-checkpoint gap reset'i, sembol başına 5 mum ve 0 sinyal vardı. Bu sonuç canlı sinyal performansı olarak yorumlanmayacak.


## 10.214.92 — 15–16 Aralık canlı handoff zinciri ve rapor yayımlama hatası (2026-12-16 kontrolü)

- Son Actions run listesi kontrol edildi. Uzun PUMP32 workflow zinciri şu şekilde ilerlemiş:
  - `49423737312`: 2026-12-14 23:53 UTC'de başladı, 2026-12-15 05:52 UTC'de tamamlandı; scanner/handoff adımı başarılı, final publish başarısız.
  - `49474088446`: 2026-12-15 05:49 UTC'de başladı, 11:48 UTC'de tamamlandı; scanner/handoff adımı başarılı, final publish başarısız.
  - `49532505206`: 2026-12-15 11:45 UTC'de başladı, 17:45 UTC'de tamamlandı; scanner/handoff adımı başarılı, final publish başarısız.
  - `49605668230`: 2026-12-15 17:42 UTC'de başladı; son kontrol 2026-12-16 00:49 TRT / 21:49 UTC sırasında hâlâ `in_progress`. Checkout, Python ve websockets kurulumu başarılı; ana scanner/handoff step'i çalışıyor.
- Her üç tamamlanan uzun run'da da yeni handoff checkpoint commit'i branch'e yazılmış. Branch'in en yeni checkpoint commit'leri sırasıyla `e26da77147`, `aa31a46d44`, `d0e2806437`, `acde2a2adc`. Yaklaşık 6 saatlik periyotlarla sonraki runner'ın başlatıldığı görülüyor; bu, otomatik dispatch zincirinin sürdüğünü doğruluyor.
- Ancak üç uzun run'ın final publish adımı başarısız oldu. Loglarda iki kök neden belirlendi:
  1. Eski run `49354000224`'te binary gzip ve aynı `pump_ws_scans.jsonl` yolundaki çakışma nedeniyle rebase conflict.
  2. Daha yeni run'larda `HANDOFF_DONE=true` iken checkpoint dosyası bilerek stage edilmedi; fakat scanner workspace'inde bu dosya unstaged değişiklik olarak kaldı. `git rebase origin/$BRANCH` bu yüzden `cannot rebase: You have unstaged changes` hatası verdi.
- Sonuç: checkpoint handoff commit'leri başarılı ve uzun scanner job'ları çalışmış; fakat run bazlı scan/summary/signal raporları eski sabit dosya yollarına güvenilir biçimde yayımlanamamış. Branch'teki `paper-results/pump_ws_summary.json` ve `pump_ws_scans.jsonl` hâlâ 2026-12-13 tarihli eski raporu gösteriyor. Eski rapordaki `ready_symbols=0` ve `signals_detected=0` güncel 15–16 Aralık koşularına ait değildir; güncel canlı sinyal sayısı şu anda yayımlanmış rapordan doğrulanamıyor.
- Bu nedenle şu anki uzun run `49605668230` için sinyal bulundu/ bulunmadı şeklinde piyasa sonucu açıklanmayacak. Job devam ediyor; canlı log endpoint'i çalışma sırasında indirilebilir değil. 1080 ardışık mum eşiğine erişim de henüz teyit edilmedi.
- Düzeltme: final publish adımı yeniden tasarlandı. Scanner workspace'inde rebase yapılmayacak; her run kendi `paper-results/runs/<GITHUB_RUN_ID>/` klasörüne ayrı `pump_ws_summary.json`, `pump_ws_scans.jsonl`, `pump_ws_signals.jsonl` ve handoff yapılmayan koşulda candle dosyasını yayımlayacak. Yayın detached worktree'de, branch'in güncel HEAD'inden yapılacak; aynı anda başka run commit atarsa 5 defaya kadar fetch/reset/push retry uygulanacak. Böylece aynı sabit dosya yollarındaki binary/JSONL yarışları ve unstaged scanner dosyası nedeniyle rebase hatası ortadan kaldırılacak.
- Workflow düzeltme commit'leri: `3d2412b58e6dd20c279013a2a3d8c36700a8546f` (run-isolated publish tasarımı), `85f31a75dbb41592173482661270c161813f86a7` (staging dizini düzeltmesi). Bu güncel workflow, zaten çalışan `49605668230` run'ının snapshot'ını değiştirmez; sonraki dispatch edilen run yeni sürümü kullanacak. Workflow dosyasına push gelmesi scanner koşusunu otomatik başlatmayacak; yalnızca `workflow_dispatch` zinciri kullanılacak.
- PUMP32 kuralı aynı kaldı: 12h return >=1.15%, 3h return < 0.5×12h return, 18h dipten toparlanma >=3%; sinyal için 1080 ardışık kapanmış 1m mum gerekir. Eşik değişikliği, sentetik mum, otomatik emir veya MEAFLOW ana sürümünde değişiklik yapılmadı.


### 10.214.92 ek kontrol — run-isolated publish düzeltmesi öncesi aktif oturum (2026-12-16)

- GitHub Actions run listesi yeniden kontrol edildi. Run `49605668230` hâlâ `workflow_dispatch` olayıyla çalışıyor; head SHA `acde2a2adc10a0db914a24e1e9fa162f583a2d4e`. Ana `websocket-signal-scan` job'ında checkout, Python 3.12 ve websockets kurulumu başarılı; `Run scanner and overlap the next runner before timeout` adımı `in_progress`, final publish adımı henüz başlamamış.
- Son commit'lerdeki yeni workflow sürümü `fd085ad1f34b6823ad966fccd17c68bc3df8c996`; ancak bu aktif run eski workflow snapshot'ıyla başladığı için yeni run-izole yayın kodunu test etmiyor. Run listesinde henüz bu yeni sürümle başlamış bir sonraki `workflow_dispatch` run görünmüyor. Beklenen handoff zamanı, mevcut 359 dakikalık run'ın 3 dakika öncesidir.
- Yeni workflow dosyası doğrudan incelendi: final publish scanner workspace'inde rebase yapmıyor; `paper-results/runs/<run_id>/` klasörüne detached worktree üzerinden yayınlıyor ve push yarışı için 5 retry uyguluyor. Fakat bu kodun başarılı olduğu henüz canlı bir run ile kanıtlanmış değil.
- Scanner kaynak kodu da tekrar incelendi. `HORIZON=1080`; sinyal yalnızca 1080 ardışık kapanmış 1m mum varsa hesaplanıyor. 12h ve 3h getiriler sırasıyla 720 ve 180 mum geriye bakıyor; 18h dip toparlanması 1080 mumun low değerleri üzerinden hesaplanıyor. Herhangi bir +60.000 ms süreklilik boşluğunda sembol tamponu sıfırlanıyor; sentetik mum üretilmiyor.
- Job log endpoint'i çalışma devam ederken erişilebilir bir log döndürmedi; bu nedenle `STATE_RESTORED`, heartbeat tampon uzunlukları, gap sayısı ve sinyal sayısı bu kontrolde doğrulanamadı. Branch'teki sabit `paper-results/pump_ws_summary.json` dosyası hâlâ 2026-12-13 tarihli; güncel koşunun sonucu olarak kullanılmayacak.
- Sonuç: şu anda doğrulanmış yeni PUMP32 sinyali veya 1080 muma ulaşmış sembol sayısı açıklanamıyor. Bir sonraki zorunlu kontrol, yeni dispatch run'ının güncel workflow SHA'sını kullanması, `STATE_RESTORED` ile önceki checkpoint'i devralması ve finalde `RUN_ARTIFACTS_PUBLISHED` üretmesidir. PUMP32 eşikleri, aynı branch kuralı, signal-only çalışma ve MEAFLOW koruması değişmedi.


### 10.214.93 — run-isolated raporlamanın doğrulanması ve 18h veri sürekliliği engeli (2026-12-16 12:50 UTC)

- Actions listesi: `49727571248` (workflow_dispatch, 2026-12-16 05:34:41 UTC) tamamlandı ve workflow sonucu success. `Publish run-isolated scanner records` adımı success; run-specific klasörüne summary ve scans dosyaları yazıldı. Böylece 10.214.92'de eklenen ayrı klasörlü yayın mekanizması ilk kez gerçek uzun oturumda doğrulandı.
- Run `49727571248` summary: 359 dakika, 20 sembol, 638.629 WS mesajı, 7.180 kapanmış kline, `ready_symbols=0`, `signals_detected=0`, `gap_events=153`. Final buffer uzunlukları çoğu sembolde 359; BTWUSDT 715. En yüksek buffer 715; 1080'e ulaşan sembol yok. Bu run için sinyal JSONL dosyası üretilmemiş; summary sinyal sayısı 0.
- Önceki tamamlanmış run `49675731903` summary: 359 dakika, 20 sembol, 570.996 WS mesajı, 7.180 kapanmış kline, `ready_symbols=1`, `signals_detected=0`, `gap_events=134`. `EDENUSDT` final buffer 1082 mumla 1080 eşiğine ulaştı; diğer sembollerin çoğu 359 mumda kaldı. Son scan heartbeat'lerinde de `ready_symbols=1`, `max_buffer=1082` doğrulandı. Bu, 18h tampon eşiğinin en az bir sembolde elde edilebildiğini kanıtlıyor; fakat PUMP32 sinyal koşulları o oturumda tetiklenmedi.
- Ardışık oturumlar arasında süreklilik hâlâ istikrarlı değil: bir oturumda EDENUSDT 1082 muma ulaşmışken sonraki oturumda ready_symbols yeniden 0'a düşmüş ve 153 gap reset kaydedilmiş. Bu nedenle run-isolated raporlama sorunu çözülmüş olsa da ana veri sürekliliği engeli çözülmüş değildir.
- Yeni aktif run `49786471038` (workflow_dispatch, 2026-12-16 11:31:04 UTC) güncel workflow ile çalışıyor; checkout, Python ve WebSocket kurulum adımları başarılı; scanner/handoff adımı `in_progress`. 12:50 UTC kontrolünde canlı job log arşivi henüz indirilebilir olmadığından bu run için `STATE_RESTORED`, güncel ready_symbols veya sinyal sayısı doğrulanamadı.
- Ayrım: run-isolated artifact publish artık çalışıyor; PUMP32 performans testi ise henüz sonuç üretmedi. 0 sinyal, kuralın başarısız olduğu anlamına gelmez; 1080 mum koşuluna yeterli sembol/oturumda istikrarlı erişilemedi. PUMP32 eşikleri değiştirilmedi; sentetik mum yok; otomatik emir yok; MEAFLOW ana sürümüne dokunulmadı.


### 10.214.94 — 16 Aralık 2026 15:07 UTC kontrolü ve gap-reset kod incelemesi

- Run `49786471038` hâlâ `workflow_dispatch` oturumu olarak çalışıyor. Job `153382729162`; checkout, Python 3.12 ve websockets kurulumu başarılı; scanner/handoff adımı `in_progress`, run-isolated publish adımı henüz başlamadı. Canlı job log arşivi GitHub API'den bu kontrol sırasında 404/BlobNotFound döndürdüğü için bu oturumun `STATE_RESTORED`, heartbeat, `ready_symbols`, gap ve sinyal sayıları doğrulanamadı.
- Önceki tamamlanan oturumların sayıları değişmedi: `49675731903` = 1 hazır sembol, 0 sinyal, 134 gap; `49727571248` = 0 hazır sembol, 0 sinyal, 153 gap. İkinci run için run-specific rapor yayınlama başarılıdır.
- Scanner kodunun gap kontrolünde yeni bir teşhis adayı görüldü: `prev` mevcutken her `op != prev + 60000` durumu doğrudan `CANDLE_GAP_RESET` üretiyor ve buffer'ı siliyor. Aynı kapanmış mumun yinelenen/tekrar gelen mesajı (`op == prev`) veya daha eski zaman damgalı geç gelen mesaj da bu koşula giriyor; bunlar gerçek eksik dakika olmayabilir. Kod, bu durumları gerçek ileri zaman boşluğundan ayırmıyor.
- Bu yalnızca kod incelemesinden çıkan hipotezdir; 134/153 olayın gerçekten duplicate veya out-of-order mesaj olup olmadığı henüz kanıtlanmadı. Mevcut checkpoint içindeki ayrıntılı `gap_events` alanı (önceki ve gelen open timestamp) incelenerek sınıflandırılmalı. Bu sınıflandırma yapılmadan reset mantığı değiştirilmedi; PUMP32 eşikleri ve 1080 ardışık mum şartı korunuyor.
- Sonraki adım: aktif run `49786471038` handoff/final publish aşamasına ulaştığında yeni checkpoint ve run-specific raporları incelemek; gap olaylarını `current_open_ms - previous_open_ms` farkına göre gerçek ileri boşluk, yinelenen mum ve geriye düşen mesaj olarak ayırmak. Yalnızca kanıtlanmış duplicate/out-of-order davranış varsa güvenli idempotent işleme düzeltmesi yapmak. Tek sembollü continuity testi, gerekirse ayrı altyapı teşhisi olarak kullanılacak; performans testi sayılmayacak.
- Şu an doğrulanmış yeni PUMP32 sinyali yok. 0 sinyal, yeterli ve kesintisiz 1080 mum şartı oluşmadıkça strateji performansı hakkında hüküm değildir. Signal-only; emir yok; MEAFLOW ana sürümüne dokunulmadı; aynı PUMP dalı kullanılıyor.


## 10.214.95 — 16 Aralık 2026 18:53 UTC canlı tarama kontrolü

- Run `49786471038` tamamlandı: workflow ve run-isolated publish başarılı. 359 dakika, 20 sembol, 721.538 WebSocket mesajı, 7.180 kapanmış kline; `ready_symbols=0`, `signals_detected=0`, `gap_events=172`. Final tamponlar çoğu sembolde 359 mum; POWERUSDT 716 mum. 1080 ardışık mum eşiğine ulaşan sembol yok. Sinyal JSONL dosyası bulunmuyor.
- Run-specific heartbeat kayıtlarının son bölümü 2026-12-16 17:30 UTC'de `ready_symbols=0`, `max_buffer=715`, `min_buffer=358`, `gap_events=172` gösteriyor. Bu oturum, önceki oturuma göre gap sayısını 153'ten 172'ye çıkardı; dolayısıyla continuity sorunu devam ediyor.
- Yeni run `49859289756`, 2026-12-16 17:27:20 UTC'de `workflow_dispatch` ile başladı ve 18:53 UTC kontrolünde `in_progress`. Job `153639430632`; checkout, Python 3.12 ve WebSocket istemcisi kurulumu başarılı; scanner/handoff adımı çalışıyor. Aktif job log arşivi yine 404/BlobNotFound döndürdüğünden `STATE_RESTORED`, heartbeat ve canlı sinyal durumu doğrulanamadı.
- Önceki run `49786471038` için özet ve tarama kayıtları run-specific klasöründe yayımlandı; sinyal dosyası 404 olduğundan bu koşuda sinyal kaydı yok. Raporlama altyapısı çalışıyor; performans testi ise 1080 mum hazır sembol oluşmadığı için hâlâ değerlendirilebilir örnek üretmedi.
- Gap nedenini açıklamak için önceki kayıtta belirtilen duplicate/out-of-order hipotezi henüz kanıtlanmadı. Checkpoint gzip içeriği bu kontrol sırasında kullanılabilir metne dönüştürülemedi; bu nedenle 172 olayın timestamp farklarına dayalı sınıflandırması yapılamadı. Scanner reset mantığına müdahale edilmedi.
- Sonraki adım: `49859289756` tamamlandığında run-specific summary/scans/checkpoint'i incelemek; özellikle buffer'ın önceki handoff'tan devam edip etmediğini ve gap artışını doğrulamak. Duplicate/out-of-order olayları kanıtlanmadan reset davranışı değiştirilmeyecek. PUMP32 eşikleri ve 1080 ardışık mum şartı korunuyor; sentetik mum yok; otomatik emir yok; aynı PUMP dalı kullanılıyor.


## 10.214.96 — 17 Aralık 2026 09:25 UTC PUMP32 canlı tarama kontrolü

- GitHub Actions run listesinde en yeni run `49982810816` (run #38), aynı branch `research/pump14-microstructure-sample` üzerinde `workflow_dispatch` ile 2026-12-17 05:20:06 UTC'de başladı ve 09:25 UTC kontrolünde `in_progress`. Ana job `154067706711` çalışıyor; yinelenen-bootstrap iptal job'ı `skipped`. Aktif job log arşivi bu kontrolde BlobNotFound/404 verdi; dolayısıyla bu run'ın anlık heartbeat, restore, buffer ve sinyal verileri doğrulanamadı. Henüz run-specific summary/scans dosyası yayımlanmamış.
- En son tamamlanan run `49931015487` (run #37), workflow ve run-isolated publish başarılı. Summary: 359 dakika, 20 sembol, 604.533 WS mesajı, 7.180 kapanmış kline, `ready_symbols=0`, `signals_detected=0`, `gap_events=210`. Final tamponların 19'u 359 mum, DOGEUSDT 715 mum; hiçbiri 1080 ardışık mum şartına ulaşmadı. Sinyal JSONL dosyası oluşmamış.
- Run #37 son heartbeat (2026-12-17 05:22 UTC): `ready_symbols=0`, `max_buffer=714`, `min_buffer=358`, `gap_events=210`. Önceki run'da gap 172 idi; bu run'da 210'a yükseldi. Bu, 18 saatlik süreklilik engelinin hâlâ çözülemediğini gösteriyor; stratejinin performansı hakkında sonuç çıkarılamaz.
- Run #37'de run-specific rapor yayımlama başarılı; run #38'in canlı logları henüz indirilemiyor. Gap olaylarının duplicate/out-of-order kaynaklı olup olmadığına dair timestamp sınıflandırması hâlâ yok; reset mantığına müdahale edilmedi.
- PUMP32 eşikleri ve 1080 ardışık kapanmış 1m mum koşulu aynen korundu: 12h >=1.15%, 3h < 0.5×12h, 18h dipten toparlanma >=3%. Sentetik mum yok, otomatik emir yok, yalnızca sinyal taraması. MEAFLOW ana sürümüne dokunulmadı; yeni branch açılmadı.
- Sonraki adım: run `49982810816` için tamamlanma/handoff ve run-specific raporları yeniden kontrol etmek; canlı loglar erişilebilir olduğunda checkpoint restore ve heartbeat verisini doğrulamak. Sinyal üretilirse entry/target/stop ve 48h hedef takibi yapılacak.


## 10.214.97 — 18 Aralık 2026 23:02 UTC PUMP32 durum kontrolü

- Branch `research/pump14-microstructure-sample` Actions listesinde en yeni tarama run `50110749788` (#40), 2026-12-17 17:12:31 UTC'de başladı ve 18 Aralık 2026 23:02 UTC kontrolünde `in_progress`. Ana job `154506780117` çalışıyor; yinelenen-bootstrap job'ı skipped. Aktif job log arşivi BlobNotFound/404 verdi; canlı heartbeat, restore ve sinyal sayısı doğrulanamadı. Run-specific summary dosyası henüz bulunamadı.
- Son tamamlanan run `50040192816` (#39), 359 dakika, 20 sembol, 720.875 WS mesajı, 7.180 kapanmış kline, `ready_symbols=0`, `signals_detected=0`, `gap_events=248`. BTCUSDT final buffer 715 mum, diğer sembollerin çoğu 359; 1080 ardışık mum şartına ulaşan sembol yok. Son heartbeat 17:15 UTC'de `ready_symbols=0`, `max_buffer=715`, `min_buffer=358`, gap 248.
- Önceki tamamlanan run `49982810816` (#38): 359 dakika, 20 sembol, 610.457 WS mesajı, 7.180 kapanmış kline, `ready_symbols=0`, 0 sinyal, 229 gap. XRPUSDT 716 mum; diğerleri çoğunlukla 359. 1080'e ulaşan sembol yok.
- Gap/reset sayısı son iki koşuda 229 ve 248'e çıktı; süreklilik engeli devam ediyor. Duplicate/out-of-order mesajların bu gap'lere neden olduğu hipotezi timestamp olay kayıtlarıyla doğrulanmadı. Reset koduna müdahale edilmedi.
- Run-specific raporlama iki son tamamlanmış run için başarılı; PUMP32 strateji performans testi hâlâ örnek üretemedi. 0 sinyal, kuralların başarısızlığı olarak yorumlanamaz; 1080 mum şartına erişilmedi.
- PUMP32 eşikleri sabit: 12h return >=1.15%, 3h return <0.5×12h return, 18h dipten toparlanma >=3%; 1080 ardışık kapanmış 1m mum. Sentetik mum yok, otomatik emir yok, aynı PUMP dalı, MEAFLOW ana sürümüne dokunulmadı.
- Sonraki adım: run `50110749788` tamamlanınca run-specific summary/scans/checkpoint'i incelemek; 1080 sürekliliği ve gap olaylarının kaynağına ilişkin kanıt aramak. Sinyal çıkarsa entry/target/stop ve 48 saatlik sonuç takibi yapılacak.


## 10.214.98 — 18 Aralık 2026 23:08 UTC alternatif 18h veri kaynağı araştırması

- PUMP32 Binance canlı taraması run `50110749788` (#40) aynı branch üzerinde hâlâ `in_progress`; scanner/handoff adımı çalışıyor. Aktif job log arşivi 404/BlobNotFound verdiği için anlık buffer/sinyal sayısı doğrulanamıyor. Run #39'un son doğrulanmış sonucu değişmedi: 359 dakika, 20 sembol, 7.180 kapanmış kline, 248 gap, 0 hazır sembol, 0 sinyal.
- Binance USD-M REST için GitHub runner üzerinden `fapi.binance.com` tekrar 451 döndürdü. `fapi1/2/3.binance.com` adresleri kullanılabilir JSON yanıtı vermedi. Bybit linear kline REST de GitHub runner'dan 403 döndürdü; bu kaynak şimdilik reddedildi.
- İki farklı Binance veri kaynağı erişim testini geçti:
  1. Resmî Binance Public Data `data.binance.vision`: BTCUSDT USD-M 1m günlük ZIP indirildi; HTTP 200, ZIP geçerli, 1.441 CSV satırı (başlık + 1.440 mum). Bu arşiv tamamlanmış günler için kullanılabilir; güncel günün son dakikalarını tek başına sağlamaz.
  2. CryptoHFTData `binance_futures` saatlik trades Parquet: BTCUSDT 2026-12-17 21:00 UTC dosyası HTTP 200 ile indirildi; 905.613 bayt ve Parquet magic doğrulandı. Dokümantasyon saatlik dosyaların kapanıştan yaklaşık 15 dakika sonra yayımlandığını belirtiyor.
- Bu kaynakları karıştırmadan, aynı Binance Futures işlem kayıtlarından OHLC mumları üretme olasılığı inceleniyor. Gerçek işlem olmayan `NA` kayıtları hariç tutulmalı; her dakika için gerçek işlem bulunmalı; 1.080 dakika eksiksiz ve sıralı değilse sembol seed'i reddedilmeli. Canlı WebSocket ile örtüşme/son dakika devamlılığı ayrıca kanıtlanmalı. Boş dakikaya sentetik mum eklenmeyecek.
- 18 saatlik (1.080 dakika) Binance Futures trade arşivini Parquet'ten okuyup dakika kapsamasını ölçen probe eklendi. Run `50180013076` (#5) 23:08 UTC itibarıyla çalışıyor; pyarrow kurulumu tamamlandı, 18 saatlik dosya/continuity testi sürüyor. Sonuç henüz doğrulanmadı.
- Probe dosyaları aynı PUMP dalına eklendi: `research/pump32_history_source_probe.py` ve `.github/workflows/pump32-history-source-probe.yml`. Bu yalnızca kaynak/altyapı teşhisidir; PUMP32 Binance scanner kodu ve eşikleri değiştirilmedi, yeni dal açılmadı.
- Sonraki adım: 18h Parquet probe sonucunu almak; 1.080 dakika kapsaması ve son saatin gecikmesi doğrulanırsa aynı Binance trade verisinden tarihsel mum seed'i üretip canlı WS tamponuyla kesintisiz birleştiren ayrı bir PUMP32 scanner varyantını aynı dalda çalıştırmak. Başarısızsa sembolü seed'e hazır saymamak.
- Şu ana kadar doğrulanmış yeni PUMP32 sinyali yok. Veri kaynağı probe sonucu, sinyal/strateji performansı olarak raporlanmayacak.


## 10.214.99 — 18 Aralık 2026 23:09 UTC BTCUSDT 18h trade arşivi continuity sonucu

- Run `50180013076` (#5) başarıyla tamamlandı. CryptoHFTData'dan BTCUSDT Binance Futures için 18 ardışık saatlik Parquet dosyası indirildi ve pyarrow ile okundu.
- Ölçüm: 18/18 dosya indirildi; toplam 30.718.409 bayt; 4.831.703 geçerli trade satırı; 1.080 ayrı dakika kovası bulundu. Dakika kovaları eksiksiz ve ardışık: `contiguous_1080=true`. Pencere 2026-12-17 04:00–21:59 UTC.
- Bu, Binance Futures trade arşivinden BTCUSDT için gerçek işlemler kullanılarak 18 saatlik 1m OHLC serisinin üretilebileceğine dair ilk olumlu veri-kapsama kanıtıdır. Hiçbir boş dakikaya sentetik mum eklenmedi.
- Önemli sınırlama: test anında son arşiv dakikası 21:59 UTC, güncel saate göre yaklaşık 68 dakika gerideydi. CryptoHFTData saatlik dosyaları gecikmeli yayımlandığı için bu 18h blok tek başına canlı akışa anında bağlanamaz. Çözüm tasarımı: WebSocket'i önce başlatıp canlı mumları tamponlamak; ilgili saatlik trade dosyası yayımlandığında arşiv OHLC'yi canlı tamponla örtüştürerek doğrulamak; sonrasında yalnızca ardışık zaman damgaları olan birleştirilmiş pencereyi kabul etmek.
- Aynı run'da Binance USD-M REST 451, Bybit REST 403 ve alternatif fapi hostları başarısız kaldı. Binance Vision günlük arşivi erişilebilir; fakat tamamlanmış günler için olduğundan tek başına güncel pencereyi tamamlamıyor.
- Ek doğrulama başlatıldı: `research/pump32_history_source_probe.py` artık CryptoHFTData trade'lerinden yeniden kurulan 60 dakikalık OHLC'yi aynı gün/saatin resmî Binance Vision USD-M 1m kline arşiviyle birebir karşılaştıracak. Bu testin yeni Actions run'ı henüz sonuçlanmadı.
- PUMP32 Binance canlı scanner run `50110749788` (#40) 6 saatlik sınır öncesi handoff yaptı; sonraki run `50180107712` (#41) başladı. Aktif job logları bu kontrolde okunamadı. Run #40'ın sonuç summary'si henüz alınmadı; yeni bir doğrulanmış sinyal bildirilmedi.
- Sonraki adım: OHLC karşılaştırmasında 60/60 dakika birebir eşleşme aranacak. Eşleşme ve 20 sembollük dosya erişimi doğrulanırsa, aynı branch içinde ayrı bir CryptoHFTData-backfill + Binance-WebSocket scanner varyantı hazırlanacak. Bu varyant mevcut Binance scanner'ı silmeyecek; PUMP32 eşikleri, 1080 mum şartı ve signal-only ilkesi aynı kalacak.


## 10.215.0 — 18 Aralık 2026 23:10 UTC Binance trade→OHLC doğrulaması

- Run `50180215794` (#6) başarıyla tamamlandı; rapor artifact'i `17174068304` olarak yüklendi.
- 18 saatlik BTCUSDT Binance Futures trade arşivi sonucu tekrar doğrulandı: 18 saatlik 18 Parquet dosyası, 30.718.409 bayt, 4.831.703 geçerli işlem satırı, 1.080 dakika kovası ve `contiguous_1080=true`.
- En önemli kontrol: CryptoHFTData trade satırlarından oluşturulan OHLC, Binance Public Data'nın aynı gün/saat BTCUSDT USD-M 1m resmî kline arşiviyle karşılaştırıldı. 60 resmî dakika, 60/60 birebir OHLC eşleşmesi; 0 mismatch. Trade arşivinde 61 dakika kovası vardı; karşılaştırılan resmî saat aralığında tam 60 dakika eşleşti.
- Bu sonuç, aynı Binance Futures işlem kayıtlarından gerçek 1m OHLC üretilebildiğini ve örnek saat için resmî Binance kline değerleriyle birebir örtüştüğünü kanıtlıyor. Ancak güncel pencere hâlâ yaklaşık 70 dakika geride; saatlik veri yayımlama gecikmesi nedeniyle bu arşiv tek başına canlıya anında bağlanmıyor.
- Yeni scanner tasarımı: önce Binance WebSocket'e bağlanıp kapanan mumları canlı tamponda tutmak; başlatıldığı saatin CryptoHFTData trade dosyası yayımlanana kadar akışı kesmeden beklemek; sonra 18 saatlik 1.080 dakikayı aynı Binance trade arşivinden oluşturmak; yayımlanan saat ile canlı WS'nin örtüştüğü dakikalarda OHLC'yi karşılaştırmak; yalnızca eşleşme ve tam +60.000 ms devamlılık doğrulanırsa tarihsel ve canlı tamponu birleştirmek. Eksik dakikada sembol reddedilecek; sentetik mum yok.
- Bu scanner ayrı bir PUMP32 altyapı varyantı olarak aynı branch'te geliştirilecek; mevcut Binance WS scanner korunacak. PUMP32 eşikleri ve signal-only çalışma değişmeyecek.
- Diğer semboller için 18h dosya kapsaması ve canlı overlap henüz test edilmedi. Yeni varyantın ilk koşusu bu nedenle altyapı/validasyon testi sayılacak; sinyal performansı ancak gerçek sinyaller üretildiğinde raporlanacak.


## 10.215.1 — 18 Aralık 2026 23:14 UTC CryptoHFTData backfill scanner devreye alındı

- Eski Binance-only PUMP32 run `50110749788` (#40) tamamlandı. Sonuç: 359 dakika, 20 sembol, 569.330 WS mesajı, 7.180 kapanmış 1m kline, `ready_symbols=0`, 0 sinyal, 267 gap. Final tamponlar BTC/ETH dahil çoğunlukla 359; SOLUSDT 715. 1080 ardışık mum şartına erişen sembol yok. Run-specific summary ve scans dosyaları yayımlandı; signal JSONL oluşmadı.
- Sonraki eski Binance-only run `50180107712` (#41) hâlâ `in_progress`; aktif log arşivi okunamadığından anlık sinyal/ready sayısı doğrulanamıyor.
- Ayrı çözüm olarak `research/pump32_cryptohft_backfill_scanner.py` ve `.github/workflows/pump32-cryptohft-backfill.yml` eklendi. Bu varyant mevcut Binance-only scanner'ı değiştirmiyor. Tarihsel 18h veriyi CryptoHFTData Binance Futures trades Parquet dosyalarından oluşturuyor; Binance market WebSocket'e önce bağlanıp canlı 1m mumları tamponluyor; saatlik dosya yayımlandığında 18h geçmişi kurup örtüşen canlı mumlarda OHLC eşitliği arıyor. Her sembolde 1.080 gerçek dakika, eksiksiz zaman dizisi ve canlı overlap şartları sağlanmadan sinyal üretmiyor.
- Kodun Python derleme kontrolü GitHub Actions üzerinde geçti. İlk hatalı workflow denemesi `50180722454`, YAML expression kaçışından dolayı DURATION değerini `\120` olarak geçirdi ve scanner başlamadan başarısız oldu; workflow düzeltildi. Ardından oluşan üç yinelenen push bootstrap run'ı yeni `Cancel duplicate push-triggered bootstraps` adımıyla iptal edildi. Yalnızca güncel run `50180929423` (#1) aktif bırakıldı.
- Yeni CryptoHFTData scanner run `50180929423`, 2026-12-17 23:13:42 UTC'de başladı; checkout, bağımlılık kurulumu ve `py_compile` başarılı; ana scanner adımı `in_progress`. Başlangıç saati 23:00 UTC arşiv dosyasını bekliyor. Bu saatlik dosya yaklaşık 00:15 UTC'de yayımlandığında 18h tarihsel seed indirilecek; canlı WS tamponuyla overlap karşılaştırması yapılacak. Bu nedenle henüz hazır sembol/sinyal sonucu yok.
- Yeni workflow her 6 saatlik runner'ın bitimine 100 dakika kala sonraki runner'ı başlatacak; sonraki runner tarihsel seed'i bağımsız olarak yeniden kuracak. Böylece 18 saatlik geçmiş için 18 saat beklenmesi gerekmeyecek; geçici arşiv gecikmesi sırasında mevcut runner çalışmaya devam edecek.
- PUMP32 kuralları değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; 1080 ardışık 1m mum. Otomatik emir yok, sentetik mum yok, MEAFLOW ana sürümüne müdahale yok, yeni branch yok.
- Sonraki adım: run `50180929423` için arşiv sentinel'inin erişilebilir olmasını beklemek; 20 sembolün dosya/1080 dakika/overlap sonuçlarını tek tek doğrulamak. Başarısız semboller reddedilecek; yalnızca ready semboller PUMP32 sinyal koşullarına girecek.


## 10.215.2 — 18 Aralık 2026 20:10 UTC PUMP32 canlı durum ve ilk CryptoHFTData sinyalleri

- En yeni eski Binance-only WS run `50343950381` (#?) 16:58:08 UTC'de başladı ve 20:10 UTC kontrolünde `in_progress`; job `155303550639`, scanner/handoff adımı çalışıyor. Aktif log URL'si yine BlobNotFound/404; bu nedenle canlı buffer ve sinyal sayısı doğrulanamıyor.
- Yeni CryptoHFTData backfill run `50342731244` 16:51:37 UTC'de başladı ve 20:10 UTC'de `in_progress`. Checkout, Python, pyarrow/numpy/websockets bağımlılıkları ve `py_compile` başarılı; ana scanner adımı çalışıyor. Aktif log arşivi BlobNotFound/404 ve henüz artifact oluşmadı; bu run'ın bootstrap/ready/sinyal sonucu doğrulanamıyor.
- Önceki CryptoHFTData run `50295933061` 12:32:17 UTC'de başladı, 18:32:37 UTC'de handoff nedeniyle iptal edildi; run-specific scan dosyası yayımlandı. 13:14:13 UTC heartbeat'inde 20 sembolün 12'si 1080 mumla hazır, 0 gap, 0 sinyal görünüyordu. Bir sonraki 13:15:13 UTC heartbeat'inde 12 gap olayı oluşmuş, ready sembol sayısı 0'a düşmüş ve buffer'lar 1 muma resetlenmiş. Sonrasında buffer'lar yeniden büyümüş; koşu kesildiğinde 318 civarı mumda kalmış. Summary dosyası yok, dolayısıyla sembol bazında hangi 12 sembolün resetlendiği ve tam nedenleri kesinleştirilemedi. Bu, alternatif kaynakla 18h bootstrap'in çalışabildiğini gösteriyor; fakat bootstrap sonrası canlı devamlılık sorunu hâlâ çözülmüş değil.
- Önceki CryptoHFTData run `50254709132` sinyal JSONL'inde 7 PUMP32 alarmı yayımladı. Yedisi de aynı BLESSUSDT hareketinin ardışık dakikaları (2026-12-18 09:00–09:06 UTC); girişler 0.010648–0.010903 USDT, +20% hedefler 0.0127776–0.0130836 USDT, stoplar -10%. Hepsi `UNVALIDATED`; 48 saatlik sonuç penceresi henüz tamamlanmadı. Bunlar 7 bağımsız fırsat değil, tek BLESSUSDT alarm epizodunun 7 ardışık dakika kaydı. Bu nedenle başarı oranı/gerçek sinyal adedi olarak sayılmayacak; dedup/episode mantığı eklenmeden alarm sayısı şişebilir.
- Bu 7 alarmın hedef/stop sonucu henüz teyit edilmedi. İlk alarm 09:00 UTC'de 0.010903 giriş, 0.0130836 hedef, 0.0098127 stop; son alarm 09:06 UTC'de 0.010690 giriş, 0.012828 hedef, 0.009621 stop. 48h değerlendirme süresi dolmadan "başarılı" olarak sınıflandırılmayacak.
- Eski Binance-only run `50281559484` 359 dakika tamamlandı: 684.535 WS mesajı, 7.180 kapanmış kline, 20 sembol, 326 gap, 0 ready, 0 sinyal. Böylece eski WS scanner hâlâ 1080 ardışık mum üretemiyor.
- Teknik teşhis: CryptoHFTData varyantı 12 sembolü 1080 mumla hazır hale getirebildi; hemen sonraki dakika 12 sembolün tamamında gap reset görülmesi, archive→live kuyruğu/son işlenen timestamp senkronizasyonunun ayrı bir hata adayı olduğunu gösteriyor. Kanıtlanmış değil; mevcut kodda reset davranışı henüz değiştirilmedi. Bir sonraki düzeltmede her sembol için bootstrap sonrası son işlenen dakika ile canlı kuyruğun güncel watermark'ı senkronize edilmeli; bootstrap öncesinden kuyrukta kalmış eski mesajlar atılmalı; gerçek ileri boşluklar yine resetlenmeli. Duplicate/out-of-order mesajlar gerçek gap sayılmamalı.
- PUMP32 eşikleri aynen korunuyor: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%, 1080 ardışık gerçek 1m mum. Sentetik mum yok; emir yok; MEAFLOW main'e dokunulmadı; yalnızca aynı PUMP branch'i kullanılıyor.


## 10.215.3 — 18 Aralık 2026 20:13 UTC PUMP32 queue senkronizasyonu ve alarm epizodu deduplikasyonu

- Canlı GitHub kontrolünde CryptoHFTData run `50342731244` ve Binance-only run `50343950381` hâlâ `in_progress`; her iki job'un log indirme isteği BlobNotFound/404 döndü. Bu nedenle bu iki koşunun o anki ready/sinyal sayısı doğrulanamadı. Run `50342731244` için run-specific summary/scans/signals dosyaları henüz branch üzerinde görünmüyordu.
- `research/pump32_cryptohft_backfill_scanner.py` üzerinde iki düzeltme yapıldı (commitler `b361a2e` ve `3cc20c2`):
  1. Bootstrap sırasında tarihsel arşiv + canlı tampon snapshot'ına zaten dahil edilmiş olan kuyruk mesajları, ilgili sembolün `last_processed` zaman damgasına göre atılıyor. Daha yeni kuyruk mesajları zaman damgasına göre sıralanarak korunuyor. Böylece bootstrap öncesi/eski mesajların seed'in arkasından tekrar işlenmesi engelleniyor; gerçek ileri zaman boşluğu kontrolü kaldırılmadı.
  2. PUMP32 koşulu art arda dakikalarda doğru kaldığında her dakika ayrı alarm üretmek yerine, sembol başına kesintisiz koşul epizodu başına tek alarm üretiliyor. Koşul false olduğunda epizot kapanıyor ve sonraki yeni epizot tekrar alarm üretebiliyor. Bu deduplikasyon şu an tek runner oturumu içinde geçerli; runner'lar arası kalıcı epizot state'i henüz eklenmedi.
- Yeni workflow run `50379228443` (CryptoHFTData backfill scanner) 20:12:35 UTC'de push ile `queued` oldu. Bu commit için Python derleme ve gerçek bootstrap/queue davranışı GitHub Actions üzerinde henüz sonuçlanmadı; düzeltme doğrulanmış/çözülmüş kabul edilmiyor.
- PUMP32 eşikleri ve 1.080 ardışık gerçek 1m mum şartı değiştirilmedi. Otomatik emir yok, sentetik mum yok, yalnızca aynı PUMP branch'i kullanıldı.
- Önceki 7 BLESSUSDT dakikalık alarm kaydı tek alarm epizodu olarak değerlendirilmeye devam ediyor; hiçbiri hedef/stop bakımından doğrulanmış başarı sayılmıyor.
- Sonraki adım: run `50379228443` derleme ve scanner başlangıç adımlarını kontrol etmek; bootstrap tamamlanırsa ready/gap/heartbeat değerlerini, sinyal epizot sayısını ve summary artifact'ini doğrulamak. Aktif loglar yine okunamazsa artifact/summary beklenmeden sonuç iddia edilmeyecek.


### 10.215.3 ek kontrol — 20:13 UTC
- Run `50379228443` artık `in_progress`. Checkout, Python kurulumu, bağımlılıklar ve `Compile scanner` adımı başarılı; ana scanner adımı çalışıyor.
- Job log endpoint'i bu kontrol sırasında yine BlobNotFound/404 verdi. Bu nedenle henüz bootstrap ready/gap/sinyal değerleri görülemiyor. Kod derleme kontrolü geçti; canlı davranış testi sürüyor.


## 10.215.4 — 19 Aralık 2026 09:59 UTC PUMP32 CryptoHFTData hata kök nedeni ve düzeltme

- Run `50382708063` (#CryptoHFTData) tamamlandı ve başarısız oldu. Summary: 20 sembolün 0'ı hazır, 0 sinyal. Sembol reddetme kayıtlarında çoğunlukla 1–3 eksik dakika vardı. İlk eksik timestamp `1797611460000` ve son eksik `1797618540000`; bunlar arşiv penceresinin henüz tamamlanmamış son saatine denk geliyor. Kod mevcut saati 18 saatlik tarihsel pencereye dahil ediyor ve bu saatin ilerideki dakikalarını da zorunlu sayıyordu. Dolayısıyla gerçek bir veri kaynağı eksikliği değil, arşiv penceresi sınırının yanlış seçilmesi bulundu.
- Kök neden düzeltildi: `target_hour_for_start()` artık yalnızca bir önceki tamamen kapanmış UTC saatini seçiyor. 18 saatlik seed, 18 tamamlanmış saatten (1.080 dakika) oluşacak; güncel kısmi saat seed'e girmeyecek, Binance WebSocket canlı devam kısmı olarak kullanılacak. Commit: `34c14e60a69142327bbd9965512b8f068c92ff0b`.
- Düzeltme sonrası otomatik GitHub Actions run `50473505222` 09:58:11 UTC'de `queued` oldu. Henüz sonuç yok; bu düzeltme ancak 1.080 gerçek dakika + en az 5 canlı overlap + arşiv sonrasındaki kesintisiz akış doğrulanırsa başarılı kabul edilecek.
- Binance-only run `50405643336` tamamlandı: 20 sembol, 592.311 WS mesajı, 7.180 kapanmış kline, 364 gap, 0 ready, 0 sinyal. Sembol tamponları 359 mumda kaldı (FIGHTUSDT 715); bu koşu 18 saatlik PUMP32 geçmişini oluşturamadı. Yeni aktif run `50445485922` 04:50:40 UTC'de başladı ve 09:59 UTC'de hâlâ `in_progress`; güncel log/summary henüz elde değil.
- CryptoHFTData testleri `50379228443` ve `50382708063` başarısız; önceki kuyruk senkronizasyonu/epizot deduplikasyonu derlendi fakat 1080 dakika bootstrap'a geçilemediği için canlı süreklilik düzeltmesi henüz doğrulanmadı.
- PUMP32 kuralları sabit: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%, 1.080 ardışık gerçek 1m mum. Sonuç: yeni doğrulanmış sinyal yok; önceki BLESSUSDT epizodu hâlâ başarı olarak sınıflandırılmıyor.


### 10.215.4 ek kontrol — 19 Aralık 2026 09:59 UTC
- Düzeltme sonrası run `50473505222` artık `in_progress`; checkout, Python kurulumu, bağımlılıklar ve `Compile scanner` başarılı. Ana scanner adımı çalışıyor.
- Aktif job log URL'si bu kontrolde BlobNotFound/404 verdi. Bootstrap sonucu henüz görünür değil; ready/sinyal sayısı hakkında iddia yok.


## 10.215.5 — 19 Aralık 2026 23:53 TRT PUMP32 canlı GitHub kontrolü

- Aynı PUMP branch'inde güncel Actions kontrolü: run `50512729429` (PUMP Binance WebSocket signal scanner) 16:43:40 UTC'de başladı ve 20:53:xx UTC kontrolünde hâlâ `in_progress`. Ana `websocket-signal-scan` adımı çalışıyor; checkout, Python kurulumu ve WebSocket bağımlılık adımları başarılı. Aktif job log indirme endpoint'i BlobNotFound/404 verdiği için bu koşunun o anki heartbeat/ready/sinyal değerleri doğrulanamadı.
- Önceki tamamlanmış run `50478016858` 16:46:42 UTC'de başarıyla kapandı; ancak bu yalnızca workflow/çıktı yayınlama başarısıdır, strateji başarısı değildir. Run summary: 20 sembol, 495.911 WS mesajı, 7.180 kapanmış 1m kline, 402 gap olayı, 0 ready symbol, 0 sinyal. Buffer'ların çoğu 359 mumda kaldı; ZECUSDT 716 mumda. 1.080 ardışık mum şartını karşılayan sembol yok.
- Run `50478016858` için sinyal JSONL dosyası bulunmadı; bu, summary'deki `signals_detected: 0` ile uyumlu. Scan JSONL heartbeat'leri boyunca `ready_symbols: 0` ve `signals_session: 0` kaldı.
- Run `50512729429` mevcut kontrolde devam ediyor. Bu nedenle PUMP32 için yeni doğrulanmış sinyal yok; önceki BLESSUSDT alarm epizodu hedef/stop sonucu doğrulanmadıkça başarı sayılmayacak.
- Önemli ayrım: Son iki görünen run, Binance-only WebSocket workflow'u. CryptoHFTData backfill workflow'unun bu son kontrol penceresinde yeni tamamlanmış başarılı run/çıktısı görünmedi. Binance-only yolun 18h tamponu kuramama sorunu devam ediyor; PUMP32 eşikleri değiştirilmedi.
- Sonraki kontrol: `50512729429` run summary/scans/signals dosyaları yayımlandığında 1.080 mum, gap, ready ve sinyal değerlerini kontrol et; aktif loglar yine 404 ise yalnızca yayımlanmış dosyalara dayanarak raporla. 


## 10.215.6 — 20 Aralık 2026 09:20 UTC PUMP32 ikinci tarihsel kaynak fallback düzeltmesi ve yeni test

- Tamamlanan Binance-only run `50549103132` (#49) için summary/artifact doğrulandı: 20 sembol, 464.918 WS mesajı, 7.180 kapanmış mum, 440 gap olayı, 0 ready symbol, 0 sinyal. Sinyal JSONL yok.
- Run `50549103132` başlangıç logunda `STATE_RESTORED` açıkça görüldü: checkpoint 20 sembol için 356–357 mumla geri yüklendi. İlk yeni kapalı mumlarda 20 sembolün tamamında 1 dakikalık ileri boşluk saptanıp buffer resetlendi. Böylece runner handoff sırasında checkpoint ile sonraki canlı mum arasında ortak bir dakikalık boşluk oluştuğu kanıtlandı; bu run'da 18 saat geçmiş devam ettirilemedi. Eksik dakikayı uydurarak geçmek yasak; Binance-only yol başarısız.
- CryptoHFTData run `50473505222` artifact'i indirildi ve içindeki summary okundu. 20 sembolün 0'ı hazır, 0 sinyal; 20 sembolün tamamında aynı tarihsel arşiv dakika boşlukları vardı. Örnek ortak eksik timestamp'ler: `1797611460000` = 2026-12-18 16:31 UTC ve `1797618540000` = 2026-12-18 18:29 UTC. Bu, CryptoHFTData arşivinde ortak dakika eksikleri olduğunu gösteriyor; önceki current-hour boundary fix bu farklı sorunu çözmedi.
- Düzeltme commit'i `5c0928a038a7168dedc7718b2f0d329f0efc0335`: `research/pump32_cryptohft_backfill_scanner.py` artık eksik CryptoHFTData dakikalarını Binance'in resmî USD-M Futures daily 1m kline arşivinden (data.binance.vision) tamamlamayı deniyor. Bu ikinci kaynak yalnızca gerçek resmî OHLC satırlarını kullanıyor; eksik dakika interpolasyonu/forward-fill/sentetik mum yok. CryptoHFTData ve Binance Vision'ın ortak dakikalarında OHLC karşılaştırması yapılacak; tek bir uyuşmazlık olursa sembol reddedilecek. Yalnızca eksik timestamp'lerde resmî arşiv satırları eklenecek; hâlâ eksik varsa sembol reddedilecek.
- Yeni alanlar summary'de sembol başına `binance_vision_days` ve `binance_vision_fallback_minutes` olarak raporlanacak. Böylece hangi sembolde kaç dakikanın ikinci kaynaktan geldiği izlenebilir.
- Yeni GitHub Actions run `50606538385` 09:17 UTC'de otomatik başladı; job `156153014611` 09:20 UTC'de `in_progress`. Checkout adımı devam ediyor; derleme ve gerçek archive fallback testi henüz tamamlanmadı. Bu değişiklik başarı olarak kabul edilmiyor; yalnızca yeni test başlatıldı.
- Mevcut Binance-only run `50581634586` hâlâ `in_progress`; aktif job logları BlobNotFound/404 verdiğinden güncel ready/sinyal durumu doğrulanamadı.
- PUMP32 eşikleri sabit: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%, 1.080 ardışık gerçek dakika. Emir yok, sentetik veri yok, yalnızca `research/pump14-microstructure-sample` branch'i kullanıldı.
- Sonraki adım: run `50606538385` compile sonucunu, Binance Vision günlük ZIP erişimini, ortak OHLC mismatch sayısını, 1.080 dakikanın tamamlanıp tamamlanmadığını ve canlı overlap/forward continuity durumunu kontrol et. Sadece `ready_symbols > 0` ve kesintisiz canlı devam varsa sinyal testine geç.


### 10.215.6 ek kontrol — 20 Aralık 2026 09:20 UTC
- Run `50606538385` adımları yeniden kontrol edildi: checkout, Python kurulumu, bağımlılıklar ve `Compile scanner` tamamı başarılı; ana scanner adımı `in_progress`. Böylece yeni fallback kodu GitHub runner üzerinde derlendi.
- Aktif job log endpoint'i yine BlobNotFound/404 verdi; HOURLY_ARCHIVE_READY / SYMBOL_BOOTSTRAP_READY / BOOTSTRAP_COMPLETE kayıtları henüz doğrulanamadı. Run artifact'i henüz yayımlanmadı. Binance Vision fallback'in gerçek veriyle eksikleri tamamlayıp tamamlamadığı hakkında henüz sonuç yok.


## 10.215.7 — 20 Aralık 2026 14:45 TRT PUMP32 tarihsel pencere ve canlı örtüşme düzeltmesi

- GitHub Actions run `50606538385` tamamlandı; workflow sonucu `failure`. Derleme başarılıydı ancak scanner bootstrap aşamasında 0/20 sembol hazır, 0 sinyal verdi.
- Log kanıtı: 6 sembolde `expected exactly 1080 minute bars, got 1081`; diğer 14 sembolde `insufficient_live_overlap:0`. Bu iki hata aynı bootstrap tasarımındaki iki ayrı sınır probleminden kaynaklandı.
- 1081 mum kök nedeni: `range(start_hour, target_hour_ms + 3600000, 60000)` bitişi dışlayıcı olduğu için 18 saatlik pencereye bir ekstra dakika ekliyordu. Düzeltildi: son dakika açılışı `target_hour_ms + 59*60000`; beklenen adet tam 1080.
- Sıfır canlı overlap kök nedeni: WS yalnızca 09:17 UTC'de açılmışken arşiv seed'i 08:00 UTC saatinde bitiyordu (08:00–08:59); dolayısıyla canlı WS tamponunda arşivle ortak dakika bulunması imkânsızdı. Önceki “önceki kapanmış saati seç” düzeltmesi arşiv boşluğunu önlese de overlap doğrulamasını imkânsız hale getirmişti.
- Düzeltildi: `target_hour_for_start()` artık başlatma anındaki mevcut UTC saatini seçiyor; `wait_for_sentinel()` o saatin CryptoHFTData saatlik dosyası yayımlanana kadar beklerken WS canlı mumları tamponlamaya devam ediyor. Arşiv dosyası yayımlandığında o saat tamamlanmış olacağından tarihsel pencere 18 tam saat ve en az 5 dakikalık gerçek WS overlap içerebilir. OHLC eşitliği kontrolü korunuyor.
- Kaynak dosya commit'i: `9ba9308ad31694bba8d35765e0c7ea0b995dd485`.
- Bu değişiklik henüz canlı testten geçmedi. Başarı şartı: 1080 gerçek dakika, en az 5 ortak canlı dakika, ortak OHLC birebir eşleşmesi, arşiv sonrasındaki dakikalarda kesintisiz +60.000 ms ilerleme. Sembol hazır olmadan sinyal üretimi yok.
- PUMP32 eşikleri değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%. Sentetik mum yok, otomatik emir yok, Binance REST 451 endpoint'ine tekrar istek yok; yalnızca `research/pump14-microstructure-sample` branch'i kullanılıyor.
- Sonraki adım: bu commit'in otomatik GitHub Actions koşusunu kontrol etmek; summary/artifact üzerinden 1080/overlap/ready/signal değerlerini doğrulamak. Hâlâ başarısızsa yeni hata kod ve logla ayrıştırılacak; strateji eşiği gevşetilmeyecek.


## 10.215.8 — 20 Aralık 2026 19:42 TRT PUMP32 canlı test sonucu ve sınır-verisi düzeltmesi

- GitHub Actions run `50620904603` tamamlandı (`success`); kaynak commit `9ba9308ad31694bba8d35765e0c7ea0b995dd485`. Derleme ve tarayıcı adımları başarılı; sonuç artefact'ı `17370841234` ve run çıktıları aynı PUMP dalına yayımlandı.
- Gerçek veri sonucu: 20 sembolden 13'ü 1080 dakikalık geçmişi ve 13 dakikalık Binance WS OHLC örtüşmesini geçti. Toplam 19,169,536 trade satırı işlendi; CryptoHFTData arşivi 131,020,788 byte. CYSUSDT için CryptoHFTData'daki 4 eksik dakika Binance Vision resmi 1m arşiviyle tamamlandı; örtüşen OHLC doğrulaması geçti.
- 7 sembol `expected exactly 1080 minute bars, got 1081` ile reddedildi. İnceleme, saatlik trade dosyalarının komşu saat sınırından fazladan bir dakika taşıyabildiğini ve kodun bu pencere dışı dakikayı `bars` sözlüğünde tuttuğunu gösterdi. Düzeltildi: eksik dakika kontrolünden sonra `bars` yalnızca beklenen 1080 dakika anahtarına daraltılıyor; sahte mum veya tolerans gevşetmesi yok.
- İlk sinyal çıktısı 4 kayıt: RIVERUSDT iki ayrı alarm zamanı (12:00 ve 12:03 UTC), STRKUSDT (12:00 UTC), CYSUSDT (12:00 UTC). Giriş/hedef/stop:
  - RIVERUSDT 1.2232; hedef 1.46784 (+20%); stop 1.10088 (-10%).
  - RIVERUSDT 1.2176; hedef 1.46112 (+20%); stop 1.09584 (-10%).
  - STRKUSDT 0.04971; hedef 0.059652 (+20%); stop 0.044739 (-10%).
  - CYSUSDT 0.04561; hedef 0.054732 (+20%); stop 0.041049 (-10%).
- Dört sinyalin tamamı artefact'ta `UNVALIDATED`. Bu run hedefe ulaşıldı/ulaşılmadı sonucunu kaydetmedi; bu nedenle başarı sayısı şu an 0 doğrulanmış / 4 sonucu bekleyen değil, 0 doğrulanmış hedef / 4 henüz doğrulanmamış sinyal olarak raporlanmalı. Sinyaller 48 saatlik izleme penceresine sahip; OHLC yoluyla hedef ve stop sıralaması doğrulanmadan isabet sayılmayacak.
- Önemli canlı süreklilik sorunu: bootstrap'ta 13 sembol `ready` oldu, ancak tarama heartbeat'lerinde `ready_symbols=0` ve `gap_events=13` görüldü; canlı tamponlar ileri zaman boşluğunda sıfırlandı. Bu run dolayısıyla 4 sinyal üretmiş olsa da kesintisiz canlı izleme kalitesi henüz onaylanmadı. Bu sorun ayrı olarak incelenecek.
- Kod düzeltmesi commit'i: `47d5594ce73135eac3bfa33c95b5dcb5749505ea` (saatlik arşiv sınır taşmalarını 1080 mum penceresinden ayıkla). Bu commit'in yeni workflow testi henüz tamamlanmadı.
- PUMP32 eşikleri sabit: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%. Otomatik emir yok; gerçek veri/gerçek mum koşulları korunuyor. Sonraki adım: yeni commit workflow sonucunu kontrol etmek, 1080 mum reddini sıfırlamak, 13 canlı gap resetinin kök nedenini bulmak ve dört sinyali 48 saat boyunca gerçek fiyat yoluyla doğrulamak.



## 10.215.9 — 20 Aralık 2026 20:22 TRT: PUMP32 devam koşusu izleniyor

- Önceki canlı koşu `50620904603` çıktısı yeniden incelendi. 20 sembolün 13'ü 1080 gerçek dakika + 13 dakikalık Binance WebSocket OHLC örtüşme kontrolünü geçti; 7 sembol eski sürümde 1081 dakika sınır taşması nedeniyle reddedildi. Bu 7 sembollük hata, `47d5594` commit'inde pencere dışı dakika anahtarlarının atılmasıyla düzeltildi.
- Önceki koşu 19,169,536 trade satırı işledi ve 4 sinyal üretti: RIVERUSDT (12:00 ve 12:03 UTC), STRKUSDT (12:00 UTC), CYSUSDT (12:00 UTC). Dördü de `UNVALIDATED`; hedef/stop sıralaması için 48 saatlik gerçek fiyat yolu henüz doğrulanmadı. Bu nedenle doğrulanmış başarılı sinyal sayısı 0; başarı oranı hesaplanamaz.
- Önceki koşunun önemli açığı: bootstrap sonrasında 13 `gap_events` oluştu ve heartbeat'te `ready_symbols=0` kaldı. Sinyal üretmiş olması kesintisiz canlı tamponun doğrulandığı anlamına gelmiyor. Bu süreklilik problemi çözülmüş kabul edilmeyecek.
- Yeni workflow run `50654166472` (run 21), commit `3e4617265c8e389aa89912a98620df371daa6bc7` ile aynı PUMP dalında başladı. GitHub Actions kurulumu, bağımlılık yükleme ve Python compile adımları başarılı; canlı tarayıcı adımı halen `in_progress`. Bu kayıt anında yeni run artifact'i henüz yok; yeni sinyal/ready/gap sayısı raporlanamaz.
- Yeni koşu mevcut saatlik CryptoHFTData arşivini bekleyip 18 saatlik gerçek trade geçmişini Binance WS mumlarıyla örtüştürerek doğrulayacak. Sonuç geldiğinde 1080 dakika, overlap, ready/rejected semboller ve canlı gap sayıları ayrı kontrol edilecek. Önceki 4 sinyalin 48 saatlik outcome doğrulaması ayrıca takip edilecek.
- PUMP32 eşikleri değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat gözlem. Sentetik mum ve otomatik emir yok.


## 10.215.10 — 21 Aralık 2026 02:35 TRT PUMP32 run 21 hata kök nedeni

- GitHub Actions run `50654166472` (#21) artık `completed / failure`; scanner job `156302187899`. Derleme başarılı, ancak canlı tarama adımı arşiv bekleme zaman aşımıyla exit code 2 verdi. Çıktı aynı PUMP dalına `paper-results/runs/50654166472/cryptohft/pump32_crypto_summary.json` olarak yayımlandı.
- Summary doğrulaması: `ready_symbols=0`, `trade_rows=0`, `archive_bytes=0`, `signals_detected=0`, `gap_events=0`, `overlap_minutes={}`. 20 sembol tarama evrenine alındı ancak hiçbiri bootstrap'a başlamadı; sinyal veya 18 saatlik geçmiş sonucu yok.
- Loglarda BTCUSDT için `target_hour_utc=2026-12-20T17:00:00Z` CryptoHFTData saatlik dosyası 17:17:18Z–18:43:47Z arasında her dakika beklenmiş. 18:44:47Z'de `CryptoHFTData current-hour Binance Futures file did not publish before timeout` hatası oluşmuş. Yani bu koşuda sorun OHLC uyuşmazlığı, 1080 dakika sayımı veya canlı gap değil; sentinel saatlik dosyanın 100 dakikalık bekleme penceresinde yayımlanmaması.
- Workflow #21 ve #19 (`50650095246`) ile #20 (`50652004442`) aynı fatal_error ile bitmiş; üç koşuda da 0 trade satırı / 0 hazır sembol / 0 sinyal. Bu nedenle önceki 4 RIVER/STRK/CYS sinyalinin 48 saatlik sonucu bu yeni koşularda doğrulanmadı; `UNVALIDATED` kalıyor.
- Sonraki teknik adım: CryptoHFTData dosya yayın gecikmesini ve saatlik dosya erişilebilirliğini bağımsız doğrulamak; mevcut kodda `wait_for_sentinel` yalnızca seçilen güncel saat dosyasını bekliyor. Dosya yayın gecikmesi kanıtlanmadan timeout'u rastgele uzatmak veya sentetik mum kullanmak yok. Alternatif güvenilir tarihsel saat dosyası + Binance WS overlap tasarımı değerlendirilecek. PUMP32 eşikleri ve 1080 gerçek dakika şartı değişmeyecek.


## 10.215.11 — 21 Aralık 2026 11:25 TRT: PUMP32 veri kaynağı incelemesi

- Güncel GitHub Actions listesi tekrar kontrol edildi: run 21 `50654166472`, run 20 `50652004442`, run 19 `50650095246` başarısız; run 17 `50620904603` başarılı fakat canlı gap/ready sorunu taşıyor. Run 21'den sonra yeni PUMP32 workflow koşusu görünmüyor.
- Run 19/20/21 summary'lerinde aynı fatal_error var: `CryptoHFTData current-hour Binance Futures file did not publish before timeout`; 0 ready, 0 trade rows, 0 signal. Mevcut kodun `wait_for_sentinel()` fonksiyonu özellikle BAŞLATMA ANINDAKİ mevcut UTC saatinin CryptoHFTData Parquet dosyasını bekliyor; dosya gelmeden 18 saatlik bootstrap başlamıyor.
- Resmî Binance public-data dokümanı kontrol edildi: USD-M Futures günlük ve aylık klines arşivi mevcut; yeni daily dosyalar ertesi gün yayımlanır. Dolayısıyla `data.binance.vision` günlük 1m klines, aynı günün henüz yayımlanmamış saatlerini anında sağlamaz. Ancak tamamlanmış günler için gerçek borsa OHLC arşividir. Kaynak: https://github.com/binance/binance-public-data (PUMP kayıt notu; web citation finalde verilecek).
- Teknik değerlendirme: CryptoHFTData'nın güncel saatlik dosyasını zorunlu sentinel yapmak, yayın gecikmesi olan koşullarda scanner'ı tamamen bloke ediyor. Resmî Binance Vision günlük arşivini yalnızca eksik dakika fallback'i olarak kullanmak bu güncel-saat engelini tek başına çözmez. REST klines endpoint'i önceki araştırmada 451 verdiği için doğrulanmadan tekrar ana yol yapılmayacak.
- Güvenli sonraki tasarım araştırması: CryptoHFTData'nın yalnızca gerçekten yayımlanmış tamamlanmış saat dosyalarını kullanarak en yeni kesintisiz 1080 dakikalık pencereyi kurmak; ardından Binance WS ile örtüşme/ilerleme doğrulamasını sağlayacak biçimde başlangıç saatini ve canlı yakalama sırasını tasarlamak. Eğer güncel pencereyi geçmiş veriden kesintisiz kurmak mümkün değilse, gerçek WS mumlarını bekleyerek eksik kısmı canlı doldurmak gerekir; sentetik/forward-fill yasak.
- Bu incelemede kod veya PUMP32 eşikleri değiştirilmedi; yeni workflow başlatılmadı. Sonuç: veri kaynağı yayın zamanı tasarım hatası daha net tanımlandı; henüz çözülmedi. Önceki dört RIVER/STRK/CYS sinyali `UNVALIDATED`.


## 10.215.12 — 21 Aralık 2026 14:18 TRT: PUMP32 canlı süreklilik kök nedeni ve handoff düzeltmesi

- GitHub run `50727598282` (#54) çıktısı ve job logu incelendi. `STATE_RESTORED` anında tüm sembollerin checkpoint `last_open` değeri 04:20 UTC iken ilk yeni kapanmış mum 04:22 UTC oldu. 04:21 UTC mumu checkpoint'e yazılmadan sonraki runner başlatılmış; tarayıcı bunu 1 dakikalık gerçek gap sayıp 20 sembolün tamponunu sıfırlamış. Önceki run'larda görülen yüksek gap sayısı ve her run'da buffer uzunluğunun yaklaşık 359'a geri düşmesinin nedeni bu.
- Run #54 özeti: 20 sembol, 549,996 WS mesajı, 7,180 kapanmış mum olayı, 519 kümülatif gap, `ready_symbols=0`, `signals_detected=0`; sembol tamponlarının çoğu 359 dakikada kaldı. Dolayısıyla önceki otomatik handoff sürekliliği sağlamamış ve 18 saatlik tamponu biriktirememiş. Sinyal yokluğu bu koşuda kuralın başarısızlığı olarak yorumlanamaz; gerekli 1080 dakika hazır değildi.
- Kök neden: workflow yalnızca checkpoint dosyasının 45 saniyeden yeni olmasını kontrol ediyordu; dosyanın tüm semboller için son kapanmış 1m mumu içerdiğini kontrol etmiyordu. Dosya taze ama mum bakımından bir dakika geride olabiliyordu.
- Düzeltme commit'i `5f51b5b5880bee604929b87e6e8d724f102b9c07`: `.github/workflows/pump-binance-forward-validation.yml` handoff adımı artık gzip checkpoint'i okuyup tüm sembollerin `last_open` değerinin en son kapanmış UTC 1m mumuyla eşleşmesini şart koşuyor. Tazelik + içerik kontrolü birlikte geçmeden sonraki runner dispatch edilmeyecek; 180 saniyede tamamlanmazsa hatalı checkpoint devredilmek yerine handoff abort edilecek. PUMP32 eşikleri, 1080 dakika şartı ve gerçek veri şartı değişmedi.
- Şu anki run #55 `50778829568` halen `in_progress`; job `156699713928`. Bu koşu eski workflow sürümüyle başladı, bu yüzden yeni handoff kontrolü bu run'ın kendisine uygulanmaz; sonraki dispatch edilen run güncel workflow commit'ini alacak. Mevcut run'ın sonuç artifact'i henüz yok. Yeni kodun davranışı sonraki handoff/run loguyla doğrulanacak; çözüm henüz test edilmiş/kanıtlanmış olarak işaretlenmedi.


## 10.215.13 — 21 Aralık 2026 20:35 TRT: run 55-57 yeniden kontrol ve handoff dispatch hatası

- Run #55 `50778829568` tamamlandı/başarısız. Son summary: 20 sembolün tamamında buffer 359 dakika, `ready_symbols=0`, `signals_detected=0`, `gap_events=0`; tarama 663,323 WS mesajı ve 7,180 kapanmış mum olayı kaydetti. Ancak heartbeat'te önceki resetlerin kümülatif `gap_events=519` olduğu görüldü; tamponlar 18 saate ulaşmadı.
- Run #55 logunda scanner 16:15 UTC'de 6 saatlik sınırdan önce checkpoint publish etti; ardından otomatik devam komutu `gh: Workflow does not have 'workflow_dispatch' trigger (HTTP 422)` ile başarısız oldu. Bu yüzden yeni runner devri gerçekleşmedi. Run #56 `50788536626` ve #57 `50788589530` aynı dakikada tamamlanmış failure; job adımı başlamadı. (Güncel workflow YAML'ında `workflow_dispatch` tanımı var; logdaki hata ile dosya içeriği arasındaki farkın workflow ref/çalıştırılan sürüm bağlamında ayrıca çözülmesi gerekiyor.)
- Handoff checkpoint içerik doğrulaması commit'i `5f51b5b5880bee604929b87e6e8d724f102b9c07` branch'e işlendi, ancak run #55 eski workflow sürümüyle çalıştığı için yeni guard henüz başarıyla doğrulanmadı. Önceki mesajda “run 55 çalışıyor” ifadesi o an için doğruydu, güncel durumda tamamlandı/başarısız.
- Bu tarihte 18 saat hazır sembol 0, yeni sinyal 0. Önceki dört RIVER/STRK/CYS sinyali hâlâ UNVALIDATED. PUMP32 eşikleri değişmedi.
- Sonraki adım: otomatik dispatch'i `gh workflow run` yerine aynı workflow içinde doğrulanmış `repository_dispatch`/API çağrısı veya doğrudan push tetikleyicisiyle güvenilir biçimde başlatmak; workflow dosyası ile çalıştırılan workflow sürümünü eşleştirmek; 6 saatlik runner devrini test edip checkpoint'teki son mumun devam ettiğini logla kanıtlamak. Yeni 6 saatlik koşuyu, tetikleme yolu doğrulanmadan başlatıp tekrar aynı hatayı üretme.


## 10.215.14 — 21 Aralık 2026: dispatch hatasının gerçek nedeni doğrulandı

- Önceki kayıtta belirtilen “workflow ref/sürüm bağlamı” ihtimali daraltıldı. Repo API'si varsayılan dalın `main` olduğunu doğruluyor; `.github/workflows/pump-binance-forward-validation.yml` dosyası `main` dalında bulunmuyor (Contents API 404), yalnızca `research/pump14-microstructure-sample` dalında mevcut.
- Branch workflow YAML'ında `workflow_dispatch` tanımı bulunmasına rağmen otomatik dispatch endpoint'inin “Workflow does not have 'workflow_dispatch' trigger” dönmesi bu yerleşimle tutarlı: GitHub Actions workflow dispatch kullanılabilirliği için workflow dosyasının varsayılan dalda da bulunması gerekir. Dolayısıyla sorun scanner kodundan veya checkpoint içeriğinden kaynaklanmıyor.
- Güvenli sınır: kullanıcı tercihi gereği `main` dalına PUMP workflow dosyası kopyalanmadı/değiştirilmedi. Bu nedenle bu oturumda otomatik runner zinciri başlatılmadı; yeni bir başarısız 6 saatlik koşu üretmekten kaçınıldı.
- Test durumu: doğrulandı — repo varsayılan dalı `main`; workflow dosyası `main` üzerinde yok; workflow dosyası araştırma dalında var ve `workflow_dispatch` içeriyor. Henüz test edilmedi — varsayılan dala workflow eklenmesi veya başka yetkili tetikleme mekanizması ile otomatik devir. 1080 dakikalık kesintisiz mum ve sinyal üretimi de hâlâ doğrulanmadı.
- Gerekli sonraki teknik karar: varsayılan dala yalnızca tetikleyici workflow kopyasının eklenmesine izin verilmesi (PUMP strateji/araştırma dosyaları taşınmadan) veya GitHub Actions dışı yetkili bir scheduler/token kullanılması. Kullanıcının main dalını koruma tercihi nedeniyle bu değişiklik izinsiz yapılmadı.
- Mevcut PUMP32 sinyal durumu değişmedi: 18 saat hazır sembol 0; yeni doğrulanmış sinyal 0; önceki RIVER/STRK/CYS sinyalleri UNVALIDATED.


## 10.215.15 — 21 Aralık 2026: Silmeden PUMP32 runner köprüsü eklendi

- Kullanıcı onayıyla ana dala yalnızca yeni dosya eklendi: `.github/workflows/pump32-main-branch-runner.yml`. Mevcut ana dal dosyaları silinmedi veya değiştirilmedi.
- Ana dal commit'i: `348f472ba63a48807876a70943ebd70448ead761`. İlk oluşturma commit'i `df2499d0edbb2d5e93c571ae3d456521fc8e6204`; checkpoint devir koruması `7a25e08c464628206050047b620bab06f90a53a2`.
- Köprü workflow ana dalda `push` ve `workflow_dispatch` ile tetiklenebilir. Tarayıcı kodunu ve checkpoint'i `research/pump14-microstructure-sample` dalından alır; PUMP32 strateji kodu ana dala kopyalanmadı. İlk koşu 359 dakikalık tarama yapacak; süre sınırından önce checkpoint'in bütün semboller için en son kapanmış 1m muma hizalı olduğunu doğrulayıp checkpoint'i araştırma dalına aktarır ve bir sonraki runner'ı ana daldaki köprü workflow üzerinden dispatch eder.
- Sinyal/scan/summary çıktıları araştırma dalında run-ID'ye özel `paper-results/runs/<run_id>/` klasörüne yayımlanır. Handoff gerçekleşirse eski runner'ın checkpoint'i sonradan ezmesini önlemek için checkpoint kopyası run-artifact yayınından hariç tutulur.
- Bu değişiklik yalnızca tetikleme/runner altyapısıdır; PUMP32 eşikleri, 1080 gerçek ve kesintisiz dakika şartı, +20% hedef, -10% stop ve 48 saat outcome penceresi değiştirilmedi. Emir gönderimi yok.
- Test durumu: workflow dosyası ana dala eklendi ve push tetikleyicisiyle ilk koşu başlatılacak şekilde ayarlandı. **Henüz doğrulanmadı:** YAML/Actions ilk çalıştırma sonucu, checkpoint handoff, 1080 dakikaya ulaşma ve yeni sinyal üretimi. Başarı iddiası yok; ilk run logu ve summary kontrol edilecek.
- Önceki dört RIVER/STRK/CYS sinyali `UNVALIDATED` kalır; bu altyapı değişikliği onların outcome doğrulamasını kendiliğinden tamamlamaz.


## 10.215.16 — 22 Aralık 2026 13:19 TRT: main bridge ilk canlı koşu sonucu

- Ana dal köprü workflow run `50861769781` (#1), job `156985206180`: completed/success. Checkout (PUMP araştırma dalı), Python 3.12, websockets kurulumu ve scanner compile başarılı.
- Run artifact: `17492174500`; aynı run sonuçları araştırma dalına `paper-results/runs/50861769781/` altında commit `caa4f47` ile yayımlandı.
- Gerçek WS tarama özeti (2026-12-21 23:46:53 UTC): 20 sembol, 452,085 mesaj, 7,180 kapanmış 1m mum olayı; `ready_symbols=0`; tüm sembollerde tampon 359 dakika; `gap_events=520`; yeni sinyal 0.
- Runner köprüsünün ilk önemli testi başarısız: log `HANDOFF_ABORTED: checkpoint not aligned to latest closed minute` gösteriyor. Handoff koruması güvenli biçimde hatalı/geride checkpoint'i devretmedi; ancak otomatik runner zinciri devam etmedi. Job'un success olması strateji/veri başarısı değildir; scanner adımı handoff'u abort etti fakat kalan raporlama adımları başarılı oldu.
- Test edilmiş: main workflow tetiklendi; research dalından scanner alındı; WS bağlantısı ve tarama gerçekleşti; run sonuçları araştırma dalına yayımlandı; 18 saat şartı sağlanmadı; handoff kontrolü zaman aşımında devri durdurdu.
- Test edilmemiş/başarısız: kesintisiz 1080 dakika, yeni PUMP32 sinyali, otomatik runner devamlılığı, önceki dört RIVER/STRK/CYS sinyalinin outcome doğrulaması.
- Teknik sonraki adım: checkpoint hizalama kontrolünün 20 sembolün her birinden aynı duvar-saat dakikasında kapanış beklemesi yerine, gerçek son kapanmış mumların ortak güvenli watermark'ını hesaplayıp devri bu ortak watermark'a göre yapması; runner devrinde son checkpoint mumundan sonraki ilk WS mumu ardışık olmalı. Sembol bazlı gerçek gap tespitini gevşetmek veya sentetik mum eklemek yok. Bu tasarım değişikliği ayrıca test edilmeden başarılı sayılmayacak.
- PUMP32 kuralı, 1080 dakika koşulu, +20% hedef, -10% stop ve 48 saat outcome penceresi değişmedi. Ana dalda dosya silinmedi.


## 10.215.17 — 22 Aralık 2026: PUMP32 checkpoint devir kontrolü düzeltmesi

- İlk main-bridge koşusunda handoff, 20 sembolün `last_open` değerlerinin tek bir duvar-saat dakikasına birebir eşit olmasını şart koştuğu için abort etti. Bu kontrol sembol bazlı WebSocket kapanış olaylarının küçük teslim gecikmelerini gereğinden katı biçimde ele alıyordu.
- Ana dalda yalnızca mevcut yeni bridge dosyası `.github/workflows/pump32-main-branch-runner.yml` güncellendi; başka dosya silinmedi/değiştirilmedi. Commit: `c17f5ae2b1700e23c5b5b6e2781a57b884b7b792`.
- Yeni kontrol: checkpoint dosyası hâlâ en fazla 45 saniye yaşında olmalı; her sembolün kendi `last_open` değeri bulunmalı ve beklenen son kapanmış UTC dakika watermark'ından en fazla 180 saniye geride olmalı. Artık bütün sembollerin aynı dakikada kapanış olayı üretmesi beklenmiyor.
- Kritik güvenlik şartı değişmedi: scanner yeniden başladıktan sonra her sembol için ilk yeni mumun önceki `last_open + 60.000 ms` olması zorunlu. Gerçek gap varsa ilgili sembol tamponu temizlenir; eksik mum üretilmez, boşluk doldurulmaz ve PUMP32 sinyal eşiği gevşetilmez.
- Bu commit push tetikleyicisiyle yeni Actions koşusu başlatacak. **Henüz test edilmedi:** checkpoint handoff, sonraki runner'ın başarıyla başlaması, 1080 gerçek ardışık dakika ve sinyal üretimi. Sonuç, yeni run logları/summary üzerinden ayrıca doğrulanacak.
- PUMP32 eşikleri aynı: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, outcome penceresi 48 saat. Emir gönderimi yok.


## 10.215.18 — 22 Aralık 2026 19:23 TRT: PUMP32 runner zinciri ikinci koşu sonucu

- Main bridge run #2 `51033236442` tamamlandı `success`; job `157562362578`. Artifact `17566428976`; run sonuçları araştırma dalına `paper-results/runs/51033236442/` altında yayımlandı.
- Summary (2026-12-22 16:22:54 UTC): 20 sembol, 560,379 WS mesajı, 7,180 kapanmış 1m mum olayı, `ready_symbols=0`, bütün sembollerde tampon 359 dakika, `gap_events=520`, `signals_detected=0`. Dolayısıyla 18 saatlik süreklilik ve yeni sinyal yok.
- Önemli olumlu altyapı testi: güncellenen per-symbol checkpoint watermark kontrolü handoff'u geçirdi ve workflow #3 `51107848790` otomatik olarak `workflow_dispatch` ile başladı. Böylece önceki koşudaki dispatch zinciri engeli aşıldı; run #3 kontrol anında canlı tarama adımındaydı.
- Ancak #2'nin summary'sinde tamponların 359 dakikada kalması ve 520 gap görülmesi, scanner'ın 1080 dakikaya erişemediğini gösteriyor. Handoff tetiklenmesi tek başına mum sürekliliğinin kanıtı değil. Run #3'te `STATE_RESTORED` ve ilk yeni mumun her sembolde +60.000 ms devam edip etmediği, sonrasında 1080'e ilerleme ayrı doğrulanacak.
- Test edildi: per-symbol watermark ile checkpoint handoff kontrolü geçti; otomatik workflow dispatch ile run #3 başladı; run sonuçları araştırma dalına yazıldı.
- Henüz doğrulanmadı: kesintisiz 1080 dakika, ready_symbols > 0, yeni PUMP32 sinyali, önceki RIVER/STRK/CYS sinyallerinin 48 saatlik outcome sonucu.
- PUMP32 eşikleri değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat outcome. Sentetik mum/emir yok.


## 10.215.19 — 23 Aralık 2026: runner devir boşluğunun kök nedeni ve düzeltmesi

- Run #4 `51184751806` tamamlandı; summary `paper-results/runs/51184751806/pump_ws_summary.json`: 20 sembol, 607,799 WS mesajı, 7,180 kapanmış mum olayı, `ready_symbols=0`, tamponlar 359 dakika, `gap_events=520`, sinyal 0.
- Job logunun doğrudan incelenmesi önemli ayrıntıyı doğruladı: başlangıçta `STATE_RESTORED` gerçekleşti ve önceki checkpoint'ten sembollerde 355-356 mum geri yüklendi. Fakat ilk yeni canlı mumlarda bazı semboller için `CANDLE_GAP_RESET gap_minutes=4` oluştu. Heartbeat tamponu tekrar 1'den büyüttü; 18 saate ulaşmadı.
- Kök neden: main bridge workflow'unda `concurrency.group: pump32-runner-bridge` bulunması. Önceki run, successor'ı dispatch ettikten sonra 359 dakikalık scanner süresini bitirene kadar concurrency grubunu bırakmıyordu. Yeni workflow bu nedenle sıraya alınıyor; checkpoint'ten sonraki ilk yeni mum 4 dakika ileride geliyor ve scanner doğru biçimde buffer'ı sıfırlıyordu. Önceki “checkpoint restore başarısız” teşhisi eksikti: restore başarılıydı, fakat runner kuyruğu devamlılığı bozuyordu.
- Düzeltme 23 Aralık'ta main dalındaki yalnızca mevcut `.github/workflows/pump32-main-branch-runner.yml` dosyasına uygulandı; hiçbir dosya silinmedi, strateji dosyası veya MEAFLOW dalı değiştirilmedi. Commit: `6db9f2c404bed823d1f41d7c6ef661579729bdc3`.
- Değişiklik: workflow seviyesindeki concurrency kilidi kaldırıldı. Handoff sırasında checkpoint araştırma dalına güvenli biçimde push edildikten sonra eski scanner süreci durdurulup tamamlanıyor; ardından successor dispatch ediliyor. Böylece successor'ın 359 dakikalık önceki job bitene kadar beklemesi engelleniyor. Scanner'ın kendi katı +60.000 ms ardışıklık kontrolü aynen korundu; sentetik mum/forward-fill yok.
- Run #5 `51245722901` bu değişiklikten önce başlamış eski workflow sürümüdür; şu anda çalışıyor. Yeni devir davranışını ancak bu run'ın successor'ı gösterebilir. Test sonucu bekleniyor.
- Test durumu: **doğrulandı** — run #4 checkpoint restore ve 4 dakikalık gap reset logları; **uygulandı fakat henüz test edilmedi** — concurrency kaldırılmış, eski scanner'ı devirde durduran yeni workflow; **henüz sağlanmadı** — 1080 gerçek ardışık dakika, hazır sembol, yeni sinyal ve sinyal outcome doğrulaması.
- PUMP32 kuralı ve işlem parametreleri değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat outcome. Emir yok.


## 10.215.20 — 25 Aralık 2026 19:02 TRT: checkpoint yerine gerçek REST geçmişiyle başlangıç

- Run #16 `51619585488`, #17 `51620141934` ve #18 öncesindeki ardışık denemelerin raporları incelendi. Run #17'nin job logunda `STATE_RESTORED` sonrası 20 sembolün çoğunda ilk canlı mumda `CANDLE_GAP_RESET` oluştu; heartbeat `ready_symbols=0` gösterdi. Checkpoint'te ayrıca `BTWUSDT` tamponu 711, diğerlerinin çoğu 355 mum görünüyordu. Bu nedenle eski checkpoint zinciri güvenilir başlangıç olarak kabul edilmeyecek.
- Yeni çözüm araştırma dalındaki yalnızca `research/pump_binance_ws_signal_scanner.py` dosyasına işlendi: commit `efcf49adaadad46a86c280d2e0b83581adfdef83`. Tarayıcı artık her başlatmada güncel ilk 20 USDT perpetual evrenini seçiyor; her sembol için Binance USD-M Futures public REST `/fapi/v1/klines` kaynağından 1081 kayıt isteyip son 1080 gerçek, kapanmış ve ardışık 1m mumu doğruluyor. Eksik/bozuk geçmişi olan sembol hazır sayılmıyor; sentetik mum veya forward-fill yok.
- WebSocket aboneliği REST geçmişi alınmadan önce açılıyor; böylece REST indirilirken gelen canlı kapanışlar socket kuyruğunda bekliyor. REST son mumu ile ilk canlı mum arasında tam +60.000 ms devam kontrolü korunuyor; gerçek boşlukta ilgili sembol buffer'ı sıfırlanıyor.
- Ana daldaki yalnızca `.github/workflows/pump32-main-branch-runner.yml` dosyası güncellendi: commit `d2563752ad4953cce295d568850856663c1170d3`, ardından workflow handoff sadeleştirme commit'i `f27c8e8dcea0bf230f042f2f0a33330e7c02a9d1` ve doğal scanner bitişini bekleme düzeltmesi `b9e06c249aa3cd4d5319b0ee089defe55fe25877`. Yeni zincir eski scanner'ı SIGTERM ile öldürmeyecek; scanner doğal bitiş/summary kaydından sonra successor dispatch edilecek. REST bootstrap nedeniyle önceki checkpoint'i devretmek gerekmiyor. Aynı anda iki scanner çalıştırma hedefi yok.
- Bu değişiklikler **uygulandı, ancak canlı REST bootstrap henüz doğrulanmadı**. O sırada açık olan run #18 `51808855771` eski checkout ile başlamış olabileceğinden yeni kodun kanıtı sayılmayacak; onu izleyen yeni workflow run'ında `REST_BOOTSTRAP` olayı, sembol başına 1080 mum, `ready_symbols`, ilk WS devamlılığı ve sinyal dosyası incelenecek.
- Test edilmedi: Binance REST'in 20 sembolde başarı oranı; REST snapshot → WS ilk mum ardışıklığı; 1080 hazır sembol; yeni sinyal; +20% hedef / -10% stop için 48 saat outcome.
- PUMP32 eşikleri aynen korunuyor: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat outcome. Emir gönderimi yok. MEAFLOW dosyalarına dokunulmadı.


## 10.215.21 — 26 Aralık 2026 02:17 TRT: REST bootstrap bölgesel erişim engeliyle başarısız

- Yeni REST-bootstrap kodunu kullanan main-bridge run #19 `51811604852`, job `160177674485`, workflow sonucu `success` ile tamamlandı; ancak bu yalnızca GitHub job adımlarının hatasız bittiğini gösterir, PUMP32 veri başlangıcı başarılı değildir.
- Job logundaki `REST_BOOTSTRAP` kaydı açıkça 20/20 sembol için `HTTP Error 451` gösteriyor; `ready_symbols=0`, bütün başlangıç buffer'ları 0. Bu nedenle Binance USD-M REST `/fapi/v1/klines` kaynağı GitHub Actions çalıştırma bölgesinden erişilemiyor (HTTP 451). Kodun 1080 mum alma varsayımı bu ortamda doğrulanmadı.
- Tarama 359 dakika boyunca WebSocket üzerinden devam etti: 518.581 mesaj, 7.180 kapanmış mum olayı, `gap_events=0`; fakat tamponlar yalnızca 359 dakikaya ulaştı, `ready_symbols=0`, `signals_detected=0`. Bu koşu 18 saat şartını ve stratejiyi test etmedi.
- Run sonuçları `paper-results/runs/51811604852/` altına yayımlandı; yayın commit'i `1e711b2`. Handoff dispatch loglandı, fakat bu sonraki koşunun REST erişim problemini çözmez.
- Kök neden artık checkpoint değil: REST hostuna HTTP 451 bölgesel/erişim kısıtı. Bir sonraki düzeltme, GitHub runner bölgesinden erişilebilen ve aynı Binance USD-M 1m mumlarını sağlayan alternatif resmî/erişilebilir veri endpoint'i veya bağımsız veri kaynağı bulup doğrulamak; 1080 mumun gerçek zaman damgalarını ve tam 60.000 ms sürekliliğini kontrol etmek. Binance erişim engelini aşmak için sentetik mum/forward-fill kullanılmayacak.
- Test edildi: REST çağrısının 20 sembolde HTTP 451 ile reddedildiği; WS akışının 359 dakika sürdüğü; boşluk olayı olmadığı; sonuçların araştırma dalına yazıldığı.
- Başarısız/test edilmedi: REST 1080 mum bootstrap, `ready_symbols>0`, 18 saatlik geçmişin doğrulanması, yeni sinyal, +20% hedef/-10% stop 48 saat outcome. Önceki RIVER/STRK/CYS sinyalleri de bu koşuda doğrulanmadı.
- PUMP32 kuralı değişmedi: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, outcome 48 saat. Emir gönderimi yok; MEAFLOW dosyalarına dokunulmadı.


## 10.215.22 — 27 Aralık 2026 23:00 TRT: run #48 sonucu ve devam eden paralel koşular

- Run #48 `52054062355` (job `160951632294`) tamamlandı; workflow sonucu `success` olsa da PUMP32 testi başarısız/sonuçsuzdur. Job logundaki `REST_BOOTSTRAP` kaydı 20/20 sembolün tamamında `HTTP Error 451`, `ready_symbols=0` ve başlangıç buffer'larının 0 olduğunu doğruluyor.
- WebSocket 359 dakika açık kaldı: 528.650 mesaj, 7.180 kapanmış 1m mum olayı, `gap_events=0`; her sembol buffer'ı yalnızca 359 mumda kaldı. `signals_detected=0`. 1080 gerçek ardışık mum oluşmadığından 18h PUMP32 koşulu değerlendirilemedi; sinyal doğruluğu/target reach sonucu yok.
- Run çıktıları `paper-results/runs/52054062355/` içine yayımlandı; artifact `pump32-run-52054062355` yüklendi. Bu, strateji başarısı değil, yalnızca koşu raporunun saklandığını gösterir.
- Kontrol anında run #55 `52134113583` ve run #56 `52134228468` aynı anda `in_progress` görünüyordu. İkisi de aynı main workflow commit'i `b9e06c2` üzerinden başlatılmış; paralel koşu durumu ayrıca incelenmeli. Her iki koşunun canlı logu henüz alınamadığından bootstrap sonucu varsayılmayacak.
- Sonuç: yeni/başarılı PUMP32 sinyali yok; eski RIVERUSDT/STRKUSDT/CYSUSDT outcome doğrulaması da bu koşudan çıkmadı. Bir sonraki teknik adım Binance REST 451 yerine erişilebilir gerçek veri kaynağını doğrulamak ve workflow'un çift dispatch/örtüşen koşu üretmesini düzeltmek. Sentetik mum/forward-fill yok; eşikler değişmedi; emir yok.


## 10.215.23 — 27 Aralık 2026: GitHub Actions kaynaklı Binance HTTP 451 incelemesi ve boşa koşu önlemi

- Run #48'in tam job logu yeniden incelendi: 20/20 sembolde `https://fapi.binance.com/fapi/v1/klines` çağrısı `HTTP Error 451` ile reddedildi. WebSocket `wss://fstream.binance.com/market/stream` çalışmaya devam etti. Bu ayrım, PUMP kodunun veya GitHub API izinlerinin değil, GitHub-hosted runner'ın dış ağa çıkış IP'sinin Binance USD-M REST erişim politikası tarafından reddedildiğini güçlü biçimde gösteriyor. HTTP 451, GitHub'ın repository erişim hatası değil.
- Resmî Binance USD-M Futures dokümanı kline endpoint'i için `https://fapi.binance.com/fapi/v1/klines` adresini tanımlıyor; resmî belgelerde USD-M Futures için aynı işlevi sağlayan alternatif bir base URL doğrulanamadı. Spot API alternatif hostları USD-M Futures kline endpoint'inin yerine kullanılamaz. CryptoHFTData belgeleri Binance Futures trades verisinden dakika barı türetilebileceğini söylüyor; fakat 18 saatlik güncel 20 sembol verisi ve kesintisiz dakika kapsamı GitHub Actions üzerinde henüz test edilmediğinden çözüm kabul edilmedi.
- GitHub-hosted standart runner için workflow YAML'ında coğrafi konum seçimi bulunmadığı; GitHub'ın konum/altyapı kontrolünün self-hosted runner ile yapılabileceği değerlendirildi. Bu nedenle yalnızca GitHub-hosted runner YAML'ını değiştirerek Binance'ın bölgesel HTTP 451 reddini kesin olarak kaldırmak mümkün değil. Gerçek çözüm adayı, Binance Futures REST erişimi olan bir Avrupa/Türkiye VPS üzerinde GitHub self-hosted runner çalıştırmak; bunu kurmak için runner makinesi ve GitHub'a runner kaydı gerekir. Henüz böyle bir makine/runner kurulmadı.
- Main workflow commit'i `91df34126078bfbb5667a749b4491951bcbef37b` ile güvenlik/işletim düzeltmesi yapıldı: `concurrency.group=pump32-live-scanner`, `cancel-in-progress=true` eklendi; böylece gelecekte aynı anda birden fazla tarayıcı çalıştırılmayacak. Ayrıca scanner özetinde `ready_symbols=0` ise ardışık workflow dispatch artık yapılmayacak; REST bootstrap başarısızken 6 saatlik tekrar döngüsü duracak. En az bir sembol 1080 gerçek ardışık mumla hazır olursa handoff devam edecek.
- Bu commit, REST 451 sorununu henüz çözmez; yalnızca paralel taramayı ve başarısız bootstrap sonrası boşa tekrarları önler. Commit sonrası Actions doğrulaması henüz bekleniyor. PUMP32 eşikleri/TP/SL ve sinyal mantığı değişmedi; sentetik mum yok, emir yok.


## 10.215.24 — 27 Aralık 2026: REST bootstrap sıfır hazır sembolde erken durdurma

- Scanner commit'i `3e1eb6dd1ff5563314d415322596c94e9ef2225c` ile düzeltildi. REST bootstrap sonrası 20 sembolün hiçbirinde 1080 gerçek mum hazır değilse tarayıcı artık 359 dakika WebSocket beklemiyor; `BOOTSTRAP_ABORT` olayı yazıp açık bir `SESSION_SUMMARY` üreterek hemen çıkıyor. Böylece HTTP 451 tekrarında 6 saatlik runner tüketilmeyecek.
- Main workflow commit'i `91df34126078bfbb5667a749b4491951bcbef37b` aynı anda tek tarayıcı concurrency kuralını ve `ready_symbols=0` durumunda successor dispatch'i durdurmayı içeriyor. Commit sonrası run #57 `52164198314` başladı; log blob'u aktif koşu sırasında henüz indirilemedi. Bu run'ın scanner checkout'u erken-abort değişikliğinden önce başlamış olabilir; sonraki run doğrulaması gerekir.
- Gerçek kök neden için sonuç değişmedi: GitHub-hosted runner'dan Binance USD-M REST 451; GitHub YAML'ında standart hosted runner'ın ülkesini/çıkış IP'sini seçen bir ayar bulunmuyor. Gerçek ağ çözümü, erişim olan Avrupa/Türkiye VPS üzerinde GitHub self-hosted runner kaydıdır. Bu makine henüz sağlanmadı; dolayısıyla REST 451'in çözüldüğü iddia edilmiyor.
- Test durumu: erken-abort kodu commit edildi ancak Actions üzerinde henüz çalışıp doğrulanmadı. Strateji parametreleri değişmedi, sentetik mum yok, emir yok.


## 10.215.25 — 27 Aralık 2026: CryptoHFTData arşiv erişim hatasının ayrıştırılması

- Önceki CryptoHFTData koşusu #50654166472'nin tam job logu incelendi. Runner eastus2 bölgesindeydi; Binance WebSocket bağlantısı açılmıştı. Ancak WAITING_FOR_HOURLY_ARCHIVE olayı 17:03–18:44 UTC boyunca tekrarlandı ve BTCUSDT için saatlik Parquet dosyası hazır görülmedi. Scanner 18:44 UTC'de TimeoutError ile durdu; archive_bytes=0, trade_rows=0, ready_symbols=0, signals_detected=0. Bu bir PUMP32 sinyal testi değildir.
- CryptoHFTData'nın güncel REST belgeleri dosya şablonunu binance_futures/YYYY-MM-DD/HH/BTCUSDT_trades.parquet, anonim indirme limitini 60 istek/dakika ve saatlik dosyanın kapanıştan yaklaşık 15 dakika sonra yayınlandığını belirtiyor. Önceki logda HTTP durum kodu/body kaydedilmediği için 404, 403, 429, bağlantı sorunu veya yanlış dosya anahtarı ayrıştırılamamıştı.
- Bu belirsizliği gidermek için yalnızca mevcut .github/workflows/pump32-cryptohft-backfill.yml güncellendi: commit ae9193fed3d0696bbabed212606b21742a31b20e ile bilinen tarihli örnek dosya, güncel UTC saat dosyası ve önceki saat dosyası için HTTP kodu/byte/parquet okunabilirliği probe adımı eklendi. Push tetiklemesinde tarayıcı süresi 1 dakikaya, arşiv bekleme sınırı 5 dakikaya indirildi; elle workflow_dispatch varsayılanı 359 dakika olarak kaldı.
- Ardından arşiv bekleme argümanının push tanısında gerçekten 5 dakika olmasını sağlayan düzeltme commit'i 6e70bf5c69db6fd27de515915528e2a7619dc8b9 ile işlendi. Bu yalnızca tanı amaçlı kısa koşudur; PUMP32 eşikleri/TP/SL değiştirilmedi.
- Test durumu: **uygulandı, Actions tanı sonucu bekleniyor** — HTTP erişim probe'ları ve kısa scanner koşusu. **Henüz test edilmedi/başarılmadı** — 1080 ardışık gerçek mum, hazır sembol, sinyal, +20% hedef veya -10% stop outcome. Sonraki adım, Actions logundaki üç probe sonucuna göre kaynağın erişim mi, saatlik dosya yayın gecikmesi mi, dosya/şema mı olduğunu ayırmak.
- Emir gönderimi yok. Sentetik mum/forward-fill yok. MEAFLOW etkilenmedi.


## 10.215.26 — 28 Aralık 2026: CryptoHFTData erişimi doğrulandı; saatlik yayın gecikmesi nedeniyle bootstrap beklemesi düzeltildi

- Run #24 `52165124201` tam job loguyla incelendi. Tanı probe sonuçları:
  - Bilinen geçmiş BTCUSDT dosyası `binance_futures/2026-12-04/23/BTCUSDT_trades.parquet`: HTTP 200, 30.507.519 byte, Parquet okundu, 3.856.540 trade satırı.
  - Önceki tamamlanmış saat `2026-12-27/19`: HTTP 200, 519.819 byte, Parquet okundu, 80.318 trade satırı.
  - O anki açık saat `2026-12-27/20`: HTTP 404, 45 byte. Bu, dosyanın henüz yayımlanmamış olmasıyla uyumlu; genel API erişim engeli değil.
- Scanner bu nedenle 20:00 UTC dosyasını 5 dakika bekledi, `WAITING_FOR_HOURLY_ARCHIVE` olayını tekrarladı ve 20:18:28 UTC'de TimeoutError ile durdu. Summary: `archive_bytes=0`, `trade_rows=0`, `ready_symbols=0`, `signals_detected=0`. Bu bir strateji testi değildir; 1080 gerçek mum ve sinyal outcome doğrulanmadı.
- Kök neden düzeltmesi: workflow commit'i `ccc2d18195f2295b2243b9ff9362f38066971cd3`. Push tanı koşusunda arşiv bekleme sınırı 5 dakika yerine 100 dakika yapıldı. CryptoHFTData saatlik dosyaları saat kapanışından sonra yayımlandığı için mevcut saat dosyasına erken 404 gelmesi normal kabul ediliyor. 100 dakika, kapanmış saatlik dosyanın yayın gecikmesini beklemek için tanımlandı; scanner'ın 1080 gerçek dakika, canlı OHLC örtüşmesi ve +60.000 ms süreklilik kontrolleri değiştirilmedi.
- Durum: **doğrulandı** — CryptoHFTData geçmiş dosya erişimi, HTTP 200, Parquet okuma ve trade satırları. **düzeltildi, Actions testi bekliyor** — 100 dakikalık yayın gecikmesi beklemesi. **henüz test edilmedi/başarılmadı** — 20 sembolde 1080 ardışık gerçek mum, hazır sembol, PUMP32 sinyali, +20% hedef/-10% stop 48 saat outcome.
- PUMP32 eşikleri aynen korundu: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat. Emir gönderimi yok; sentetik mum/forward-fill yok; MEAFLOW etkilenmedi.


## 10.215.27 — 29 Aralık 2026: PUMP32 1079/1080 dakika sınır hatası düzeltildi

- CryptoHFTData yayın bekleme düzeltmesinden sonraki Actions run #52167804428 tamamlandı; tanı adımı başarılı. Bilinen geçmiş dosya HTTP 200 (30.507.519 byte; 3.856.540 trade satırı), önceki saat HTTP 200 (519.819 byte; 80.318 satır), henüz açık saat HTTP 404 (45 byte).
- Scanner 100 dakikalık beklemeyi tamamladı ve saatlik arşiv yayınlandı. Ancak 20/20 sembol aynı kod hatasıyla reddedildi: `expected exactly 1080 minute bars, got 1079`. Summary: `ready_symbols=0`, `archive_bytes=0`, `trade_rows=0`, `signals_detected=0`. Strateji testi değil.
- Kök neden: Python `range(start, stop, step)` üst sınırı hariç tutar. Beklenen aralığın stop değeri `target_hour_ms + 3600_000 - 60_000` olduğundan 18 saatlik aralıkta son dakika kovası dışarıda kalıyor ve 1079 mum üretiliyordu.
- Kod düzeltmesi commit `4a3e182870f9dae7493cff7afc50a33dc9868d64`: stop değeri `target_hour_ms + 3600_000` yapıldı; böylece 18 saatlik 1080 dakika açılış zamanı dahil edilir. Strateji eşikleri ve outcome parametreleri değiştirilmedi.
- Durum: **kök neden bulundu ve kod düzeltildi; Actions doğrulaması bekliyor.** 1080 gerçek dakika, live OHLC overlap, kesintisiz canlı devam, sinyal ve TP/SL outcome henüz doğrulanmadı.
- PUMP32 değişmezleri: 12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%; hedef +20%, stop -10%, 48 saat; sentetik mum/forward-fill yok; emir yok.


## 10.215.28 — 1 Ocak 2027: Binance Vision gerçek mumlarıyla boş dakika tamamlama ve PUMP32 yeniden koşusu

- PUMP32 scanner kaynak kodu incelendi. CryptoHFTData saatlik trade arşivinden gerçek 1m OHLC üretildikten sonra eksik dakika kovaları için resmî Binance Vision USD-M Futures günlük 1m kline arşivi ikinci kaynak olarak okunuyor. Yalnızca gerçek yayımlanmış OHLC kayıtları ekleniyor; CryptoHFTData ile Binance Vision'ın ortak dakikalarında open/high/low/close karşılaştırması yapılıyor. Herhangi bir uyuşmazlıkta sembol reddediliyor. Sentetik mum veya forward-fill yok.
- Bu fallback, 29 Aralık koşusunda görülen 1–3 eksik dakika sorununa yönelik kodda mevcut; ancak önceki run #52600195206 bu kodu doğrulamadan başarısız olmuştu. Run #52600195206 GitHub Actions üzerinden yeniden çalıştırma isteği başarıyla kabul edildi (1 Ocak 2027). Yeni attempt sonucu henüz alınmadı.
- Güncel kodun koşulmasıyla doğrulanacaklar: Binance Vision arşiv HTTP erişimi, ortak dakika OHLC eşleşmesi, eksik dakikaların gerçek mumlarla tamamlanması, 1080 ardışık dakika, en az 5 canlı OHLC overlap, canlı akışta kesintisiz devam ve PUMP32 sinyal üretimi. Bunların hiçbiri henüz başarılı kabul edilmiyor.
- Son doğrulanmış strateji sonucu değişmedi: 20 sembol için ready_symbols=0, signals_detected=0; PUMP32 sinyali ve TP/SL outcome yok. Bu yeniden koşu altyapı/veri bütünlüğü doğrulamasıdır; PUMP32 eşikleri (12h >=1.15%, 3h <0.5×12h, 18h dipten toparlanma >=3%), TP +20%, SL -10%, 48 saat outcome değiştirilmedi. Emir gönderimi yok.
