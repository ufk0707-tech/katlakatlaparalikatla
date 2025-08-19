# Fontlar Dizini

Bu dizin özel fontlar için kullanılır.

## Varsayılan Fontlar
Uygulama varsayılan olarak sistem fontlarını kullanır:
- Roboto-Regular (normal metin)
- Roboto-Medium (başlıklar)

## Özel Font Ekleme

1. Font dosyalarını bu dizine kopyalayın (.ttf, .otf)
2. Theme helper'da font_name property'sini güncelleyin:

```python
# theme.py içinde
"font_name": "assets/fonts/YourCustomFont.ttf"
```

## Desteklenen Formatlar
- TTF (TrueType Font)
- OTF (OpenType Font)

## Font Lisanslama
Eklediğiniz fontların lisanslarına dikkat edin.
Ticari kullanım için uygun fontlar seçin.