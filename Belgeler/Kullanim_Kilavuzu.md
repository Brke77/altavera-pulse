# ALTAVERA PULSE — Kullanım Kılavuzu

Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · Veri sentetiktir; Altavera Enerji kurgusal bir şirkettir.

## 1. Raporu açma

**Yalnızca incelemek için:** `Rapor\AltaveraPulse.pbix` dosyasını Power BI Desktop'ta açın. Veri dosyanın içindedir, yenileme gerekmez.

**Proje dosyasıyla çalışmak için:**

1. `Rapor\AltaveraPulse.pbip` dosyasını açın.
2. **Verileri dönüştür > Parametreleri düzenle** ile `ProjeKlasoru` değerine depoyu indirdiğiniz klasörün yolunu yazın (sonunda `\` olmadan).
3. **Giriş > Yenile**'ye tıklayın. Proje dosyası veriyi içinde taşımaz; görseller yenilemeden sonra dolar.

**Betikleri çalıştırmak için** (Python 3.12, Power BI Desktop kurulu olmalı):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Doğru açıldığını gösteren değerler

| Gösterge | 2025 (tam yıl) | 2026 (Ocak–Ekim) |
|---|---:|---:|
| Gelir | 673.821.477 € | 544.679.718 € |
| Bütçe Gerçekleşme % | 94,3% | 97,8% |
| Net Üretim | 11.657,1 GWh | 10.053,4 GWh |
| Kullanılabilirlik % | 98,28% | 98,15% |
| FAVÖK | 466.140.090 € | 365.004.270 € |

## 2. Sayfalar

| Sayfa | Cevapladığı soru | İlk bakılacak yer |
|---|---|---|
| Komuta Merkezi | Portföy bütçenin neresinde ve sapmayı ne yönetiyor? | Gelir kartı, ardından gelir köprüsü |
| Performans | Üretim ve gelir hedeften nerede, ne zaman ayrılıyor? | Sapma tanısı, ardından santral sıralaması |
| Bölgeler | Hangi ülke ve pazar geride; neden fiyat mı, kısıt mı, kaynak mı? | Ülke haritası, ardından ülke karnesi |
| Operasyon | Kayıplar hangi bileşenden geliyor, onarım hedefte mi? | Dört KPI kartı, ardından bileşenlere göre gelir kaybı |
| Risk & Fırsat | Hangi santrallere önce müdahale edilmeli, ne kazanılır? | En riskli santraller, ardından geri kazanılabilir gelir |
| Santral Profili (gizli) | Bu santralde ne oluyor? | Kimlik kartı ve üç KPI |

Santral Profili'ni açmak için bir santrale sağ tıklayın ve **Detaylandırma > Santral Profili**'ni seçin. Bu; santral sıralaması,
arıza ve iş emirleri, en riskli santraller ile risk skoru ve gelir grafiğinde çalışır. **← Geri** düğmesi önceki sayfaya döner.

**Durum işaretleri:** ● Hedefte · ◆ İzle · ▼ Kritik. Eşikler `Belgeler\Tasarim_Sistemi.md` bölüm 6'dadır.

## 3. Filtreler ve düğmeler

Power BI Desktop'ta düğmeler **Ctrl + tıklama** ile, yayımlanan raporda tek tıklamayla çalışır.

| Denetim | Nerede | Etkisi |
|---|---|---|
| Dönem | Altı sayfa, ortak | Yılı seçer. 2026 yalnızca Ocak–Ekim'i kapsar |
| Teknoloji, Ülke | Beş ana sayfa, ortak | Bir sayfadaki seçim diğerlerinde de geçerlidir |
| Metrik | Performans | Matriste gösterilecek göstergeler |
| Zaman görünümü | Performans | Matrisin sütunları: Seçili Dönem, Önceki Yıl, Yıllık Değişim %, YBB (yıl başından bugüne), YBB Önceki Yıl, Son 12 Ay |
| Pazar | Bölgeler | Yalnızca bu sayfayı süzer |
| Bileşen | Operasyon | Yalnızca bu sayfayı süzer |
| Risk eşiği | Risk & Fırsat | Skoru seçilen değerde veya üstünde olan santralleri gösterir |
| Hareket | Sol alt köşe, ortak | SVG animasyonlarını açar veya kapatır |
| Filtreleri temizle | Beş ana sayfa | Dönem'i 2026 yapar, diğer filtreleri kaldırır; Hareket değişmez |

- Tablo veya grafikte bir öğeye tıklamak sayfadaki diğer tablo ve grafikleri süzer. SVG kartlar yalnızca dilimleyicilerden etkilenir.
- Fareyle bir santralin, ayın, ülkenin veya pazarın üzerine gelince ayrıntı kartı açılır.
- **Görünüm > Yer işaretleri** bölmesinde iki analiz hazırdır: "Kritik santraller (risk ≥ 40)" ve "2025 tam yıl".

## 4. PBIX dosyasını yenileme

Proje dosyasında yapılan değişiklikler PBIX'e kendiliğinden geçmez. Yenilemek için `.pbip` dosyasını açın, veriyi yenileyin ve
**Dosya > Farklı kaydet** ile aynı adda `.pbix` olarak kaydedin. PBIX'te yapılan değişiklikler de projeye geçmez.

## 5. Veriyi güncelleme

Yeni ay geldiğinde `Veri\` klasöründeki CSV'leri aynı ad, sütun ve biçimle (UTF-8, ondalık ayırıcı nokta) değiştirin, sonra
Power BI'da yenileyin. `dim_tarih.csv` içindeki `gerceklesen_donem` sütunu, gerçekleşen son güne kadar `True` olmalıdır; bütün
bütçe karşılaştırmaları buna göre hesaplanır.

Açılıştaki yıl `Kodlar\rapor_uret.py` içindeki `ACILIS` satırındadır. Değiştirdikten sonra Power BI kapalıyken `rapor_uret.py`
çalıştırılır.

## 6. Başka bir veri setine uyarlama

Önce proje klasörünün bir kopyasını alın ve kopyada çalışın. Betikler Power BI kapalıyken çalıştırılır.

### Tablo ve sütunlar aynıysa

1. CSV'leri değiştirin. `dim_santral` için enlem ve boylam, `dim_ulke` için `iso3`, `dim_teknoloji` için `renk_hex` dolu olmalıdır.
2. `veri_incele.py` ile anahtar ve ilişkileri kontrol edin.
3. Aşağıdaki ayarları gözden geçirin.
4. Betikleri bu sırayla çalıştırın: `harita_uret.py`, `sozluk_uret.py`, `model_uret.py`, `zemin_uret.py`, `rapor_uret.py`.
5. Kopyayı Power BI'da açın ve yenileyin. `model_uret.py`, `ProjeKlasoru` değerine kopyanın yolunu kendisi yazar.

| Ayar | Yer |
|---|---|
| Açılış yılı ve analiz yer işaretleri | `rapor_uret.py`: `ACILIS`, `YER_ISARETLERI` |
| Durum eşikleri, kritik risk skoru | `svg_uret.py`: `ESIK`, `KRITIK_RISK` |
| Risk skorunun ağırlık ve ölçekleri | `model_uret.py`: `OLCULER` içindeki "Risk ve Fırsat" ölçüleri |
| Haritanın gösterdiği bölgeler | `harita_uret.py`: `PANOLAR` |
| Sayfa adları, iş soruları, konumlar | `Tasarim\yerlesim.json` |
| Renk ve yazı tipi | `Tasarim\AltaveraPulse_Tema.json` |
| Belgedeki dönem metinleri | `sozluk_uret.py` |

Teknoloji halkaları üç teknolojiye, ülke haritası ve kaynak sapması on ülkeye göre yerleştirildi. Sayı artarsa bu kartların görünümünü
kontrol edin.

### Tablo veya sütunlar farklıysa

1. `sozluk_uret.py` (`TABLO`) ile `veri_incele.py` (`ANAHTAR`, `ILISKI`) içinde yeni yapıyı tanımlayın.
2. `model_uret.py` içinde `TABLOLAR` ve `ILISKILER` listelerini değiştirin.
3. `OLCULER` listesindeki ifadeleri yeni sütunlara bağlayın. Ölçü adlarını korursanız sayfaların çoğu değişmeden çalışır.
4. Kullanılmayacak kartları `Tasarim\yerlesim.json`, `svg_uret.py` (`BILESENLER`) ve `rapor_uret.py` (`yerlesik`) içinden çıkarın.
5. Betikleri yukarıdaki sırayla çalıştırın ve ana göstergeleri kaynak veriden ayrıca hesaplayıp karşılaştırın.

Power BI'da elle yapılan değişiklikler korunur; betikler bunların üzerine yazmaz. `Kodlar\.taban\` klasörü bunun için gereklidir, silinmez.

## 7. Eşikler ve varsayımlar

Bu değerler veriden değil proje varsayımlarından gelir; gerçek bir kullanımda işin sahibiyle gözden geçirilmelidir:

- Kullanılabilirlik farkında İzle ile Kritik arasındaki sınır: −0,5 puan
- Gider ve onarım süresinde İzle ile Kritik arasındaki sınır: hedefin 110%'u
- Risk skorunda İzle başlangıcı 25, Kritik başlangıcı 40
- Risk skorunun ağırlıkları: 60% varlık sağlığı, 25% arıza kaybı, 15% arıza sıklığı
- Risk puanlarında 100 puanın karşılığı: sağlık endeksi 40 ve altı, son 12 ayda arıza kaybı 5% ve üstü, 100 MW başına 70 ve üstü arıza

## 8. Diğer belgeler

| Belge | İçerik |
|---|---|
| `Belgeler\Dashboard_Plani.md` | KPI tanımları, kontrol değerleri, varsayımlar |
| `Belgeler\Tasarim_Sistemi.md` | Renk, yazı, durum kuralları, sayfa yerleşimleri |
| `Belgeler\Olcu_Listesi.md` | 126 ölçünün açıklaması |
| `Belgeler\Veri_Sozlugu.md` | Tablolar, sütunlar, ilişkiler |
