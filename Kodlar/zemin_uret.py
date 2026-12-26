"""ALTAVERA PULSE - Sayfa zeminlerini (1920x1080 SVG) üretir.

Kullanım: .venv\\Scripts\\python.exe Kodlar\\zemin_uret.py   (ardından rapor_uret.py)
Konumlar Tasarim\\yerlesim.json, renkler Tasarim\\AltaveraPulse_Tema.json dosyasından okunur.
Hazırlayan: Sadullah Berke Türkmen"""
import json
import sys
from html import escape
from pathlib import Path

from birlestir import yaz

sys.stdout.reconfigure(encoding="utf-8")
TASARIM = Path(__file__).resolve().parent.parent / "Tasarim"

# 24x24 birimlik çizgi simgeler
SIMGE = {
    "kutular": '<rect x="3" y="3" width="7.5" height="9" rx="1.5"/><rect x="13.5" y="3" width="7.5" height="5.5" rx="1.5"/>'
               '<rect x="13.5" y="11.5" width="7.5" height="9.5" rx="1.5"/><rect x="3" y="15" width="7.5" height="6" rx="1.5"/>',
    "trend": '<path d="M3 3v18h18"/><path d="M7 15.5l4-5 3.5 3L20 7"/>',
    "kure": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
    "disli": '<circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>'
             + "".join(f'<path d="M12 6V3" transform="rotate({a} 12 12)"/>' for a in range(0, 360, 45)),
    "ucgen": '<path d="M12 3.5L21.5 20h-19z"/><path d="M12 10v4.5M12 17.2v.1"/>',
    "nabiz": '<path d="M1.5 12H6l3-8 5 16 3-8h5.5"/>',
}


def oku(ad):
    return json.loads((TASARIM / ad).read_text(encoding="utf-8-sig"))


def ray_simge_ustu(ad):
    """Raydaki simgenin öğe içindeki üst boşluğu. Raya sığmayan sayfa adı iki satıra bölünür; simge yukarı kayar."""
    return 10 if len(ad) > 13 else 18


def zemin(yerlesim, tema, sayfa_id):
    """Bir sayfanın zemini: koyu zemin, gezinti rayı, başlık alanı ve kart yüzeyleri. Raydaki adları gezinti düğmeleri yazar (rapor_uret.py)."""
    sayfa, ray, baslik = yerlesim["sayfalar"][sayfa_id], yerlesim["gezinti"], yerlesim["baslik"]
    w, h = yerlesim["tuval"]["genislik"], yerlesim["tuval"]["yukseklik"]
    zemin_rengi = tema["visualStyles"]["page"]["*"]["background"][0]["color"]["solid"]["color"]
    kart, secili, kenar = tema["background"], tema["backgroundNeutral"], tema["shapeStroke"]
    metin, soluk, vurgu = tema["foreground"], tema["foregroundNeutralTertiary"], tema["accent"]

    def simge(ad, x, y, boy, renk):
        return (f'<g transform="translate({x} {y}) scale({boy / 24:g})" fill="none" stroke="{renk}" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round">{SIMGE[ad]}</g>')

    def cerceve(o, kose, renk, cizgi=None):
        # Yarım piksel kaydırma 1 px kenarlığı net gösterir
        d = 0.5 if cizgi else 0
        return (f'<rect x="{o["x"] + d}" y="{o["y"] + d}" width="{o["genislik"] - 2 * d:g}" height="{o["yukseklik"] - 2 * d:g}" rx="{kose}" '
                f'fill="{renk}"' + (f' stroke="{cizgi}"' if cizgi else "") + "/>")

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Segoe UI, sans-serif">',
         f'<title>{escape(sayfa["ad"])} zemini</title>', f'<rect width="{w}" height="{h}" fill="{zemin_rengi}"/>',
         f'<rect width="{ray["genislik"]}" height="{h}" fill="{kart}"/>',
         f'<path d="M{ray["genislik"] - .5} 0V{h}M{baslik["x"]} {baslik["yukseklik"] - .5}H{w}" stroke="{kenar}"/>']
    lg = ray["logo"]
    p.append(simge("nabiz", lg["x"] + 6, lg["y"] + 6, lg["genislik"] - 12, metin))
    for o in ray["ogeler"]:
        ad, etkin = yerlesim["sayfalar"][o["sayfa"]]["ad"], o["sayfa"] == sayfa_id
        if etkin:
            p.append(cerceve({"x": o["x"] + 8, "y": o["y"], "genislik": o["genislik"] - 16, "yukseklik": o["yukseklik"]}, 8, secili))
            p.append(f'<rect x="{o["x"]}" y="{o["y"] + 16}" width="3" height="{o["yukseklik"] - 32}" rx="1.5" fill="{vurgu}"/>')
        p.append(simge(o["simge"], o["x"] + o["genislik"] / 2 - 13, o["y"] + ray_simge_ustu(ad), 26, metin if etkin else soluk))
    p += [cerceve(k, yerlesim["izgara"]["kartKose"], kart, kenar) for k in sayfa["kartlar"]]
    return "\n".join([*p, "</svg>"]) + "\n"


def main():
    yerlesim, tema = oku("yerlesim.json"), oku("AltaveraPulse_Tema.json")
    for k, s in yerlesim["sayfalar"].items():
        yaz(TASARIM / s["zemin"], zemin(yerlesim, tema, k))
    print(f"TAMAM {len(yerlesim['sayfalar'])} zemin")


if __name__ == "__main__":
    main()
