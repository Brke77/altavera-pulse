"""ALTAVERA PULSE - Power BI proje dosyasını (PBIP) ve raporu (PBIR) üretir.

Kullanım: .venv\\Scripts\\python.exe Kodlar\\rapor_uret.py
Konumlar Tasarim\\yerlesim.json, biçimler Tasarim\\AltaveraPulse_Tema.json dosyasından gelir.
Zeminler Tasarim\\zeminler altından alınır; önce zemin_uret.py çalıştırılır.
Power BI Desktop kapalı olmalıdır. Power BI'da elle yapılan değişiklikler korunur (bkz. birlestir.py).
Hazırlayan: Sadullah Berke Türkmen"""
import json
import shutil
import sys
import uuid
from functools import partial
from pathlib import Path

from birlestir import json_birlestir, powerbi_acik, yaz
from model_uret import METRIK
from svg_uret import BILESENLER, HUCRE, KRITIK_RISK
from zemin_uret import ray_simge_ustu

sys.stdout.reconfigure(encoding="utf-8")
KOK = Path(__file__).resolve().parent.parent
RAPOR = KOK / "Rapor"
TABAN = KOK / "Kodlar" / ".taban" / "rapor"
TASARIM = KOK / "Tasarim"
YERLESIM = json.loads((TASARIM / "yerlesim.json").read_text(encoding="utf-8-sig"))
TEMA_DOSYASI = "AltaveraPulse_Tema.json"
AD_ALANI = uuid.UUID("5b0f3c1e-6a53-4a7e-9d0e-a17a7e2a9015")
SEMA = "https://developer.microsoft.com/json-schemas/fabric/"
PBIR = SEMA + "item/report/definition/"
TEMA = "CY26SU10"
TEMA_SURUMU = {"visual": "2.14.0", "report": "3.3.0", "page": "2.1.0"}
TEMA_RENK = json.loads((TASARIM / TEMA_DOSYASI).read_text(encoding="utf-8-sig"))
TEMA_KAYNAK = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes") / f"{TEMA}.json"


# ---------------------------------------------------------------- PBIR parçaları
def sabit(deger):
    """Biçim özelliği için sabit değer: metin, sayı veya doğru/yanlış."""
    v = ("true" if deger else "false") if isinstance(deger, bool) else f"{deger}D" if isinstance(deger, (int, float)) else f"'{deger}'"
    return {"expr": {"Literal": {"Value": v}}}


def nesne(secici=None, **ozellikler):
    """secici: durum adı (ör. "default") veya hazır seçici. Sözlük olarak verilen değerler (renk, ölçü) olduğu gibi yazılır."""
    o = {"properties": {k: v if isinstance(v, dict) else sabit(v) for k, v in ozellikler.items()}}
    return [o | ({"selector": secici if isinstance(secici, dict) else {"id": secici}} if secici else {})]


def veri_rengi(sira):
    """Temadaki veri renklerinden biri (0: gerçekleşen, 1: bütçe, 2: önceki yıl, 3-5: teknolojiler ...)."""
    return {"solid": {"color": {"expr": {"ThemeDataColor": {"ColorId": sira + 2, "Percent": 0}}}}}


GERCEK, BUTCE, ONCEKI, RUZGAR, GUNES, HIDRO, _, _, KRITIK, BILGI = range(10)  # temadaki dataColors sırası


def alan(tablo, ad, olcu=False, gorunen=None):
    a = {"field": {"Measure" if olcu else "Column": {"Expression": {"SourceRef": {"Entity": tablo}}, "Property": ad}},
         "queryRef": f"{tablo}.{ad}", "nativeQueryRef": ad}
    return a | ({"displayName": gorunen} if gorunen else {}) | ({} if olcu else {"active": True})


def yer(kutu):
    return kutu["x"], kutu["y"], kutu["genislik"], kutu["yukseklik"]


def zemin_adi(sayfa_id):
    return f"zemin_{sayfa_id}.svg"


ZEMINLER = {zemin_adi(k): s["zemin"] for k, s in YERLESIM["sayfalar"].items()}


def olcu(ad):
    return alan("Ölçüler", ad, olcu=True)


def sutun(alan_adi, gorunen=None):
    """"Tablo[Sütun]" yazımından alan üretir."""
    tablo, ad = alan_adi[:-1].split("[", 1)
    return alan(tablo, ad, gorunen=gorunen)


def gorsel(ad, tur, yer, roller, nesneler=None, baslik=None, sira=0, sirala=None, ipucu=None, suzgec=None, parametre=None):
    """sirala: (alan, "Ascending" veya "Descending"); ipucu: ipucu sayfasının adı; suzgec: değeri 1 olması gereken ölçü;
    parametre: (rol, alan parametresinin sütunu); rolün alanlarını dilimleyici seçer."""
    x, y, w, h = yer
    v = {"visualType": tur, "drillFilterOtherVisuals": True}
    if roller:
        v["query"] = {"queryState": {r: {"projections": p} for r, p in roller.items()}}
    if parametre:
        rol, a = parametre
        v["query"]["queryState"][rol]["fieldParameters"] = [{"parameterExpr": a["field"], "index": 0, "length": len(roller[rol])}]
    if nesneler:
        v["objects"] = nesneler
    if sirala:
        v["query"]["sortDefinition"] = {"sort": [{"field": sirala[0]["field"], "direction": sirala[1]}], "isDefaultSort": False}
    kap = {"title": nesne(show=True, text=baslik)} if baslik else {}
    if ipucu:
        kap["visualTooltip"] = nesne(show=True, type="Canvas", section=ipucu)
    if kap:
        v["visualContainerObjects"] = kap
    g = {"$schema": PBIR + "visualContainer/2.14.0/schema.json", "name": ad,
         "position": {"x": x, "y": y, "z": sira * 1000, "width": w, "height": h, "tabOrder": sira * 1000}, "visual": v}
    if suzgec:
        sol = {"Measure": {"Expression": {"SourceRef": {"Source": "o"}}, "Property": suzgec}}
        g["filterConfig"] = {"filters": [{"name": f"{ad}Suzgeci", "field": olcu(suzgec)["field"], "type": "Advanced", "howCreated": "User", "filter": {
            "Version": 2, "From": [{"Name": "o", "Entity": "Ölçüler", "Type": 0}],
            "Where": [{"Condition": {"Comparison": {"ComparisonKind": 0, "Left": sol, "Right": {"Literal": {"Value": "1L"}}}}}]}}]}
    return g


def metin_kutusu(ad, yer, satirlar, sira=0):
    """satirlar: (metin, punto, temadaki renk adı, kalın mı)"""
    p = [{"textRuns": [{"value": m, "textStyle": {"fontFamily": "Segoe UI Semibold" if kalin else "Segoe UI", "fontSize": f"{pt}pt", "color": TEMA_RENK[renk]}}]}
         for m, pt, renk, kalin in satirlar]
    return gorsel(ad, "textbox", yer, {}, {"general": [{"properties": {"paragraphs": p}}]}, sira=sira)


def svg_gorseli(ad, yer, olcu_adi, aciklama, sira=0):
    """Ölçünün döndürdüğü SVG'yi gösteren görüntü görseli. aciklama: ekran okuyucular için alternatif metin."""
    g = gorsel(ad, "image", yer, {}, {"image": [{"properties": {
        "sourceType": sabit("imageData"), "sourceField": {"expr": olcu(olcu_adi)["field"]}, "fit": sabit("Fit")}}]}, sira=sira)
    g["visual"]["visualContainerObjects"] = {"general": nesne(altText=aciklama)}
    return g


def secim(tablo, sutun, deger):
    """Dilimleyicide seçili değerin süzgeci (tam sayı veya metin)."""
    ifade = {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": sutun}}
    return [{"properties": {"filter": {"filter": {
        "Version": 2, "From": [{"Name": "t", "Entity": tablo, "Type": 0}],
        "Where": [{"Condition": {"In": {"Expressions": [ifade], "Values": [[{"Literal": {"Value": f"'{deger}'" if isinstance(deger, str) else f"{deger}L"}}]]}}}]}}}}]


def dilimleyici(ad, yer, tablo, sutun, gorunen, secili=None, sira=0, dugme=False, esitle=False):
    """Açılır veya düğme dilimleyici. secili: açılışta seçili değer (tam sayı veya metin); esitle: sayfalar arasında alan ve filtre eşitlenir."""
    o = {} if dugme else {"data": nesne(mode="Dropdown")}
    if secili is not None:
        o["general"] = secim(tablo, sutun, secili)
    g = gorsel(ad, "advancedSlicerVisual" if dugme else "slicer", yer, {"Values": [alan(tablo, sutun, gorunen=gorunen)]}, o,
               baslik=gorunen if dugme else None, sira=sira)
    if esitle:
        g["visual"]["syncGroup"] = {"groupName": gorunen, "fieldChanges": True, "filterChanges": True}
    return g


DURUMLAR = ("default", "hover", "selected", "disabled")  # düğme durumları; "selected": basılı


def dugme(ad, yer, metin, eylem, sira=0, **hedef):
    """Metni her durumda görünen düğme. eylem: "Back", "PageNavigation" veya "Bookmark"; hedef: navigationSection (sayfa) veya bookmark (yer işareti) adı."""
    g = gorsel(ad, "actionButton", yer, {}, {"icon": nesne(show=False), "text": [x for d in DURUMLAR for x in nesne(d, show=True, text=metin)]}, sira=sira)
    g["visual"]["visualContainerObjects"] = {"visualLink": nesne(show=True, type=eylem, **hedef)}
    return g


def gezinti_dugmesi(oge, etkin, sira):
    """Raydaki sayfa simgesinin üzerindeki şeffaf düğme; sayfa adını yazar ve sayfaya gider.
    Power BI'da "selected" basılı durumdur, etkin sayfayı göstermez; etkin sayfanın görünümü bütün durumlara yazılır."""
    ad, renk = YERLESIM["sayfalar"][oge["sayfa"]]["ad"], lambda k: {"solid": {"color": sabit(TEMA_RENK[k])}}
    bos = {"topMargin": ray_simge_ustu(ad) + 30, "bottomMargin": 0, "leftMargin": 0, "rightMargin": 0}
    x, y, w, h = yer(oge)
    g = dugme("git" + oge["sayfa"][0].upper() + oge["sayfa"][1:], (x + 8, y, w - 16, h), ad, "PageNavigation", sira, navigationSection=oge["sayfa"])
    metin, dolgu, cerceve = [], [], []
    for d in DURUMLAR:
        parlak = etkin or d in ("hover", "selected")
        metin += nesne(d, show=True, text=ad, fontSize=10, fontFamily="Segoe UI Semibold" if etkin else "Segoe UI", verticalAlignment="top",
                       fontColor=renk("foreground" if parlak else "foregroundNeutralTertiary"), **bos)
        # Simge zeminde durduğu için dolgu hep saydamdır; yalnızca üzerine gelince ince bir perde görünür
        dolgu += nesne(d, show=True, fillColor=renk("foreground"), transparency=94) if d == "hover" and not etkin else nesne(d, show=False)
        cerceve += nesne(d, show=False)
    g["visual"]["objects"] |= {"text": metin, "fill": dolgu, "outline": cerceve}
    return g


# ---------------------------------------------------------------- Yerleşik görsellerin içeriği
def seriler(stiller):
    """stiller: {ölçü: (renk sırası, çizgi biçimi)}; çizgi biçimi boşsa seri sütundur."""
    s = {"dataPoint": [], "lineStyles": []}
    for ad, (renk, cizgi) in stiller.items():
        secici = {"metadata": olcu(ad)["queryRef"]}
        s["dataPoint"] += nesne(secici, fill=veri_rengi(renk))
        s["lineStyles"] += nesne(secici, **cizgi) if cizgi else []
    return s


KESIKLI, INCE = {"lineStyle": "dashed", "strokeWidth": 2}, {"lineStyle": "solid", "strokeWidth": 1.5}
MN = {"labelDisplayUnits": 1000000, "labelPrecision": 1}


def esik_cizgisi(eksen, deger, ad, renk):
    return {eksen: nesne("1", show=True, value=deger, displayName=ad, lineColor=veri_rengi(renk), transparency=0, style="dashed", width=1,
                         position="back", dataLabelShow=True, dataLabelText="Name", dataLabelColor=veri_rengi(renk))}


def tablo(kolonlar, sirala, toplam=False, **ek):
    """kolonlar: (alan, genişlik, sütun biçimi veya None). SVG hücreleri görüntü olarak çizilir."""
    n = {"grid": nesne(imageWidth=HUCRE[0], imageHeight=HUCRE[1]), "columnHeaders": nesne(autoSizeColumnWidth=False), "total": nesne(totals=toplam),
         "columnWidth": [x for a, w, _ in kolonlar for x in nesne({"metadata": a["queryRef"]}, value=w)]}
    bicim = [x for a, _, b in kolonlar if b for x in nesne({"metadata": a["queryRef"]}, **b)]
    # Tabloda "active" işareti olmamalıdır; olursa Power BI yalnızca işaretli alanları sorgular ve ölçüler boş kalır
    alanlar = [{k: v for k, v in a.items() if k != "active"} for a, _, _ in kolonlar]
    return {"roller": {"Values": alanlar}, "nesneler": n | ({"columnFormatting": bicim} if bicim else {}), "sirala": sirala} | ek


def adli(ad, gorunen):
    return olcu(ad) | {"displayName": gorunen}


HER_DEGER = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "highlightMatching": 1}
SANTRAL, BILESEN, YIL_AY = (sutun(x) for x in ("Santral[Santral]", "Bileşen[Bileşen]", "Tarih[Yıl Ay]"))
ORAN, KAYIP, NET, P50, P90, P10 = ("Bütçe Gerçekleşme %", "Arıza Gelir Kaybı (€)", "Net Üretim (GWh)", "P50 Bütçe Üretim (GWh)", "P90 Bütçe Üretim (GWh)", "P10 Bütçe Üretim (GWh)")
METRIKLER = [olcu(o) | {"displayName": a} for a, o in METRIK]
OLAY_BASI = sutun("Olay[Olay Başlangıcı]", "Başlangıç")


def olay_sutunlari(santral):
    """Olay tablolarının ortak sütunları; santral: santral sütunu gösterilsin mi (Operasyon) yoksa sayfa zaten tek santral mi (Santral Profili)."""
    en = [90, 130, 140, 124, 52, 56, 80] if santral else [104, 180, 260, 150, 80, 90, 140]
    s = [sutun("Olay[Olay No]"), sutun("Olay[Olay Türü]", "Tür"), BILESEN, OLAY_BASI, sutun("Olay[Süre (saat)]", "Süre (sa)"), sutun("Olay[Durum]"), adli("Olay Gelir Kaybı (€)", "Gelir kaybı")]
    s = [(a, w, None) for a, w in zip(s, en)]
    return [s[0], (SANTRAL, 180, None), *s[1:], (adli("Olay Onarım Maliyeti (€)", "Onarım"), 76, None)] if santral else s


def yerlesik():
    """Kart kimliği -> yerleşik görselin rolleri, biçimi, sıralaması, araç ipucu ve süzgeci. Tür, ad ve konum yerlesim.json'dan gelir."""
    gelir = olcu("Gelir")
    band = {"errorRange": {"kind": "ErrorRange", "explicit": {"isRelative": sabit(False), "upperBound": {"expr": olcu(P10)["field"]}, "lowerBound": {"expr": olcu(P90)["field"]}}}}
    p50 = {"metadata": olcu(P50)["queryRef"]}
    pareto = {"metadata": olcu(KAYIP)["queryRef"]}
    teknoloji = sutun("Teknoloji[Teknoloji]")
    return {
        "aylikGelir": dict(roller={"Category": [sutun("Tarih[Ay Kısa]")], "Y": [gelir], "Y2": [olcu("Bütçe Gelir"), olcu("Önceki Yıl Gelir")]},
                           nesneler=seriler({"Gelir": (GERCEK, None), "Bütçe Gelir": (BUTCE, KESIKLI), "Önceki Yıl Gelir": (ONCEKI, INCE)})
                           | {"valueAxis": nesne(start=0, secStart=0, secShow=False)}, ipucu="ipucuAy"),
        # Satırlar seçilen metrikler, sütunlar zaman görünümleri
        "metrikMatrisi": dict(roller={"Columns": [sutun("Zaman görünümü[Zaman görünümü]")], "Values": METRIKLER},
                              nesneler={"values": nesne(valuesOnRow=True), "subTotals": nesne(columnSubtotals=False, rowSubtotals=False), "grid": nesne(rowPadding=1)},
                              parametre=("Values", sutun("Metrik[Metrik]"))),
        # P50 çevresindeki bant P90–P10 aralığıdır; sınırları ince çizgiyle de gösterilir
        "uretimTrendi": dict(roller={"Category": [YIL_AY], "Y": [olcu(NET), olcu(P50), olcu(P90), olcu(P10)]},
                             nesneler=seriler({NET: (GERCEK, {"strokeWidth": 2.5}), P50: (BUTCE, KESIKLI), P90: (ONCEKI, {"lineStyle": "dotted", "strokeWidth": 1}), P10: (ONCEKI, {"lineStyle": "dotted", "strokeWidth": 1})})
                             | {"error": nesne(HER_DEGER | p50, **band) + nesne(p50, enabled=True, barShow=False, markerShow=False, shadeShow=True, shadeBandStyle="fill",
                                                                                shadeMatchSeriesColor=True, shadeTransparency=85, labelShow=False, tooltipShow=False)}, ipucu="ipucuAy"),
        "santralSiralamasi": tablo([(SANTRAL, 240, None), (gelir, 76, MN), (adli("Bütçe Sapması (€)", "Sapma"), 76, MN), (adli(ORAN, "Gerçekleşme"), 88, None),
                                    (adli("SVG Hücre Bütçe Gerçekleşme", "Bütçeye göre"), 136, None)], (olcu("Bütçe Sapması (€)"), "Ascending"), ipucu="ipucuSantral"),
        "ulkeKarnesi": tablo([(sutun("Ülke[Ülke]"), 118, None), (gelir, 72, MN), (adli("SVG Hücre Trend", "Aylık gelir"), 132, None), (adli(ORAN, "Gerçekleşme"), 84, None),
                              (adli("SVG Hücre Bütçe Gerçekleşme", "Bütçeye göre"), 132, None), (adli("Kısıt Kaybı %", "Kısıt kaybı"), 50, None), (adli("Kaynak Sapması %", "Kaynak sapması"), 62, None)], (olcu(ORAN), "Ascending"), ipucu="ipucuKpi"),
        "fiyatYakalama": dict(roller={"Category": [sutun("Pazar[Pazar]")], "Y": [olcu("Fiyat Yakalama %")]},
                              nesneler=seriler({"Fiyat Yakalama %": (GERCEK, None)}) | {"labels": nesne(show=True)} | esik_cizgisi("y1AxisReferenceLine", 1, "Pazar ortalaması", BUTCE),
                              sirala=(olcu("Fiyat Yakalama %"), "Descending"), ipucu="ipucuKpi"),
        "kisitTrendi": dict(roller={"Category": [YIL_AY], "Y": [olcu("Kısıt Kaybı %"), olcu("Bütçe Kısıt Kaybı %")]},
                            nesneler=seriler({"Kısıt Kaybı %": (GERCEK, {"strokeWidth": 2}), "Bütçe Kısıt Kaybı %": (BUTCE, KESIKLI)}), ipucu="ipucuAy"),
        # Kümülatif pay ikinci eksenle değil, etiketin yanında ve ipucunda verilir
        "bilesenPareto": dict(roller={"Category": [BILESEN], "Y": [olcu(KAYIP)], "Tooltips": [olcu("Arıza Kaybı Kümülatif Payı %"), olcu("Plansız Arıza Adedi")]},
                              nesneler=seriler({KAYIP: (GERCEK, None)}) | {"categoryAxis": nesne(preferredCategoryWidth=18), "labels":
                                  nesne(show=True, **MN) + nesne(pareto, enableDetailDataLabel=True, detailContentType="Custom", labelContentLayout="SingleLine")
                                  + nesne(HER_DEGER | pareto, dynamicLabelDetail={"expr": olcu("Arıza Kaybı Kümülatif Payı %")["field"]})},
                              sirala=(olcu(KAYIP), "Descending")),
        "kullanilabilirlikTrendi": dict(roller={"Category": [YIL_AY], "Y": [olcu("Kullanılabilirlik %"), olcu("Kullanılabilirlik Hedefi %")]},
                                        nesneler=seriler({"Kullanılabilirlik %": (GERCEK, {"strokeWidth": 2}), "Kullanılabilirlik Hedefi %": (BUTCE, KESIKLI)}), ipucu="ipucuAy"),
        "olayTablosu": tablo(olay_sutunlari(True), (OLAY_BASI, "Descending"), ipucu="ipucuSantral"),
        "siklikOnarim": dict(roller={"Category": [BILESEN], "X": [olcu("Plansız Arıza Adedi")], "Y": [adli("Ortalama Onarım Süresi (MTTR)", "Onarım süresi (saat)")], "Size": [olcu(KAYIP)]},
                             nesneler={"dataPoint": nesne(fill=veri_rengi(GERCEK)), "categoryLabels": nesne(show=True), "legend": nesne(show=False)}),
        "riskGelir": dict(roller={"Category": [SANTRAL], "Series": [teknoloji], "X": [olcu("Risk Skoru")], "Y": [gelir], "Size": [olcu("Geri Kazanılabilir Gelir (€)")]},
                          nesneler={"dataPoint": [x for ad, r in (("Rüzgâr", RUZGAR), ("Güneş", GUNES), ("Hidro (nehir tipi)", HIDRO)) for x in nesne(
                              {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": teknoloji["field"], "Right": {"Literal": {"Value": f"'{ad}'"}}}}}]}, fill=veri_rengi(r))]}
                          | esik_cizgisi("xAxisReferenceLine", KRITIK_RISK, f"Kritik eşik ({KRITIK_RISK})", KRITIK), ipucu="ipucuSantral", suzgec="Risk Eşiği Süzgeci"),
        "enRiskliSantraller": tablo([(SANTRAL, 226, None), (adli("Risk Skoru", "Risk"), 48, None), (adli("SVG Hücre Risk", "0–100"), 132, None), (adli("En Düşük Varlık Sağlığı", "En düşük sağlık"), 70, None),
                                     (gelir, 72, MN), (adli("Geri Kazanılabilir Gelir (€)", "Geri kazanılabilir"), 100, MN)], (olcu("Risk Skoru"), "Descending"),
                                    ipucu="ipucuSantral", suzgec="Risk Eşiği Süzgeci"),
        "gunlukUretim": dict(roller={"Category": [sutun("Tarih[Tarih]")], "Y": [olcu("Potansiyel Üretim (GWh)"), olcu(NET), olcu(P50)]},
                             nesneler=seriler({"Potansiyel Üretim (GWh)": (BILGI, {"lineStyle": "solid", "strokeWidth": 1}), NET: (GERCEK, {"strokeWidth": 2}), P50: (BUTCE, KESIKLI)})),
        "kayipDagilimi": dict(roller={"Category": [sutun("Kayıp Türü[Kayıp Türü]")], "Y": [olcu("Kayıp Dağılımı (GWh)")]},
                              nesneler=seriler({"Kayıp Dağılımı (GWh)": (GERCEK, None)}) | {"labels": nesne(show=True)}, sirala=(olcu("Kayıp Dağılımı (GWh)"), "Descending")),
        "olayKaydi": tablo(olay_sutunlari(False), (OLAY_BASI, "Descending")),
    }


# ---------------------------------------------------------------- Sayfalar
ACILIS = {"donem": 2026, "hareket": "Açık"}  # açılıştaki seçimler; diğer dilimleyiciler boştur
ESITLENEN = ("donem", "teknoloji", "ulke", "hareket")  # bulundukları bütün sayfalarda ortak seçim; sayfaya özel dilimleyiciler eşitlenmez


def etkilesimler(sayfa_id, g):
    """Grafik ve tablolar birbirini süzer; SVG görselleri ve dilimleyiciler yalnızca dilimleyicilerden etkilenir."""
    kartlar = YERLESIM["sayfalar"][sayfa_id]["kartlar"]
    veri, svg = ([k["id"] for k in kartlar if (k["tur"] == "svg") == s] for s in (False, True))
    secim = [x["name"] for x in g if x["visual"]["visualType"] in ("slicer", "advancedSlicerVisual")]
    # Zaman görünümü bir hesaplama grubudur; süzgeci yalnızca matrisi etkilemelidir, yoksa bütün ölçülerin dönemi değişir.
    # Matriste bir hücre seçmek de bu süzgeci taşır; bu yüzden matris başka görseli süzmez.
    yalniz_matris = [d for d in ("metrik", "zamanGorunumu") if d in secim]
    e = [(k, h, "NoFilter") for k in yalniz_matris for h in secim + veri + svg if h not in (k, "metrikMatrisi")]
    e += [(k, h, "NoFilter" if k == "metrikMatrisi" else "DataFilter") for k in veri for h in veri if h != k]
    e += [(k, h, "NoFilter") for k in veri for h in secim + svg]
    return [{"source": k, "target": h, "type": t} for k, h, t in e]


def varsayilan_adi(sayfa_id):
    return "varsayilan" + sayfa_id[0].upper() + sayfa_id[1:]


def ana_sayfa(sayfa_id):
    """Yerleşimdeki bir sayfa: zemin, sayfa adı, iş sorusu, dilimleyiciler, düğmeler ve kartların görselleri."""
    s, t, b = YERLESIM["sayfalar"][sayfa_id], YERLESIM["tuval"], YERLESIM["baslik"]["bilesenler"]
    resim = {"image": {"name": sabit(zemin_adi(sayfa_id)), "scaling": sabit("Fit"),
                       "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": zemin_adi(sayfa_id)}}}}}
    sayfa = {"$schema": PBIR + "page/2.1.0/schema.json", "name": sayfa_id, "displayName": s["ad"], "displayOption": "FitToPage",
             "height": t["yukseklik"], "width": t["genislik"],
             "objects": {"background": [{"properties": {"image": resim, "transparency": sabit(0)}}]}}
    if s["gizli"]:
        sayfa["visibility"] = "HiddenInViewMode"
    g = [metin_kutusu("sayfaAdi", yer(b["sayfaAdi"]), [(s["ad"], 20, "foreground", True), (s["soru"], 11, "foregroundNeutralSecondary", False)])]
    for x in [*({"id": i} | b[i] for i in s["baslik"]), *s["ozelDilimleyiciler"], {"id": "hareket", "alan": "Hareket[Hareket]"} | b["hareket"]]:
        if x.get("gorselTuru") == "actionButton":
            eylem = {"eylem": "Back"} if x["id"] == "geri" else {"eylem": "Bookmark", "bookmark": varsayilan_adi(sayfa_id)}
            g.append(dugme(x["id"], yer(x), x["ad"], sira=len(g), **eylem))
        else:
            tablo_adi, ad = x["alan"][:-1].split("[", 1)
            g.append(dilimleyici(x["id"], yer(x), tablo_adi, ad, x["ad"], secili=ACILIS.get(x["id"]), sira=len(g), dugme=x["id"] == "donem",
                                 esitle=x["id"] in ESITLENEN))
    hazir, svg = yerlesik(), {k: x for x in BILESENLER for k in x["kartlar"]}
    for k in s["kartlar"]:
        if k["tur"] == "svg":  # SVG kendi iç boşluğunu taşır, kartın tamamını kaplar
            g.append(svg_gorseli(k["id"], yer(k), svg[k["id"]]["olcu"], svg[k["id"]]["aciklama"], sira=len(g)))
        else:
            g.append(gorsel(k["id"], k["gorselTuru"], yer(k["gorsel"]), baslik=k["ad"], sira=len(g), **hazir[k["id"]]))
    for o in YERLESIM["gezinti"]["ogeler"]:
        g.append(gezinti_dugmesi(o, o["sayfa"] == sayfa_id, sira=len(g)))
    sayfa["visualInteractions"] = etkilesimler(sayfa_id, g)
    return sayfa, g


def santral_profili():
    """Detaylandırma hedefi: Santral alanı. Yalnızca santral taşınır; dönem, eşitlenen Dönem dilimleyicisinden gelir."""
    sayfa, g = ana_sayfa("santralProfili")
    suzgec = {"name": "santralSuzgeci", "field": SANTRAL["field"], "type": "Categorical", "howCreated": "Drillthrough"}
    sayfa |= {"type": "Drillthrough", "filterConfig": {"filters": [suzgec]},
              "pageBinding": {"name": "santralProfiliBaglantisi", "type": "Drillthrough", "referenceScope": "Default", "acceptsFilterContext": "None",
                              "parameters": [{"name": "santralParametresi", "boundFilter": suzgec["name"], "fieldExpr": SANTRAL["field"]}]}}
    return sayfa, g


def ipucu_sayfasi(ad):
    """Rapor sayfası ipucu: sayfanın tamamını kaplayan tek SVG bileşeni."""
    t = YERLESIM["ipuclari"][ad]
    x = next(x for x in BILESENLER if ad in x["kartlar"])
    zemin = {"solid": {"color": sabit(TEMA_RENK["backgroundNeutral"])}}
    sayfa = {"$schema": PBIR + "page/2.1.0/schema.json", "name": ad, "displayName": t["ad"], "displayOption": "ActualSize",
             "height": t["yukseklik"], "width": t["genislik"], "type": "Tooltip", "visibility": "HiddenInViewMode",
             "pageBinding": {"name": f"{ad}Baglantisi", "type": "Tooltip", "parameters": []},
             "objects": {"background": nesne(color=zemin, transparency=0)}}
    return sayfa, [svg_gorseli("icerik", (0, 0, t["genislik"], t["yukseklik"]), x["olcu"], x["aciklama"])]


OZEL = {"santralProfili": santral_profili}
SAYFALAR = [*(OZEL.get(k) or partial(ana_sayfa, k) for k in YERLESIM["sayfalar"]), *(partial(ipucu_sayfasi, k) for k in YERLESIM["ipuclari"])]


# ---------------------------------------------------------------- Yer işaretleri
# (grup, görünen ad, [(ad, görünen ad, sayfa, dilimleyici seçimleri)]); belirtilmeyen dilimleyicilerin seçimi temizlenir
YER_ISARETLERI = [
    ("grupVarsayilan", "Varsayılan görünümler", [(varsayilan_adi(o["sayfa"]), f"Varsayılan · {YERLESIM['sayfalar'][o['sayfa']]['ad']}", o["sayfa"], ACILIS)
                                                  for o in YERLESIM["gezinti"]["ogeler"]]),
    ("grupAnaliz", "Analizler", [("analizKritikSantraller", f"Kritik santraller (risk ≥ {KRITIK_RISK})", "riskFirsat", ACILIS | {"riskEsigi": KRITIK_RISK}),
                                 ("analizTamYil2025", "2025 tam yıl", "komutaMerkezi", ACILIS | {"donem": 2025})]),
]


def gorsel_durumu(g, deger=None):
    """Bir görselin yer işaretindeki durumu. Power BI durumda yazmayan süzgeç ve sıralamayı sildiği için görselin kendi tanımındakiler yazılır."""
    v = g["visual"]
    q = v.get("query", {})
    birlesen = {"data": v["objects"]["data"]} if v["visualType"] == "slicer" else {}
    if deger is not None:
        a = q["queryState"]["Values"]["projections"][0]["field"]["Column"]
        birlesen["general"] = secim(a["Expression"]["SourceRef"]["Entity"], a["Property"], deger)
    tek = {"visualType": v["visualType"], "objects": {"merge": birlesen} if birlesen else {}}
    if "sortDefinition" in q:
        tek["orderBy"] = [{"Direction": {"Ascending": 1, "Descending": 2}[s["direction"]], "Expression": s["field"]} for s in q["sortDefinition"]["sort"]]
    roller = q.get("queryState", {})
    if etkin := {r: a for r, x in roller.items() if (a := [p["field"] for p in x["projections"] if p.get("active")])}:
        tek["activeProjections"] = etkin
    if parametreler := {r: x["fieldParameters"] for r, x in roller.items() if "fieldParameters" in x}:  # Metrik seçimi temizlenince bütün metrikler görünür
        tek["parameters"] = {r: [{"expr": p["parameterExpr"], "index": p["index"], "length": p["length"]} for p in x] for r, x in parametreler.items()}
        tek["projections"] = {r: [p["field"] for p in roller[r]["projections"]] for r in parametreler}
    durum = {"singleVisual": tek}
    if "filterConfig" in g:  # howCreated 1: User
        durum["filters"] = {"byExpr": [{"name": s["name"], "type": s["type"], "filter": s["filter"], "expression": s["field"], "howCreated": 1}
                                       for s in g["filterConfig"]["filters"]]}
    return durum


def yer_isareti(ad, gorunen, sayfa_id, secimler, gorseller):
    """Hareket dışındaki bütün görsellere uygulanır; böylece Hareket seçimi değişmez. Eşitlenen dilimleyicileri Power BI diğer sayfalara kendisi taşır."""
    durumlar = {g["name"]: gorsel_durumu(g, secimler.get(g["name"])) for g in gorseller}
    return {"$schema": PBIR + "bookmark/2.1.0/schema.json", "displayName": gorunen, "name": ad,
            "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": [n for n in durumlar if n != "hareket"]},
            # Sürüm Power BI'ın kullandığı en düşük değerdir; alan parametresi 1.11 gerektirir
            "explorationState": {"version": "1.11" if any("parameters" in d["singleVisual"] for d in durumlar.values()) else "1.0",
                                 "activeSection": sayfa_id, "sections": {sayfa_id: {"visualContainers": durumlar}}}}


# ---------------------------------------------------------------- Dosyalar
def platform(tur):
    return {"$schema": SEMA + "gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": tur, "displayName": "AltaveraPulse"},
            "config": {"version": "2.0", "logicalId": str(uuid.uuid5(AD_ALANI, f"platform/{tur}"))}}


def dosyalar():
    """Rapor\\ altındaki dosyaları {göreli yol: nesne} olarak döndürür (TMDL hariç; SVG dosyaları metindir)."""
    r, d = "AltaveraPulse.Report", {}
    d["AltaveraPulse.pbip"] = {"$schema": SEMA + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                               "artifacts": [{"report": {"path": r}}], "settings": {"enableAutoRecovery": True}}
    d["AltaveraPulse.SemanticModel/definition.pbism"] = {
        "$schema": SEMA + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}}
    d["AltaveraPulse.SemanticModel/.platform"] = platform("SemanticModel")
    d[f"{r}/.platform"] = platform("Report")
    d[f"{r}/definition.pbir"] = {"$schema": SEMA + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                                 "datasetReference": {"byPath": {"path": "../AltaveraPulse.SemanticModel"}}}
    d[f"{r}/definition/version.json"] = {"$schema": PBIR + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"}
    d[f"{r}/definition/report.json"] = {
        "$schema": PBIR + "report/3.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": TEMA, "type": "SharedResources",
                                          "reportVersionAtImport": TEMA_SURUMU},
                            "customTheme": {"name": TEMA_DOSYASI, "type": "RegisteredResources", "reportVersionAtImport": TEMA_SURUMU}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                              "items": [{"name": TEMA, "path": f"BaseThemes/{TEMA}.json", "type": "BaseTheme"}]},
                             {"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": TEMA_DOSYASI, "path": TEMA_DOSYASI, "type": "CustomTheme"},
                                        *({"name": z, "path": z, "type": "Image"} for z in ZEMINLER)]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}
    d[f"{r}/StaticResources/SharedResources/BaseThemes/{TEMA}.json"] = json.loads(TEMA_KAYNAK.read_text(encoding="utf-8-sig"))
    kayitli = f"{r}/StaticResources/RegisteredResources"
    d[f"{kayitli}/{TEMA_DOSYASI}"] = json.loads((TASARIM / TEMA_DOSYASI).read_text(encoding="utf-8-sig"))
    for z, kaynak in ZEMINLER.items():
        d[f"{kayitli}/{z}"] = (TASARIM / kaynak).read_text(encoding="utf-8")
    sayfalar = {}
    for f in SAYFALAR:
        sayfa, gorseller = f()
        sayfalar[sayfa["name"]] = gorseller
        kok = f"{r}/definition/pages/{sayfa['name']}"
        d[f"{kok}/page.json"] = sayfa
        for g in gorseller:
            d[f"{kok}/visuals/{g['name']}/visual.json"] = g
    d[f"{r}/definition/pages/pages.json"] = {"$schema": PBIR + "pagesMetadata/1.1.0/schema.json", "pageOrder": [*sayfalar], "activePageName": next(iter(sayfalar))}
    isaretler = f"{r}/definition/bookmarks"
    for *_, icerik in YER_ISARETLERI:
        for ad, gorunen, sayfa_id, secimler in icerik:
            d[f"{isaretler}/{ad}.bookmark.json"] = yer_isareti(ad, gorunen, sayfa_id, secimler, sayfalar[sayfa_id])
    d[f"{isaretler}/bookmarks.json"] = {"$schema": PBIR + "bookmarksMetadata/1.0.0/schema.json",
                                        "items": [{"name": g, "displayName": a, "children": [x[0] for x in icerik]} for g, a, icerik in YER_ISARETLERI]}
    return d


def oku(yol):
    if not yol.exists():
        return None
    m = yol.read_text(encoding="utf-8-sig")
    return m if yol.suffix == ".svg" else json.loads(m)


def metne(n):
    return n if isinstance(n, str) else json.dumps(n, ensure_ascii=False, indent=2) + "\n"


def main():
    if powerbi_acik():
        sys.exit("Power BI Desktop açık. Kapatıp yeniden çalıştırın; Rapor\\ altındaki dosyalar değiştirilmedi.")
    yeni, korunan = dosyalar(), []
    if (RAPOR / "AltaveraPulse.Report").exists() and not TABAN.exists():
        sys.exit("Kodlar\\.taban\\rapor yok; elle yapılan değişiklikler ayırt edilemediği için rapor yazılmadı.")
    for yol, n in yeni.items():
        disk, taban = oku(RAPOR / yol), oku(TABAN / yol)
        if disk is None and taban is not None:
            korunan.append(f"silinmiş, geri eklenmedi: {yol}")
            continue
        if disk is not None:
            sonuc, k = json_birlestir(taban, disk, n)
            if yol.endswith("pages.json"):  # elle değişen sayfa sırasına yeni sayfalar eklenir
                eski = (taban or {}).get("pageOrder", [])
                sonuc["pageOrder"] = [*sonuc["pageOrder"], *(s for s in n["pageOrder"] if s not in sonuc["pageOrder"] and s not in eski)]
            korunan += [f"{yol} {x}" for x in k]
            n = sonuc
        if n != disk:
            yaz(RAPOR / yol, metne(n))
    # Betiğin artık üretmediği dosyalar, elle değiştirilmediyse kaldırılır
    for t in (TABAN.rglob("*") if TABAN.exists() else []):
        yol = t.relative_to(TABAN).as_posix()
        if t.is_file() and yol not in yeni and oku(RAPOR / yol) == oku(t):
            (RAPOR / yol).unlink(missing_ok=True)
            for k in (RAPOR / yol).parents:  # boş kalan sayfa ve görsel klasörleri
                if k == RAPOR or not k.exists() or any(k.iterdir()):
                    break
                k.rmdir()
    shutil.rmtree(TABAN, ignore_errors=True)
    for yol, n in yeni.items():
        yaz(TABAN / yol, metne(n))
    print(f"TAMAM {len(SAYFALAR)} sayfa, {sum('/visuals/' in y for y in yeni)} görsel, {sum(y.endswith('.bookmark.json') for y in yeni)} yer işareti, {len(yeni)} dosya")
    print("Elle yapılan ve korunan değişiklikler:\n  " + "\n  ".join(korunan) if korunan else "Elle yapılmış değişiklik yok.")


if __name__ == "__main__":
    main()
