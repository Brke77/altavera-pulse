"""ALTAVERA PULSE - Semantik modeli (TMDL) ve Belgeler\\Olcu_Listesi.md dosyasını üretir.

Kullanım: .venv\\Scripts\\python.exe Kodlar\\model_uret.py
Yeni ölçü eklemek için OLCULER listesine bir satır ekleyip betiği yeniden çalıştırın.
Power BI Desktop kapalı olmalıdır. Power BI'da elle yapılan değişiklikler korunur (bkz. birlestir.py).
Hazırlayan: Sadullah Berke Türkmen"""
import json
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from birlestir import powerbi_acik, tmdl_birlestir, yaz
from sozluk_uret import TABLO
from svg_uret import SVG_KLASOR, olculer as svg_olculeri

sys.stdout.reconfigure(encoding="utf-8")
KOK = Path(__file__).resolve().parent.parent
MODEL = KOK / "Rapor" / "AltaveraPulse.SemanticModel"
TABAN = KOK / "Kodlar" / ".taban" / "model"
AD_ALANI = uuid.UUID("5b0f3c1e-6a53-4a7e-9d0e-a17a7e2a9015")

# ---------------------------------------------------------------- Biçimler (tr-TR kültürüyle gösterilir)
# Yüzde işareti sonda: başta olursa DAX FORMAT artı değerleri 100 ile çarpmıyor.
AVRO = "#,0 €"
FIYAT, GWH, ADET, SAAT, PUAN100 = "#,0.00", "#,0.0", "#,0", "#,0.0", "#,0.0"
YUZDE, YUZDE2 = "0.0%", "0.00%"
DEGISIM, FARK_PUAN = "+0.0%;-0.0%;0.0%", "+0.00;-0.00;0.00"
GUN = "dd.MM.yyyy"

# ---------------------------------------------------------------- Tablolar
# csv: (tablo, sorgu grubu, gizli mi, [(csv sütunu, model sütunu, tür, seçenekler)])
# tür: metin, tam, ondalık, gun, zaman, mantik | seçenekler: g=gizli, s=sıralama sütunu, b=biçim, k=anahtar, v=veri kategorisi
G = {"g": 1}
TABLOLAR = {
    "dim_tarih": ("Tarih", "Boyut Tabloları", False, [
        ("tarih", "Tarih", "gun", {"k": 1}), ("yil", "Yıl", "tam", {}), ("ceyrek_no", "Çeyrek No", "tam", G),
        ("ceyrek", "Çeyrek", "metin", {"s": "Çeyrek No"}), ("yil_ceyrek", "Yıl Çeyrek", "metin", {}),
        ("ay_no", "Ay No", "tam", G), ("ay_adi", "Ay", "metin", {"s": "Ay No"}),
        ("ay_kisa", "Ay Kısa", "metin", {"s": "Ay No"}), ("yil_ay", "Yıl Ay", "metin", {"s": "Yıl Ay No"}),
        ("yil_ay_no", "Yıl Ay No", "tam", G), ("ay_baslangic", "Ay Başlangıcı", "gun", {}),
        ("ay_gun_sayisi", "Aydaki Gün Sayısı", "tam", G), ("iso_hafta", "Hafta", "tam", {}),
        ("gun_no_ay", "Ayın Günü", "tam", {}), ("gun_no_yil", "Yılın Günü", "tam", G),
        ("haftanin_gunu_no", "Haftanın Günü No", "tam", G), ("gun_adi", "Gün", "metin", {"s": "Haftanın Günü No"}),
        ("gun_kisa", "Gün Kısa", "metin", {"s": "Haftanın Günü No"}), ("hafta_sonu", "Hafta Sonu", "mantik", {}),
        ("mevsim_kuzey", "Mevsim (Kuzey)", "metin", {}), ("gerceklesen_donem", "Gerçekleşen Dönem", "mantik", {})]),
    "dim_santral": ("Santral", "Boyut Tabloları", False, [
        ("santral_id", "Santral ID", "metin", G), ("santral_adi", "Santral", "metin", {}),
        ("teknoloji_kodu", "Teknoloji Kodu", "metin", G), ("ulke_kodu", "Ülke Kodu", "metin", G),
        ("pazar_kodu", "Pazar Kodu", "metin", G), ("bolge", "Santral Bölgesi", "metin", G),
        ("il_bolge", "İl / Eyalet", "metin", {}), ("enlem", "Enlem", "ondalık", {"v": "Latitude", "b": "0.00"}),
        ("boylam", "Boylam", "ondalık", {"v": "Longitude", "b": "0.00"}),
        ("kurulu_guc_mw", "Santral Gücü (MW)", "ondalık", {"b": "#,0.0"}),
        ("ekipman_modeli", "Ekipman Modeli", "metin", {}), ("birim_guc_mw", "Birim Güç (MW)", "ondalık", {"b": "#,0.0"}),
        ("ekipman_adedi", "Ekipman Adedi", "tam", {}), ("devreye_alma_yili", "Devreye Alma Yılı", "tam", {}),
        ("izleyici", "Güneş İzleyici", "metin", {}), ("satis_modeli", "Satış Modeli", "metin", {}),
        ("ppa_orani", "PPA Oranı", "ondalık", {"b": "0%"}), ("ppa_fiyati_eur_mwh", "PPA Fiyatı (€/MWh)", "ondalık", {"b": FIYAT}),
        ("om_yuklenicisi", "Bakım Yüklenicisi", "metin", {}),
        ("p50_kapasite_faktoru", "P50 Kapasite Faktörü", "ondalık", {"b": "0.0%"})]),
    "dim_teknoloji": ("Teknoloji", "Boyut Tabloları", False, [
        ("teknoloji_kodu", "Teknoloji Kodu", "metin", G), ("teknoloji_adi", "Teknoloji", "metin", {"s": "Teknoloji Sırası"}),
        ("renk_hex", "Teknoloji Rengi", "metin", G), ("ikon", "Teknoloji İkonu", "metin", G),
        ("siralama", "Teknoloji Sırası", "tam", G)]),
    "dim_ulke": ("Ülke", "Boyut Tabloları", False, [
        ("ulke_kodu", "Ülke Kodu", "metin", G), ("ulke_adi", "Ülke", "metin", {"v": "Country"}), ("bolge", "Bölge", "metin", {}),
        ("pazar_kodu", "Pazar Kodu", "metin", G), ("iso3", "ISO3", "metin", G), ("iso_sayisal", "ISO Sayısal", "tam", G),
        ("enlem", "Ülke Enlemi", "ondalık", G), ("boylam", "Ülke Boylamı", "ondalık", G), ("yarimkure", "Yarımküre", "metin", {})]),
    "dim_pazar": ("Pazar", "Boyut Tabloları", False, [
        ("pazar_kodu", "Pazar Kodu", "metin", G), ("pazar_adi", "Pazar", "metin", {}), ("ulkeler", "Pazar Ülkeleri", "metin", G)]),
    "dim_bilesen": ("Bileşen", "Boyut Tabloları", False, [
        ("bilesen_id", "Bileşen ID", "metin", G), ("bilesen_adi", "Bileşen", "metin", {}),
        ("teknoloji_kodu", "Bileşen Teknoloji Kodu", "metin", G), ("kategori", "Bileşen Kategorisi", "metin", {}),
        ("hedef_onarim_saat", "Hedef Onarım Süresi (saat)", "ondalık", {"b": SAAT}),
        ("saglik_izleniyor", "Sağlık İzleniyor", "mantik", {})]),
    "dim_maliyet_kalemi": ("Maliyet Kalemi", "Boyut Tabloları", False, [
        ("maliyet_kalemi_id", "Maliyet Kalemi ID", "metin", G),
        ("maliyet_kalemi_adi", "Maliyet Kalemi", "metin", {"s": "Maliyet Kalemi Sırası"}), ("tur", "Gider Türü", "metin", {}),
        ("siralama", "Maliyet Kalemi Sırası", "tam", G)]),
    "dim_anomali": ("Anomali", "Boyut Tabloları", False, [
        ("anomali_id", "Anomali ID", "metin", G), ("anomali_adi", "Anomali", "metin", {}),
        ("anomali_turu", "Anomali Türü", "metin", {}), ("baslangic_tarihi", "Anomali Başlangıcı", "gun", {}),
        ("bitis_tarihi", "Anomali Bitişi", "gun", {}), ("neden", "Neden", "metin", {}),
        ("mekanizmalar", "Mekanizmalar", "metin", {}), ("kapsam", "Kapsam", "metin", {}),
        ("ilgili_sayfa", "İlgili Sayfa", "metin", G)]),
    "fact_uretim_gunluk": ("Üretim", "Olgu Tabloları", False, [
        ("tarih", "Tarih", "gun", G), ("santral_id", "Santral ID", "metin", G), ("kaynak_endeksi", "Kaynak Endeksi", "ondalık", G),
        ("potansiyel_uretim_mwh", "Potansiyel Üretim (MWh)", "ondalık", G), ("ariza_kaybi_mwh", "Arıza Kaybı (MWh)", "ondalık", G),
        ("sebeke_kesintisi_kaybi_mwh", "Şebeke Kesintisi Kaybı (MWh)", "ondalık", G),
        ("planli_bakim_kaybi_mwh", "Planlı Bakım Kaybı (MWh)", "ondalık", G), ("kisit_kaybi_mwh", "Kısıt Kaybı (MWh)", "ondalık", G),
        ("performans_kaybi_mwh", "Performans Kaybı (MWh)", "ondalık", G), ("net_uretim_mwh", "Net Üretim (MWh)", "ondalık", G),
        ("butce_net_uretim_mwh", "Bütçe Net Üretim (MWh)", "ondalık", G),
        ("gerceklesen_fiyat_eur_mwh", "Satış Fiyatı (€/MWh)", "ondalık", G), ("gelir_eur", "Gelir (€)", "ondalık", G),
        ("ppa_gelir_eur", "PPA Geliri (€)", "ondalık", G), ("piyasa_gelir_eur", "Piyasa Geliri (€)", "ondalık", G)]),
    "fact_butce_aylik": ("Bütçe", "Olgu Tabloları", False, [
        ("ay_baslangic", "Ay Başlangıcı", "gun", G), ("santral_id", "Santral ID", "metin", G),
        ("butce_brut_mwh", "Brüt Üretim (MWh)", "ondalık", G),
        ("butce_kullanilabilirlik_kaybi_mwh", "Kullanılabilirlik Kaybı (MWh)", "ondalık", G),
        ("butce_kisit_kaybi_mwh", "Kısıt Kaybı (MWh)", "ondalık", G), ("butce_performans_kaybi_mwh", "Performans Kaybı (MWh)", "ondalık", G),
        ("butce_net_mwh", "Net Üretim P50 (MWh)", "ondalık", G), ("butce_net_p90_mwh", "Net Üretim P90 (MWh)", "ondalık", G),
        ("butce_net_p10_mwh", "Net Üretim P10 (MWh)", "ondalık", G), ("butce_fiyat_eur_mwh", "Fiyat (€/MWh)", "ondalık", G),
        ("butce_gelir_eur", "Gelir (€)", "ondalık", G), ("butce_opex_eur", "OPEX (€)", "ondalık", G)]),
    "fact_opex_aylik": ("Gider", "Olgu Tabloları", False, [
        ("ay_baslangic", "Ay Başlangıcı", "gun", G), ("santral_id", "Santral ID", "metin", G),
        ("maliyet_kalemi_id", "Maliyet Kalemi ID", "metin", G), ("tutar_eur", "Tutar (€)", "ondalık", G)]),
    "fact_olay": ("Olay", "Olgu Tabloları", False, [
        ("olay_id", "Olay No", "metin", {}), ("santral_id", "Santral ID", "metin", G), ("bilesen_id", "Bileşen ID", "metin", G),
        ("olay_turu", "Olay Türü", "metin", {}), ("baslangic_zamani", "Olay Başlangıcı", "zaman", {}),
        ("bitis_zamani", "Olay Bitişi", "zaman", {}), ("baslangic_tarihi", "Başlangıç Tarihi", "gun", G),
        ("sure_saat", "Süre (saat)", "ondalık", {"b": SAAT}), ("etkilenen_guc_mw", "Etkilenen Güç (MW)", "ondalık", {"b": "#,0.0"}),
        ("kayip_enerji_mwh", "Kayıp Enerji (MWh)", "ondalık", {"b": "#,0.0"}), ("kayip_gelir_eur", "Kayıp Gelir (€)", "ondalık", {"b": AVRO}),
        ("onarim_maliyeti_eur", "Onarım Tutarı (€)", "ondalık", {"b": AVRO}), ("oncelik", "Öncelik", "metin", {}),
        ("durum", "Durum", "metin", {}), ("anomali_id", "Anomali ID", "metin", G)]),
    "fact_piyasa_fiyati_gunluk": ("Piyasa Fiyatı", "Olgu Tabloları", False, [
        ("tarih", "Tarih", "gun", G), ("pazar_kodu", "Pazar Kodu", "metin", G),
        ("gunluk_ortalama_fiyat_eur_mwh", "Günlük Fiyat (€/MWh)", "ondalık", G)]),
    "fact_varlik_sagligi_aylik": ("Varlık Sağlığı", "Olgu Tabloları", False, [
        ("ay_baslangic", "Ay Başlangıcı", "gun", G), ("santral_id", "Santral ID", "metin", G),
        ("bilesen_id", "Bileşen ID", "metin", G), ("saglik_endeksi", "Sağlık Endeksi", "ondalık", G)]),
    "fact_anomali_etki": ("Anomali Etkisi", "Olgu Tabloları", False, [
        ("anomali_id", "Anomali ID", "metin", G), ("santral_id", "Santral ID", "metin", G), ("tarih", "Tarih", "gun", G),
        ("mekanizma", "Mekanizma", "metin", {}), ("etki_mwh", "Etki (MWh)", "ondalık", G), ("etki_eur", "Etki (€)", "ondalık", G)]),
    "veri_bilgisi": ("Veri Bilgisi", "Bilgi", True, [
        ("etiket", "Etiket", "metin", {}), ("aciklama", "Açıklama", "metin", {}), ("sirket", "Şirket", "metin", {}),
        ("gercek_baslangic", "Gerçekleşen Başlangıç", "gun", {}), ("gercek_bitis", "Gerçekleşen Bitiş", "gun", {}),
        ("butce_bitis", "Bütçe Bitiş", "gun", {}), ("para_birimi", "Para Birimi", "metin", {}), ("tohum", "Tohum", "tam", {}),
        ("uretici", "Üretici", "metin", {}), ("yazar", "Yazar", "metin", {})]),
}

# Hesaplanan sütunlar: tablo -> [(ad, açıklama, DAX)]
HESAP_SUTUN = {"Üretim": [
    ("Bütçe Fiyatı (€/MWh)", "Santralin o aydaki bütçe fiyatı; gelir köprüsünde kullanılır", """
LOOKUPVALUE (
    'Bütçe'[Fiyat (€/MWh)],
    'Bütçe'[Santral ID], 'Üretim'[Santral ID],
    'Bütçe'[Ay Başlangıcı], RELATED ( 'Tarih'[Ay Başlangıcı] )
)"""),
    ("Pazar Değeri (€)", "PPA dışında satılan üretimin pazarın günlük ortalama fiyatıyla değeri; fiyat yakalamanın paydası", """
'Üretim'[Net Üretim (MWh)] * ( 1 - RELATED ( 'Santral'[PPA Oranı] ) )
    * LOOKUPVALUE (
        'Piyasa Fiyatı'[Günlük Fiyat (€/MWh)],
        'Piyasa Fiyatı'[Pazar Kodu], RELATED ( 'Santral'[Pazar Kodu] ),
        'Piyasa Fiyatı'[Tarih], 'Üretim'[Tarih]
    )"""),
]}

# İlişkiler: çok tarafı -> tek tarafı; hepsi çoka bir ve tek yönlü
ILISKILER = [("Santral", "Teknoloji Kodu", "Teknoloji", "Teknoloji Kodu"), ("Santral", "Ülke Kodu", "Ülke", "Ülke Kodu"),
             ("Santral", "Pazar Kodu", "Pazar", "Pazar Kodu"), ("Piyasa Fiyatı", "Pazar Kodu", "Pazar", "Pazar Kodu"),
             ("Gider", "Maliyet Kalemi ID", "Maliyet Kalemi", "Maliyet Kalemi ID"),
             ("Olay", "Bileşen ID", "Bileşen", "Bileşen ID"), ("Varlık Sağlığı", "Bileşen ID", "Bileşen", "Bileşen ID"),
             ("Olay", "Anomali ID", "Anomali", "Anomali ID"), ("Anomali Etkisi", "Anomali ID", "Anomali", "Anomali ID"),
             *[(t, "Santral ID", "Santral", "Santral ID") for t in ("Üretim", "Bütçe", "Gider", "Olay", "Varlık Sağlığı", "Anomali Etkisi")],
             *[(t, s, "Tarih", "Tarih") for t, s in (("Üretim", "Tarih"), ("Bütçe", "Ay Başlangıcı"), ("Gider", "Ay Başlangıcı"),
               ("Olay", "Başlangıç Tarihi"), ("Piyasa Fiyatı", "Tarih"), ("Varlık Sağlığı", "Ay Başlangıcı"), ("Anomali Etkisi", "Tarih"))]]

# ---------------------------------------------------------------- DAX kalıpları
ILK = "MAX ( 'Veri Bilgisi'[Gerçekleşen Başlangıç] )"
BITIS = "MAX ( 'Veri Bilgisi'[Gerçekleşen Bitiş] )"
SON = f"MIN ( MAX ( 'Tarih'[Tarih] ), {BITIS} )"
# Seçili dönemin son gerçekleşen gününden 12 ay öncesi (ay sonu ay sonuna gider)
ON_IKI_ONCE = "IF ( SonTarih = EOMONTH ( SonTarih, 0 ), EOMONTH ( SonTarih, -12 ), EDATE ( SonTarih, -12 ) )"


def butce(ifade):
    """Bütçeyi yalnızca gerçekleşen aylar için toplar."""
    return f"CALCULATE (\n    {ifade},\n    KEEPFILTERS ( 'Tarih'[Gerçekleşen Dönem] = TRUE () )\n)"


def onceki_yil(m):
    return f"""IF (
    MIN ( 'Tarih'[Tarih] ) >= EDATE ( {ILK}, 12 ),
    CALCULATE (
        {m},
        CALCULATETABLE (
            DATEADD ( 'Tarih'[Tarih], -1, YEAR ),
            KEEPFILTERS ( 'Tarih'[Gerçekleşen Dönem] = TRUE () )
        )
    )
)"""


def ybb(m):
    return f"""IF (
    MIN ( 'Tarih'[Tarih] ) <= {BITIS},
    CALCULATE ( {m}, DATESYTD ( 'Tarih'[Tarih] ) )
)"""


def ybb_onceki(m):
    return f"""VAR SonTarih = {SON}
VAR OncekiSon = {ON_IKI_ONCE}
RETURN
    IF (
        MIN ( 'Tarih'[Tarih] ) <= {BITIS},
        CALCULATE ( {m}, DATESBETWEEN ( 'Tarih'[Tarih], DATE ( YEAR ( OncekiSon ), 1, 1 ), OncekiSon ) )
    )"""


def son12(m):
    return f"""VAR SonTarih = {SON}
VAR PencereOncesi = {ON_IKI_ONCE}
RETURN
    IF (
        MIN ( 'Tarih'[Tarih] ) <= {BITIS} && PencereOncesi + 1 >= {ILK},
        CALCULATE ( {m}, DATESBETWEEN ( 'Tarih'[Tarih], PencereOncesi + 1, SonTarih ) )
    )"""


def degisim(simdi, once):
    return f"VAR Onceki = {once}\nRETURN\n    IF ( NOT ISBLANK ( Onceki ), DIVIDE ( {simdi} - Onceki, Onceki ) )"


def agirlikli(puan):
    """Santral puanını kurulu güçle ağırlıklandırıp seçili santrallerin ortalamasını alır."""
    return f"""VAR Santraller =
    ADDCOLUMNS (
        VALUES ( 'Santral'[Santral ID] ),
        "@Guc", [Kurulu Güç (MW)],
        "@Puan", {puan}
    )
RETURN
    DIVIDE ( SUMX ( Santraller, [@Guc] * [@Puan] ), SUMX ( Santraller, [@Guc] ) )"""


def son12_risk(m):
    return f"""VAR SonTarih = {SON}
RETURN
    CALCULATE ( {m}, DATESBETWEEN ( 'Tarih'[Tarih], {ON_IKI_ONCE} + 1, SonTarih ) )"""


def fazla(gercek, hedef):
    return f"MAX ( 0, [{gercek}] - [{hedef}] )"


ARIZA = "KEEPFILTERS ( 'Olay'[Olay Türü] = \"Plansız arıza\" )"
KAPALI = "KEEPFILTERS ( 'Olay'[Durum] = \"Kapalı\" )"

# ---------------------------------------------------------------- Ölçüler: (klasör, ad, biçim, açıklama, DAX)
# Kayıp Türü tablosu: (görünen ad, ölçü)
KAYIP_TURU = [("Arıza", "Arıza Kaybı (GWh)"), ("Şebeke kesintisi", "Şebeke Kesintisi Kaybı (GWh)"), ("Planlı bakım", "Planlı Bakım Kaybı (GWh)"),
              ("Kısıt", "Kısıt Kaybı (GWh)"), ("Performans", "Performans Kaybı (GWh)")]
OLCULER = [
    # Gelir
    ("Gelir", "Gelir", AVRO, "Satılan enerjinin toplam geliri (PPA ve piyasa).", "SUM ( 'Üretim'[Gelir (€)] )"),
    ("Gelir", "PPA Geliri", AVRO, "Uzun dönemli satış anlaşmalarından (PPA) gelen gelir.", "SUM ( 'Üretim'[PPA Geliri (€)] )"),
    ("Gelir", "Piyasa Geliri", AVRO, "Piyasada satılan enerjinin geliri.", "SUM ( 'Üretim'[Piyasa Geliri (€)] )"),
    ("Gelir", "PPA Payı %", YUZDE, "PPA gelirinin toplam gelir içindeki payı.", "DIVIDE ( [PPA Geliri], [Gelir] )"),
    ("Gelir", "Gerçekleşen Fiyat (€/MWh)", FIYAT, "Satılan her MWh için elde edilen ortalama gelir.",
     "DIVIDE ( [Gelir], SUM ( 'Üretim'[Net Üretim (MWh)] ) )"),
    ("Gelir", "Fiyat Yakalama %", YUZDE, "Piyasa satış gelirinin, aynı üretimin pazar ortalama fiyatıyla değerine oranı.",
     "DIVIDE ( [Piyasa Geliri], SUM ( 'Üretim'[Pazar Değeri (€)] ) )"),
    # Bütçe
    ("Bütçe", "Bütçe Gelir", AVRO, "Gelir bütçesi; yalnızca gerçekleşen aylar.", butce("SUM ( 'Bütçe'[Gelir (€)] )")),
    ("Bütçe", "Bütçe Gelir (Tam Yıl)", AVRO, "Gelir bütçesi; henüz gerçekleşmeyen aylar dahil.", "SUM ( 'Bütçe'[Gelir (€)] )"),
    ("Bütçe", "Bütçe Sapması (€)", AVRO, "Gelirin bütçeden farkı; eksi değer bütçenin altıdır.", "[Gelir] - [Bütçe Gelir]"),
    ("Bütçe", "Bütçe Sapması %", DEGISIM, "Gelir farkının bütçeye oranı.", "DIVIDE ( [Bütçe Sapması (€)], [Bütçe Gelir] )"),
    ("Bütçe", "Bütçe Gerçekleşme %", YUZDE, "Gelirin bütçeyi karşılama oranı.", "DIVIDE ( [Gelir], [Bütçe Gelir] )"),
    ("Bütçe", "Bütçe Durumu", None, "Gerçekleşme durumu: %100 ve üstü Hedefte, %95–100 İzle, altı Kritik.", """VAR Oran = [Bütçe Gerçekleşme %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( Oran ), BLANK (),
        Oran >= 1, "● Hedefte",
        Oran >= 0.95, "◆ İzle",
        "▼ Kritik"
    )"""),
    ("Bütçe", "Bütçe Fiyat (€/MWh)", FIYAT, "Bütçedeki ortalama satış fiyatı.",
     "DIVIDE ( [Bütçe Gelir], " + butce("SUM ( 'Bütçe'[Net Üretim P50 (MWh)] )") + " )"),
    # Gelir köprüsü
    ("Gelir Köprüsü", "Kaynak Etkisi (€)", AVRO, "Rüzgâr, güneş ve su kaynağının bütçeden farkının gelir etkisi.",
     "SUMX ( 'Üretim', 'Üretim'[Potansiyel Üretim (MWh)] * 'Üretim'[Bütçe Fiyatı (€/MWh)] )\n    - "
     + butce("SUMX ( 'Bütçe', 'Bütçe'[Brüt Üretim (MWh)] * 'Bütçe'[Fiyat (€/MWh)] )")),
    ("Gelir Köprüsü", "Kullanılabilirlik Etkisi (€)", AVRO, "Arıza, şebeke kesintisi ve planlı bakım kaybının bütçeden farkının gelir etkisi.",
     butce("SUMX ( 'Bütçe', 'Bütçe'[Kullanılabilirlik Kaybı (MWh)] * 'Bütçe'[Fiyat (€/MWh)] )") + """
    - SUMX (
        'Üretim',
        ( 'Üretim'[Arıza Kaybı (MWh)] + 'Üretim'[Şebeke Kesintisi Kaybı (MWh)] + 'Üretim'[Planlı Bakım Kaybı (MWh)] )
            * 'Üretim'[Bütçe Fiyatı (€/MWh)]
    )"""),
    ("Gelir Köprüsü", "Kısıt Etkisi (€)", AVRO, "Şebeke kısıtı kaybının bütçeden farkının gelir etkisi.",
     butce("SUMX ( 'Bütçe', 'Bütçe'[Kısıt Kaybı (MWh)] * 'Bütçe'[Fiyat (€/MWh)] )")
     + "\n    - SUMX ( 'Üretim', 'Üretim'[Kısıt Kaybı (MWh)] * 'Üretim'[Bütçe Fiyatı (€/MWh)] )"),
    ("Gelir Köprüsü", "Performans Etkisi (€)", AVRO, "Performans kaybının bütçeden farkının gelir etkisi.",
     butce("SUMX ( 'Bütçe', 'Bütçe'[Performans Kaybı (MWh)] * 'Bütçe'[Fiyat (€/MWh)] )")
     + "\n    - SUMX ( 'Üretim', 'Üretim'[Performans Kaybı (MWh)] * 'Üretim'[Bütçe Fiyatı (€/MWh)] )"),
    ("Gelir Köprüsü", "Fiyat Etkisi (€)", AVRO, "Satış fiyatının bütçe fiyatından farkının gelir etkisi.",
     "[Gelir] - SUMX ( 'Üretim', 'Üretim'[Net Üretim (MWh)] * 'Üretim'[Bütçe Fiyatı (€/MWh)] )"),
    # Üretim
    ("Üretim", "Net Üretim (GWh)", GWH, "Şebekeye verilen ve satılan enerji.", "SUM ( 'Üretim'[Net Üretim (MWh)] ) / 1000"),
    ("Üretim", "P50 Bütçe Üretim (GWh)", GWH, "Bütçedeki beklenen (P50) net üretim; yalnızca gerçekleşen günler.",
     "SUM ( 'Üretim'[Bütçe Net Üretim (MWh)] ) / 1000"),
    ("Üretim", "P90 Bütçe Üretim (GWh)", GWH, "Temkinli üretim senaryosu (P90); ay düzeyinde okunur.", butce("SUM ( 'Bütçe'[Net Üretim P90 (MWh)] ) / 1000")),
    ("Üretim", "P10 Bütçe Üretim (GWh)", GWH, "İyimser üretim senaryosu (P10); ay düzeyinde okunur.", butce("SUM ( 'Bütçe'[Net Üretim P10 (MWh)] ) / 1000")),
    ("Üretim", "Üretim Gerçekleşme %", YUZDE, "Net üretimin P50 bütçesini karşılama oranı.", "DIVIDE ( [Net Üretim (GWh)], [P50 Bütçe Üretim (GWh)] )"),
    ("Üretim", "Potansiyel Üretim (GWh)", GWH, "Eldeki kaynakla kayıpsız üretilebilecek enerji.", "SUM ( 'Üretim'[Potansiyel Üretim (MWh)] ) / 1000"),
    ("Üretim", "Bütçe Brüt Üretim (GWh)", GWH, "Bütçede beklenen kayıpsız üretim.", butce("SUM ( 'Bütçe'[Brüt Üretim (MWh)] ) / 1000")),
    ("Üretim", "Kaynak Sapması %", DEGISIM, "Kaynağın bütçede beklenenden farkı; operasyondan bağımsızdır.",
     "DIVIDE ( [Potansiyel Üretim (GWh)] - [Bütçe Brüt Üretim (GWh)], [Bütçe Brüt Üretim (GWh)] )"),
    ("Üretim", "Kısıt Kaybı (GWh)", GWH, "Şebeke işletmecisinin sınırladığı üretim.", "SUM ( 'Üretim'[Kısıt Kaybı (MWh)] ) / 1000"),
    ("Üretim", "Kısıt Kaybı %", YUZDE, "Kısıt kaybının potansiyel üretime oranı.", "DIVIDE ( [Kısıt Kaybı (GWh)], [Potansiyel Üretim (GWh)] )"),
    ("Üretim", "Bütçe Kısıt Kaybı (GWh)", GWH, "Bütçelenen kısıt kaybı.", butce("SUM ( 'Bütçe'[Kısıt Kaybı (MWh)] ) / 1000")),
    ("Üretim", "Bütçe Kısıt Kaybı %", YUZDE, "Bütçelenen kısıt kaybının bütçe brüt üretimine oranı.", "DIVIDE ( [Bütçe Kısıt Kaybı (GWh)], [Bütçe Brüt Üretim (GWh)] )"),
    ("Üretim", "Performans Kaybı (GWh)", GWH, "Kirlilik, buzlanma, yaşlanma gibi nedenlerle verim kaybı.", "SUM ( 'Üretim'[Performans Kaybı (MWh)] ) / 1000"),
    ("Üretim", "Bütçe Performans Kaybı (GWh)", GWH, "Bütçelenen performans kaybı.", butce("SUM ( 'Bütçe'[Performans Kaybı (MWh)] ) / 1000")),
    ("Üretim", "Kurulu Güç (MW)", "#,0.0", "Santrallerin toplam kurulu gücü.", "SUM ( 'Santral'[Santral Gücü (MW)] )"),
    ("Üretim", "Santral Sayısı", ADET, "Seçili santral sayısı.", "COUNTROWS ( 'Santral' )"),
    # Operasyon
    ("Operasyon", "Kullanılabilirlik %", YUZDE2, "Enerji bazlı: arıza, şebeke kesintisi ve planlı bakım dışında üretilebilen enerjinin payı.",
     "IF (\n    [Potansiyel Üretim (GWh)] > 0,\n    1 - DIVIDE ( [Kullanılabilirlik Kaybı (GWh)], [Potansiyel Üretim (GWh)] )\n)"),
    ("Operasyon", "Kullanılabilirlik Hedefi %", YUZDE2, "Bütçedeki kullanılabilirlik.",
     "IF (\n    [Bütçe Brüt Üretim (GWh)] > 0,\n    1 - DIVIDE ( [Bütçe Kullanılabilirlik Kaybı (GWh)], [Bütçe Brüt Üretim (GWh)] )\n)"),
    ("Operasyon", "Kullanılabilirlik Farkı (puan)", FARK_PUAN, "Kullanılabilirliğin hedeften farkı, yüzde puan.",
     "( [Kullanılabilirlik %] - [Kullanılabilirlik Hedefi %] ) * 100"),
    ("Operasyon", "Kullanılabilirlik Kaybı (GWh)", GWH, "Arıza, şebeke kesintisi ve planlı bakım kaybının toplamı.",
     "[Arıza Kaybı (GWh)] + [Şebeke Kesintisi Kaybı (GWh)] + [Planlı Bakım Kaybı (GWh)]"),
    ("Operasyon", "Bütçe Kullanılabilirlik Kaybı (GWh)", GWH, "Bütçelenen kullanılabilirlik kaybı.", butce("SUM ( 'Bütçe'[Kullanılabilirlik Kaybı (MWh)] ) / 1000")),
    ("Operasyon", "Arıza Kaybı (GWh)", GWH, "Plansız arızalar yüzünden üretilemeyen enerji.", "SUM ( 'Üretim'[Arıza Kaybı (MWh)] ) / 1000"),
    ("Operasyon", "Şebeke Kesintisi Kaybı (GWh)", GWH, "Dış kaynaklı şebeke kesintileri yüzünden üretilemeyen enerji.", "SUM ( 'Üretim'[Şebeke Kesintisi Kaybı (MWh)] ) / 1000"),
    ("Operasyon", "Planlı Bakım Kaybı (GWh)", GWH, "Planlı bakım sırasında üretilemeyen enerji.", "SUM ( 'Üretim'[Planlı Bakım Kaybı (MWh)] ) / 1000"),
    ("Operasyon", "Plansız Arıza Adedi", ADET, "Dönemde başlayan plansız arıza sayısı; açık olaylar dahil.", f"CALCULATE ( COUNTROWS ( 'Olay' ), {ARIZA} )"),
    ("Operasyon", "Açık Arıza Adedi", ADET, "Henüz kapanmamış plansız arıza sayısı.", f"CALCULATE (\n    COUNTROWS ( 'Olay' ),\n    {ARIZA},\n    KEEPFILTERS ( 'Olay'[Durum] = \"Açık\" )\n)"),
    ("Operasyon", "Ortalama Onarım Süresi (MTTR)", SAAT, "Kapanan plansız arızaların ortalama süresi, saat.",
     f"CALCULATE (\n    AVERAGE ( 'Olay'[Süre (saat)] ),\n    {ARIZA},\n    {KAPALI}\n)"),
    ("Operasyon", "MTTR Hedefi (saat)", SAAT, "Aynı arızaların bileşen hedef onarım süresi ortalaması, saat.",
     f"CALCULATE (\n    AVERAGEX ( 'Olay', RELATED ( 'Bileşen'[Hedef Onarım Süresi (saat)] ) ),\n    {ARIZA},\n    {KAPALI}\n)"),
    ("Operasyon", "Arıza Gelir Kaybı (€)", AVRO, "Plansız arızaların gelir kaybı; olayın başladığı güne yazılır.", f"CALCULATE ( SUM ( 'Olay'[Kayıp Gelir (€)] ), {ARIZA} )"),
    ("Operasyon", "Onarım Maliyeti (€)", AVRO, "Plansız arızaların onarım gideri; OPEX'in içindedir.", f"CALCULATE ( SUM ( 'Olay'[Onarım Tutarı (€)] ), {ARIZA} )"),
    ("Operasyon", "Arıza Kaybı Kümülatif Payı %", YUZDE, "Pareto payı: gelir kaybı bu bileşen kadar veya daha büyük olan bileşenlerin toplam içindeki payı.",
     """VAR Buradaki = [Arıza Gelir Kaybı (€)]
VAR Hepsi = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( 'Bileşen'[Bileşen] ), "@Kayip", [Arıza Gelir Kaybı (€)] ), ALLSELECTED ( 'Bileşen' ) )
RETURN
    IF ( Buradaki > 0, DIVIDE ( SUMX ( FILTER ( Hepsi, [@Kayip] >= Buradaki ), [@Kayip] ), SUMX ( Hepsi, [@Kayip] ) ) )"""),
    ("Operasyon", "Olay Gelir Kaybı (€)", AVRO, "Bütün olayların gelir kaybı: plansız arıza, planlı bakım ve dış kaynaklı kesinti. Olay tablolarında kullanılır.", "SUM ( 'Olay'[Kayıp Gelir (€)] )"),
    ("Operasyon", "Olay Onarım Maliyeti (€)", AVRO, "Bütün olayların onarım gideri. Olay tablolarında kullanılır.", "SUM ( 'Olay'[Onarım Tutarı (€)] )"),
    ("Operasyon", "Kayıp Dağılımı (GWh)", GWH, "Kayıp Türü tablosundaki her türün üretim kaybı.",
     "SUMX (\n    'Kayıp Türü',\n    SWITCH (\n        'Kayıp Türü'[Kayıp Türü],\n        "
     + ",\n        ".join(f'"{a}", [{o}]' for a, o in KAYIP_TURU) + "\n    )\n)"),
    # Maliyet ve kârlılık
    ("Maliyet ve Kârlılık", "OPEX", AVRO, "Gerçekleşen işletme gideri.", "SUM ( 'Gider'[Tutar (€)] )"),
    ("Maliyet ve Kârlılık", "Bütçe OPEX", AVRO, "OPEX bütçesi; gerçekleşen aylar. Kalem kırılımı bütçede olmadığı için kalem seçilince boştur.",
     "IF (\n    NOT ISCROSSFILTERED ( 'Maliyet Kalemi' ),\n    " + butce("SUM ( 'Bütçe'[OPEX (€)] )").replace("\n", "\n    ") + "\n)"),
    ("Maliyet ve Kârlılık", "OPEX Sapması %", DEGISIM, "OPEX'in bütçeden farkı; artı değer bütçe aşımıdır.", "IF ( NOT ISBLANK ( [Bütçe OPEX] ), DIVIDE ( [OPEX] - [Bütçe OPEX], [Bütçe OPEX] ) )"),
    ("Maliyet ve Kârlılık", "OPEX / MW", AVRO, "Kurulu güç başına işletme gideri; dönem toplamıdır, yıllıklandırılmaz.", "DIVIDE ( [OPEX], [Kurulu Güç (MW)] )"),
    ("Maliyet ve Kârlılık", "Bütçe OPEX / MW", AVRO, "Kurulu güç başına bütçe gideri.", "DIVIDE ( [Bütçe OPEX], [Kurulu Güç (MW)] )"),
    ("Maliyet ve Kârlılık", "FAVÖK", AVRO, "Faiz, amortisman ve vergi öncesi kâr: Gelir − OPEX. Ay düzeyinde okunur.", "[Gelir] - [OPEX]"),
    ("Maliyet ve Kârlılık", "Bütçe FAVÖK", AVRO, "Bütçedeki FAVÖK; gerçekleşen aylar.", "[Bütçe Gelir] - [Bütçe OPEX]"),
    ("Maliyet ve Kârlılık", "FAVÖK Gerçekleşme %", YUZDE, "FAVÖK'ün bütçeyi karşılama oranı.", "DIVIDE ( [FAVÖK], [Bütçe FAVÖK] )"),
    ("Maliyet ve Kârlılık", "FAVÖK Marjı", YUZDE, "FAVÖK'ün gelire oranı.", "DIVIDE ( [FAVÖK], [Gelir] )"),
    ("Maliyet ve Kârlılık", "Bütçe FAVÖK Marjı", YUZDE, "Bütçe FAVÖK'ünün bütçe gelirine oranı.", "DIVIDE ( [Bütçe FAVÖK], [Bütçe Gelir] )"),
    # Zaman zekası
    ("Zaman Zekası\\Gelir", "Önceki Yıl Gelir", AVRO, "Bir önceki yılın aynı günlerinin geliri; yalnızca gerçekleşen günlerin karşılığı.", onceki_yil("[Gelir]")),
    ("Zaman Zekası\\Gelir", "Yıllık Değişim (€)", AVRO, "Gelirin önceki yılın aynı dönemine göre farkı.",
     "IF ( NOT ISBLANK ( [Önceki Yıl Gelir] ), [Gelir] - [Önceki Yıl Gelir] )"),
    ("Zaman Zekası\\Gelir", "Yıllık Değişim %", DEGISIM, "Gelirin önceki yılın aynı dönemine göre değişimi.", degisim("[Gelir]", "[Önceki Yıl Gelir]")),
    ("Zaman Zekası\\Gelir", "YBB Gelir", AVRO, "Yıl başından beri gelir.", ybb("[Gelir]")),
    ("Zaman Zekası\\Gelir", "YBB Bütçe Gelir", AVRO, "Yıl başından beri gelir bütçesi.", ybb("[Bütçe Gelir]")),
    ("Zaman Zekası\\Gelir", "YBB Bütçe Gerçekleşme %", YUZDE, "Yıl başından beri gelirin bütçeyi karşılama oranı.", "DIVIDE ( [YBB Gelir], [YBB Bütçe Gelir] )"),
    ("Zaman Zekası\\Gelir", "YBB Önceki Yıl Gelir", AVRO, "Önceki yılın başından aynı güne kadarki gelir.", ybb_onceki("[Gelir]")),
    ("Zaman Zekası\\Gelir", "YBB Yıllık Değişim %", DEGISIM, "Yıl başından beri gelirin önceki yıla göre değişimi.", degisim("[YBB Gelir]", "[YBB Önceki Yıl Gelir]")),
    ("Zaman Zekası\\Gelir", "Son 12 Ay Gelir", AVRO, "Seçili dönemin son gerçekleşen gününde biten 12 ayın geliri.", son12("[Gelir]")),
    ("Zaman Zekası\\Üretim", "Önceki Yıl Net Üretim (GWh)", GWH, "Bir önceki yılın aynı günlerinin net üretimi.", onceki_yil("[Net Üretim (GWh)]")),
    ("Zaman Zekası\\Üretim", "Net Üretim Yıllık Değişim %", DEGISIM, "Net üretimin önceki yılın aynı dönemine göre değişimi.", degisim("[Net Üretim (GWh)]", "[Önceki Yıl Net Üretim (GWh)]")),
    ("Zaman Zekası\\Üretim", "YBB Net Üretim (GWh)", GWH, "Yıl başından beri net üretim.", ybb("[Net Üretim (GWh)]")),
    ("Zaman Zekası\\Üretim", "Son 12 Ay Net Üretim (GWh)", GWH, "Son gerçekleşen günde biten 12 ayın net üretimi.", son12("[Net Üretim (GWh)]")),
    ("Zaman Zekası\\FAVÖK", "Önceki Yıl FAVÖK", AVRO, "Bir önceki yılın aynı döneminin FAVÖK'ü.", onceki_yil("[FAVÖK]")),
    ("Zaman Zekası\\FAVÖK", "FAVÖK Yıllık Değişim %", DEGISIM, "FAVÖK'ün önceki yılın aynı dönemine göre değişimi.", degisim("[FAVÖK]", "[Önceki Yıl FAVÖK]")),
    ("Zaman Zekası\\FAVÖK", "YBB FAVÖK", AVRO, "Yıl başından beri FAVÖK.", ybb("[FAVÖK]")),
    ("Zaman Zekası\\FAVÖK", "Son 12 Ay FAVÖK", AVRO, "Son gerçekleşen günde biten 12 ayın FAVÖK'ü.", son12("[FAVÖK]")),
    # Risk ve fırsat
    ("Risk ve Fırsat", "Risk Skoru", PUAN100, "0–100; yüksek değer yüksek risk. %60 varlık sağlığı, %25 arıza kaybı, %15 arıza sıklığı.",
     "0.60 * [Risk Puanı (Sağlık)] + 0.25 * [Risk Puanı (Arıza Kaybı)] + 0.15 * [Risk Puanı (Arıza Sıklığı)]"),
    ("Risk ve Fırsat", "Risk Puanı (Sağlık)", PUAN100, "En zayıf bileşenin sağlığı 100 ise 0, 40 ve altıysa 100 puan.",
     agirlikli("MAX ( 0, MIN ( 100, DIVIDE ( 100 - [En Düşük Varlık Sağlığı], 60 ) * 100 ) )")),
    ("Risk ve Fırsat", "Risk Puanı (Arıza Kaybı)", PUAN100, "Son 12 ay arıza kaybı potansiyelin %5'i ve üstüyse 100 puan.",
     agirlikli("MIN ( 100, DIVIDE ( [Arıza Kaybı % (Son 12 Ay)], 0.05 ) * 100 )")),
    ("Risk ve Fırsat", "Risk Puanı (Arıza Sıklığı)", PUAN100, "Son 12 ayda 100 MW başına 70 ve üstü arıza 100 puan.",
     agirlikli("MIN ( 100, DIVIDE ( [Arıza Sıklığı (Son 12 Ay)], 70 ) * 100 )")),
    ("Risk ve Fırsat", "En Düşük Varlık Sağlığı", PUAN100, "Son gerçekleşen ayda en zayıf bileşenin sağlık endeksi (0–100).",
     f"VAR SonTarih = {SON}\nVAR SonAy = DATE ( YEAR ( SonTarih ), MONTH ( SonTarih ), 1 )\nRETURN\n    CALCULATE ( MIN ( 'Varlık Sağlığı'[Sağlık Endeksi] ), 'Tarih'[Tarih] = SonAy )"),
    ("Risk ve Fırsat", "Arıza Kaybı % (Son 12 Ay)", YUZDE, "Son 12 ayda arıza kaybının potansiyel üretime oranı.",
     son12_risk("DIVIDE ( [Arıza Kaybı (GWh)], [Potansiyel Üretim (GWh)] )")),
    ("Risk ve Fırsat", "Arıza Sıklığı (Son 12 Ay)", PUAN100, "Son 12 ayda 100 MW kurulu güç başına plansız arıza sayısı.",
     son12_risk("DIVIDE ( [Plansız Arıza Adedi], [Kurulu Güç (MW)] ) * 100")),
    ("Risk ve Fırsat", "Kritik Santral Sayısı", ADET, "Risk skoru 40 ve üstü olan santral sayısı.",
     "COUNTROWS ( FILTER ( VALUES ( 'Santral'[Santral ID] ), [Risk Skoru] >= 40 ) )"),
    ("Risk ve Fırsat", "Kritik Santrallerin Geliri (€)", AVRO, "Risk skoru 40 ve üstü olan santrallerin seçili dönem geliri.",
     "SUMX ( FILTER ( VALUES ( 'Santral'[Santral ID] ), [Risk Skoru] >= 40 ), [Gelir] )"),
    ("Risk ve Fırsat", "Geri Kazanılabilir Gelir (€)", AVRO, "Santral bazında bütçeyi aşan kullanılabilirlik, kısıt ve performans kaybının gerçekleşen fiyatla değeri.",
     f"""SUMX (
    VALUES ( 'Santral'[Santral ID] ),
    VAR FazlaKayip =
        {fazla("Kullanılabilirlik Kaybı (GWh)", "Bütçe Kullanılabilirlik Kaybı (GWh)")}
            + {fazla("Kısıt Kaybı (GWh)", "Bütçe Kısıt Kaybı (GWh)")}
            + {fazla("Performans Kaybı (GWh)", "Bütçe Performans Kaybı (GWh)")}
    RETURN
        FazlaKayip * 1000 * [Gerçekleşen Fiyat (€/MWh)]
)"""),
    ("Risk ve Fırsat", "Seçili Risk Eşiği", ADET, "Risk eşiği dilimleyicisinde seçilen değer; seçim yoksa 0 (bütün santraller).", "MIN ( 'Risk eşiği'[Risk eşiği] )"),
    ("Risk ve Fırsat", "Risk Eşiği Süzgeci", ADET, "Santralin risk skoru seçili eşiğe eşit veya büyükse 1; görsel süzgeci olarak kullanılır.",
     "VAR Esik = [Seçili Risk Eşiği]\nRETURN\n    IF ( Esik = 0, 1, IF ( [Risk Skoru] >= Esik, 1 ) )"),
    ("Risk ve Fırsat", "Anomali Etkisi (€)", AVRO, "Anomalilerin gelir etkisi; eksi değer kayıptır.", "SUM ( 'Anomali Etkisi'[Etki (€)] )"),
    ("Risk ve Fırsat", "Anomali Etkisi (GWh)", GWH, "Anomalilerin enerji etkisi; eksi değer kayıptır.", "SUM ( 'Anomali Etkisi'[Etki (MWh)] ) / 1000"),
    # Bilgi
    ("Bilgi", "Son Gerçekleşen Tarih", GUN, "Gerçekleşen verinin son günü.", BITIS),
    ("Bilgi", "Seçili Dönem Metni", None, "Seçimin gerçekleşen aylarını yazar; örnek: Ocak–Ekim 2026.", f"""VAR IlkTarih = MIN ( 'Tarih'[Tarih] )
VAR SonTarih = {SON}
VAR IlkMetin = FORMAT ( IlkTarih, IF ( YEAR ( IlkTarih ) = YEAR ( SonTarih ), "MMMM", "MMMM yyyy" ), "tr-TR" )
VAR SonMetin = FORMAT ( SonTarih, "MMMM yyyy", "tr-TR" )
RETURN
    SWITCH (
        TRUE (),
        IlkTarih > SonTarih, "Gerçekleşen veri yok",
        YEAR ( IlkTarih ) = YEAR ( SonTarih ) && MONTH ( IlkTarih ) = MONTH ( SonTarih ), SonMetin,
        IlkMetin & "–" & SonMetin
    )"""),

    # SVG bileşenleri: svg_uret.py
    *svg_olculeri(),
]

# Hesaplama grubu: (ad, açıklama, DAX, biçim ifadesi)
M = "SELECTEDMEASURE ()"
# Yüzde ölçüleri listeden seçilir; yeni eklenen yüzde ölçüleri kendiliğinden girer
YUZDE_MI = "ISSELECTEDMEASURE ( " + ", ".join(f"[{o[1]}]" for o in OLCULER if o[2] and "%" in o[2]) + " )"
ZAMAN = [
    ("Seçili Dönem", "Seçili dönemin değeri", M, None),
    ("Önceki Yıl", "Önceki yılın aynı dönemi", onceki_yil(M), None),
    ("Yıllık Değişim %", "Önceki yıla göre değişim; yüzde ölçülerinde yüzde puan farkı",
     f"VAR Simdi = {M}\nVAR Onceki =\n    " + onceki_yil(M).replace("\n", "\n    ")
     + f"\nRETURN\n    IF (\n        NOT ISBLANK ( Onceki ),\n        IF ( {YUZDE_MI}, ( Simdi - Onceki ) * 100, DIVIDE ( Simdi - Onceki, Onceki ) )\n    )",
     f"IF (\n    {YUZDE_MI},\n    \"+0.00 \"\"puan\"\";-0.00 \"\"puan\"\";0.00 \"\"puan\"\"\",\n    \"{DEGISIM}\"\n)"),
    ("YBB", "Yıl başından beri", ybb(M), None),
    ("YBB Önceki Yıl", "Önceki yılın başından aynı güne kadar", ybb_onceki(M), None),
    ("Son 12 Ay", "Son gerçekleşen günde biten 12 ay", son12(M), None),
]
# Alan parametresi: (görünen ad, ölçü)
METRIK = [("Gelir", "Gelir"), ("Net Üretim (GWh)", "Net Üretim (GWh)"), ("FAVÖK", "FAVÖK"),
          ("Gerçekleşen Fiyat (€/MWh)", "Gerçekleşen Fiyat (€/MWh)"), ("Kullanılabilirlik %", "Kullanılabilirlik %"),
          ("Kısıt Kaybı %", "Kısıt Kaybı %"), ("OPEX", "OPEX")]

# ================================================================ TMDL üretimi
VERI_TURU = {"metin": "string", "tam": "int64", "ondalık": "double", "gun": "dateTime", "zaman": "dateTime", "mantik": "boolean"}
M_TURU = {"metin": "type text", "tam": "Int64.Type", "ondalık": "type number", "gun": "type date", "zaman": "type datetime", "mantik": "type logical"}


def tirnak(ad):
    return "'" + ad.replace("'", "''") + "'"


def etiket(*p):
    return f"lineageTag: {uuid.uuid5(AD_ALANI, '/'.join(p))}"


def girintile(metin, n):
    return ["\t" * n + s if s.strip() else "" for s in metin.strip("\n").split("\n")]


def sutun_tmdl(tablo, ad, tur, sec, aciklama, kaynak=None, dax=None):
    s = [f"\t/// {aciklama}", f"\tcolumn {tirnak(ad)}" + (" =" if dax else "")]
    s += girintile(dax, 3) if dax else []
    s.append(f"\t\tdataType: {VERI_TURU[tur]}")
    s += ["\t\tisKey"] if sec.get("k") else []
    s += ["\t\tisHidden"] if sec.get("g") else []
    b = sec.get("b") or {"gun": GUN, "zaman": GUN + " HH:mm", "tam": "0"}.get(tur)
    s += [f"\t\tformatString: {b}"] if b else []
    s.append("\t\t" + etiket(tablo, "sütun", ad))
    s += [f"\t\tdataCategory: {sec['v']}"] if sec.get("v") else []
    s.append("\t\tsummarizeBy: none")
    s += [f"\t\tsourceColumn: {kaynak}"] if kaynak else []
    s += [f"\t\tsortByColumn: {tirnak(sec['s'])}"] if sec.get("s") else []
    s += ["", "\t\tannotation SummarizationSetBy = User"]
    s += ["", "\t\tannotation UnderlyingDateTimeDataType = Date"] if tur == "gun" else []
    return s + [""]


def sorgu(csv, sutunlar):
    """CSV için Power Query (M) sorgusu: oku, başlıkları yükselt, türleri en-US ile ata, Türkçe adlandır."""
    tur = ",\n".join(f'        {{"{c}", {M_TURU[t]}}}' for c, _, t, _ in sutunlar)
    ad = ",\n".join(f'        {{"{c}", "{a}"}}' for c, a, _, _ in sutunlar)
    bos = ('\n    // Boş metin anahtarları null yapılır\n    Boslar = Table.ReplaceValue(Turler, "", null, Replacer.ReplaceValue, {"anomali_id"}),'
           if csv == "fact_olay" else "")
    return f"""let
    // CSV dosyası proje klasöründen okunur (UTF-8)
    Kaynak = Csv.Document(File.Contents(ProjeKlasoru & "\\Veri\\{csv}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Basliklar = Table.PromoteHeaders(Kaynak, [PromoteAllScalars = true]),
    // Sayı ve tarihler nokta ondalıklı olduğu için en-US kültürüyle çevrilir
    Turler = Table.TransformColumnTypes(Basliklar, {{
{tur}
    }}, "en-US"),{bos}
    Adlar = Table.RenameColumns({"Boslar" if bos else "Turler"}, {{
{ad}
    }})
in
    Adlar"""


def tablo_tmdl(csv):
    ad, grup, gizli, sutunlar = TABLOLAR[csv]
    _, _, amac, aciklama = TABLO[csv]
    s = [f"/// {amac}", f"table {tirnak(ad)}"] + (["\tisHidden"] if gizli else []) + ["\t" + etiket(ad)]
    s += ["\tdataCategory: Time"] if ad == "Tarih" else []
    s.append("")
    for c, m, t, sec in sutunlar:
        s += sutun_tmdl(ad, m, t, sec, aciklama[c], kaynak=m)
    for m, ac, dax in HESAP_SUTUN.get(ad, []):
        s += sutun_tmdl(ad, m, "ondalık", G, ac, dax=dax)
    if ad == "Tarih":
        s += ["\t/// Yıldan güne iniş", "\thierarchy Takvim", "\t\t" + etiket(ad, "hiyerarşi"), ""]
        for d in ("Yıl", "Çeyrek", "Ay", "Tarih"):
            s += [f"\t\tlevel {tirnak(d)}", "\t\t\t" + etiket(ad, "düzey", d), f"\t\t\tcolumn: {tirnak(d)}", ""]
    s += [f"\tpartition {tirnak(ad)} = m", "\t\tmode: import", f"\t\tqueryGroup: {tirnak(grup)}", "\t\tsource ="]
    return "\n".join(s + girintile(sorgu(csv, sutunlar), 4)) + "\n"


def olculer_tmdl():
    s = ["/// Raporun bütün ölçüleri", "table 'Ölçüler'", "\t" + etiket("Ölçüler"), ""]
    for klasor, ad, bicim, aciklama, dax in OLCULER:
        s += [f"\t/// {aciklama}", f"\tmeasure {tirnak(ad)} ="] + girintile(dax, 3)
        s += [f"\t\tformatString: {bicim}"] if bicim else []
        s += [f"\t\tdisplayFolder: {klasor}", "\t\t" + etiket("ölçü", ad)]
        s += ["\t\tdataCategory: ImageUrl", ""] if klasor == SVG_KLASOR else [""]
    s += sutun_tmdl("Ölçüler", "Boş", "metin", G, "Tablonun var olması için gereken boş sütun", kaynak="Boş")
    s += ["\tpartition 'Ölçüler' = m", "\t\tmode: import", "\t\tqueryGroup: 'Bilgi'", "\t\tsource ="]
    return "\n".join(s + girintile('let\n    // Ölçüleri tutan boş tablo\n    Kaynak = #table(type table [Boş = text], {})\nin\n    Kaynak', 4)) + "\n"


def zaman_tmdl():
    s = ["/// Seçili ölçüyü farklı dönemlerde gösteren hesaplama grubu", "table 'Zaman görünümü'", "\t" + etiket("Zaman görünümü"), "",
         "\tcalculationGroup", "\t\tprecedence: 10", ""]
    for i, (ad, ac, dax, bicim) in enumerate(ZAMAN):
        s += [f"\t\t/// {ac}", f"\t\tcalculationItem {tirnak(ad)} ="] + girintile(dax, 4) + [f"\t\t\tordinal: {i}", ""]
        s += ["\t\t\tformatStringDefinition ="] + girintile(bicim, 5) + [""] if bicim else []
    s += sutun_tmdl("Zaman görünümü", "Zaman görünümü", "metin", {"s": "Sıra"}, "Dönem görünümünün adı", kaynak="Name")
    s += sutun_tmdl("Zaman görünümü", "Sıra", "tam", G, "Gösterim sırası", kaynak="Ordinal")
    return "\n".join(s)


def metrik_tmdl():
    s = ["/// Görselde gösterilecek ölçüyü seçtiren alan parametresi", "table Metrik", "\t" + etiket("Metrik"), ""]
    ortak = "\t\tsummarizeBy: none"
    s += ["\tcolumn Metrik", "\t\t" + etiket("Metrik", "1"), ortak, "\t\tsourceColumn: [Value1]", "\t\tsortByColumn: 'Metrik Sırası'", "",
          "\t\trelatedColumnDetails", "\t\t\tgroupByColumn: 'Metrik Alanları'", "",
          "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tcolumn 'Metrik Alanları'", "\t\tisHidden", "\t\t" + etiket("Metrik", "2"), ortak, "\t\tsourceColumn: [Value2]",
          "\t\tsortByColumn: 'Metrik Sırası'", "", "\t\textendedProperty ParameterMetadata =", "\t\t\t\t{", '\t\t\t\t  "version": 3,',
          '\t\t\t\t  "kind": 2', "\t\t\t\t}", "", "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tcolumn 'Metrik Sırası'", "\t\tisHidden", "\t\tformatString: 0", "\t\t" + etiket("Metrik", "3"), ortak,
          "\t\tsourceColumn: [Value3]", "", "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tpartition Metrik = calculated", "\t\tmode: import", "\t\tsource ="]
    satir = ",\n".join(f"    (\"{a}\", NAMEOF ( 'Ölçüler'[{o}] ), {i})" for i, (a, o) in enumerate(METRIK))
    return "\n".join(s + girintile("{\n" + satir + "\n}", 4)) + "\n"


def liste_tmdl(ad, aciklama, sutunlar, satirlar):
    """Dilimleyici ve eksenlerde kullanılan, ilişkisiz küçük tablo. sutunlar: (ad, tür, seçenekler, açıklama)"""
    dax_turu = {"metin": "STRING", "tam": "INTEGER"}
    s = [f"/// {aciklama}", f"table {tirnak(ad)}", "\t" + etiket(ad), ""]
    for c, t, sec, ac in sutunlar:
        s += sutun_tmdl(ad, c, t, sec, ac, kaynak=f"[{c}]")
    satir = ",\n".join("        { " + ", ".join(json.dumps(x, ensure_ascii=False) for x in r) + " }" for r in satirlar)
    dax = "DATATABLE (\n" + "".join(f'    "{c}", {dax_turu[t]},\n' for c, t, _, _ in sutunlar) + "    {\n" + satir + "\n    }\n)"
    return "\n".join(s + [f"\tpartition {tirnak(ad)} = calculated", "\t\tmode: import", "\t\tsource ="] + girintile(dax, 4)) + "\n"


def hareket_tmdl():
    """SVG animasyonlarını açıp kapatan seçim; hiçbir tabloyla ilişkisi yoktur."""
    s = ["/// SVG animasyonlarını açar veya kapatır; animasyon yalnızca Açık seçiliyken üretilir", "table Hareket", "\t" + etiket("Hareket"), ""]
    s += sutun_tmdl("Hareket", "Hareket", "metin", {"s": "Hareket Sırası"}, "Açık veya Kapalı", kaynak="Hareket")
    s += sutun_tmdl("Hareket", "Hareket Sırası", "tam", G, "Sıralama", kaynak="Hareket Sırası")
    s += ["\tpartition Hareket = m", "\t\tmode: import", "\t\tqueryGroup: 'Bilgi'", "\t\tsource ="]
    return "\n".join(s + girintile('let\n    Kaynak = #table(type table [Hareket = text, Hareket Sırası = Int64.Type], {{"Açık", 1}, {"Kapalı", 2}})\nin\n    Kaynak'.replace("Hareket Sırası =", '#"Hareket Sırası" ='), 4)) + "\n"


def dosyalar():
    """Modelin bütün TMDL dosyalarını {göreli yol: metin} olarak döndürür."""
    d = {"database.tmdl": "database AltaveraPulse\n\tcompatibilityLevel: 1601\n"}
    d["expressions.tmdl"] = "\n".join([
        "/// Proje klasörünün yolu. Proje taşınırsa Power BI'da Verileri dönüştür > Parametreleri düzenle ile değiştirin.",
        f'expression ProjeKlasoru = "{KOK}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        "\t" + etiket("ProjeKlasoru"), "\tqueryGroup: Parametreler", "", "\tannotation PBI_ResultType = Text", ""])
    s = []
    for t, c, b, bc in ILISKILER:
        s += [f"relationship {uuid.uuid5(AD_ALANI, f'ilişki/{t}/{c}/{b}')}", f"\tfromColumn: {tirnak(t)}.{tirnak(c)}",
              f"\ttoColumn: {tirnak(b)}.{tirnak(bc)}", ""]
    d["relationships.tmdl"] = "\n".join(s)
    for csv, (ad, *_) in TABLOLAR.items():
        d[f"tables/{ad}.tmdl"] = tablo_tmdl(csv)
    d["tables/Ölçüler.tmdl"], d["tables/Zaman görünümü.tmdl"], d["tables/Metrik.tmdl"] = olculer_tmdl(), zaman_tmdl(), metrik_tmdl()
    d["tables/Hareket.tmdl"] = hareket_tmdl()
    d["tables/Risk eşiği.tmdl"] = liste_tmdl("Risk eşiği", "Risk & Fırsat sayfasında en düşük risk skorunu seçtirir; ilişkisi yoktur",
                                             [("Risk eşiği", "tam", {"b": '"≥ "0'}, "En düşük risk skoru")], [(i,) for i in range(0, 65, 5)])
    d["tables/Kayıp Türü.tmdl"] = liste_tmdl("Kayıp Türü", "Kayıp dağılımı grafiğinin ekseni; ilişkisi yoktur",
                                             [("Kayıp Türü", "metin", {"s": "Kayıp Türü Sırası"}, "Üretim kaybının türü"), ("Kayıp Türü Sırası", "tam", G, "Sıralama")],
                                             [(a, i + 1) for i, (a, _) in enumerate(KAYIP_TURU)])
    adlar = ["Ölçüler", *(v[0] for v in TABLOLAR.values()), "Zaman görünümü", "Metrik", "Hareket", "Risk eşiği", "Kayıp Türü"]
    sira = json.dumps(["ProjeKlasoru", *(v[0] for v in TABLOLAR.values()), "Ölçüler", "Hareket"], ensure_ascii=False)
    s = ["model Model", "\tculture: tr-TR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures",
         "\tsourceQueryCulture: tr-TR", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
         "\tannotation __PBI_TimeIntelligenceEnabled = 0", "", f"\tannotation PBI_QueryOrder = {sira}", ""]
    for i, g in enumerate(("Parametreler", "Boyut Tabloları", "Olgu Tabloları", "Bilgi")):
        s += [f"queryGroup {tirnak(g)}", "", f"\tannotation PBI_QueryGroupOrder = {i}", ""]
    d["model.tmdl"] = "\n".join(s + [f"ref table {tirnak(a)}" for a in adlar]) + "\n"
    return d


# ================================================================ Yazma, birleştirme, doğrulama
def tmdl_araci(kaynak, hedef=None):
    k = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(KOK / "Kodlar" / "tmdl_araci.ps1"), "-Kaynak", str(kaynak)]
    c = subprocess.run(k + (["-Hedef", str(hedef)] if hedef else []), capture_output=True, encoding="utf-8", errors="replace")
    if c.returncode or "TAMAM" not in c.stdout:
        sys.exit(f"Model doğrulanamadı, Rapor\\ değiştirilmedi.\n{c.stdout}{c.stderr}")
    return c.stdout.strip()


def oku_klasor(k):
    return {p.relative_to(k).as_posix(): p.read_text(encoding="utf-8") for p in sorted(Path(k).rglob("*.tmdl"))} if Path(k).exists() else {}


def olcu_listesi():
    s = ["# ALTAVERA PULSE — Ölçü Listesi", "",
         f"Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · {len(OLCULER)} ölçü, `Ölçüler` tablosunda · Üreten betik: `Kodlar\\model_uret.py`", "",
         "Biçimler tr-TR kültürüyle gösterilir: `#,0.0` → 1.234,5 ve `0.0%` → 97,8%. "
         "Bütçe ölçüleri, adında \"Tam Yıl\" yazmıyorsa yalnızca gerçekleşen ayları toplar.", ""]
    for k in dict.fromkeys(o[0] for o in OLCULER):
        s += [f"## {k.replace(chr(92), ' › ')}", "", "| Ölçü | Biçim | Açıklama |", "|---|---|---|"]
        s += [f"| {ad} | {f'`{b.split(chr(59))[0]}`' if b else 'görüntü (SVG)' if kl == SVG_KLASOR else 'metin'} | {ac} |" for kl, ad, b, ac, _ in OLCULER if kl == k] + [""]
    s += ["## Hesaplama grubu: Zaman görünümü", "", "Seçilen ölçüyü farklı dönemlerde gösterir.", "", "| Öğe | Açıklama |", "|---|---|"]
    s += [f"| {a} | {ac} |" for a, ac, *_ in ZAMAN]
    s += ["", "## Alan parametresi: Metrik", "", "Görselde gösterilecek ölçüyü dilimleyiciyle seçtirir: "
          + ", ".join(a for a, _ in METRIK) + ".", "",
          "## Hareket seçimi", "", "`Hareket` tablosunun Açık / Kapalı seçimi SVG animasyonlarını yönetir. Açık seçili değilse animasyon üretilmez.", "",
          "## Yardımcı tablolar", "", "- `Risk eşiği`: Risk & Fırsat sayfasındaki dilimleyici (0–60). `Seçili Risk Eşiği` ve `Risk Eşiği Süzgeci` ölçüleri okur.",
          "- `Kayıp Türü`: Santral Profili sayfasındaki kayıp dağılımı grafiğinin ekseni. `Kayıp Dağılımı (GWh)` ölçüsü okur.", ""]
    yaz(KOK / "Belgeler" / "Olcu_Listesi.md", "\n".join(s))


def main():
    if powerbi_acik():
        sys.exit("Power BI Desktop açık. Kapatıp yeniden çalıştırın; Rapor\\ altındaki dosyalar değiştirilmedi.")
    tanim = MODEL / "definition"
    with tempfile.TemporaryDirectory() as g:
        g = Path(g)
        for yol, metin in dosyalar().items():
            yaz(g / "ham" / yol, metin)
        tmdl_araci(g / "ham", g / "yeni")
        yeni, sonuc, korunan = oku_klasor(g / "yeni"), g / "yeni", []
        if tanim.exists():
            if not TABAN.exists():
                sys.exit("Kodlar\\.taban\\model yok; elle yapılan değişiklikler ayırt edilemediği için model yazılmadı.")
            tmdl_araci(tanim, g / "disk")
            disk, taban = oku_klasor(g / "disk"), oku_klasor(TABAN)
            for yol in sorted({*yeni, *disk}):
                metin, k = tmdl_birlestir(taban.get(yol, ""), disk.get(yol, ""), yeni.get(yol, ""))
                korunan += k
                if metin.strip():
                    yaz(g / "birlesik" / yol, metin)
            sonuc = g / "son"
            tmdl_araci(g / "birlesik", sonuc)
        ozet = tmdl_araci(sonuc)
        for eski in ([p for p in tanim.rglob("*.tmdl")] if tanim.exists() else []):
            if not (sonuc / eski.relative_to(tanim)).exists():
                eski.unlink()
        shutil.copytree(sonuc, tanim, dirs_exist_ok=True)
        shutil.rmtree(TABAN, ignore_errors=True)
        shutil.copytree(g / "yeni", TABAN)
    olcu_listesi()
    print(ozet)
    print("Elle yapılan ve korunan değişiklikler:\n  " + "\n  ".join(korunan) if korunan else "Elle yapılmış değişiklik yok.")


if __name__ == "__main__":
    main()
