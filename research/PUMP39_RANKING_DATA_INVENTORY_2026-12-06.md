# PUMP39 — Sıralama araştırması veri envanteri ve sonraki test kapısı (2026-12-06)

## Amaç
PUMP38 pilotundan sonra, daha geniş tarihsel sıralama testi için mevcut GitHub veri/artifact havuzunun uygunluğunu denetlemek. Yeni feature/threshold taraması yapmak değil; etiket ve holdout sızıntısını önlemek.

## Denetlenen kaynaklar
1. **PUMP36 development artifact 15960815175 (8.8 MB):** 24 event + 120 control, PUMP24–PUMP27. PUMP38 pilotunda zaten kullanıldı; tekrar bağımsız doğrulama sayılamaz.
2. **PUMP34 artifact 15959961165 (147.5 MB):** 14 valid event + 69 valid control, eşleştirilmiş microstructure diagnostics. Master log PUMP32/PUMP33/PUMP34 holdout'larının kapalı olduğunu açıkça belirtiyor. Bu artifact PUMP38 skoru ayarlamak/doğrulamak için kullanılmadı. PUMP34'ün kendi OR/range kuralı 8/14 event ve 21/69 control; matched precision 27.6%; quartile sonuçları Q1 4/4 event, Q2 2/4, Q3 2/3, Q4 0/3. Bu sonuç sıralama skoru doğrulaması değildir.
3. **PUMP14 forward24h artifact 15952530467 (6.1 MB):** METIS için 24 pair validation / burstiness diagnostics ve 1,906-byte manifest. PUMP32 PUMP32-dev return/recovery feature setinin tam ve geniş coin-time event/control tablosu değil; PUMP32 sıralama testi için doğrudan birleştirilmedi.
4. **PUMP11 matched announcement sample:** 333 event anchors / 314 symbol-event dates, 314 matched controls. Etiket Telegram announcement penceresi; doğal fiyat-pump onset etiketi değil. Bu yüzden PUMP32 doğal pump hedefiyle karıştırılmadı. PUMP11 raporu da doğal pump early-warning başarısını INCONCLUSIVE olarak tanımlıyor.
5. **PUMP32/PUMP33/PUMP34 holdout'ları:** master loga göre kapalı; hiçbir holdout artifact'ı açılarak skor tuning veya validation yapılmadı.

## Karar
**DATA-BLOCKED — geçerli geniş OOS sıralama testi henüz yapılamaz.** Uygun, açık ve PUMP32 ile aynı doğal fiyat-olay etiketine sahip bağımsız geliştirme örneklemi mevcut incelenen kaynaklarda doğrulanamadı. Farklı etiketli PUMP11'i veya kapalı PUMP34 holdout'unu karıştırmak metodolojik olarak hatalı olur.

## Sıradaki doğru deney
- Yeni sinyal özelliği uydurmak yerine, PUMP32 ile aynı +20%/48h doğal fiyat-olay tanımını kullanan yeni bir feature-blind event/control örneklemi oluştur.
- Örneklem seçimini özellik değerlerinden bağımsız yap; sembol başına tekrarları kontrol et.
- Karar anında bilinen verilerle PUMP32 kapısı ve aday score hesapla; sonraki 24/48h forward outcome sadece etiket olarak kullanılsın.
- Train/score-development ve daha sonraki kronolojik OOS dönemlerini ayır; OOS üzerinde eşik veya ağırlık değiştirme.
- En az 30 bağımsız event ve 150 control hedefle; yeterli geçerli olay bulunamazsa sonuç INCONCLUSIVE olarak kalır. Bu bir araştırma tasarım hedefidir, elde edilmiş sonuç değildir.
- Canlı sıralama için önceden kaydedilmiş acceptance gate: Top-5 event precision, PUMP32 aday taban oranına göre en az 1.5x lift; en az 30 OOS event; her zaman diliminde pozitif lift; false alerts/coin-day raporu; aynı sembol/olay kümeleri arasında purging. Gate sağlanmazsa canlıya terfi yok.

MEAFLOW72 ve ana/default branch değişmedi. Canlı scanner değiştirilmedi. Hiçbir emir/işlem açılmadı.
