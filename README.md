# GTÜ Cyber · Instagram

Fotoğrafları ekle, ne istediğini yaz ve aynı sohbette düzenlemeleri iste. Tek talimat dosyası marka rehberini ve altı şablonu içerir.

**[AJAN.md dosyasını aç](https://raw.githubusercontent.com/HeyImBG/gtucyber-instagram/main/AJAN.md) · [Şablonlar](skills/gtucyber-instagram/Şablonlar/) · [Marka kimliği](skills/gtucyber-instagram/references/brand.md)**

## Tek sohbette başla

Fotoğraflarını ekle. Şu mesajı kopyalayıp etkinliğine göre değiştir.

```text
https://raw.githubusercontent.com/HeyImBG/gtucyber-instagram/main/AJAN.md
Bu talimatları uygula. Ekteki fotoğraflardan atölyemiz için üç karelik
bir etkinlik özeti hazırla. Grup fotoğrafı sonda olsun. Görselleri,
açıklamayı ve alternatif metinleri bu sohbette ver.
```

Ajan bağlantıyı açamıyorsa [AJAN.md](AJAN.md) dosyasını aynı sohbete ekle veya metni yapıştır. Depoyu zaten açtıysan doğrudan isteğini yazabilirsin. Ajan elindeki araçları kendisi belirler.

Düzeltme için aynı sohbette “İlk iki fotoğrafın yerini değiştir, açıklamayı kısalt” yazman yeterli. Ajan görsel düzenleyemiyorsa her kare için uygulama planı verir. Son kontrol ve Instagram'da paylaşım sende.

Marka rehberi **TASLAK** durumundayken de fotoğraf düzenlenebilir. Bu dönemde ajan doğal renklerle çalışır ve teslimi taslak olarak işaretler. Şablonların gri tonları yalnızca yerleşimi gösterir.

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
    A["Tek sohbet · Fotoğraflar ve etkinlik bilgileri"] --> B["AJAN.md · Ortak talimatlar"]
    B --> C["Şablonu seç ve marka rehberini oku"]
    C --> D{"Görsel düzenleme aracı var mı?"}
    D -->|Hayır| P["Karelere göre uygulama planı ve metinler"]
    D -->|Evet| E{"Marka ve gerekli öğeler onaylı mı?"}
    E -->|Hayır| F["Doğal düzenleme · Taslak"]
    E -->|Evet| G["Onaylı renk, yazı, kadraj ve logo kuralları"]
    F --> H["Görseller, açıklama ve alternatif metinler"]
    G --> H
    H --> I{"Marka, izin, içerik ve dosya kontrolleri geçti mi?"}
    I -->|Hayır| J["TASLAK · Eksikleri bildir"]
    I -->|Evet| K["PAYLAŞIMA HAZIR · Üyeye teslim"]
    J -->|Eksikler tamamlandı| C
    K -->|Aynı sohbette düzeltme| C
```

## Marka ve şablon bakımı

1. [brand.md](skills/gtucyber-instagram/references/brand.md) içinde kulübün kararlarını yaz. Kullanılmayan öğelere `KAPALI` yaz. Herkese dağıtma hakkınız olan dosyaları beceri altında `assets/` klasörüne koy. Diğer dosyaları yerel olarak sağla.
2. Ekip onayından sonra revizyon, onaylayan rol ve tarihi gir. Durum satırını `Durum: ONAYLI` yap. Yeni kararlar beklerken tekrar `TASLAK` kullan.
3. Yeni şablon için aynı adlı bir Markdown ve SVG çifti ekle. [SKILL.md](skills/gtucyber-instagram/SKILL.md) başındaki seçim tablosunu ve galeriyi güncelle. SVG içindeki `photo` grubunu ve adlandırılmış metinleri bir kopyada değiştir.
4. Depo kökünde `python3 scripts/bundle.py` çalıştır ve iki dosyayı birlikte kaydet. `SKILL.md` beceri araçlarının tanıdığı dosya adıdır. `AJAN.md` ile içeriği birebir aynıdır. Eşleşmeyi `python3 scripts/bundle.py --check` ile doğrula.

## İsteğe bağlı yerel denetim

Python ve Pillow ile çalışır. Görselleri değiştirmez. Başka ölçü için komutun sonuna örneğin `--size 1080x1080` ekle.

```sh
python3 -m pip install Pillow
python3 skills/gtucyber-instagram/scripts/check_exports.py work/etkinlik/output/v01
```

Denetim sıra numaralarını, boyutu, dosya biçimini, renk modunu, saydamlığı, animasyonu ve EXIF verisini kontrol eder. Görselin içeriğini, diğer üst verileri ve marka uyumunu ayrıca kontrol et.
