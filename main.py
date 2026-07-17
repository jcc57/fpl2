# FPL Schnittstelle Demo
#
import logging
import unicodedata
import os
import re
import xmltodict

from hHh import Version, HaushaltsObjekt, Epl, Kap, Tgr, Titel, Vermerk, Erl, VermerkObjekt, VermerkTitel # , VermerkTitel
import fplConst
from fpl2util import Const
from fpl2CSV import Fpl2CSV
#from main2 import anzTitelOut

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
basedir = os.path.dirname(__file__)
logger.info(f"{basedir=}")

vermerkologieDict = {}
erlaeuterungDict = {}
titelDict = {}
nonTitelDict = {}
vermerkADict = {}
outList = []
titelInList = []
ansatzList = []

def extractTitel(paraTitel, ref=None):
    # einzelner oder Liste der Titel
    listTitel = getAsList(paraTitel)
    for item in listTitel:
        #logger.info(f" -- Titel={item}")
        # -- Titel mit Attributen
        adr = item.get("@adr")
        epl = item.get("@epl")
        kap = item.get("@kap")
        tgr = item.get("@tgr")
        funktion = item["funktion"]
        flexibilisiert = item.get("@flexibilisiert")
        bereichsausnahme = item.get("@bereichsausnahme")
        if bereichsausnahme is None:
            bereichsausnahme = "nein"
        ea = item.get("@ea")
        ###
        titelInList.append(adr) # Abstimmung
        titelRef = Titel(adr,tgr=tgr,ref=ref)
        titelRef.setBereichskennzeichen(bereichsausnahme)
        titelRef.setFunktion(funktion)
        titelRef.setFlexKennzeichen(flexibilisiert)
        ###
        # -  zweck
        tmp = getAsList(item["zweck"]["text"])
        #logger.info(f"Beginn Titel: {adr} {tgr=}" )
        tmpZweck = ""
        for ele in tmp: #120168423 in 2024 lässt grüßen
            if isinstance(ele, str):
                tmpZweck = tmpZweck + ele
            elif isinstance(ele,dict):
                tmpZweck = tmpZweck + ele["#text"]
            else:
                Const.protokoll(f"Zweckbestimmung Titel {adr}",f"keine ermittelt",f"keine aus zeile {tmp} in {ele} ermittelt")
        zweck = cleanText(tmpZweck)
        ###
        titelRef.setZweck(zweck)
        ###
        # -- Beträge Einnahmen Ausgaben
        betragEinnahme =""
        betragAusgabe = ""
        betraege = item.get("betraege")
        betragSollDict = betraege.get("entwurf")
        #betragIstDict = betraege.get("ist") # brauchen wir aktuell nicht
        betragRestDict = betraege.get("rest")
        # -- Betrag Soll
        if betragSollDict is not None:
            tmp  = betragSollDict.get("@wert")
            # Abstimmung hier
            tmp1 = cleanText(tmp)
            betragCheck = tmp1.strip().replace(" ", "").replace("-", "")
            vz = 1
            if tmp1[0:1] == "-":
                #logger.info(f"Vorzeichen negativ...")
                vz = -1
            if betragCheck.isdigit():
                abstimmbetrag = int(betragCheck) * vz
                if ea == "e":
                    if kap > "88":
                        ansatzList[14] += abstimmbetrag
                    else:
                        ansatzList[16] += abstimmbetrag
                        ansatzList[0] += abstimmbetrag

                    ansatzList[10] += abstimmbetrag
                    betragEinnahme = tmp1
                    ###
                    titelRef.setBetrag("E",abstimmbetrag)
                    betragAusgabe = 0
                elif ea == "a":
                    if kap > "88":
                        ansatzList[15] += abstimmbetrag
                    else:
                        ansatzList[17] += abstimmbetrag
                        ansatzList[1] += abstimmbetrag

                    ansatzList[11] += abstimmbetrag
                    betragEinnahme = 0
                    betragAusgabe = tmp1
                    #titelRef.setbetragA(betragAusgabe)
                    titelRef.setBetrag("A",abstimmbetrag)
                else:
                    Const.protokoll("Titel EA Kennzeichen",f"{ea} nicht e/a ...", f"Betrag nicht zugeordnet - ggf. Abstimmfehler")
            else:
                Const.protokoll("Titel Betrag nicht Ziffern",f"Titel {adr}",f"Werte aus {tmp}, aufbereitet {betragCheck}")
        else:
            betragEinnahme = "0"
            betragAusgabe = "0"

        #  -- Beträge Reste, kann man nehmen
        betragRest = ""
        if betragRestDict is not None:
            if isinstance(betragRestDict, dict):
                betragRest = betragRestDict.get("@wert")
            elif isinstance(betragRestDict, str):
                betragRest = betragRestDict
        else:        #
            betragRest = "-"
        titelRef.betragR = betragRest

        # --  ve
        veListe = item.get("ve")
        if isinstance(veListe, list):
            pass
        elif veListe is None:
            pass
        else:
            veListe2 = getStuff(veListe,a="zeile")
            zeileDaten = False
            for ele in veListe2:
                #logger.info(f"... ve {type(ele)} {ele=}")
                if ele["text"] == "davon fällig:":
                    zeileDaten = True
                    continue
                if zeileDaten:
                    tmpa = ele["text"]["#text"]
                    jahr = tmpa.replace("im Haushaltsjahr ", "").replace(" bis zu", "")
                    betrag = ele["betrag"]["@wert"]
                    #veListOut.append([jahr, betrag])
                    ###
                    titelRef.addVE(jahr,betrag)
                    ###
                    if len(jahr) > 4:
                        #logger.info(f"... ve künftigeJahre {jahr} {betrag} {tmpa=}")
                        pass # hier kann auch das Jahr anders gesetzt werden

            #logger.info(f"... ve {veListOut=}")

        # -- Vermerke, update im Vermerk
        vermerkOut = extractVermerk(item,"T", ref=titelRef)

        # -- erläuterung normal 2 spaltig
        gesamtErl = getStuff(item,a="erlaeuterung",b="edt",c="block")
        erlOut = extractErlaeuterung(gesamtErl, adr, ref=titelRef)

        # -- Erläuterung xx Förderung
        gesamtErl1 = getAsList(getStuff(item,a="erlaeuterung",b="zeliste"))
        erlOut2 = extractErlaeuterung2(gesamtErl1, adr, ref=titelRef)

        # -- Erläuterung mitveranschlagt
        titelMitList = []
        mitveranschlagtListe = getAsList(getStuff(item,a="erlaeuterung",b="tmp",c="block",d="erl-zeile"))
        if mitveranschlagtListe is not None:
            for ele in mitveranschlagtListe:
                eleList = ele.get("spalte")
                if isinstance(eleList, list):
                    titelmv = ""
                    betragmv = ""
                    for ele1 in eleList:
                        if ele1.get("@nr") == "1":
                            titelmv = cleanText(ele1.get("text"))
                        if ele1.get("@nr") == "2":
                            betragmv = ele1.get("text")
                    titelMitList.append([titelmv,betragmv])
            #logger.info(f"... mitveranschlagt {titelMitList=}")
        titelRef.setMitveranschlagt(titelMitList)

        #logger.info(f"---- Titel {adr} {flexibilisiert} {betragEinnahme} {betragAusgabe} {len(vermerkOut)=} {len(erlOut)=} {len(erlOut2)=}")

        if len(vermerkOut) > 0:
            analyseCrossNr2(ref=titelRef)
            if len(erlOut) == 0 and len(erlOut2) == 0:
                #logger.info(f"XX--YY Vermerknr  {vermerkOut=}")
                for j, vermerkZeile in enumerate(vermerkOut):  # je Vermerk
                    if len(vermerkZeile[-4]) > 0:
                        fplConst.proto(titelRef.adr,f"Vermerk ohne Erl {vermerkZeile[8]} ohne Erl",vermerkZeile[10])#
                        logger.info(f"ERL   {vermerkZeile=}")
                        #vermerkOut[j][13].append(["", "ohne Erl", ""])
                        logger.info(f"FXF ERL ohne Erläuterungen - trotz Vermerk {vermerkZeile[10]} Erläuterungen fehlen.. ")
                        logger.info(f"        {vermerkZeile}")
                        ansatzList[6] += 1
                    else:
                        pass

def analyseCrossNr2(ref=None):
    '''
    Zuordnung der Nummern: Vermerk vs Erläuterungen
    '''
    onDeb = False
    #if ref.adr == "050468747":  # eijeijei Tag inausland
    #if ref.adr == "300389460": # Referenz... Titel mit referenzierter Erläuterung
    #if ref.adr == "021211999": # Referenz... Titel mit referenzierter Erläuterung
    if ref.adr == "091581233":
        onDeb = True
        logger.info(f"cross {ref.erlList=}")
    if onDeb:
        logger.info(f"{ref.adr}  Vorab Vermerke hat es {len(ref.vermerkList)} Erläuterungen {len(ref.erlList)} ")
        for xx in ref.erlList:
            logger.info(f"    passend die Erl Nr/Text/Adr  {xx.erlNr} {xx.text} von {xx.adr}")

    for j, vermerkRef in enumerate(ref.vermerkList):  # je Vermerk
        if onDeb:
            logger.info(f"Vermerk j = {j} hat Nr {vermerkRef.getVermerkNr()} Text {vermerkRef.text}")
        if len(ref.text) > 0:
            if len(ref.erlNrSuch) == 0:
                logger.info(f"nur Text ohne Erl ")
                break
        if onDeb:
            logger.info(f"  {ref.adr} {vermerkRef.getVermerkNr()} hat als gefundene Erl-Suchliste  {vermerkRef.erlNrSuch}") # die Suchliste
        for vermerkSuch in vermerkRef.erlNrSuch:  # je SuchNr des Textes der Erläuterung
            treffer = False
            nrVermerkList = vermerkSuch.split(".")
            if onDeb:
                logger.info(f"  Je VErl {vermerkSuch=} der Punktgeteilte... {nrVermerkList=}")
            # -- 1 Suchen
            for i, erlRef in enumerate(ref.erlList):  # jede Zeile der Erläuterung
                nrErlList = erlRef.erlNr.split(".")
                if onDeb:
                    logger.info(f"       Je ErläuterungsNr  {erlRef} fortlaufend hier {i=} deren Punktgeteilte... {nrErlList=}")
                    logger.info(f"               hier die ganze Erläuterung  {erlRef}")
                if len(nrErlList) < len(nrVermerkList):
                    if onDeb:
                        logger.info(f"               Erläuterung Ko, denn es fehlen Punkte... {nrErlList} {nrVermerkList} ")
                    continue  # Vermerk hat mehr Punkte als die Erläuterung, passt nicht
                isOk = True
                for k, vermerkZahl in enumerate(nrVermerkList): # je Zahl im Vermerk
                    vermerkZahl = vermerkZahl.strip().lstrip("0")
                    erlZahl = nrErlList[k].strip().lstrip("0") # Zahl in der Erläuterung
                    if onDeb:
                        logger.info(f"                            Punktgeteit an Nr {k} {vermerkZahl=} in {nrVermerkList=} ")
                        logger.info(f"                            Punktgeteit an Nr {k} {erlZahl=} in {nrErlList=} ")
                    if erlZahl != vermerkZahl:
                        isOk = False
                if isOk:
                    #  - update Vermerk
                    x = vermerkRef.erlDict.get(erlRef.erlNr)
                    if x is not None:
                        Const.protokoll(f"Hinweis zu {vermerkRef.adr} Nr {vermerkRef.getVermerkNr()}","doppelte Nennung Erläuterung","")
                    vermerkRef.erlDict.update({erlRef.erlNr: erlRef})
                    # update Erläuterung
                    tmpList = erlRef.vermerkDict.get(vermerkRef.getVermerkNr())
                    if tmpList is None:
                        tmpList = []
                    tmpList.append(vermerkRef)
                    erlRef.vermerkDict.update({vermerkRef.getVermerkNr():tmpList})
                    ansatzList[6] += 1
                    if onDeb:
                        logger.info(f" TTT Treffer {vermerkRef.getAdrCSV()} nr {vermerkRef.getVermerkNr()} suchte {vermerkSuch} fand  {erlRef.erlNr}")
                        logger.info(f"     Eintrag in {erlRef.vermerkDict=}")
                    treffer = True
                    break
            # -- 2 verarbeiten
            if treffer:
                if onDeb:
                    logger.info(f"                Treffer war für die eine Erläuterung gefunden {vermerkSuch} mit  {erlRef.erlNr}")
                continue
            else:
                Const.protokoll(ref.getAdrCSV(), f"Vermerk sucht Erläuterung Nr. {vermerkSuch} in {vermerkRef.getAdrCSV()}  {vermerkRef.vermerkNr}", f"Anzahl Zeilen Erläuterung")
                ansatzList[5] += 1
    return

def extractKapitelEinAus(inkap, text, op=None, kapRef=None):
    """
    Extraktion unterhalt des Kapitels für Einnahmen oder Ausgaben, wird also ggf mehrfach je Kapitel aufgerufen
    :param inkap:
    :param text:
    :param op:
    :param kapRef:
    :return:
    """
    #logger.info(f"extract KapitelEinAus {text=} {inkap}")

    # -- 0 vorweg Anzeige ggf. FlexEinnahmen-Ausgaben
    if op is not None: # op waren flex Kapitel, siehe extractEpl, falls diese gesondert behandelt werden sollten...
        pass # ... was aber nicht passiert
        #logger.info(f"  --> extractKapitel{type(inkap)=} sollten Flex Ausgaben sein " )

    if isinstance(inkap, dict):
        # -- zum KapitelEinnahmen oder Ausgaben oder Anlagen die Auswertung
        aktAdr = inkap.get("@adr")

        #  -- Vermerke und abhängig die Erläuterungen, sind nur Format 1 normale Erläuterungen vorgesehen
        kapitelVermerke = getStuff(inkap,a="tit-vermerk")
        if kapitelVermerke is not None:
            resultList = extractVermerk(kapitelVermerke,"K",ref=kapRef)
            # -- Erläuterungen nur dann, wenn auch Vermerke im Spiel sind ...
            gesamtErl = getStuff(kapitelVermerke, a="erlaeuterung", b="edt", c="block")
            erlOut = extractErlaeuterung(gesamtErl, aktAdr, ref=kapRef)
            # resultList und erlOut sind Tabellen, die auf dieser Ebene keine Rolle mehr haben

        # -- 3. EinAusgaben-Art
        kapitelEinnahmenAusgaben = getAsList(getStuff(inkap, a="einnahmen-ausgaben-art"))
        if kapitelEinnahmenAusgaben is not None:
            for item in kapitelEinnahmenAusgaben:
                titelList = getAsList(getStuff(item, a="titel"))
                if titelList is not None:
                    extractTitel(titelList, ref=kapRef)

        # -- 4.  Tgr
        kapitelTgrList = getAsList(getStuff(inkap, a="titelgruppe"))
        #logger.info(f"AAA  TgrVermerkSuche   --> {kapitelTgr=} ")
        if kapitelTgrList is not None:
            for itemx in kapitelTgrList:
                #logger.info(f"YYY nach TgrVermerkSuche   --> {itemx=} ")
                # -- die Titelgruppe
                aktAdr = itemx.get("@adr")
                aktea  = itemx.get("@ea")
                aktTgr = itemx.get("@tgr")
                aktText = getText(itemx)
                tgrRef = Tgr(aktAdr, aktTgr, aktText, aktea, ref=kapRef)
                #logger.info(f"XXX vor TgrVermerkSuche   --> {itemx=} ")
                # -- Vermerke
                titelgruppeVermerke = getStuff(itemx, a="tit-vermerk")
                #resultList = []
                if titelgruppeVermerke is not None:
                    result = extractVermerk(titelgruppeVermerke, "TGR", ref=tgrRef)
                    #resultList.append(result)
                #logger.info(f"extract Kapitel TGR ResultList:{aktAdr} {resultList}")
                #
                #erlOutList = []
                gesamtErl = getStuff(titelgruppeVermerke, a="erlaeuterung", b="edt", c="block")
                erlOut = extractErlaeuterung(gesamtErl, aktAdr, ref=tgrRef)

                titelList = getAsList(getStuff(itemx, a="titel"))
                if titelList is not None:
                    #logger.info(f"BBB Titel aus TitelgruppeSuche   --> {titel=} ")
                    #pass
                    extractTitel(titelList, ref=tgrRef)

        # -- Titel in Anlagen, flex Titel
        titelList = getAsList(getStuff(inkap, a="titel"))
        if titelList is not None:
            for titel in titelList:
                extractTitel(titel, ref=kapRef)
    else:
        logger.info(f"   -->> XXX Kapitel ist kein Dict : {inkap} {bbb}")

def extractEpl(data, filename):
    #logger.info(f"   --> {filename} Start ")
    eplDict = data["liste"]["einzelplan"]
    aktAdr = eplDict["@adr"]
    aktEpl = eplDict["@epl"]
    aktText = getText(eplDict)
    eplRef = Epl(aktAdr, aktText)
    # -- export Text Epl
    #fplConst.loadEpl(outList, aktEpl, aktText)
    # Statistik
    logger.info(f"      EPL Abstimmung vor Epl {aktEpl} ")
    logger.info(f"          Summe hier {ansatzList[16]=} {ansatzList[17]=}")
    ansatzList[16] = 0
    ansatzList[17] = 0
    getAbstimmsummeEpl(eplDict,ref=eplRef)
    #  -- 1 Vermerke
    vermerkeEplE = getStuff(data,'liste','einzelplan',"einnahmen","tit-vermerk")
    if vermerkeEplE is not None:
        logger.info(f"   --> Epl listeVermerkeEplE: {vermerkeEplE} gefunden !! {xx} ")
    #  --- Hypothese, die gibts nur in Ausgaben ...
    vermerkeEplA = getStuff(data,'liste','einzelplan',"ausgaben","tit-vermerk")
    #vermerkeEpl = []
    if isinstance(vermerkeEplA, dict):
        result = extractVermerk(vermerkeEplA,"E",ref=eplRef)
        #vermerkeEpl.append(result)
        #logger.info(f"YTest... {vermerkeEplA=}")
    if isinstance(vermerkeEplA, list):
        #logger.info(f"XTest... {vermerkeEplA=}")
        for ele in vermerkeEplA:
            result = extractVermerk(ele,"E")
            #vermerkeEpl.append(result)
    #updateNonTitel(aktAdr,[aktAdr, aktText, vermerkeEpl])
    # -- 2 Kapitel in Einnahmen Ausgaben
    kapitelListe = data['liste']['einzelplan']['kapitel'] # ["einnahmen-ausgaben-art"]#["tit-vermerk"]["haushaltsvermerk"]["block"]
    for kapitelDict in kapitelListe:
        # -- 1 Bezeichnung und Objekt in Dict anlegen
        aktAdr = kapitelDict["@adr"]
        aktEpl = kapitelDict["@epl"]
        aktKap = kapitelDict["@kap"]
        aktKapitelText = getText(kapitelDict)
        kapRef = Kap(aktAdr, aktKapitelText, ref=eplRef)
        # -- 2 Kapitel nach Excel und in Dict
        logger.info(f"--- Kapitel {aktAdr} {aktKapitelText}")
        #nonTitelDict.update({aktAdr: [aktAdr, aktKapitelText,[]]})  # Vermerke kommen später das ist der Platzhalter
        #loadKap(outList, aktEpl, aktKap , aktKapitelText)
        # --  3 Abstimmung
        logger.info(f"      Abstimmung altes Kapitel")
        logger.info(f"         Summe hier {ansatzList[10]} {ansatzList[11]}")
        logger.info(f"         Summe xml  {ansatzList[12]} {ansatzList[13]}")
        if str(ansatzList[10]) != str(ansatzList[12]):
            logger.info(f"              Summe Differenz DIFFF ")
        if str(ansatzList[11]) != str(ansatzList[13]):
            logger.info(f"              Summe Differenz DIFFF ")
        #  aktueller Plan
        ansatzList[10] = 0
        ansatzList[11] = 0
        einnahmen, ausgaben = getAbstimmsummeKap(kapitelDict,ref=kapRef)
        ansatzList[12] = einnahmen
        ansatzList[13] = ausgaben
        # -- Ende Abstimmung
        logger.info(f"--- Kapitel {aktAdr} {aktKapitelText} Fortsetzung nach Abstimmung ")
        # -- 2 Einnahmen und Ausgaben als Tags enthalten den Rest
        #if aktKap == "05":
        #    logger.info(f"............{kapitelDict=}")
        for k, v in kapitelDict.items():
            #logger.info(f"===>  {k} ")
            if k == "einnahmen" or k == "ausgaben":
                if isinstance(v, list):
                    for item in v:
                        if item["@meta"] != "flexibilisiert":
                            extractKapitelEinAus(item, k, kapRef = kapRef   )
                        else:
                            extractKapitelEinAus(item, k, op="flex", kapRef=kapRef)
                elif isinstance(v, dict):
                    extractKapitelEinAus(v, k, kapRef=kapRef)
                else:
                    logger.info(f"--- Kapitel {k} {v}")
                    logger.info(f"{kyyy} ")

            elif k == "gg-vorjahr-weggefallen":
                extractWeggefallen(v)
            elif k == "frueher-weggefallen":
                extractFrueherWeggefallen(v)
            elif k == "anlage":
                logger.info(f"--- Anlage(n) bei {k} mit  {type(v)=}")
                vListe = getAsList(v) # Anlagen können
                for anlage in vListe:
                    if isinstance(anlage, dict):
                        logger.info(f" --- Anlage vorhanden {anlage.get("@typ")}")
                        typ = anlage.get("@typ")
                        if typ == "kapitel":
                            #logger.info(f"--->>> Anlage mit {anlage}")
                            anlageKapitelListe = anlage.get("kapitel")
                            #logger.info(f"--->>> Anlage mit {anlage}")
                            for anlageKapitelDict in anlageKapitelListe:
                                # -- Anlage Kapitel export
                                aktAdrAnlage = anlageKapitelDict["@adr"]
                                aktKapAnlage = anlageKapitelDict["@kap"]
                                aktKapitelTextAnlage = getText(anlageKapitelDict)
                                #nonTitelDict.update({aktAdrAnlage: [aktAdrAnlage, aktKapitelTextAnlage, []]})
                                #loadKap(outList, aktEpl, aktKapAnlage, aktKapitelTextAnlage)
                                kapRef = Kap(aktAdrAnlage, aktKapitelTextAnlage, ref=eplRef)


                                # --- Abstimmung
                                logger.info(f"      Abstimmung Kapitel")
                                logger.info(f"           Summe gelesen {ansatzList[10]} {ansatzList[11]}")
                                logger.info(f"           Summe in xml  {ansatzList[12]} {ansatzList[13]}")
                                if str(ansatzList[10]) != str(ansatzList[12]):
                                    logger.info(f"               Differenz DIFFF ")
                                if str(ansatzList[11]) != str(ansatzList[13]):
                                    logger.info(f"               Differenz DIFFF ")
                                ansatzList[10] = 0
                                ansatzList[11] = 0
                                einnahmen, ausgaben = getAbstimmsummeKap(anlageKapitelDict,ref=kapRef)
                                ansatzList[12] = einnahmen
                                ansatzList[13] = ausgaben
                                # -- Ende Abstimmung
                                logger.info(f"--- Kapitel Anlagen {aktAdrAnlage} {aktKapitelTextAnlage}")
                                logger.info(f"        mit Anlage {type(anlageKapitelDict)} ")
                                for ka, va in anlageKapitelDict.items():
                                    if ka == "einnahmen" or ka == "ausgaben":
                                        #logger.info(f"    ....        Anlage {ka} {va}")
                                        if isinstance(va, list):
                                            for itema in va:
                                                #logger.info(f"extractEpl --- Anlage extractKapitel (liste)")
                                                if itema["@meta"] != "flexibilisiert":
                                                    extractKapitelEinAus(itema, ka, kapRef=kapRef)
                                                else:
                                                    extractKapitelEinAus(itema, ka, op="flex", kapRef=kapRef)
                                                #extractKapitelEinAus(itema, ka, kapRef=kapRef)
                                        elif isinstance(va, dict):
                                            #logger.info(f"extractEpl --- Anlage extractKapitel (dict) ")
                                            extractKapitelEinAus(va, ka, kapRef=kapRef)
                                        else:
                                            #logger.info(f"extractEpl --- Anlage extractKapitel {itema}")
                                            logger.info(f"--- AnlageKapitel {ka} {va}")
                                            logger.info(f"Anlagekapitel Struktur",f"nicht verarbeitet", f"{va} ")
                                    elif ka == "anlage gg-vorjahr-weggefallen":
                                        extractWeggefallen(v)
                                    elif ka == "anlage frueher-weggefallen":
                                        extractFrueherWeggefallen(v)
                                    else:
                                        pass
                            else:
                                pass
                                #logger.info(f"KKKK00 Anlage ist nicht typ Kapitel {ka} {va}")
            else:
                pass
                #logger.info(f"KKKK0 Info --- Kapitel Pfad {k=} nicht verabreitet")

def extractErlaeuterung(gesamtErl, adr, ref=None):
    erlOut = []
    if gesamtErl is not None:
        # einer im Dict, sonst liste der Dicts,
        gesamtErl1 = getAsList(gesamtErl)
        # logger.info(f"EEEEG Ausgangsdaten {gesamtErl}")
        for einzelneErl in gesamtErl1:
            # logger.info(f"EEEE1  {einzelneErl.get("@typ")=} {einzelneErl=}")
            #  typ der Erl
            tmp = einzelneErl.get("@typ")
            typ = cleanText(tmp)
            if typ == "DSHE0100":  # erläuterungen
                pass
                # continue
            elif typ == "DSHE0114":  # sb erläuterungen
                pass
            elif typ == "DSHE0112":  # sb erläuterungen
                pass
            elif typ == "DSHE0111":  # sb erläuterungen
                pass
            elif typ == "DSHE0103":  # sb erläuterungen
                pass
            elif typ == "causa":  # sbegründungen
                continue
            elif typ == "DSHE0402":  # sbegründungen
                pass
            elif typ == "DSHE0202":  # sbegründungen
                pass
            else:
                pass
            tmp = einzelneErl.get("erl-zeile")
            erlZeilen = getAsList(tmp)
            if erlZeilen is not None:
                # logger.info(f"EEEE2  {erlZeilen=}")
                for zeile in erlZeilen:
                    # summe = zeile.get("@summe")
                    # if summe != "false":
                    #    continue
                    spalte = zeile.get("spalte")
                    neunr = zeile.get("@neunr")
                    nr = zeile.get("@nr")
                    # logger.info(f"EEEE3 {vermerkNr=} {neunr=} {spalte=}")
                    erlText = ""
                    ansatz = ""
                    erlList = []
                    erlText = ""
                    if isinstance(spalte, list):
                        for ele1 in spalte:
                            # logger.info(f"EEEE4 {ele1=}")
                            # logger.info(f"EEEE4 {ele1.get("#text")}")
                            text = ele1.get("#text")
                            if text is None:
                                pass  # leere vermerkNr existieren in der xml
                                # logger.info(f"EEEE #text is none {spalte=} {ele1=}")
                            else:
                                text = cleanText(text)
                                erlList.append(text)
                    elif isinstance(spalte, dict):
                        tmptext = spalte.get("#text")
                        if tmptext is None:
                            erlText = spalte.get("fett") # Das Tag ist gelöscht...
                            if erlText is None:
                                #logger.info(f"   ---  extractErlaeuterung1 kein Text   {adr} {typ=} {spalte=} {tmptext=} ")
                                #logger.info(f"     XX {zeile=}  ")
                                #logger.info(f"     XX {einzelneErl=}")
                                #logger.info(f"     XX {erlZeilen=}")
                                continue # nicht übernehemn
                            elif isinstance(erlText, list):
                                erlText = cleanText(" ".join(erlText))
                            elif isinstance(erlText, str):
                                erlText = cleanText(erlText)
                            else:
                                pass
                                # logger.info(f"FXF ERL21 {adr} {typ=} {spalte=} {erlText=} ")
                        elif isinstance(tmptext, list):
                            erlText = cleanText(" ".join(tmptext))
                        elif isinstance(tmptext, str):
                            erlText = cleanText(tmptext)
                        else:
                            pass
                            # logger.info(f"FXF ERL22 {adr} {typ=} {spalte=} {tmptext=} ")
                    erlAnsatz = ""
                    if len(erlList) > 0:
                        erlText = erlList[0]
                    if len(erlList) > 1:
                        erlAnsatz = erlList[1]
                    if erlText == "":
                        # logger.info(f"FXF ERLOHNE {adr} {typ=} {einzelneErl=}" )
                        pass
                        ansatzList[7] += 1
                    if isinstance(erlText, dict):
                        erlText = erlText.get("unterstrich")
                        logger.info(f"erltext {erlText=} ")
                        #logger.info(f"erltext {abx=} ")
                    # -- cleaning
                    erlText1 = cleanText(erlText)
                    erlListClean = []
                    for ele1 in erlList:
                        erlListClean.append(cleanText(ele1))
                    erlAnsatzClean = cleanText(erlAnsatz)
                    if neunr is None:
                        neunr = ""
                    neunrClean = cleanText(neunr)
                    if nr is None:
                        nr = ""
                    nrClean = cleanText(nr)
                    eintrag = [typ, adr, nrClean, neunrClean, erlText1, erlAnsatzClean, erlListClean, [], []]
                    # logger.info(f"extractErlaeuterung  {eintrag[2]=}  {eintrag[3]=}  {eintrag=} ")
                    ###
                    ansatzList[22] += 1

                    erlRef = Erl(adr,"1", ref=ref)
                    erlRef.setErlNr(nrClean)
                    erlRef.setText(erlText1)
                    erlRef.setErlTyp(typ)
                    erlRef.setErlBetrag(erlAnsatzClean)
                    erlRef.setInfo(erlListClean)
                    #
                    # - untersuchungen (könnten auch vor übernahme erfolgen)
                    if nr is None:
                        nr = ""
                    nrx = nr.split()
                    if len(nrx) > 0:
                        if nrx[0] == "Zu" or nrx[0] == "zu":
                            pass
                        else:
                            if nr > " ":
                                xnr = nr.replace(".", "").strip()
                                if not xnr.isdigit():
                                    pass
                                    #logger.info(f"   --- extractErlaeuterung  keine ordentliche Nr im {eintrag}")
                    erlOut.append(eintrag)
            if len(erlOut) > 0:
                tmpList = erlaeuterungDict.get(typ)
                if tmpList is None:
                    erlaeuterungDict.update({typ: [erlOut]})
                else:
                    tmpList.append(erlOut)
                    erlaeuterungDict.update({typ: tmpList})
    return erlOut

def extractErlaeuterung2(gesamtErl,adr,ref=None):
    '''
    Extrahiert die Erläuterung zur xx-Förderungen
    :param gesamtErl: Tabelle
    :param adr: aktueller Titel
    :param ref: Ref auf Titel
    :return: Tabelle für Alt
    '''
    onDeb = False
    if ref.adr == "300389460":
        onDeb = True
        logger.info(f"Gesamt /erlaeterung/zeliste {ref.adr} {gesamtErl}")
    erlOut2 = []
    if gesamtErl is not None:
        for gesamtErl1 in gesamtErl:
            erlTyp = gesamtErl1.get("@typ")
            tabelle = getAsList(gesamtErl1.get("tabelle"))
            if onDeb:
                logger.info(f"  je gesamtErl {erlTyp=} und jetzt  {gesamtErl1}")
                logger.info(f"         Ermittelt {tabelle=} ")
            if tabelle is not None:
                for itemTabelle in tabelle:  # je Tabelle in zeliste
                    if onDeb:
                        logger.info(f"    jeweils itemTabelle   {itemTabelle=}")
                    #typ = itemTabelle.get("@info")
                    #if typ is None:
                    #    logger.info(f"   --> extractErlauterung2  Tabelle ohne Typ {itemTabelle=}")
                    zeEintrag = getAsList(itemTabelle.get("ze"))
                    # normalFall
                    extractErlaeuterung2a(ref.adr, zeEintrag, erlTyp, ref=ref, erlOut2=erlOut2, onDeb=onDeb, op="1")
                    # Sonderfall versteckt hinter
                    eintragInAusland = getAsList(getStuff(itemTabelle,a="inausland"))
                    if eintragInAusland is not None:
                        if onDeb:
                            logger.info(f" {ref.adr}  XXXXXXXXXXXXXX  {eintragInAusland=}")
                        for ele in eintragInAusland:
                            zeEintragLand = getAsList(getStuff(ele,a="ze"))
                            if zeEintragLand is not None:
                                extractErlaeuterung2a(ref.adr, zeEintragLand, erlTyp, ref=ref, erlOut2=erlOut2, onDeb=onDeb,
                                                      op="2")

    return erlOut2

def extractErlaeuterung2a(adr, zeEintrag, typ,ref=None,erlOut2=None,onDeb=True,op=""):
    if op == "2":
        onDeb = False
    if zeEintrag is None:
        return
    for ele in zeEintrag:
        if onDeb:
            logger.info(f"   .....    mit {op}  jeweils ele  {ele} ")
        # -- die Nr ist nicht bei Summen usw. verfügbar
        nr = ele.get("@adr")
        if nr is None:
            return
        # der Text
        tmpblock = ele.get("block")
        tmptext = tmpblock.get("text")
        # logger.info(f"ZZZZAAAAAAAAAAAAAA T  {tmptext=} {tmptext1=}")

        if isinstance(tmptext, dict):
            text = tmptext.get("#text")
        else:
            logger.info(f"extract2 {type(tmptext)} {tmptext=}")
            Const.protokoll(f"Erläuterung {adr}",f"Zeile {tmptext}",f"nicht übernommen")
            continue
        text = cleanText(text)
        # der Ansatz
        ansatz = ""
        tmpansatz = ele.get("entwurf")
        if isinstance(tmpansatz, dict):
            ansatz = tmpansatz.get("@wert")
            if ansatz is None:
                ansatz = tmpansatz.get("#text")
        elif isinstance(tmpansatz, str):
            ansatz = tmpansatz
        else:
            logger.info(f"ZZZZ   {xx=}")
        # logger.info(f"ZZZZ E {vermerkNr=} {text=} {ansatz=}")
        if text == "":
            # logger.info(f"FXF ERL2 kein Text in Erläuterung {adr} {typ=} {einzelneErl=}" )
            ansatzList[8] += 1
        if nr is not None:
            zeEintrag = [typ, adr, nr, "", text, ansatz, "", [], []]
            if onDeb:
                logger.info(f"                {zeEintrag=}")
            erlRef = Erl(adr, "2", ref=ref)
            erlRef.setErlNr(nr)
            erlRef.setText(text)
            erlRef.setErlTyp(typ)
            erlRef.setErlBetrag(ansatz)
            ansatzList[22] += 1
            erlOut2.append(zeEintrag)
            #logger.info(f"    ===>     {zeEintrag=}")
    tmpList = erlaeuterungDict.get(typ)
    if tmpList is None:
        erlaeuterungDict.update({typ: [erlOut2]})
    else:
        tmpList.append(erlOut2)
        erlaeuterungDict.update({typ: tmpList})


def extractVermerk(paraVermerk, parObjekt, ref=None):
    #logger.info(f"  -->  paraVermerk={paraVermerk} {type(paraVermerk)=} " )
    resultList = []
    if isinstance(paraVermerk, dict):
        adr = paraVermerk["@adr"]
        epl = paraVermerk["@epl"]
        kap = paraVermerk["@kap"]
        ea = paraVermerk["@ea"]
        tgr = paraVermerk["@tgr"] + ea
        titel = paraVermerk.get("@titel") # nicht bei Titelgruppe gesetzt
        #logger.info(f"  -->  Vermerke für epl={epl} kap={kap} tgr={tgr} titel={titel}")
        vermerkeList = getAsList(getStuff(paraVermerk, a="haushaltsvermerk", b="block"))
        if vermerkeList is None:
            return resultList # ohne halt
        for item in vermerkeList:
            # -- 1 vermerkadr und typ übernehmen
            s = ""
            vermerknr = item.get("@adr")
            if vermerknr is None:
                vermerknr = item.get("@nr")
                if vermerknr is None:
                    vermerknr = "-"
            tmp = item.get("@typ")
            vermerkTyp = tmp.replace("TYP", "")[0:2]
            vermerkArt = cleanText(item.get("@info"))

            # -- 2 String bauen
            vermerketext = getStuff(item, a="text")
            tmptext = ""
            if isinstance(vermerketext, list):
                for item2 in vermerketext:
                    if isinstance(item2, dict): # fett zB
                        tmptext = " " + item2["#text"] + " "
                    else:
                        tmptext = item2
                    s = s + tmptext
            elif isinstance(vermerketext, str):
                #logger.info(f"{adr} {vermerketext=} ")
                s = vermerketext
            elif isinstance(vermerketext, dict):
                if adr == "251498101":
                    logger.info(f"AAAZZZAAA Dict  {vermerketext=}")
                    logger.info(f"AAAZZZAAA Dict  {item=}")
                s = vermerketext.get("#text")
                if s is None:
                    s1 = vermerketext.get("fett")
                    fett = True
                    if isinstance(s1, list):
                        s = " ".join(s1)
                    elif isinstance(s1, str):
                        s = s1
                    elif isinstance(s1, dict):
                        s = s1.get("#text")
                    elif s is None:
                        #s = "Nix"
                        logger.info(f"    {s=} {s1=}  {vermerketext=} -- ohne --")
            #if adr == "300468570":
            #    logger.info(f"  Text in  {vermerketext=} ")
            #    logger.info(f"  Text out {s=}  ")
            tmp = s.replace("Nr.", "NrX")
            s4 = tmp +" " #  cleanText(tmp)
            #logger.info(f"  -->  {s4=} ")
            # -- verbindlich oder nicht extrahieren
            #    ab 2025 sind die VVE in der Vermerkklasse besser aufzufinden
            vb = ""
            pos1 = re.search(r" verbindlich", s4, flags=re.IGNORECASE)
            if pos1:
                if  re.search(r"verbindlich. ", s4):
                    vb = "vb1"
                    #logger.info(f"  XverbindlichX {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
                elif re.search(r"sind verbindlich", s4): # re.search(r"sind.", s4, flags=re.IGNORECASE):
                    vb = "vb2"
                    #logger.info(f"  YverbindlichY {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
                else:
                    vb = "vb3"
                    #logger.info(f"  RverbindlichY {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
            if vb > "":
                ansatzList[2] += 1
            # -- suchen der Erläuterung hier
            erl = ""
            erlList = findTextErlaeuterung(s4)
            #
            s4 = cleanText(tmp)
            if len(s4) == 0: # keine Übernahme eines Vermerkes ohne Text
                return resultList
            # -
            if vb > "" and erl > "":
                ansatzList[4] += 1

            # -- fortschreiben
            erlInfo = [] # Feedback der Erläuterung
            #eintrag = [parObjekt, adr 1, epl 2, kap 3, tgr 4, titel 5, vermerkTyp 6, vermerkArt 7, vermerknr 8, s4 9, erlList 10, erl 11, vb 12, erlInfo 13] # in analyse from 14  from t0 15 rest 16
            eintrag = [parObjekt, adr, epl, kap, tgr, titel, vermerkTyp, vermerkArt, vermerknr, s4, erlList, erl, vb, erlInfo] # in analyse 13 werden titelin titelout

            art1 = re.findall(r"art=(.*?),", vermerkArt)
            art2 = re.findall(r"kennung=(.{3})", vermerkArt)
            vermerkRef = Vermerk(adr, ref=ref)
            vermerkRef.setNr(vermerknr)
            vermerkRef.setText(s4)
            vermerkRef.setVermerkAnker(parObjekt)
            vermerkRef.setVermerkTyp(vermerkTyp)
            vermerkRef.setVermerkArt(art1)
            vermerkRef.setVermerkKennung(art2)
            vermerkRef.setErlNrSuch(erlList)
            #vermerkRef.addErlInfo(erlInfo)
            vermerkRef.setVerbindlich(vb)
            ansatzList[20] += 1

            # vb festlegen
            # - vb wird oben hier gesetzt für Vermerk
            # - erlList wird hier gesetzt
            # - erlinfo wird im Titel durch Aufruf der Crossanalyse gesetzt enthält "Nr. Erl Status E1 E2 Nr des Vermerks]
            #
            fromList, toList, restList = analyseVermerk(eintrag, ref=vermerkRef) #     return [fromList, toList, cat, richtung, betragInfo]
            eintrag.append(fromList)
            eintrag.append(toList)
            eintrag.append(restList)

            resultList.append(eintrag)

            tmpList = vermerkologieDict.get(vermerkTyp)
            if tmpList is None:
                vermerkologieDict.update({vermerkTyp:[eintrag]})
            else:
                tmpList.append(eintrag)
                vermerkologieDict.update({vermerkTyp:tmpList})
    else:
        logger.info(f"extractVermerke kein Dict für Vermerke {paraVermerk=}")
    return resultList

def findTextErlaeuterung(s4):
    pos2 = re.search(r"Erläuterung", s4, flags=re.IGNORECASE)
    erlList = []
    if pos2:
        ansatzList[3] += 1
        # Normalform  "xxx zu Nr 123 der Erläuterungen"
        pattern = r"zu NrX"
        posA = [m.start() for m in re.finditer(pattern, s4)]
        if len(posA) == 0:
            pattern = r"zu  NrX"
            posA = [m.start() for m in re.finditer(pattern, s4)]
        pattern = r"Erläuterung"
        posE = [m.start() for m in re.finditer(pattern, s4)]
        if len(posA) > 0 and len(posE) > 0:
            if posA[0] > posE[0]:
                # Sonderform "Erläuterungen zu Nr 123 sind"
                pattern = r"sind"
                posE = [m.start() for m in re.finditer(pattern, s4)]
                if not len(posE) > 0:
                    erl = "erl?"
                    logger.info(f"   Vermerk mit Erläuterung und Nr Fehler im String {s4}")
                    s2 = s4[posA[0]:]
                else:
                    erl = "erl2"
                    s2 = s4[posA[0]:posE[0]]
            else:
                "Erl1"
                s2 = s4[posA[0]:posE[0]]
            pattern = r"\b\d+(?:\.\d+)*\b"
            erlList = re.findall(pattern, s2)
    return erlList

def extractWeggefallen(kap):
    #logger.info(f"  -->  weggefallen {type(kap)=} ")
    titelListe = getAsList(getStuff(kap, a="titel"))
    #logger.info(f"{titelListe} ")
    if titelListe is not None:
        for item in titelListe:
            #logger.info(f"      --- weggefallener Titel  {item.get("@adr")}  ")
            adr = item.get("@adr")
            refTitel = Titel(adr)
            refTitel.setStatus("W")

def extractFrueherWeggefallen(kap):
    logger.info(f"  -->  frueher weggefallen{type(kap)=}")
    titelListe = getAsList(getStuff(kap, a="titel"))
    if titelListe is not None:
        for item in titelListe:
            #logger.info(f"      --- früher weggefallener Titel  {item.get("@adr")}  ")
            adr = item.get("@adr")
            refTitel = Titel(adr)
            refTitel.setStatus("F")

def updateNonTitel(k,v):
    vx = nonTitelDict.get(k)
    if vx is not None:
        logger.info(f"DOPPELT: {k=} {vx=} {v=}")

    else:
        nonTitelDict.update({k:v})

# ================ Anfang Analyse der Vermerke um Titel zu bestimmen =================================

def analyseVermerk(parVermerk, ref=None):
    # Analyse je Vermerk zum Titel, ref ist der Vermerk
    parTyp = parVermerk[6]
    parKennung = ref.getVermerkKennung()
    parLevel = parVermerk[0] # T TGR EPL KAP usw.
    adr = parVermerk[1]
    epl = parVermerk[2]
    kap = parVermerk[3]
    tgr = parVermerk[4]
    titel = parVermerk[5]
    #
    fromList = []
    toList = []
    # -- 1 Zerlegen des Textes in aufbereitete Teilsätze
    satzList = getSatzList(parVermerk)
    # -- 2 Zerlegen ersten Satz in eine Wortliste
    wList = satzList[0].split()
    teila = ""
    teilb = ""
    i = 0
    ok = "" # okInfo aus der
    betragInfo = ""
    cat = ""
    cata = ""
    catb = ""

    if parTyp == "01" or parTyp == "03":
        text = ["Die", "gesperrt"]
        op = "a"
        if wList[0] == text[0]:
            if parTyp == "01":
                cat = "Ansatz gesperrt"
            elif parTyp == "03":
                cat = "AnsatzVE gesperrt"
            cata = "dieser"
            teila, teilb,i, ok = getTeilSatz(satzList, text[0],text[1])

    elif parTyp == "07" or parTyp == "08":
        text = ["Die", "übertragbar"]
        op = "a"
        if wList[0] == text[0]:
            if parTyp == "07":
                cat = "Ansatz übertragbar"
            else:
                cat = "Ansatz nicht übertragbar"
            cata = "dieser"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1])
        else:
            ok = (f"nicht identifiziert, {teila}")

    elif parTyp == "09":
        text = ["Einsparungen", "Mehrausgaben"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "Einsparungen"
            cata = "abgebend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0],text[1])
        elif wList[0] == text[1]:
            cat = "Mehrausgaben"
            catb = "empfangend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[1],text[0])
        else:
            logger.info(f"Satz  mit {text} unvollständig...")

    elif parTyp == "10":
        text = ["Einsparungen", "Deckung", "Die"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "Einsparungen VE"
            cata = "abgebend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0],text[1])
        elif wList[0] == text[1]:
            cat = "Weitere VE"
            catb = "empfangend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[2],text[1])

    elif parTyp == "11" or parTyp == "12":
        text = ["Die", "deckungsfähig"]
        op = "ab"
        if wList[0] == text[0]:
            if parTyp == "ab":
                cat = "Einsparungen/Mehrausgaben"
            else:
                cat = "VE Ansatz"
            cata = "wechselseitig"
            teila, teilb,i, ok = getTeilSatz(satzList, text[0],text[1])
        else:
            logger.info(f"Satz  mit {text} unvollständig...")
        #pattern = re.compile(r'auf\s+den\s+(.*?)\s+Betrag\s+beschränkt', re.IGNORECASE)
        #result = pattern.search(parVermerk[9])
        #if result:
        #    betragInfo = result.group(1)
    elif parTyp == "13":
        text = ["Mehreinnahmen", "Mehrausgaben", "Ist-Einnahmen", "Ausgaben"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "Mehreinnahmen"
            cata = "abgebend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1])
        elif wList[0] == text[1]:
            cat = "Mehrausgaben"
            catb = "empfangend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[1], text[0])
        elif wList[0] == text[2]:
            cat = "Ist-Einnahmen"
            catb = "abgebend"
            teila, teilb, i, ok = getTeilSatz(satzList, text[2], text[3])
        else:
            logger.info(f"Satz  mit {text} unvollständig...")

    elif parTyp == "15":
        text = ["Mehreinnahmen", "Mehrausgaben","Ausgaben","Ist-Einnahmen"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "Mehreinnahmen"
            cata = "abgebend"
            teila, teilb,i, ok = getTeilSatz(satzList, text[0],text[1])
        elif wList[0] == text[1]:
            cat = "Mehrausgaben"
            catb = "empfangend"
            teila, teilb,i,ok = getTeilSatz(satzList, text[1],text[0])
        elif wList[0] == text[2]:
            cat = "Mehrausgaben"
            catb = "empfangend"
            teila, teilb,i,ok = getTeilSatz(satzList, text[2],text[3])

    elif parTyp == "51" and parKennung == "VVE":
        text = ["Die", "sind"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "verbindliche Erläuterungen"
            cata = "dieser"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1])
    elif parTyp == "51" and parKennung == "RVE":
        text = ["", ""]
        op = "ab"
        if wList[0] == text[0]:
            cat = "R-Einnahmen"
            cata = "dieser"
            op = "any"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1], op="any")
    elif parTyp == "51" and parKennung == "ST1":
        text = ["Minderausgaben", "auch","Minderausgaben","Globalen"]
        op = "ab"
        if wList[0] == text[0]:
            cat = "Minderausgaben nicht verwenden"
            cata = "dieser"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1])
        if wList[0] == text[2]:
            cat = "Ausgaben auch verwenden"
            cata = "dieser"
            op = "any"
            teila, teilb, i, ok = getTeilSatz(satzList, text[2], text[3])
    elif parTyp == "52":
        text = ["Selbstbewirtschaftung", ""]
        op = "a"
        if wList[0] == text[0]:
            cat = "Selbstbewirtschaftung"
            cata = "dieser"
            teila, teilb, i, ok = getTeilSatz(satzList, text[0], text[1])
    else:
        return [], [], []
    pattern = re.compile(r'auf\s+den\s+(.*?)\s+Betrag\s+beschränkt', re.IGNORECASE)
    result = pattern.search(parVermerk[9])
    if result:
        betragInfo = result.group(1)

    pattern = re.compile(r' bis zur Höhe von\s+(.*?)\s+der', re.IGNORECASE)
    result = pattern.search(parVermerk[9])
    if result:
        betragInfo = result.group(1)

    #pattern = re.compile(r"von\s*.+?\s*T€",  re.IGNORECASE)
    #resultx = pattern.search(parVermerk[9])
    #if result:
    #    betragInfo = result.group(1) + "T€"

        #logger.info(f"  : {teila=} {teilb=}  ")
    if parLevel == "E" or parLevel == "K" or parLevel == "T" or parLevel == "TGR":
        #

        #logger.info(f"original {parVermerk[9]}")
        #for ele in satzList:
        #    logger.info(f"13 {parVermerk[1]} {ele}")
        #
        if "a" in op:
            fromList = analyseString(teila, epl, kap, tgr, titel, parLevel, "a", ref=ref, richtung="Q")
        if "b" in op:
            toList = analyseString(teilb, epl, kap, tgr, titel, parLevel, "b", ref=ref, richtung="Z")
        ref.setVermerkBetrag(betragInfo)
        ref.setCat(cat)
        ref.setCata(cata)
        ref.setCatb(catb)
        ref.setCheckInfo(ok)
        ref.setAnzahlSaetze(len(satzList))

    # Breakpoint BBBB für die Suche nach Unregelmäßigkeiten in der Analyse der Vermerke
    if adr == "091581233":
    # 140340007
        logger.info(f"original {parTyp=} {parVermerk[9]}")
        for ele in satzList:
            logger.info(f" {parVermerk[1]} {ele}")
        logger.info(f"13 A  {teila}")
        logger.info(f"13 B  {teilb}")
        #logger.info(f"13 {txxeila} {teilb}")

    return fromList, toList, [cat, cata, betragInfo]

def getSatzList(parVermerk):
    textin = parVermerk[9]
    textinb = re.sub(r"\.(\d)", r"X\1", textin)  # temporär für die Satzlisterkennung wird der . Ordnungsnr ausgetauscht X
    textina = replaceDatum(textinb).replace("Anlage 2 zu Kapitel 1701", "Kap. 1790").replace("Anlage 2 zu Kap. 1702 ", "Kap. 1790 ")
    textin2 = textina.replace("Kap.", "KapX").replace("Epl.", "EplX").replace("Tgr.", "TgrX")
    textin3 = textin2.replace("Hgr.", "HgrX").replace("Ogr.", "OgrX").replace("Grp.", "GrpX")
    textin4 = textin3.replace("Tit.", "TitX").replace("zu Nr.","NrX").replace(","," ,").replace("Abs.","Absatz").replace("gem.","gemäß").replace("§ ","§")
    textin5 = textin4.replace("i.", "in").replace("m.","mit").replace("V.","Verbindung").replace("Buchst.","Buchstabe").replace("gem.","gemäß")
    textin6 = replaceDatum(textin5).replace("T €", "T€")
    textin7 = re.sub(r"X(\d)", r".\1", textin6)

    killstrigs = ["gesetz 2021 zweck","15. November 2023","finanzierung 2008 2013","finanzierung 2013 2014","finanzierung 2015 2018","finanzierung 2017 2020","finanzierung 2020 2021"]
    for ele in killstrigs:
        textin6 = textin6.replace(ele,"")

    satzList = textin6.split(".")
    # -- Ordnungsnummer kann nach Splitt auf Punkt dieser wieder gegeben werden...
    for i,ele in enumerate(satzList):
        if len(ele.strip()) == 0:
            satzList.remove(ele)
        else:
            ele.strip()
            satzList[i] = re.sub(r"X(\d)", r".\1", ele)
    #if len(satzList) > 1:
        #logger.info(f"  -- getSatzList: {satzList=}")
    return satzList

def replaceDatum(text: str, pad_zero: bool = True) -> str:
    """
    Ersetzt Datumsangaben im Format D.M.Y oder DD.MM.YYYY (mit Punkten) durch D:M:Y bzw. DD:MM:YYYY (mit Doppelpunkten).
    Wenn pad_zero True ist, werden Tag und Monat auf 2 Stellen mit führenden Nullen formatiert.
    """
    _DATE_RE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b")
    def _repl(m: re.Match) -> str:
        day, month, year = m.group(1), m.group(2), m.group(3)
        if pad_zero:
            day = day.zfill(2)
            month = month.zfill(2)
        #logger.info(f"pppppp {day} {month} {year}")
        return f"{day}:{month}:{year}"

    return _DATE_RE.sub(_repl, text)

def getTeilSatz(satzList, code1, code2,op=None):
    # gibt zwei zu untersuchende Teile raus  aus dem ersten und dem zweiten Satz aus SatzList
    i = 0
    okInfo = ""

    satz = re.sub(r"bis zur Höhe von\s*.+?\s*T€", "", satzList[i]) # die Zahlen stören, aber beim Betrag

    teila = ""
    teilb = ""
    while True:
        pos1 = satz.find(code1)
        pos2 = satz.find(code2)
        if op == "any":
            pos1 == 0
            pos2 == 0

        #logger.info(f"pos1 {pos1} pos2 {pos2}")
        if pos1 > -1  and pos2 > -1 :
            teila = satz[pos1:pos2]
            teilb = satz[pos2:]
            posa = teila.find(":")
            posb = teilb.find(":")
            if posa > -1:
#                teila = teila[posa+1:]
                #teila = teila[pos1:]
                pass
            else:
                pass
                #teila = ""
            if posb > -1:
                teilb = teilb[posb+1:]
            else:
                teilb = teilb[pos2:]
            break
        else:
            i = i + 1
            #logger.info(f"XXXXXXXX i {i} {satzList} {code1} {code2}")
            if i > len(satzList)-1:
                logger.info(f"Der Satz hat nicht das, was sein soll {satz=} {code1=} {code2=}")
                #logger.info(f"alles verbraucht {xx}")
                okInfo = "Check"
                break
            satz = satz + satzList[i]
    ##logger.info(f"getTeilSatz {teila=} {teilb=} {i} {okInfo}")
    teila = re.sub(r"bis zur Höhe von\s*.+?\s*T€", "", teila)
    teila = re.sub(r"von\s*.+?\s*T€", "", teila)
    return teila, teilb, i, okInfo

def analyseString(parSatz, epl, kap, tgr, titel, parLevel, op, ref=None, richtung=None):
    '''
    Funktion zur Ermittlung der HHStelle aus einem String in der komischen Art der FPL
    :param parSatz:
    :param epl:
    :param kap:
    :param tgr:
    :param titel:
    :param parLevel:

    :param op2:
    :return:
    '''
    onDeb = False # 140340007 4140340007
    if ref.adr == "091581233":
        onDeb = True
        logger.info(f"analyseString {titel=} auf on gesetzt mit {parSatz=}")
    x = [parSatz, epl, kap, tgr, titel, parLevel, op]
    constSet1 = ["EplX", "KapX", "TgrX","TitX", "NrX"] # diese Konstante musste hier hn, durfte kein Literal sein...
    constSet2 = ["EplX", "KapX", "HgrX", "OgrX", "GrpX"] # diese Konstante musste hier hn, durfte kein Literal sein...

    wList = parSatz.split(" ")
    # -- 1  akuelles Element auflisten
    hgr = "0"
    ogr = "00"
    grp = "000"
    erl = "000"
    inSet = ["E", "K", "TGR", "T"]
    outSet = ["EplX","KapX","TgrX","TitX"]
    i = inSet.index(parLevel)
    aktElement = outSet[i]
    #logger.info(f"vv-->{op} Start {aktElement=} {epl} {kap} {tgr} {titel} {parLevel} {i} {op}")
    epl, kap, tgr, titel, erl, hgr, ogr, grp = analyseStringReset( aktElement,epl, kap, tgr, titel, erl, hgr, ogr, grp )
    # -- ermitteln der to .. Konten
    theList = []
    if op == "a":
        firstFlag = True  # Flag für den leeren Durchlauf, wenn impliziet der Anker gilt
        writeElement = outSet[i]
        aktElement = outSet[i]
    else:
        writeElement = outSet[i]
        aktElement = outSet[i]
        firstFlag = False
    openFlag = False
    closeFlag = False
    erlFlag = False
    vzFlag = False
    vz = "+"
    alt = "XX"
    alt1 = "XX"
    punkt = False # Merken, dass ein Punkt in der Ordnungsnummer ist
    pattern = re.compile(r'Flexibilisierung\s+nach\s+§\s*6\b\s*HG\b', re.IGNORECASE)
    m = pattern.search(parSatz)
    if m:
        flex = "Flex§6"
    else:
        flex = "Nein"
    # epl, kap tit erl und tgr sind von oben die relativen positionen
    if onDeb:
        logger.info(f"  --> {aktElement=} {epl} {kap} {tgr} {titel} {parLevel} ")
        logger.info(f"      {op} {parSatz} {ref.text=}")

    for i, ele in enumerate(wList):
        ele = ele.strip()
        if len(ele) == 0:
            continue
        if onDeb:
            logger.info(f" --> Loop {i=} {ele=} {aktElement=} {writeElement} {openFlag} {closeFlag} {vz} {op} ")

        if vzFlag: # eine Runde versatz
            vzFlag = False
            vz = "-"

        #if ele == "T€":
        #    openFlag = False
        #    if onDeb:
        #        logger.info(f"Eine Zahl, die nicht hilfreich ist hat openflag auf {openFlag} gesetzt" )

        if ele == "Ausnahme":
            if openFlag:
                #logger.info(f"      Ausnahme hat wegen openFlag close ausgelöst ")
                closeFlag = True
            vzFlag = True
            if onDeb:
                logger.info(f"  -->{ele=} Ausnahme gefunden {openFlag} {closeFlag} {vz} {op} ")
        # wechsel bei und komma oder neuen Hauptbegriffen, weiter bei nachrangigen

        elif ele == "," or ele == "und":
            if openFlag:
                closeFlag = True
            if onDeb:
                logger.info(f"  -->{ele=} Trenner, close ausgelöst, wenn {openFlag} true war... close dann {closeFlag} {vz} {op} ")

        elif ele in constSet1 or ele in constSet2:
            # es ist etwas gekommen
            #writeElement = aktElement
            aktElement = ele
            if ele == "NrX":
                erlFlag = True # hören im Folgenden
            if firstFlag:
                firstFlag = False
            writeElement = aktElement
            if onDeb:
                logger.info(f"  -->{ele=} gefunden {aktElement=} {writeElement=} ")
        # Zahlen eintragen
        elif aktElement == "NrX" and ele == "der":
            closeFlag = True
            if onDeb:
                logger.info(f"  closeFlag Erläuterungen aufgerufen bei {openFlag}")
        elif aktElement == "NrX" and erlFlag:
            ##logger.info(f"Versuch mit Nrx {ele}")
            tmp = ele.replace("." ,"")
            if tmp.isdigit():
                openFlag = True
                #logger.info(f".... setzen erl")
                erl = ele
                if firstFlag: # Der Titel kann direkt starten, denn es steht meist Titel davor
                    writeElement = "TitX"
                    firstFlag = False

        elif  len(ele) == 2:
            m = re.search(r"\.\d+", ele)
            if m:
                ele = "0" + ele[1]
                punkt = True
                if onDeb:
                    logger.info(f"  -->Punkt in {ele=} bei {aktElement=} {writeElement=} ")

        if ele.isdigit() :
            if aktElement == "": # Gesetzt von den Erläuterungen
                ##logger.info(f"Digit im Text {ele}")
                continue
            openFlag = True
            if onDeb:
                logger.info(f"  -->{ele=} {len(ele)} isdigit setzt  {openFlag=} bei {closeFlag=} {vz} {op} ")
            if len(ele) == 4:
                epl = ele[0:2]
                kap = ele[2:4]
            elif len(ele) == 3:
                if ele == "000":
                    continue
                if aktElement == "GrpX":
                    grp = ele
                    hgr = "0"
                    ogr = "00"
                    titel = "00000"
                else:
                    aktElement = "TitX"
                    titel = ele
                    grp = "000"
                    hgr = "0"
                    ogr = "00"

                writeElement = aktElement
                if firstFlag: # Der Titel kann direkt starten, denn es steht meist Titel davor
                    writeElement = aktElement
                    firstFlag = False
                #logger.info(f"   --> 3 {epl} {kap} {titel=} {ele=}")
            elif len(ele) == 2:
                if aktElement == "EplX":
                    epl = ele
                    kap = "00"
                elif aktElement == "OgrX":
                    ogr = ele
                    hgr = "0"
                    grp = "00"
                elif aktElement == "TgrX":
                    tgr = ele
                    titel = "00000"
                elif aktElement == "KapX":
                    kap = ele
                    tgr = "00"
                    titel = "00000"
                elif aktElement == "HgrX":
                    hgr = ele[1]  # Sonderfall 0X für Hauptgruppe
                    tgr = "000"
                    ogr = "00"
                else:
                    titel = titel + ele
            elif len(ele) == 1:
                if aktElement == "HgrX":
                    hgr = ele
                    ogr = "00"
                    grp = "000"
                    titel = "00000"
                    erl = "00"

                elif aktElement == "TitX":
                    tgr = "00"
                    titel = titel + "." + ele
            else:
                pass
                #logger.info(f"Digit ohne Digitverarbeitung {ele=} {len(ele)=}")
        else:
            pass
            #logger.info(f"  -->{ele=} anything not important  {openFlag} {closeFlag} {vz} {op} ")

        if ele == "Erläuterungen" or ele == "Erläuterung":
            erlFlag = False
            openFlag = False # sonst schreibt sinnloser Text weiter
            aktElement = ""
            # logger.info(f"  -->Abgeschaltet Erläuterungen  {ele=} ")

        if openFlag and closeFlag:
            if punkt:
                #titel = titel[:3] + "X" + titel[3 + 1:]
                punkt = False
            titel = titel.replace(".", "X")
            eintrag = [vz, parLevel, f"{epl}.{kap}.{tgr}.{titel}:{erl}", f"{hgr}.{ogr}.{grp}", flex, writeElement,"x"]
            ansatzList[21] += 1
            if onDeb:
                logger.info(f"  -->Schreiben  {ele=} {aktElement=} {writeElement=} {eintrag}")
                logger.info(f"  ---> Alt dazu {eintrag[2]} vs {alt} XXX {eintrag[3]} vs {alt1}")
                logger.info(f"  ---> Alt dazu {len(eintrag[2])=} vs {len(alt)=} XXX {len(eintrag[3])} vs {len(alt1)}")
               #if len(titel) == 3:
               #     logger.info(f"zu kurz der Titel {crash}")
            refvh = VermerkObjekt(richtung, vz, parLevel, writeElement, flex, ref=ref)  # ref ist der Vermerk
            refvh.setValue(epl,kap,tgr,titel,erl,hgr,ogr,grp)
            if alt == eintrag[2] and alt1 == eintrag[3]:
                logger.info(f"   -- analyseString (Code DOPP) doppelter Eintrag für ein Titelobjekt {ref.adr=}  {op} {eintrag}")
                logger.info(f"      {ref.text=}")
                ansatzList[9] += 1
                #logger.info(f"      {crash}")
                #logger.info(f"XXX doppelt {xx}")
            alt = eintrag[2]
            alt1 = eintrag[3]
            theList.append(eintrag)
            #ogger.info(f"  -->Schreiben {eintrag} {ele=} {aktElement=} ")
            analyseStringReset(aktElement, epl, kap, tgr, titel, erl, hgr, ogr, grp)
            closeFlag = False

    if openFlag or firstFlag: # Daten liegen an
        if punkt: # extrawurst des Punktes
            #titel = titel[:3] + "X" + titel[3 + 1:]
            punkt = False
        titel = titel.replace(".", "X")
        eintrag = [vz, parLevel, f"{epl}.{kap}.{tgr}.{titel}:{erl}", f"{hgr}.{ogr}.{grp}", flex, writeElement, "x"]
        if onDeb:
            logger.info(f"  -->Schreiben im Nachlauf   {ele=} {aktElement=} {writeElement=} {eintrag}")
        theList.append(eintrag)
        ansatzList[21] += 1
        refvh = VermerkObjekt(richtung, vz, parLevel, writeElement, flex, ref=ref)
        refvh.setValue(epl, kap, tgr, titel, erl, hgr, ogr, grp)

    #for ele in theList:
    #    logger.info(f"   {op}       {ele=}")
    return theList

def analyseStringReset(aktElement,epl, kap, tgr, titel, erl, hgr, ogr, grp ):
    x = [epl, kap, tgr, titel, erl, hgr, ogr, grp]
    #logger.info(f"  -->ResetIn {aktElement=} {x=}")
    if aktElement == "EplX":
        kap = "00"
    if  aktElement == "EplX" or aktElement == "KapX":
        tgr = "00"
        hgr = "0"
        ogr = "00"
        grp = "000"
    if aktElement == "EplX" or aktElement == "KapX" or aktElement == "TgrX":
        titel = "00000"
        erl = "00"
    if aktElement == "EplX" or aktElement == "KapX" or aktElement == "TitX":
        tgr = "00"
        erl = "00"
    if aktElement == "HgrX":
        ogr = "00"
    if aktElement == "HgrX" or aktElement == "OgrX":
        grp = "000"
    #logger.info(f"  -->ResetOut {aktElement=} {x=}")
    return epl, kap, tgr, titel, erl, hgr, ogr, grp

# ============== Ende der Analyse ============================

def getText(parDict):
    # für Epl Kap AnlageKap
    #logger.info(f"  -->  text={parDict}")
    aktText = "Nix gefunden"
    if isinstance(parDict, dict):
        aktText = parDict["bezeichnung"]["zweck"]["text"]
    #logger.info(f"  -->  {aktText=}")
    #    tmp = cleanText(aktText[1])
    #    aktText[1] = tmp
    return cleanText(aktText)

def cleanText(parText):
    #s2 = parText.replace(".",". ")
    s3 = parText.replace("\n", " ")
    s4 = s3.replace("\ufeff", " ")
    s5 = s4.replace("\xa0", " ").replace("\u2010","").replace("\u2212"," ").replace("\u2013","") #.replace("\u0x9d","")
    s6 = unicodedata.normalize("NFC", s5)
    s7 = s6.replace("\u2192", " ")
    pos1 = re.search(r"\u2192", s6, flags=re.IGNORECASE)
    #if pos1 is not None:
    #    logger.info(f"   ---> clean 2192 {parText} ")

    result = " ".join(s7.split())
    return result

def getStuff(parDict, a=None, b=None, c=None, d=None, e=None):
    result = None
    if a is not None:
        if isinstance(parDict, dict):
            aDict = parDict.get(a)
            result = aDict
            if b is not None:
                if isinstance(aDict, dict):
                    bDict = aDict.get(b)
                    result = bDict
                    if c is not None:
                        if isinstance(bDict, dict):
                            cDict = bDict.get(c)
                            result = cDict
                            if d is not None:
                                if isinstance(cDict, dict):
                                    dDict = cDict.get(d)
                                    result = dDict
    return result

def getAsList(par):
    # Gibt String oder Dict gekapselt als Liste aus, Liste und None bleiben im Typ und ansonsten Meldung
    if isinstance(par, list):
        return par
    elif isinstance(par, dict):
        return [par]
    elif isinstance(par, str):
        return [par]
    elif par is None:
        return None
    else:
        logger.info(f"getAsList {par} typ {type(par)=} nicht vorgesehen")
        return None

#def writethestuff():
#    fieldList = fplConst.getFieldList()
#    fplConst.writeCSV(fieldList, outList)

def getAbstimmsummeEpl(v, ref=None):
    if not isinstance(v, dict):
        return 0,0
    einnahmen = "0"
    ausgaben = "0"
    try:
        ausgaben  = v["epl-ueberblick"]["epl-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]["@wert"]
    except:
        logger.info(f"   --- Abstimmung Ausgaben Epl ZZZZEEEE keine Datenübernahme ")
    try:
        einnahmen = v["epl-ueberblick"]["epl-ueb-einnahmen"]["einnahmen-art-liste"]["einnahmen-gesamt"]["zeile"]["entwurf"]["@wert"]
    except:
        logger.info(f"   --- Abstimmung Einnahmen Epl ZZZZEEEE keine Datenübernahme ")
    try:
        ref.setAbstimmungEinnahmen(int(einnahmen.strip()))
        ref.setAbstimmungAusgaben(int(ausgaben.strip()))
    except:
        Const.protokoll("Abstimmung der Epl: XML-Wert ist nicht nummerisch",f"{einnahmen=} {ausgaben=}","")
    return einnahmen, ausgaben

def getAbstimmsummeKap(v, ref=None):
    if not isinstance(v, dict):
        return 0,0
    einnahmen = 0
    ausgaben = 0
    # -- Ausgaben
    try:
        ausgaben  = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]["@wert"]
        #test = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]
        #logger.info(f"test={test=}")
        #test1 = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]
        #logger.info(f"test1={test1=}")
        #test2 = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]["@wert"]
        #logger.info(f"test2={test2=}")
    except:
        try:
            ausgaben =   v["kapitel-abschluss"]["kap-ausgaben"]["betraege"]["entwurf"]
            ausgaben = ausgaben.get("@wert")
        except:
            logger.info(f"   --- Abstimmung Ausgaben Kap ZZZZKKKK nicht gefunden  - keine Datenübernahme ")
        pass
    # --   Einnahmen
    try:
        einnahmen = v["kap-ueberblick"]["kap-ueb-einnahmen"]["einnahmen-art-liste"]["einnahmen-gesamt"]["zeile"]["entwurf"]["@wert"]
    except:
        try:
            einnahmen =   v["kapitel-abschluss"]["kap-einnahmen"]["betraege"]["entwurf"]
            einnahmen = einnahmen.get("@wert")
            #logger.info(f"einnahmen XXXXXXABCD XXXXXXXXXXXXXXXXX {einnahmen}")
        except:
            logger.info(f"   --- Abstimmung Einnahmen Kapitel ZZZZKKKK nicht gefunden - keine Datenübernahme ")
            pass

    inteinnahmen = 0
    intausgaben = 0
    try:
        inteinnahmen = int(einnahmen)
    except:
        Const.protokoll("Abstimmung Kapitel: XML-Wert Einnahmen ist nicht auf int umstellbar",f"{einnahmen=}","")
    try:
        intausgaben = int(ausgaben)
    except:
        Const.protokoll("Abstimmung Kapitel: XML-Wert Einnahmen ist nicht auf int umstellbar",f"{einnahmen=}","")
    try:
        ref.setAbstimmungEinnahmen(inteinnahmen)
        ref.setAbstimmungAusgaben(intausgaben)
    except:
        Const.protokoll("Abstimmung Kapitel: XML-Wert nicht numerisch",f"{einnahmen=} {ausgaben=}","")
    return einnahmen, ausgaben

def replacefett(path: str) -> None:
    import chardet
    """
    Liest die Datei ein, erkennt Encoding automatisch,
    ersetzt <fett>, </fett>, <br/> durch Leerzeichen
    und schreibt die Datei zurück.
    Achtung: überschreibt die Datei direkt.
    """
    # Datei binär einlesen
    with open(path, "rb") as f:
        raw = f.read()
    # Encoding automatisch erkennen
    result = chardet.detect(raw)
    encoding = result["encoding"] or "utf-8"
    logger.info(f"Erkanntes Encoding: {encoding}")
    # Datei im erkannten Encoding lesen
    text = raw.decode(encoding)
    # Zeilenweise ersetzen
    lines = text.splitlines(keepends=True)
    new_lines = []
    for line in lines:
        line = (
            line.replace("<fett>", " ")
                .replace("</fett>", " ")
                .replace("<br/>", "  ")
        )
        if "<ins>" in line:
            logger.info(f"XXUUXX   --> {line.strip()}")
        new_lines.append(line)
    # Datei wieder als UTF-8 speichern
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)


def replacefett2(path: str, encoding: str = "utf-8") -> None:
    """
    Liest die ganze Datei, ersetzt in jeder Zeile <fett> oder </fett> durch ""  und schreibt zurück.
    Grund: xmltodict zerlegt, aber wenn nur Zahlen fett gestellt sind, ist die Position in der Zeile nicht zuordenbar.
    Achtung: überschreibt die Datei direkt.
    """
    with open(path, "r",encoding=encoding) as f:
        lines = f.readlines()
    with open(path, "w",encoding=encoding) as f:
        for line in lines:
            f.write(line.replace("<fett>"," ").replace("</fett>"," ").replace("<br/>","  "))
            if line.find("<ins>") != -1:
                logger.info(f"XXUUXX   --> {line}")

if __name__ == ('__main__'):

    ansatzList = [0] *40
    work = os.path.dirname(__file__)
    print(work)
    work = r"C:\Users\georg\desktop\fpl"
    print(work)

    #
    work1 = os.path.join(work, "xmlfettfrei")
    #work1 = os.path.join(work, "xmls")
    #
    work2 = os.path.join(work1, "2026-2")
    #work2a = os.path.join(work1, "vorl25")
    #work2a = os.path.join(work1, "2025-2")
    #work2 = os.path.join(work1, "2024")
    #
    #work3 = os.path.join(work2, "druckstueck_einzelplan_09.xml")
    #work3 = os.path.join(work2, "druckvariante_einzelplan_09.xml")
    #work3 = os.path.join(work2, "epl10_a.xml")
    #work3a = os.path.join(work2a, "*.xml")
    work3 = os.path.join(work2, "*.xml")
    #
    logger.info(f"Verzeichnis {work3}")
    import glob

    print(repr(work))
    print(os.path.exists(work))
    print(os.listdir(work)[:20])
    print(glob.glob(work))

    #myfilelista = glob.glob(work3a)
    myfilelist = glob.glob(work3)
    myfilelist =  myfilelist
    #myfilelist = myfilelista  + myfilelist
    logger.info(f"Verzeichnis {myfilelist=}")
    filename = "test"
    for fx in myfilelist:
        #Test der Datei encodings
        #raw = open(fx, "rb").read()
        #print(raw[1000:2000])
        #break
        #replacefett(fx)
        logger.info(f"... {fx}")
        with open(fx, encoding="utf-8") as f:
            data = xmltodict.parse(f.read(), force_list=("kapitel",))

        # -- Filenamen rausfischen
        headerInfo = getStuff(data,a="liste",b="kopf-par",c="zbea",d="haushalt")
        headerJahr = ""
        if isinstance(headerInfo, dict):
            logger.info(f"Header: {headerInfo=}")
            filename = headerInfo.get("#text")
            tmp = filename.split()
            headerJahr = tmp[1]
            filename = filename.replace(" ", "")
        else:
            tmp = headerInfo.split()
            headerJahr = tmp[1]
            filename = headerInfo.replace(" ","")
        # -- Version rausfischen, den Filenamen auch dort reinschreiben
        headerVersion = getStuff(data,a="liste",b="kopf-par",c="guiadru",d="layout")
        headerVersion1 = headerVersion.replace(" ","")
        headerVersion2 = headerJahr + headerVersion1
        versionRef = Version.addVersion(headerVersion2)
        versionRef.setFilename(filename)
        logger.info(f"Header {headerVersion2=} Version {versionRef.version=} mit {filename=}")

        # -- je fx Listenteil
        dateiname = fx.split("\\")
        Const.protokoll("Datei",dateiname[-1],f"{headerInfo} Version {headerVersion1} ")
        extractEpl(data, f)
        logger.info(f"   ---  Ende Epl Abstimmung Ende Epl  ")
        logger.info(f"        Summe hier {ansatzList[16]=} {ansatzList[17]=}")

    # -- auswerten
    #for k,v in vermerkologieDict.items():
    #    logger.info(f"Vermerkologie .... {k=} {len(v)=}")
    anzahlVermerke = 0
    anzTitelOut = 0
    logger.info(f"--------------------------------")
    logger.info(f"Verzeichnis {len(Version.versionDict)=}")
    #  -- 3 Verarbeitung insgesamt je Version
    for version,versionRef in Version.versionDict.items():
        HaushaltsObjekt.genTitel(versionRef)
        HaushaltsObjekt.genNetto(versionRef)
        logger.info(f"Version {versionRef.version=} {versionRef.infoVersion()}")

        # -- 4 Protokollkrams
        anzahlVermerke = len(versionRef.invertedVermerkDict)
        anzTitelOut = len(versionRef.invertedTitelDict)
        anzahlErlaeuterung = len(versionRef.invertedErlDict)
        quelle = 0
        ziel = 0
        for k, v in versionRef.invertedVermerkDict.items():
            quelle += len(k.qNetto)
            ziel += len(k.zNetto)
        Const.protokoll("ermittelte Titel",f"{version} Quelle {quelle} (+)(-)","")
        Const.protokoll("ermittelte Titel",f"{version} Ziel {ziel} (+)","")
        #
        logger.info(f" === Abstimmung Kap und Summen Epl ===== ")
        for ref, v in versionRef.invertedKapDict.items():  # Kapitel
            if not ref.isAbstimmungOk:
                logger.info(
                    f"Kap {version}  {ref.getAdrCSV()}  {ref.isAbstimmungOk()} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}  EA {ref.getBetrag("EA")} AA {ref.getBetrag("AA")}")
            logger.info(f"     {ref.getAdrCSV()}  {ref.isAbstimmungOk()} Einnahmen90 {ref.getBetrag("E90")} Ausgaben90 "
                        f"{ref.getBetrag("A90")}  EA90 {ref.getBetrag("EA90")} AA90 {ref.getBetrag("AA90")} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}")
        for ref, v in versionRef.invertedEplDict.items():  # Epl
            logger.info(
                f"Epl {version} {ref.getAdrCSV()}  {ref.isAbstimmungOk()} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}  EA {ref.getBetrag("EA")} AA {ref.getBetrag("AA")}")

    # -- 4 Delta rausgeben
    Version.genDelta()
    deltaCSV = Fpl2CSV()
    Version.writeDelta(deltaCSV)
    deltaCSV.writeIt(filename="Delta")

    # -- 5 Ausgaben
    # CSV erstellen, Name aus letztem XML Vorspann siehe oben.
    for version, versionRef in Version.versionDict.items():
        filename = versionRef.getFilename()
        theCSV = Fpl2CSV()
        for k,v in versionRef.invertedHaushaltsObjektDict.items():
            theCSV.load(v)
        if filename is None:
            filename = "test" + version
        theCSV.writeIt(filename=filename)

    Const.protokoll("Gesamt","Einnahmen",ansatzList[0])
    Const.protokoll("      ","Ausgaben ",ansatzList[1])
    Const.protokoll("      ","Einnahmen Kap > 88",ansatzList[14])
    Const.protokoll("      ","Ausgaben Kap > 88",ansatzList[15])
    Const.protokoll("Titel" ,anzTitelOut,"")
    Const.protokoll("Erläuterungen",f"{ansatzList[22]}","")
    Const.protokoll("Vermerke", f"{ansatzList[21]}","")
    #Const.protokoll("Erläuterung im Vermerk ohne Referenz", {ansatzList[9]})
    #Const.protokoll("Erläuterung im Vermerk ohne Referenz", {ansatzList[9]})
    Fpl2CSV.writeProt(Const.protoFields,Const.protoTab, filename=filename)

    logger.info(f"Ende gelesen und geschrieben {anzTitelOut} ")
    logger.info(f"Summe Ansatz Einnahmen    {ansatzList[0]}   Ausgaben   {ansatzList[1]} ")
    logger.info(f"Summe Ansatz Einnahmen90  {ansatzList[14]}  Ausgaben90 {ansatzList[15]} ")
    logger.info(f"Vermerke: verbindlich {ansatzList[2]} Erläuterung {ansatzList[3]} beides {ansatzList[4]} Vermerke gesamt {ansatzList[20]} Erstelte VermerkObjekte {ansatzList[21]} ")
    logger.info(f"Vermerk-Erläuterung Referenz auf Erläuterung nicht gefunden {ansatzList[5]} gefunden {ansatzList[6]}  Erläuterungen gesamt   {ansatzList[22]}")
    logger.info(f"Erläuterung: ohne Text Format1 {ansatzList[7]} Format2  {ansatzList[8]}")
    logger.info(f"Doppelte Eintragungen für HVObjekte aufgrund der Vermerkanalyse {ansatzList[9]}")
