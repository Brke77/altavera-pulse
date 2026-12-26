# ALTAVERA PULSE — Dashboard Planı

Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · Kaynak: `Belgeler\Veri_Sozlugu.md` · Veri sentetiktir

## 1. Hedef ve kullanıcılar

**Ana soru:** Portföy gelir bütçesinin neresinde, sapmayı ne yönetiyor ve hangi santraller risk taşıyor?

| Kullanıcı | İhtiyacı | Başladığı sayfa |
|---|---|---|
| Üst yönetim | Bütçe durumu, sapmanın ana nedeni, dikkat isteyen birkaç santral | Komuta Merkezi |
| Portföy yöneticileri | Santral, ülke ve teknoloji kırılımı; kayıp nedenleri; önceliklendirme | Performans, Operasyon, Risk & Fırsat |

**Kapsam:** 39 santral, 5.392,6 MW, 10 ülke, 3 teknoloji. Gerçekleşen veri 01.01.2024 – 31.10.2026, bütçe 31.12.2026'ya kadar.
**Varsayılan dönem:** 2026 (ilk 10 ay). Para birimi Euro, sayı biçimi tr-TR.

### Verinin bugünkü cevabı (2026, Ocak–Ekim)

- **Neredeyiz?** Gelir 544,7 Mn €, bütçe 557,0 Mn €. Gerçekleşme %97,8, sapma −12,3 Mn €: ◆ İzle.
- **Ne yönetiyor?** En büyük iki etki fiyat (−7,3 Mn €) ve şebeke kısıtı (−4,9 Mn €). Kaynak etkisi artı yönde (+3,8 Mn €).
  Sapma güneşte toplanıyor (−15,6 Mn €); rüzgâr ve hidro bütçenin üstünde.
- **Kim risk taşıyor?** En büyük kayıplar Tavoliere (−3,0 Mn €, trafo yangını), Pampa Sol Calama (−2,9 Mn €) ve
  Campiña (−2,8 Mn €). İleriye dönük en zayıf varlık sağlığı Évia ve Southern Uplands santrallerinde.

## 2. İş soruları

| No | Soru | Sayfa |
|---:|---|---|
| 1 | Gelir ve FAVÖK bütçenin ve önceki yılın neresinde? | Komuta Merkezi |
| 2 | Bütçe sapmasının ne kadarı kaynak, kullanılabilirlik, kısıt, performans ve fiyattan geliyor? | Komuta Merkezi, Performans |
| 3 | Sapmayı en çok hangi santraller, ülkeler ve teknolojiler yaratıyor? | Komuta Merkezi, Performans |
| 4 | Net üretim P50 bütçesine ve P90–P10 aralığına göre nasıl seyrediyor? | Performans |
| 5 | Düşük üretim kaynaktan mı, operasyondan mı kaynaklanıyor? | Performans, Bölgeler |
| 6 | Hangi pazarda fiyat yakalama düşüyor, kısıt nerede artıyor? | Bölgeler |
| 7 | Hangi bileşenler ve yükleniciler en çok kayıp yaratıyor? Onarım süresi hedefte mi? | Operasyon |
| 8 | OPEX bütçeye göre nerede ve hangi kalem yükseltiyor? | Operasyon |
| 9 | Hangi santraller hem yüksek riskli hem yüksek gelirli? | Risk & Fırsat |
| 10 | Bütçe üstü kayıpların ne kadarı geri kazanılabilir? | Risk & Fırsat |

## 3. KPI listesi

2026 değerleri Ocak–Ekim dönemidir. pandas ile hesaplandı ve Power BI ölçüleriyle karşılaştırıldı.

| KPI | İş anlamı | Hesaplama fikri | Kaynak tablo | Karşılaştırma | 2026 |
|---|---|---|---|---|---|
| Gelir | Satılan enerjinin geliri | Σ gelir_eur | fact_uretim_gunluk | Bütçe, önceki yıl | 544,7 Mn € |
| Bütçe Gelir | Aynı dönemin hedefi | Σ butce_gelir_eur; yalnızca gerçekleşen aylar | fact_butce_aylik | — | 557,0 Mn € |
| Bütçe Sapması (€ ve %) | Hedefe uzaklık | Gelir − Bütçe Gelir; bütçeye oranı | ikisi | 0 | −12,3 Mn €; −%2,2 |
| Bütçe Gerçekleşme % | Hedefin ne kadarı tuttu | Gelir ÷ Bütçe Gelir | ikisi | %100 hedef, %95 alt sınır | %97,8 |
| Yıllık Değişim % | Büyüme | Aynı ayların önceki yıl geliriyle fark | fact_uretim_gunluk | Önceki yıl | −%3,7 |
| Net Üretim (GWh) | Satılan enerji | Σ net_uretim_mwh ÷ 1.000 | fact_uretim_gunluk | P50 bütçe: 10.178 GWh | 10.053 GWh |
| Kullanılabilirlik % | Santraller üretmeye ne kadar hazırdı | 1 − (arıza + şebeke kesintisi + planlı bakım kaybı) ÷ potansiyel | fact_uretim_gunluk | 1 − bütçe kullanılabilirlik kaybı ÷ bütçe brüt: %98,35 | %98,15 |
| Kısıt Kaybı % | Şebekenin aldırmadığı enerji | Kısıt kaybı ÷ potansiyel | fact_uretim_gunluk | Bütçe: %3,50 | %4,33 |
| Gerçekleşen Fiyat (€/MWh) | Satışın ortalama fiyatı | Gelir ÷ net üretim | fact_uretim_gunluk | Bütçe gelir ÷ bütçe net: 54,73 | 54,18 |
| Fiyat Yakalama % | Piyasa satışının pazar ortalamasına göre değeri | Piyasa geliri ÷ Σ(net × (1 − PPA oranı) × pazarın günlük fiyatı) | üretim, santral, piyasa fiyatı | Önceki yıl aynı dönem: %87,6 | %86,2 |
| OPEX | İşletme gideri | Σ tutar_eur | fact_opex_aylik | Bütçe: 174,5 Mn € | 179,7 Mn € |
| FAVÖK | Faaliyet kârı | Gelir − OPEX | üretim, OPEX | Bütçe: 382,6 Mn € | 365,0 Mn € |
| FAVÖK Marjı | Gelirin kâra dönüşen payı | FAVÖK ÷ Gelir | üretim, OPEX | Bütçe: %68,7 | %67,0 |
| OPEX / MW | Kurulu güç başına gider | OPEX ÷ kurulu güç (dönem toplamı, yıllıklandırılmaz) | OPEX, santral | Bütçe: 32.352 €/MW | 33.319 €/MW |
| Plansız Arıza Adedi | Arıza sıklığı | "Plansız arıza" olaylarının sayısı | fact_olay | Önceki yıl aynı dönem: 2.496 | 2.386 |
| Ortalama Onarım Süresi (MTTR) | Onarım hızı | Kapalı plansız arızalarda ortalama sure_saat | fact_olay | Aynı arızaların ortalama hedef süresi: 40,2 saat | 64,1 saat |
| Risk Skoru (0–100) | İleriye dönük arıza riski | Bölüm 5'teki ağırlıklar | sağlık, üretim, olay | Eşik: 40 | 9 santral eşikte veya üstünde |
| Geri Kazanılabilir Gelir | Operasyonla kapatılabilecek kayıp | Santral bazında bütçeyi aşan kullanılabilirlik, kısıt ve performans kaybı × gerçekleşen fiyat | üretim, bütçe | — | 13,4 Mn € |

**Durum kuralı (gerçekleşme oranı):** ● Hedefte ≥ %100 · ◆ İzle %95–100 · ▼ Kritik < %95.

**Gelir köprüsü (Bütçe → Gerçekleşen):** ay × santral düzeyinde hesaplanır ve üç yılda da fark bırakmadan kapanır.

| Etki | Hesap | 2025 (Mn €) | 2026 (Mn €) |
|---|---|---:|---:|
| Kaynak | (Potansiyel − bütçe brüt) × bütçe fiyatı | −27,8 | +3,8 |
| Kullanılabilirlik | −(Gerçekleşen − bütçe kaybı) × bütçe fiyatı | −0,5 | −2,9 |
| Kısıt | −(Gerçekleşen − bütçe kaybı) × bütçe fiyatı | −0,8 | −4,9 |
| Performans | −(Gerçekleşen − bütçe kaybı) × bütçe fiyatı | −2,1 | −1,2 |
| Fiyat | Net üretim × (gerçekleşen − bütçe fiyatı) | −9,7 | −7,3 |
| **Toplam sapma** | Gelir − Bütçe Gelir | **−40,8** | **−12,3** |

## 4. Sayfalar

| Sayfa | İş sorusu | Ana içerik |
|---|---|---|
| Komuta Merkezi | Portföy bütçenin neresinde ve sapmayı ne yönetiyor? | Gelir halkası ve dört KPI kartı; gelir köprüsü; aylık gelir (gerçekleşen, bütçe, önceki yıl); portföy haritası; teknoloji halkaları; yönetici içgörüleri |
| Performans | Üretim ve gelir hedeften nerede, ne zaman ayrılıyor? | Metrik × zaman görünümü matrisi; net üretim ve P90–P10 aralığı; sapma tanısı; günlük ısı haritası; mevsim profili; santral sıralaması |
| Bölgeler | Hangi ülke ve pazar geride; neden fiyat mı, kısıt mı, kaynak mı? | Ülke haritası ve karnesi; fiyat yakalama; kısıt trendi; kaynak sapması; Pazar dilimleyicisi |
| Operasyon | Kayıplar hangi bileşenden geliyor, onarım hedefte mi? | Kullanılabilirlik, plansız arıza, MTTR ve OPEX / MW kartları; bileşen Pareto grafiği; kullanılabilirlik trendi; sıklık × onarım süresi; olay kayıtları |
| Risk & Fırsat | Hangi santrallere önce müdahale edilmeli, ne kazanılır? | Risk × gelir dağılımı; en riskli santraller; anomali zaman çizelgesi; risk sürücüleri; geri kazanılabilir gelir; Risk eşiği dilimleyicisi |
| Santral Profili (detaylandırma) | Bu santralde ne oluyor? | Kimlik kartı ve üç KPI; günlük üretim (potansiyel, gerçekleşen, bütçe); kayıp dağılımı; olay kaydı; filo ortalamasıyla kıyas |

Ortak filtreler: Dönem, Teknoloji, Ülke.

## 5. Veri kalitesi notları ve varsayımlar

### Kontrol sonuçları

- Bütün anahtarlar tekil. Olgu tablolarının boyutlara bağlanan hiçbir anahtarı eşleşmeden kalmıyor.
- Günlük ve aylık tablolarda eksik gün, ay veya santral yok.
- Hesaplar tutuyor: potansiyel − kayıplar = net; net × fiyat = gelir; PPA + piyasa = gelir (yalnızca yuvarlama farkı).
  Günlük bütçe toplamı aylık bütçeye, olay onarım maliyetleri MK02 "Plansız onarım" kalemine eşit.

### Dikkat edilecekler

1. **Bütçe iki ay ileride.** 2026 bütçesinin tamamı 663,0 Mn €, ilk 10 ayı 557,0 Mn €. Sapma ve gerçekleşme ölçüleri
   bütçeyi son gerçekleşen aya kadar toplar. Tam yıl bütçesi ayrı ölçü olur.
2. **Kapsam Latin Amerika'yı da içeriyor.** Portföyün ağırlığı Avrupa ve Türkiye'de; Şili ve Brezilya'da 8 santral var
   (1.340 MW; kurulu gücün %24,8'i, 2026 gelirinin %21,9'u). Hepsi portföye dahildir; harita iki bölgeyi yan yana gösterir.
3. **Aylık tablolar gün düzeyinde okunmaz.** Bütçe geliri, OPEX ve sağlık endeksi ayın ilk gününe yazılıdır. Günlük
   grafiklerde yalnızca `butce_net_uretim_mwh` kullanılır.
4. **16 açık olayın bitişi ve süresi boş.** Arıza adedine girer, MTTR'ye girmez.
5. **Olay kaybı başlangıç gününe yazılıdır.** Uzun arızalar ay sınırını aşar; dönemsel kayıp üretim tablosundan,
   bileşen kırılımı olay tablosundan okunur. Toplamları eşittir.
6. **Onarım maliyeti OPEX'in içindedir** (MK02); ayrıca eklenmez.
7. **PPA fiyatı 13 Merchant santralde boş.** PPA oranları 0 olduğu için hata değildir.
8. **Piyasa fiyatı santral değil pazar düzeyindedir.** Teknoloji filtresi bu tabloya ulaşmaz; fiyat yakalama ölçüsü
   santralin pazarı üzerinden hesaplanır.
9. **`mevsim_kuzey` Şili ve Brezilya için terstir.** Mevsim profili ay bazında çizilir.
10. **Anomali etkisi bitiş tarihini aşabilir** (AN01, AN05: süren onarımlar). AN06 erken uyarıdır; etki satırı yoktur,
    zaman çizelgesinde yine de gösterilir.
11. **2024 artık yıldır.** Yıllık değişim aynı ayların toplamıyla karşılaştırılır.

### Varsayımlar

- **Kullanılabilirlik** şebeke kesintisini de içerir; çünkü bütçede bu kayıp için ayrı bir kalem yoktur. Kesinti hariç
  tutulursa 2026 değeri %98,27 olur.
- **Risk Skoru:** %60 en zayıf bileşenin son ay sağlığı, %25 son 12 ay arıza kaybı oranı, %15 son 12 ay arıza sıklığı
  (100 MW başına). Ağırlıklar ile 25 (İzle) ve 40 (Kritik) eşikleri proje varsayımıdır. Ekim 2026'da 9 santral 40 ve
  üstünde. Portföy skoru, santral skorlarının kurulu güçle ağırlıklı ortalamasıdır.
- **Risk puanı ölçekleri:** her bileşen 0–100 puandır; 100 puanın karşılığı: sağlık endeksi 40 ve altı, arıza kaybı
  %5 ve üstü, 100 MW başına 70 ve üstü arıza. Bunlar da varsayımdır.
- **MTTR hedefi** yıllardır aşılıyor (2024'te de 62,2 saate karşı 38,6). Bu yüzden kart, hedefin yanında aylık trendi de gösterir.
- **Model:** yıldız şema, tek yönlü ilişki. 24 olası ilişkinin 22'si kurulur; Ülke → Pazar ve Bileşen → Teknoloji ikinci
  yol oluşturduğu için kurulmaz.
