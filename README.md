<div align="center">

# 📁 Dosya Düzenleyici

**Klasörlerini otomatik düzenle · Dosya isimlerini temizle · Duplicate'leri yok et**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/Lisans-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/Testler-Pytest-orange?logo=pytest)](tests/)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen)](CONTRIBUTING.md)

</div>

---

## 🤔 Neden Bu Araç?

Her bilgisayarda şöyle bir **İndirilenler** klasörü vardır:

```
İndirilenler/
├── Ekran görüntüsü 2024-03-01.png
├── Ekran görüntüsü 2024-03-01 (1).png   ← aynı dosya!
├── ödev final GERÇEK son hali v3.docx
├── IMG_20240212_094311.jpg
├── müzik indir.mp3
└── ...157 dosya daha
```

Bu araç dakikalar içinde bunu buna çevirir:

```
İndirilenler/
├── 📸 Görseller/
│   └── ekran_goruntusu_2024-03-01.png   ← duplicate silindi, isim temizlendi
├── 📄 Belgeler/
│   └── odev_final_gercek_son_hali_v3.docx
├── 🎵 Müzik/
│   └── muzik_indir.mp3
└── 📸 Görseller/
    └── img_20240212_094311.jpg
```

---

## ✨ Özellikler

| Özellik | Açıklama |
|---|---|
| 🗂️ **Otomatik Sınıflandırma** | 9 kategori (Görsel, Müzik, Video, Belge, Kod, Arşiv, Metin, Font, Veri) |
| ✍️ **İsim Temizleme** | Türkçe karakter → ASCII, boşluk → alt çizgi, özel karakter silme |
| 🔍 **Duplicate Tespiti** | SHA-256 hash ile birebir eşleşme — isim aldatamaz |
| 📅 **Tarihe Göre Düzenleme** | `--by-date` ile `YYYY-MM` alt klasörleri |
| 🧪 **Dry-Run Modu** | `--dry-run` ile önce gör, sonra uygula |
| 🎨 **Renkli Terminal** | Anlaşılır çıktı, emoji destekli |
| ⚡ **Sıfır Bağımlılık** | Sadece Python standart kütüphanesi |

---

## 🚀 Kurulum

```bash
# Repoyu klonla
git clone https://github.com/kullanici-adi/dosya-duzenleyici.git
cd dosya-duzenleyici

# (İsteğe bağlı) Sanal ortam oluştur
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Test bağımlılıklarını yükle
pip install -r requirements.txt
```

> **Gereksinim:** Python 3.10+ · Harici kütüphane yok

---

## 📖 Kullanım

### Klasörü Düzenle

```bash
# Temel kullanım
python main.py organize ~/İndirilenler

# Farklı bir hedef klasöre taşı
python main.py organize ~/İndirilenler --dest ~/Düzenli

# Tarihe göre alt klasörler oluştur (Görseller/2024-03/...)
python main.py organize ~/İndirilenler --by-date

# Önce neyin olacağını gör (hiçbir şey taşınmaz)
python main.py organize ~/İndirilenler --dry-run
```

### Dosya İsimlerini Temizle

```bash
python main.py rename ~/Belgeler

# Sadece önizle
python main.py rename ~/Belgeler --dry-run
```

**Örnek:**
```
Benim Özgeçmişim (son).PDF  →  benim_ozgecmisim_son.pdf
Tatlı çörek tarifi!.docx    →  tatli_corek_tarifi.docx
```

### Duplicate Bul ve Sil

```bash
# Listele ve onay sor
python main.py dupes ~/Fotoğraflar

# Sadece raporla, silme
python main.py dupes ~/Fotoğraflar --list-only
```

**Örnek çıktı:**
```
⚠️  3 duplicate grup, 5 fazladan dosya bulundu.

  Hash: a3f9c12b8e1d…
    ✅ Saklanacak  ~/Fotoğraflar/tatil_2023.jpg   (3,241,024 byte)
    🗑️  Silinecek  ~/Fotoğraflar/tatil_2023 (1).jpg
    🗑️  Silinecek  ~/Masaüstü/tatil_2023_kopya.jpg
```

---

## 🗂️ Proje Yapısı

```
dosya-duzenleyici/
├── main.py              # CLI giriş noktası
├── src/
│   └── organizer.py     # Çekirdek mantık
├── tests/
│   └── test_organizer.py
├── requirements.txt
└── README.md
```

---

## 🧪 Testler

```bash
# Tüm testleri çalıştır
pytest tests/ -v

# Kapsam raporu ile
pytest tests/ --cov=src --cov-report=term-missing
```

---

## 🛠️ Nasıl Çalışır?

```
Kaynak Klasör
     │
     ├─ organize_folder()  ──→  Uzantıya göre kategori tespiti
     │                           Klasör oluştur → Dosyaları taşı
     │
     ├─ rename_files()     ──→  Türkçe dönüşüm → Regex temizlik
     │                           Küçük harf → Alt çizgi normalize
     │
     └─ find_duplicates()  ──→  SHA-256 hash hesapla
                                 Aynı hash = aynı içerik → Eski olanı sil
```

**Öne Çıkan Teknik Kararlar:**

- **SHA-256 ile duplicate tespiti** — dosya adı veya boyutu değil, içerik bazlı
- **`chunk`-by-`chunk` okuma** — büyük dosyalarda bellek taşması olmaz
- **İsim çakışması koruması** — taşıma sırasında hedefte aynı isim varsa timestamp eklenir
- **`dry-run` first** — tüm bozucu işlemler önce önizlenebilir

---

## 🗺️ Yol Haritası

- [ ] GUI (Tkinter veya web arayüzü)
- [ ] Zamanlayıcı ile otomatik çalıştırma (cron / Task Scheduler)
- [ ] Kural tabanlı yapılandırma (YAML ile özel kategori tanımla)
- [ ] Geri alma (undo) özelliği
- [ ] Windows bağlamsal menü entegrasyonu

---

## 🤝 Katkı

Pull request'ler açık! Büyük değişiklikler için önce bir issue açman yeterli.

```bash
git checkout -b ozellik/yeni-bir-sey
git commit -m "feat: yeni özellik eklendi"
git push origin ozellik/yeni-bir-sey
```

---

## 📄 Lisans

[MIT](LICENSE) — Özgürce kullan, paylaş, değiştir.

---

<div align="center">
  <sub>Gerçek hayat problemini çözmek için yapıldı. ❤️</sub>
</div>
