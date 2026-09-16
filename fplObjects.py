"""
Modul für die Haushaltsobjekte und die Versionen der Haushaltsobjekte

"""
import logging
import hashlib
from   fpl2util import Const # Protokolltabellen

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class Version:
    """
    Klasse zur Verwaltung der Versionen. Eine Version ist identifiziert aus dem Jahr und dem Eintrag aus der Fpl,
    wie "H07" oder "H08" z.B. 2025. Wird nur ein Haushaltsjahr importiert, gibt es nur eine Version.
    Das Dict in der Klasse versionDict enthält die angelegte(n) Versio(en).
    """
    @staticmethod
    def getVersion():
        """
        Gibt die aktuelle Version zurück, aktuelle immer aktVersion[0]
        :return: aktuelle Version (immer aktVersion[0]) - muss keine Liste sein
        """
        return Version.aktVersion[0]

    @staticmethod
    def addVersion(version):
        """
        Erzeugt ggf. ein neues Versionsobjekt. Je xml Datei zu einem Epl. wird geprüft, ob dies eine neue Version ist.
        :param version: Haushaltsjahr + irgendetwas, was die Versionen in der FPL unterscheidet.
        :return: die Ref auf die neu angelegte oder die bereits vorhandene Version

        """
        tmp = Version.versionDict.get(version)
        if tmp is None:
            aktVersionRef = Version(version)
            Version.versionDict.update({version:aktVersionRef})
            Version.aktVersion[0] = aktVersionRef  # immer die letzte Version
            return aktVersionRef
        else:
            return tmp

    @staticmethod
    def genDelta():
        """
        Ordnet jedem Titel  den Eintrag (Referenz auf Version und Titel) zu. Einträge stehen am Ende in deltaDict.
        DeltaDict ist dann Basis für die Aufbereitung.
        :return:
        """
        for version, versionRef in Version.versionDict.items():
            for adr, titelRef in versionRef.titelDict.items():
                compareList = Version.deltaDict.get(adr)
                if compareList is None:
                    compareList = [[versionRef, titelRef]] # erstmals ist der Titel da
                else:
                    compareList.append([versionRef, titelRef]) # Titel ist in anderer Version angelegt
                Version.deltaDict.update({adr:compareList})

    @staticmethod
    def writeDelta(csvObjekt):
        """
        Ausgeben des Delta gesamt
        :param csvObjekt: Referenz auf das csvObjekt. Warum auch immer, loadDelta im CSV macht die Aufbereitung je Titel
        :return:
        """
        for adr, refList in Version.deltaDict.items():  # d.h. je Titel
            #logger.info(f"writeDelta {adr=} {refList=} {type(csvObjekt)=}")
            csvObjekt.loadDelta(adr, refList) # je Titel


    versionDict = {}
    aktVersion = [None] # aktuelle Version beim Laden, siehe Main, welches Feld der XML das ist

    deltaDict: dict[str, list] = {} # titel:[versionRef, titelRef] ist der Inhalt, für die Aufbreitung

    def __init__(self, version):
        """
        Anlegen der Version, nur durch addVersion
        :param version:
        """
        self.version = version
        self.headerText = ""
        # Nutzerdaten des Objekts, hier dürfen sich alle Haushaltsobjekte selbst eintragen.
        # Die normalen Dict haben die Referenz und die Adr. Wozu die Invertets?
        # Nebenbei: Auf getter und setter verzichtet ...
        # Nebenbei: mE nur Titeldict benutzt.
        self.haushaltsObjektDict = {}
        self.invertedHaushaltsObjektDict = {}
        self.titelDict = {}
        self.invertedTitelDict = {}
        self.vermerkDict = {}
        self.invertedVermerkDict = {}
        self.erlDict = {}
        self.invertedErlDict = {}
        self.vermerkObjektDict = {}
        self.invertedVermerkObjektDict = {}
        self.eplDict = {}
        self.invertedEplDict = {}
        self.kapDict = {}
        self.invertedKapDict = {}
        self.tgrDict = {}
        self.invertedTgrDict = {}
        self.vermerkTitelDict = {}
        self.invertedVermerkTitelDict = {}

    def setHeaderText(self, headerText):
        """
        Text aus dem Header
        :param headerText:
        :return:
        """
        self.headerText = headerText

    def getStrVersion(self):
        return self.version

    def getHeaderVersionText(self):
        return self.headerText + self.version

    def infoVersion(self):
        s = []
        s.append(f"Anzahlen ")
        s.append(f"Epl           {len(self.eplDict)} {len(self.invertedEplDict)}")
        s.append(f"Kap           {len(self.kapDict)} {len(self.invertedKapDict)}")
        s.append(f"Tgr           {len(self.tgrDict)} {len(self.invertedTgrDict)}")
        s.append(f"Titel         {len(self.titelDict)} {len(self.invertedTitelDict)}")
        s.append(f"Vermerk       {len(self.vermerkDict)} {len(self.invertedVermerkDict)}")
        s.append(f"Erläuterung   {len(self.erlDict)} {len(self.invertedErlDict)}")
        s.append(f"Vermerk-Obj.  {len(self.vermerkObjektDict)} {len(self.invertedVermerkObjektDict)}")
        s.append(f"Vermerk-Titel {len(self.vermerkTitelDict)} {len(self.invertedVermerkTitelDict)}")
        return "\n".join(s)


class HaushaltsObjekt():

    @staticmethod
    def genTitel(versionRef):
        """
        Je VermerkHO
        bjekt ermitteln der Titel
        :return:
        """
        i = 0
        for k, v in versionRef.invertedVermerkObjektDict.items():
            k.genTitel(Titel.titelDict)
            i = i + 1
            #if i > 200:
            #    break

    @staticmethod
    def genNetto(versionRef):
        """
        Je VermerkHObjekt Aggregation, Eintragen der Titel und anderer Eigenschaften
        :return:
        """
        anzahlEliminiert = 0
        anzahlEliminiert2 = 0
        anzahlNetto = 0
        anzahlKombis = 0
        anzahlIdentischKombis = 0
        auswerteDict = {}
        logger.info(f"Pass 1)")
        #
        for k, v in versionRef.invertedVermerkDict.items():
            # Bilden der je Vermerk Menge an NettoTiteln
            quelle = None
            ziel = None
            for ele in k.qPlus:
                if ele in k.qMinus:
                    anzahlEliminiert += 1
                elif ele in k.qNetto:
                    anzahlEliminiert2 += 1
                else:
                    k.qNetto.append(ele)
                    k.addTitelNetto("Q",ele)
                    anzahlNetto += 1

            for ele in k.zPlus:
                if ele in k.zMinus:
                    anzahlEliminiert += 1
                elif ele in k.zNetto:
                    anzahlEliminiert2 += 1
                else:
                    k.zNetto.append(ele)
                    k.addTitelNetto("Z",ele)
                    anzahlNetto += 1


            kombi = len(k.qNetto)* len(k.zNetto)
            anzahlKombis += kombi
        #  - Einspeichern der Info des Vermerks am Quell und Zieltitel
        #    Sperre, Übertragbarkeit
        #  - Wenn Vermerk und Erläuterungsnr sich finden, ist das im Crosser in ein Dict am Vermerk, und an der Erläuterung
        #    in ein Dict einzupflegen. Der Höchstbetrag
        #  - Einspeichern kartesisches Produkt
        #  - Einspeichern kartesisches Produkt als Solländerung zum Titel Quelle/Ziel und cat
        logger.info(f"Pass 2)")
        for k, v in versionRef.invertedVermerkDict.items():
            for ele in k.qNetto:
                for ele2 in k.zNetto:
                    if ele == ele2:
                        anzahlIdentischKombis += 1
                    else:
                        anzahlKombis += 1
                        key = ele +"-"+ ele2
                        vermerkInfoList = auswerteDict.get(key)
                        eintrag = [k.adr, k.vermerkNr, type(k.hhObjektRef), k.vermerkArt, k.vermerkTyp, k.vermerkKennung]
                        if vermerkInfoList is None:
                            auswerteDict.update({key:[eintrag]})
                        else:
                            vermerkInfoList.append(eintrag)
                            auswerteDict.update({key:vermerkInfoList})
        # Auswerten der Dinger
        logger.info(f"Pass 3)")
        for k, v in auswerteDict.items():
            if len(v) > 50:
                logger.info(f"............ {k}  ")
                for ele in v:
                    logger.info(f"............. {ele}")
        Const.protokoll("Version ",f"{versionRef.version}","")
        Const.protokoll("Anzahl Titel in Vemerken",f"Netto -  {anzahlNetto}","")
        Const.protokoll("Anzahl Q->Z  ",f"Kombis - {anzahlKombis}","für Solländerungen")
        logger.info(f"Anzahl eliminiert.... {anzahlEliminiert}")
        logger.info(f"Anzahl eliminiert2... {anzahlEliminiert2}")
        logger.info(f"Anzahl netto     .... {anzahlNetto}")
        logger.info(f"Anzahl kombis    .... {anzahlKombis}")

    haushaltsObjektDict = {}
    invHaushaltsObjektDict = {}
    def __init__(self, subRef, adr, otyp, tgr="", ref=None):
        self.otyp = otyp
        self.adr = adr.ljust(9, "0")
        self.tgr = tgr
        self.setEA()
        # Referenzen auf Weitere vermerke->erl. , könnten auch durch hhObjektBottomRef ersetzt werden,
        self.erlList = []
        self.vermerkList = []
        # Beträge
        self.einnahmen = 0
        self.ausgaben = 0
        self.einnahmen90 = 0
        self.ausgaben90 = 0
        self.reste = 0
        # -- Daten der Abstimmung in Epl und Kap genutzt
        self.abstimmungEinnahmenOk = False
        self.abstimmungAusgabenOk = False
        self.abstimmungAusgaben = 0
        self.abstimmungEinnahmen = 0
        self.abstimmungAusgaben90 = 0
        self.abstimmungEinnahmen90 = 0
        # Struktur Referenz oben, unten Liste
        self.hhObjektRef = ref #übergeordnetes Objekt
        self.hhObjektBottomRef = []
        #
        self.text = ""
        self.hashValue  = ""
        #self.hhObjekt = 0
        if self.hhObjektRef is not None:
            self.hhObjektRef.hhObjektBottomRef.append(self)
        # Dicts extern in der Version
        self.versionRef = Version.getVersion()
        self.versionRef.haushaltsObjektDict.update({self.adr + ":" + otyp: self})
        self.versionRef.invertedHaushaltsObjektDict.update({self:subRef})
        # Dicts, veraltert, da sie in die Version gegangen sind
        HaushaltsObjekt.haushaltsObjektDict.update({self.adr + ":" + otyp: self})
        HaushaltsObjekt.invHaushaltsObjektDict.update({self: subRef})

    def getPk(self):
        return self.adr
    def getAdrCSV(self):
        #return  str(f"\'{self.adr}")
        return  Const.getTitelCSV(self.adr)
    def getEpl(self):
        return self.adr[0:2]
    def getKap(self):
        return self.adr[2:4]
    def getTgr(self):
        if self.tgr is not None:
            return self.tgr[0:2]
        else:
            return "00" # "elf.tgr
    def getTgr3(self):
        return self.tgr
    def getEA(self):
        return self.ea
    def setEA(self):
        if self.otyp == "Epl" or self.otyp == "Kap":
            self.ea = "X"
        elif self.otyp == "Tgr":
            self.ea = self.tgr[2].upper()
            self.tgr = self.tgr[0:2] #todo
        else:
            if self.adr[4] >= "4" and self.adr[4] <= "9":
                self.ea = "A"
            elif self.adr[4] >= "0" and self.adr[4] <= "3":
                self.ea = "E"
            else:
                self.ea = "Y"
    def getGrp(self):
        return self.adr[4:7]
    def getHgr(self):
        return self.adr[4:5]
    def getOgr(self):
        return self.adr[4:6]
    def getTitel(self):
        return self.adr[4:9]
    def setHobjektRef(self,ref):
        self.hObjektRef = ref
    def addVermerkRef(self, vermerkRef):
        self.vermerkList.append(vermerkRef)
    def addErlRef(self, erlRef):
        self.erlList.append(erlRef)
   #
    def setBetrag(self, op, betrag):
        ref = self
        while True:
            #logger.info(f"Aggregation {ref.getAdrCSV()} {ref.otyp} ")
            if op == "E":
                ref.einnahmen += betrag
                if ref.getKap() >= "90":
                    ref.einnahmen90 += betrag
            elif op == "A":
                ref.ausgaben += betrag
                if ref.getKap() >= "90":
                    ref.ausgaben90 += betrag

            elif op == "R":
                ref.reste += betrag
            ref = ref.hhObjektRef
            if ref is None:
                break

    def setAbstimmungEinnahmen(self, betragAbstimmung):
        self.abstimmungEinnahmen = betragAbstimmung
        if self.getKap() >= "90":
            self.abstimmungEinnahmen90 = betragAbstimmung

    def setAbstimmungAusgaben(self, betragAbstimmung):
        self.abstimmungAusgaben = betragAbstimmung
        if self.getKap() >= "90":
            self.abstimmungAusgaben90 = betragAbstimmung

    def setAbstimmungEinnahmenOk(self, flag):
        logger.info(f"setAbstimmungEinnahmenOk {flag=}")
        self.abstimmungEinnahmenOk = flag

    def setAbstimmungAusgabenOk(self, flag):
        self.abstimmungAusgabenOk = flag

    def getBetrag(self,op):
        if op == "E":
            return self.einnahmen
        elif op == "A":
            return self.ausgaben
        elif op == "E90":
            return self.einnahmen90
        elif op == "A90":
            return self.ausgaben90
        elif op == "AA":
            return self.abstimmungAusgaben
        elif op == "EA":
            return self.abstimmungEinnahmen
        elif op == "AA90":
            return self.abstimmungAusgaben90
        elif op == "EA90":
            return self.abstimmungEinnahmen90
        elif op == "R":
            return self.reste
        elif op == "VE":
            return self.getSummeVE()
        return ""

    def isAbstimmungOk(self):
        ok = ""
        if (self.abstimmungAusgaben == self.ausgaben):
            ok = "A"
        if (self.abstimmungEinnahmen == self.einnahmen):
            ok = ok + "E"
        #logger.info(f"ABS {ok} {self.adr} {self.otyp} {self.einnahmen=} {self.abstimmungEinnahmen=} {self.ausgaben=} {self.abstimmungAusgaben=}")
        if len(ok) == 2:
            return True
        else:
            return False
    def getAnzVermerke(self):
        return str(len(self.vermerkList))
    def getAnzErl(self):
        return str(len(self.erlList))

    def setHash(self, *args: str) -> str:
        """
        Nimmt variabel viele Strings entgegen, konkateniert sie mit einem Trennzeichen
        und gibt den SHA256-Hash als Hex-String zurück.
        """
        # Strings kombinieren (hier mit "|" als Trennzeichen)
        combined = "|".join(args)

        # SHA256 berechnen
        hash_value = hashlib.sha256(combined.encode("utf-8")).hexdigest()
        self.hashValue = hash_value
        return hash_value


class Titel(HaushaltsObjekt):
    titelDict = {}
    invertedTitelDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"T", tgr=tgr, ref=ref)
        self.funktion = ""
        self.zweck = ""
        self.status = ""
        self.betragR = "0"
        self.bereichsKennzeichen = ""
        self.flexKennzeichen = ""
        self.ve = [] # jahr, Betrag
        self.mitveranschlagtList = ""
        self.anyVermerke = []
        self.anzVermerke = 0
        self.anzErlVermerke = 0
        self.anzErl = 0
        self.setHash(self.funktion,self.zweck,self.flexKennzeichen,self.bereichsKennzeichen,str(self.einnahmen),str(self.ausgaben))
        self.versionRef = Version.getVersion()
        self.versionRef.titelDict.update({self.adr: self})
        self.versionRef.invertedTitelDict.update({self: self.adr})
        Titel.titelDict.update({self.adr: self})
        Titel.invertedTitelDict.update({self: self.adr})

        Vermerk.counter += 1

    def setFunktion(self, funktion):
        self.funktion = funktion

    def setZweck(self, zweck):
        self.zweck = zweck

    def setStatus(self, status):
        self.status = status

    def setBereichskennzeichen(self, bereichsKennzeichen):
        self.bereichsKennzeichen = bereichsKennzeichen

    def setFlexKennzeichen(self, flexKennzeichen):
        self.flexKennzeichen = flexKennzeichen

    def addVE(self, jahr, betrag):
        self.ve.append([jahr, betrag])

    def getSummeVE(self):
        summe = 0
        anzahl = 0
        for eintrag in self.ve:
            summe += int(eintrag[1])
        return summe
    def getAnzahlVE(self):
        return len(self.ve)

    def setMitveranschlagt(self, mitveranschlagtList):
        self.mitveranschlagtList = mitveranschlagtList

    def addAnyVermerke(self, eintrag):
        #logger.info(f"addAnyVermerke Eintrag {eintrag}")
        self.anyVermerke.append(eintrag)

    def getVorjahrMV(self):
        if len(self.mitveranschlagtList) > 0:
           return self.mitveranschlagtList[0][0]
        return ""

    def getVorjahrMVAnteil(self):
        if len(self.mitveranschlagtList) > 0:
            return self.mitveranschlagtList[0][1]
        return ""

    def getGesperrt(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            if (eintrag[0].vermerkKennung == "QSP" or
                    eintrag[0].vermerkKennung == "QVS") :
                tmp1 = tmp1 + self.getEintrag(eintrag)
        return tmp1

    def getUebertragbar(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            if eintrag[0].vermerkKennung == "UEB":
                tmp1 = tmp1 + self.getEintrag(eintrag)
        return tmp1

    def getVerbindlich(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            if eintrag[0].vermerkKennung == "VVE":
                tmp1 = tmp1 + self.getEintrag(eintrag)
        return tmp1

    def getVerbindlichMit(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            if eintrag[0].vermerkKennung == "VVE" and eintrag[2] > " ":
                tmp1 = tmp1 + self.getEintrag(eintrag)
        return tmp1

    def getSB(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            if eintrag[0].vermerkKennung == "SBW":
                tmp1 = tmp1 + self.getEintrag(eintrag)
        return tmp1

    def getAnzAnyVermerke(self):
        return (len(self.anyVermerke))

    def getAnzBottom(self,par="Vermerk"):
        i= 0
        for ele in self.hhObjektBottomRef:
            if isinstance(ele, type(par)):
                i += 1
        return str(i)

    def getAnyVermerke(self):
        tmp1 = ""
        for eintrag in self.anyVermerke:
            tmp1 = tmp1 + "/" + self.getEintrag(eintrag)
        return tmp1

    def getEintrag(self,eintrag):
        # brezelt den Eintrag hinsichtlich des Vermerks auf
        # refTitel.addAnyVermerke([self, titel, erl, qz]) # am Titel die Vermerke
        refVermerk = eintrag[0]
        tmpanker = refVermerk.getVermerkAnker() # ref.intyp
        titel = eintrag[1]
        erl   = eintrag[2]
        richtung   = eintrag[3]
        nr = refVermerk.getVermerkNr()
        kennung = refVermerk.getVermerkKennung()
        if refVermerk.adr.strip() == self.adr.strip()  :
            anker = ""
        else:
            anker = refVermerk.adr
        if tmpanker == "T":
            tmpanker = ""
        else:
            tmpanker = "(" + tmpanker + ")"
        tmp2 = ""
        if erl > " ":
            tmp2 = "Erl. " + erl
        tmp = " /"+tmpanker + " " + kennung + " " + nr + " " + anker +" " + tmp2
        return tmp



class Vermerk(HaushaltsObjekt):
    vermerkDict = {}
    invertedVermerkDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"vermerk", tgr=None, ref=ref)
        self.vermerkNr = ""
        self.vermerkTyp = ""
        self.vermerkKennung = ""
        self.vermerkArt = ""
        self.vermerkBetrag = ""
        self.vermerkAnker = ""
        self.textea = ""

        self.erlNrSuch = [] # format in vb
        self.erlDict = {}  # benutzte Erläuterungen
        self.erlNr = [] # format in vb
        #self.erlInfo = []
        self.cat = ""
        self.cata = ""
        self.catb = ""
        self.checkInfo = ""
        self.anzahlSaetze = 0
        self.qNetto = []
        self.zNetto = []
        self.qPlus = []
        self.qMinus = []
        self.zPlus  = []
        self.zMinus = []
        self.erlStatus = []

        ref.addVermerkRef(self) # r

        self.versionRef = Version.getVersion()
        if self.versionRef is not None:
            self.versionRef.vermerkDict.update({self.adr: self})
            self.versionRef.invertedVermerkDict.update({self: self.adr})
        Vermerk.vermerkDict.update({self.adr: self})
        Vermerk.invertedVermerkDict.update({self:self.adr})

        self.setHash(self.vermerkNr,self.text,self.vermerkBetrag,self.vermerkKennung)
        Vermerk.counter += 1

    def setVermerkAnker(self, vermerkAnker):
        self.vermerkAnker = vermerkAnker

    def setNr(self, nr):
        self.vermerkNr = nr

    def setText(self, text):
        self.text = text

    def setVermerkTyp(self, vermerkTyp):
        self.vermerkTyp = vermerkTyp

    def setVermerkKennung(self, vkennung):
        if isinstance(vkennung, list):
            if len(vkennung) > 0:
               self.vermerkKennung = vkennung[0]
        else:
            self.vermerkKennung = vkennung

    def setVermerkBetrag(self, betrag):
        self.vermerkBetrag = betrag

    def getVermerkNr(self):
        return self.vermerkNr

    def getVermerkKennung(self):
        return self.vermerkKennung

    def getVermerkAnker(self):
        return self.vermerkAnker

    def getBetragVermerk(self):
        return self.vermerkBetrag
    def setVermerkArt(self, vart):
        if isinstance(vart, list):
            if len(vart) > 0:
                self.vermerkArt = vart[0]
    #def setInfo(self, info):
    #    self.info = info

    def setTextea(self, textea):
        self.textea = textea


    def setCat(self, cat):
        self.cat = cat
    def setCata(self, cata):
            self.cata = cata
    def setCatb(self, catb):
        self.catb = catb
    def setCheckInfo(self, checkInfo):
        self.checkInfo = checkInfo
    def setAnzahlSaetze(self, zahl):
        self.anzahlSaetze = zahl
    def setErlNrSuch(self, erlNrList):
        self.erlNrSuch = erlNrList
    def getErlInfo(self):
        # Ausgabe des ErlDict,
        tmpList = []
        for nr, ref in self.erlDict.items():
            tmpList.append(f"{nr} {ref.text} : {ref.erlBetrag}")
        return str(tmpList)
    def getAnzErlDict(self):
        return len(self.erlDict)
    def getErlNrSuch(self):
        return self.erlNrSuch

    def addTitel(self,qz,richtung,titel):
        #logger.info(f"addTitel {qz} {richtung} {titel}")
        if qz == "Q":
            if richtung == "+":
                self.qPlus.append(titel)
            else:
                self.qMinus.append(titel)
        else:
            if richtung == "-":
                self.zMinus.append(titel)
            else:
                self.zPlus.append(titel)

    def addTitelNetto(self, qz, titelErl):
        #logger.info(f"{self.adr} {self.getVermerkNr()} {self.getVermerkKennung()} addTitelNetto {qz} {titelErl}")
        # Vermerkliste der Titel, die betroffen sind
        if qz == "Q":
            self.qNetto.append(titelErl) # im Vermerk die Titel
        else:
            self.zNetto.append(titelErl)

        tmpList = titelErl.split()
        erl = ""
        if len(tmpList) > 1 :
            erl = tmpList[1]
        titel = tmpList[0]
        refTitel = Titel.titelDict.get(titel)
        if refTitel is not None:
            refTitel.addAnyVermerke([self, titel, erl, qz]) # am Titel die Vermerke
        else:
            logger.info(f"addTitelNetto {self.adr} {self.getVermerkNr()} {self.getVermerkKennung()} {qz} {titelErl} hat {titel} nichts ermittelt")

class Erl(HaushaltsObjekt):
    erlDict = {}
    invertedErlDict = {}
    counter = 0
    def __init__(self, adr, format,tgr=None, ref=None):
        adr = ref.getPk()
        super().__init__(self, adr,"Erl", tgr=None, ref=ref)
        Erl.erlDict.update({self.adr: self})
        Erl.invertedErlDict.update({self: self.adr})
        self.format = format
        self.erlNr = ""
        #self.text = ""
        self.erlTyp = ""
        self.erlBetrag = ""
        self.vermerkDict = {}
        #self.erlNr = []
        self.info = ""
        self.status = ""
        self.setHash(self.erlNr,self.text,self.erlBetrag)
        ref.addErlRef(self) # ref ist der Titel

        self.versionRef = Version.getVersion()
        self.versionRef.erlDict.update({self.adr: self})
        self.versionRef.invertedErlDict.update({self: self.adr})
        Erl.counter += 1

    def setErlNr(self, erlNr):
        self.erlNr = erlNr
    def setText(self, text):
        self.text = text
    def setErlTyp(self, erlTyp):
        self.erlTyp = erlTyp
    def setErlBetrag(self, erlBetrag):
        self.erlBetrag = erlBetrag
    def setInfo(self, info):
        self.info = info
    def setStatus(self, status):
        self.status = status
    def getVermerke(self):
        tmpList = []
        for nr, vermerkList in self.vermerkDict.items():
            for ref in vermerkList:
                tmpList.append(f"{ref.getVermerkNr()} {ref.getVermerkKennung()}")
        #if len(self.vermerkDict) > 0:
        #    logger.info(f"Erl --- > {self.adr} {self.erlNr} {tmpList}")
        return tmpList
    def getAnzVermerke(self):
        return len(self.vermerkDict)

class Epl(HaushaltsObjekt):
    eplDict = {}
    invertedEplDict = {}

    def __init__(self, adr, text):
        super().__init__(self, adr,"Epl", tgr=None)
        Epl.eplDict.update({self.adr: self})
        Epl.invertedEplDict.update({self: self.adr})
        self.setHash(self.text)
        self.text = text
        self.versionRef = Version.getVersion()
        self.versionRef.eplDict.update({self.adr: self})
        self.versionRef.invertedEplDict.update({self: self.adr})

class Kap(HaushaltsObjekt):
    kapDict = {}
    invertedKapDict = {}
    def __init__(self, adr, text, ref=None):
        super().__init__(self, adr,"Kap", tgr=None, ref=ref)
        Kap.kapDict.update({self.adr: self})
        Kap.invertedKapDict.update({self: self.adr})
        self.setHash(self.text)
        self.text = text
        self.versionRef = Version.getVersion()
        if self.versionRef is not None:
            self.versionRef.kapDict.update({self.adr: self})
            self.versionRef.invertedKapDict.update({self: self.adr})

class Tgr(HaushaltsObjekt):
    tgrDict = {}
    invertedTgrDict = {}

    def __init__(self, adr, tgr, text, ea, ref=None):
        super().__init__(self, adr,"Tgr", tgr=tgr+ea, ref=ref)
        Tgr.tgrDict.update({self.adr: self})
        Tgr.invertedTgrDict.update({self: self.adr})
        self.setHash(self.text)
        self.text = text
        self.ea = ea
        self.versionRef = Version.getVersion()
        self.versionRef.tgrDict.update({self.adr: self})
        self.versionRef.invertedTgrDict.update({self: self.adr})


class VermerkObjekt(HaushaltsObjekt):
    vermerkObjektDict = {}
    invertedVermerkObjektDict = {}
    counter = 0
    def __init__(self, richtung, vz, intype, outtype , flex, ref=None):  # Ref ist der Vermerk
        typo = "vh"
        adr = ref.getPk()
        super().__init__(self, adr, typo, ref=ref)
        VermerkObjekt.invertedVermerkObjektDict.update({self:self.adr})
        VermerkObjekt.vermerkObjektDict.update({self.adr:self})
        self.richtung = richtung
        self.vz = vz
        self.inType = intype # parLevel
        self.outType  = outtype.replace("X","") # writerObjekt
        self.flex = flex
        self.epl = ""
        self.kap = ""
        self.tgr = ""
        self.titel = ""
        self.erlNr = ""
        self.hgr = ""
        self.ogr = ""
        self.grp = ""
        self.titelNrList = []

        self.versionRef = Version.getVersion()
        self.versionRef.vermerkObjektDict.update({self.adr: self})
        self.versionRef.invertedVermerkObjektDict.update({self: self.adr})
        VermerkObjekt.counter += 1

    def addTitelNr(self, titelNrList):
        self.titelNrList = titelNrList

    def getTitelNr(self):
        return self.titelNrList

    def getAnzahlTitel(self):
        return len(self.titelNrList)

    def getTitel(self):
        #if self.titel == "51800":
        #    logger.info(f"getTitel {self.titel=}")
        return self.titel

    def getTgr(self):
        return self.tgr[:2]


    def getHaushaltsobjekt(self):
        if self.outType == "Kap":
            s = f"{self.epl}.{self.kap}"
        elif self.outType == "Epl":
            s = f"{self.epl}.00"
        elif self.outType == "Tgr":
            s = f"{self.epl}.{self.kap} Tgr {self.tgr}"
        elif self.outType == "Tit":
            s = f"{self.epl}.{self.kap}.{self.titel}"
        elif self.outType == "Nr":
            s = f"{self.epl}.{self.kap}.{self.titel} Erl. {self.erlNr}"
        elif self.outType == "Hgr":
            s = f"{self.epl}.{self.kap}.{self.hgr}*"
        elif self.outType == "Ogr":
            s = f"{self.epl}.{self.kap}.{self.ogr}*"
        elif self.outType == "Grp":
            s = f"{self.epl}.{self.kap}.{self.grp}*"
        else:
            Const.protokoll(f"Generieren Titel",f"outtype nicht bekannt {self.outType=}","Ergänzen" )
            logger.info(f"outtype nicht bekannt {self.outType=}")

        return " " + s  # csvblankführend
    def setValue(self, epl, kap, tgr, titel, erlNr, hgr, ogr, grp):
        self.epl = epl
        self.kap = kap
        self.tgr = tgr
        self.erlNr = erlNr
        self.hgr = hgr
        self.ogr = ogr
        self.grp = grp
        self.titel = titel[0:5]
        self.titel = self.titel.ljust(5, "0")
        if self.outType == "Tit" or (self.outType == "Nr" and self.inType == "Tit"):
            if self.titel == "00000":
                logger.info(f"Vh.Vermerk bei {self.outType=} {self.richtung} {self.adr=} {self.hhObjektRef.text}")
                Const.protokoll(f"Vermerk {self.adr}",f"VermerkTitel {self.titel} nur Nullwerte",f"{self.inType} {self.outType} {self.richtung} {self.hhObjektRef.text}")

    def genTitel(self, titleDict):
        #logger.info(f"   -- genTitel {self.adr} {self.inType} {self.getHaushaltsobjekt()}")
        paraDict = {}
        paraDict.update({"Epl":self.epl})
        if self.outType != "Epl":
            paraDict.update({"Kap":self.kap})
        if self.outType == "Tgr":
            paraDict.update({"Tgr":self.tgr})
        if self.outType == "Tit":
            paraDict.update({"Tit":self.getTitel()})
        if self.outType == "Nr":
            if self.inType == "TGR":
                paraDict.update({"Tgr":self.getTgr()})
            else:
                paraDict.update({"Tit":self.titel})
                paraDict.update({"Nr":self.erlNr})
        if self.outType == "Hgr":
            if self.inType == "TGR":
                paraDict.update({"Tgr":self.getTgr()})
            paraDict.update({"Hgr":self.hgr})
        if self.outType == "Ogr":
            paraDict.update({"Ogr":self.ogr})
        if self.outType == "Grp":
            paraDict.update({"Grp":self.grp})
        # Prüfen, dass die Titel auch ordentlich belegt sind...
        test = paraDict.get("Tit")
        if test == "00000":
            logger.info(f"   -- ParaDict: {paraDict}")
            logger.info(f"Vh.Vermerk bei {self.inType=} {self.outType=} {self.richtung=} {self.vz=} {self.adr=} {self.hhObjektRef.text}")
            Const.protokoll(f"GenTitel {self.adr} Titel mit 00000",f"{self.inType=} {self.outType=} {self.richtung=} {self.vz=}",  f"{self.adr=} {self.hhObjektRef.text}")
            #logger.info(f"{self.adrxx}")

        #logger.info(f" {self.adr=}  -- ParaDict: {paraDict}")
        resultDict = self.filter(paraDict, Titel.titelDict)
        if len(resultDict) == 0:
            s1 = paraDict.get("Epl")
            s2 = paraDict.get("Kap")
            s3 = paraDict.get("Tit")
            if s1 is None or s2 is None or s3 is None:
                logger.info(f" - None bei Werten ... {s1} {s2} {s3}  {self.inType=} {self.outType=} {self.richtung=} {self.vz=} {self.adr=}"
                            f" {self.hhObjektRef.text}")
                logger.info(f" --   ParaDict: {paraDict}")
                logger.info(f" --   ohne Test  Result {len(resultDict)} Direktzugriff war None...")
                logger.info(f" --   Adr {self.adr}  {len(resultDict)}")
            else:
                adrTest = s1 + s2 + s3
                test = Titel.titelDict.get(adrTest)
                if test is None:
                    Const.protokoll(f"Vermerk zu {self.adr}",f"sucht Titel {adrTest}  {self.hhObjektRef.text}",f"Zugriff {paraDict} Vermerk an {self.inType} Vermerkobjekt Ebene {self.outType} in {self.richtung} {self.vz} " )
                    logger.info(f" - Null bei  {self.inType=} {self.outType=} {self.richtung=} {self.vz=} {self.adr=} {self.hhObjektRef.text}")
                    logger.info(f" --   ParaDict: {paraDict}")
                    logger.info(f" --   mit {adrTest} Result {len(resultDict)} Direktzugriff war None...")
                    logger.info(f" --   Adr {self.adr}  {len(resultDict)}")
                    #logger.info(f"{self.adrxx}")
                else:
                    logger.info(f" - Null im Result aber Titel gefunden   {self.inType=} {self.outType=} {self.richtung=} {self.vz=} {self.adr=} {self.hhObjektRef.text}")
                    logger.info(f" --    ParaDict: {paraDict}  Filter hats nicht kapiert")


        #if self.adr== "010123201":
        #    logger.info(f"  {self.adr} -- ParaDict: {paraDict} {self.titel=}")
        #    logger.info(f"  {self.adxxr} -- ParaDict: {paraDict}")
        for k, v in resultDict.items():
            self.addTitelNr(list(resultDict.keys())) # k="Titel Nr"
            #logger.info(f"   --- Titel: {k} -> {v} ermittelt")
            vermerkTitelRef = VermerkTitel(self.richtung, self.vz, k, titelRef=v, ref=self)
            self.hhObjektRef.addTitel(self.richtung, self.vz, k) # enthält auch die Nr.

    def filter(self,paraDict, aktDict):
        '''
        Filtert das Dict der Titel entsprechend der Suchwerte in paraDict und
        erstellt ein AusgabeDict der B1.b1Dict für passende Einträge
        :param paraDict:
        :param inputDict:
        :return:
        '''
        myDict = {}
        for k, v in aktDict.items():
            nr = ""
            update = True
            #if v.flexKennzeichen == "ja": # Flex getrennt betrachten
            #    continue
            for p, pv in paraDict.items():
                if p == "Epl":
                    if pv.strip() > "":
                        if pv != v.getEpl():
                            update = False
                            break
                elif p == "Kap":
                    if pv.strip() > "":
                        if pv == "00":
                            pass
                        else:
                            if pv != v.getKap():
                                update = False
                                break
                elif p == "Tgr":
                    if pv.strip() > "":
                        if pv[0:2] != v.getTgr()[0:2]:
                            update = False
                            break
                elif p == "Grp":
                    if pv.strip() > "":
                        if pv != (v.getGrp()):
                            update = False
                            break
                elif p == "Hgr":
                    if pv.strip() > "":
                        if pv != (v.getHgr()):
                            update = False
                            break
                elif p == "Ogr":
                    if pv.strip() > "":
                        if pv != (v.getOgr()):
                            update = False
                            break
                elif p == "Tit":
                    if pv.strip() > "":
                        if pv[3] == "X" or pv[3] == ".":
                            #if self.adr == "062040000":
                            #    logger.info(f"{k} {pv=} {p} {v.getTitel()} {self.adr=} {paraDict=} {self.inType} {self.outType=}")
                            #    logger.info(f"{k} {pv=} {p} {v.getTitel()} {self.adr=} {paraDict=} {self.inType} {self.outType=}")

                            tmp = v.getTitel()
                            #if self.adr == "062040000":
                            #    logger.info(
                            #        f"{tmp} {tmp[0:3]=} {pv[0:3]=} {tmp[4]=} {pv[4]=} {update=}")

                            if tmp[0:3] == pv[0:3] and tmp[4] == pv[4]:   # or tmp[3] == pv[4]):
                                pass
                            else:
                                update = False
                                break
                        else:
                            if pv != v.getTitel():
                                update = False
                                break
                elif p == "Nr":
                    if pv.strip() > "":
                        nr = pv.strip()
                else:
                    Const.protokoll(f"Generieren Filter",f"Filter {p=}  Objekt unbekannt","")
            if update:
                #if v.getGrp() == "381" or v.getGrp() == "981":
                #    continue
                check = myDict.get(k)
                if check is not None:
                    logger.info(f"   --- ABCD Dopplter Eintrag    {k}  ")
                myDict.update({(k+" "+nr):v})
        #logger.info(f"                  >>> Filter {len(myDict)=} Elemente")
        return myDict


class VermerkTitel(HaushaltsObjekt):
    vermerkTitelDict = {}
    invertedVermerkTitelDict = {}
    counter = 0
    def __init__(self, richtung, vz, titel,titelRef=None, ref=None):  # Ref ist das Vermerkhaushaltsobjekt
        typo = "vtitel"
        #logger.info(f"typo={type(ref.hhObjektRef)}")
        adr = ref.hhObjektRef.getPk()
        super().__init__(self, adr, typo, ref=ref)
        VermerkTitel.invertedVermerkTitelDict.update({self:self.adr})
        VermerkTitel.vermerkTitelDict.update({self.adr:self})
        self.titelRef = titelRef
        self.richtung = richtung
        self.vz = vz
        tmp = titel.split(" ")
        self.titel = tmp[0] # parLevel
        self.erl = ""
        if len(tmp) > 1:
            self.erl  = tmp[1]
        self.versionRef = Version.getVersion()
        self.versionRef.vermerkTitelDict.update({self.adr: self})
        self.versionRef.invertedVermerkTitelDict.update({self: self.adr})

        VermerkTitel.counter += 1



