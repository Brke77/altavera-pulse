"""ALTAVERA PULSE - Belgeler\\Veri_Sozlugu.md dosyasını CSV'lerden üretir (Veri\\ salt okunur).
Kullanım: .venv\\Scripts\\python.exe Kodlar\\sozluk_uret.py
Hazırlayan: Sadullah Berke Türkmen"""
import sys
import pandas as pd
from veri_incele import oku, ANAHTAR, ILISKI, VERI

sys.stdout.reconfigure(encoding="utf-8")

# Tablo: (tür, tane düzeyi, amaç, {sütun: açıklama})
TABLO = {
    "dim_tarih": ("Boyut", "Gün", "Takvim. Gerçekleşen ve bütçe dönemini birlikte kapsar.", {
        "tarih": "Gün; tablonun anahtarı", "yil": "Takvim yılı", "ceyrek_no": "Çeyrek numarası (1–4)",
        "ceyrek": "Çeyrek etiketi", "yil_ceyrek": "Yıl ve çeyrek etiketi", "ay_no": "Ay numarası; ay adlarını sıralar",
        "ay_adi": "Ay adı (Türkçe)", "ay_kisa": "Kısa ay adı", "yil_ay": "Yıl-ay etiketi",
        "yil_ay_no": "Yıl-ay sıralama numarası", "ay_baslangic": "Ayın ilk günü; aylık olgu tablolarının tarihi",
        "ay_gun_sayisi": "Aydaki gün sayısı", "iso_hafta": "ISO hafta numarası", "gun_no_ay": "Ay içindeki gün",
        "gun_no_yil": "Yıl içindeki gün", "haftanin_gunu_no": "Haftanın günü (1 = Pazartesi)", "gun_adi": "Gün adı",
        "gun_kisa": "Kısa gün adı", "hafta_sonu": "Cumartesi veya pazar mı",
        "mevsim_kuzey": "Kuzey yarımküreye göre mevsim",
        "gerceklesen_donem": "Gün için gerçekleşen veri var mı (31.10.2026'ya kadar True)"}),
    "dim_santral": ("Boyut", "Santral", "Portföydeki santraller: konum, kurulu güç, ekipman, satış modeli ve yüklenici.", {
        "santral_id": "Santral anahtarı", "santral_adi": "Santral adı", "teknoloji_kodu": "Teknoloji anahtarı",
        "ulke_kodu": "Ülke anahtarı", "pazar_kodu": "Elektrik pazarı anahtarı", "bolge": "Portföy bölgesi",
        "il_bolge": "İl veya eyalet", "enlem": "Enlem (derece)", "boylam": "Boylam (derece)",
        "kurulu_guc_mw": "Kurulu güç (MW)", "ekipman_modeli": "Türbin, inverter veya hidro türbin modeli",
        "birim_guc_mw": "Bir ekipmanın gücü (MW)", "ekipman_adedi": "Ekipman sayısı",
        "devreye_alma_yili": "Devreye alınma yılı", "izleyici": "Güneş izleyici var mı (güneş dışında Uygulanmaz)",
        "satis_modeli": "Satış modeli: PPA, Hibrit veya Merchant",
        "ppa_orani": "Üretimin PPA ile satılan payı (0–1)", "ppa_fiyati_eur_mwh": "PPA fiyatı (€/MWh); Merchant santrallerde boş",
        "om_yuklenicisi": "Bakım ve onarım (O&M) yüklenicisi", "p50_kapasite_faktoru": "P50 kapasite faktörü (0–1)"}),
    "dim_teknoloji": ("Boyut", "Teknoloji", "Teknoloji adları, renkleri ve sıralaması.", {
        "teknoloji_kodu": "Teknoloji anahtarı", "teknoloji_adi": "Teknoloji adı", "renk_hex": "Raporda kullanılacak renk",
        "ikon": "Simge adı", "siralama": "Gösterim sırası"}),
    "dim_ulke": ("Boyut", "Ülke", "Ülkeler, bölgeleri, pazarları ve harita konumları.", {
        "ulke_kodu": "Ülke anahtarı (ISO-2)", "ulke_adi": "Ülke adı", "bolge": "Portföy bölgesi",
        "pazar_kodu": "Ülkenin elektrik pazarı", "iso3": "ISO-3 kodu; harita eşlemesi için",
        "iso_sayisal": "ISO sayısal kodu", "enlem": "Etiket konumu, enlem", "boylam": "Etiket konumu, boylam",
        "yarimkure": "Yarımküre; mevsim yorumunda kullanılır"}),
    "dim_pazar": ("Boyut", "Pazar", "Elektrik pazarları.", {
        "pazar_kodu": "Pazar anahtarı", "pazar_adi": "Pazar adı", "ulkeler": "Pazardaki ülke kodları"}),
    "dim_bilesen": ("Boyut", "Bileşen", "Arıza ve bakım kayıtlarının bağlandığı ekipman bileşenleri.", {
        "bilesen_id": "Bileşen anahtarı", "bilesen_adi": "Bileşen adı",
        "teknoloji_kodu": "Bileşenin teknolojisi; ORTAK bütün teknolojiler demektir", "kategori": "Bileşen kategorisi",
        "hedef_onarim_saat": "Hedef onarım süresi (saat); planlı bakımda boş",
        "saglik_izleniyor": "Aylık sağlık endeksi tutuluyor mu"}),
    "dim_maliyet_kalemi": ("Boyut", "Maliyet kalemi", "OPEX kalemleri.", {
        "maliyet_kalemi_id": "Maliyet kalemi anahtarı", "maliyet_kalemi_adi": "Kalem adı", "tur": "Sabit veya Değişken",
        "siralama": "Gösterim sırası"}),
    "dim_anomali": ("Boyut", "Anomali", "Portföyü etkileyen olağan dışı dönemler ve nedenleri.", {
        "anomali_id": "Anomali anahtarı", "anomali_adi": "Anomali adı", "anomali_turu": "Anomali türü",
        "baslangic_tarihi": "Başlangıç günü", "bitis_tarihi": "Bitiş günü", "neden": "Nedenin açıklaması",
        "mekanizmalar": "Etki mekanizmaları (metin liste)", "kapsam": "Etkilenen ülke, santral veya pazarlar (metin)",
        "ilgili_sayfa": "Veri setinin önerdiği rapor sayfaları"}),
    "fact_uretim_gunluk": ("Olgu", "Gün × santral", "Günlük üretim zinciri (potansiyelden nete), fiyat ve gelir. Ana olgu tablosu.", {
        "tarih": "Üretim günü", "santral_id": "Santral anahtarı",
        "kaynak_endeksi": "Rüzgâr, güneş veya su kaynağının beklenene oranı (1 = beklenen)",
        "potansiyel_uretim_mwh": "Eldeki kaynakla kayıpsız üretilebilecek enerji (MWh)",
        "ariza_kaybi_mwh": "Plansız arıza kaybı (MWh)", "sebeke_kesintisi_kaybi_mwh": "Dış kaynaklı şebeke kesintisi kaybı (MWh)",
        "planli_bakim_kaybi_mwh": "Planlı bakım kaybı (MWh)", "kisit_kaybi_mwh": "Şebeke kısıtı (curtailment) kaybı (MWh)",
        "performans_kaybi_mwh": "Performans kaybı (MWh)", "net_uretim_mwh": "Satılan net üretim (MWh)",
        "butce_net_uretim_mwh": "Günlüğe dağıtılmış P50 bütçe üretimi (MWh)",
        "gerceklesen_fiyat_eur_mwh": "PPA ve piyasa karışımı satış fiyatı (€/MWh)", "gelir_eur": "Toplam gelir (€)",
        "ppa_gelir_eur": "PPA geliri (€)", "piyasa_gelir_eur": "Piyasa satış geliri (€)"}),
    "fact_butce_aylik": ("Olgu", "Ay × santral", "Aylık bütçe: üretim, kayıplar, fiyat, gelir ve OPEX. 2026 sonuna kadar doludur.", {
        "ay_baslangic": "Ayın ilk günü", "santral_id": "Santral anahtarı", "butce_brut_mwh": "Bütçe brüt üretim (MWh)",
        "butce_kullanilabilirlik_kaybi_mwh": "Bütçelenen kullanılabilirlik kaybı (MWh)",
        "butce_kisit_kaybi_mwh": "Bütçelenen kısıt kaybı (MWh)", "butce_performans_kaybi_mwh": "Bütçelenen performans kaybı (MWh)",
        "butce_net_mwh": "P50 bütçe net üretim (MWh)", "butce_net_p90_mwh": "P90 net üretim, temkinli senaryo (MWh)",
        "butce_net_p10_mwh": "P10 net üretim, iyimser senaryo (MWh)", "butce_fiyat_eur_mwh": "Bütçe satış fiyatı (€/MWh)",
        "butce_gelir_eur": "Bütçe gelir (€)", "butce_opex_eur": "Bütçe OPEX (€)"}),
    "fact_opex_aylik": ("Olgu", "Ay × santral × maliyet kalemi", "Gerçekleşen işletme giderleri.", {
        "ay_baslangic": "Ayın ilk günü", "santral_id": "Santral anahtarı", "maliyet_kalemi_id": "Maliyet kalemi anahtarı",
        "tutar_eur": "Gider tutarı (€)"}),
    "fact_olay": ("Olgu", "Olay", "Plansız arıza, planlı bakım ve dış kaynaklı kesinti kayıtları.", {
        "olay_id": "Olay anahtarı", "santral_id": "Santral anahtarı", "bilesen_id": "Bileşen anahtarı",
        "olay_turu": "Olay türü", "baslangic_zamani": "Başlangıç tarihi ve saati",
        "bitis_zamani": "Bitiş tarihi ve saati; açık olayda boş", "baslangic_tarihi": "Başlangıç günü; takvim ilişkisi",
        "sure_saat": "Süre (saat); açık olayda boş", "etkilenen_guc_mw": "Devre dışı kalan güç (MW)",
        "kayip_enerji_mwh": "Olayın toplam enerji kaybı (MWh)", "kayip_gelir_eur": "Olayın toplam gelir kaybı (€)",
        "onarim_maliyeti_eur": "Onarım maliyeti (€); MK02 kaleminin kaynağı", "oncelik": "Öncelik: P1, P2, P3 veya Planlı",
        "durum": "Kapalı veya Açık", "anomali_id": "Bağlı anomali; çoğu olayda boş"}),
    "fact_piyasa_fiyati_gunluk": ("Olgu", "Gün × pazar", "Pazarların günlük ortalama elektrik fiyatı.", {
        "tarih": "Gün", "pazar_kodu": "Pazar anahtarı", "gunluk_ortalama_fiyat_eur_mwh": "Günlük ortalama fiyat (€/MWh)"}),
    "fact_varlik_sagligi_aylik": ("Olgu", "Ay × santral × bileşen", "İzlenen bileşenlerin aylık sağlık endeksi.", {
        "ay_baslangic": "Ayın ilk günü", "santral_id": "Santral anahtarı", "bilesen_id": "Bileşen anahtarı",
        "saglik_endeksi": "Sağlık endeksi (0–100; yüksek iyidir)"}),
    "fact_anomali_etki": ("Olgu", "Gün × santral × anomali × mekanizma", "Anomalilerin günlük enerji ve gelir etkisi.", {
        "anomali_id": "Anomali anahtarı", "santral_id": "Santral anahtarı", "tarih": "Gün",
        "mekanizma": "Etki yolu: Kaynak, Fiyat, Kısıt, Arıza vb.", "etki_mwh": "Enerji etkisi (MWh; eksi = kayıp)",
        "etki_eur": "Gelir etkisi (€; eksi = kayıp)"}),
    "veri_bilgisi": ("Bilgi", "Tek satır", "Veri setinin kimliği ve dönemleri. İlişkisi yoktur.", {
        "etiket": "Veri türü", "aciklama": "Sentetik veri notu", "sirket": "Şirket adı",
        "gercek_baslangic": "Gerçekleşen verinin ilk günü", "gercek_bitis": "Gerçekleşen verinin son günü",
        "butce_bitis": "Bütçenin son günü", "para_birimi": "Para birimi", "tohum": "Üretimde kullanılan rastgele tohum",
        "uretici": "Veriyi üreten betik", "yazar": "Yazar"}),
}

# Yıldız şemadaki karşılığı; yazılmayanlar etkin ilişkidir
ILISKI_NOT = {
    ("dim_ulke", "pazar_kodu"): "Modelde kurulmaz: Santral → Pazar ile ikinci bir yol oluşturur",
    ("dim_bilesen", "teknoloji_kodu"): "Modelde kurulmaz: ORTAK değeri teknoloji tablosunda yok, ayrıca ikinci yol oluşturur",
    ("dim_santral", "teknoloji_kodu"): "Etkin; Teknoloji filtresi olgulara Santral üzerinden ulaşır",
    ("dim_santral", "ulke_kodu"): "Etkin; Ülke filtresi olgulara Santral üzerinden ulaşır",
    ("dim_santral", "pazar_kodu"): "Etkin; Pazar hem Santral'i hem fiyat tablosunu filtreler",
    ("fact_olay", "anomali_id"): "Etkin; boş değerler anomaliye bağlı olmayan olaylardır",
}


def tur(s):
    if s.dtype == bool:
        return "Doğru/Yanlış"
    if "datetime" in str(s.dtype):
        d = s.dropna()
        return "Tarih" if (d == d.dt.normalize()).all() else "Tarih ve saat"
    if pd.api.types.is_integer_dtype(s):
        return "Tam sayı"
    return "Ondalık sayı" if pd.api.types.is_float_dtype(s) else "Metin"


def bicim(x):
    if isinstance(x, pd.Timestamp):
        return x.strftime("%Y-%m-%d" if x == x.normalize() else "%Y-%m-%d %H:%M:%S")
    m = str(x).replace("|", "\\|")
    return m if len(m) <= 60 else m[:57] + "…"


def sayi(n):
    return f"{n:,}".replace(",", ".")


if __name__ == "__main__":
    T = oku()
    eksik = [f"{t}.{c}" for t, d in T.items() for c in d.columns if c not in TABLO[t][3]]
    fazla = [f"{t}.{c}" for t, x in TABLO.items() for c in x[3] if c not in T[t].columns]
    assert not eksik and not fazla, f"Açıklaması eksik: {eksik}; veride olmayan: {fazla}"

    s = ["# ALTAVERA PULSE — Veri Sözlüğü", "",
         "Hazırlayan: Sadullah Berke Türkmen · Veri seti ve proje kurgusu: M. Mustafa Bolat · Kaynak: `Veri\\` klasöründeki 16 CSV · Üreten betik: `Kodlar\\sozluk_uret.py`", "",
         "Veri sentetiktir; Altavera Enerji kurgusal bir şirkettir. Dosyalar UTF-8, ayırıcı virgül, ondalık ayırıcı nokta "
         "(en-US). Para birimi Euro.", "",
         "- Gerçekleşen veri: 01.01.2024 – 31.10.2026", "- Bütçe ve takvim: 01.01.2024 – 31.12.2026", "",
         "## Tablolar", "", "| Tablo | Tür | Bir satır neyi anlatır | Satır | Sütun | Tarih aralığı |", "|---|---|---|---:|---:|---|"]
    for ad, (t, tane, _, _) in TABLO.items():
        d = T[ad]
        tc = next((c for c in ("tarih", "ay_baslangic", "baslangic_tarihi") if c in d.columns), None)
        ar = f"{d[tc].min():%d.%m.%Y} – {d[tc].max():%d.%m.%Y}" if tc else "—"
        s.append(f"| [{ad}](#{ad}) | {t} | {tane} | {sayi(len(d))} | {d.shape[1]} | {ar} |")
    s += ["", "## İlişkiler", "",
          "Bütün ilişkiler çoka birdir ve filtre tek yönlüdür (boyuttan olguya). "
          "\"Eşleşmeyen\", boş olmayan ama karşı tabloda bulunmayan satır sayısıdır.", "",
          "| Çok tarafı | Tek tarafı | Eşleşmeyen | Boş | Modeldeki yeri |", "|---|---|---:|---:|---|"]
    for a, ac, b, bc in ILISKI:
        x = T[a][ac]
        yok = int((~x.dropna().isin(T[b][bc])).sum())
        s.append(f"| {a}.{ac} | {b}.{bc} | {yok} | {sayi(int(x.isna().sum()))} | {ILISKI_NOT.get((a, ac), 'Etkin')} |")
    s += ["", "Aylık olgu tabloları takvime ayın ilk günüyle bağlanır; bu yüzden gün düzeyinde değil, ay ve üstünde okunur."]
    for ad, (t, tane, amac, sut) in TABLO.items():
        d = T[ad]
        k = ANAHTAR.get(ad)
        s += ["", f"## {ad}", "", amac, "",
              f"- Tür: {t} · Satır: {sayi(len(d))} · Bir satır: {tane}",
              f"- Anahtar: {' + '.join(f'`{c}`' for c in k) if k else 'yok'}"
              + (f" (tekrar eden: {int(d.duplicated(k).sum())})" if k else "")]
        bag = [f"`{ac}` → {b}" for a, ac, b, _ in ILISKI if a == ad]
        if bag:
            s.append(f"- Bağlandığı tablolar: {', '.join(bag)}")
        s += ["", "| Sütun | Tür | Açıklama | Örnek | Boş |", "|---|---|---|---|---:|"]
        for c, ac in sut.items():
            s.append(f"| {c} | {tur(d[c])} | {ac} | {bicim(d[c].dropna().iloc[0])} | {sayi(int(d[c].isna().sum()))} |")
    hedef = VERI.parent / "Belgeler" / "Veri_Sozlugu.md"
    hedef.write_text("\n".join(s) + "\n", encoding="utf-8")
    print(f"Yazıldı: {hedef} | {len(TABLO)} tablo, {sum(len(x[3]) for x in TABLO.values())} sütun, {len(ILISKI)} olası ilişki")
