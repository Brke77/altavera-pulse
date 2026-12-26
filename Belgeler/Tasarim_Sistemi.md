# ALTAVERA PULSE — Tasarım Sistemi

Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · Kaynak: `Belgeler\Dashboard_Plani.md`

## 1. İlkeler

- Koyu, sakin yönetim paneli. Renk yalnızca durum, teknoloji veya vurgu anlattığında kullanılır.
- Her sayfa tek bir iş sorusunu yanıtlar. Okuma sırası soldan sağa ve yukarıdan aşağıyadır: sonuç, neden, sorumlu.
- Bir değerin durumu hiçbir zaman yalnızca renkle verilmez.

## 2. Renk rolleri

| Rol | Renk | Kullanım |
|---|---|---|
| Sayfa zemini | `#070B14` | Tuval ve sayfa dışı |
| Yüzey 1 | `#0D1322` | Kart, gezinti rayı, tablo |
| Yüzey 2 | `#131A2C` | Düğme, dilimleyici, toplam satırı |
| Yüzey 3 | `#1A2238` | Seçili ve üzerine gelinmiş öğe, araç ipucu, kılavuz çizgisi |
| Kenar | `#222C44` | 1 px kart ve denetim kenarı |
| Metin | `#EEF2FA` | Değerler, sayfa adı |
| İkincil metin | `#B3BDD3` | Kart başlığı, açıklama |
| Soluk metin | `#8691AD` | Eksen, tablo başlığı, dilimleyici etiketi |
| Vurgu ve olumlu | `#2FE0C8` | Etkin sayfa, seçim, ● Hedefte |
| Uyarı | `#F2803A` | ◆ İzle |
| Kritik | `#FF4D6D` | ▼ Kritik |
| Bilgi | `#8FA2C9` | Bağlantı, nötr not |
| Rüzgâr / Güneş / Hidro | `#7CC4FF` / `#F7D45E` / `#6F7DFF` | Yalnızca teknoloji kırılımı |
| Gerçekleşen / Bütçe / Önceki yıl | `#DDE5F3` / `#8C9AB8` / `#66728F` | Zaman serileri; bütçe her zaman kesikli |
| Isı haritası ara tonları | `#9C4A6A` / `#3A4766` / `#349497` | Günlük üretim takvimi: 85–95%, 95–105% ve 105–115% dilimleri |
| Üçüncü seri | `#5A6A94` | Risk sürücüleri: arıza sıklığı |

**Ölçülen sonuçlar**

- Üç metin renginin dört koyu yüzeydeki kontrastı en az 5,0 (gereken 4,5). `#66728F` 3,3–4,1 olduğu için metinde
  değil, yalnızca çizgide ve devre dışı öğede kullanılır.
- Teknoloji renkleri renk körlüğünde de ayrılır.
- Uyarı ile kritik renkleri birbirine yakındır; simge ve metin bu yüzden zorunludur.
- Bütçe ile önceki yıl tonları yakındır; bütçe kesikli çizilir ve serilerin adı grafikte yazılır.

## 3. Tipografi

Yazı tipi Segoe UI; başlık ve değerlerde Segoe UI Semibold. En küçük boyut 10 pt.

| Öğe | Punto | Renk |
|---|---:|---|
| Ana değer (gelir) | 40 | Metin |
| KPI değeri | 26 | Metin |
| Sayfa başlığı, halka içindeki oran | 20 | Metin |
| Kart başlığı | 12 | İkincil metin; santral adı ve içgörü cümlesi metin renginde |
| Metin, tablo değeri, düğme | 11 | Metin veya ikincil metin |
| Eksen, gösterge, dilimleyici etiketi, gezinti | 10 | Soluk veya ikincil metin |

1 pt = 1,333 px. SVG bileşenlerinde px karşılığı kullanılır (12 pt = 16 px).

## 4. Izgara ve ortak alanlar

- **Tuval:** 1920×1080. Bütün konumlar 8'in katıdır.
- **Izgara:** 12 sütun × 120 px, 24 px aralık; x 152–1856, y 120–1056. *n* sütunluk kart 144 × *n* − 24 px genişliktedir.
- **Satırlar:** üç satırlı sayfalarda 232 + 328 + 328, iki satırlı sayfalarda 456 + 456, Performans'ta 264 + 312 + 312 px.
- **Gezinti rayı:** solda 96 px; beş sayfanın simgesi ve adı. Simge ve etkin sayfanın vurgusu zeminde, sayfa adı üzerindeki şeffaf düğmededir. Alt bölüm (y 984) Hareket seçimi için ayrılmıştır.
- **Başlık alanı:** 96 px yüksekliktedir. Ortak filtreler her sayfada aynı yerdedir; sayfaya özel dilimleyiciler onların solundadır.

| Başlık bileşeni | x, y | Boyut | Tür |
|---|---|---|---|
| Sayfa adı ve iş sorusu | 152, 16 | 552×72 | Metin kutusu |
| Dönem | 1096, 16 | 240×64 | Düğme dilimleyici |
| Teknoloji | 1352, 16 | 160×64 | Açılır dilimleyici |
| Ülke | 1528, 16 | 160×64 | Açılır dilimleyici |
| Filtreleri temizle | 1704, 40 | 152×40 | Düğme |
| ← Geri | 1704, 40 | 152×40 | Düğme; yalnızca Santral Profili |

## 5. Kart yapısı

- **Yüzey:** kartı sayfa zemini çizer (`#0D1322`, 1 px kenar, 12 px köşe). Görsellerin arka planı şeffaftır.
- **İç boşluk:** yerleşik görsel, karta 16 px içeriden yerleşir (`yerlesim.json` içindeki `gorsel` alanı). SVG bileşeni
  kartın tamamını kaplar ve 16 px boşluğu kendi içinde bırakır.
- **Sıra:** başlık → ana değer → durum → bütçe ve önceki yıl farkı → küçük trend.
- Yerleşik görselde başlığı görselin kendisi, SVG'de bileşen yazar.

## 6. Durum kuralları

Durum her zaman simge ve metinle yazılır: **● Hedefte**, **◆ İzle**, **▼ Kritik**.

| Ölçü | ● Hedefte | ◆ İzle | ▼ Kritik |
|---|---|---|---|
| Bütçe gerçekleşme (gelir, üretim, FAVÖK) | ≥ %100 | %95–100 | < %95 |
| Kullanılabilirlik farkı | ≥ 0 puan | 0 ile −0,5 puan arası | < −0,5 puan |
| Gider ve onarım süresi, hedefe oran | ≤ %100 | %100–110 | > %110 |
| Risk skoru | < 25 | 25–40 | ≥ 40 |

Eşikler veriden değil proje varsayımlarından gelir. SVG bileşenleri bu eşikleri kullanır;
hepsi `Kodlar\svg_uret.py` içindeki `ESIK` tablosundadır ve oradan değiştirilir.

## 7. Sayı biçimleri

| Tür | Örnek | Biçim |
|---|---|---|
| Büyük tutar (kart) | 544,7 Mn € | `#,0.0,, "Mn €"` |
| Tutar (tablo) | 1.234.567 € | `#,0 €` |
| Fiyat | 54,18 | `#,0.00` |
| Enerji (GWh) | 10.053,4 | `#,0.0` |
| Oran | 97,8% | `0.0%` |
| Kullanılabilirlik | 98,15% | `0.00%` |
| Fark | +2,3% / -2,2% | `+0.0%;-0.0%;0.0%` |
| Boş veri | — | SVG bileşenlerinde |

Birim kart başlığında yazıyorsa değerde yinelenmez.

## 8. Grafik kuralları

- Tek değer ekseni kullanılır. Pareto grafiğinde kümülatif pay ikinci eksenle değil, etiketle verilir.
- Çizgiler 2 px; yalnızca yatay ve soluk kılavuz çizgisi; eksen başlığı yalnızca dağılım grafiğinde.
- İki veya daha çok seride gösterge bulunur. Her noktaya değer yazılmaz.
- Teknoloji renkleri filtre değişse de aynı teknolojide kalır.

### SVG bileşenleri

Her bileşen, `SVG` klasöründeki bir ölçüdür ve görüntü görseliyle gösterilir. Tablo hücreleri 120×24 px'tir.

| Ölçü | Sayfa | Boyut | Animasyon |
|---|---|---|---|
| SVG Gelir Halkası | Komuta Merkezi | 552×232 | Evet |
| SVG KPI Net Üretim | Komuta Merkezi | 264×232 | — |
| SVG KPI FAVÖK | Komuta Merkezi | 264×232 | — |
| SVG KPI Kullanılabilirlik | Komuta Merkezi | 264×232 | — |
| SVG KPI Fiyat | Komuta Merkezi | 264×232 | — |
| SVG Gelir Köprüsü | Komuta Merkezi | 552×328 | Evet |
| SVG Portföy Haritası | Komuta Merkezi | 696×328 | — |
| SVG Teknoloji Halkaları | Komuta Merkezi | 552×328 | Evet |
| SVG Yönetici İçgörüleri | Komuta Merkezi | 408×680 | — |
| SVG Sapma Tanısı | Performans | 696×264 | — |
| SVG Günlük Takvim | Performans | 984×312 | — |
| SVG Mevsim Profili | Performans | 696×312 | — |
| SVG Ülke Haritası | Bölgeler | 984×456 | — |
| SVG Kaynak Sapması | Bölgeler | 552×456 | — |
| SVG KPI Kullanılabilirlik (Geniş) | Operasyon; Santral Profili | 408×232 | — |
| SVG KPI Arıza | Operasyon | 408×232 | — |
| SVG KPI Onarım Süresi | Operasyon | 408×232 | — |
| SVG KPI OPEX | Operasyon | 408×232 | — |
| SVG Geri Kazanılabilir Gelir | Risk & Fırsat | 408×456 | Evet |
| SVG Risk Sürücüleri | Risk & Fırsat | 552×456 | — |
| SVG Anomali Çizelgesi | Risk & Fırsat | 696×456 | — |
| SVG Santral Kimliği | Santral Profili | 408×232 | — |
| SVG KPI Gelir (Geniş) | Santral Profili | 408×232 | — |
| SVG KPI Net Üretim (Geniş) | Santral Profili | 408×232 | — |
| SVG Filo Kıyası | Santral Profili | 552×328 | — |
| SVG İpucu Santral | İpucu: Santral | 480×320 | — |
| SVG İpucu Ay | İpucu: Ay | 480×320 | — |
| SVG İpucu KPI | İpucu: KPI | 400×240 | — |
| SVG Hücre Trend | Ülke karnesi | 120×24 | — |
| SVG Hücre Bütçe Gerçekleşme | Santral sıralaması, ülke karnesi | 120×24 | — |
| SVG Hücre Risk | En riskli santraller | 120×24 | — |

- **Animasyon:** halka dolumu ve çubuk büyümesi; bir kez oynar, en çok 1,3 saniye sürer. Yalnızca `Hareket` tablosunda
  Açık seçiliyken üretilir. Çizimin kendisi son değerdedir; animasyon oynamasa da görüntü doğrudur.
- **Boş veri:** kartlar "Bu seçimde veri yok" yazar; tablo hücreleri boş döner ve tabloya satır eklemez.
- **Günlük üretim takvimi:** seçimin son gerçekleşen yılını gösterir. **Mevsim profili:** birden çok yıl seçiliyse ay ortalaması.
- **Gelir köprüsü:** eksen sıfırdan başlamadığı için bütçe ve gerçekleşen çubukla değil, işaretle çizilir.
- **Harita:** ülke sınırları Natural Earth (kamu malı); kaynak ve lisans `Tasarim\harita\KAYNAK.md` dosyasındadır.

## 9. Sayfa yerleşimleri

Konumların kaynağı `Tasarim\yerlesim.json` dosyasıdır; aşağıdaki tablolar onun özetidir.

### 9.1 Komuta Merkezi

**Portföy bütçenin neresinde ve sapmayı ne yönetiyor?**

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Gelir | SVG, animasyonlu | 1–4 | 152, 120 | 552×232 | Gelir, Bütçe Gelir, Bütçe Gerçekleşme %, Bütçe Durumu, Bütçe Sapması (€), Yıllık Değişim %; Ay Başlangıcı |
| Net Üretim (GWh) | SVG | 5–6 | 728, 120 | 264×232 | Net Üretim (GWh), P50 Bütçe Üretim (GWh), Üretim Gerçekleşme %, Net Üretim Yıllık Değişim %; Ay Başlangıcı |
| FAVÖK | SVG | 7–8 | 1016, 120 | 264×232 | FAVÖK, Bütçe FAVÖK, FAVÖK Gerçekleşme %, FAVÖK Yıllık Değişim %; Ay Başlangıcı |
| Kullanılabilirlik % | SVG | 9–10 | 1304, 120 | 264×232 | Kullanılabilirlik %, Kullanılabilirlik Hedefi %, Kullanılabilirlik Farkı (puan); Ay Başlangıcı |
| Gerçekleşen Fiyat (€/MWh) | SVG | 11–12 | 1592, 120 | 264×232 | Gerçekleşen Fiyat (€/MWh), Bütçe Fiyat (€/MWh); Ay Başlangıcı |
| Gelir köprüsü | SVG, animasyonlu | 1–4 | 152, 376 | 552×328 | Bütçe Gelir, Kaynak Etkisi (€), Kullanılabilirlik Etkisi (€), Kısıt Etkisi (€), Performans Etkisi (€), Fiyat Etkisi (€), Gelir |
| Portföy haritası | SVG | 5–9 | 728, 376 | 696×328 | Gelir, Risk Skoru; Santral, Enlem, Boylam, Teknoloji |
| Teknolojiye göre gerçekleşme | SVG, animasyonlu | 1–4 | 152, 728 | 552×328 | Gelir, Bütçe Gerçekleşme %; Teknoloji |
| Aylık gelir | Yerleşik: sütun ve çizgi | 5–9 | 728, 728 | 696×328 | Gelir, Bütçe Gelir, Önceki Yıl Gelir; Ay Kısa |
| Yönetici içgörüleri | SVG | 10–12 | 1448, 376 | 408×680 | Bütçe Sapması (€), Anomali Etkisi (€); Santral, Anomali |

### 9.2 Performans

**Üretim ve gelir hedeften nerede, ne zaman ayrılıyor?** · Sayfaya özel dilimleyici: Metrik, Zaman görünümü

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Metrik ve zaman görünümü | Yerleşik: matris | 1–7 | 152, 120 | 984×264 | Satır: Metrik; sütun: Zaman görünümü |
| Sapma tanısı | SVG | 8–12 | 1160, 120 | 696×264 | Üretim Gerçekleşme %, Kaynak Sapması %, Kullanılabilirlik Farkı (puan), Kısıt Kaybı %, Bütçe Kısıt Kaybı % |
| Net üretim ve P90–P10 aralığı | Yerleşik: çizgi | 1–7 | 152, 408 | 984×312 | Net Üretim (GWh), P50 Bütçe Üretim (GWh), P90 Bütçe Üretim (GWh), P10 Bütçe Üretim (GWh); Yıl Ay |
| Santral sıralaması | Yerleşik: tablo | 8–12 | 1160, 408 | 696×312 | Gelir, Bütçe Gerçekleşme %, Bütçe Sapması (€); Santral |
| Günlük üretim takvimi | SVG | 1–7 | 152, 744 | 984×312 | Net Üretim (GWh), Üretim Gerçekleşme %; Tarih |
| Mevsim profili | SVG | 8–12 | 1160, 744 | 696×312 | Net Üretim (GWh), P50 Bütçe Üretim (GWh); Ay Kısa |

### 9.3 Bölgeler

**Hangi ülke ve pazar geride; neden fiyat mı, kısıt mı, kaynak mı?** · Sayfaya özel dilimleyici: Pazar

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Ülke haritası | SVG | 1–7 | 152, 120 | 984×456 | Gelir, Bütçe Gerçekleşme %; Ülke |
| Ülke karnesi | Yerleşik: tablo | 8–12 | 1160, 120 | 696×456 | Gelir, Bütçe Gerçekleşme %, Kısıt Kaybı %, Kaynak Sapması %; Ülke |
| Pazara göre fiyat yakalama | Yerleşik: çubuk | 1–4 | 152, 600 | 552×456 | Fiyat Yakalama %; Pazar |
| Şebeke kısıtı | Yerleşik: çizgi | 5–8 | 728, 600 | 552×456 | Kısıt Kaybı %, Bütçe Kısıt Kaybı %; Yıl Ay |
| Kaynak sapması | SVG | 9–12 | 1304, 600 | 552×456 | Kaynak Sapması %; Ülke |

### 9.4 Operasyon

**Kayıplar hangi bileşenden geliyor, onarım hedefte mi?** · Sayfaya özel dilimleyici: Bileşen

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Kullanılabilirlik % | SVG | 1–3 | 152, 120 | 408×232 | Kullanılabilirlik %, Kullanılabilirlik Hedefi %, Kullanılabilirlik Farkı (puan); Ay Başlangıcı |
| Plansız Arıza Adedi | SVG | 4–6 | 584, 120 | 408×232 | Plansız Arıza Adedi, Açık Arıza Adedi; Ay Başlangıcı |
| Ortalama Onarım Süresi (MTTR) | SVG | 7–9 | 1016, 120 | 408×232 | Ortalama Onarım Süresi (MTTR), MTTR Hedefi (saat); Ay Başlangıcı |
| OPEX / MW | SVG | 10–12 | 1448, 120 | 408×232 | OPEX / MW, Bütçe OPEX / MW, OPEX Sapması %; Ay Başlangıcı |
| Bileşenlere göre gelir kaybı | Yerleşik: çubuk | 1–7 | 152, 376 | 984×328 | Arıza Gelir Kaybı (€), etikette Arıza Kaybı Kümülatif Payı %; Bileşen |
| Kullanılabilirlik ve hedef | Yerleşik: çizgi | 8–12 | 1160, 376 | 696×328 | Kullanılabilirlik %, Kullanılabilirlik Hedefi %; Yıl Ay |
| Arıza ve iş emirleri | Yerleşik: tablo | 1–7 | 152, 728 | 984×328 | Olay Gelir Kaybı (€), Olay Onarım Maliyeti (€); Olay No, Santral, Olay Türü, Bileşen, Olay Başlangıcı, Süre (saat), Durum |
| Arıza sıklığı ve onarım süresi | Yerleşik: dağılım | 8–12 | 1160, 728 | 696×328 | Plansız Arıza Adedi, Ortalama Onarım Süresi (MTTR), Arıza Gelir Kaybı (€); Bileşen |

### 9.5 Risk & Fırsat

**Hangi santrallere önce müdahale edilmeli, ne kazanılır?** · Sayfaya özel dilimleyici: Risk eşiği

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Risk skoru ve gelir | Yerleşik: dağılım | 1–7 | 152, 120 | 984×456 | Risk Skoru, Gelir, Geri Kazanılabilir Gelir (€); Santral, Teknoloji |
| En riskli santraller | Yerleşik: tablo | 8–12 | 1160, 120 | 696×456 | Risk Skoru, En Düşük Varlık Sağlığı, Gelir, Geri Kazanılabilir Gelir (€); Santral |
| Geri kazanılabilir gelir | SVG, animasyonlu | 1–3 | 152, 600 | 408×456 | Geri Kazanılabilir Gelir (€); Santral |
| Risk sürücüleri | SVG | 4–7 | 584, 600 | 552×456 | Risk Puanı (Sağlık), Risk Puanı (Arıza Kaybı), Risk Puanı (Arıza Sıklığı), Risk Skoru; Santral |
| Anomali zaman çizelgesi | SVG | 8–12 | 1160, 600 | 696×456 | Anomali Etkisi (€); Anomali, Anomali Başlangıcı, Anomali Bitişi |

### 9.6 Santral Profili (gizli, detaylandırma)

**Bu santralde ne oluyor?**

| Kart | Tür | Sütun | x, y | Boyut | Ölçüler; alanlar |
|---|---|---|---|---|---|
| Kimlik | SVG | 1–3 | 152, 120 | 408×232 | Kurulu Güç (MW), Risk Skoru; Santral, Teknoloji, Ülke, Devreye Alma Yılı, Bakım Yüklenicisi |
| Gelir | SVG | 4–6 | 584, 120 | 408×232 | Gelir, Bütçe Gerçekleşme %; Ay Başlangıcı |
| Net Üretim (GWh) | SVG | 7–9 | 1016, 120 | 408×232 | Net Üretim (GWh), Üretim Gerçekleşme %; Ay Başlangıcı |
| Kullanılabilirlik % | SVG | 10–12 | 1448, 120 | 408×232 | Kullanılabilirlik %, Kullanılabilirlik Hedefi %; Ay Başlangıcı |
| Günlük üretim | Yerleşik: çizgi | 1–8 | 152, 376 | 1128×328 | Potansiyel Üretim (GWh), Net Üretim (GWh), P50 Bütçe Üretim (GWh); Tarih |
| Kayıp dağılımı | Yerleşik: çubuk | 9–12 | 1304, 376 | 552×328 | Kayıp Dağılımı (GWh); Kayıp Türü |
| Olay kaydı | Yerleşik: tablo | 1–8 | 152, 728 | 1128×328 | Olay Gelir Kaybı (€); Olay No, Olay Türü, Bileşen, Olay Başlangıcı, Süre (saat), Durum |
| Filo ortalamasıyla kıyas | SVG | 9–12 | 1304, 728 | 552×328 | Bütçe Gerçekleşme %, Kullanılabilirlik %, Kısıt Kaybı %, OPEX / MW |

### 9.7 Araç ipuçları

Fareyle üzerine gelinen öğenin ayrıntısını gösteren gizli sayfalardır.

| Sayfa | Boyut | Bağlı olduğu görseller |
|---|---|---|
| İpucu: Santral | 480×320 | Santral sıralaması, Arıza ve iş emirleri, Risk skoru ve gelir, En riskli santraller |
| İpucu: Ay | 480×320 | Aylık gelir, Net üretim ve P90–P10 aralığı, Şebeke kısıtı, Kullanılabilirlik ve hedef |
| İpucu: KPI | 400×240 | Ülke karnesi, Pazara göre fiyat yakalama |

### 9.8 Davranış kuralları

- **Detaylandırma:** Santral Profili, `Santral` alanıyla açılır; santral içeren üç tablo ve risk dağılım grafiği bu sayfaya gider.
  Yalnızca santral taşınır; böylece tek bir olayın süzgeci profili daraltmaz. Dönem, eşitlenen Dönem dilimleyicisinden gelir.
- **Risk eşiği:** dağılım grafiğini, en riskli santraller tablosunu, geri kazanılabilir geliri ve risk sürücülerini süzer. Anomali çizelgesi santral bazında olmadığı için etkilenmez.
- **Metrik ve Zaman görünümü:** yalnızca matrisi etkiler. Zaman görünümü bir hesaplama grubudur; diğer görsellere uygulanırsa bütün değerlerin dönemi değişir.
  Aynı nedenle matriste rapor sayfası ipucu kullanılmaz ve matriste seçim yapmak diğer görselleri süzmez.
- **Eşitleme:** Dönem ve Hareket altı sayfada, Teknoloji ve Ülke beş ana sayfada ortaktır. Sayfaya özel dilimleyiciler eşitlenmez.
- **Etkileşim:** tablo ve grafikler birbirini süzer (vurgulama değil). SVG görselleri ve dilimleyiciler tablo veya grafik seçiminden etkilenmez.
- **Gezinti:** raydaki düğmeler Sayfa gezintisi eylemini kullanır; etkin sayfanın adı kalın ve açık renktir.

### 9.9 Yer işaretleri

| Grup | Yer işareti | Sayfa | Seçim |
|---|---|---|---|
| Varsayılan görünümler | Varsayılan · (sayfa adı); beş adet | Beş ana sayfa | Dönem 2026; diğer dilimleyiciler temiz |
| Analizler | Kritik santraller (risk ≥ 40) | Risk & Fırsat | Dönem 2026, Risk eşiği 40 |
| Analizler | 2025 tam yıl | Komuta Merkezi | Dönem 2025 |

- "Filtreleri temizle" düğmesi, bulunduğu sayfanın varsayılan yer işaretini uygular.
- Yer işaretleri Hareket dışındaki bütün görsellere uygulanır ("Seçili görseller" seçeneği). "Tüm görseller" seçilirse Hareket de Açık durumuna döner.
- Tablo sıralamaları ve grafik seçimleri de sıfırlanır. Eşitlenen dilimleyiciler diğer sayfalarda da değişir.

## 10. Dosyalar

| Değişiklik | Dosya | Ardından |
|---|---|---|
| Konum, boyut, ipucu sayfası | `Tasarim\yerlesim.json` | `zemin_uret.py`, `rapor_uret.py` |
| Renk, yazı, görsel varsayılanı | `Tasarim\AltaveraPulse_Tema.json` | `zemin_uret.py`, `rapor_uret.py` |
| SVG bileşeni, durum eşiği | `Kodlar\svg_uret.py`; statik örnek `Tasarim\svg\` | `model_uret.py`, `rapor_uret.py` |
| Ülke sınırları | `Kodlar\harita_uret.py`, `Tasarim\harita\` | `harita_uret.py`, `model_uret.py` |
| Grafik ve tablo içeriği, ipucu bağlantısı | `Kodlar\rapor_uret.py` (`yerlesik`) | `rapor_uret.py` |
| Eşitleme, etkileşim, gezinti düğmesi | `Kodlar\rapor_uret.py` (`ESITLENEN`, `etkilesimler`, `gezinti_dugmesi`) | `rapor_uret.py` |
| Yer işareti | `Kodlar\rapor_uret.py` (`YER_ISARETLERI`) | `rapor_uret.py` |
| Zemin çizimi veya simge | `Kodlar\zemin_uret.py` | `zemin_uret.py`, `rapor_uret.py` |

`Tasarim\zeminler\` altındaki SVG dosyaları elle düzenlenmez.
