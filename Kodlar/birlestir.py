"""ALTAVERA PULSE - Üretilen dosyaları Power BI'da elle yapılan değişiklikleri koruyarak birleştirir.

Üç sürüm karşılaştırılır:
  taban : betiğin son ürettiği sürüm (Kodlar\\.taban)
  disk  : Rapor\\ altındaki güncel sürüm (Power BI'da değişmiş olabilir)
  yeni  : betiğin şimdi ürettiği sürüm
Kural: disk tabandan farklıysa elle değiştirilmiştir ve korunur; değilse yeni sürüm yazılır.
Hazırlayan: Sadullah Berke Türkmen"""
import re
import subprocess
from pathlib import Path

COCUK = ("measure", "column", "partition", "hierarchy", "calculationGroup", "annotation", "extendedProperty")
# Power BI'ın kaydederken kendiliğinden eklediği satırlar; değişiklik sayılmaz
ONEMSIZ = re.compile(r"^\s*(lineageTag:|changedProperty|annotation (PBI_|SummarizationSetBy|UnderlyingDateTimeDataType))")


def powerbi_acik():
    c = subprocess.run(["tasklist", "/FI", "IMAGENAME eq PBIDesktop.exe", "/NH"], capture_output=True, text=True,
                       errors="replace").stdout
    return "PBIDesktop.exe" in c


def _parcala(satirlar, girinti, basla):
    """Satırları verilen girintide başlayan bloklara ayırır; /// açıklamaları izleyen bloğa ekler."""
    on, bloklar, bekleyen = [], [], []
    for s in satirlar:
        govde = s[len(girinti):] if s.startswith(girinti) else None
        ust = govde is not None and govde[:1] not in ("", "\t", " ")
        if ust and govde.startswith("///"):
            bekleyen.append(s)
        elif ust and basla(govde):
            bloklar.append((re.split(r"\s*=|:", govde, maxsplit=1)[0].strip() if not govde.startswith("ref ")
                            else govde.strip(), bekleyen + [s]))
            bekleyen = []
        else:
            (bloklar[-1][1] if bloklar else on).extend(bekleyen + [s])
            bekleyen = []
    return on, bloklar


def tmdl_bloklari(metin):
    """TMDL metnini {anahtar: blok metni} sözlüğüne çevirir. Tablolar ölçü ve sütun düzeyinde ayrılır."""
    b = {}
    _, ustler = _parcala(metin.replace("\r\n", "\n").split("\n"), "", lambda g: True)
    for ad, sat in ustler:
        if ad.startswith("table "):
            i = next(k for k, s in enumerate(sat) if s.startswith("table "))
            on, cocuk = _parcala(sat[i + 1:], "\t", lambda g: g.split(" ")[0] in COCUK)
            b[(ad, "")] = "\n".join(sat[:i + 1] + on).rstrip()
            for c, cs in cocuk:
                b[(ad, c)] = "\n".join(cs).rstrip()
        else:
            b[(ad, "")] = "\n".join(sat).rstrip()
    return b


def _oz(blok):
    return [s.rstrip() for s in (blok or "").split("\n") if s.strip() and not ONEMSIZ.match(s)]


def tmdl_birlestir(taban, disk, yeni):
    """Üç TMDL metnini birleştirir. (metin, korunan değişiklikler) döndürür."""
    t, d, y = tmdl_bloklari(taban), tmdl_bloklari(disk), tmdl_bloklari(yeni)
    sonuc, korunan = {}, []
    for k in [*y, *(k for k in d if k not in y)]:
        ad = " / ".join(x for x in k if x)
        if k not in d:
            if k in t:
                korunan.append(f"silinmiş, geri eklenmedi: {ad}")
            else:
                sonuc[k] = y[k]
        elif k not in t and k not in y:
            sonuc[k] = d[k]
            korunan.append(f"elle eklenmiş: {ad}")
        elif k in t and _oz(d[k]) == _oz(t[k]):
            if k in y:
                sonuc[k] = d[k] if _oz(y[k]) == _oz(t[k]) else y[k]
        else:
            sonuc[k] = d[k]
            if _oz(d[k]) != _oz(y.get(k)):
                korunan.append(f"elle değiştirilmiş: {ad}")
    parca = []
    for k, v in sonuc.items():
        parca += [v, ""]
    return "\n".join(parca), korunan


def _adli(liste):
    """[{"name": …}, …] listesini {ad: öğe} sözlüğüne çevirir; liste böyle değilse None döndürür."""
    if not isinstance(liste, list) or not liste or not all(isinstance(x, dict) and "name" in x for x in liste):
        return None
    s = {x["name"]: x for x in liste}
    return s if len(s) == len(liste) else None


def json_birlestir(taban, disk, yeni, yol="", korunan=None):
    """JSON nesnelerini özellik düzeyinde birleştirir; elle değişen özellikler korunur."""
    korunan = [] if korunan is None else korunan
    if isinstance(disk, dict) and isinstance(yeni, dict):
        t = taban if isinstance(taban, dict) else {}
        s = {}
        for k in [*yeni, *(k for k in disk if k not in yeni)]:
            if k == "$schema" and k in disk:
                s[k] = disk[k]
            elif k in yeni and k in disk:
                s[k] = json_birlestir(t.get(k), disk[k], yeni[k], f"{yol}/{k}", korunan)[0]
            elif k in yeni:
                if k in t:
                    korunan.append(f"{yol}/{k} (silinmiş)")
                else:
                    s[k] = yeni[k]
            elif k not in t or disk[k] != t[k]:
                s[k] = disk[k]
                korunan.append(f"{yol}/{k}")
        return s, korunan
    if disk == taban or disk == yeni:
        return yeni, korunan
    adli = [_adli(x) for x in (disk, yeni)]
    if all(adli):  # adlı listeler (kaynak paketleri, süzgeçler) öğe öğe birleşir
        return [*json_birlestir(_adli(taban), adli[0], adli[1], yol, korunan)[0].values()], korunan
    korunan.append(yol)
    return disk, korunan


def yaz(yol, metin):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding="utf-8", newline="\n")
