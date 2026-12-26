"""ALTAVERA PULSE - CSV yapısını, anahtarları ve ilişkileri inceler (Veri\\ salt okunur).
Kullanım: .venv\\Scripts\\python.exe Kodlar\\veri_incele.py
Hazırlayan: Sadullah Berke Türkmen"""
import sys
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
VERI = Path(__file__).resolve().parent.parent / "Veri"

ANAHTAR = {
    "dim_anomali": ["anomali_id"], "dim_bilesen": ["bilesen_id"],
    "dim_maliyet_kalemi": ["maliyet_kalemi_id"], "dim_pazar": ["pazar_kodu"],
    "dim_santral": ["santral_id"], "dim_tarih": ["tarih"],
    "dim_teknoloji": ["teknoloji_kodu"], "dim_ulke": ["ulke_kodu"],
    "fact_anomali_etki": ["anomali_id", "santral_id", "tarih", "mekanizma"],
    "fact_butce_aylik": ["ay_baslangic", "santral_id"], "fact_olay": ["olay_id"],
    "fact_opex_aylik": ["ay_baslangic", "santral_id", "maliyet_kalemi_id"],
    "fact_piyasa_fiyati_gunluk": ["tarih", "pazar_kodu"],
    "fact_uretim_gunluk": ["tarih", "santral_id"],
    "fact_varlik_sagligi_aylik": ["ay_baslangic", "santral_id", "bilesen_id"],
}
# (çok tarafı, sütun, tek tarafı, sütun)
ILISKI = [
    ("dim_santral", "teknoloji_kodu", "dim_teknoloji", "teknoloji_kodu"),
    ("dim_santral", "ulke_kodu", "dim_ulke", "ulke_kodu"),
    ("dim_santral", "pazar_kodu", "dim_pazar", "pazar_kodu"),
    ("dim_ulke", "pazar_kodu", "dim_pazar", "pazar_kodu"),
    ("dim_bilesen", "teknoloji_kodu", "dim_teknoloji", "teknoloji_kodu"),
    ("fact_uretim_gunluk", "tarih", "dim_tarih", "tarih"),
    ("fact_uretim_gunluk", "santral_id", "dim_santral", "santral_id"),
    ("fact_butce_aylik", "ay_baslangic", "dim_tarih", "tarih"),
    ("fact_butce_aylik", "santral_id", "dim_santral", "santral_id"),
    ("fact_opex_aylik", "ay_baslangic", "dim_tarih", "tarih"),
    ("fact_opex_aylik", "santral_id", "dim_santral", "santral_id"),
    ("fact_opex_aylik", "maliyet_kalemi_id", "dim_maliyet_kalemi", "maliyet_kalemi_id"),
    ("fact_olay", "baslangic_tarihi", "dim_tarih", "tarih"),
    ("fact_olay", "santral_id", "dim_santral", "santral_id"),
    ("fact_olay", "bilesen_id", "dim_bilesen", "bilesen_id"),
    ("fact_olay", "anomali_id", "dim_anomali", "anomali_id"),
    ("fact_piyasa_fiyati_gunluk", "tarih", "dim_tarih", "tarih"),
    ("fact_piyasa_fiyati_gunluk", "pazar_kodu", "dim_pazar", "pazar_kodu"),
    ("fact_varlik_sagligi_aylik", "ay_baslangic", "dim_tarih", "tarih"),
    ("fact_varlik_sagligi_aylik", "santral_id", "dim_santral", "santral_id"),
    ("fact_varlik_sagligi_aylik", "bilesen_id", "dim_bilesen", "bilesen_id"),
    ("fact_anomali_etki", "tarih", "dim_tarih", "tarih"),
    ("fact_anomali_etki", "santral_id", "dim_santral", "santral_id"),
    ("fact_anomali_etki", "anomali_id", "dim_anomali", "anomali_id"),
]
TARIH = {"tarih", "ay_baslangic", "baslangic_tarihi", "bitis_tarihi", "baslangic_zamani",
         "bitis_zamani", "gercek_baslangic", "gercek_bitis", "butce_bitis"}


def oku():
    """Bütün CSV dosyalarını okur; tarih sütunlarını tarih türüne çevirir."""
    t = {}
    for f in sorted(VERI.glob("*.csv")):
        d = pd.read_csv(f, encoding="utf-8")
        for c in TARIH & set(d.columns):
            d[c] = pd.to_datetime(d[c], errors="raise")
        t[f.stem] = d
    return t


if __name__ == "__main__":
    T = oku()
    for ad, d in T.items():
        k = ANAHTAR.get(ad)
        tekrar = int(d.duplicated(k).sum()) if k else "-"
        print(f"\n## {ad}: {len(d)} satır x {d.shape[1]} sütun | anahtar {k} | tekrar eden anahtar: {tekrar}"
              f" | tam tekrar satır: {int(d.duplicated().sum())}")
        for c in d.columns:
            s = d[c]
            say = pd.api.types.is_numeric_dtype(s) and s.dtype != bool
            aralik = f"{s.min()} .. {s.max()}" if say or "datetime" in str(s.dtype) else ""
            deger = "" if say or s.nunique() > 8 else str(s.dropna().unique().tolist())
            print(f"  {c:34} {str(s.dtype):16} boş={int(s.isna().sum()):5} farklı={s.nunique():6} {aralik} {deger[:170]}")
    print("\n## İLİŞKİLER (eşleşmeyen = tek tarafında bulunmayan satır)")
    for a, ac, b, bc in ILISKI:
        s = T[a][ac].dropna()
        yok = s[~s.isin(T[b][bc])]
        kullanilmayan = sorted(set(T[b][bc]) - set(s)) if len(T[b]) < 60 else []
        print(f"  {a}.{ac} -> {b}.{bc}: eşleşmeyen={len(yok)} {sorted(yok.unique().tolist())[:5] if len(yok) else ''}"
              f" boş={int(T[a][ac].isna().sum())} | karşılığı olmayan tek taraf: {kullanilmayan}")
