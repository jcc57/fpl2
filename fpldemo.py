"""
Klasse (statisch) für die Analyse der Vermerke und deren Objekten
"""

from fplObjects import VermerkObjekt
from fpl2util import Const
import logging
import re

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class Demo:
    """
    Analyse der Vermerktexte, um die Vermerkobjekte zu erzeugen
    """

    @staticmethod
    def analyseVermerk(parVermerk, ref=None):
        """

        :param parVermerk:
        :param ref:
        :return:
        """

        # Analyse je Vermerk zum Titel, ref ist der Vermerk
        parTyp = parVermerk[6]
        parKennung = ref.getVermerkKennung()
        parLevel = parVermerk[0]  # T TGR EPL KAP usw.
        adr = parVermerk[1]
        epl = parVermerk[2]
        kap = parVermerk[3]
        tgr = parVermerk[4]
        titel = parVermerk[5]
        #
        fromList = []
        toList = []
        # -- 1 Zerlegen des Textes in aufbereitete Teilsätze
        satzList = Demo.getSatzList(parVermerk)
        # -- 2 Zerlegen ersten Satz in eine Wortliste
        wList = satzList[0].split()
        teila = ""
        teilb = ""
        i = 0
        ok = ""  # okInfo aus der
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
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])

        elif parTyp == "07" or parTyp == "08":
            text = ["Die", "übertragbar"]
            op = "a"
            if wList[0] == text[0]:
                if parTyp == "07":
                    cat = "Ansatz übertragbar"
                else:
                    cat = "Ansatz nicht übertragbar"
                cata = "dieser"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            else:
                ok = (f"nicht identifiziert, {teila}")

        elif parTyp == "09":
            text = ["Einsparungen", "Mehrausgaben"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "Einsparungen"
                cata = "abgebend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            elif wList[0] == text[1]:
                cat = "Mehrausgaben"
                catb = "empfangend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[1], text[0])
            else:
                logger.info(f"Satz  mit {text} unvollständig...")

        elif parTyp == "10":
            text = ["Einsparungen", "Deckung", "Die"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "Einsparungen VE"
                cata = "abgebend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            elif wList[0] == text[1]:
                cat = "Weitere VE"
                catb = "empfangend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[2], text[1])

        elif parTyp == "11" or parTyp == "12":
            text = ["Die", "deckungsfähig"]
            op = "ab"
            if wList[0] == text[0]:
                if parTyp == "ab":
                    cat = "Einsparungen/Mehrausgaben"
                else:
                    cat = "VE Ansatz"
                cata = "wechselseitig"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            else:
                logger.info(f"Satz  mit {text} unvollständig...")
            # pattern = re.compile(r'auf\s+den\s+(.*?)\s+Betrag\s+beschränkt', re.IGNORECASE)
            # result = pattern.search(parVermerk[9])
            # if result:
            #    betragInfo = result.group(1)
        elif parTyp == "13":
            text = ["Mehreinnahmen", "Mehrausgaben", "Ist-Einnahmen", "Ausgaben"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "Mehreinnahmen"
                cata = "abgebend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            elif wList[0] == text[1]:
                cat = "Mehrausgaben"
                catb = "empfangend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[1], text[0])
            elif wList[0] == text[2]:
                cat = "Ist-Einnahmen"
                catb = "abgebend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[2], text[3])
            else:
                logger.info(f"Satz  mit {text} unvollständig...")

        elif parTyp == "15":
            text = ["Mehreinnahmen", "Mehrausgaben", "Ausgaben", "Ist-Einnahmen"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "Mehreinnahmen"
                cata = "abgebend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            elif wList[0] == text[1]:
                cat = "Mehrausgaben"
                catb = "empfangend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[1], text[0])
            elif wList[0] == text[2]:
                cat = "Mehrausgaben"
                catb = "empfangend"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[2], text[3])

        elif parTyp == "51" and parKennung == "VVE":
            text = ["Die", "sind"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "verbindliche Erläuterungen"
                cata = "dieser"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
        elif parTyp == "51" and parKennung == "RVE":
            text = ["", ""]
            op = "ab"
            if wList[0] == text[0]:
                cat = "R-Einnahmen"
                cata = "dieser"
                op = "any"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1], op="any")
        elif parTyp == "51" and parKennung == "ST1":
            text = ["Minderausgaben", "auch", "Minderausgaben", "Globalen"]
            op = "ab"
            if wList[0] == text[0]:
                cat = "Minderausgaben nicht verwenden"
                cata = "dieser"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
            if wList[0] == text[2]:
                cat = "Ausgaben auch verwenden"
                cata = "dieser"
                op = "any"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[2], text[3])
        elif parTyp == "52":
            text = ["Selbstbewirtschaftung", ""]
            op = "a"
            if wList[0] == text[0]:
                cat = "Selbstbewirtschaftung"
                cata = "dieser"
                teila, teilb, i, ok = Demo.getTeilSatz(satzList, text[0], text[1])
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

        # pattern = re.compile(r"von\s*.+?\s*T€",  re.IGNORECASE)
        # resultx = pattern.search(parVermerk[9])
        # if result:
        #    betragInfo = result.group(1) + "T€"

        # logger.info(f"  : {teil} {teil}  ")
        if parLevel == "E" or parLevel == "K" or parLevel == "T" or parLevel == "TGR":
            #

            # logger.info(f"original {parVermerk[9]}")
            # for ele in satzList:
            #    logger.info(f"13 {parVermerk[1]} {ele}")
            #
            if "a" in op:
                fromList = Demo.analyseString(teila, epl, kap, tgr, titel, parLevel, "a", ref=ref, richtung="Q")
            if "b" in op:
                toList = Demo.analyseString(teilb, epl, kap, tgr, titel, parLevel, "b", ref=ref, richtung="Z")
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
            # logger.info(f"13 {txxeila} {teilb}")

        return fromList, toList, [cat, cata, betragInfo]

    @staticmethod
    def getSatzList(parVermerk):
        textin = parVermerk[9]
        textinb = re.sub(r"\.(\d)", r"X\1",
                         textin)  # temporär für die Satzlisterkennung wird der . Ordnungsnr ausgetauscht X
        textina = Demo.replaceDatum(textinb).replace("Anlage 2 zu Kapitel 1701", "Kap. 1790").replace(
            "Anlage 2 zu Kap. 1702 ", "Kap. 1790 ")
        textin2 = textina.replace("Kap.", "KapX").replace("Epl.", "EplX").replace("Tgr.", "TgrX")
        textin3 = textin2.replace("Hgr.", "HgrX").replace("Ogr.", "OgrX").replace("Grp.", "GrpX")
        textin4 = textin3.replace("Tit.", "TitX").replace("zu Nr.", "NrX").replace(",", " ,").replace("Abs.",
                                                                                                      "Absatz").replace(
            "gem.", "gemäß").replace("§ ", "§")
        textin5 = textin4.replace("i.", "in").replace("m.", "mit").replace("V.", "Verbindung").replace("Buchst.",
                                                                                                       "Buchstabe").replace(
            "gem.", "gemäß")
        textin6 = Demo.replaceDatum(textin5).replace("T €", "T€")
        #textin7 = re.sub(r"X(\d)", r".\1", textin6)

        killstrigs = ["gesetz 2021 zweck", "15. November 2023", "finanzierung 2008 2013", "finanzierung 2013 2014",
                      "finanzierung 2015 2018", "finanzierung 2017 2020", "finanzierung 2020 2021"]
        for ele in killstrigs:
            textin6 = textin6.replace(ele, "")

        satzList = textin6.split(".")
        # -- Ordnungsnummer kann nach Splitt auf Punkt dieser wieder gegeben werden...
        for i, ele in enumerate(satzList):
            if len(ele.strip()) == 0:
                satzList.remove(ele)
            else:
                ele.strip()
                satzList[i] = re.sub(r"X(\d)", r".\1", ele)
        # if len(satzList) > 1:
        # logger.info(f"  -- getSatzList: {satzList=}")
        return satzList

    @staticmethod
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
            # logger.info(f"pppppp {day} {month} {year}")
            return f"{day}:{month}:{year}"

        return _DATE_RE.sub(_repl, text)

    @staticmethod
    def getTeilSatz(satzList, code1, code2, op=None):
        # gibt zwei zu untersuchende Teile raus  aus dem ersten und dem zweiten Satz aus SatzList
        i = 0
        okInfo = ""

        satz = re.sub(r"bis zur Höhe von\s*.+?\s*T€", "", satzList[i])  # die Zahlen stören, aber beim Betrag

        teila = ""
        teilb = ""
        while True:
            pos1 = satz.find(code1)
            pos2 = satz.find(code2)
            if op == "any":
                pos1 == 0
                pos2 == 0

            # logger.info(f"pos1 {pos1} pos2 {pos2}")
            if pos1 > -1 and pos2 > -1:
                teila = satz[pos1:pos2]
                teilb = satz[pos2:]
                posa = teila.find(":")
                posb = teilb.find(":")
                if posa > -1:
                    #                teila = teila[posa+1:]
                    # teila = teila[pos1:]
                    pass
                else:
                    pass
                    # teila = ""
                if posb > -1:
                    teilb = teilb[posb + 1:]
                else:
                    teilb = teilb[pos2:]
                break
            else:
                i = i + 1
                # logger.info(f"XXXXXXXX i {i} {satzList} {code1} {code2}")
                if i > len(satzList) - 1:
                    logger.info(f"Der Satz hat nicht das, was sein soll {satz=} {code1=} {code2=}")
                    # logger.info(f"alles verbraucht {xx}")
                    okInfo = "Check"
                    break
                satz = satz + satzList[i]
        ##logger.info(f"getTeilSatz {teil} {teil} {i} {okInfo}")
        teila = re.sub(r"bis zur Höhe von\s*.+?\s*T€", "", teila)
        teila = re.sub(r"von\s*.+?\s*T€", "", teila)
        return teila, teilb, i, okInfo

    @staticmethod
    def analyseString(parSatz, epl, kap, tgr, titel, parLevel, op, ref=None, richtung=None):
        '''
        Funktion zur Ermittlung der Titel aus einem String in der komischen Art der FPL
        :param parSatz: zu analysierender String
        :param epl:
        :param kap:
        :param tgr:
        :param titel:
        :param parLevel:

        :param op2:
        :return:
        '''
        onDeb = False  # 140340007 4140340007
        if ref.adr == "091581233":
            onDeb = True
            logger.info(f"analyseString {titel=} auf on gesetzt mit {parSatz=}")
        x = [parSatz, epl, kap, tgr, titel, parLevel, op]
        constSet1 = ["EplX", "KapX", "TgrX", "TitX",
                     "NrX"]  # diese Konstante musste hier hn, durfte kein Literal sein...
        constSet2 = ["EplX", "KapX", "HgrX", "OgrX",
                     "GrpX"]

        wList = parSatz.split(" ")
        # -- 1  akuelles Element auflisten
        hgr = "0"
        ogr = "00"
        grp = "000"
        erl = "000"
        inSet = ["E", "K", "TGR", "T"]
        outSet = ["EplX", "KapX", "TgrX", "TitX"]
        i = inSet.index(parLevel)
        aktElement = outSet[i]
        # logger.info(f"vv-->{op} Start {aktElement=} {epl} {kap} {tgr} {titel} {parLevel} {i} {op}")
        epl, kap, tgr, titel, erl, hgr, ogr, grp = Demo.analyseStringReset(aktElement, epl, kap, tgr, titel, erl, hgr, ogr,
                                                                      grp)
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
        punkt = False  # Merken, dass ein Punkt in der Ordnungsnummer ist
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

            if vzFlag:  # eine Runde versatz
                vzFlag = False
                vz = "-"

            # if ele == "T€":
            #    openFlag = False
            #    if onDeb:
            #        logger.info(f"Eine Zahl, die nicht hilfreich ist hat openflag auf {openFlag} gesetzt" )

            if ele == "Ausnahme":
                if openFlag:
                    # logger.info(f"      Ausnahme hat wegen openFlag close ausgelöst ")
                    closeFlag = True
                vzFlag = True
                if onDeb:
                    logger.info(f"  -->{ele=} Ausnahme gefunden {openFlag} {closeFlag} {vz} {op} ")
            # wechsel bei und komma oder neuen Hauptbegriffen, weiter bei nachrangigen

            elif ele == "," or ele == "und":
                if openFlag:
                    closeFlag = True
                if onDeb:
                    logger.info(
                        f"  -->{ele=} Trenner, close ausgelöst, wenn {openFlag} true war... close dann {closeFlag} {vz} {op} ")

            elif ele in constSet1 or ele in constSet2:
                # es ist etwas gekommen
                # writeElement = aktElement
                aktElement = ele
                if ele == "NrX":
                    erlFlag = True  # hören im Folgenden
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
                tmp = ele.replace(".", "")
                if tmp.isdigit():
                    openFlag = True
                    # logger.info(f".... setzen erl")
                    erl = ele
                    if firstFlag:  # Der Titel kann direkt starten, denn es steht meist Titel davor
                        writeElement = "TitX"
                        firstFlag = False

            elif len(ele) == 2:
                m = re.search(r"\.\d+", ele)
                if m:
                    ele = "0" + ele[1]
                    punkt = True
                    if onDeb:
                        logger.info(f"  -->Punkt in {ele=} bei {aktElement=} {writeElement=} ")

            if ele.isdigit():
                if aktElement == "":  # Gesetzt von den Erläuterungen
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
                    if firstFlag:  # Der Titel kann direkt starten, denn es steht meist Titel davor
                        writeElement = aktElement
                        firstFlag = False
                    # logger.info(f"   --> 3 {epl} {kap} {titel=} {ele=}")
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
                    # logger.info(f"Digit ohne Digitverarbeitung {ele=} {len(ele)=}")
            else:
                pass
                # logger.info(f"  -->{ele=} anything not important  {openFlag} {closeFlag} {vz} {op} ")

            if ele == "Erläuterungen" or ele == "Erläuterung":
                erlFlag = False
                openFlag = False  # sonst schreibt sinnloser Text weiter
                aktElement = ""
                # logger.info(f"  -->Abgeschaltet Erläuterungen  {ele=} ")

            if openFlag and closeFlag:
                if punkt:
                    # titel = titel[:3] + "X" + titel[3 + 1:]
                    punkt = False
                titel = titel.replace(".", "X")
                eintrag = [vz, parLevel, f"{epl}.{kap}.{tgr}.{titel}:{erl}", f"{hgr}.{ogr}.{grp}", flex, writeElement,
                           "x"]
                Const.anyCounter[21] += 1
                if onDeb:
                    logger.info(f"  -->Schreiben  {ele=} {aktElement=} {writeElement=} {eintrag}")
                    logger.info(f"  ---> Alt dazu {eintrag[2]} vs {alt} XXX {eintrag[3]} vs {alt1}")
                    logger.info(
                        f"  ---> Alt dazu {len(eintrag[2])=} vs {len(alt)=} XXX {len(eintrag[3])} vs {len(alt1)}")
                # if len(titel) == 3:
                #     logger.info(f"zu kurz der Titel {crash}")
                refvh = VermerkObjekt(richtung, vz, parLevel, writeElement, flex, ref=ref)  # ref ist der Vermerk
                refvh.setValue(epl, kap, tgr, titel, erl, hgr, ogr, grp)
                if alt == eintrag[2] and alt1 == eintrag[3]:
                    logger.info(
                        f"   -- analyseString (Code DOPP) doppelter Eintrag für ein Titelobjekt {ref.adr=}  {op} {eintrag}")
                    logger.info(f"      {ref.text=}")
                    Const.anyCounter[9] += 1
                    # logger.info(f"      {crash}")
                    # logger.info(f"XXX doppelt {xx}")
                alt = eintrag[2]
                alt1 = eintrag[3]
                theList.append(eintrag)
                # ogger.info(f"  -->Schreiben {eintrag} {ele=} {aktElement=} ")
                Demo.analyseStringReset(aktElement, epl, kap, tgr, titel, erl, hgr, ogr, grp)
                closeFlag = False

        if openFlag or firstFlag:  # Daten liegen an
            if punkt:  # extrawurst des Punktes
                # titel = titel[:3] + "X" + titel[3 + 1:]
                punkt = False
            titel = titel.replace(".", "X")
            eintrag = [vz, parLevel, f"{epl}.{kap}.{tgr}.{titel}:{erl}", f"{hgr}.{ogr}.{grp}", flex, writeElement, "x"]
            if onDeb:
                logger.info(f"  -->Schreiben im Nachlauf   {ele=} {aktElement=} {writeElement=} {eintrag}")
            theList.append(eintrag)
            Const.anyCounter[21] += 1
            refvh = VermerkObjekt(richtung, vz, parLevel, writeElement, flex, ref=ref)
            refvh.setValue(epl, kap, tgr, titel, erl, hgr, ogr, grp)

        # for ele in theList:
        #    logger.info(f"   {op}       {ele=}")
        return theList

    @staticmethod
    def analyseStringReset(aktElement, epl, kap, tgr, titel, erl, hgr, ogr, grp):
        x = [epl, kap, tgr, titel, erl, hgr, ogr, grp]
        # logger.info(f"  -->ResetIn {aktElement=} {x=}")
        if aktElement == "EplX":
            kap = "00"
        if aktElement == "EplX" or aktElement == "KapX":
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
        # logger.info(f"  -->ResetOut {aktElement=} {x=}")
        return epl, kap, tgr, titel, erl, hgr, ogr, grp
