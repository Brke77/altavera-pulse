# ALTAVERA PULSE — Ölçü Listesi

Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · 126 ölçü, `Ölçüler` tablosunda · Üreten betik: `Kodlar\model_uret.py`

Biçimler tr-TR kültürüyle gösterilir: `#,0.0` → 1.234,5 ve `0.0%` → 97,8%. Bütçe ölçüleri, adında "Tam Yıl" yazmıyorsa yalnızca gerçekleşen ayları toplar.

## Gelir

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Gelir | `#,0 €` | Satılan enerjinin toplam geliri (PPA ve piyasa). |
| PPA Geliri | `#,0 €` | Uzun dönemli satış anlaşmalarından (PPA) gelen gelir. |
| Piyasa Geliri | `#,0 €` | Piyasada satılan enerjinin geliri. |
| PPA Payı % | `0.0%` | PPA gelirinin toplam gelir içindeki payı. |
| Gerçekleşen Fiyat (€/MWh) | `#,0.00` | Satılan her MWh için elde edilen ortalama gelir. |
| Fiyat Yakalama % | `0.0%` | Piyasa satış gelirinin, aynı üretimin pazar ortalama fiyatıyla değerine oranı. |

## Bütçe

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Bütçe Gelir | `#,0 €` | Gelir bütçesi; yalnızca gerçekleşen aylar. |
| Bütçe Gelir (Tam Yıl) | `#,0 €` | Gelir bütçesi; henüz gerçekleşmeyen aylar dahil. |
| Bütçe Sapması (€) | `#,0 €` | Gelirin bütçeden farkı; eksi değer bütçenin altıdır. |
| Bütçe Sapması % | `+0.0%` | Gelir farkının bütçeye oranı. |
| Bütçe Gerçekleşme % | `0.0%` | Gelirin bütçeyi karşılama oranı. |
| Bütçe Durumu | metin | Gerçekleşme durumu: %100 ve üstü Hedefte, %95–100 İzle, altı Kritik. |
| Bütçe Fiyat (€/MWh) | `#,0.00` | Bütçedeki ortalama satış fiyatı. |

## Gelir Köprüsü

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Kaynak Etkisi (€) | `#,0 €` | Rüzgâr, güneş ve su kaynağının bütçeden farkının gelir etkisi. |
| Kullanılabilirlik Etkisi (€) | `#,0 €` | Arıza, şebeke kesintisi ve planlı bakım kaybının bütçeden farkının gelir etkisi. |
| Kısıt Etkisi (€) | `#,0 €` | Şebeke kısıtı kaybının bütçeden farkının gelir etkisi. |
| Performans Etkisi (€) | `#,0 €` | Performans kaybının bütçeden farkının gelir etkisi. |
| Fiyat Etkisi (€) | `#,0 €` | Satış fiyatının bütçe fiyatından farkının gelir etkisi. |

## Üretim

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Net Üretim (GWh) | `#,0.0` | Şebekeye verilen ve satılan enerji. |
| P50 Bütçe Üretim (GWh) | `#,0.0` | Bütçedeki beklenen (P50) net üretim; yalnızca gerçekleşen günler. |
| P90 Bütçe Üretim (GWh) | `#,0.0` | Temkinli üretim senaryosu (P90); ay düzeyinde okunur. |
| P10 Bütçe Üretim (GWh) | `#,0.0` | İyimser üretim senaryosu (P10); ay düzeyinde okunur. |
| Üretim Gerçekleşme % | `0.0%` | Net üretimin P50 bütçesini karşılama oranı. |
| Potansiyel Üretim (GWh) | `#,0.0` | Eldeki kaynakla kayıpsız üretilebilecek enerji. |
| Bütçe Brüt Üretim (GWh) | `#,0.0` | Bütçede beklenen kayıpsız üretim. |
| Kaynak Sapması % | `+0.0%` | Kaynağın bütçede beklenenden farkı; operasyondan bağımsızdır. |
| Kısıt Kaybı (GWh) | `#,0.0` | Şebeke işletmecisinin sınırladığı üretim. |
| Kısıt Kaybı % | `0.0%` | Kısıt kaybının potansiyel üretime oranı. |
| Bütçe Kısıt Kaybı (GWh) | `#,0.0` | Bütçelenen kısıt kaybı. |
| Bütçe Kısıt Kaybı % | `0.0%` | Bütçelenen kısıt kaybının bütçe brüt üretimine oranı. |
| Performans Kaybı (GWh) | `#,0.0` | Kirlilik, buzlanma, yaşlanma gibi nedenlerle verim kaybı. |
| Bütçe Performans Kaybı (GWh) | `#,0.0` | Bütçelenen performans kaybı. |
| Kurulu Güç (MW) | `#,0.0` | Santrallerin toplam kurulu gücü. |
| Santral Sayısı | `#,0` | Seçili santral sayısı. |

## Operasyon

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Kullanılabilirlik % | `0.00%` | Enerji bazlı: arıza, şebeke kesintisi ve planlı bakım dışında üretilebilen enerjinin payı. |
| Kullanılabilirlik Hedefi % | `0.00%` | Bütçedeki kullanılabilirlik. |
| Kullanılabilirlik Farkı (puan) | `+0.00` | Kullanılabilirliğin hedeften farkı, yüzde puan. |
| Kullanılabilirlik Kaybı (GWh) | `#,0.0` | Arıza, şebeke kesintisi ve planlı bakım kaybının toplamı. |
| Bütçe Kullanılabilirlik Kaybı (GWh) | `#,0.0` | Bütçelenen kullanılabilirlik kaybı. |
| Arıza Kaybı (GWh) | `#,0.0` | Plansız arızalar yüzünden üretilemeyen enerji. |
| Şebeke Kesintisi Kaybı (GWh) | `#,0.0` | Dış kaynaklı şebeke kesintileri yüzünden üretilemeyen enerji. |
| Planlı Bakım Kaybı (GWh) | `#,0.0` | Planlı bakım sırasında üretilemeyen enerji. |
| Plansız Arıza Adedi | `#,0` | Dönemde başlayan plansız arıza sayısı; açık olaylar dahil. |
| Açık Arıza Adedi | `#,0` | Henüz kapanmamış plansız arıza sayısı. |
| Ortalama Onarım Süresi (MTTR) | `#,0.0` | Kapanan plansız arızaların ortalama süresi, saat. |
| MTTR Hedefi (saat) | `#,0.0` | Aynı arızaların bileşen hedef onarım süresi ortalaması, saat. |
| Arıza Gelir Kaybı (€) | `#,0 €` | Plansız arızaların gelir kaybı; olayın başladığı güne yazılır. |
| Onarım Maliyeti (€) | `#,0 €` | Plansız arızaların onarım gideri; OPEX'in içindedir. |
| Arıza Kaybı Kümülatif Payı % | `0.0%` | Pareto payı: gelir kaybı bu bileşen kadar veya daha büyük olan bileşenlerin toplam içindeki payı. |
| Olay Gelir Kaybı (€) | `#,0 €` | Bütün olayların gelir kaybı: plansız arıza, planlı bakım ve dış kaynaklı kesinti. Olay tablolarında kullanılır. |
| Olay Onarım Maliyeti (€) | `#,0 €` | Bütün olayların onarım gideri. Olay tablolarında kullanılır. |
| Kayıp Dağılımı (GWh) | `#,0.0` | Kayıp Türü tablosundaki her türün üretim kaybı. |

## Maliyet ve Kârlılık

| Ölçü | Biçim | Açıklama |
|---|---|---|
| OPEX | `#,0 €` | Gerçekleşen işletme gideri. |
| Bütçe OPEX | `#,0 €` | OPEX bütçesi; gerçekleşen aylar. Kalem kırılımı bütçede olmadığı için kalem seçilince boştur. |
| OPEX Sapması % | `+0.0%` | OPEX'in bütçeden farkı; artı değer bütçe aşımıdır. |
| OPEX / MW | `#,0 €` | Kurulu güç başına işletme gideri; dönem toplamıdır, yıllıklandırılmaz. |
| Bütçe OPEX / MW | `#,0 €` | Kurulu güç başına bütçe gideri. |
| FAVÖK | `#,0 €` | Faiz, amortisman ve vergi öncesi kâr: Gelir − OPEX. Ay düzeyinde okunur. |
| Bütçe FAVÖK | `#,0 €` | Bütçedeki FAVÖK; gerçekleşen aylar. |
| FAVÖK Gerçekleşme % | `0.0%` | FAVÖK'ün bütçeyi karşılama oranı. |
| FAVÖK Marjı | `0.0%` | FAVÖK'ün gelire oranı. |
| Bütçe FAVÖK Marjı | `0.0%` | Bütçe FAVÖK'ünün bütçe gelirine oranı. |

## Zaman Zekası › Gelir

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Önceki Yıl Gelir | `#,0 €` | Bir önceki yılın aynı günlerinin geliri; yalnızca gerçekleşen günlerin karşılığı. |
| Yıllık Değişim (€) | `#,0 €` | Gelirin önceki yılın aynı dönemine göre farkı. |
| Yıllık Değişim % | `+0.0%` | Gelirin önceki yılın aynı dönemine göre değişimi. |
| YBB Gelir | `#,0 €` | Yıl başından beri gelir. |
| YBB Bütçe Gelir | `#,0 €` | Yıl başından beri gelir bütçesi. |
| YBB Bütçe Gerçekleşme % | `0.0%` | Yıl başından beri gelirin bütçeyi karşılama oranı. |
| YBB Önceki Yıl Gelir | `#,0 €` | Önceki yılın başından aynı güne kadarki gelir. |
| YBB Yıllık Değişim % | `+0.0%` | Yıl başından beri gelirin önceki yıla göre değişimi. |
| Son 12 Ay Gelir | `#,0 €` | Seçili dönemin son gerçekleşen gününde biten 12 ayın geliri. |

## Zaman Zekası › Üretim

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Önceki Yıl Net Üretim (GWh) | `#,0.0` | Bir önceki yılın aynı günlerinin net üretimi. |
| Net Üretim Yıllık Değişim % | `+0.0%` | Net üretimin önceki yılın aynı dönemine göre değişimi. |
| YBB Net Üretim (GWh) | `#,0.0` | Yıl başından beri net üretim. |
| Son 12 Ay Net Üretim (GWh) | `#,0.0` | Son gerçekleşen günde biten 12 ayın net üretimi. |

## Zaman Zekası › FAVÖK

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Önceki Yıl FAVÖK | `#,0 €` | Bir önceki yılın aynı döneminin FAVÖK'ü. |
| FAVÖK Yıllık Değişim % | `+0.0%` | FAVÖK'ün önceki yılın aynı dönemine göre değişimi. |
| YBB FAVÖK | `#,0 €` | Yıl başından beri FAVÖK. |
| Son 12 Ay FAVÖK | `#,0 €` | Son gerçekleşen günde biten 12 ayın FAVÖK'ü. |

## Risk ve Fırsat

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Risk Skoru | `#,0.0` | 0–100; yüksek değer yüksek risk. %60 varlık sağlığı, %25 arıza kaybı, %15 arıza sıklığı. |
| Risk Puanı (Sağlık) | `#,0.0` | En zayıf bileşenin sağlığı 100 ise 0, 40 ve altıysa 100 puan. |
| Risk Puanı (Arıza Kaybı) | `#,0.0` | Son 12 ay arıza kaybı potansiyelin %5'i ve üstüyse 100 puan. |
| Risk Puanı (Arıza Sıklığı) | `#,0.0` | Son 12 ayda 100 MW başına 70 ve üstü arıza 100 puan. |
| En Düşük Varlık Sağlığı | `#,0.0` | Son gerçekleşen ayda en zayıf bileşenin sağlık endeksi (0–100). |
| Arıza Kaybı % (Son 12 Ay) | `0.0%` | Son 12 ayda arıza kaybının potansiyel üretime oranı. |
| Arıza Sıklığı (Son 12 Ay) | `#,0.0` | Son 12 ayda 100 MW kurulu güç başına plansız arıza sayısı. |
| Kritik Santral Sayısı | `#,0` | Risk skoru 40 ve üstü olan santral sayısı. |
| Kritik Santrallerin Geliri (€) | `#,0 €` | Risk skoru 40 ve üstü olan santrallerin seçili dönem geliri. |
| Geri Kazanılabilir Gelir (€) | `#,0 €` | Santral bazında bütçeyi aşan kullanılabilirlik, kısıt ve performans kaybının gerçekleşen fiyatla değeri. |
| Seçili Risk Eşiği | `#,0` | Risk eşiği dilimleyicisinde seçilen değer; seçim yoksa 0 (bütün santraller). |
| Risk Eşiği Süzgeci | `#,0` | Santralin risk skoru seçili eşiğe eşit veya büyükse 1; görsel süzgeci olarak kullanılır. |
| Anomali Etkisi (€) | `#,0 €` | Anomalilerin gelir etkisi; eksi değer kayıptır. |
| Anomali Etkisi (GWh) | `#,0.0` | Anomalilerin enerji etkisi; eksi değer kayıptır. |

## Bilgi

| Ölçü | Biçim | Açıklama |
|---|---|---|
| Son Gerçekleşen Tarih | `dd.MM.yyyy` | Gerçekleşen verinin son günü. |
| Seçili Dönem Metni | metin | Seçimin gerçekleşen aylarını yazar; örnek: Ocak–Ekim 2026. |

## SVG

| Ölçü | Biçim | Açıklama |
|---|---|---|
| SVG Gelir Halkası | görüntü (SVG) | Gelir kartı: değer, bütçe gerçekleşme halkası, durum, bütçe ve önceki yıl farkı, aylık trend. |
| SVG KPI Net Üretim | görüntü (SVG) | Net üretim kartı: değer, durum, bütçe ve önceki yıl farkı, aylık trend. |
| SVG KPI FAVÖK | görüntü (SVG) | FAVÖK kartı: değer, durum, bütçe ve önceki yıl farkı, aylık trend. |
| SVG KPI Kullanılabilirlik | görüntü (SVG) | Kullanılabilirlik kartı: değer, durum, hedef ve hedefe fark, aylık trend. |
| SVG KPI Fiyat | görüntü (SVG) | Gerçekleşen fiyat kartı: değer, bütçe fiyatı ve farkı, fiyat yakalama, aylık trend. |
| SVG Gelir Köprüsü | görüntü (SVG) | Bütçe gelirinden gerçekleşene; kaynak, kullanılabilirlik, kısıt, performans ve fiyat etkileri. |
| SVG Portföy Haritası | görüntü (SVG) | Santrallerin haritası: renk teknoloji, büyüklük gelir, kırmızı halka kritik risk. |
| SVG Teknoloji Halkaları | görüntü (SVG) | Teknoloji başına bütçe gerçekleşme halkası, durum ve gelir. |
| SVG Yönetici İçgörüleri | görüntü (SVG) | Gelir farkının özeti, en çok kayıp yaratan üç santral ve en büyük üç anomali. |
| SVG Sapma Tanısı | görüntü (SVG) | Üretim sapmasının nedenleri: kaynak, kullanılabilirlik, kısıt ve performans. |
| SVG Günlük Takvim | görüntü (SVG) | Günlük üretimin bütçeye oranını gösteren takvim ısı haritası. |
| SVG Mevsim Profili | görüntü (SVG) | Aylara göre net üretim ve P50 bütçesi. |
| SVG Ülke Haritası | görüntü (SVG) | Ülkelerin bütçe gerçekleşme durumu ve geliri. |
| SVG Kaynak Sapması | görüntü (SVG) | Ülkelere göre kaynağın bütçede beklenenden farkı. |
| SVG KPI Kullanılabilirlik (Geniş) | görüntü (SVG) | Kullanılabilirlik kartının geniş biçimi. |
| SVG KPI Arıza | görüntü (SVG) | Plansız arıza kartı: adet, açık arıza, gelir kaybı, onarım maliyeti, aylık trend. |
| SVG KPI Onarım Süresi | görüntü (SVG) | Ortalama onarım süresi kartı: değer, durum, hedef ve hedefe fark, aylık trend. |
| SVG KPI OPEX | görüntü (SVG) | Kurulu güç başına işletme gideri kartı: değer, durum, bütçe ve bütçeye fark, aylık trend. |
| SVG Geri Kazanılabilir Gelir | görüntü (SVG) | Geri kazanılabilir gelir toplamı ve en yüksek yedi santral. |
| SVG Risk Sürücüleri | görüntü (SVG) | En riskli sekiz santralin risk skorunu oluşturan puanlar. |
| SVG Anomali Çizelgesi | görüntü (SVG) | Anomalilerin süresi ve gelir etkisi. |
| SVG Santral Kimliği | görüntü (SVG) | Santralin adı, konumu, gücü, ekipmanı, yüklenicisi ve risk skoru. |
| SVG KPI Gelir (Geniş) | görüntü (SVG) | Gelir kartının geniş biçimi: değer, durum, bütçe ve önceki yıl farkı, aylık trend. |
| SVG KPI Net Üretim (Geniş) | görüntü (SVG) | Net üretim kartının geniş biçimi. |
| SVG Filo Kıyası | görüntü (SVG) | Seçili santralin dört ölçüsünün filo ortalamasıyla kıyası. |
| SVG İpucu Santral | görüntü (SVG) | Araç ipucu: santralin geliri, üretimi, kullanılabilirliği, risk skoru ve aylık gelir çizgisi. |
| SVG İpucu Ay | görüntü (SVG) | Araç ipucu: ayın geliri, bütçesi, önceki yılı ve ana göstergeleri. |
| SVG İpucu KPI | görüntü (SVG) | Araç ipucu: üzerine gelinen ülke veya pazarın beş ana göstergesi. |
| SVG Hücre Trend | görüntü (SVG) | Tablo hücresi: aylık gelir çizgisi. |
| SVG Hücre Bütçe Gerçekleşme | görüntü (SVG) | Tablo hücresi: bütçe gerçekleşme çubuğu (%0–120), dikey çizgi %100. |
| SVG Hücre Risk | görüntü (SVG) | Tablo hücresi: risk skoru çubuğu (0–100), dikey çizgi kritik eşik. |

## Hesaplama grubu: Zaman görünümü

Seçilen ölçüyü farklı dönemlerde gösterir.

| Öğe | Açıklama |
|---|---|
| Seçili Dönem | Seçili dönemin değeri |
| Önceki Yıl | Önceki yılın aynı dönemi |
| Yıllık Değişim % | Önceki yıla göre değişim; yüzde ölçülerinde yüzde puan farkı |
| YBB | Yıl başından beri |
| YBB Önceki Yıl | Önceki yılın başından aynı güne kadar |
| Son 12 Ay | Son gerçekleşen günde biten 12 ay |

## Alan parametresi: Metrik

Görselde gösterilecek ölçüyü dilimleyiciyle seçtirir: Gelir, Net Üretim (GWh), FAVÖK, Gerçekleşen Fiyat (€/MWh), Kullanılabilirlik %, Kısıt Kaybı %, OPEX.

## Hareket seçimi

`Hareket` tablosunun Açık / Kapalı seçimi SVG animasyonlarını yönetir. Açık seçili değilse animasyon üretilmez.

## Yardımcı tablolar

- `Risk eşiği`: Risk & Fırsat sayfasındaki dilimleyici (0–60). `Seçili Risk Eşiği` ve `Risk Eşiği Süzgeci` ölçüleri okur.
- `Kayıp Türü`: Santral Profili sayfasındaki kayıp dağılımı grafiğinin ekseni. `Kayıp Dağılımı (GWh)` ölçüsü okur.
