"""
File enthält statische Klassen, die aus den in Dict liegenden XML Daten die Einzelplan bis Titel anlegen.
die Haushaltsobjekte der Reihe nach anlegen (Epl, Kap, Tgr, Titel, Vermerke und Erläuterungen).
Die in den Vermerktexten liegenden Informationen sind getrennt in fpldemo abgelegt.
"""

import logging
import re

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

from fplObjects import Epl, Kap, Tgr, Titel, Vermerk, Erl
from fpl2util import Const
from fpldemo import Demo

class Extract:
    erlaeuterungDict = {}

    @staticmethod
    def extractEpl(data, filename):
        """
        Ermittelt Daten des Einzelplanes
        :param data:
        :param filename:
        :return:
        """
        # logger.info(f"   --> {filename} Start ")
        eplDict = data["liste"]["einzelplan"]
        aktAdr = eplDict["@adr"]
        aktEpl = eplDict["@epl"]
        aktText = Extract.getText(eplDict)
        eplRef = Epl(aktAdr, aktText)
        # -- export Text Epl
        # fplConst.loadEpl(outList, aktEpl, aktText)
        # Statistik
        logger.info(f"      EPL Abstimmung vor Epl {aktEpl} ")
        logger.info(f"          Summe hier {Const.anyCounter[16]=} {Const.anyCounter[17]=}")
        Const.anyCounter[16] = 0
        Const.anyCounter[17] = 0
        Extract.getAbstimmsummeEpl(eplDict, ref=eplRef)
        #  -- 1 Vermerke
        vermerkeEplE = Const.getStuff(data, 'liste', 'einzelplan', "einnahmen", "tit-vermerk")
        if vermerkeEplE is not None:
            logger.info(f"   --> Epl listeVermerkeEplE: {vermerkeEplE} gefunden !! {xx} ")
        #  --- Hypothese, die gibts nur in Ausgaben ...
        vermerkeEplA = Const.getStuff(data, 'liste', 'einzelplan', "ausgaben", "tit-vermerk")
        # vermerkeEpl = []
        if isinstance(vermerkeEplA, dict):
            result = Extract.extractVermerk(vermerkeEplA, "E", ref=eplRef)
            # vermerkeEpl.append(result)
            # logger.info(f"YTest... {vermerkeEpl}")
        if isinstance(vermerkeEplA, list):
            # logger.info(f"XTest... {vermerkeEpl}")
            for ele in vermerkeEplA:
                result = Extract.extractVermerk(ele, "E")
                # vermerkeEpl.append(result)
        # updateNonTitel(aktAdr,[aktAdr, aktText, vermerkeEpl])
        # -- 2 Kapitel in Einnahmen Ausgaben
        kapitelListe = data['liste']['einzelplan'][
            'kapitel']  # ["einnahmen-ausgaben-art"]#["tit-vermerk"]["haushaltsvermerk"]["block"]
        for kapitelDict in kapitelListe:
            # -- 1 Bezeichnung und Objekt in Dict anlegen
            aktAdr = kapitelDict["@adr"]
            aktEpl = kapitelDict["@epl"]
            aktKap = kapitelDict["@kap"]
            aktKapitelText = Extract.getText(kapitelDict)
            kapRef = Kap(aktAdr, aktKapitelText, ref=eplRef)
            # -- 2 Kapitel nach Excel und in Dict
            logger.info(f"--- Kapitel {aktAdr} {aktKapitelText}")
            # nonTitelDict.update({aktAdr: [aktAdr, aktKapitelText,[]]})  # Vermerke kommen später das ist der Platzhalter
            # loadKap(outList, aktEpl, aktKap , aktKapitelText)
            # --  3 Abstimmung
            logger.info(f"      Abstimmung altes Kapitel")
            logger.info(f"         Summe hier {Const.anyCounter[10]} {Const.anyCounter[11]}")
            logger.info(f"         Summe xml  {Const.anyCounter[12]} {Const.anyCounter[13]}")
            if str(Const.anyCounter[10]) != str(Const.anyCounter[12]):
                logger.info(f"              Summe Differenz")
            if str(Const.anyCounter[11]) != str(Const.anyCounter[13]):
                logger.info(f"              Summe Differenz ")
            #  aktueller Plan
            Const.anyCounter[10] = 0
            Const.anyCounter[11] = 0
            einnahmen, ausgaben = Extract.getAbstimmsummeKap(kapitelDict, ref=kapRef)
            Const.anyCounter[12] = einnahmen
            Const.anyCounter[13] = ausgaben
            # -- Ende Abstimmung
            logger.info(f"--- Kapitel {aktAdr} {aktKapitelText} Fortsetzung nach Abstimmung ")
            # -- 2 Einnahmen und Ausgaben als Tags enthalten den Rest
            # if aktKap == "05":
            #    logger.info(f"............{kapitelDict=}")
            for k, v in kapitelDict.items():
                # logger.info(f"===>  {k} ")
                if k == "einnahmen" or k == "ausgaben":
                    if isinstance(v, list):
                        for item in v:
                            if item["@meta"] != "flexibilisiert":
                                Extract.extractKapitelEinAus(item, k, kapRef=kapRef)
                            else:
                                Extract.extractKapitelEinAus(item, k, op="flex", kapRef=kapRef)
                    elif isinstance(v, dict):
                        Extract.extractKapitelEinAus(v, k, kapRef=kapRef)
                    else:
                        logger.info(f"--- Kapitel {k} {v}")
                        logger.info(f"{kyyy} ")

                elif k == "gg-vorjahr-weggefallen":
                    Extract.extractWeggefallen(v)
                elif k == "frueher-weggefallen":
                    Extract.extractFrueherWeggefallen(v)
                elif k == "anlage":
                    logger.info(f"--- Anlage(n) bei {k} mit  {type(v)=}")
                    vListe = Const.getAsList(v)  # Anlagen können
                    for anlage in vListe:
                        if isinstance(anlage, dict):
                            logger.info(f" --- Anlage vorhanden {anlage.get("@typ")}")
                            typ = anlage.get("@typ")
                            if typ == "kapitel":
                                # logger.info(f"--->>> Anlage mit {anlage}")
                                anlageKapitelListe = anlage.get("kapitel")
                                # logger.info(f"--->>> Anlage mit {anlage}")
                                for anlageKapitelDict in anlageKapitelListe:
                                    # -- Anlage Kapitel export
                                    aktAdrAnlage = anlageKapitelDict["@adr"]
                                    aktKapAnlage = anlageKapitelDict["@kap"]
                                    aktKapitelTextAnlage = Extract.getText(anlageKapitelDict)
                                    # nonTitelDict.update({aktAdrAnlage: [aktAdrAnlage, aktKapitelTextAnlage, []]})
                                    # loadKap(outList, aktEpl, aktKapAnlage, aktKapitelTextAnlage)
                                    kapRef = Kap(aktAdrAnlage, aktKapitelTextAnlage, ref=eplRef)

                                    # --- Abstimmung
                                    logger.info(f"      Abstimmung Kapitel")
                                    logger.info(
                                        f"           Summe gelesen {Const.anyCounter[10]} {Const.anyCounter[11]}")
                                    logger.info(
                                        f"           Summe in xml  {Const.anyCounter[12]} {Const.anyCounter[13]}")
                                    if str(Const.anyCounter[10]) != str(Const.anyCounter[12]):
                                        logger.info(f"               Differenz DIFFF ")
                                    if str(Const.anyCounter[11]) != str(Const.anyCounter[13]):
                                        logger.info(f"               Differenz DIFFF ")
                                    Const.anyCounter[10] = 0
                                    Const.anyCounter[11] = 0
                                    einnahmen, ausgaben = Extract.getAbstimmsummeKap(anlageKapitelDict, ref=kapRef)
                                    Const.anyCounter[12] = einnahmen
                                    Const.anyCounter[13] = ausgaben
                                    # -- Ende Abstimmung
                                    logger.info(f"--- Kapitel Anlagen {aktAdrAnlage} {aktKapitelTextAnlage}")
                                    logger.info(f"        mit Anlage {type(anlageKapitelDict)} ")
                                    for ka, va in anlageKapitelDict.items():
                                        if ka == "einnahmen" or ka == "ausgaben":
                                            # logger.info(f"    ....        Anlage {ka} {va}")
                                            if isinstance(va, list):
                                                for itema in va:
                                                    # logger.info(f"extractEpl --- Anlage extractKapitel (liste)")
                                                    if itema["@meta"] != "flexibilisiert":
                                                        Extract.extractKapitelEinAus(itema, ka, kapRef=kapRef)
                                                    else:
                                                        Extract.extractKapitelEinAus(itema, ka, op="flex",
                                                                                     kapRef=kapRef)
                                                    # extractKapitelEinAus(itema, ka, kapRef=kapRef)
                                            elif isinstance(va, dict):
                                                # logger.info(f"extractEpl --- Anlage extractKapitel (dict) ")
                                                Extract.extractKapitelEinAus(va, ka, kapRef=kapRef)
                                            else:
                                                # logger.info(f"extractEpl --- Anlage extractKapitel {itema}")
                                                logger.info(f"--- AnlageKapitel {ka} {va}")
                                                logger.info(f"Anlagekapitel Struktur", f"nicht verarbeitet", f"{va} ")
                                        elif ka == "anlage gg-vorjahr-weggefallen":
                                            Extract.extractWeggefallen(v)
                                        elif ka == "anlage frueher-weggefallen":
                                            Extract.extractFrueherWeggefallen(v)
                                        else:
                                            pass
                                else:
                                    pass
                                    # logger.info(f"KKKK00 Anlage ist nicht typ Kapitel {ka} {va}")
                else:
                    pass
                    # logger.info(f"KKKK0 Info --- Kapitel Pfad {k=} nicht verabreitet")

    @staticmethod
    def extractKapitelEinAus(inkap, text, op=None, kapRef=None):
        """
        Extraktion unterhalb des Kapitels die Tags für Einnahmen oder Ausgaben
        :param inkap:
        :param text:
        :param op:
        :param kapRef:
        :return:
        """
        # logger.info(f"extract KapitelEinAus {text=} {inkap}")

        # -- 0 vorweg Anzeige ggf. FlexEinnahmen-Ausgaben
        if op is not None:  # op waren flex Kapitel, siehe extractEpl, falls diese gesondert behandelt werden sollten...
            pass  # ... was aber nicht passiert
            # logger.info(f"  --> extractKapitel{type(inkap)=} sollten Flex Ausgaben sein " )

        if isinstance(inkap, dict):
            # -- zum KapitelEinnahmen oder Ausgaben oder Anlagen die Auswertung
            aktAdr = inkap.get("@adr")

            #  -- Vermerke und abhängig die Erläuterungen, sind nur Format 1 normale Erläuterungen vorgesehen
            kapitelVermerke = Const.getStuff(inkap, "tit-vermerk")
            if kapitelVermerke is not None:
                resultList = Extract.extractVermerk(kapitelVermerke, "K", ref=kapRef)
                # -- Erläuterungen nur dann, wenn auch Vermerke im Spiel sind ...
                gesamtErl = Const.getStuff(kapitelVermerke, "erlaeuterung", "edt", "block")
                erlOut = Extract.extractErlaeuterung(gesamtErl, aktAdr, ref=kapRef)
                # resultList und erlOut sind Tabellen, die auf dieser Ebene keine Rolle mehr haben

            # -- 3. EinAusgaben-Art
            kapitelEinnahmenAusgaben = Const.getAsList(Const.getStuff(inkap, "einnahmen-ausgaben-art"))
            if kapitelEinnahmenAusgaben is not None:
                for item in kapitelEinnahmenAusgaben:
                    titelList = Const.getAsList(Const.getStuff(item, "titel"))
                    if titelList is not None:
                        Extract.extractTitel(titelList, ref=kapRef)

            # -- 4.  Tgr
            kapitelTgrList = Const.getAsList(Const.getStuff(inkap, "titelgruppe"))
            # logger.info(f"AAA  TgrVermerkSuche   --> {kapitelTgr=} ")
            if kapitelTgrList is not None:
                for itemx in kapitelTgrList:
                    # logger.info(f"YYY nach TgrVermerkSuche   --> {itemx=} ")
                    # -- die Titelgruppe
                    aktAdr = itemx.get("@adr")
                    aktea = itemx.get("@ea")
                    aktTgr = itemx.get("@tgr")
                    aktText = Extract.getText(itemx)
                    tgrRef = Tgr(aktAdr, aktTgr, aktText, aktea, ref=kapRef)
                    # logger.info(f"XXX vor TgrVermerkSuche   --> {itemx=} ")
                    # -- Vermerke
                    titelgruppeVermerke = Const.getStuff(itemx, "tit-vermerk")
                    # resultList = []
                    if titelgruppeVermerke is not None:
                        result = Extract.extractVermerk(titelgruppeVermerke, "TGR", ref=tgrRef)
                        # resultList.append(result)
                    # logger.info(f"extract Kapitel TGR ResultList:{aktAdr} {resultList}")
                    #
                    # erlOutList = []
                    gesamtErl = Const.getStuff(titelgruppeVermerke, "erlaeuterung", "edt", "block")
                    erlOut = Extract.extractErlaeuterung(gesamtErl, aktAdr, ref=tgrRef)

                    titelList = Const.getAsList(Const.getStuff(itemx, "titel"))
                    if titelList is not None:
                        # logger.info(f"BBB Titel aus TitelgruppeSuche   --> {titel=} ")
                        # pass
                        Extract.extractTitel(titelList, ref=tgrRef)

            # -- Titel in Anlagen, flex Titel
            titelList = Const.getAsList(Const.getStuff(inkap, "titel"))
            if titelList is not None:
                for titel in titelList:
                    Extract.extractTitel(titel, ref=kapRef)
        else:
            logger.info(f"   -->> XXX Kapitel ist kein Dict : {inkap} {bbb}")

    @staticmethod
    def extractTitel(paraTitel, ref=None):
        # einzelner oder Liste der Titel
        listTitel = Const.getAsList(paraTitel)
        for item in listTitel:
            # logger.info(f" -- Titel={item}")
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
            # titelInList.append(adr) # Abstimmung
            titelRef = Titel(adr, tgr=tgr, ref=ref)
            titelRef.setBereichskennzeichen(bereichsausnahme)
            titelRef.setFunktion(funktion)
            titelRef.setFlexKennzeichen(flexibilisiert)
            ###
            # -  zweck
            tmp = Const.getAsList(item["zweck"]["text"])
            # logger.info(f"Beginn Titel: {adr} {tgr=}" )
            tmpZweck = ""
            for ele in tmp:  # 120168423 in 2024 lässt grüßen
                if isinstance(ele, str):
                    tmpZweck = tmpZweck + ele
                elif isinstance(ele, dict):
                    tmpZweck = tmpZweck + ele["#text"]
                else:
                    Const.protokoll(f"Zweckbestimmung Titel {adr}", f"keine ermittelt",
                                    f"keine aus zeile {tmp} in {ele} ermittelt")
            zweck = Const.cleanText(tmpZweck)
            ###
            titelRef.setZweck(zweck)
            ###
            # -- Beträge Einnahmen Ausgaben
            betragEinnahme = ""
            betragAusgabe = ""
            betraege = item.get("betraege")
            betragSollDict = betraege.get("entwurf")
            # betragIstDict = betraege.get("ist") # brauchen wir aktuell nicht
            betragRestDict = betraege.get("rest")
            # -- Betrag Soll
            if betragSollDict is not None:
                tmp = betragSollDict.get("@wert")
                # Abstimmung hier
                tmp1 = Const.cleanText(tmp)
                betragCheck = tmp1.strip().replace(" ", "").replace("-", "")
                vz = 1
                if tmp1[0:1] == "-":
                    # logger.info(f"Vorzeichen negativ...")
                    vz = -1
                if betragCheck.isdigit():
                    abstimmbetrag = int(betragCheck) * vz
                    if ea == "e":
                        if kap > "88":
                            Const.anyCounter[14] += abstimmbetrag
                        else:
                            Const.anyCounter[16] += abstimmbetrag
                            Const.anyCounter[0] += abstimmbetrag

                        Const.anyCounter[10] += abstimmbetrag
                        betragEinnahme = tmp1
                        ###
                        titelRef.setBetrag("E", abstimmbetrag)
                        betragAusgabe = 0
                    elif ea == "a":
                        if kap > "88":
                            Const.anyCounter[15] += abstimmbetrag
                        else:
                            Const.anyCounter[17] += abstimmbetrag
                            Const.anyCounter[1] += abstimmbetrag

                        Const.anyCounter[11] += abstimmbetrag
                        betragEinnahme = 0
                        betragAusgabe = tmp1
                        # titelRef.setbetragA(betragAusgabe)
                        titelRef.setBetrag("A", abstimmbetrag)
                    else:
                        Const.protokoll("Titel EA Kennzeichen", f"{ea} nicht e/a ...",
                                        f"Betrag nicht zugeordnet - ggf. Abstimmfehler")
                else:
                    Const.protokoll("Titel Betrag nicht Ziffern", f"Titel {adr}",
                                    f"Werte aus {tmp}, aufbereitet {betragCheck}")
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
            else:  #
                betragRest = "-"
            titelRef.betragR = betragRest

            # --  ve
            veListe = item.get("ve")
            if isinstance(veListe, list):
                pass
            elif veListe is None:
                pass
            else:
                veListe2 = Const.getStuff(veListe, "zeile")
                zeileDaten = False
                for ele in veListe2:
                    # logger.info(f"... ve {type(ele)} {ele=}")
                    if ele["text"] == "davon fällig:":
                        zeileDaten = True
                        continue
                    if zeileDaten:
                        tmpa = ele["text"]["#text"]
                        jahr = tmpa.replace("im Haushaltsjahr ", "").replace(" bis zu", "")
                        betrag = ele["betrag"]["@wert"]
                        # veListOut.append([jahr, betrag])
                        ###
                        titelRef.addVE(jahr, betrag)
                        ###
                        if len(jahr) > 4:
                            # logger.info(f"... ve künftigeJahre {jahr} {betrag} {tmp}")
                            pass  # hier kann auch das Jahr anders gesetzt werden

                # logger.info(f"... ve {veListOut=}")

            # -- Vermerke, update im Vermerk
            vermerkOut = Extract.extractVermerk(item, "T", ref=titelRef)

            # -- erläuterung normal 2 spaltig
            gesamtErl = Const.getStuff(item, "erlaeuterung", "edt", "block")
            erlOut = Extract.extractErlaeuterung(gesamtErl, adr, ref=titelRef)

            # -- Erläuterung xx Förderung
            gesamtErl1 = Const.getAsList(Const.getStuff(item, "erlaeuterung", "zeliste"))
            erlOut2 = Extract.extractErlaeuterung2(gesamtErl1, adr, ref=titelRef)

            # -- Erläuterung mitveranschlagt
            titelMitList = []
            mitveranschlagtListe = Const.getAsList(Const.getStuff(item, "erlaeuterung", "tmp", "block", "erl-zeile"))
            if mitveranschlagtListe is not None:
                for ele in mitveranschlagtListe:
                    eleList = ele.get("spalte")
                    if isinstance(eleList, list):
                        titelmv = ""
                        betragmv = ""
                        for ele1 in eleList:
                            if ele1.get("@nr") == "1":
                                titelmv = Const.cleanText(ele1.get("text"))
                            if ele1.get("@nr") == "2":
                                betragmv = ele1.get("text")
                        titelMitList.append([titelmv, betragmv])
                # logger.info(f"... mitveranschlagt {titelMitList=}")
            titelRef.setMitveranschlagt(titelMitList)

            # logger.info(f"---- Titel {adr} {flexibilisiert} {betragEinnahme} {betragAusgabe} {len(vermerkOut)=} {len(erlOut)=} {len(erlOut2)=}")

            if len(vermerkOut) > 0:
                Extract.analyseCrossNr2(ref=titelRef)
                if len(erlOut) == 0 and len(erlOut2) == 0:
                    # logger.info(f"XX--YY Vermerknr  {vermerkOut=}")
                    for j, vermerkZeile in enumerate(vermerkOut):  # je Vermerk
                        if len(vermerkZeile[-4]) > 0:
                            Const.proto(titelRef.adr, f"Vermerk ohne Erl {vermerkZeile[8]} ohne Erl",
                                        vermerkZeile[10])  #
                            logger.info(f"ERL   {vermerkZeile=}")
                            # vermerkOut[j][13].append(["", "ohne Erl", ""])
                            logger.info(
                                f"FXF ERL ohne Erläuterungen - trotz Vermerk {vermerkZeile[10]} Erläuterungen fehlen.. ")
                            logger.info(f"        {vermerkZeile}")
                            Const.anyCounter[6] += 1
                        else:
                            pass

    @staticmethod
    def extractErlaeuterung(gesamtErl, adr, ref=None):
        erlOut = []
        if gesamtErl is not None:
            # einer im Dict, sonst liste der Dicts,
            gesamtErl1 = Const.getAsList(gesamtErl)
            # logger.info(f"EEEEG Ausgangsdaten {gesamtErl}")
            for einzelneErl in gesamtErl1:
                # logger.info(f"EEEE1  {einzelneErl.get("@typ")=} {einzelneErl=}")
                #  typ der Erl
                tmp = einzelneErl.get("@typ")
                typ = Const.cleanText(tmp)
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
                erlZeilen = Const.getAsList(tmp)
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
                                    text = Const.cleanText(text)
                                    erlList.append(text)
                        elif isinstance(spalte, dict):
                            tmptext = spalte.get("#text")
                            if tmptext is None:
                                erlText = spalte.get("fett")  # Das Tag ist gelöscht...
                                if erlText is None:
                                    # logger.info(f"   ---  extractErlaeuterung1 kein Text   {adr} {typ=} {spalte=} {tmptext=} ")
                                    # logger.info(f"     XX {zeile=}  ")
                                    # logger.info(f"     XX {einzelneErl=}")
                                    # logger.info(f"     XX {erlZeilen=}")
                                    continue  # nicht übernehemn
                                elif isinstance(erlText, list):
                                    erlText = Const.cleanText(" ".join(erlText))
                                elif isinstance(erlText, str):
                                    erlText = Const.cleanText(erlText)
                                else:
                                    pass
                                    # logger.info(f"FXF ERL21 {adr} {typ=} {spalte=} {erlText=} ")
                            elif isinstance(tmptext, list):
                                erlText = Const.cleanText(" ".join(tmptext))
                            elif isinstance(tmptext, str):
                                erlText = Const.cleanText(tmptext)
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
                            Const.anyCounter[7] += 1
                        if isinstance(erlText, dict):
                            erlText = erlText.get("unterstrich")
                            logger.info(f"erltext {erlText=} ")
                            # logger.info(f"erltext {abx=} ")
                        # -- cleaning
                        erlText1 = Const.cleanText(erlText)
                        erlListClean = []
                        for ele1 in erlList:
                            erlListClean.append(Const.cleanText(ele1))
                        erlAnsatzClean = Const.cleanText(erlAnsatz)
                        if neunr is None:
                            neunr = ""
                        neunrClean = Const.cleanText(neunr)
                        if nr is None:
                            nr = ""
                        nrClean = Const.cleanText(nr)
                        eintrag = [typ, adr, nrClean, neunrClean, erlText1, erlAnsatzClean, erlListClean, [], []]
                        # logger.info(f"extractErlaeuterung  {eintrag[2]=}  {eintrag[3]=}  {eintrag=} ")
                        ###
                        Const.anyCounter[22] += 1

                        erlRef = Erl(adr, "1", ref=ref)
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
                                        # logger.info(f"   --- extractErlaeuterung  keine ordentliche Nr im {eintrag}")
                        erlOut.append(eintrag)
                # ??
                if len(erlOut) > 0:
                    tmpList = Extract.erlaeuterungDict.get(typ)
                    if tmpList is None:
                        Extract.erlaeuterungDict.update({typ: [erlOut]})
                    else:
                        tmpList.append(erlOut)
                        Extract.erlaeuterungDict.update({typ: tmpList})
        return erlOut

    @staticmethod
    def extractErlaeuterung2(gesamtErl, adr, ref=None):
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
                tabelle = Const.getAsList(gesamtErl1.get("tabelle"))
                if onDeb:
                    logger.info(f"  je gesamtErl {erlTyp=} und jetzt  {gesamtErl1}")
                    logger.info(f"         Ermittelt {tabelle=} ")
                if tabelle is not None:
                    for itemTabelle in tabelle:  # je Tabelle in zeliste
                        if onDeb:
                            logger.info(f"    jeweils itemTabelle   {itemTabelle=}")
                        # typ = itemTabelle.get("@info")
                        # if typ is None:
                        #    logger.info(f"   --> extractErlauterung2  Tabelle ohne Typ {itemTabelle=}")
                        zeEintrag = Const.getAsList(itemTabelle.get("ze"))
                        # normalFall
                        Extract.extractErlaeuterung2a(ref.adr, zeEintrag, erlTyp, ref=ref, erlOut2=erlOut2, onDeb=onDeb, op="1")
                        # Sonderfall versteckt hinter
                        eintragInAusland = Const.getAsList(Const.getStuff(itemTabelle, "inausland"))
                        if eintragInAusland is not None:
                            if onDeb:
                                logger.info(f" {ref.adr}  XXXXXXXXXXXXXX  {eintragInAuslan}")
                            for ele in eintragInAusland:
                                zeEintragLand = Const.getAsList(Const.getStuff(ele, "ze"))
                                if zeEintragLand is not None:
                                    Extract.extractErlaeuterung2a(ref.adr, zeEintragLand, erlTyp, ref=ref, erlOut2=erlOut2,
                                                          onDeb=onDeb,
                                                          op="2")

        return erlOut2

    @staticmethod
    def extractErlaeuterung2a(adr, zeEintrag, typ, ref=None, erlOut2=None, onDeb=True, op=""):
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
                Const.protokoll(f"Erläuterung {adr}", f"Zeile {tmptext}", f"nicht übernommen")
                continue
            text = Const.cleanText(text)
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
                Const.anyCounter[8] += 1
            if nr is not None:
                zeEintrag = [typ, adr, nr, "", text, ansatz, "", [], []]
                if onDeb:
                    logger.info(f"                {zeEintrag=}")
                erlRef = Erl(adr, "2", ref=ref)
                erlRef.setErlNr(nr)
                erlRef.setText(text)
                erlRef.setErlTyp(typ)
                erlRef.setErlBetrag(ansatz)
                Const.anyCounter[22] += 1
                erlOut2.append(zeEintrag)
                # logger.info(f"    ===>     {zeEintrag=}")
        tmpList = Extract.erlaeuterungDict.get(typ)
        if tmpList is None:
            Extract.erlaeuterungDict.update({typ: [erlOut2]})
        else:
            tmpList.append(erlOut2)
            Extract.erlaeuterungDict.update({typ: tmpList})

    @staticmethod
    def extractVermerk(paraVermerk, parObjekt, ref=None):
        # logger.info(f"  -->  paraVermerk={paraVermerk} {type(paraVermerk)=} " )
        resultList = []
        if isinstance(paraVermerk, dict):
            adr = paraVermerk["@adr"]
            epl = paraVermerk["@epl"]
            kap = paraVermerk["@kap"]
            ea = paraVermerk["@ea"]
            tgr = paraVermerk["@tgr"] + ea
            titel = paraVermerk.get("@titel")  # nicht bei Titelgruppe gesetzt
            # logger.info(f"  -->  Vermerke für epl={epl} kap={kap} tgr={tgr} titel={titel}")
            vermerkeList = Const.getAsList(Const.getStuff(paraVermerk, "haushaltsvermerk", "block"))
            if vermerkeList is None:
                return resultList  # ohne halt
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
                vermerkArt = Const.cleanText(item.get("@info"))

                # -- 2 String bauen
                vermerketext = Const.getStuff(item, "text")
                tmptext = ""
                if isinstance(vermerketext, list):
                    for item2 in vermerketext:
                        if isinstance(item2, dict):  # fett zB
                            tmptext = " " + item2["#text"] + " "
                        else:
                            tmptext = item2
                        s = s + tmptext
                elif isinstance(vermerketext, str):
                    # logger.info(f"{adr} {vermerketext=} ")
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
                            # s = "Nix"
                            logger.info(f"    {s=} {s1=}  {vermerketext=} -- ohne --")
                # if adr == "300468570":
                #    logger.info(f"  Text in  {vermerketext=} ")
                #    logger.info(f"  Text out {s=}  ")
                tmp = s.replace("Nr.", "NrX")
                s4 = tmp + " "  # Const.cleanText(tmp)
                # logger.info(f"  -->  {s4=} ")
                # -- verbindlich oder nicht extrahieren
                #    ab 2025 sind die VVE in der Vermerkklasse besser aufzufinden
                vb = ""
                pos1 = re.search(r" verbindlich", s4, flags=re.IGNORECASE)
                if pos1:
                    if re.search(r"verbindlich. ", s4):
                        vb = "vb1"
                        # logger.info(f"  XverbindlichX {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
                    elif re.search(r"sind verbindlich", s4):  # re.search(r"sind.", s4, flags=re.IGNORECASE):
                        vb = "vb2"
                        # logger.info(f"  YverbindlichY {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
                    else:
                        vb = "vb3"
                        # logger.info(f"  RverbindlichY {vermerknr} {vermerkTyp} {s4=}  {pos1=}")
                if vb > "":
                    Const.anyCounter[2] += 1
                # -- suchen der Erläuterung hier
                erl = ""
                erlList = Extract.findTextErlaeuterung(s4)
                #
                s4 = Const.cleanText(tmp)
                if len(s4) == 0:  # keine Übernahme eines Vermerkes ohne Text
                    return resultList
                # -
                if vb > "" and erl > "":
                    Const.anyCounter[4] += 1

                # -- fortschreiben
                erlInfo = []  # Feedback der Erläuterung
                # eintrag = [parObjekt, adr 1, epl 2, kap 3, tgr 4, titel 5, vermerkTyp 6, vermerkArt 7, vermerknr 8, s4 9, erlList 10, erl 11, vb 12, erlInfo 13] # in analyse from 14  from t0 15 rest 16
                eintrag = [parObjekt, adr, epl, kap, tgr, titel, vermerkTyp, vermerkArt, vermerknr, s4, erlList, erl,
                           vb, erlInfo]  # in analyse 13 werden titelin titelout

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
                # vermerkRef.addErlInfo(erlInfo)
                vermerkRef.setVerbindlich(vb)
                Const.anyCounter[20] += 1

                # vb festlegen
                # - vb wird oben hier gesetzt für Vermerk
                # - erlList wird hier gesetzt
                # - erlinfo wird im Titel durch Aufruf der Crossanalyse gesetzt enthält "Nr. Erl Status E1 E2 Nr des Vermerks]
                #
                fromList, toList, restList = Demo.analyseVermerk(eintrag,
                                                                 ref=vermerkRef)  # return [fromList, toList, cat, richtung, betragInfo]
                eintrag.append(fromList)
                eintrag.append(toList)
                eintrag.append(restList)

                resultList.append(eintrag)

                """
                tmpList = vermerkologieDict.get(vermerkTyp)
                if tmpList is None:
                    vermerkologieDict.update({vermerkTyp:[eintrag]})
                else:
                    tmpList.append(eintrag)
                    vermerkologieDict.update({vermerkTyp:tmpList})
                """
        else:
            logger.info(f"extractVermerke kein Dict für Vermerke {paraVermerk=}")
        return resultList

    # --------------- Hier weitere Funktionen
    def findTextErlaeuterung(s4):
        pos2 = re.search(r"Erläuterung", s4, flags=re.IGNORECASE)
        erlList = []
        if pos2:
            Const.anyCounter[3] += 1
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

    @staticmethod
    def extractWeggefallen(kap):
        # logger.info(f"  -->  weggefallen {type(kap)=} ")
        titelListe = Const.getAsList(Const.getStuff(kap, "titel"))
        # logger.info(f"{titelListe} ")
        if titelListe is not None:
            for item in titelListe:
                # logger.info(f"      --- weggefallener Titel  {item.get("@adr")}  ")
                adr = item.get("@adr")
                refTitel = Titel(adr)
                refTitel.setStatus("W")

    @staticmethod
    def extractFrueherWeggefallen(kap):
        logger.info(f"  -->  frueher weggefallen{type(kap)=}")
        titelListe = Const.getAsList(Const.getStuff(kap, "titel"))
        if titelListe is not None:
            for item in titelListe:
                # logger.info(f"      --- früher weggefallener Titel  {item.get("@adr")}  ")
                adr = item.get("@adr")
                refTitel = Titel(adr)
                refTitel.setStatus("F")
        return

    @staticmethod
    def getAbstimmsummeEpl(v, ref=None):
        if not isinstance(v, dict):
            return 0, 0
        einnahmen = "0"
        ausgaben = "0"
        try:
            ausgaben = \
            v["epl-ueberblick"]["epl-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"][
                "@wert"]
        except:
            logger.info(f"   --- Abstimmung Ausgaben Epl ZZZZEEEE keine Datenübernahme ")
        try:
            einnahmen = \
            v["epl-ueberblick"]["epl-ueb-einnahmen"]["einnahmen-art-liste"]["einnahmen-gesamt"]["zeile"]["entwurf"][
                "@wert"]
        except:
            logger.info(f"   --- Abstimmung Einnahmen Epl ZZZZEEEE keine Datenübernahme ")
        try:
            ref.setAbstimmungEinnahmen(int(einnahmen.strip()))
            ref.setAbstimmungAusgaben(int(ausgaben.strip()))
        except:
            Const.protokoll("Abstimmung der Epl: XML-Wert ist nicht nummerisch", f"{einnahmen=} {ausgaben=}", "")
        return einnahmen, ausgaben

    @staticmethod
    def getAbstimmsummeKap(v, ref=None):
        if not isinstance(v, dict):
            return 0, 0
        einnahmen = 0
        ausgaben = 0
        # -- Ausgaben
        try:
            ausgaben = \
            v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"][
                "@wert"]
            # test = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]
            # logger.info(f"test={test=}")
            # test1 = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]
            # logger.info(f"test1={test1=}")
            # test2 = v["kap-ueberblick"]["kap-ueb-ausgaben"]["ausgaben-art-liste"]["ausgaben-gesamt"]["zeile"]["entwurf"]["@wert"]
            # logger.info(f"test2={test2=}")
        except:
            try:
                ausgaben = v["kapitel-abschluss"]["kap-ausgaben"]["betraege"]["entwurf"]
                ausgaben = ausgaben.get("@wert")
            except:
                logger.info(f"   --- Abstimmung Ausgaben Kap ZZZZKKKK nicht gefunden  - keine Datenübernahme ")
            pass
        # --   Einnahmen
        try:
            einnahmen = \
            v["kap-ueberblick"]["kap-ueb-einnahmen"]["einnahmen-art-liste"]["einnahmen-gesamt"]["zeile"]["entwurf"][
                "@wert"]
        except:
            try:
                einnahmen = v["kapitel-abschluss"]["kap-einnahmen"]["betraege"]["entwurf"]
                einnahmen = einnahmen.get("@wert")
                # logger.info(f"einnahmen XXXXXXABCD XXXXXXXXXXXXXXXXX {einnahmen}")
            except:
                logger.info(f"   --- Abstimmung Einnahmen Kapitel ZZZZKKKK nicht gefunden - keine Datenübernahme ")
                pass

        inteinnahmen = 0
        intausgaben = 0
        try:
            inteinnahmen = int(einnahmen)
        except:
            Const.protokoll("Abstimmung Kapitel: XML-Wert Einnahmen ist nicht auf int umstellbar", f"{einnahmen=}", "")
        try:
            intausgaben = int(ausgaben)
        except:
            Const.protokoll("Abstimmung Kapitel: XML-Wert Einnahmen ist nicht auf int umstellbar", f"{einnahmen=}", "")
        try:
            ref.setAbstimmungEinnahmen(inteinnahmen)
            ref.setAbstimmungAusgaben(intausgaben)
        except:
            Const.protokoll("Abstimmung Kapitel: XML-Wert nicht numerisch", f"{einnahmen=} {ausgaben=}", "")
        return einnahmen, ausgaben

    @staticmethod
    def analyseCrossNr2(ref=None):
        '''
        Zuordnung und Vergleich der Nummern: Vermerk vs Erläuterungen
        '''
        onDeb = False
        # if ref.adr == "050468747":  # eijeijei Tag inausland
        # if ref.adr == "300389460": # Referenz... Titel mit referenzierter Erläuterung
        # if ref.adr == "021211999": # Referenz... Titel mit referenzierter Erläuterung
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
                logger.info(
                    f"  {ref.adr} {vermerkRef.getVermerkNr()} hat als gefundene Erl-Suchliste  {vermerkRef.erlNrSuch}")  # die Suchliste
            for vermerkSuch in vermerkRef.erlNrSuch:  # je SuchNr des Textes der Erläuterung
                treffer = False
                nrVermerkList = vermerkSuch.split(".")
                if onDeb:
                    logger.info(f"  Je VErl {vermerkSuch=} der Punktgeteilte... {nrVermerkList=}")
                # -- 1 Suchen
                for i, erlRef in enumerate(ref.erlList):  # jede Zeile der Erläuterung
                    nrErlList = erlRef.erlNr.split(".")
                    if onDeb:
                        logger.info(
                            f"       Je ErläuterungsNr  {erlRef} fortlaufend hier {i=} deren Punktgeteilte... {nrErlList=}")
                        logger.info(f"               hier die ganze Erläuterung  {erlRef}")
                    if len(nrErlList) < len(nrVermerkList):
                        if onDeb:
                            logger.info(
                                f"               Erläuterung Ko, denn es fehlen Punkte... {nrErlList} {nrVermerkList} ")
                        continue  # Vermerk hat mehr Punkte als die Erläuterung, passt nicht
                    isOk = True
                    for k, vermerkZahl in enumerate(nrVermerkList):  # je Zahl im Vermerk
                        vermerkZahl = vermerkZahl.strip().lstrip("0")
                        erlZahl = nrErlList[k].strip().lstrip("0")  # Zahl in der Erläuterung
                        if onDeb:
                            logger.info(
                                f"                            Punktgeteit an Nr {k} {vermerkZahl=} in {nrVermerkList=} ")
                            logger.info(
                                f"                            Punktgeteit an Nr {k} {erlZahl=} in {nrErlList=} ")
                        if erlZahl != vermerkZahl:
                            isOk = False
                    if isOk:
                        #  - update Vermerk
                        x = vermerkRef.erlDict.get(erlRef.erlNr)
                        if x is not None:
                            Const.protokoll(f"Hinweis zu {vermerkRef.adr} Nr {vermerkRef.getVermerkNr()}",
                                            "doppelte Nennung Erläuterung", "")
                        vermerkRef.erlDict.update({erlRef.erlNr: erlRef})
                        # update Erläuterung
                        tmpList = erlRef.vermerkDict.get(vermerkRef.getVermerkNr())
                        if tmpList is None:
                            tmpList = []
                        tmpList.append(vermerkRef)
                        erlRef.vermerkDict.update({vermerkRef.getVermerkNr(): tmpList})
                        Const.anyCounter[6] += 1
                        if onDeb:
                            logger.info(
                                f" TTT Treffer {vermerkRef.getAdrCSV()} nr {vermerkRef.getVermerkNr()} suchte {vermerkSuch} fand  {erlRef.erlNr}")
                            logger.info(f"     Eintrag in {erlRef.vermerkDict=}")
                        treffer = True
                        break
                # -- 2 verarbeiten
                if treffer:
                    if onDeb:
                        logger.info(
                            f"                Treffer war für die eine Erläuterung gefunden {vermerkSuch} mit  {erlRef.erlNr}")
                    continue
                else:
                    Const.protokoll(ref.getAdrCSV(),
                                    f"Vermerk sucht Erläuterung Nr. {vermerkSuch} in {vermerkRef.getAdrCSV()}  {vermerkRef.vermerkNr}",
                                    f"Anzahl Zeilen Erläuterung")
                    Const.anyCounter[5] += 1
        return

    @staticmethod
    def getText(parDict):
        # für Epl Kap AnlageKap
        # logger.info(f"  -->  text={parDict}")
        aktText = "Nix gefunden"
        if isinstance(parDict, dict):
            aktText = parDict["bezeichnung"]["zweck"]["text"]
        # logger.info(f"  -->  {aktText=}")
        #    tmp = Const.cleanText(aktText[1])
        #    aktText[1] = tmp
        return Const.cleanText(aktText)

