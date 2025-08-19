#!/usr/bin/env python3
"""
Proje doğrulama scripti - tüm dosyaların varlığını kontrol eder
"""
import os
import sys

def check_file_exists(filepath):
    """Dosya varlığını kontrol et"""
    exists = os.path.exists(filepath)
    size = os.path.getsize(filepath) if exists else 0
    return exists, size

def main():
    """Ana doğrulama fonksiyonu"""
    print("🔍 Görev Yöneticisi Proje Doğrulaması")
    print("=" * 50)
    
    # Kontrol edilecek dosyalar
    required_files = [
        ("requirements.txt", "Bağımlılık listesi"),
        ("README.md", "Proje dokümantasyonu"),
        ("run_local.bat", "Windows kurulum scripti"),
        ("run_local.sh", "Linux/Mac kurulum scripti"),
        (".env.example", "Örnek çevre değişkenleri"),
        ("src/main.py", "Ana giriş noktası"),
        ("src/app.py", "Uygulama sınıfı"),
        ("src/core/database.py", "Veritabanı modelleri"),
        ("src/core/models.py", "Pydantic şemaları"),
        ("src/core/repo.py", "CRUD katmanı"),
        ("src/core/settings.py", "Yapılandırma"),
        ("src/core/theme.py", "Tema yardımcısı"),
        ("src/core/utils.py", "Yardımcı fonksiyonlar"),
        ("src/core/notifications.py", "Bildirim servisi"),
        ("src/services/ai.py", "AI servisi"),
        ("src/services/sync_supabase.py", "Bulut senkronizasyonu"),
        ("src/services/calendar_adapter.py", "Takvim adaptörü"),
        ("src/ui/widgets/animated_button.py", "Animasyonlu butonlar"),
        ("src/ui/widgets/cards.py", "Kart bileşenleri"),
        ("src/ui/screens/home.py", "Ana ekran"),
        ("src/ui/screens/add_task.py", "Görev ekleme ekranı"),
        ("src/ui/screens/task_detail.py", "Görev detay ekranı"),
        ("src/ui/screens/report.py", "Rapor ekranı"),
        ("src/ui/screens/settings.py", "Ayarlar ekranı"),
        ("src/ui/kv/base.kv", "Temel KV stilleri"),
        ("src/ui/kv/home.kv", "Ana ekran KV"),
        ("src/ui/kv/add_task.kv", "Görev ekleme KV"),
        ("src/ui/kv/task_detail.kv", "Görev detay KV"),
        ("src/ui/kv/report.kv", "Rapor KV"),
        ("src/ui/kv/settings.kv", "Ayarlar KV")
    ]
    
    missing_files = []
    existing_files = []
    total_size = 0
    
    for filepath, description in required_files:
        exists, size = check_file_exists(filepath)
        
        if exists:
            existing_files.append((filepath, description, size))
            total_size += size
            print(f"✅ {filepath:<35} ({size:>6} bytes) - {description}")
        else:
            missing_files.append((filepath, description))
            print(f"❌ {filepath:<35} (missing) - {description}")
    
    print("\n" + "=" * 50)
    print(f"📊 ÖZET:")
    print(f"✅ Mevcut dosyalar: {len(existing_files)}")
    print(f"❌ Eksik dosyalar: {len(missing_files)}")
    print(f"📁 Toplam boyut: {total_size:,} bytes ({total_size/1024:.1f} KB)")
    
    if missing_files:
        print(f"\n⚠️  Eksik dosyalar:")
        for filepath, description in missing_files:
            print(f"   - {filepath} ({description})")
        return False
    else:
        print(f"\n🎉 Tüm dosyalar mevcut! Proje hazır.")
        print(f"\n🚀 Çalıştırma komutları:")
        print(f"   Windows: run_local.bat")
        print(f"   Linux/Mac: ./run_local.sh")
        print(f"   Manuel: python -m src.main")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)