# PUMP14 — 2026-12-05 olay/kontrol mikro yapı testi: durum ve düzeltmeler

## Amaç
PUMP13'ün zayıf genellenebilirlik sorununu çözmek için, dört sembolde sekiz fiyat-eşiği olayını sekiz kontrolle eşleştirip Binance USD-M Futures günlük aggTrades verisinde olay öncesi agresör akışını, aynı milisaniyede kümelenen işlemleri ve hacim yoğunlaşmasını karşılaştırmak.

Bu örneklemde "olay", doğrulanmış manipülasyon veya duyurulu pump değildir. Yalnızca 24 saat önceki referans kapanışa göre sonraki 48 saatte ilk kez +20% dakika yüksek fiyat eşiğinin aşılmasıdır.

## Olay ve kontrol örneklemi
| Sembol | Olay zamanı (UTC) | Kontrol zamanı (UTC) |
|---|---|---|
| FUSUSDT | 2026-09-18 16:00 | 2026-08-22 06:00 |
| LPTUSDT | 2026-10-10 07:00 | 2026-10-06 10:00 |
| PORTALUSDT | 2026-04-18 06:00 | 2026-05-07 08:00 |
| ZEREBROUSDT | 2026-04-16 07:00 | 2026-04-10 20:00 |

Bu, ilk 8+8 aday listesinden arşiv boyutu en düşük olacak şekilde her sembolden bir olay-kontrol çifti seçilmiş kaynak-kısıtlı alt örneklemdir. Seçim fiyat/flow özelliklerine bakılmadan yalnızca HEAD Content-Length toplamına göre yapıldı. İlk 8+8 adayın toplamı 143.676.998 byte (143,677 MB) idi. Aktif dört çift için 32 benzersiz günlük arşiv 49.621.858 byte (49,622 MB) tutuyor; 50 MB kapısının altında. Nihai analizden önce 1 dakikalık ham veride olayın gerçekten oluştuğu ve kontrolün takip eden 48 saatte +20% eşiğini aşmadığı tekrar doğrulanmalıdır. Geçersiz eşleşmeler çift olarak çıkarılmalıdır.

## Önceki olay etiketleme düzeltmesi
İlk mikro yapı pilotunda kullanılan üç anchor, 48 saatlik pencerede +20% eşiği oluşturmuyordu:
- FUS 2026-09-09: en yüksek ileri yüksek fiyat yaklaşık +4,7%.
- ZEREBRO 2026-10-12: yaklaşık +8,8%.
- PORTAL 2026-11-25: yaklaşık +8,1%.

Bu nedenle bu tarihler pump olayı olarak raporlanmayacaktır. Önceki rapordaki PORTAL 2026-12-02 02:25 +20% geçişi ifadesi de hatalıdır; doğrulanmış geçiş 2026-12-04 06:45 UTC'dir. 4 Aralık hareketinde 06:30 civarında 15 dakikalık hacim yaklaşık 3,70 milyon USDT (geriye dönük 24 saat medyanının 39,8 katı), 15 dakikalık getiri +8,8% idi. Bu, erken tahminden ziyade hareket başlangıcına yakın/onset tespitidir.

## Pilot mikro yapı gözlemleri
PORTAL 2026-12-04 06:45 UTC eşiği öncesinde:
- Son 1 saatte toplam agresör alım-satım dengesizliği yaklaşık -2,3%; 6 saatte yaklaşık -2,7%; 24 saatte yaklaşık -7,5%.
- Aynı milisaniye + aynı agresör yönünde en az iki aggTrade satırı kümesi için rush-proxy dengesizliği son 1 saatte +13,7%, 6 saatte +4,8%.
- Ancak 2026-12-02 aynı 6 saatlik kontrol penceresinde rush dengesizliği -8,3%; 2026-12-03'te -21,0%; 2026-11-25 non-event penceresinde +18,6%. Dolayısıyla pozitif rush proxy tek başına ayırt edici değildir.
- 2026-12-03 03:00 UTC'de volume_ratio >= 3, buy_imbalance >= +10%, ret_15m <= +5% keşif kuralı bir alarm verdi; sonraki 48 saatte maksimum ileri yüksek fiyat yalnızca +12,3% oldu. Bu alarm +20% hedefini yakalamadı.

Rush proxy gerçek emir kimliği değildir. Binance aggTrades orijinal emir ID'sini göstermediği için aynı milisaniye/yön kümelenmesi yalnızca vekil ölçüdür.

## İş akışı ve veri indirme durumu
İş akışı: .github/workflows/pump14-event-control.yml
Dal: research/pump14-microstructure-sample

- Run 47537356651 / commit 3fe0b215e155ce1d655203f1a28ad34ca6ce10b8 başarıyla tamamlandı; fakat bu yalnızca ön denetim adımıdır. Arşiv indirme ve analiz adımları atlandı.
- Denetim sırasında 64 URL'nin tamamı satır sonu CR karakteri nedeniyle curl: (3) URL rejected: Malformed input to a URL function hatası verdi. Bu yüzden all_head_200=False, ölçülen toplam 0 byte çıktı. Bu değer gerçek indirme boyutu değildir; geçersiz URL işleme hatasıdır.
- Bu run'da hiçbir yeni piyasa arşivi indirilmedi ve olay-kontrol sonuçları üretilmedi.
- CSV üretimi LF satır sonuna sabitlendi; Bash tarafında URL sonundaki CR temizlenecek şekilde düzeltmeler yapıldı. Son düzeltme commit'i cceee253a1dcfdbb1dacc78c2dbeae420be34460.
- İlk 8+8 HEAD denetimi 64/64 HTTP 200 ile tamamlandı ancak 143,677 MB nedeniyle indirme yapılmadı. Aktif örneklem şimdi 4 olay + 4 kontrol (32 arşiv) olarak küçültüldü; yeni workflow koşusu ve bu alt örneklemin HEAD doğrulaması bekleniyor. GitHub Actions workflow_dispatch sayfası: https://github.com/MeaAi/mea/actions/workflows/pump14-event-control.yml
- Planlanan güvenlik kapısı: 64 arşivin tümü HTTP 200 ve Content-Length taşımalı; toplam sıkıştırılmış indirme 50.000.000 byte altında olmalı. Bu koşul sağlanmazsa indirme yapılmayacak.

## Sonraki değerlendirme protokolü
1. Güncel workflow'u workflow_dispatch ile çalıştır.
2. HEAD denetiminde 64/64 HTTP 200, geçerli Content-Length ve toplam <=50 MB şartını doğrula.
3. İndirmede her ZIP'in gerçek boyutunu HEAD değeriyle eşleştir ve SHA-256 üret.
4. 1 dakikalık ham veride olay başlangıcını yeniden hesapla; olay geçersizse eşleşmiş çifti komple çıkar.
5. Kontrolün sonraki 48 saatte +20% eşiğine ulaşmadığını doğrula; ulaşırsa çifti komple çıkar.
6. Olay ve kontrol için 1/3/6/12/24 saatlik geriye dönük pencerelerde agresör imbalance, toplam quote, trade count, max-minute quote share, return, rush-buy/sell quote, rush imbalance ve rush cluster count hesapla.
7. Önce eşleştirilmiş farkları raporla; yalnızca keşif örneklemi olan 8+8 üzerinde kural seçip başarı iddiası kurma. Sonraki adım bağımsız, kronolojik OOS örneklemdir.

## Karar
INCONCLUSIVE — veri denetimi hatası giderildi, fakat genişletilmiş veri henüz indirilmedi ve karşılaştırma çalıştırılmadı. PUMP12/PUMP13 kuralları değiştirilmedi; MEAFLOW72 ana stratejisine etkisi yoktur.
