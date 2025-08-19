# Grafikler Dizini

Bu dizin matplotlib tarafından oluşturulan grafik dosyaları için kullanılır.

## Otomatik Oluşturulan Dosyalar
- `report_week.png` - Haftalık rapor grafiği
- `report_month.png` - Aylık rapor grafiği  
- `report_year.png` - Yıllık rapor grafiği

## Grafik Türleri
- **Pasta Grafiği:** Görev durumu (tamamlanan/bekleyen)
- **Çubuk Grafiği:** Öncelik dağılımı
- **Zaman Serisi:** Trend analizi (gelecek özellik)

## Teknik Detaylar
- Format: PNG
- DPI: 150 (yüksek kalite)
- Boyut: 12x6 inch (matplotlib figsize)
- Arka plan: Beyaz
- Renk paleti: Material Design uyumlu

## Temizleme
Bu dosyalar geçicidir ve uygulama her çalıştığında yeniden oluşturulur.
Manuel olarak silinebilir - otomatik yeniden oluşturulacaktır.

## Özelleştirme
Grafik stillerini `src/ui/screens/report.py` dosyasında özelleştirebilirsiniz.