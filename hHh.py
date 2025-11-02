'''
Modul für die Haushalsobjekte
h Hh ist das Haushaltsobjekt
'''
import logging

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class Hobjekt():
    hDict = {}
    ihDict = {}
    def __init__(self, subRef, adr, otyp, tgr="", ref=None):
        self.otyp = otyp
        self.adr = adr.ljust(7, "0")
        self.tgr = tgr
        self.setEA()
        self.erlList = []
        self.vermerkList = []
        self.betragOriginal = 0
        self.betragAbstimmung = 0
        self.hhObjektRef = ref
        Hobjekt.hDict.update({self.adr + ":" + otyp: self})
        Hobjekt.ihDict.update({self: subRef})
    def getPk(self):
        return self.adr
    def getEpl(self):
        return self.adr[0:2]
    def getKap(self):
        return self.adr[2:4]
    def getTgr(self):
        return self.tgr
    def getEA(self):
        return self.ea
    def setEA(self):
        if self.otyp == "Epl" or self.otyp == "Kap":
            self.ea = "X"
        elif self.otyp == "Tgr":
            self.ea = self.tgr[2].upper()
            self.tgr = self.tgr[0:2]
        else:
            if self.adr[4] >= "4" and self.adr[4] <= "9":
                self.ea = "A"
            elif self.adr[4] >= "0" and self.adr[4] <= "3":
                self.ea = "E"
            else:
                self.ea = "Y"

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
    def getAnzVermerk(self):
        return str(len(self.vermerkList))
    def getAnzErl(self):
        return str(len(self.erlList))


class Titel(Hobjekt):
    tDict = {}
    itDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"T", tgr=tgr, ref=ref)
        Titel.tDict.update({self.adr: self})
        Titel.itDict.update({self: self.adr})
        self.funktion = ""
        self.zweck = ""
        self.status = ""
        self.betragE = "0"
        self.betragA = "0"
        self.betragR = "0"
        self.bereichsKennzeichen = ""
        self.flexKennzeichen = ""
        self.ve = []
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


class Vermerk(Hobjekt):
    vermerkDict = {}
    ivermerkDict = {}
    counter = 0
    def __init__(self, adr, tgr=None, ref=None):
        super().__init__(self, adr,"vermerk", tgr=None, ref=ref)
        Vermerk.vermerkDict.update({self.adr: self})
        Vermerk.ivermerkDict.update({self:self.adr})
        self.nr = ""
        self.text = ""
        self.vermerkTyp = ""
        self.vermerkKennung = ""
        self.vermerkArt = ""
        self.vermerkBetrag = ""
        self.verbindlich = ""
        self.betrag = ""
        self.erlNrAlt = [] # format in vb
        self.erlNr = [] # format in vb
        self.erlInfo = []
        self.cat = ""
        self.cata = ""
        self.catb = ""

        #self.erlStatus = []
        #self.erlNr2 = []  # format in erl
        #self.statusErl = ""
        ref.addVermerkRef(self) # ref ist der Titel
        Vermerk.counter += 1

    def setNr(self, nr):
        self.nr = nr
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
    def addErlNrAlt(self, erlNr):
        for ele in erlNr:
            self.erlNrAlt.append(erlNr)
    def addErlInfo(self, erlList):
        for ele in erlList:
            self.erlInfo.append(erlList)
    def getErlInfo(self):
        return self.erlInfo
    def addAnz(self,ref):
        ref.addAnzVermerke(self)


class Erl(Hobjekt):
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

class Epl(Hobjekt):
    eplDict = {}
    ieplDict = {}

    def __init__(self, adr, text):
        super().__init__(self, adr,"Epl", tgr=None)
        Epl.eplDict.update({self.adr: self})
        Epl.ieplDict.update({self: self.adr})
        self.text = text

class Kap(Hobjekt):
    kapDict = {}
    ikapDict = {}
    def __init__(self, adr, text, ref=None):
        super().__init__(self, adr,"Kap", tgr=None, ref=ref)
        Kap.kapDict.update({self.adr: self})
        Kap.ikapDict.update({self: self.adr})
        self.text = text

class Tgr(Hobjekt):
    tgrDict = {}
    itgrDict = {}

    def __init__(self, adr, tgr, text,ea, ref=None):
        super().__init__(self, adr,"Tgr", tgr=tgr+ea, ref=ref)
        Tgr.tgrDict.update({self.adr: self})
        Tgr.itgrDict.update({self: self.adr})
        self.text = text
        self.ea = ea

class VermerkH(Hobjekt):
    vhDict = {}
    ivhDict = {}
    counter = 0
    def __init__(self, richtung, vz, intype, outtype , flex, ref=None):  # Ref ist der Vermerk
        typo = "vh"
        adr = ref.getPk()
        super().__init__(self, adr, typo, ref=ref)
        VermerkH.vhDict.update({self:self.adr})
        VermerkH.ivhDict.update({self.adr:self.adr})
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
        VermerkH.counter += 1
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
        else:
            logger.info(f"outtype nicht bekannt {self.outType=}")
            logger.info(f"{crash}")
        return " " + s  # csvblankführend

    def setValue(self, epl, kap, tgr, titel, erlNr, hgr, ogr, grp):
        self.epl = epl
        self.kap = kap
        self.tgr = tgr
        self.titel = titel
        self.erlNr = erlNr
        self.hgr = hgr
        self.ogr = ogr
        self.grp = grp





