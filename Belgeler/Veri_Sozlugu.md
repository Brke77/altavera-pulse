# ALTAVERA PULSE — Veri Sözlüğü

Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · Kaynak: `Veri\` klasöründeki 16 CSV · Üreten betik: `Kodlar\sozluk_uret.py`

Veri sentetiktir; Altavera Enerji kurgusal bir şirkettir. Dosyalar UTF-8, ayırıcı virgül, ondalık ayırıcı nokta (en-US). Para birimi Euro.

- Gerçekleşen veri: 01.01.2024 – 31.10.2026
- Bütçe ve takvim: 01.01.2024 – 31.12.2026

## Tablolar

| Tablo | Tür | Bir satır neyi anlatır | Satır | Sütun | Tarih aralığı |
|---|---|---|---:|---:|---|
| [dim_tarih](#dim_tarih) | Boyut | Gün | 1.096 | 21 | 01.01.2024 – 31.12.2026 |
| [dim_santral](#dim_santral) | Boyut | Santral | 39 | 20 | — |
| [dim_teknoloji](#dim_teknoloji) | Boyut | Teknoloji | 3 | 5 | — |
| [dim_ulke](#dim_ulke) | Boyut | Ülke | 10 | 9 | — |
| [dim_pazar](#dim_pazar) | Boyut | Pazar | 9 | 3 | — |
| [dim_bilesen](#dim_bilesen) | Boyut | Bileşen | 15 | 6 | — |
| [dim_maliyet_kalemi](#dim_maliyet_kalemi) | Boyut | Maliyet kalemi | 6 | 4 | — |
| [dim_anomali](#dim_anomali) | Boyut | Anomali | 13 | 9 | 01.04.2024 – 03.07.2026 |
| [fact_uretim_gunluk](#fact_uretim_gunluk) | Olgu | Gün × santral | 40.365 | 15 | 01.01.2024 – 31.10.2026 |
| [fact_butce_aylik](#fact_butce_aylik) | Olgu | Ay × santral | 1.404 | 12 | 01.01.2024 – 01.12.2026 |
| [fact_opex_aylik](#fact_opex_aylik) | Olgu | Ay × santral × maliyet kalemi | 7.956 | 4 | 01.01.2024 – 01.10.2026 |
| [fact_olay](#fact_olay) | Olgu | Olay | 8.546 | 15 | 01.01.2024 – 31.10.2026 |
| [fact_piyasa_fiyati_gunluk](#fact_piyasa_fiyati_gunluk) | Olgu | Gün × pazar | 9.315 | 3 | 01.01.2024 – 31.10.2026 |
| [fact_varlik_sagligi_aylik](#fact_varlik_sagligi_aylik) | Olgu | Ay × santral × bileşen | 4.182 | 4 | 01.01.2024 – 01.10.2026 |
| [fact_anomali_etki](#fact_anomali_etki) | Olgu | Gün × santral × anomali × mekanizma | 5.572 | 6 | 01.04.2024 – 31.10.2026 |
| [veri_bilgisi](#veri_bilgisi) | Bilgi | Tek satır | 1 | 10 | — |

## İlişkiler

Bütün ilişkiler çoka birdir ve filtre tek yönlüdür (boyuttan olguya). "Eşleşmeyen", boş olmayan ama karşı tabloda bulunmayan satır sayısıdır.

| Çok tarafı | Tek tarafı | Eşleşmeyen | Boş | Modeldeki yeri |
|---|---|---:|---:|---|
| dim_santral.teknoloji_kodu | dim_teknoloji.teknoloji_kodu | 0 | 0 | Etkin; Teknoloji filtresi olgulara Santral üzerinden ulaşır |
| dim_santral.ulke_kodu | dim_ulke.ulke_kodu | 0 | 0 | Etkin; Ülke filtresi olgulara Santral üzerinden ulaşır |
| dim_santral.pazar_kodu | dim_pazar.pazar_kodu | 0 | 0 | Etkin; Pazar hem Santral'i hem fiyat tablosunu filtreler |
| dim_ulke.pazar_kodu | dim_pazar.pazar_kodu | 0 | 0 | Modelde kurulmaz: Santral → Pazar ile ikinci bir yol oluşturur |
| dim_bilesen.teknoloji_kodu | dim_teknoloji.teknoloji_kodu | 3 | 0 | Modelde kurulmaz: ORTAK değeri teknoloji tablosunda yok, ayrıca ikinci yol oluşturur |
| fact_uretim_gunluk.tarih | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_uretim_gunluk.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_butce_aylik.ay_baslangic | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_butce_aylik.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_opex_aylik.ay_baslangic | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_opex_aylik.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_opex_aylik.maliyet_kalemi_id | dim_maliyet_kalemi.maliyet_kalemi_id | 0 | 0 | Etkin |
| fact_olay.baslangic_tarihi | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_olay.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_olay.bilesen_id | dim_bilesen.bilesen_id | 0 | 0 | Etkin |
| fact_olay.anomali_id | dim_anomali.anomali_id | 0 | 8.470 | Etkin; boş değerler anomaliye bağlı olmayan olaylardır |
| fact_piyasa_fiyati_gunluk.tarih | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_piyasa_fiyati_gunluk.pazar_kodu | dim_pazar.pazar_kodu | 0 | 0 | Etkin |
| fact_varlik_sagligi_aylik.ay_baslangic | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_varlik_sagligi_aylik.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_varlik_sagligi_aylik.bilesen_id | dim_bilesen.bilesen_id | 0 | 0 | Etkin |
| fact_anomali_etki.tarih | dim_tarih.tarih | 0 | 0 | Etkin |
| fact_anomali_etki.santral_id | dim_santral.santral_id | 0 | 0 | Etkin |
| fact_anomali_etki.anomali_id | dim_anomali.anomali_id | 0 | 0 | Etkin |

Aylık olgu tabloları takvime ayın ilk günüyle bağlanır; bu yüzden gün düzeyinde değil, ay ve üstünde okunur.

## dim_tarih

Takvim. Gerçekleşen ve bütçe dönemini birlikte kapsar.

- Tür: Boyut · Satır: 1.096 · Bir satır: Gün
- Anahtar: `tarih` (tekrar eden: 0)

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| tarih | Tarih | Gün; tablonun anahtarı | 2024-01-01 | 0 |
| yil | Tam sayı | Takvim yılı | 2024 | 0 |
| ceyrek_no | Tam sayı | Çeyrek numarası (1–4) | 1 | 0 |
| ceyrek | Metin | Çeyrek etiketi | Ç1 | 0 |
| yil_ceyrek | Metin | Yıl ve çeyrek etiketi | 2024 Ç1 | 0 |
| ay_no | Tam sayı | Ay numarası; ay adlarını sıralar | 1 | 0 |
| ay_adi | Metin | Ay adı (Türkçe) | Ocak | 0 |
| ay_kisa | Metin | Kısa ay adı | Oca | 0 |
| yil_ay | Metin | Yıl-ay etiketi | 2024-01 | 0 |
| yil_ay_no | Tam sayı | Yıl-ay sıralama numarası | 202401 | 0 |
| ay_baslangic | Tarih | Ayın ilk günü; aylık olgu tablolarının tarihi | 2024-01-01 | 0 |
| ay_gun_sayisi | Tam sayı | Aydaki gün sayısı | 31 | 0 |
| iso_hafta | Tam sayı | ISO hafta numarası | 1 | 0 |
| gun_no_ay | Tam sayı | Ay içindeki gün | 1 | 0 |
| gun_no_yil | Tam sayı | Yıl içindeki gün | 1 | 0 |
| haftanin_gunu_no | Tam sayı | Haftanın günü (1 = Pazartesi) | 1 | 0 |
| gun_adi | Metin | Gün adı | Pazartesi | 0 |
| gun_kisa | Metin | Kısa gün adı | Pzt | 0 |
| hafta_sonu | Doğru/Yanlış | Cumartesi veya pazar mı | False | 0 |
| mevsim_kuzey | Metin | Kuzey yarımküreye göre mevsim | Kış | 0 |
| gerceklesen_donem | Doğru/Yanlış | Gün için gerçekleşen veri var mı (31.10.2026'ya kadar True) | True | 0 |

## dim_santral

Portföydeki santraller: konum, kurulu güç, ekipman, satış modeli ve yüklenici.

- Tür: Boyut · Satır: 39 · Bir satır: Santral
- Anahtar: `santral_id` (tekrar eden: 0)
- Bağlandığı tablolar: `teknoloji_kodu` → dim_teknoloji, `ulke_kodu` → dim_ulke, `pazar_kodu` → dim_pazar

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| santral_adi | Metin | Santral adı | Meltem Sırtı RES | 0 |
| teknoloji_kodu | Metin | Teknoloji anahtarı | RZG | 0 |
| ulke_kodu | Metin | Ülke anahtarı | TR | 0 |
| pazar_kodu | Metin | Elektrik pazarı anahtarı | TUR | 0 |
| bolge | Metin | Portföy bölgesi | Doğu Avrupa ve Türkiye | 0 |
| il_bolge | Metin | İl veya eyalet | İzmir | 0 |
| enlem | Ondalık sayı | Enlem (derece) | 38.63 | 0 |
| boylam | Ondalık sayı | Boylam (derece) | 26.54 | 0 |
| kurulu_guc_mw | Ondalık sayı | Kurulu güç (MW) | 129.6 | 0 |
| ekipman_modeli | Metin | Türbin, inverter veya hidro türbin modeli | AV-3.6 | 0 |
| birim_guc_mw | Ondalık sayı | Bir ekipmanın gücü (MW) | 3.6 | 0 |
| ekipman_adedi | Tam sayı | Ekipman sayısı | 36 | 0 |
| devreye_alma_yili | Tam sayı | Devreye alınma yılı | 2015 | 0 |
| izleyici | Metin | Güneş izleyici var mı (güneş dışında Uygulanmaz) | Uygulanmaz | 0 |
| satis_modeli | Metin | Satış modeli: PPA, Hibrit veya Merchant | Hibrit | 0 |
| ppa_orani | Ondalık sayı | Üretimin PPA ile satılan payı (0–1) | 0.5 | 0 |
| ppa_fiyati_eur_mwh | Ondalık sayı | PPA fiyatı (€/MWh); Merchant santrallerde boş | 56.0 | 13 |
| om_yuklenicisi | Metin | Bakım ve onarım (O&M) yüklenicisi | Rotor Teknik | 0 |
| p50_kapasite_faktoru | Ondalık sayı | P50 kapasite faktörü (0–1) | 0.3576 | 0 |

## dim_teknoloji

Teknoloji adları, renkleri ve sıralaması.

- Tür: Boyut · Satır: 3 · Bir satır: Teknoloji
- Anahtar: `teknoloji_kodu` (tekrar eden: 0)

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| teknoloji_kodu | Metin | Teknoloji anahtarı | RZG | 0 |
| teknoloji_adi | Metin | Teknoloji adı | Rüzgâr | 0 |
| renk_hex | Metin | Raporda kullanılacak renk | #7CC4FF | 0 |
| ikon | Metin | Simge adı | wind | 0 |
| siralama | Tam sayı | Gösterim sırası | 1 | 0 |

## dim_ulke

Ülkeler, bölgeleri, pazarları ve harita konumları.

- Tür: Boyut · Satır: 10 · Bir satır: Ülke
- Anahtar: `ulke_kodu` (tekrar eden: 0)
- Bağlandığı tablolar: `pazar_kodu` → dim_pazar

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| ulke_kodu | Metin | Ülke anahtarı (ISO-2) | TR | 0 |
| ulke_adi | Metin | Ülke adı | Türkiye | 0 |
| bolge | Metin | Portföy bölgesi | Doğu Avrupa ve Türkiye | 0 |
| pazar_kodu | Metin | Ülkenin elektrik pazarı | TUR | 0 |
| iso3 | Metin | ISO-3 kodu; harita eşlemesi için | TUR | 0 |
| iso_sayisal | Tam sayı | ISO sayısal kodu | 792 | 0 |
| enlem | Ondalık sayı | Etiket konumu, enlem | 39.0 | 0 |
| boylam | Ondalık sayı | Etiket konumu, boylam | 35.2 | 0 |
| yarimkure | Metin | Yarımküre; mevsim yorumunda kullanılır | Kuzey | 0 |

## dim_pazar

Elektrik pazarları.

- Tür: Boyut · Satır: 9 · Bir satır: Pazar
- Anahtar: `pazar_kodu` (tekrar eden: 0)

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| pazar_kodu | Metin | Pazar anahtarı | IBR | 0 |
| pazar_adi | Metin | Pazar adı | İber Pazarı (ES/PT) | 0 |
| ulkeler | Metin | Pazardaki ülke kodları | ES, PT | 0 |

## dim_bilesen

Arıza ve bakım kayıtlarının bağlandığı ekipman bileşenleri.

- Tür: Boyut · Satır: 15 · Bir satır: Bileşen
- Anahtar: `bilesen_id` (tekrar eden: 0)
- Bağlandığı tablolar: `teknoloji_kodu` → dim_teknoloji

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| bilesen_id | Metin | Bileşen anahtarı | DSL | 0 |
| bilesen_adi | Metin | Bileşen adı | Dişli kutusu | 0 |
| teknoloji_kodu | Metin | Bileşenin teknolojisi; ORTAK bütün teknolojiler demektir | RZG | 0 |
| kategori | Metin | Bileşen kategorisi | Mekanik | 0 |
| hedef_onarim_saat | Ondalık sayı | Hedef onarım süresi (saat); planlı bakımda boş | 480.0 | 1 |
| saglik_izleniyor | Doğru/Yanlış | Aylık sağlık endeksi tutuluyor mu | True | 0 |

## dim_maliyet_kalemi

OPEX kalemleri.

- Tür: Boyut · Satır: 6 · Bir satır: Maliyet kalemi
- Anahtar: `maliyet_kalemi_id` (tekrar eden: 0)

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| maliyet_kalemi_id | Metin | Maliyet kalemi anahtarı | MK01 | 0 |
| maliyet_kalemi_adi | Metin | Kalem adı | Planlı bakım (O&M sözleşmesi) | 0 |
| tur | Metin | Sabit veya Değişken | Sabit | 0 |
| siralama | Tam sayı | Gösterim sırası | 1 | 0 |

## dim_anomali

Portföyü etkileyen olağan dışı dönemler ve nedenleri.

- Tür: Boyut · Satır: 13 · Bir satır: Anomali
- Anahtar: `anomali_id` (tekrar eden: 0)

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| anomali_id | Metin | Anomali anahtarı | AN01 | 0 |
| anomali_adi | Metin | Anomali adı | Güney Avrupa sıcak hava dalgası | 0 |
| anomali_turu | Metin | Anomali türü | Hava olayı | 0 |
| baslangic_tarihi | Tarih | Başlangıç günü | 2025-06-23 | 0 |
| bitis_tarihi | Tarih | Bitiş günü | 2025-07-13 | 0 |
| neden | Metin | Nedenin açıklaması | Yüksek basınç kubbesi: açık gökyüzü, durgun hava, aşırı s… | 0 |
| mekanizmalar | Metin | Etki mekanizmaları (metin liste) | Kaynak, Performans, Fiyat, Arıza oranı | 0 |
| kapsam | Metin | Etkilenen ülke, santral veya pazarlar (metin) | Ülke: ES, PT, IT, GR, TR; Teknoloji: GNS \| Ülke: ES, PT,… | 0 |
| ilgili_sayfa | Metin | Veri setinin önerdiği rapor sayfaları | P1, P2, P5 | 0 |

## fact_uretim_gunluk

Günlük üretim zinciri (potansiyelden nete), fiyat ve gelir. Ana olgu tablosu.

- Tür: Olgu · Satır: 40.365 · Bir satır: Gün × santral
- Anahtar: `tarih` + `santral_id` (tekrar eden: 0)
- Bağlandığı tablolar: `tarih` → dim_tarih, `santral_id` → dim_santral

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| tarih | Tarih | Üretim günü | 2024-01-01 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| kaynak_endeksi | Ondalık sayı | Rüzgâr, güneş veya su kaynağının beklenene oranı (1 = beklenen) | 0.6979 | 0 |
| potansiyel_uretim_mwh | Ondalık sayı | Eldeki kaynakla kayıpsız üretilebilecek enerji (MWh) | 603.782 | 0 |
| ariza_kaybi_mwh | Ondalık sayı | Plansız arıza kaybı (MWh) | 0.0 | 0 |
| sebeke_kesintisi_kaybi_mwh | Ondalık sayı | Dış kaynaklı şebeke kesintisi kaybı (MWh) | 0.0 | 0 |
| planli_bakim_kaybi_mwh | Ondalık sayı | Planlı bakım kaybı (MWh) | 0.0 | 0 |
| kisit_kaybi_mwh | Ondalık sayı | Şebeke kısıtı (curtailment) kaybı (MWh) | 6.6 | 0 |
| performans_kaybi_mwh | Ondalık sayı | Performans kaybı (MWh) | 26.707 | 0 |
| net_uretim_mwh | Ondalık sayı | Satılan net üretim (MWh) | 570.475 | 0 |
| butce_net_uretim_mwh | Ondalık sayı | Günlüğe dağıtılmış P50 bütçe üretimi (MWh) | 818.63 | 0 |
| gerceklesen_fiyat_eur_mwh | Ondalık sayı | PPA ve piyasa karışımı satış fiyatı (€/MWh) | 63.8748 | 0 |
| gelir_eur | Ondalık sayı | Toplam gelir (€) | 36438.98 | 0 |
| ppa_gelir_eur | Ondalık sayı | PPA geliri (€) | 15973.3 | 0 |
| piyasa_gelir_eur | Ondalık sayı | Piyasa satış geliri (€) | 20465.68 | 0 |

## fact_butce_aylik

Aylık bütçe: üretim, kayıplar, fiyat, gelir ve OPEX. 2026 sonuna kadar doludur.

- Tür: Olgu · Satır: 1.404 · Bir satır: Ay × santral
- Anahtar: `ay_baslangic` + `santral_id` (tekrar eden: 0)
- Bağlandığı tablolar: `ay_baslangic` → dim_tarih, `santral_id` → dim_santral

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| ay_baslangic | Tarih | Ayın ilk günü | 2024-01-01 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| butce_brut_mwh | Ondalık sayı | Bütçe brüt üretim (MWh) | 27156.052 | 0 |
| butce_kullanilabilirlik_kaybi_mwh | Ondalık sayı | Bütçelenen kullanılabilirlik kaybı (MWh) | 543.121 | 0 |
| butce_kisit_kaybi_mwh | Ondalık sayı | Bütçelenen kısıt kaybı (MWh) | 498.992 | 0 |
| butce_performans_kaybi_mwh | Ondalık sayı | Bütçelenen performans kaybı (MWh) | 1079.92 | 0 |
| butce_net_mwh | Ondalık sayı | P50 bütçe net üretim (MWh) | 25034.019 | 0 |
| butce_net_p90_mwh | Ondalık sayı | P90 net üretim, temkinli senaryo (MWh) | 21183.987 | 0 |
| butce_net_p10_mwh | Ondalık sayı | P10 net üretim, iyimser senaryo (MWh) | 28884.051 | 0 |
| butce_fiyat_eur_mwh | Ondalık sayı | Bütçe satış fiyatı (€/MWh) | 63.3786 | 0 |
| butce_gelir_eur | Ondalık sayı | Bütçe gelir (€) | 1586621.08 | 0 |
| butce_opex_eur | Ondalık sayı | Bütçe OPEX (€) | 491713.75 | 0 |

## fact_opex_aylik

Gerçekleşen işletme giderleri.

- Tür: Olgu · Satır: 7.956 · Bir satır: Ay × santral × maliyet kalemi
- Anahtar: `ay_baslangic` + `santral_id` + `maliyet_kalemi_id` (tekrar eden: 0)
- Bağlandığı tablolar: `ay_baslangic` → dim_tarih, `santral_id` → dim_santral, `maliyet_kalemi_id` → dim_maliyet_kalemi

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| ay_baslangic | Tarih | Ayın ilk günü | 2024-01-01 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| maliyet_kalemi_id | Metin | Maliyet kalemi anahtarı | MK01 | 0 |
| tutar_eur | Ondalık sayı | Gider tutarı (€) | 218700.0 | 0 |

## fact_olay

Plansız arıza, planlı bakım ve dış kaynaklı kesinti kayıtları.

- Tür: Olgu · Satır: 8.546 · Bir satır: Olay
- Anahtar: `olay_id` (tekrar eden: 0)
- Bağlandığı tablolar: `baslangic_tarihi` → dim_tarih, `santral_id` → dim_santral, `bilesen_id` → dim_bilesen, `anomali_id` → dim_anomali

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| olay_id | Metin | Olay anahtarı | OLY-000001 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-10 | 0 |
| bilesen_id | Metin | Bileşen anahtarı | IZL | 0 |
| olay_turu | Metin | Olay türü | Plansız arıza | 0 |
| baslangic_zamani | Tarih ve saat | Başlangıç tarihi ve saati | 2024-01-01 03:00:00 | 0 |
| bitis_zamani | Tarih ve saat | Bitiş tarihi ve saati; açık olayda boş | 2024-01-05 11:00:00 | 16 |
| baslangic_tarihi | Tarih | Başlangıç günü; takvim ilişkisi | 2024-01-01 | 0 |
| sure_saat | Ondalık sayı | Süre (saat); açık olayda boş | 104.0 | 16 |
| etkilenen_guc_mw | Ondalık sayı | Devre dışı kalan güç (MW) | 0.96 | 0 |
| kayip_enerji_mwh | Ondalık sayı | Olayın toplam enerji kaybı (MWh) | 16.156 | 0 |
| kayip_gelir_eur | Ondalık sayı | Olayın toplam gelir kaybı (€) | 713.2 | 0 |
| onarim_maliyeti_eur | Ondalık sayı | Onarım maliyeti (€); MK02 kaleminin kaynağı | 6524.82 | 0 |
| oncelik | Metin | Öncelik: P1, P2, P3 veya Planlı | P2 | 0 |
| durum | Metin | Kapalı veya Açık | Kapalı | 0 |
| anomali_id | Metin | Bağlı anomali; çoğu olayda boş | AN01 | 8.470 |

## fact_piyasa_fiyati_gunluk

Pazarların günlük ortalama elektrik fiyatı.

- Tür: Olgu · Satır: 9.315 · Bir satır: Gün × pazar
- Anahtar: `tarih` + `pazar_kodu` (tekrar eden: 0)
- Bağlandığı tablolar: `tarih` → dim_tarih, `pazar_kodu` → dim_pazar

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| tarih | Tarih | Gün | 2024-01-01 | 0 |
| pazar_kodu | Metin | Pazar anahtarı | IBR | 0 |
| gunluk_ortalama_fiyat_eur_mwh | Ondalık sayı | Günlük ortalama fiyat (€/MWh) | 67.07 | 0 |

## fact_varlik_sagligi_aylik

İzlenen bileşenlerin aylık sağlık endeksi.

- Tür: Olgu · Satır: 4.182 · Bir satır: Ay × santral × bileşen
- Anahtar: `ay_baslangic` + `santral_id` + `bilesen_id` (tekrar eden: 0)
- Bağlandığı tablolar: `ay_baslangic` → dim_tarih, `santral_id` → dim_santral, `bilesen_id` → dim_bilesen

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| ay_baslangic | Tarih | Ayın ilk günü | 2024-01-01 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| bilesen_id | Metin | Bileşen anahtarı | DSL | 0 |
| saglik_endeksi | Ondalık sayı | Sağlık endeksi (0–100; yüksek iyidir) | 90.6 | 0 |

## fact_anomali_etki

Anomalilerin günlük enerji ve gelir etkisi.

- Tür: Olgu · Satır: 5.572 · Bir satır: Gün × santral × anomali × mekanizma
- Anahtar: `anomali_id` + `santral_id` + `tarih` + `mekanizma` (tekrar eden: 0)
- Bağlandığı tablolar: `tarih` → dim_tarih, `santral_id` → dim_santral, `anomali_id` → dim_anomali

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| anomali_id | Metin | Anomali anahtarı | AN01 | 0 |
| santral_id | Metin | Santral anahtarı | SNT-01 | 0 |
| tarih | Tarih | Gün | 2025-06-23 | 0 |
| mekanizma | Metin | Etki yolu: Kaynak, Fiyat, Kısıt, Arıza vb. | Fiyat | 0 |
| etki_mwh | Ondalık sayı | Enerji etkisi (MWh; eksi = kayıp) | 0.0 | 0 |
| etki_eur | Ondalık sayı | Gelir etkisi (€; eksi = kayıp) | 4689.11 | 0 |

## veri_bilgisi

Veri setinin kimliği ve dönemleri. İlişkisi yoktur.

- Tür: Bilgi · Satır: 1 · Bir satır: Tek satır
- Anahtar: yok

| Sütun | Tür | Açıklama | Örnek | Boş |
|---|---|---|---|---:|
| etiket | Metin | Veri türü | Sentetik örnek veri | 0 |
| aciklama | Metin | Sentetik veri notu | Altavera Enerji kurgusal bir şirkettir. Bu veri setindeki… | 0 |
| sirket | Metin | Şirket adı | Altavera Enerji (kurgusal) | 0 |
| gercek_baslangic | Tarih | Gerçekleşen verinin ilk günü | 2024-01-01 | 0 |
| gercek_bitis | Tarih | Gerçekleşen verinin son günü | 2026-10-31 | 0 |
| butce_bitis | Tarih | Bütçenin son günü | 2026-12-31 | 0 |
| para_birimi | Metin | Para birimi | EUR | 0 |
| tohum | Tam sayı | Üretimde kullanılan rastgele tohum | 20261114 | 0 |
| uretici | Metin | Veriyi üreten betik | 03_Veri_Seti/uretici/uret.py | 0 |
| yazar | Metin | Yazar | M. Mustafa Bolat | 0 |
