# Altavera Pulse

Yenilenebilir enerji portföyü için Power BI yönetim paneli. Kurgusal bir şirketin 39 santralini (rüzgâr, güneş, hidro) 10 ülkede izler ve tek bir soruya cevap arar: **Portföy gelir bütçesinin neresinde, sapmayı ne yönetiyor ve hangi santraller risk taşıyor?**

![Gelir, üretim ve bütçe kartları](Gorseller/kartlar.png)

![Ülke haritası, anomali çizelgesi, günlük üretim takvimi ve mevsim profili](Gorseller/harita-ve-takvim.png)

Yukarıdaki kartlar hazır görsel değil, DAX ile çizilen SVG ölçüleridir.

## Raporu açma

`Rapor/AltaveraPulse.pbix` dosyasını indirip Power BI Desktop'ta açmanız yeterli; veri dosyanın içinde.

Proje dosyasıyla (`.pbip`) çalışmak için [Kullanım Kılavuzu](Belgeler/Kullanim_Kilavuzu.md)'na bakın.

## Veri ne söylüyor?

2026'nın ilk 10 ayında gelir 544,7 Mn €, bütçe 557,0 Mn €. Hedefin %97,8'i tutmuş.

- Sapmanın en büyük iki nedeni fiyat (−7,3 Mn €) ve şebeke kısıtı (−4,9 Mn €).
- Açık güneş santrallerinde toplanıyor (−15,6 Mn €). Rüzgâr ve hidro bütçenin üstünde.
- 9 santralin risk skoru kritik eşikte veya üstünde.
- Bütçeyi aşan işletme kayıplarının karşılığı 13,4 Mn €; doğru müdahaleyle geri kazanılabilecek tutar bu.

## Sayfalar

| Sayfa | Cevapladığı soru |
|---|---|
| Komuta Merkezi | Portföy bütçenin neresinde ve sapmayı ne yönetiyor? |
| Performans | Üretim ve gelir hedeften nerede, ne zaman ayrılıyor? |
| Bölgeler | Hangi ülke ve pazar geride; neden fiyat mı, kısıt mı, kaynak mı? |
| Operasyon | Kayıplar hangi bileşenden geliyor, onarım hedefte mi? |
| Risk & Fırsat | Hangi santrallere önce müdahale edilmeli, ne kazanılır? |
| Santral Profili | Bu santralde ne oluyor? (detaylandırma sayfası) |

Ayrıca santral, ay ve KPI için üç araç ipucu sayfası var.

## Teknik tarafı

- **Model:** 16 CSV'den kurulan yıldız şema, 22 tek yönlü ilişki, 126 ölçü.
- **DAX ile SVG:** 31 bileşen ölçü olarak çizilir: halka, köprü grafiği, harita, ısı takvimi, tablo içi çubuklar. Animasyonlar rapordan kapatılabilir.
- **Bütçe karşılaştırması:** bütçe yıl sonuna, gerçekleşen veri ekim sonuna kadar gider. Ölçüler bütçeyi yalnızca gerçekleşen aylar için toplar.
- **Gelir köprüsü:** kaynak, kullanılabilirlik, kısıt, performans ve fiyat etkisi santral ve ay düzeyinde hesaplanır, fark bırakmadan kapanır.
- **Zaman görünümü:** önceki yıl, yıl başından bugüne ve son 12 ay için hesaplama grubu.
- **Kod olarak rapor:** model TMDL, rapor PBIR biçiminde. İkisi de Python betikleriyle üretilir; Power BI'da elle yapılan değişiklikler üzerine yazılmaz.

```mermaid
flowchart LR
    Tarih & Santral --> U["Üretim (günlük)"]
    Tarih & Santral --> B["Bütçe (aylık)"]
    Tarih & Santral & K["Maliyet Kalemi"] --> G["Gider (aylık)"]
    Tarih & Santral & C["Bileşen"] & A["Anomali"] --> O["Olay"]
    Tarih & Santral & C --> V["Varlık Sağlığı (aylık)"]
    Tarih & Santral & A --> E["Anomali Etkisi"]
    Tarih & P["Pazar"] --> F["Piyasa Fiyatı (günlük)"]
    T["Teknoloji"] & L["Ülke"] & P --> Santral
```

## Klasörler

| Klasör | İçerik |
|---|---|
| `Rapor/` | PBIX dosyası ve Power BI projesi (PBIP) |
| `Veri/` | 16 CSV |
| `Kodlar/` | Modeli, raporu ve belgeleri üreten Python betikleri |
| `Tasarim/` | Tema, sayfa yerleşimi, zeminler, harita |
| `Belgeler/` | Plan, tasarım kuralları, ölçü listesi, veri sözlüğü, kullanım kılavuzu |

## Yeniden üretme

Gerekenler: Windows, Power BI Desktop, Python 3.12. Betikler Power BI kapalıyken çalışır.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe Kodlar\model_uret.py
.venv\Scripts\python.exe Kodlar\zemin_uret.py
.venv\Scripts\python.exe Kodlar\rapor_uret.py
```

`model_uret.py`, veri klasörünün yolunu modele kendisi yazar. Sonra `Rapor\AltaveraPulse.pbip` dosyasını açıp yenileyin.

## Doğrulama

Ana göstergeler CSV'lerden pandas ile ayrıca hesaplandı ve Power BI sonuçlarıyla karşılaştırıldı. Yıl, ay, ülke, teknoloji ve santral kırılımlarında fark çıkmadı.

| Gösterge | 2025 | 2026 (Ocak–Ekim) |
|---|---:|---:|
| Gelir | 673.821.477 € | 544.679.718 € |
| Bütçe Gerçekleşme | %94,3 | %97,8 |
| Net Üretim | 11.657,1 GWh | 10.053,4 GWh |
| Kullanılabilirlik | %98,28 | %98,15 |
| FAVÖK | 466.140.090 € | 365.004.270 € |

## Notlar

- Veri sentetiktir. Altavera Enerji kurgusal bir şirkettir; sayıların gerçek bir kurum veya santralle ilgisi yoktur.
- Durum eşikleri ve risk skorunun ağırlıkları varsayımdır. Ayrıntılar [Dashboard Planı](Belgeler/Dashboard_Plani.md)'nda.
- Ülke sınırları [Natural Earth](https://www.naturalearthdata.com/) verisinden gelir (kamu malı).

## Hazırlayan

**Sadullah Berke Türkmen** · [GitHub](https://github.com/Brke77)

Veri seti ve proje kurgusu: M. Mustafa Bolat
