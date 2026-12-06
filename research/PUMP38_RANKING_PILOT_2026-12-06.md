# PUMP38 — PUMP32 aday sıralaması ilk tarihsel pilotu (2026-12-06)

## Amaç
PUMP32 kuralını geçen adayları canlıda puanla sıralama fikrinin, mevcut PUMP24–PUMP27 geliştirme verisinde gerçekten üst sıralara daha fazla olay taşıyıp taşımadığını kontrol etmek.

## Veri ve kapsam
- Kaynak: GitHub Actions artifact 15960815175, `pump36-market-basket-development` (8,8 MB ZIP).
- Yeniden kullanılan kompakt dosya: `analysis/anchors_with_market_basket.csv`, 144 karar satırı; 24 event ve 120 control, PUMP24/PUMP25/PUMP26/PUMP27.
- Yeni veri indirilmedi. PUMP32/PUMP33/PUMP34 bağımsız holdout'ları açılmadı.
- PUMP32 aday kapısı: return_12h >= 1.15%; return_3h < 0.5 * return_12h; recovery_18h >= 3%.
- Kapıyı geçen 35 anchor: 15 event, 20 control (ham aday oranı 42.9%).

## Önceden sabitlenen keşif puanı
Yalnızca PUMP32 kapısından geçenler kendi PUMP24/PUMP25/PUMP26/PUMP27 tarama grubu içinde sıralandı. Her feature için o grupta percentile rank kullanıldı:
- recovery_18h yüksek olması daha yüksek puan;
- excess_market_12h yüksek olması daha yüksek puan;
- return_3h / return_12h oranının düşük olması daha yüksek puan.
Nihai keşif puanı bu üç percentile rank'in eşit ağırlıklı ortalaması. Bu puan yalnız sıralama içindir; eşik/filtre değildir. Puan canlıya alınmadı.

## Sonuç
Her örnek grubunda ilk 3 aday:
| Grup | PUMP32 adayı | İlk 3'te olay | İlk 5'te olay |
|---|---:|---:|---:|
| PUMP24 | 7 | 3/3 | 4/5 |
| PUMP25 | 8 | 1/3 | 2/5 |
| PUMP26 | 11 | 3/3 | 3/5 |
| PUMP27 | 9 | 1/3 | 1/5 |
| Toplam | 35 | 8/12 | 10/20 |

- Tüm PUMP32 adaylarının olay oranı 15/35 = 42.9%.
- Her gruptan ilk 3'ün birleşik olay oranı 8/12 = 66.7%; ancak yalnız 12 seçimden oluşur ve gruplar arası sonuç tutarsızdır.
- Her grupten ilk 5'in birleşik olay oranı 10/20 = 50.0%; PUMP27'de ilk 5 yalnızca 1 olay içerir.
- PUMP24 ve PUMP26'da sıralama güçlü görünürken PUMP25 ve PUMP27'de zayıftır. Bu dört küçük gruptan istikrarlı bir sıralama avantajı çıkarılamaz.
- Aynı coin birden fazla anchor'da yer alabildiğinden satırlar tamamen bağımsız değildir. Matched event/control örneklemi doğal piyasa taban oranını temsil etmez.

## Karar
**INCONCLUSIVE — canlı puanlama için PASS değil.** Bu basit eşit ağırlıklı puanlama henüz güvenilir en güçlü aday sıralayıcısı olarak kabul edilmeyecek. Bu pilot, geliştirme verisi üzerinde keşif niteliğindedir; holdout'a bakılmadı ve canlı sisteme uygulanmadı.

## Sonraki adım
Yeni özellik icat edip aynı küçük örneklemde eşik aramak yerine, PUMP32 geliştirme verisinin daha geniş ve zamansal olarak ayrılmış örneklemini oluşturmak; puanlamayı yalnız bir bölümde belirleyip daha sonraki ayrı bölümde hiç ayarlamadan doğrulamak. Yeterli örneklem oluşmazsa sıralama sistemi canlıya terfi ettirilmeyecek.

MEAFLOW72 ve ana dal değiştirilmedi. Emir/işlem açılmadı.
