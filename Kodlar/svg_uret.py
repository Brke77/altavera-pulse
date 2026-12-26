"""ALTAVERA PULSE - SVG bileşenlerini DAX ölçüsü olarak kurar.

model_uret.py ve rapor_uret.py tarafından içe aktarılır. Tek başına çalıştırılınca bileşen listesini yazar:
.venv\\Scripts\\python.exe Kodlar\\svg_uret.py
Renkler Tasarim\\AltaveraPulse_Tema.json, kart boyutları Tasarim\\yerlesim.json, harita Tasarim\\harita\\harita.json dosyasından gelir.
Hazırlayan: Sadullah Berke Türkmen

Çizim metinlerinde « » arasına DAX ifadesi yazılır; gerisi olduğu gibi SVG'dir."""
import json
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
TASARIM = KOK / "Tasarim"
SVG_KLASOR = "SVG"
_oku = lambda yol: json.loads((TASARIM / yol).read_text(encoding="utf-8-sig"))
TEMA, YERLESIM, HARITA = _oku("AltaveraPulse_Tema.json"), _oku("yerlesim.json"), _oku("harita/harita.json")
KARTLAR = {k["id"]: k for s in YERLESIM["sayfalar"].values() for k in s["kartlar"]} | YERLESIM["ipuclari"]

# ================================================================ Ortak yapı
RENK = {"metin": TEMA["foreground"], "ikincil": TEMA["foregroundNeutralSecondary"], "soluk": TEMA["foregroundNeutralTertiary"],
        "yuzey": TEMA["background"], "iz": TEMA["backgroundNeutral"], "kenar": TEMA["shapeStroke"], "iyi": TEMA["good"],
        "uyari": TEMA["neutral"], "kritik": TEMA["bad"], "bilgi": TEMA["hyperlink"],
        "gercek": TEMA["dataColors"][0], "butce": TEMA["dataColors"][1], "onceki": TEMA["dataColors"][2]}

# Durum eşikleri: (Hedefte koşulu, İzle koşulu); ikisi de sağlanmazsa Kritik. Gerekçe: Belgeler\Tasarim_Sistemi.md, bölüm 6.
ESIK = {"butce": (">= 1", ">= 0.95"), "kullanilabilirlik": (">= 0", ">= -0.5"), "gider": ("<= 1", "<= 1.1"), "risk": ("< 25", "< 40")}
KRITIK_RISK = 40
VERI_YOK = "Bu seçimde veri yok"
OYNAT = 'VAR Oynat = SELECTEDVALUE ( \'Hareket\'[Hareket] ) = "Açık"'


def dax(cizim):
    """« » içindeki DAX ifadelerini çizim metniyle birleştiren DAX ifadesi üretir."""
    s = []
    for i, p in enumerate(re.split("[«»]", cizim)):
        if p:
            s.append(p if i % 2 else '"' + p.replace('"', '""') + '"')
    return "\n        & ".join(s) or '""'


# ---------------------------------------------------------------- Sayı biçimleri (ekranda tr-TR, koordinatta en-US)
def bicim(x, b):
    return f'FORMAT ( {x}, "{b}", "tr-TR" )'


def mn(x, isaretli=False):
    return f'FORMAT ( {x} / 1000000, "{"+#,0.0;-#,0.0;0.0" if isaretli else "#,0.0"}", "tr-TR" ) & " Mn €"'


def oran(x, b="0.0%"):
    return bicim(x, b)


def degisim_metni(x):
    return bicim(x, "+0.0%;-0.0%;0.0%")


def bos_ise(x, metin):
    """Değer boşsa — yazar."""
    return f'IF ( ISBLANK ( {x} ), "—", {metin} )'


def koor(x):
    return f'FORMAT ( {x}, "0.0", "en-US" )'


def guvenli(x):
    """Veriden gelen adı SVG metnine güvenle koyar."""
    return f'SUBSTITUTE ( SUBSTITUTE ( {x}, "&", "&amp;" ), "<", "&lt;" )'


# ---------------------------------------------------------------- Çizim parçaları
def yazi(x, y, icerik, boy=14.67, renk="metin", hiza="", kalin=False):
    """hiza: "" sol, "orta" veya "sag"."""
    return (f"<text x='{x}' y='{y}' font-size='{boy}'" + (" font-weight='600'" if kalin else "")
            + {"": "", "orta": " text-anchor='middle'", "sag": " text-anchor='end'"}[hiza] + f" fill='{RENK.get(renk, renk)}'>{icerik}</text>")


def kutu(x, y, w, h, renk, kose=0, ic=""):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}'" + (f" rx='{kose}'" if kose else "") + f" fill='{RENK.get(renk, renk)}'" + (f">{ic}</rect>" if ic else "/>")


def cizgi(x1, y1, x2, y2, renk="kenar", ek=""):
    return f"<path d='M{x1} {y1}L{x2} {y2}' stroke='{RENK.get(renk, renk)}'{ek}/>"


def canli(nitelik, bas, son, gecikme=0.0, sure=0.9):
    """Bir kez oynayan SMIL animasyonu; yalnızca Hareket = Açık iken üretilir.

    Öğenin kendi niteliği son değerdedir; animasyon oynamazsa (ör. PDF) çizim yine doğrudur."""
    t = round(gecikme + sure, 2)
    d = dax(f"<animate attributeName='{nitelik}' values='{bas};{bas};{son}' keyTimes='0;{round(gecikme / t, 3)};1' dur='{t}s'"
            f" calcMode='spline' keySplines='0 0 1 1;.2 .7 .2 1' fill='freeze'/>")
    return f"«IF ( Oynat, {d} )»"


def durum(x, kural):
    """Durum metni ve rengi için iki DAX ifadesi."""
    a, b = ESIK[kural]
    sec = lambda bos, h, i, k: f"SWITCH ( TRUE (), ISBLANK ( {x} ), {bos}, {x} {a}, \"{h}\", {x} {b}, \"{i}\", \"{k}\" )"
    return sec('""', "● Hedefte", "◆ İzle", "▼ Kritik"), sec(f'"{RENK["soluk"]}"', RENK["iyi"], RENK["uyari"], RENK["kritik"])


def durum_yazisi(x, y, metin, renk, boy=14.67, hiza=""):
    """Simge durum renginde, metin beyaz."""
    return yazi(x, y, f"<tspan fill='«{renk}»'>«LEFT ( {metin}, 1 )»</tspan>«MID ( {metin}, 2, 20 )»", boy, "metin", hiza, True)


def sira_no(tablo, sutun, yon="ASC"):
    return f"RANKX ( {tablo}, {sutun}, {sutun}, {yon}, DENSE )"


def satirlar(tablo, cizim, sirala=None):
    """Tablonun her satırı için çizimi yineler."""
    return f"CONCATENATEX (\n        {tablo},\n        {dax(cizim)},\n        \"\"" + (f",\n        {sirala}" if sirala else "") + "\n    )"


def trend(olcu, x1, x2, y1, y2, son_metin, ad="", etiket_y=216):
    """Aylık küçük çizgi: en yüksek ay y1'de, en düşük ay y2'de. (değişkenler, çizim) döndürür."""
    v = f"""// Trend: x {x1}-{x2}, y {y1} (en yüksek ay) - {y2} (en düşük ay)
VAR Aylar = FILTER ( ADDCOLUMNS ( VALUES ( 'Tarih'[Ay Başlangıcı] ), "@Ay", {olcu} ), NOT ISBLANK ( [@Ay] ) )
VAR IlkAy = MINX ( Aylar, 'Tarih'[Ay Başlangıcı] )
VAR SonAy = MAXX ( Aylar, 'Tarih'[Ay Başlangıcı] )
VAR EnAz = MINX ( Aylar, [@Ay] )
VAR EnCok = MAXX ( Aylar, [@Ay] )
VAR SonDeger = MAXX ( FILTER ( Aylar, 'Tarih'[Ay Başlangıcı] = SonAy ), [@Ay] )
VAR AyBicimi = IF ( YEAR ( IlkAy ) = YEAR ( SonAy ), "MMM", "MMM yyyy" )
VAR Noktalar =
    CONCATENATEX (
        Aylar,
        {koor(f"{x1} + {x2 - x1} * DIVIDE ( DATEDIFF ( IlkAy, 'Tarih'[Ay Başlangıcı], MONTH ), DATEDIFF ( IlkAy, SonAy, MONTH ), 1 )")}
            & "," & {koor(f"{y2} - {y2 - y1} * DIVIDE ( [@Ay] - EnAz, EnCok - EnAz, 0.5 )")},
        " ",
        'Tarih'[Ay Başlangıcı], ASC
    )"""
    son_y = koor(f"{y2} - {y2 - y1} * DIVIDE ( SonDeger - EnAz, EnCok - EnAz, 0.5 )")
    c = (f"<polyline points='«Noktalar»' fill='none' stroke='{RENK['gercek']}' stroke-width='2' stroke-linejoin='round' stroke-linecap='round'/>"
         f"<circle cx='{x2}' cy='«{son_y}»' r='4' fill='{RENK['gercek']}' stroke='{RENK['yuzey']}' stroke-width='2'/>")
    if etiket_y:
        c += (yazi(x1, etiket_y, '«IF ( IlkAy < SonAy, FORMAT ( IlkAy, AyBicimi, "tr-TR" ) )»', 13.33, "soluk")
              + (yazi((x1 + x2) // 2, etiket_y, ad, 13.33, "soluk", "orta") if ad else "")
              + yazi(x2, etiket_y, f'«FORMAT ( SonAy, AyBicimi, "tr-TR" )»: «{son_metin}»', 13.33, "soluk", "sag"))
    return v, c


def cerceve(w, h, degiskenler, cizim, dolu=None, bos="", hucre=False):
    """Çizimi SVG'ye ve veri adresine çevirir. dolu: verinin bulunduğunu söyleyen koşul; sağlanmazsa bos çizilir.

    hucre: tablo hücresi; veri yoksa ölçü boş döner, böylece tabloya boş satır eklenmez."""
    v = "\n".join(degiskenler)
    govde = dax(cizim)
    if dolu and not hucre:
        govde = f"IF ( {dolu}, {govde}, {dax(bos)} )"
    adres = '"data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( Cizim, "%", "%25" ), "#", "%23" )'
    return f"""{v}
VAR Cizim =
    "<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' font-family='Segoe UI'>"
        & {govde}
        & "</svg>"
RETURN
    // Adres içinde % ve # karakterleri kodlanır
    {f"IF ( {dolu}, {adres} )" if hucre else adres}"""


def baslik_satiri(w, ad, sag="«[Seçili Dönem Metni]»"):
    return yazi(16, 32, ad, 16, "ikincil", kalin=True) + (yazi(w - 16, 32, sag, 13.33, "soluk", "sag") if sag else "")


def bos_durum(w, h, ad):
    """Veri olmadığında büyük bileşenlerin ortak görünümü."""
    return baslik_satiri(w, ad, "") + yazi(w // 2, h // 2 + 5, VERI_YOK, 14.67, "soluk", "orta")


def boyut(kart):
    return KARTLAR[kart]["genislik"], KARTLAR[kart]["yukseklik"]


# ================================================================ KPI kartları
def gelir_halkasi():
    """Komuta Merkezi gelir kartı. Statik örneği: Tasarim\\svg\\gelir_halkasi_ornek.svg"""
    w, h = boyut("gelirHalkasi")
    fark = lambda x, y: bos_ise(x, f'{mn(x, True)} & " (" & {degisim_metni(y)} & ")"')
    tv, tc = trend("[Gelir]", 16, 336, 160, 200, mn("SonDeger"), "Aylık gelir")
    yay = koor("MIN ( Oran, 1 ) * 100") + ' & " 100"'
    halka = (f"<g fill='none' stroke-width='14' transform='rotate(-90 448 96)'><circle cx='448' cy='96' r='62' stroke='{RENK['iz']}'/>"
             + "«IF ( NOT ISBLANK ( Deger ), " + dax(f"<circle cx='448' cy='96' r='62' stroke='«DurumRengi»' pathLength='100' stroke-dasharray='«{yay}»'>"
                                                    + canli("stroke-dasharray", "0 100", f"«{yay}»", 0, 1.2) + "</circle>") + " )»</g>")
    return cerceve(w, h, [
        "VAR Deger = [Gelir]", "VAR Hedef = [Bütçe Gelir]", "VAR Oran = [Bütçe Gerçekleşme %]",
        "VAR ButceFarki = IF ( NOT ISBLANK ( Deger ), [Bütçe Sapması (€)] )", "VAR YillikFark = [Yıllık Değişim (€)]",
        "VAR Durum = [Bütçe Durumu]", f"VAR DurumRengi = {durum('Oran', 'butce')[1]}", OYNAT, tv],
        baslik_satiri(352, "Gelir")
        + yazi(16, 86, f"«{bos_ise('Deger', mn('Deger'))}»", 53.33, kalin=True)
        + yazi(16, 118, "Bütçeye göre", renk="ikincil") + yazi(16, 140, "Önceki yıla göre", renk="ikincil")
        + yazi(336, 118, f"«{fark('ButceFarki', '[Bütçe Sapması %]')}»", hiza="sag")
        + yazi(336, 140, f"«{fark('YillikFark', '[Yıllık Değişim %]')}»", hiza="sag")
        + f"«IF ( NOT ISBLANK ( Deger ), {dax(tc)} )»" + halka
        + yazi(448, 101, f"«{bos_ise('Deger', oran('Oran'))}»", 26.67, hiza="orta", kalin=True)
        + yazi(448, 121, "bütçeye oran", 13.33, "soluk", "orta")
        + f"«IF ( NOT ISBLANK ( Deger ), {dax(durum_yazisi(448, 191, 'Durum', 'DurumRengi', 16, 'orta'))} )»"
        + yazi(448, 214, f"Bütçe «{bos_ise('Hedef', mn('Hedef'))}»", 13.33, "ikincil", "orta"))


def kpi(kart, ad, olcu, deger, satir, durumu=None, son=None):
    """KPI kartı: değer, durum, iki veya üç satır ve aylık trend.

    deger ve son: değer adını alıp DAX metni döndüren biçimler; satir: (etiket, DAX metni); durumu: (DAX değeri, eşik adı)."""
    w, h = boyut(kart)
    genis = w >= 400
    tv, tc = trend(olcu, 16, w - 16, 166, 196, (son or deger)("SonDeger"))
    v, c = [f"VAR Deger = {olcu}"], ""
    y = 102
    if durumu:
        t, r = durum("Olcut", durumu[1])
        v += [f"VAR Olcut = {durumu[0]}", f"VAR Durum = {t}", f"VAR DurumRengi = {r}"]
        c, y = durum_yazisi(16, y, "Durum", "DurumRengi"), y + 24
    for i, (etiket, metin) in enumerate(satir):
        c += yazi(16, y + 22 * i, etiket, 13.33, "ikincil") + yazi(w - 16, y + 22 * i, f"«{metin}»", 14.67, hiza="sag")
    ust = baslik_satiri(w, ad, "«[Seçili Dönem Metni]»" if genis else "")
    return cerceve(w, h, [*v, tv], ust + yazi(16, 76, f"«{deger('Deger')}»", 34.67, kalin=True) + c + tc,
                   "NOT ISBLANK ( Deger )", ust + yazi(16, 76, "—", 34.67, kalin=True) + yazi(16, 102, VERI_YOK, 13.33, "soluk"))


def kpi_gelir(kart):
    return kpi(kart, "Gelir", "[Gelir]", mn, [("Bütçeye göre", bos_ise("[Bütçe Sapması %]", degisim_metni("[Bütçe Sapması %]"))),
                                              ("Önceki yıla göre", bos_ise("[Yıllık Değişim %]", degisim_metni("[Yıllık Değişim %]")))],
               ("[Bütçe Gerçekleşme %]", "butce"))


def kpi_uretim(kart):
    return kpi(kart, "Net Üretim (GWh)", "[Net Üretim (GWh)]", lambda x: bicim(x, "#,0.0"),
               [("Bütçeye göre", bos_ise("Olcut", degisim_metni("Olcut - 1"))),
                ("Önceki yıla göre", bos_ise("[Net Üretim Yıllık Değişim %]", degisim_metni("[Net Üretim Yıllık Değişim %]")))],
               ("[Üretim Gerçekleşme %]", "butce"))


def kpi_favok(kart):
    return kpi(kart, "FAVÖK", "[FAVÖK]", mn, [("Bütçeye göre", bos_ise("Olcut", degisim_metni("Olcut - 1"))),
                                              ("Önceki yıla göre", bos_ise("[FAVÖK Yıllık Değişim %]", degisim_metni("[FAVÖK Yıllık Değişim %]")))],
               ("[FAVÖK Gerçekleşme %]", "butce"))


def kpi_kullanilabilirlik(kart):
    return kpi(kart, "Kullanılabilirlik %", "[Kullanılabilirlik %]", lambda x: oran(x, "0.00%"),
               [("Hedef", bos_ise("[Kullanılabilirlik Hedefi %]", oran("[Kullanılabilirlik Hedefi %]", "0.00%"))),
                ("Hedefe göre", bos_ise("Olcut", bicim("Olcut", "+0.00;-0.00;0.00") + ' & " puan"'))],
               ("[Kullanılabilirlik Farkı (puan)]", "kullanilabilirlik"))


def kpi_fiyat(kart):
    b = "[Bütçe Fiyat (€/MWh)]"
    return kpi(kart, "Gerçekleşen Fiyat (€/MWh)", "[Gerçekleşen Fiyat (€/MWh)]", lambda x: bicim(x, "#,0.00"),
               [("Bütçe", bos_ise(b, bicim(b, "#,0.00"))), ("Bütçeye göre", bos_ise(b, degisim_metni(f"DIVIDE ( Deger, {b} ) - 1"))),
                ("Fiyat yakalama", bos_ise("[Fiyat Yakalama %]", oran("[Fiyat Yakalama %]")))])


def kpi_ariza(kart):
    return kpi(kart, "Plansız Arıza Adedi", "[Plansız Arıza Adedi]", lambda x: bicim(x, "#,0"),
               [("Açık arıza", bicim("[Açık Arıza Adedi] + 0", "#,0")), ("Gelir kaybı", mn("[Arıza Gelir Kaybı (€)]")),
                ("Onarım maliyeti", mn("[Onarım Maliyeti (€)]"))])


def kpi_onarim(kart):
    saat = lambda x: bicim(x, "#,0.0") + ' & " saat"'
    hedef = "[MTTR Hedefi (saat)]"
    return kpi(kart, "Ortalama Onarım Süresi (MTTR)", "[Ortalama Onarım Süresi (MTTR)]", saat,
               [("Hedef", bos_ise(hedef, saat(hedef))), ("Hedefe göre", bos_ise("Olcut", degisim_metni("Olcut - 1")))],
               (f"DIVIDE ( Deger, {hedef} )", "gider"))


def kpi_opex(kart):
    avro = lambda x: bicim(x, "#,0") + ' & " €"'
    return kpi(kart, "OPEX / MW", "[OPEX / MW]", avro,
               [("Bütçe", bos_ise("[Bütçe OPEX / MW]", avro("[Bütçe OPEX / MW]"))),
                ("Bütçeye göre", bos_ise("[OPEX Sapması %]", degisim_metni("[OPEX Sapması %]")))],
               ("DIVIDE ( Deger, [Bütçe OPEX / MW] )", "gider"))


# ================================================================ Komuta Merkezi
KOPRU = [("Kaynak", "[Kaynak Etkisi (€)]"), ("Kullanılabilirlik", "[Kullanılabilirlik Etkisi (€)]"), ("Kısıt", "[Kısıt Etkisi (€)]"),
         ("Performans", "[Performans Etkisi (€)]"), ("Fiyat", "[Fiyat Etkisi (€)]")]


def gelir_koprusu():
    """Bütçeden gerçekleşene yatay köprü. Uçlar işaret, etkiler çubuk: eksen sıfırdan başlamadığı için uçlar çubukla çizilmez."""
    w, h = boyut("gelirKoprusu")
    x0, en, y0, adim = 152, 266, 68, 34
    v = ["VAR Deger = [Gelir]", "VAR K0 = [Bütçe Gelir]"]
    for i, (_, o) in enumerate(KOPRU, 1):
        v += [f"VAR E{i} = {o}", f"VAR K{i} = K{i - 1} + E{i}"]
    k = "{ " + ", ".join(f"K{i}" for i in range(len(KOPRU) + 1)) + ", Deger }"
    v += [f"VAR EnAz = MINX ( {k}, [Value] )", f"VAR EnCok = MAXX ( {k}, [Value] )", OYNAT]
    yer = lambda a: f"( {x0} + {en} * DIVIDE ( {a} - EnAz, EnCok - EnAz, 0.5 ) )"
    c = baslik_satiri(w, "Gelir köprüsü")
    uclar = [("Bütçe", "K0", 0, "butce"), ("Gerçekleşen", "Deger", len(KOPRU) + 1, "gercek")]
    for ad, d, i, r in uclar:
        y = y0 + adim * i
        c += (yazi(16, y + 5, ad, renk="metin", kalin=True) + kutu(f"«{koor(yer(d) + ' - 2')}»", y - 11, 4, 22, r, 2)
              + yazi(w - 16, y + 5, f"«{mn(d)}»", hiza="sag", kalin=True))
    for i, (ad, _) in enumerate(KOPRU, 1):
        y = y0 + adim * i
        a, b = yer(f"K{i - 1}"), yer(f"K{i}")
        sol, gen = koor(f"MIN ( {a}, {b} )"), koor(f"ABS ( {b} - {a} )")
        ic = canli("width", "0", f"«{gen}»", 0.15 * i, 0.5) + canli("x", f"«{koor(a)}»", f"«{sol}»", 0.15 * i, 0.5)
        c += (cizgi(f"«{koor(a)}»", y - adim + 11, f"«{koor(a)}»", y + 8, "onceki") + yazi(16, y + 5, ad, renk="ikincil")
              + kutu(f"«{sol}»", y - 8, f"«{gen}»", 16, f"«IF ( E{i} < 0, \"{RENK['kritik']}\", \"{RENK['iyi']}\" )»", 2, ic)
              + yazi(w - 16, y + 5, f"«{mn(f'E{i}', True)}»", hiza="sag"))
    c += cizgi(f"«{koor(yer('Deger'))}»", y0 + adim * len(KOPRU) + 8, f"«{koor(yer('Deger'))}»", y0 + adim * (len(KOPRU) + 1) - 11, "onceki")
    c += yazi(16, h - 16, "Eksen sıfırdan başlamaz; çubuk uzunluğu etkinin büyüklüğüdür.", 13.33, "soluk")
    return cerceve(w, h, v, c, "NOT ISBLANK ( Deger ) && NOT ISBLANK ( K0 )", bos_durum(w, h, "Gelir köprüsü"))


def teknoloji_halkalari():
    w, h = boyut("teknolojiHalkalari")
    yay = koor("MIN ( [@Oran], 1 ) * 100") + ' & " 100"'
    t, r = durum("[@Oran]", "butce")
    cy, yr = 118, 58
    satir = (f"<g transform='translate(«{koor(f'{w // 2} + ( {sira_no('Satirlar', chr(39) + 'Teknoloji' + chr(39) + '[Teknoloji Sırası]')} - ( Adet + 1 ) / 2 ) * 176')}» 0)'>"
             f"<g fill='none' stroke-width='14' transform='rotate(-90 0 {cy})'><circle cy='{cy}' r='{yr}' stroke='{RENK['iz']}'/>"
             f"<circle cy='{cy}' r='{yr}' stroke='«'Teknoloji'[Teknoloji Rengi]»' pathLength='100' stroke-dasharray='«{yay}»'>"
             + canli("stroke-dasharray", "0 100", f"«{yay}»", 0, 1.2) + "</circle></g>"
             + yazi(0, cy + 9, f"«{oran('[@Oran]')}»", 26.67, hiza="orta", kalin=True)
             + yazi(0, 214, f"«{guvenli(chr(39) + 'Teknoloji' + chr(39) + '[Teknoloji]')}»", 14.67, "ikincil", "orta", True)
             + durum_yazisi(0, 240, "[@Durum]", "[@Renk]", 14.67, "orta")
             + yazi(0, 268, f"«{mn('[@Gelir]')}»", 14.67, hiza="orta") + yazi(0, 290, f"Bütçe «{mn('[@Butce]')}»", 13.33, "soluk", "orta") + "</g>")
    v = [f"""VAR Satirlar =
    FILTER (
        ADDCOLUMNS (
            SUMMARIZE ( 'Teknoloji', 'Teknoloji'[Teknoloji], 'Teknoloji'[Teknoloji Rengi], 'Teknoloji'[Teknoloji Sırası] ),
            "@Gelir", [Gelir], "@Butce", [Bütçe Gelir], "@Oran", [Bütçe Gerçekleşme %]
        ),
        NOT ISBLANK ( [@Gelir] )
    )""", "VAR Adet = COUNTROWS ( Satirlar )", OYNAT]
    satir = satir.replace("[@Durum]", t).replace("[@Renk]", r)
    ad = "Teknolojiye göre gerçekleşme"
    return cerceve(w, h, v, baslik_satiri(w, ad) + f"«{satirlar('Satirlar', satir)}»" + yazi(w // 2, h - 12, "Halka: gelirin bütçeye oranı", 13.33, "soluk", "orta"),
                   "Adet > 0", bos_durum(w, h, ad))


def pano(ad, x, y, boy, ulkeler=None):
    """Haritanın bir panosu. boy: panonun yüksekliği (px). Çizimi ve konum ifadelerini döndürür.

    ulkeler: verilmezse on ülke nötr renkte; verilirse (kod, yol) alıp ülke çizimini döndüren işlev."""
    p = HARITA[ad]
    k = boy / (p["kuzey"] - p["guney"])
    yol = "".join(ulkeler(kod, d) for kod, d in p["ulkeler"].items()) if ulkeler else f"<path d='{''.join(p['ulkeler'].values())}' fill='{RENK['kenar']}' stroke='{RENK['onceki']}'/>"
    c = (f"<g transform='translate({x} {y}) scale({round(k / p['birim'], 5)})' stroke-width='{round(p['birim'] / k, 2)}' stroke-linejoin='round'>"
         f"<linearGradient id='{ad}'>" + "".join(f"<stop offset='{o}' stop-color='{RENK['iz']}' stop-opacity='{s}'/>" for o, s in ((0, 0), (.08, .55), (.88, .55), (1, 0)))
         + f"</linearGradient><path d='{p['komsular']}' fill='url(#{ad})'/>{yol}</g>")
    px = lambda boylam: f"{x} + ( {boylam} - {p['bati']} ) * {round(k * p['boylamOlcegi'], 4)}".replace("- -", "+ ")
    py = lambda enlem: f"{y} + ( {p['kuzey']} - {enlem} ) * {round(k, 4)}"
    return c, px, py, round((p["dogu"] - p["bati"]) * k * p["boylamOlcegi"])


def portfoy_haritasi():
    w, h = boyut("portfoyHaritasi")
    boy = 232
    a, ax, ay, agen = pano("avrupa", 16, 48, boy)
    l, lx, ly, _ = pano("latin", 16 + agen + 40, 48, boy)
    en, by = "'Santral'[Enlem]", "'Santral'[Boylam]"
    x, y = f"IF ( {by} < -30, {lx(by)}, {ax(by)} )", f"IF ( {by} < -30, {ly(en)}, {ay(en)} )"
    r = koor("[@Cap]")
    nokta = (f"<g transform='translate(«{koor(x)}» «{koor(y)}»)'><circle r='«{r}»' fill='«RELATED ( 'Teknoloji'[Teknoloji Rengi] )»' stroke='{RENK['yuzey']}' stroke-width='1.5'/>"
             + f"«IF ( [@Risk] >= {KRITIK_RISK}, " + dax(f"<circle r='«{koor('[@Cap] + 3')}»' fill='none' stroke='{RENK['kritik']}' stroke-width='2'/>") + " )»</g>")
    v = ["""VAR Veriler = FILTER ( ADDCOLUMNS ( 'Santral', "@Gelir", [Gelir], "@Risk", [Risk Skoru] ), NOT ISBLANK ( [@Gelir] ) )""",
         "VAR EnCok = MAXX ( Veriler, [@Gelir] )",
         """VAR Noktalar = ADDCOLUMNS ( Veriler, "@Cap", 2.5 + 9.5 * SQRT ( MAX ( 0, DIVIDE ( [@Gelir], EnCok, 0 ) ) ) )""",
         f"VAR KritikAdet = COUNTROWS ( FILTER ( Veriler, [@Risk] >= {KRITIK_RISK} ) ) + 0"]
    gosterge = "'Teknoloji'[Teknoloji Sırası]"
    lejant = f"CONCATENATEX (\n        SUMMARIZE ( 'Teknoloji', 'Teknoloji'[Teknoloji], 'Teknoloji'[Teknoloji Rengi], {gosterge} ),\n        " + dax(
        f"<circle cx='«22 + 72 * ( {gosterge} - 1 )»' cy='{h - 21}' r='5' fill='«'Teknoloji'[Teknoloji Rengi]»'/>"
        + yazi(f"«32 + 72 * ( {gosterge} - 1 )»", h - 16, f"«{guvenli(chr(39) + 'Teknoloji' + chr(39) + '[Teknoloji]')}»", 13.33, "ikincil")) + "\n    )"
    c = (baslik_satiri(w, "Portföy haritası", "Daire büyüklüğü: gelir · «[Seçili Dönem Metni]»") + a + l + f"«{satirlar('Noktalar', nokta, '[@Gelir], DESC')}»" + f"«{lejant}»"
         + yazi(w - 16, h - 16, f"<tspan fill='{RENK['kritik']}'>◯</tspan> Kritik risk (≥ {KRITIK_RISK}): «KritikAdet» santral", 13.33, "ikincil", "sag"))
    return cerceve(w, h, v, c, "NOT ISEMPTY ( Veriler )", bos_durum(w, h, "Portföy haritası"))


def yonetici_icgoruleri():
    w, h = boyut("yoneticiIcgoruleri")
    en = w - 32
    v = ["VAR Deger = [Gelir]", "VAR Fark = [Bütçe Sapması (€)]",
         "VAR Etkiler =\n    UNION (\n        " + ",\n        ".join(f'ROW ( "@Ad", "{a}", "@Etki", {o} )' for a, o in KOPRU) + "\n    )",
         "VAR EnKotu = MINX ( Etkiler, [@Etki] )", "VAR EnKotuAd = MAXX ( FILTER ( Etkiler, [@Etki] = EnKotu ), [@Ad] )",
         """VAR Santraller = FILTER ( ADDCOLUMNS ( 'Santral', "@Fark", [Bütçe Sapması (€)], "@Oran", [Bütçe Gerçekleşme %] ), [@Fark] < 0 )""",
         "VAR IlkUc = TOPN ( 3, Santraller, [@Fark], ASC )", "VAR SantralEnCok = MINX ( IlkUc, [@Fark] )",
         """VAR Olaylar = FILTER ( ADDCOLUMNS ( 'Anomali', "@Etki", [Anomali Etkisi (€)] ), [@Etki] < 0 )""",
         "VAR OlayUc = TOPN ( 3, Olaylar, [@Etki], ASC )", "VAR OlayEnCok = MINX ( OlayUc, [@Etki] )"]

    def liste(tablo, sutun, ilk, ad, alt, sag, enbuyuk):
        y = lambda ek: f"«{ilk + ek} + 78 * ( {sira_no(tablo, sutun)} - 1 )»"
        return satirlar(tablo, yazi(16, y(0), f"«{guvenli(ad)}»", 14.67) + yazi(w - 16, y(0), f"«{mn(sutun, True)}»", 14.67, hiza="sag", kalin=True)
                        + yazi(16, y(21), alt, 13.33, "soluk") + yazi(w - 16, y(21), sag, 13.33, "soluk", "sag")
                        + kutu(16, y(31), en, 6, "iz", 3) + kutu(16, y(31), f"«{koor(f'{en} * DIVIDE ( {sutun}, {enbuyuk}, 0 )')}»", 6, "kritik", 3))

    gun = lambda s: f'FORMAT ( {s}, "d MMM yyyy", "tr-TR" )'
    bitis = "MAX ( 'Veri Bilgisi'[Gerçekleşen Bitiş] )"
    santral = liste("IlkUc", "[@Fark]", 164, "'Santral'[Santral]", "«RELATED ( 'Ülke'[Ülke] )» · «RELATED ( 'Teknoloji'[Teknoloji] )»",
                    f"bütçenin «{oran('[@Oran]')}» kadarı".replace("bütçenin ", "bütçeye oran ").replace(" kadarı", ""), "SantralEnCok")
    olay = liste("OlayUc", "[@Etki]", 446, "'Anomali'[Anomali]",
                 f"«{gun(chr(39) + 'Anomali' + chr(39) + '[Anomali Başlangıcı]')}» – «IF ( 'Anomali'[Anomali Bitişi] >= {bitis}, \"sürüyor\", {gun(chr(39) + 'Anomali' + chr(39) + '[Anomali Bitişi]')} )»",
                 "«'Anomali'[Anomali Türü]»", "OlayEnCok")
    bos = lambda y, m: yazi(16, y, m, 14.67, "soluk")
    ad = "Yönetici içgörüleri"
    c = (baslik_satiri(w, ad)
         + yazi(16, 70, f"Gelir bütçenin «{bicim('ABS ( Fark ) / 1000000', '#,0.0')}» Mn € «IF ( Fark < 0, \"altında\", \"üstünde\" )»", 16, kalin=True)
         + yazi(16, 95, f"«IF ( EnKotu < 0, \"En büyük kayıp nedeni: \" & LOWER ( EnKotuAd ) & \", \" & {mn('EnKotu', True)}, \"Bütün etkenler bütçede veya üstünde\" )»", 14.67, "ikincil")
         + cizgi(16, 114, w - 16, 114) + yazi(16, 138, "En çok kayıp yaratan santraller", 14.67, "ikincil", kalin=True)
         + f"«IF ( ISEMPTY ( IlkUc ), {dax(bos(166, 'Bütçenin altında santral yok'))}, {santral} )»"
         + cizgi(16, 396, w - 16, 396) + yazi(16, 420, "En büyük anomaliler", 14.67, "ikincil", kalin=True)
         + f"«IF ( ISEMPTY ( OlayUc ), {dax(bos(448, 'Bu dönemde gelir kaybı yaratan anomali yok'))}, {olay} )»")
    return cerceve(w, h, v, c, "NOT ISBLANK ( Deger )", bos_durum(w, h, ad))


# ================================================================ Performans
def sapma_tanisi():
    """Üretim sapmasının dört nedeni; hepsi bütçeye göre, olumlu yön sağda."""
    w, h = boyut("sapmaTanisi")
    pay = lambda g, b: f"( DIVIDE ( [{b}], [Bütçe Brüt Üretim (GWh)] ) - DIVIDE ( [{g}], [Potansiyel Üretim (GWh)] ) ) * 100"
    neden = [("Kaynak (rüzgâr, güneş, su)", "[Kaynak Sapması %] * 100", "%"), ("Kullanılabilirlik", "[Kullanılabilirlik Farkı (puan)]", " puan"),
             ("Şebeke kısıtı", "( [Bütçe Kısıt Kaybı %] - [Kısıt Kaybı %] ) * 100", " puan"),
             ("Performans kaybı", pay("Performans Kaybı (GWh)", "Bütçe Performans Kaybı (GWh)"), " puan")]
    t, r = durum("Oran", "butce")
    v = ["VAR Oran = [Üretim Gerçekleşme %]", f"VAR Durum = {t}", f"VAR DurumRengi = {r}"]
    v += [f"VAR N{i} = {d}" for i, (_, d, _) in enumerate(neden, 1)]
    v += ["VAR EnCok = MAX ( 1, MAXX ( { N1, N2, N3, N4 }, ABS ( [Value] ) ) )", "VAR EnKotu = MINX ( { N1, N2, N3, N4 }, [Value] )",
          "VAR EnKotuAd = SWITCH ( EnKotu, " + ", ".join(f'N{i}, "{n[0].split(" (")[0].lower()}"' for i, n in enumerate(neden, 1)) + " )"]
    orta, yari = 512, 84
    c = (baslik_satiri(w, "Sapma tanısı") + yazi(16, 96, f"«{oran('Oran')}»", 34.67, kalin=True) + yazi(16, 120, "üretimin bütçeye oranı", 13.33, "soluk")
         + durum_yazisi(16, 150, "Durum", "DurumRengi") + yazi(16, 178, f"Gerçekleşen «{bicim('[Net Üretim (GWh)]', '#,0.0')}» GWh", 13.33, "ikincil")
         + yazi(16, 198, f"Bütçe (P50) «{bicim('[P50 Bütçe Üretim (GWh)]', '#,0.0')}» GWh", 13.33, "ikincil")
         + cizgi(216, 60, 216, 206))
    for i, (ad, _, birim) in enumerate(neden, 1):
        y = 38 + 38 * i
        g = f"{yari} * DIVIDE ( ABS ( N{i} ), EnCok, 0 )"
        c += (yazi(236, y + 5, ad, renk="ikincil")
              + kutu(f"«{koor(f'IF ( N{i} < 0, {orta} - {g}, {orta} )')}»", y - 7, f"«{koor(g)}»", 14, f"«IF ( N{i} < 0, \"{RENK['kritik']}\", \"{RENK['iyi']}\" )»", 2)
              + yazi(w - 16, y + 5, f"«{bicim(f'N{i}', '+0.0;-0.0;0.0' if birim == '%' else '+0.00;-0.00;0.00')}»{birim}", hiza="sag"))
    c += cizgi(orta, 60, orta, 206, "onceki")
    c += yazi(16, h - 22, "«IF ( EnKotu < 0, \"Başlıca neden: \" & EnKotuAd, \"Bütün etkenler bütçede veya üstünde\" )»", 14.67, kalin=True)
    c += yazi(w - 16, h - 22, "Sola: bütçeden kötü · Sağa: bütçeden iyi", 13.33, "soluk", "sag")
    return cerceve(w, h, v, c, "NOT ISBLANK ( Oran )", bos_durum(w, h, "Sapma tanısı"))


def karistir(a, b, pay):
    """İki rengi karıştırır; pay: a'nın oranı."""
    k = lambda r: [int(r[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * pay + y * (1 - pay)):02X}" for x, y in zip(k(a), k(b)))


def gunluk_takvim():
    """Seçimin son gerçekleşen yılı; her hücre bir gün, renk günlük üretimin bütçeye oranı."""
    w, h = boyut("gunlukIsiHaritasi")
    orta = "#3A4766"
    dilim = [("85% altı", "[@Oran] < 0.85", RENK["kritik"]), ("85–95%", "[@Oran] >= 0.85 && [@Oran] < 0.95", karistir(RENK["kritik"], orta, .5)),
             ("95–105%", "[@Oran] >= 0.95 && [@Oran] < 1.05", orta), ("105–115%", "[@Oran] >= 1.05 && [@Oran] < 1.15", karistir(RENK["iyi"], orta, .5)),
             ("115% üstü", "[@Oran] >= 1.15", RENK["iyi"])]
    x0, y0, dx, dy = 52, 78, 17, 25
    v = ["VAR SonGun = MAXX ( FILTER ( VALUES ( 'Tarih'[Tarih] ), NOT ISBLANK ( [Net Üretim (GWh)] ) ), 'Tarih'[Tarih] )", "VAR SecYil = YEAR ( SonGun )",
         "VAR IlkPazartesi = DATE ( SecYil, 1, 1 ) - WEEKDAY ( DATE ( SecYil, 1, 1 ), 2 ) + 1",
         f"""VAR Gunler =
    FILTER (
        ADDCOLUMNS (
            FILTER ( VALUES ( 'Tarih'[Tarih] ), YEAR ( 'Tarih'[Tarih] ) = SecYil ),
            "@Oran", [Üretim Gerçekleşme %],
            "@X", {x0} + {dx} * INT ( ( 'Tarih'[Tarih] - IlkPazartesi ) / 7 ),
            "@Y", {y0} + {dy} * ( WEEKDAY ( 'Tarih'[Tarih], 2 ) - 1 )
        ),
        NOT ISBLANK ( [@Oran] )
    )""", "VAR Dusuk = MINX ( Gunler, [@Oran] )", "VAR Yuksek = MAXX ( Gunler, [@Oran] )",
         "VAR DusukGun = MINX ( FILTER ( Gunler, [@Oran] = Dusuk ), 'Tarih'[Tarih] )", "VAR YuksekGun = MINX ( FILTER ( Gunler, [@Oran] = Yuksek ), 'Tarih'[Tarih] )"]
    ad = "Günlük üretim takvimi"
    c = baslik_satiri(w, ad, "«SecYil» · günlük üretimin bütçeye (P50) oranı")
    c += "«" + f"CONCATENATEX (\n        GENERATESERIES ( 1, 12 ),\n        " + dax(yazi(
        f"«{x0} + {dx} * INT ( ( DATE ( SecYil, [Value], 1 ) - IlkPazartesi + 6 ) / 7 )»", y0 - 10, '«FORMAT ( DATE ( SecYil, [Value], 1 ), "MMM", "tr-TR" )»', 13.33, "soluk")) + "\n    )»"
    c += "".join(yazi(16, y0 + dy * i + 16, g, 13.33, "soluk") for i, g in ((0, "Pzt"), (2, "Çar"), (4, "Cum"), (6, "Paz")))
    for i, (etiket, kosul, r) in enumerate(dilim):
        c += f"<path fill='{r}' d='«{satirlar(f'FILTER ( Gunler, {kosul} )', f'M«[@X]» «[@Y]»h{dx - 2}v{dy - 2}h-{dx - 2}z')}»'/>"
        c += kutu(x0 + 92 * i, h - 27, 12, 12, r, 2) + yazi(x0 + 92 * i + 18, h - 16, etiket, 13.33, "ikincil")
    gun = lambda g, o: f'«FORMAT ( {g}, "d MMMM", "tr-TR" )» («{oran(o)}»)'
    c += yazi(w - 16, h - 16, f"En düşük: {gun('DusukGun', 'Dusuk')} · En yüksek: {gun('YuksekGun', 'Yuksek')}", 13.33, "ikincil", "sag")
    return cerceve(w, h, v, c, "NOT ISEMPTY ( Gunler )", bos_durum(w, h, ad))


def mevsim_profili():
    """Ayların ortalama üretimi ve P50 bütçesi; birden çok yıl seçiliyse ayların ortalaması."""
    w, h = boyut("mevsimProfili")
    x0, x1, y1, y0 = 64, w - 16, 84, h - 44
    adim = (x1 - x0) / 12
    y = lambda d: f"{y0} - {y0 - y1} * DIVIDE ( {d}, Tavan, 0 )"
    x = lambda ek: f"{x0} + {adim:.3f} * ( 'Tarih'[Ay No] - 1 ) + {ek:.2f}"
    ort = lambda o: f"AVERAGEX ( FILTER ( VALUES ( 'Tarih'[Ay Başlangıcı] ), NOT ISBLANK ( CALCULATE ( [Net Üretim (GWh)] ) ) ), {o} )"
    v = [f"""VAR Veriler =
    FILTER (
        ADDCOLUMNS (
            SUMMARIZE ( 'Tarih', 'Tarih'[Ay No], 'Tarih'[Ay Kısa] ),
            "@Net", CALCULATE ( {ort("[Net Üretim (GWh)]")} ), "@Butce", CALCULATE ( {ort("[P50 Bütçe Üretim (GWh)]")} )
        ),
        NOT ISBLANK ( [@Net] )
    )""", "VAR EnCok = MAX ( MAXX ( Veriler, [@Net] ), MAXX ( Veriler, [@Butce] ) )",
         "// Eksen adımı 1, 2 veya 5'in katıdır", "VAR Kaba = MAX ( 0.001, DIVIDE ( EnCok, 3 ) )", "VAR Taban10 = POWER ( 10, INT ( LOG10 ( Kaba ) ) )",
         "VAR Adim = Taban10 * SWITCH ( TRUE (), Kaba / Taban10 > 5, 10, Kaba / Taban10 > 2, 5, Kaba / Taban10 > 1, 2, 1 )",
         "VAR Tavan = CEILING ( EnCok, Adim )", "VAR Zayif = MINX ( Veriler, DIVIDE ( [@Net], [@Butce] ) )",
         "VAR ZayifAy = MAXX ( FILTER ( Veriler, DIVIDE ( [@Net], [@Butce] ) = Zayif ), 'Tarih'[Ay Kısa] )",
         "VAR YilAdedi = COUNTROWS ( FILTER ( VALUES ( 'Tarih'[Yıl] ), NOT ISBLANK ( [Net Üretim (GWh)] ) ) )"]
    izgara = "CONCATENATEX (\n        GENERATESERIES ( 0, Tavan, Adim ),\n        " + dax(
        cizgi(x0, f"«{koor(y('[Value]'))}»", x1, f"«{koor(y('[Value]'))}»") + yazi(x0 - 8, f"«{koor(y('[Value]') + ' + 5')}»", f"«{bicim('[Value]', '#,0.##')}»".replace(".##", ""), 13.33, "soluk", "sag")) + "\n    )"
    sutun = satirlar("Veriler", kutu(f"«{koor(x(adim / 2 - 14))}»", f"«{koor(y('[@Net]'))}»", 28, f"«{koor(f'{y0 - y1} * DIVIDE ( [@Net], Tavan, 0 )')}»", "gercek", 2)
                     + yazi(f"«{koor(x(adim / 2))}»", h - 20, "«'Tarih'[Ay Kısa]»", 13.33, "soluk", "orta"))
    cizgi_nokta = f"CONCATENATEX ( Veriler, {koor(x(adim / 2))} & \",\" & {koor(y('[@Butce]'))}, \" \", 'Tarih'[Ay No], ASC )"
    ad = "Mevsim profili"
    c = (baslik_satiri(w, ad, '«IF ( YilAdedi > 1, "Ay ortalaması, " )»GWh · «[Seçili Dönem Metni]»') + kutu(16, 49, 12, 12, "gercek", 2) + yazi(34, 60, "Gerçekleşen", 13.33, "ikincil")
         + cizgi(130, 55, 154, 55, "butce", " stroke-width='2' stroke-dasharray='6 4'") + yazi(162, 60, "Bütçe (P50)", 13.33, "ikincil")
         + yazi(w - 16, 60, f"En zayıf ay: «ZayifAy», bütçenin «{oran('Zayif')}»".replace("bütçenin", "bütçeye oran"), 13.33, "ikincil", "sag")
         + f"«{izgara}»«{sutun}»" + f"<polyline points='«{cizgi_nokta}»' fill='none' stroke='{RENK['yuzey']}' stroke-width='5'/>"
         + f"<polyline points='«{cizgi_nokta}»' fill='none' stroke='{RENK['butce']}' stroke-width='2' stroke-dasharray='6 4'/>")
    return cerceve(w, h, v, c, "NOT ISEMPTY ( Veriler )", bos_durum(w, h, ad))


# ================================================================ Bölgeler
# Ülke etiketinin merkezden kaydırılması (px); komşu etiketlerin üst üste binmemesi için
ETIKET_KAYDIRMA = {"PT": (-58, 4), "ES": (10, 0), "GB": (6, 10), "DE": (0, -4), "IT": (0, 0), "RO": (4, -6), "GR": (-6, 16), "TR": (0, 0), "CL": (-58, 0), "BR": (6, 0)}


def ulke_haritasi():
    w, h = boyut("ulkeHaritasi")
    boy = 356
    t, r = durum("[@Oran]", "butce")
    ulke = lambda kod, d: f"<path d='{d}' fill='«R{kod}»' fill-opacity='.42' stroke='«R{kod}»'/>"
    a, ax, ay, agen = pano("avrupa", 84, 48, boy, ulke)
    l, lx, ly, _ = pano("latin", w - 16 - 262, 48, boy, ulke)
    v = [f"""VAR Veriler =
    FILTER (
        ADDCOLUMNS (
            SUMMARIZE ( 'Ülke', 'Ülke'[Ülke Kodu], 'Ülke'[Ülke], 'Ülke'[Ülke Enlemi], 'Ülke'[Ülke Boylamı] ),
            "@Gelir", [Gelir], "@Oran", [Bütçe Gerçekleşme %]
        ),
        NOT ISBLANK ( [@Gelir] )
    )"""]
    for kod in (*HARITA["avrupa"]["ulkeler"], *HARITA["latin"]["ulkeler"]):
        o = f"MAXX ( FILTER ( Veriler, 'Ülke'[Ülke Kodu] = \"{kod}\" ), [@Oran] )"
        v += [f"VAR O{kod} = {o}", f"VAR R{kod} = {durum(f'O{kod}', 'butce')[1].replace(RENK['soluk'], RENK['onceki'])}"]
    en, by, kod = "'Ülke'[Ülke Enlemi]", "'Ülke'[Ülke Boylamı]", "'Ülke'[Ülke Kodu]"
    kay = lambda i: f"SWITCH ( {kod}, " + ", ".join(f'"{k}", {d[i]}' for k, d in ETIKET_KAYDIRMA.items()) + ", 0 )"
    golge = f" stroke='{RENK['yuzey']}' stroke-width='3' paint-order='stroke' stroke-linejoin='round'"
    etiket = (f"<g text-anchor='middle'{golge} transform='translate(«{koor(f'IF ( {by} < -30, {lx(by)}, {ax(by)} ) + {kay(0)}')}» «{koor(f'IF ( {by} < -30, {ly(en)}, {ay(en)} ) + {kay(1)}')}»)'>"
              + yazi(0, 0, f"<tspan fill='«{r}»'>«LEFT ( {t}, 1 )»</tspan> «{guvenli(chr(39) + 'Ülke' + chr(39) + '[Ülke]')}»", 13.33, kalin=True)
              + yazi(0, 17, f"«{oran('[@Oran]')}» · «{bicim('[@Gelir] / 1000000', '#,0')}» Mn €", 13.33) + "</g>")
    say = lambda k: f"COUNTROWS ( FILTER ( Veriler, {k} ) ) + 0"
    a1, a2 = ESIK["butce"]
    ad = "Ülke haritası"
    c = baslik_satiri(w, ad, "Gelirin bütçeye oranı · «[Seçili Dönem Metni]»") + a + l + f"«{satirlar('Veriler', etiket)}»"
    for i, (s, m, rk, k) in enumerate((("●", "Hedefte", "iyi", f"[@Oran] {a1}"), ("◆", "İzle", "uyari", f"NOT ( [@Oran] {a1} ) && [@Oran] {a2}"), ("▼", "Kritik", "kritik", f"NOT ( [@Oran] {a2} )"))):
        c += yazi(16 + 140 * i, h - 16, f"<tspan fill='{RENK[rk]}'>{s}</tspan> {m}: «{say(k)}» ülke", 13.33, "ikincil")
    return cerceve(w, h, v, c, "NOT ISEMPTY ( Veriler )", bos_durum(w, h, ad))


def kaynak_sapmasi():
    w, h = boyut("kaynakSapmasi")
    orta, yari = 296, 140
    v = ["""VAR Veriler = FILTER ( ADDCOLUMNS ( VALUES ( 'Ülke'[Ülke] ), "@Sapma", [Kaynak Sapması %] ), NOT ISBLANK ( [@Sapma] ) )""",
         "VAR EnCok = MAX ( 0.01, MAXX ( Veriler, ABS ( [@Sapma] ) ) )", "VAR Adet = COUNTROWS ( Veriler )"]
    y = lambda ek: f"«{74 + ek} + 35 * ( {sira_no('Veriler', '[@Sapma]')} - 1 )»"
    g = f"{yari} * DIVIDE ( ABS ( [@Sapma] ), EnCok, 0 )"
    ad = "Kaynak sapması"
    c = (baslik_satiri(w, ad)
         + f"«{satirlar('Veriler', yazi(16, y(5), f'«{guvenli(chr(39) + "Ülke" + chr(39) + "[Ülke]")}»', renk='ikincil') + kutu(f'«{koor(f"IF ( [@Sapma] < 0, {orta} - {g}, {orta} )")}»', y(-8), f'«{koor(g)}»', 16, f'«IF ( [@Sapma] < 0, "{RENK["kritik"]}", "{RENK["iyi"]}" )»', 2) + yazi(w - 16, y(5), f'«{degisim_metni("[@Sapma]")}»', hiza='sag'))}»"
         + cizgi(orta, 56, orta, "«56 + 35 * Adet»", "onceki")
         + yazi(16, h - 16, "Rüzgâr, güneş ve su kaynağının bütçede beklenenden farkı", 13.33, "soluk"))
    return cerceve(w, h, v, c, "Adet > 0", bos_durum(w, h, ad))


# ================================================================ Risk & Fırsat
def geri_kazanilabilir():
    w, h = boyut("geriKazanilabilir")
    en = w - 32
    v = ["// Risk eşiği dilimleyicisinde seçilen değerin altındaki santraller dışarıda kalır",
         "VAR Secili = FILTER ( VALUES ( 'Santral'[Santral] ), [Risk Eşiği Süzgeci] = 1 )",
         "VAR Toplam = CALCULATE ( [Geri Kazanılabilir Gelir (€)], Secili )", "VAR Pay = DIVIDE ( Toplam, CALCULATE ( [Gelir], Secili ) )",
         """VAR Ilkler = TOPN ( 7, FILTER ( ADDCOLUMNS ( Secili, "@Deger", [Geri Kazanılabilir Gelir (€)] ), [@Deger] > 0 ), [@Deger], DESC )""",
         "VAR EnCok = MAXX ( Ilkler, [@Deger] )", OYNAT]
    y = lambda ek: f"«{148 + ek} + 42 * ( {sira_no('Ilkler', '[@Deger]', 'DESC')} - 1 )»"
    gen = koor(f"{en} * DIVIDE ( [@Deger], EnCok, 0 )")
    c = (baslik_satiri(w, "Geri kazanılabilir gelir") + yazi(16, 78, f"«{mn('Toplam')}»", 34.67, kalin=True)
         + yazi(16, 104, f"Gelirin «{oran('Pay')}» kadarı; bütçeyi aşan kayıpların karşılığı", 13.33, "soluk")
         + f"«{satirlar('Ilkler', yazi(16, y(0), f'«{guvenli(chr(39) + "Santral" + chr(39) + "[Santral]")}»', 13.33, 'ikincil') + yazi(w - 16, y(0), f'«{mn("[@Deger]").replace("#,0.0", "#,0.00")}»', 13.33, hiza='sag') + kutu(16, y(8), en, 8, 'iz', 4) + kutu(16, y(8), f'«{gen}»', 8, 'iyi', 4, canli('width', '0', f'«{gen}»', 0, 1.0)))}»")
    return cerceve(w, h, v, c, "Toplam > 0", bos_durum(w, h, "Geri kazanılabilir gelir"))


def risk_suruculeri():
    """En riskli sekiz santral; risk skorunu oluşturan üç ağırlıklı puan yan yana."""
    w, h = boyut("riskSuruculeri")
    parca = [("Varlık sağlığı", "@S1", "0.60 * [Risk Puanı (Sağlık)]", RENK["gercek"]), ("Arıza kaybı", "@S2", "0.25 * [Risk Puanı (Arıza Kaybı)]", RENK["bilgi"]),
             ("Arıza sıklığı", "@S3", "0.15 * [Risk Puanı (Arıza Sıklığı)]", "#5A6A94")]
    x0, px = 256, 1.9
    v = ["VAR Esik = [Seçili Risk Eşiği]", """VAR Skorlar = FILTER ( ADDCOLUMNS ( VALUES ( 'Santral'[Santral] ), "@Skor", [Risk Skoru], "@Gelir", [Gelir] ), NOT ISBLANK ( [@Gelir] ) && [@Skor] >= Esik )""",
         "VAR Ilkler =\n    ADDCOLUMNS (\n        TOPN ( 8, Skorlar, [@Skor], DESC ),\n        " + ",\n        ".join(f'"{s}", {d}' for _, s, d, _ in parca) + "\n    )"]
    t, r = durum("[@Skor]", "risk")
    y = lambda ek: f"«{104 + ek} + 40 * ( {sira_no('Ilkler', '[@Skor]', 'DESC')} - 1 )»"
    satir, once = yazi(16, y(5), f"«{guvenli(chr(39) + 'Santral' + chr(39) + '[Santral]')}»", 13.33, "ikincil") + kutu(x0, y(-8), 100 * px, 16, "iz", 2), ""
    for _, s, _, rk in parca:
        satir += kutu(f"«{koor(f'{x0} + {px} * ( 0{once} )')}»", y(-8), f"«{koor(f'MAX ( 0, {px} * [{s}] - 1.5 )')}»", 16, rk)
        once += f" + [{s}]"
    satir += yazi(w - 16, y(5), f"<tspan fill='«{r}»'>«LEFT ( {t}, 1 )»</tspan> «{bicim('[@Skor]', '0.0')}»", 14.67, hiza="sag", kalin=True)
    c = baslik_satiri(w, "Risk sürücüleri")
    for i, (ad, _, _, rk) in enumerate(parca):
        c += kutu(16 + 124 * i, 53, 12, 12, rk, 2) + yazi(34 + 124 * i, 64, ad, 13.33, "ikincil")
    esik = x0 + px * KRITIK_RISK
    c += (yazi(w - 16, 64, "0–100 puan", 13.33, "soluk", "sag") + f"«{satirlar('Ilkler', satir)}»" + cizgi(esik, 84, esik, "«84 + 40 * COUNTROWS ( Ilkler )»", "kritik", " stroke-width='1.5' stroke-dasharray='4 3'")
          + yazi(16, h - 16, f"En riskli sekiz santral · kesikli çizgi: kritik eşik ({KRITIK_RISK})", 13.33, "soluk"))
    return cerceve(w, h, v, c, "NOT ISEMPTY ( Skorlar )", bos_durum(w, h, "Risk sürücüleri"))


def anomali_cizelgesi():
    """Seçili dönemle kesişen anomaliler; çubuk süreyi, sağdaki değer gelir etkisini gösterir."""
    w, h = boyut("anomaliCizelgesi")
    x0, x1, y0 = 268, 588, 90
    bitis = "MAX ( 'Veri Bilgisi'[Gerçekleşen Bitiş] )"
    abas, abit = "'Anomali'[Anomali Başlangıcı]", "'Anomali'[Anomali Bitişi]"
    v = ["VAR DonemBas = MIN ( 'Tarih'[Tarih] )", f"VAR DonemBit = MIN ( MAX ( 'Tarih'[Tarih] ), {bitis} )", "VAR Gun = DATEDIFF ( DonemBas, DonemBit, DAY ) + 1",
         "VAR AyAdedi = DATEDIFF ( DonemBas, DonemBit, MONTH ) + 1", "VAR AyAdimi = SWITCH ( TRUE (), AyAdedi <= 6, 1, AyAdedi <= 12, 3, 6 )",
         "// Etkisi hiç yazılmamış anomaliler (erken uyarı) yalnızca santral, ülke ve teknoloji filtresi yokken gösterilir",
         "VAR FiltreYok = NOT ISCROSSFILTERED ( 'Santral' )",
         f"""VAR Veriler =
    FILTER (
        ADDCOLUMNS ( 'Anomali', "@Etki", [Anomali Etkisi (€)], "@Toplam", CALCULATE ( [Anomali Etkisi (€)], ALL ( 'Tarih' ) ) ),
        {abas} <= DonemBit && {abit} >= DonemBas
            && ( NOT ISBLANK ( [@Etki] ) || ( FiltreYok && ISBLANK ( [@Toplam] ) ) )
    )""", "VAR Sirali = ADDCOLUMNS ( Veriler, \"@Sira\", RANKX ( Veriler, INT ( " + abas + " ) * 100 + VALUE ( RIGHT ( 'Anomali'[Anomali ID], 2 ) ),, ASC, DENSE ) )",
         "VAR Adet = COUNTROWS ( Veriler )", "VAR SatirBoyu = MIN ( 44, INT ( 338 / MAX ( 1, Adet ) ) )"]
    x = lambda g: f"{x0} + {x1 - x0} * DIVIDE ( {g}, Gun )"
    y = lambda ek: f"«{y0 + ek} + SatirBoyu * ( [@Sira] - 1 )»"
    bas, bit = f"MAX ( {abas}, DonemBas )", f"MIN ( {abit}, DonemBit )"
    izgara = ("CONCATENATEX (\n        FILTER ( ADDCOLUMNS ( GENERATESERIES ( 0, AyAdedi - 1, AyAdimi ), \"@Gun\", EDATE ( DonemBas, [Value] ) ), [@Gun] <= DonemBit ),\n        "
              + dax(cizgi(f"«{koor(x('DATEDIFF ( DonemBas, [@Gun], DAY )'))}»", 66, f"«{koor(x('DATEDIFF ( DonemBas, [@Gun], DAY )'))}»", f"«{y0 - 20} + SatirBoyu * Adet»")
                    + yazi(f"«{koor(x('DATEDIFF ( DonemBas, [@Gun], DAY )'))}»", 60, '«FORMAT ( [@Gun], IF ( AyAdedi <= 12, "MMM", "MMM yy" ), "tr-TR" )»', 13.33, "soluk")) + "\n    )")
    renk = f"SWITCH ( TRUE (), ISBLANK ( [@Etki] ), \"{RENK['bilgi']}\", [@Etki] < 0, \"{RENK['kritik']}\", \"{RENK['iyi']}\" )"
    satir = (yazi(16, y(5), f"«{guvenli(chr(39) + 'Anomali' + chr(39) + '[Anomali]')}»", 13.33, "ikincil")
             + kutu(f"«{koor(x(f'DATEDIFF ( DonemBas, {bas}, DAY )'))}»", y(-6), f"«{koor(f'MAX ( 4, {x1 - x0} * DIVIDE ( DATEDIFF ( {bas}, {bit}, DAY ) + 1, Gun ) )')}»", 12, f"«{renk}»", 3)
             + yazi(w - 16, y(5), f"«IF ( ISBLANK ( [@Etki] ), \"erken uyarı\", {mn('[@Etki]', True).replace('0.0', '0.00')} )»", 13.33, hiza="sag"))
    ad = "Anomali zaman çizelgesi"
    c = (baslik_satiri(w, ad) + yazi(w - 16, 60, "Gelir etkisi", 13.33, "soluk", "sag") + f"«{izgara}»«{satirlar('Sirali', satir)}»"
         + yazi(16, h - 16, "Kırmızı: gelir kaybı · Turkuaz: gelir artışı · Etki yalnızca seçili dönemi kapsar", 13.33, "soluk"))
    return cerceve(w, h, v, c, "Adet > 0", baslik_satiri(w, ad) + yazi(w // 2, h // 2 + 5, "Bu seçimde anomali yok", 14.67, "soluk", "orta"))


# ================================================================ Santral Profili
def santral_kimligi():
    w, h = boyut("kimlikKarti")
    sec = lambda s, yoksa='"—"': f"SELECTEDVALUE ( {s}, {yoksa} )"
    bilgi = [("Kurulu güç", bicim("[Kurulu Güç (MW)]", "#,0.0") + ' & " MW"'), ("Devreye alma", sec("'Santral'[Devreye Alma Yılı]")),
             ("Ekipman", guvenli(sec("'Santral'[Ekipman Modeli]"))), ("Bakım yüklenicisi", guvenli(sec("'Santral'[Bakım Yüklenicisi]")))]
    t, r = durum("Risk", "risk")
    v = ["VAR Adet = COUNTROWS ( 'Santral' )", "VAR Tek = Adet = 1", "VAR Risk = [Risk Skoru]", f"VAR Durum = {t}", f"VAR DurumRengi = {r}",
         "// Bir santral seçiliyse onun, değilse seçimin bilgisi gösterilir",
         "VAR KartAdi = IF ( Tek, SELECTEDVALUE ( 'Santral'[Santral] ), Adet & \" santral seçili\" )",
         "VAR Alt = IF ( Tek, MAXX ( 'Santral', RELATED ( 'Teknoloji'[Teknoloji] ) & \" · \" & 'Santral'[İl / Eyalet] & \", \" & RELATED ( 'Ülke'[Ülke] ) ), \"Kimlik için bir santral seçin\" )",
         f"VAR TekRengi = IF ( Tek, MAXX ( 'Santral', RELATED ( 'Teknoloji'[Teknoloji Rengi] ) ), \"{RENK['onceki']}\" )"]
    c = (f"<circle cx='22' cy='26' r='6' fill='«TekRengi»'/>" + yazi(36, 32, f"«{guvenli('KartAdi')}»", 16, kalin=True) + yazi(16, 58, f"«{guvenli('Alt')}»", 13.33, "ikincil")
         + cizgi(16, 80, w - 16, 80))
    for i, (ad, d) in enumerate(bilgi):
        x, y = 16 + 190 * (i % 2), 102 + 46 * (i // 2)
        c += yazi(x, y, ad, 13.33, "soluk") + yazi(x, y + 20, f"«{d}»", 14.67)
    c += (cizgi(16, 184, w - 16, 184) + yazi(16, 211, f"Risk skoru <tspan font-weight='600' fill='{RENK['metin']}'>«{bos_ise('Risk', bicim('Risk', '0.0'))}»</tspan>", 14.67, "ikincil")
          + durum_yazisi(w - 16, 211, "Durum", "DurumRengi", 14.67, "sag"))
    return cerceve(w, h, v, c, "Adet > 0", bos_durum(w, h, "Kimlik"))


def filo_kiyasi():
    """Seçili santralin dört ölçüsü, aynı dönemdeki bütün filonun değeriyle."""
    w, h = boyut("filoKiyasi")
    filo = lambda o: f"CALCULATE ( {o}, REMOVEFILTERS ( 'Santral' ), REMOVEFILTERS ( 'Teknoloji' ), REMOVEFILTERS ( 'Ülke' ), REMOVEFILTERS ( 'Pazar' ) )"
    kural = [("Bütçe gerçekleşme", "[Bütçe Gerçekleşme %]", lambda x: oran(x), 1), ("Kullanılabilirlik", "[Kullanılabilirlik %]", lambda x: oran(x, "0.00%"), 1),
             ("Kısıt kaybı", "[Kısıt Kaybı %]", lambda x: oran(x), -1), ("OPEX / MW", "[OPEX / MW]", lambda x: bicim(x, "#,0") + ' & " €"', -1)]
    v, c = ["VAR Deger = [Gelir]"], ""
    x0, en = 156, 170
    for i, (ad, o, b, yon) in enumerate(kural):
        s, f, k = f"S{i}", f"F{i}", f"K{i}"
        y = 88 + 58 * i
        v += [f"VAR {s} = {o}", f"VAR {f} = {filo(o)}", f"VAR {k} = ROUND ( ( {s} - {f} ) * {yon}, 4 )"]
        gen = lambda d: f"«{koor(f'{en} * DIVIDE ( {d}, MAX ( {s}, {f} ), 0 )')}»"
        c += (yazi(16, y + 5, ad, renk="ikincil") + kutu(x0, y - 11, gen(s), 9, "gercek", 2) + kutu(x0, y + 2, gen(f), 9, "butce", 2)
              + yazi(x0 + en + 10, y - 2, f"«{b(s)}»", 13.33, kalin=True) + yazi(x0 + en + 10, y + 15, f"«{b(f)}»", 13.33, "soluk")
              + yazi(w - 16, y + 5, f"<tspan fill='«SWITCH ( TRUE (), {k} > 0, \"{RENK['iyi']}\", {k} < 0, \"{RENK['kritik']}\", \"{RENK['soluk']}\" )»'>«SWITCH ( TRUE (), {k} > 0, \"●\", {k} < 0, \"▼\", \"–\" )»</tspan>"
                     f" «SWITCH ( TRUE (), {k} > 0, \"Daha iyi\", {k} < 0, \"Daha kötü\", \"Eşit\" )»", 14.67, hiza="sag"))
    ad = "Filo ortalamasıyla kıyas"
    ust = (baslik_satiri(w, ad) + kutu(16, 49, 12, 12, "gercek", 2) + yazi(34, 60, "«IF ( COUNTROWS ( 'Santral' ) = 1, \"Santral\", \"Seçim\" )»", 13.33, "ikincil")
           + kutu(108, 49, 12, 12, "butce", 2) + yazi(126, 60, "Filo", 13.33, "ikincil"))
    return cerceve(w, h, v, ust + c + yazi(16, h - 14, "Kısıt kaybında ve OPEX / MW'da düşük değer iyidir.", 13.33, "soluk"),
                   "NOT ISBLANK ( Deger )", bos_durum(w, h, ad))


# ================================================================ Tablo hücreleri
HUCRE = (120, 24)


def hucre_trend():
    """Aylık gelir çizgisi."""
    w, h = HUCRE
    v, c = trend("[Gelir]", 4, w - 6, 4, h - 4, "", etiket_y=0)
    return cerceve(w, h, [v], c.replace("r='4'", "r='3'").replace("stroke-width='2' stroke-linejoin", "stroke-width='1.5' stroke-linejoin"), "NOT ISEMPTY ( Aylar )", hucre=True)


def hucre_gerceklesme():
    """Bütçe gerçekleşme çubuğu; ölçek %0–120, dikey çizgi %100."""
    w, h = HUCRE
    return cerceve(w, h, ["VAR Oran = [Bütçe Gerçekleşme %]", f"VAR DurumRengi = {durum('Oran', 'butce')[1]}"],
                   kutu(0, 8, w, 8, "iz", 2) + kutu(0, 8, f"«{koor(f'{w} * MIN ( Oran, 1.2 ) / 1.2')}»", 8, "«DurumRengi»", 2) + kutu(w / 1.2 - 1, 3, 2, 18, "metin"),
                   "NOT ISBLANK ( Oran )", hucre=True)


def hucre_risk():
    """Risk skoru çubuğu; ölçek 0–100, dikey çizgi kritik eşik."""
    w, h = HUCRE
    return cerceve(w, h, ["VAR Risk = [Risk Skoru]", f"VAR DurumRengi = {durum('Risk', 'risk')[1]}"],
                   kutu(0, 8, w, 8, "iz", 2) + kutu(0, 8, f"«{koor(f'{w} * MIN ( Risk, 100 ) / 100')}»", 8, "«DurumRengi»", 2) + kutu(w * KRITIK_RISK / 100 - 1, 3, 2, 18, "metin"),
                   "NOT ISBLANK ( Risk ) && NOT ISBLANK ( [Gelir] )", hucre=True)


# ================================================================ Araç ipuçları
def ipucu(kart, degiskenler, ust, satirlar, dolu, y, adim, deger_x):
    """Rapor sayfası ipucu. satirlar: (etiket, değer metni, sağdaki metin, durum rengi ve simgesi için (DAX değeri, eşik adı) veya None)"""
    w, h = boyut(kart)
    c = ""
    for i, (etiket, deger, sag, olcut) in enumerate(satirlar):
        sy = y + adim * i
        simge = ""
        if olcut:
            t, r = durum(olcut[0], olcut[1])
            simge = f"<tspan fill='«{r}»'>«LEFT ( {t}, 1 )»</tspan> "
        c += (yazi(16, sy, etiket, 13.33, "ikincil") + yazi(deger_x, sy, f"«{deger}»", 14.67, hiza="sag", kalin=True)
              + yazi(w - 16, sy, f"{simge}«{sag}»", 13.33, "ikincil", "sag"))
    return cerceve(w, h, degiskenler, ust + c, dolu, yazi(w // 2, h // 2 + 5, VERI_YOK, 14.67, "soluk", "orta"))


def ayrac(w, y):
    return cizgi(16, y, w - 16, y, "onceki", " stroke-opacity='.4'")


def ipucu_santral():
    w, _ = boyut("ipucuSantral")
    # Olay tablosunda satırın olay ve bileşen süzgeçleri risk skorunu değiştirmemelidir
    olay = ", ".join(f"'Olay'[{s}]" for s in ("Olay No", "Olay Türü", "Olay Başlangıcı", "Süre (saat)", "Durum"))
    tv, tc = trend("[Gelir]", 16, w - 22, 204, 272, mn("SonDeger"), "Aylık gelir", 302)
    v = ["VAR Deger = [Gelir]", "VAR Oran = [Bütçe Gerçekleşme %]", "VAR UretimOrani = [Üretim Gerçekleşme %]", "VAR Fark = [Kullanılabilirlik Farkı (puan)]",
         f"VAR Risk = CALCULATE ( [Risk Skoru], REMOVEFILTERS ( 'Bileşen' ), REMOVEFILTERS ( {olay} ) )",
         "VAR Tek = COUNTROWS ( 'Santral' ) = 1",
         "VAR KartAdi = IF ( Tek, SELECTEDVALUE ( 'Santral'[Santral] ), COUNTROWS ( 'Santral' ) & \" santral\" )",
         "VAR Alt = IF ( Tek, MAXX ( 'Santral', RELATED ( 'Teknoloji'[Teknoloji] ) & \" · \" & RELATED ( 'Ülke'[Ülke] ) & \" · \" & FORMAT ( 'Santral'[Santral Gücü (MW)], \"#,0.0\", \"tr-TR\" ) & \" MW\" ), \"Seçimin toplamı\" )",
         f"VAR TekRengi = IF ( Tek, MAXX ( 'Santral', RELATED ( 'Teknoloji'[Teknoloji Rengi] ) ), \"{RENK['onceki']}\" )", tv]
    t = durum("Risk", "risk")[0]
    ust = ("<circle cx='22' cy='27' r='6' fill='«TekRengi»'/>" + yazi(36, 32, f"«{guvenli('KartAdi')}»", 16, kalin=True)
           + yazi(16, 56, f"«{guvenli('Alt')}»", 13.33, "ikincil") + yazi(w - 16, 56, "«[Seçili Dönem Metni]»", 13.33, "soluk", "sag") + ayrac(w, 70) + ayrac(w, 188) + tc)
    return ipucu("ipucuSantral", v, ust, [
        ("Gelir", mn("Deger"), bos_ise("Oran", '"bütçenin " & ' + oran("Oran")), ("Oran", "butce")),
        ("Net üretim", bicim("[Net Üretim (GWh)]", "#,0.0") + ' & " GWh"', bos_ise("UretimOrani", '"bütçenin " & ' + oran("UretimOrani")), ("UretimOrani", "butce")),
        ("Kullanılabilirlik", bos_ise("[Kullanılabilirlik %]", oran("[Kullanılabilirlik %]", "0.00%")),
         bos_ise("Fark", '"hedefe göre " & ' + bicim("Fark", "+0.00;-0.00;0.00") + ' & " puan"'), ("Fark", "kullanilabilirlik")),
        ("Risk skoru", bos_ise("Risk", bicim("Risk", "0.0")), f"MID ( {t}, 3, 20 )", ("Risk", "risk"))], "NOT ISBLANK ( Deger )", 96, 26, 268)


def ipucu_ay():
    w, _ = boyut("ipucuAy")
    v = ["VAR Deger = [Gelir]", "VAR Hedef = [Bütçe Gelir]", "VAR Onceki = [Önceki Yıl Gelir]", "VAR Oran = [Bütçe Gerçekleşme %]",
         "VAR EnCok = MAXX ( { Deger, Hedef, Onceki }, [Value] )", "VAR UretimOrani = [Üretim Gerçekleşme %]", "VAR FavokOrani = [FAVÖK Gerçekleşme %]",
         "VAR Fark = [Kullanılabilirlik Farkı (puan)]"]
    t, r = durum("Oran", "butce")
    ust = (yazi(16, 32, "«[Seçili Dönem Metni]»", 16, kalin=True)
           + yazi(w - 16, 32, f"<tspan fill='«{r}»'>«LEFT ( {t}, 1 )»</tspan> «{bos_ise('Oran', chr(34) + 'bütçenin ' + chr(34) + ' & ' + oran('Oran'))}»", 14.67, hiza="sag", kalin=True))
    for i, (ad, d, renk) in enumerate((("Gelir", "Deger", "gercek"), ("Bütçe", "Hedef", "butce"), ("Önceki yıl", "Onceki", "onceki"))):
        y = 62 + 24 * i
        ust += (yazi(16, y, ad, 13.33, "ikincil") + kutu(104, y - 10, f"«{koor(f'240 * DIVIDE ( {d}, EnCok, 0 ) + 0')}»", 12, renk, 3)
                + yazi(w - 16, y, f"«{bos_ise(d, mn(d))}»", 14.67, hiza="sag"))
    p = "[Kısıt Kaybı %]", "[Bütçe Kısıt Kaybı %]", "[Gerçekleşen Fiyat (€/MWh)]", "[Bütçe Fiyat (€/MWh)]"
    gwh = lambda x: bicim(x, "#,0")
    return ipucu("ipucuAy", v, ust + ayrac(w, 126), [
        ("Net üretim", bicim("[Net Üretim (GWh)]", "#,0.0") + ' & " GWh"',
         f'"P50 " & {gwh("[P50 Bütçe Üretim (GWh)]")} & " · P90–P10 " & {gwh("[P90 Bütçe Üretim (GWh)]")} & "–" & {gwh("[P10 Bütçe Üretim (GWh)]")}', ("UretimOrani", "butce")),
        ("FAVÖK", bos_ise("[FAVÖK]", mn("[FAVÖK]")), bos_ise("[Bütçe FAVÖK]", '"bütçe " & ' + mn("[Bütçe FAVÖK]")), ("FavokOrani", "butce")),
        ("Kullanılabilirlik", bos_ise("[Kullanılabilirlik %]", oran("[Kullanılabilirlik %]", "0.00%")),
         bos_ise("Fark", '"hedefe göre " & ' + bicim("Fark", "+0.00;-0.00;0.00") + ' & " puan"'), ("Fark", "kullanilabilirlik")),
        ("Kısıt kaybı", bos_ise(p[0], oran(p[0], "0.00%")), bos_ise(p[1], '"bütçe " & ' + oran(p[1], "0.00%")), None),
        ("Fiyat", bos_ise(p[2], bicim(p[2], "#,0.00") + ' & " €/MWh"'), bos_ise(p[3], '"bütçe " & ' + bicim(p[3], "#,0.00")), None)],
        "NOT ISBLANK ( Deger )", 154, 34, 244)


def ipucu_kpi():
    """Üzerine gelinen ülke, pazar veya teknolojinin beş ana göstergesi."""
    w, _ = boyut("ipucuKpi")
    sec = lambda i, s: f"( {i}, IF ( ISFILTERED ( {s} ), SELECTEDVALUE ( {s} ) ) )"
    v = ["VAR Secimler = { " + ", ".join(sec(i + 1, s) for i, s in enumerate(("'Ülke'[Ülke]", "'Pazar'[Pazar]", "'Teknoloji'[Teknoloji]"))) + " }",
         'VAR SecimAdi = CONCATENATEX ( FILTER ( Secimler, NOT ISBLANK ( [Value2] ) ), [Value2], " · ", [Value1] )',
         'VAR KartAdi = IF ( SecimAdi = "", "Portföy", SecimAdi )', "VAR Deger = [Gelir]", "VAR Oran = [Bütçe Gerçekleşme %]", "VAR UretimOrani = [Üretim Gerçekleşme %]",
         "VAR FavokOrani = [FAVÖK Gerçekleşme %]", "VAR Fark = [Kullanılabilirlik Farkı (puan)]", "VAR FiyatFarki = DIVIDE ( [Gerçekleşen Fiyat (€/MWh)], [Bütçe Fiyat (€/MWh)] ) - 1"]
    ust = (yazi(16, 32, f"«{guvenli('KartAdi')}»", 16, kalin=True) + yazi(w - 16, 32, "«[Seçili Dönem Metni]»", 13.33, "soluk", "sag") + ayrac(w, 48))
    butce = lambda x: bos_ise(x, '"bütçenin " & ' + oran(x))
    return ipucu("ipucuKpi", v, ust, [
        ("Gelir", mn("Deger"), butce("Oran"), ("Oran", "butce")),
        ("Net üretim", bicim("[Net Üretim (GWh)]", "#,0.0") + ' & " GWh"', butce("UretimOrani"), ("UretimOrani", "butce")),
        ("FAVÖK", bos_ise("[FAVÖK]", mn("[FAVÖK]")), butce("FavokOrani"), ("FavokOrani", "butce")),
        ("Kullanılabilirlik", bos_ise("[Kullanılabilirlik %]", oran("[Kullanılabilirlik %]", "0.00%")), bos_ise("Fark", bicim("Fark", "+0.00;-0.00;0.00") + ' & " puan"'), ("Fark", "kullanilabilirlik")),
        ("Fiyat (€/MWh)", bos_ise("[Gerçekleşen Fiyat (€/MWh)]", bicim("[Gerçekleşen Fiyat (€/MWh)]", "#,0.00")),
         "IF ( ISBLANK ( [Bütçe Fiyat (€/MWh)] ), \"—\", \"bütçeye göre \" & " + degisim_metni("FiyatFarki") + " )", None)], "NOT ISBLANK ( Deger )", 78, 34, 232)


# ================================================================ Bileşen listesi
def b(olcu, dax_metni, aciklama, *kartlar):
    """kartlar: bileşenin yerlesim.json içinde kullanıldığı kartlar; tablo hücrelerinde boştur."""
    w, h = boyut(kartlar[0]) if kartlar else HUCRE
    return {"olcu": olcu, "dax": dax_metni, "aciklama": aciklama, "kartlar": kartlar, "genislik": w, "yukseklik": h, "animasyon": "Oynat" in dax_metni}


BILESENLER = [
    b("SVG Gelir Halkası", gelir_halkasi(), "Gelir kartı: değer, bütçe gerçekleşme halkası, durum, bütçe ve önceki yıl farkı, aylık trend.", "gelirHalkasi"),
    b("SVG KPI Net Üretim", kpi_uretim("kpiUretim"), "Net üretim kartı: değer, durum, bütçe ve önceki yıl farkı, aylık trend.", "kpiUretim"),
    b("SVG KPI FAVÖK", kpi_favok("kpiFavok"), "FAVÖK kartı: değer, durum, bütçe ve önceki yıl farkı, aylık trend.", "kpiFavok"),
    b("SVG KPI Kullanılabilirlik", kpi_kullanilabilirlik("kpiKullanilabilirlik"), "Kullanılabilirlik kartı: değer, durum, hedef ve hedefe fark, aylık trend.", "kpiKullanilabilirlik"),
    b("SVG KPI Fiyat", kpi_fiyat("kpiFiyat"), "Gerçekleşen fiyat kartı: değer, bütçe fiyatı ve farkı, fiyat yakalama, aylık trend.", "kpiFiyat"),
    b("SVG Gelir Köprüsü", gelir_koprusu(), "Bütçe gelirinden gerçekleşene; kaynak, kullanılabilirlik, kısıt, performans ve fiyat etkileri.", "gelirKoprusu"),
    b("SVG Portföy Haritası", portfoy_haritasi(), "Santrallerin haritası: renk teknoloji, büyüklük gelir, kırmızı halka kritik risk.", "portfoyHaritasi"),
    b("SVG Teknoloji Halkaları", teknoloji_halkalari(), "Teknoloji başına bütçe gerçekleşme halkası, durum ve gelir.", "teknolojiHalkalari"),
    b("SVG Yönetici İçgörüleri", yonetici_icgoruleri(), "Gelir farkının özeti, en çok kayıp yaratan üç santral ve en büyük üç anomali.", "yoneticiIcgoruleri"),
    b("SVG Sapma Tanısı", sapma_tanisi(), "Üretim sapmasının nedenleri: kaynak, kullanılabilirlik, kısıt ve performans.", "sapmaTanisi"),
    b("SVG Günlük Takvim", gunluk_takvim(), "Günlük üretimin bütçeye oranını gösteren takvim ısı haritası.", "gunlukIsiHaritasi"),
    b("SVG Mevsim Profili", mevsim_profili(), "Aylara göre net üretim ve P50 bütçesi.", "mevsimProfili"),
    b("SVG Ülke Haritası", ulke_haritasi(), "Ülkelerin bütçe gerçekleşme durumu ve geliri.", "ulkeHaritasi"),
    b("SVG Kaynak Sapması", kaynak_sapmasi(), "Ülkelere göre kaynağın bütçede beklenenden farkı.", "kaynakSapmasi"),
    b("SVG KPI Kullanılabilirlik (Geniş)", kpi_kullanilabilirlik("kpiKullanilabilirlikOp"), "Kullanılabilirlik kartının geniş biçimi.", "kpiKullanilabilirlikOp", "kpiKullanilabilirlikSp"),
    b("SVG KPI Arıza", kpi_ariza("kpiAriza"), "Plansız arıza kartı: adet, açık arıza, gelir kaybı, onarım maliyeti, aylık trend.", "kpiAriza"),
    b("SVG KPI Onarım Süresi", kpi_onarim("kpiOnarim"), "Ortalama onarım süresi kartı: değer, durum, hedef ve hedefe fark, aylık trend.", "kpiOnarim"),
    b("SVG KPI OPEX", kpi_opex("kpiOpex"), "Kurulu güç başına işletme gideri kartı: değer, durum, bütçe ve bütçeye fark, aylık trend.", "kpiOpex"),
    b("SVG Geri Kazanılabilir Gelir", geri_kazanilabilir(), "Geri kazanılabilir gelir toplamı ve en yüksek yedi santral.", "geriKazanilabilir"),
    b("SVG Risk Sürücüleri", risk_suruculeri(), "En riskli sekiz santralin risk skorunu oluşturan puanlar.", "riskSuruculeri"),
    b("SVG Anomali Çizelgesi", anomali_cizelgesi(), "Anomalilerin süresi ve gelir etkisi.", "anomaliCizelgesi"),
    b("SVG Santral Kimliği", santral_kimligi(), "Santralin adı, konumu, gücü, ekipmanı, yüklenicisi ve risk skoru.", "kimlikKarti"),
    b("SVG KPI Gelir (Geniş)", kpi_gelir("kpiGelirSp"), "Gelir kartının geniş biçimi: değer, durum, bütçe ve önceki yıl farkı, aylık trend.", "kpiGelirSp"),
    b("SVG KPI Net Üretim (Geniş)", kpi_uretim("kpiUretimSp"), "Net üretim kartının geniş biçimi.", "kpiUretimSp"),
    b("SVG Filo Kıyası", filo_kiyasi(), "Seçili santralin dört ölçüsünün filo ortalamasıyla kıyası.", "filoKiyasi"),
    b("SVG İpucu Santral", ipucu_santral(), "Araç ipucu: santralin geliri, üretimi, kullanılabilirliği, risk skoru ve aylık gelir çizgisi.", "ipucuSantral"),
    b("SVG İpucu Ay", ipucu_ay(), "Araç ipucu: ayın geliri, bütçesi, önceki yılı ve ana göstergeleri.", "ipucuAy"),
    b("SVG İpucu KPI", ipucu_kpi(), "Araç ipucu: üzerine gelinen ülke veya pazarın beş ana göstergesi.", "ipucuKpi"),
    b("SVG Hücre Trend", hucre_trend(), "Tablo hücresi: aylık gelir çizgisi."),
    b("SVG Hücre Bütçe Gerçekleşme", hucre_gerceklesme(), "Tablo hücresi: bütçe gerçekleşme çubuğu (%0–120), dikey çizgi %100."),
    b("SVG Hücre Risk", hucre_risk(), "Tablo hücresi: risk skoru çubuğu (0–100), dikey çizgi kritik eşik."),
]


def olculer():
    """model_uret.py için (klasör, ad, biçim, açıklama, DAX) listesi."""
    return [(SVG_KLASOR, x["olcu"], None, x["aciklama"], x["dax"]) for x in BILESENLER]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    svg_kartlar = {k for k, v in KARTLAR.items() if v["tur"] == "svg"}
    kullanilan = {k for x in BILESENLER for k in x["kartlar"]}
    for x in BILESENLER:
        print(f"{x['olcu']:36} {x['genislik']}x{x['yukseklik']}{'  animasyonlu' if x['animasyon'] else ''}")
    print(f"TAMAM {len(BILESENLER)} bileşen; karşılığı olmayan kart: {', '.join(svg_kartlar ^ kullanilan) or 'yok'}")


if __name__ == "__main__":
    main()
