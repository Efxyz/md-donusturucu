# MD Dönüştürücü

Microsoft'un açık kaynak **[MarkItDown](https://github.com/microsoft/markitdown)** kütüphanesini temel alan, **sürükle-bırak** destekli, tamamen **Türkçe arayüzlü** masaüstü Markdown (`.md`) dönüştürme uygulaması.

PDF, Word, Excel, PowerPoint, HTML, CSV, JSON, EPUB, ZIP ve daha birçok dosyayı tek tıkla düzenli, aranabilir ve yapay zekâ dostu **Markdown (`.md`)** formatına dönüştürür.

---

## Neden Markdown? Bu Uygulamanın Faydaları

- **Yapay Zekâ (LLM / RAG) ile Yüksek Uyum ve Token Tasarrufu:**
  PDF, Word veya Excel gibi karmaşık belgeleri doğrudan yapay zekâ araçlarına vermek hem okunabilirliği düşürür hem de gereksiz biçimlendirme yüzünden fazla token tüketir. MD Dönüştürücü, belgelerin başlık, liste, tablo ve bağlantı yapısını koruyarak sade Markdown çıktısı üretir; ChatGPT, Claude, Gemini ve yerel LLM/RAG sistemlerinde daha doğru sonuçlar ve daha düşük token maliyeti sağlar.
- **Not Alma ve Bilgi Yönetimi Sistemlerine Hazır:**
  Üretilen `.md` dosyaları **Obsidian, Notion, Logseq, VS Code** ve **GitHub** gibi araçlarda doğrudan açılabilir, sürüm kontrolü (`git`) ile takip edilebilir ve yıllar boyunca program bağımlılığı olmadan okunabilir.
- **Tamamen Yerel ve Gizlilik Odaklı:**
  Belgeleriniz hiçbir harici çevrimiçi dönüştürme sitesine yüklenmeden doğrudan kendi bilgisayarınızda işlenir *(yalnızca ses dosyalarını yazıya dökme özelliği isteğe bağlı olarak çevrimiçi servis gerektirir; yerel modda EXIF/meta verisi çıkarılır)*.
- **Terminal Bilgisi Gerektirmez, Toplu Dönüştürme Yapar:**
  Komut satırı tabanlı MarkItDown aracını herkesin kolayca kullanabileceği modern bir masaüstü arayüzüne taşır. Tekil dosyaları veya yüzlerce dosya içeren klasörleri sürükleyip bırakarak arka planda donmadan toplu dönüştürebilirsiniz.
- **Veri Güvenliği ve Düzenli Çıktı:**
  İsterseniz klasör hiyerarşisini koruyabilir, kaynak dosyayla aynı klasöre kaydedebilir ve mevcut `.md` dosyalarının üzerine yanlışlıkla yazılmasını önleyebilirsiniz (çakışma durumunda otomatik `dosya_1.md`, `dosya_2.md` adlandırması yapar).

---

## Özellikler

- **Sürükle & Bırak:** Dosyaları ve klasörleri doğrudan pencereye veya bırakma alanına sürükleyin.
- **Klasörden Seçim ve Alt Klasör Taraması:** `Dosya Ekle` ve `Klasör Ekle` butonlarıyla toplu seçim yapın; isteğe bağlı alt klasörleri tarayın ve tekrar eden dosyaları otomatik filtreleyin.
- **Esnek Çıktı Klasörü Ayarları:** Özel çıktı klasörü seçin, alt klasör yapısını koruyun veya kaynak dosyayla aynı klasöre kaydedin. Ayarlar otomatik hatırlanır.
- **Desteklenen Türler Paneli:** Sağ panelde dönüştürülebilen tüm formatlar ve kategoriler her zaman görünür.
- **Uygulama İçi Markdown Önizleme:** Tamamlanan herhangi bir satıra çift tıklayarak oluşturulan `.md` metnini hemen inceleyin, dosyayı açın veya klasörde gösterin.
- **Donmayan Arayüz ve İptal Desteği:** Dönüştürme işlemi arka planda (`QThread`) çalışır; ilerleme çubuğunu takip edebilir ve istediğiniz an durdurabilirsiniz.
- **Konsolsuz Masaüstü Kısayolu:** Windows masaüstüne özel simgeli (`assets/app_icon.ico`) kısayol oluşturur ve siyah terminal penceresi açmadan başlatır.

---

## Desteklenen Dosya Türleri

| Kategori | Uzantılar | Açıklama |
| --- | --- | --- |
| **Belgeler ve Ofis** | `.pdf`, `.docx`, `.pptx`, `.xlsx`, `.xls`, `.msg` | PDF, Word, PowerPoint, Excel ve Outlook e-posta dosyaları |
| **Web, Veri ve Metin** | `.html`, `.htm`, `.csv`, `.json`, `.xml`, `.txt`, `.rss`, `.atom` | Web sayfaları, tablolar, yapısal veri ve düz metin |
| **E-Kitap ve Kod Defteri** | `.epub`, `.ipynb` | EPUB e-kitaplar ve Jupyter Notebook dosyaları |
| **Arşiv** | `.zip` | Arşiv içindeki desteklenen dosyaları özyinelemeli dönüştürür |
| **Görsel ve Ses** | `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`, `.bmp`, `.tif`, `.tiff`, `.mp3`, `.wav`, `.m4a` | Yerel modda EXIF/meta verisi çıkarır *(ses yazıya dökme çevrimiçi servis gerektirir)* |

---

## Kurulum (Windows / PowerShell)

**Gereksinimler:** Python 3.10–3.14 (64-bit) ve Git.

```powershell
# 1. Bu depoyu klonlayın
git clone https://github.com/Efxyz/md-donusturucu.git
cd md-donusturucu

# 2. Microsoft MarkItDown motorunu çekin
git clone --depth 1 https://github.com/microsoft/markitdown.git vendor/markitdown

# 3. Sanal ortam oluşturun
python -m venv .venv

# 4. MarkItDown ve arayüz bağımlılıklarını kurun
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e './vendor/markitdown/packages/markitdown[pdf,docx,pptx,xlsx,xls,outlook,audio-transcription]'
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 5. Masaüstü kısayolunu oluşturun (konsol penceresi olmadan başlatır)
powershell -NoProfile -ExecutionPolicy Bypass -File .\create_shortcut.ps1
```

> **Not:** `assets/app_icon.ico` depoda hazırdır. Simgeyi yeniden üretmek isterseniz `.\.venv\Scripts\python.exe assets/generate_icon.py` komutunu çalıştırabilirsiniz.

---

## Kullanım

1. Masaüstündeki **MD Dönüştürücü** kısayoluna çift tıklayın (veya komut satırından `.\.venv\Scripts\python.exe app.py` çalıştırın).
2. Dosya veya klasörleri pencereye sürükleyip bırakın ya da **`Dosya Ekle`** / **`Klasör Ekle`** butonlarını kullanın.
3. Alt kısımdan **Çıktı Klasörü**nü belirleyin ve ihtiyacınıza göre seçenekleri işaretleyin:
   - `Alt klasörleri tara`
   - `Klasör yapısını koru`
   - `Kaynakla aynı klasöre kaydet`
   - `Üzerine yaz`
4. **`MD'ye Dönüştür`** butonuna tıklayın.
5. Dönüştürme tamamlandığında ilgili satıra çift tıklayarak çıktıyı uygulama içinde önizleyin veya **`Klasörü Aç`** butonuyla çıktı dizinine gidin.

> Proje klasörünü başka bir konuma taşırsanız `create_shortcut.ps1` betiğini yeniden çalıştırarak masaüstü kısayolunu güncelleyebilirsiniz.

---

## Proje Yapısı

```text
md-donusturucu/
├── app.py                   # Uygulama giriş noktası ve global hata yakalayıcı
├── create_shortcut.ps1      # Windows masaüstü kısayolu oluşturucu
├── assets/
│   ├── app_icon.ico         # Çok çözünürlüklü uygulama simgesi (16–256 px)
│   └── generate_icon.py     # Simge üretim betiği (Pillow)
├── md_converter/
│   ├── __init__.py          # Uygulama sabitleri
│   ├── formats.py           # Desteklenen dosya türleri (tek doğruluk kaynağı)
│   ├── converter.py         # Dosya tarama, çıktı yolu ve MarkItDown dönüştürme
│   ├── settings.py          # Kalıcı ayarlar ve boyut sınırlı hata günlüğü
│   └── ui.py                # PySide6 Türkçe masaüstü arayüzü
├── tests/
│   └── test_converter.py    # Birim, gerçek dönüşüm ve arayüz duman testleri
├── pytest.ini
└── requirements.txt
```

---

## Testleri Çalıştırma

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Test paketi gerçek `.html`, `.csv`, `.xlsx`, `.pptx`, `.docx`, `.pdf` ve `.zip` dönüşümlerini, dosya/klasör tarama ve çıktı çakışma kurallarını ve arayüz duman testini (`offscreen`) kapsar.

---

## Atıf ve Lisans

- Bu uygulama dönüştürme motoru olarak Microsoft'un açık kaynak **[MarkItDown](https://github.com/microsoft/markitdown)** (MIT Lisansı) kütüphanesini kullanır. Microsoft ile resmi bir bağlantısı veya sponsorluğu yoktur.
- Bu projenin kaynak kodları **[MIT Lisansı](LICENSE)** ile lisanslanmıştır.
