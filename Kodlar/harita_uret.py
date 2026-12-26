"""ALTAVERA PULSE - Natural Earth ülke sınırlarını SVG yollarına sadeleştirir.

Kullanım: .venv\\Scripts\\python.exe Kodlar\\harita_uret.py
Girdi : Tasarim\\harita\\ne_50m_admin_0_countries.geojson (kaynak ve lisans: Tasarim\\harita\\KAYNAK.md)
Çıktı : Tasarim\\harita\\harita.json; svg_uret.py harita bileşenlerinde kullanır.
Portföydeki ülkeler Veri\\dim_ulke.csv dosyasından gelir.
Hazırlayan: Sadullah Berke Türkmen"""
import csv
import json
import math
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
KOK = Path(__file__).resolve().parent.parent
HARITA = KOK / "Tasarim" / "harita"
# Pano: boylam ve enlem sınırları, 1 enlem derecesinin çizim birimi. Boylam, orta enlemin kosinüsüyle daraltılır.
PANOLAR = {"avrupa": {"bati": -13, "dogu": 45, "guney": 35, "kuzey": 59, "birim": 30, "orta": 47},
           "latin": {"bati": -82, "dogu": -34, "guney": -56, "kuzey": 6, "birim": 12, "orta": 25}}
EN_KUCUK_ALAN = 8  # birim kare; daha küçük adalar çizilmez


def kirp(halka, p):
    """Halkayı pano dikdörtgenine kırpar (Sutherland–Hodgman)."""
    for eksen, sinir, yon in ((0, p["bati"], 1), (0, p["dogu"], -1), (1, p["guney"], 1), (1, p["kuzey"], -1)):
        icte = lambda n: (n[eksen] - sinir) * yon >= 0
        yeni = []
        for a, b in zip(halka, halka[1:] + halka[:1]):
            if icte(a):
                yeni.append(a)
            if icte(a) != icte(b):
                t = (sinir - a[eksen]) / (b[eksen] - a[eksen])
                yeni.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        halka = yeni
        if not halka:
            break
    return halka


def sadelestir(n, tolerans=0.9):
    """Douglas–Peucker: tolerans kadar sapmayan noktaları atar."""
    if len(n) < 3:
        return n
    (ax, ay), (bx, by) = n[0], n[-1]
    boy = math.hypot(bx - ax, by - ay)
    uzak = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / boy if boy else math.hypot(x - ax, y - ay) for x, y in n]
    i = max(range(len(n)), key=uzak.__getitem__)
    return [n[0], n[-1]] if uzak[i] <= tolerans else sadelestir(n[:i + 1], tolerans)[:-1] + sadelestir(n[i:], tolerans)


def yol(geometri, p):
    """Ülke geometrisini tam sayılı, göreli SVG yoluna çevirir."""
    cokgenler = geometri["coordinates"] if geometri["type"] == "MultiPolygon" else [geometri["coordinates"]]
    olcek, s = p["birim"] * math.cos(math.radians(p["orta"])), []
    for halka in (c[0] for c in cokgenler):
        h = kirp([tuple(n[:2]) for n in halka[:-1]], p)
        if len(h) < 3:
            continue
        h = [((x - p["bati"]) * olcek, (p["kuzey"] - y) * p["birim"]) for x, y in h]
        h = [(round(x), round(y)) for x, y in sadelestir(h + h[:1])][:-1]
        alan = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, h[1:] + h[:1]))) / 2
        if len(h) >= 3 and alan >= EN_KUCUK_ALAN:
            s.append(f"M{h[0][0]} {h[0][1]}l" + " ".join(f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(h, h[1:])) + "z")
    return "".join(s).replace(" -", "-")


def main():
    with open(KOK / "Veri" / "dim_ulke.csv", encoding="utf-8-sig") as f:
        ulkeler = {u["iso3"]: u["ulke_kodu"] for u in csv.DictReader(f)}
    ozellikler = json.loads((HARITA / "ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))["features"]
    cikti = {}
    for ad, p in PANOLAR.items():
        yollar = {o["properties"]["ADM0_A3"]: yol(o["geometry"], p) for o in ozellikler}
        cikti[ad] = p | {"boylamOlcegi": round(math.cos(math.radians(p["orta"])), 5),
                         "komsular": "".join(y for k, y in yollar.items() if k not in ulkeler),
                         "ulkeler": {ulkeler[k]: y for k, y in yollar.items() if k in ulkeler and y}}
    (HARITA / "harita.json").write_text(json.dumps(cikti, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    eksik = set(ulkeler.values()) - {k for p in cikti.values() for k in p["ulkeler"]}
    print("TAMAM", {ad: (len(p["komsular"]), {k: len(y) for k, y in p["ulkeler"].items()}) for ad, p in cikti.items()}, "eksik:", eksik or "yok")


if __name__ == "__main__":
    main()
