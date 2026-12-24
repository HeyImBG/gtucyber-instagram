# GTÜ Cyber · Instagram

Etkinlik bilgilerini yaz, onaylı GTUCYBER tasarımıyla hazır kareleri al, aynı sohbette düzelt. Yazı, logo ve zemin beceri paketinden gelir; yapay zekâ bunları yeniden çizmez.

**[Gemini paketini indir](https://github.com/HeyImBG/gtucyber-instagram/raw/main/paket/gtucyber-instagram.zip) · [Şablonlar](skills/gtucyber-instagram/Şablonlar/) · [Marka kimliği](skills/gtucyber-instagram/references/brand.md) · [AJAN.md](AJAN.md)**

## Gemini'de kullan

Bir kez kur:

1. `gtucyber-instagram.zip` dosyasını indir. ZIP'i açma.
2. Bilgisayarda Gemini'ı aç. Sol menüden **Diğer → Özelleştir → Beceriler** sayfasına gir, **Oluştur → Beceri yükle** seç. ZIP'i pencereye sürükle ve **Devam** ile bitir.
3. Beceri açık olsun. Aynı hesapla telefondaki Gemini uygulamasında da görünür.

Sonra fotoğrafını ekle ve isteğini yaz. Beceri kendiliğinden seçilmezse `/` yazıp `gtucyber-instagram` seç.

```text
Web Sitesi Atölyesi için iki karelik duyuru hazırla. 24 Aralık Perşembe,
17.15 – 19.15, İşletme Binası. Eğitmen: Ad Soyad, fotoğrafı ekte.
Konular: tasarım, içerik, yayına hazırlık.
```

Kapaktaki kişinin arka planını Gemini kaldırır; yüz orijinal fotoğraftan gelir. Olmazsa **arka planı silinmiş PNG** ekle: iPhone'da fotoğraftaki kişiye basılı tutup paylaşman yeterli. Fotoğraf yoksa kapak kişisiz hazırlanır.

Düzeltme için aynı sohbette “Saati 18.00 yap, açıklamayı kısalt” yazman yeterli. **Paylaşmak için ZIP dosyasını indir.** Görselin üzerindeki İndir düğmesi küçük önizlemeyi kaydeder; 1080 × 1350 kareler ZIP içindedir. ZIP gelmediyse “kareleri ZIP olarak ver” yaz. Son kontrol ve Instagram'da paylaşım sende. Google, becerileri 18 yaş ve üzeri hesaplara açıyor. Tasarım güncellendiğinde listedeki eski beceriyi kaldırıp yeni ZIP'i yükle.

## Diğer ajanlar

Depoyu açabilen ajanlar (Claude Code, Codex, Gemini CLI) [AJAN.md](AJAN.md) dosyasını kendileri okur. Yalnızca AJAN.md verilen bir sohbet kareleri üretemez; metinleri ve kare içeriğini hazırlar.

**Bu depo herkese açık.** Etkinlik fotoğraflarını, katılımcı bilgilerini, özel bağlantıları ve üretilen gönderileri GitHub'a yükleme. Sohbet uygulamasına da yalnızca orada işlemeye iznin olan görselleri ver.

## Şablonlar

Başlığa tıklayıp ilgili bilgi formunu kullan. Görsele tıklayıp düzenlenebilir SVG dosyasını aç. Ajan, seçmediğin durumlarda amaca uygun şablonu bulur.

| [Fotoğraflı gönderi](skills/gtucyber-instagram/Şablonlar/fotograf.md) | [Zirve](skills/gtucyber-instagram/Şablonlar/zirve.md) | [Program](skills/gtucyber-instagram/Şablonlar/program.md) |
| :---: | :---: | :---: |
| [![Fotoğraf ve isteğe bağlı başlık](skills/gtucyber-instagram/Şablonlar/fotograf.svg)](skills/gtucyber-instagram/Şablonlar/fotograf.svg) | [![Zirve kapağı](skills/gtucyber-instagram/Şablonlar/zirve.svg)](skills/gtucyber-instagram/Şablonlar/zirve.svg) | [![Oturumlar](skills/gtucyber-instagram/Şablonlar/program.svg)](skills/gtucyber-instagram/Şablonlar/program.svg) |
| **[Konuşmacı](skills/gtucyber-instagram/Şablonlar/konusmaci.md)** | **[Atölye](skills/gtucyber-instagram/Şablonlar/atolye.md)** | **[Etkinlik özeti](skills/gtucyber-instagram/Şablonlar/ozet.md)** |
| [![Portre ve konuşma](skills/gtucyber-instagram/Şablonlar/konusmaci.svg)](skills/gtucyber-instagram/Şablonlar/konusmaci.svg) | [![Atölye katılım bilgileri](skills/gtucyber-instagram/Şablonlar/atolye.svg)](skills/gtucyber-instagram/Şablonlar/atolye.svg) | [![Fotoğraf serisi](skills/gtucyber-instagram/Şablonlar/ozet.svg)](skills/gtucyber-instagram/Şablonlar/ozet.svg) |

## İş akışı

```mermaid
flowchart TD
    A["Tek sohbet · Etkinlik bilgileri ve fotoğraf"] --> B["Beceri şablonu seçer, eksikleri sorar"]
    B --> C["is.json · Karelerin içeriği"]
    C --> D["gonderi.py · Onaylı yazı, logo, zemin ve yerleşim"]
    D -->|HATA: sığmayan veya eksik alan| C
    D --> E["Kareler, açıklama ve alternatif metinler"]
    E --> F{"İzin, içerik ve görsel kontrolleri geçti mi?"}
    F -->|Hayır| G["TASLAK · Eksikleri bildir"]
    F -->|Evet| H["PAYLAŞIMA HAZIR · Üyeye teslim"]
    G --> C
    H -->|Aynı sohbette düzeltme| C
```

## Marka ve şablon bakımı

1. Tasarım kararı değişirse [brand.md](skills/gtucyber-instagram/references/brand.md) ile [gonderi.py](skills/gtucyber-instagram/scripts/gonderi.py) dosyasını birlikte güncelle. Zemin, logo ve yazı tipi beceri altındaki `assets/` klasöründedir.
2. Ekip onayından sonra revizyonu, onaylayan rolü ve tarihi gir. Yeni kararlar beklerken durum satırını `Durum: TASLAK` yap.
3. Yeni şablon için aynı adlı bir Markdown ve SVG çifti ekle. [SKILL.md](skills/gtucyber-instagram/SKILL.md) başındaki seçim tablosunu ve galeriyi güncelle. SVG içindeki `photo` grubunu ve adlandırılmış metinleri bir kopyada değiştir.
4. Depo kökünde `python3 scripts/bundle.py` çalıştır; `SKILL.md`, `AJAN.md` ve `paket/gtucyber-instagram.zip` yenilenir. Üçünü birlikte kaydet. `SKILL.md` beceri araçlarının tanıdığı dosya adıdır. `AJAN.md` ile içeriği birebir aynıdır. Eşleşmeyi `python3 scripts/bundle.py --check` ile doğrula.

## İsteğe bağlı yerel denetim

Python ve Pillow ile çalışır. Görselleri değiştirmez. Başka ölçü için komutun sonuna örneğin `--size 1080x1080` ekle.

```sh
python3 -m pip install Pillow
python3 skills/gtucyber-instagram/scripts/check_exports.py work/etkinlik/output/v01
```

Denetim sıra numaralarını, boyutu, dosya biçimini, renk modunu, saydamlığı, animasyonu ve EXIF verisini kontrol eder. Görselin içeriğini, diğer üst verileri ve marka uyumunu ayrıca kontrol et.
