'''
Modul für die Haushalsobjekte
h Hh ist das Haushaltsobjekt
'''
import logging
from  fpl2util import Const

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class HaushaltsObjekt():

    @staticmethod
    def genAllTitel():
        """
        Je VermerkHObjekt ermitteln der Titel
        :return:
        """

        i = 0
        for k, v in VermerkObjekt.ivhDict.items():
            k.genTitel(Titel.titelDict)
            i = i + 1
            #if i > 200:
            #    break


    @staticmethod
    def genNetto():
        """
        Je VermerkHObjekt Aggregation, Eintragen der Titel und anderer Eigenschaften
        :return:
        """
        anzahlEliminiert = 0
        anzahlNetto = 0
        anzahlKombis = 0
        anzahlIdentischKombis = 0
        auswerteDict = {}
        logger.info(f"Pass 1)")
        #
        for k, v in Vermerk.ivermerkDict.items():
            # Bilden der je Vermerk Menge an NettoTiteln
            quelle = None
            ziel = None
            for ele in k.qPlus:
                if ele in k.qMinus:
                    anzahlEliminiert += 1
                    pass
                else:
                    k.qNetto.append(ele)
                    k.addTitelNetto("Q",ele)
                    anzahlNetto += 1

            for ele in k.zPlus:
                if ele in k.zMinus:
                    anzahlEliminiert += 1
                    pass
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
        for k, v in Vermerk.ivermerkDict.items():
            for ele in k.qNetto:
                for ele2 in k.zNetto:
                    if ele == ele2:
                        anzahlIdentischKombis += 1
                    else:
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
            if len(v) > 4:
                logger.info(f"............ {k}  ")
                for ele in v:
                    logger.info(f"............. {ele}")
        Const.protokoll("Anzahl Titel in Vemerken",f"Netto -  {anzahlNetto}","under Construction")
        Const.protokoll("Anzahl Q->Z  ",f"Kombis - {anzahlKombis}","für Solländerungen under Construction")
        logger.info(f"Anzahl eliminiert.... {anzahlEliminiert}")
        logger.info(f"Anzahl netto     .... {anzahlNetto}")
        logger.info(f"Anzahl kombis    .... ")

    haushaltsObjektDict = {}
    invHaushaltsObjektDict = {}
    def __init__(self, subRef, adr, otyp, tgr="", ref=None):
        self.otyp = otyp
        self.adr = adr.ljust(9, "0")
        self.tgr = tgr
        self.setEA()
        self.erlList = []
        self.vermerkList = []
        self.betragOriginal = 0
        self.betragAbstimmung = 0
        self.hhObjektRef = ref #übergeordnetes Objekt
        self.hhObjektBottomRef = []
        self.text = ""
        #self.hhObjekt = 0
        if self.hhObjektRef is not None:
            self.hhObjektRef.hhObjektBottomRef.append(self)
        HaushaltsObjekt.haushaltsObjektDict.update({self.adr + ":" + otyp: self})
        HaushaltsObjekt.invHaushaltsObjektDict.update({self: subRef})
    def getPk(self):
        return self.adr
    def getAdrCSV(self):
        #return  str(f"\'{self.adr}")
        return  str(f"\'{self.adr}")
    def getEpl(self):
        return self.adr[0:2]
    def getKap(self):
        return self.adr[2:4]
    def getTgr(self):
        if self.tgr is not None:
            return self.tgr[0:2]
        else:
            return "00" # "elf.tgr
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
    def setBetragAbstimmung(self, betragAbstimmung):
        self.betragAbstimmung = betragAbstimmung
    def addBetragOriginal(self, betragOriginal):
        self.betragOriginal += betragOriginal
    def getAnzVermerke(self):
        return str(len(self.vermerkList))
    def getAnzErl(self):
        return str(len(self.erlList))


class Titel(HaushaltsObjekt):
    titelDict = {}
    invertedTitelDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"T", tgr=tgr, ref=ref)
        Titel.titelDict.update({self.adr: self})
        Titel.invertedTitelDict.update({self: self.adr})
        self.funktion = ""
        self.zweck = ""
        self.status = ""
        self.betragE = "0"
        self.betragA = "0"
        self.betragR = "0"
        self.bereichsKennzeichen = ""
        self.flexKennzeichen = ""
        self.ve = []
        self.mitveranschlagtList = ""
        self.anyVermerke = []
        self.anzVermerke = 0
        self.anzErlVermerke = 0
        self.anzErl = 0
        Vermerk.counter += 1

    def setFunktion(self, funktion):
        self.funktion = funktion

    def setZweck(self, zweck):
        self.zweck = zweck
    def setStatus(self, status):
        self.status = status

    def setbetragE(self, betragE):
        self.betragE = betragE

    def setbetragA(self, betragA):
        self.betragA = betragA

    def setbetragR(self, betragR):
        self.betragR = betragR

    def setBereichskennzeichen(self, bereichsKennzeichen):
        self.bereichsKennzeichen = bereichsKennzeichen

    def setFlexKennzeichen(self, flexKennzeichen):
        self.flexKennzeichen = flexKennzeichen

    def addVE(self, jahr, betrag):
        self.ve.append([jahr, betrag])

    def setMitveranschlagt(self, mitveranschlagtList):
        self.mitveranschlagtList = mitveranschlagtList


    def addAnyVermerke(self, eintrag):
        logger.info(f"addAnyVermerke Eintrag {eintrag}")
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
        tmp = ""
        for eintrag in self.anyVermerke:
            if eintrag[0].kennung == "VSV":
                tmp = tmp + " " +  eintrag[1] + " " + eintrag[2]
        return tmp.lstrip(" ")

    def getAnzAnyVermerke(self):
        return (len(self.anyVermerke))

    def getAnzBottom(self,par="Vermerk"):
        i= 0
        for ele in self.hhObjektBottomRef:
            if isinstance(ele, type(par)):
                i += 1
        return str(i)

    def getAnyVermerke(self):
        tmpList = ""
        for eintrag in self.anyVermerke:
            tmp = tmp + " " + eintrag[1] + " " + eintrag[2] + " " + eintrag[3]
        return tmpList

class Vermerk(HaushaltsObjekt):
    vermerkDict = {}
    ivermerkDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"vermerk", tgr=None, ref=ref)
        Vermerk.vermerkDict.update({self.adr: self})
        Vermerk.ivermerkDict.update({self:self.adr})
        self.vermerkNr = ""
        self.vermerkTyp = ""
        self.vermerkKennung = ""
        self.vermerkArt = ""
        self.vermerkBetrag = ""
        self.verbindlich = ""
        self.erlNrAlt = [] # format in vb
        self.erlNr = [] # format in vb
        self.erlInfo = []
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
        #self.erlNr2 = []  # format in erl
        #self.statusErl = ""
        ref.addVermerkRef(self) # ref ist der Titel
        Vermerk.counter += 1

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
    def getVermerkKennung(self):
        return self.vermerkKennung
    def getBetrag(self):
        return self.vermerkBetrag
    def setVermerkArt(self, vart):
        if isinstance(vart, list):
            if len(vart) > 0:
                self.vermerkArt = vart[0]

    def setVermerkBetrag(self, betrag):
        self.vermerkBetrag = betrag
    def setInfo(self, info):
        self.info = info
    def setVerbindlich(self, verbindlich):
        self.verbindlich = verbindlich
    def setBetrag(self, betrag):
        self.betrag = betrag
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
    def addErlNrAlt(self, erlNr):
        for ele in erlNr:
            self.erlNrAlt.append(erlNr)
    def addErlInfo(self, erlList):
        for ele in erlList:
            self.erlInfo.append(erlList)
            logger.info(f"--- > {self.adr} {erlList}")
    def getErlInfo(self):
        return self.erlInfo
    def addAnz(self,ref):
        ref.addAnzVermerke(self)
    def addTitel(self,qz,richtung,titel):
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
        if qz == "Q":
            self.qNetto.append(titelErl) # im Vermerk die Titel
        else:
            self.zNetto.append(titelErl)

        tmpList = titelErl
        erl = ""
        if len(tmpList) > 1 :
            erl = tmpList[1]
        titel = tmpList[0]
        refTitel = Titel.titelDict.get(titel)
        if refTitel is not None:
            refTitel.addAnyVermerke([self, titel, erl, qz]) # am Titel die Vermerke
        else:
            logger.info(f"addTitelNetto {qz} {titelErl} hat {titel} nicht ermittelt")

class Erl(HaushaltsObjekt):
    erlDict = {}
    ierlDict = {}
    counter = 0
    def __init__(self, adr, format,tgr=None, ref=None):
        adr = ref.getPk()
        super().__init__(self, adr,"Erl", tgr=None, ref=ref)
        Erl.erlDict.update({self.adr: self})
        Erl.ierlDict.update({self: self.adr})
        self.format = format
        self.erlNr = ""
        self.text = ""
        self.erlTyp = ""
        self.erlBetrag = ""
        #self.erlNr = []
        self.info = ""
        self.status = ""
        ref.addErlRef(self) # ref ist der Titel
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
    def setInfo(self, status):
        self.status = status

class Epl(HaushaltsObjekt):
    eplDict = {}
    ieplDict = {}

    def __init__(self, adr, text):
        super().__init__(self, adr,"Epl", tgr=None)
        Epl.eplDict.update({self.adr: self})
        Epl.ieplDict.update({self: self.adr})
        self.text = text

class Kap(HaushaltsObjekt):
    kapDict = {}
    ikapDict = {}
    def __init__(self, adr, text, ref=None):
        super().__init__(self, adr,"Kap", tgr=None, ref=ref)
        Kap.kapDict.update({self.adr: self})
        Kap.ikapDict.update({self: self.adr})
        self.text = text

class Tgr(HaushaltsObjekt):
    tgrDict = {}
    itgrDict = {}

    def __init__(self, adr, tgr, text, ea, ref=None):
        super().__init__(self, adr,"Tgr", tgr=tgr+ea, ref=ref)
        Tgr.tgrDict.update({self.adr: self})
        Tgr.itgrDict.update({self: self.adr})
        self.text = text
        self.ea = ea

class VermerkObjekt(HaushaltsObjekt):
    vhDict = {}
    ivhDict = {}
    counter = 0
    def __init__(self, richtung, vz, intype, outtype , flex, ref=None):  # Ref ist der Vermerk
        typo = "vh"
        adr = ref.getPk()
        super().__init__(self, adr, typo, ref=ref)
        VermerkObjekt.ivhDict.update({self:self.adr})
        VermerkObjekt.vhDict.update({self.adr:self.adr})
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
        VermerkObjekt.counter += 1

    def addTitelNr(self, titelNrList):
        self.titelNrList = titelNrList

    def getTitelNr(self):
        return self.titelNrList

    def getAnzahlTitel(self):
        return len(self.titelNrList)

    def getTitel(self):
        if self.titel == "51800":
            logger.info(f"getTitel {self.titel=}")
            logger.info(f"getTitelVermerkH filter {xxx=} unbekannt")
        return self.titel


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
            logger.info(f"outtype nicht bekannt {self.outType=}")
            logger.info(f"{crash}")

        return " " + s  # csvblankführend
    def getTgr(self):
        return self.tgr[:2]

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
                logger.info(f"{self.adrxx}")
        if hgr == "5" and self.inType == "HgrX":
            logger.info(f"Null {self.adr=} {self.hgt=} {hgr=}")
            logger.info(f"{self.adrxx}")
        if len(self.titel) < 5 and self.outType == "Tit": # fehler
            logger.info(f"{self.adr=} {self.titel=} {titel=}")
            logger.info(f"{self.adrxx}")
        if "51800" in self.titel: # erledigt
            logger.info(f"XXXXXXXXXXXXXXXXXXXXXXXXXXX {self.adr=} {self.titel=} {titel=}")
            logger.info(f"XXXXXXXXXXXXXXXXXXXXXXXXXXX {self.crash=} {self.titel=} {titel=}")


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
            logger.info(f"{self.adrxx}")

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
                    logger.info(f"VermerkH filter {p=} unbekannt")
                    logger.info(f"VermerkH filter {xxx=} unbekannt")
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
    vTitelDict = {}
    ivTitelDict = {}
    counter = 0
    def __init__(self, richtung, vz, titel,titelRef=None, ref=None):  # Ref ist das Vermerkhaushaltsobjekt
        typo = "vtitel"
        #logger.info(f"typo={type(ref.hhObjektRef)}")
        adr = ref.hhObjektRef.getPk()
        super().__init__(self, adr, typo, ref=ref)
        VermerkTitel.ivTitelDict.update({self:self.adr})
        VermerkTitel.vTitelDict.update({self.adr:self})
        self.titelRef = titelRef
        self.richtung = richtung
        self.vz = vz
        tmp = titel.split(" ")
        self.titel = tmp[0] # parLevel
        self.erl = ""
        if len(tmp) > 1:
            self.erl  = tmp[1]
        VermerkTitel.counter += 1



