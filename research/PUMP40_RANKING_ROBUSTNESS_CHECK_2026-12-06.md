# PUMP40 — PUMP38 sıralama skorunun grup-dışı sağlamlık kontrolü (2026-12-06)

## Amaç
PUMP38'in üç-feature eşit ağırlıklı percentile sıralamasının, kendi tarama grubunun dağılımına bakmadan (diğer üç grubun aday dağılımından percentile eşikleri öğrenerek) PUMP24–PUMP27 geliştirme gruplarında tutarlı sonuç verip vermediğini kontrol etmek. Bu çalışma bağımsız OOS değildir; PUMP38 ile aynı geliştirme artifact'ini yeniden kullanır ve yalnızca kırılganlık/sağlamlık teşhisidir.

## Veri
- Mevcut Actions artifact: 15960815175, `pump36_market_basket_dev.zip`, 9,170,291 byte.
- Kaynak: `analysis/anchors_with_market_basket.csv`; 144 satır (24 event, 120 control).
- PUMP32 kapısı: return_12h >= 1.15%; return_3h < 0.5 × return_12h; recovery_18h >= 3%.
- Adaylar: 35 anchor (15 event, 20 control), 18 benzersiz sembol.
- Yeni piyasa verisi indirilmedi; PUMP32/PUMP33/PUMP34 holdout'ları açılmadı.

## Test yöntemi
Her turda bir PUMP grubu dışarıda bırakıldı. Üç feature'ın percentile dönüşümü yalnızca diğer üç grubun PUMP32-aday satırlarından hesaplandı; dışarıda bırakılan gruba uygulandı. Skor:
- recovery_18h yüksek;
- excess_market_12h yüksek;
- return_3h / return_12h düşük;
- üç percentile'ın eşit ortalaması.
Her grupta top-3/top-5 ölçüldü. Eşik veya ağırlık optimize edilmedi.

## Sonuç
| Dışarıda bırakılan grup | Aday sayısı | Top-3 event | Top-3 precision | Top-5 event | Top-5 precision | Grup taban oranı |
|---|---:|---:|---:|---:|---:|---:|
| PUMP24 | 7 | 3/3 | 100.0% | 4/5 | 80.0% | 57.1% |
| PUMP25 | 8 | 0/3 | 0.0% | 2/5 | 40.0% | 37.5% |
| PUMP26 | 11 | 3/3 | 100.0% | 3/5 | 60.0% | 45.5% |
| PUMP27 | 9 | 1/3 | 33.3% | 1/5 | 20.0% | 33.3% |
| **Toplam** | **35** | **7/12** | **58.3%** | **10/20** | **50.0%** | **42.9%** |

Top-3 toplamı PUMP38'de raporlanan 8/12'den 7/12'ye indi. Top-5 aynı 10/20 kaldı; fakat PUMP25/PUMP27 gruplarında zayıf, PUMP24/PUMP26'da güçlü. Dolayısıyla skor, gruplar arasında istikrarlı değil.

## Önemli canlı-sıralama uyarısı
- 35 aday anchor yalnızca 18 benzersiz sembole ait; bazı semboller birden fazla anchor'da tekrar ediyor.
- Bir gruptaki top-5 seçimi aynı sembolü farklı anchor zamanlarıyla birden fazla kez içerebiliyor. Bu, canlı tarayıcıdaki tekil coin listesiyle aynı değerlendirme değildir.
- Her grup içinde sembol başına yalnızca en yüksek skorlu satır tutulduğunda benzersiz aday sayıları 4, 4, 6, 4'e düşüyor. Bu durumda top-3 event sonuçları sırasıyla 3/3, 0/3, 3/3, 2/3; top-5 sonuçları 4/4, 1/4, 4/5, 3/4. Bu küçük alt gruplarda aynı sembolün event/control anchor'ları arasında label çatışması da var (gruplara göre 3,3,2,1 sembol); bu nedenle tekil coin deduplikasyonu basitçe güvenilir bir bağımsız örneklem yaratmıyor.
- Bu tekrar/label çatışması, PUMP38'in top-K anchor oranlarını canlıda top-K coin precision'ı gibi yorumlamayı engelliyor.

## Karar
**FAIL — PUMP38 skorunu canlı sıralamaya terfi ettirmek için yeterli sağlamlık yok.** Grup-dışı percentile dönüşümünde performans değişken; özellikle PUMP25 ve PUMP27 zayıf. Top-K anchor sayıları aynı coinlerin tekrarlarından etkileniyor. Bu sonuç bağımsız OOS değildir ve PUMP39'un DATA-BLOCKED kararını değiştirmez.

## Sonraki adım
Aynı 144 satır üzerinde yeni ağırlık/eşik denemesi yapılmayacak. PUMP32 canlı tarayıcıya skor eklenmeyecek. Yeni sıralama iddiası için PUMP39'da kayıtlı feature-blind, kronolojik, sembol/olay purged yeni örneklem gerekir. Yeni uygun veri bulunana kadar canlı sistem yalnız PUMP32 adaylarını sıralama skoru olmadan gösterebilir.

MEAFLOW72 ve ana/default branch değişmedi. Hiçbir emir/işlem açılmadı.
