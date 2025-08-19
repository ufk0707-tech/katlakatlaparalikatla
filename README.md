# Görev Yöneticisi (Task Manager)

Modern, çapraz platform görev yönetimi uygulaması. Kivy ve KivyMD kullanılarak geliştirilmiştir.

## Özellikler

### 📋 Görev Yönetimi
- Kısa, orta ve uzun vadeli görev ekleme
- Görev başlığı, açıklama, hedef tarih belirleme
- Öncelik seviyeleri (Düşük, Orta, Yüksek)
- Kategori ve etiket sistemi
- Alt görev ekleme ve takibi
- Notlar ve serbest metin alanları

### 🏷️ Kategori ve Etiketler
- Önceden tanımlı kategoriler: İş, Aile, Sağlık, Eğitim
- Hashtag tabanlı etiket sistemi (#öncelikli, #acil, #kişisel)
- Renk kodlu kategori sistemi

### 🔔 Hatırlatma ve Bildirimler
- Hedef tarihe göre otomatik hatırlatmalar
- Masaüstü bildirimleri (plyer)
- Mobil platform desteği
- Özelleştirilebilir hatırlatma zamanları

### 📅 Takvim Entegrasyonu
- Günlük, haftalık, aylık görünümler
- Modern ve kullanıcı dostu takvim arayüzü
- Görev yoğunluğu göstergeleri

### 📊 İlerleme Takibi
- Tamamlanma yüzdesi hesaplama
- Kategori bazlı istatistikler
- Matplotlib ile görsel grafikler
- Haftalık/aylık/yıllık raporlar

### 🤖 Yapay Zeka Analizi
- ChatGPT entegrasyonu (OPENAI_API_KEY gerekli)
- Görev önceliklendirme önerileri
- Zaman planlama tavsiyeleri
- Motivasyon ve verimlilik ipuçları
- API anahtarı yoksa otomatik stub moduna geçiş

### 🎨 Tema Desteği
- Karanlık/Aydınlık mod
- Responsive tasarım
- Modern Material Design
- Çapraz platform uyumlu arayüz

### ☁️ Bulut Senkronizasyonu
- Supabase entegrasyonu (isteğe bağlı)
- Firebase desteği (alternatif)
- Offline çalışma modu
- Otomatik yerel veritabanı

## Teknoloji Yığını

- **Kivy 2.3.1** - Çapraz platform UI framework
- **KivyMD 1.1.1** - Material Design bileşenleri
- **SQLAlchemy 2.0.32** - Veritabanı ORM
- **Pydantic 2.8.2** - Veri validasyonu
- **Matplotlib 3.9.0** - Grafik oluşturma
- **Plyer 2.1.0** - Platform bildirimleri
- **Python-dotenv 1.0.1** - Çevre değişkeni yönetimi

### İsteğe Bağlı Bulut Servisleri
- **Supabase 2.6.0** - Bulut veritabanı
- **Firebase Admin 6.5.0** - Firebase entegrasyonu

## Kurulum

### Otomatik Kurulum (Önerilen)

**Windows:**
```cmd
run_local.bat
```

**Linux/Mac:**
```bash
./run_local.sh
```

### Manuel Kurulum

1. **Sanal ortam oluştur:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate     # Windows
```

2. **Bağımlılıkları yükle:**
```bash
pip install -r requirements.txt
```

3. **Uygulamayı çalıştır:**
```bash
python -m src.main
```

## Yapılandırma

### Çevre Değişkenleri

`.env` dosyası oluşturun (`.env.example` dosyasını kopyalayın):

```env
# OpenAI API Key (isteğe bağlı)
OPENAI_API_KEY=your_openai_api_key_here

# Supabase yapılandırması (isteğe bağlı)
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here

# Firebase yapılandırması (isteğe bağlı)
FIREBASE_CREDENTIALS_PATH=path_to_firebase_credentials.json
```

### API Anahtarları

- **OpenAI API:** AI analizi için gerekli. Yoksa otomatik stub moduna geçer.
- **Supabase:** Bulut senkronizasyonu için. Yoksa yerel SQLite kullanılır.
- **Firebase:** Supabase alternatifi. İkisinden biri yeterli.

## Kullanım

### Temel İşlemler

1. **Yeni Görev Ekleme:** Ana ekranda + butonuna tıklayın
2. **Görev Tamamlama:** Görev kartındaki ✓ butonuna tıklayın
3. **Görev Düzenleme:** Görev kartındaki ✏️ butonuna tıklayın
4. **AI Analizi:** Görev detayında "AI Analizi" butonuna tıklayın

### Ekranlar

- **Ana Ekran:** Tüm görevler, tamamlanan görevler, takvim, istatistikler
- **Görev Ekleme:** Yeni görev oluşturma veya mevcut görev düzenleme
- **Görev Detayı:** Tam görev bilgileri, alt görevler, AI analizi
- **Raporlar:** İstatistikler ve grafikler
- **Ayarlar:** Tema, bildirim, AI ve sync ayarları

## Platform Desteği

- ✅ **Windows** 10/11
- ✅ **macOS** 10.14+
- ✅ **Linux** (Ubuntu, Debian, Fedora, vb.)
- ✅ **Android** 6.0+ (Buildozer ile)
- ✅ **iOS** 12.0+ (kivy-ios ile)

## Geliştirme Notları

### Önemli Tasarım Kararları

1. **Widget Animasyonları:** Tüm özel animasyon property'leri kendi widget sınıflarında tanımlı
2. **Tema Yönetimi:** ThemeHelper sınıfı ile tutarlı stil yönetimi
3. **Renk Sistemi:** Hex string formatında renkler, otomatik RGBA dönüşümü
4. **MDTextField Modları:** Sadece geçerli modlar kullanılıyor (line, rectangle, round, fill)
5. **Deprecated Widget'lar:** ActionBar/ActionButton kullanılmıyor

### Hata Önleme

- Tüm custom property'ler widget sınıfında tanımlı
- ThemeHelper ile tutarlı stil yönetimi
- Güvenli animasyon property'leri (scale_x, scale_y, opacity)
- API anahtarı kontrolü ve fallback mekanizmaları

### Dosya Yapısı

```
project_root/
├── requirements.txt          # Sabit sürüm bağımlılıkları
├── README.md                # Bu dosya
├── run_local.bat            # Windows kurulum scripti
├── run_local.sh             # Linux/Mac kurulum scripti
├── .env.example             # Örnek çevre değişkenleri
└── src/
    ├── main.py              # Ana giriş noktası
    ├── app.py               # MDApp sınıfı
    ├── core/                # Temel modüller
    │   ├── database.py      # SQLAlchemy modelleri
    │   ├── models.py        # Pydantic şemaları
    │   ├── repo.py          # CRUD katmanı
    │   ├── settings.py      # Yapılandırma
    │   ├── theme.py         # Tema yardımcısı
    │   ├── utils.py         # Yardımcı fonksiyonlar
    │   └── notifications.py # Bildirim servisi
    ├── services/            # Harici servisler
    │   ├── ai.py            # ChatGPT entegrasyonu
    │   ├── sync_supabase.py # Bulut senkronizasyonu
    │   └── calendar_adapter.py # Takvim veri sağlayıcı
    ├── ui/                  # Kullanıcı arayüzü
    │   ├── widgets/         # Özel widget'lar
    │   │   ├── animated_button.py
    │   │   └── cards.py
    │   ├── screens/         # Ekranlar
    │   │   ├── home.py
    │   │   ├── add_task.py
    │   │   ├── task_detail.py
    │   │   ├── report.py
    │   │   └── settings.py
    │   └── kv/              # KV layout dosyaları
    │       ├── base.kv
    │       ├── home.kv
    │       ├── add_task.kv
    │       ├── task_detail.kv
    │       ├── report.kv
    │       └── settings.kv
    ├── assets/              # Statik dosyalar
    │   ├── icons/
    │   ├── fonts/
    │   ├── images/
    │   └── charts/          # Matplotlib çıktıları
    └── data/
        ├── app.db           # SQLite veritabanı (otomatik oluşur)
        └── seed.sql         # Örnek veri scripti
```

## Lisans

Bu proje eğitim amaçlı geliştirilmiştir.

## Katkıda Bulunma

1. Projeyi fork edin
2. Feature branch oluşturun
3. Değişikliklerinizi commit edin
4. Pull request gönderin

## Sorun Giderme

### Yaygın Sorunlar

1. **ModuleNotFoundError:** `pip install -r requirements.txt` çalıştırın
2. **Bildirim çalışmıyor:** Plyer kurulumunu kontrol edin
3. **AI analizi çalışmıyor:** OPENAI_API_KEY ayarlayın veya stub modu kullanın
4. **Tema hataları:** ThemeHelper kullanımını kontrol edin

### Destek

Sorunlar için GitHub Issues kullanın veya geliştirici ile iletişime geçin.