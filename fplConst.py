""""
fplCSV
Schreiben der CSVs
Encoding windows-1252 explizit gesetzt
"""
import os
import csv
import datetime
import logging
import re

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
max = 51

def writeCSV(codeData, valueData, filename="test.csv"):
    """
    schreibenCSV Schreiben in csv aus den Parameterlisten
    :param filename:
    :param codeData: Liste Attribute
    :param valueData: Liste Values
    :return:
    """
    if len(valueData) == 0 or len(codeData) == 0:
        return
    try:
        if (filename == "test.csv" or filename == "test1.csv"):
            if os.path.exists(filename):
                os.remove(filename)

        print(f"Successfully deleted {filename} ")
    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
        return
    except PermissionError:
        print(f"Error: Permission denied deleting {filename}'.")
        return
    except OSError as e:
        print(f"Error: Unable to rename file due to OS error – {e}")
        return
    except Exception as e:
        print(f"Unexpected error: {e}")
        return

    #data = [dataIn]
    with open(filename, 'w', encoding='windows-1252', newline='') as write_obj:
    #ith open(filename, 'w', encoding='windows-utf8', newline='') as write_obj:
        #logger.info(f"writeCSV Raw {filename}")
        #logger.info(f"{valueData=} ")
        #logger.info(f"{codeData=}")
        csv_writer = csv.writer(write_obj, delimiter=';')
        #codeData  = [codeData]
        valueData = [valueData]
        # -- 1 Attributzeilen
        for fields in codeData:
            #if len(fields) > 0:
            csv_writer.writerow(fields)
            #logger.info(f"writeCSV Code {fields=}")
        # -- 2 Inhalte auswerfen
        for tupel in valueData:
            #logger.info(f"writeCSV Data {tupel=}")
            csv_writer.writerows(tupel)
    logger.info(f"Successfully wrote {filename} {len(valueData[0])} Zeilen ")


def getFieldList():
    # E K TGR T V E VE A W
    fieldList = []
    fieldList.append("Info") # 0
    fieldList.append("Haushaltsstelle")
    fieldList.append("Epl") #2
    fieldList.append("Kap")
    fieldList.append("Tgr") #4
    fieldList.append("Titel")
    fieldList.append("EA") #6
    fieldList.append("Text") #7 bei E P L

    # Titel T
    fieldList.append("Flexibilisiert") # 8
    fieldList.append("Bereichsausnahme")
    fieldList.append("Status") #10
    fieldList.append("Soll Einnahme")
    fieldList.append("Soll Ausgabe") #12
    fieldList.append("Reste")
    fieldList.append("Funktion") #14
    fieldList.append("Zweckbestimmung") #15
    fieldList.append("VE Ansatz") #16
    fieldList.append("VE Jahr") #17
    #     # V Titel Vermerk
    fieldList.append("Vm.Anker") #18
    fieldList.append("Vm.Typ") #
    fieldList.append("Vm.Art") #20
    fieldList.append("Vm.Klasse") #21
    fieldList.append("Vm.Nr") #22
    fieldList.append("Vm.Text")
    fieldList.append("Vm.Erläuterug") #24
    fieldList.append("Vm.Zuordnung")
    fieldList.append("Vm.verbindlich")  # 26
    fieldList.append("Vh.Quelle/Ziel") #27
    # An
    fieldList.append("Vh.Objekttyp") #28
    fieldList.append("Vh.ObjektTitel")
    fieldList.append("Vh.ObjektGrp")  # 30
    fieldList.append("Vh.Flexinfo") #31
    # offen
    fieldList.append("Vh.ErlNr") #32
    fieldList.append("frei") #
    fieldList.append("frei") #34
    fieldList.append("frei")
    # E typ, adr, vermerkNr,"", text, ansatz
    fieldList.append("erl.Typ") #36
    fieldList.append("erl.Adresse")
    fieldList.append("erl.ErlNr") #38
    fieldList.append("erl.ErlNrNeu")
    fieldList.append("erl.ErlText") #40
    fieldList.append("erl.ErlAnsatz")
    fieldList.append("erl.ErlRest") #41
    fieldList.append("erl.VermerkNr") #42
    return [fieldList]

def loadEpl(data, epl, text):
    line = [""] * max
    line[0] = "epl"
    line[2] = epl
    line[7] = text
    return data.append(line)

def loadKap(data, epl, kap, text):
    #logger.info(f"Loading {kap} Kapitel zu {epl} mit {text}")
    line = [""] * max
    line[0] = "kap"
    line[2] = epl
    line[3] = kap
    line[7] = text
    return data.append(line)

def loadTgr(data, epl, kap,tgr, text):
    line = [""] * max
    line[0] = "tgr"
    line[2] = epl
    line[3] = kap
    if tgr[2:3] == "e":
        line[6] = "E"  # ea
    else:
        line[6] = "A"  # ea
    line[4] = tgr[0:2]
    line[7] = text
    return data.append(line)


def loadVorspann(line,x, anker=None):
    # linke identische Spalte versuchen zu laden
    line[1] = x[0]  # adr
    line[2] = x[0][0:2]
    line[3] = x[0][2:4]
    line[4] = x[1]  # tgr passend bei titel, mit ae bei den anderen
    # ea kommen im Titel an und dort passend eingestellt.
    if anker is None:  # Trennung nach Hauptgruppe
        if x[0][4:5] > "3":
            line[6] = "A"  # ea
        else:
            line[6] = "E"  # ea
    elif anker[0] == "K" or anker[0] == "E": # keine Trennung möglich
        line[6] = "X"  # kapitel oder tgr
    else: # Trennung nach e oder a
        if anker[4][2:3] == "e":
            line[6] = "E"  # ea
        else:
            line[6] = "A"  # ea
    line[14] = x[2]  # funktion
    line[8] = x[3]  # flex
    line[9] = x[4]  # bereich


def loadTitel(data, v, hhDict=None):
    #logger.info(v)
    line = [""] * max
    line[0] = "titel"
    x = v[0]
    # [[adr, tgr, funktion, flexibilisiert, bereichsausnahme, zweck],
    #                                  [betragSoll, betragIst, betragRest], veListOut, vermerkOut, [erlOut, erlOut2]]})
    loadVorspann(line, x)
    line[15] = x[5]  # zweck
    y = v[1]
    line[11] = y[0]  # ansatz
    line[12] = y[1]  # soll
    line[13] = y[2]  # ist
    data.append(line)
    ve = v[2] # ve
    for ele in ve:
        line = [""] * max
        line[0] = "titelve"
        loadVorspann(line, x)
        #
        line[16] = ele[0]  # Jahr
        line[17] = ele[1]  # Ansatz
        data.append(line)
    vm = v[3]  # vermerk
    loadVermerk(data, vm, hhDict=hhDict)
    #                         erlOut2.append([typ, adr, vermerkNr,"", text, ansatz,""])
    #logger.info(f"======> {v[4]}")
    #logger.info(f"======> {v[4][0]}")
    #logger.info(f"======> {v[4][1]}")
    for ele in v[4][0]:
        #logger.info(f"======> {ele=}")
        line = [""] * max
        line[0] = "erläuterung1"
        loadVorspann(line, x)
        line[36] = ele[0]  # typ
        line[37] = ele[1]  # adr
        line[38] = str(ele[2])  # vermerkNr
        line[39] = ele[3]  # nrneu
        line[40] = ele[4]  # text
        line[41] = ele[5]  # ansatzr
        line[42] = ele[6]  # reste
        line[43] = ele[7]  # VermerkNr
        #line[22] = ele[7]  # VermerkNr
        data.append(line)
    for ele in v[4][1]:
        line = [""] * max
        line[0] = "erläuterung2"
        loadVorspann(line, x)
        line[36] = ele[0]  # typ
        line[37] = ele[1]  # adr
        line[38] = str(ele[2])  # vermerkNr
        line[39] = ele[3]  # nrneu
        line[40] = ele[4]  # text
        line[41] = ele[5]  # ansatzr
        line[42] = ele[6]  # reste
        line[43] = ele[7]  # VermerkNr
        #line[22] = ele[7]  # VermerkNr
        data.append(line)
    return

def loadVermerk(data, vm, op=None, hhDict=None):
    for ele in vm:
        line = [""] * max
        line[0] = ("vermerk")
        loadVorspann(line,[ele[1],ele[4],"","",""], anker=ele) # x=[adr, funktion, tgr, flex, bereich]
        #logger.info(f"load vermerk {ele[1]}")
        #  Hinweis           eintrag = [parObjekt, adr, epl, kap, tgr, titel, vermerkTyp, vermerkArt, vermerknr, s4,...]
        # eintrag = [parObjekt, adr 1, epl 2, kap 3, tgr 4, titel 5, vermerkTyp 6, vermerkArt 7, vermerknr 8, s4 9,
        #          erlList 10, erl(..frei) 11, vb 12, erlInfo 13] # in analyse from 14  from t0 15 rest 16
        line[18] = ele[0]  # Anker
        line[19] = ele[6]  # Typ
        art1 = re.findall(r"art=(.*?),", ele[7])
        art2 = re.findall(r"kennung=(.{3})", ele[7] )
        if len(art1) > 0 and len(art2) > 0:
            line[20] = art1[0] # ele[12]  # Verbindlich Zweckgebunden V
            line[21] = art2[0] #
        else:
            line[20] = ele[7]
            line[21] = ""
        line[22] = " " + str(ele[8]) + " " # Nr
        line[23] = ele[9].replace("NrX","Nr.")  # Text
        if len(ele[10]) > 0: # Erläuterungen
            line[24] = ele[10]
        if len(ele[13]) > 0: # Erläuterungen Umsetzung
            line[25] = ele[13]
        line[26] = ele[12] # vb
        # sinnlose Versuche zum Thema Erläuterungsnr hier
        #x1 = ', '.join(map(str, ele[10]))
        #line[24] = " " + x1 + " "  # gefundene Erläuterung in Tabelle führt zu Unsinn in der csv
        #if len(ele[10]) > 0:
        #    line[24] = ele[10]
        #if len(ele[10]) > 0:
        #    logger.info(f"Vermerkinfo XXX : {ele[10]=} -> {x1=}")
        infoVermerk = ele[16]
        #if len(infoVermerk) > 0:
        #    line[25] = infoVermerk[1] + "/" + infoVermerk[0] # frei
         #   line[26] = infoVermerk[2] # frei


        #   logger.info(f"vermerk {line[1]} {ele[8]}")
        #logger.info(f"vermerkTitel {ele[1]}")
        #logger.info(f"  {ele[14]=} ")
        #logger.info(f"  {ele[15]=} ")

        data.append(line)
        for ele1 in ele[14]: # abgebende Haushaltsstellen
            line = [""] * max
            line[0] = "v_quelle"
            loadVorspann(line, [ele[1], ele[4], "", "", ""], anker=ele)  # x=[adr, funktion, tgr, flex, bereich]
            # Kopie
            line[18] = ele[0]  # Anker
            line[19] = ele[6]  # Typ
            art1 = re.findall(r"art=(.*?),", ele[7])
            art2 = re.findall(r"kennung=(.{3})", ele[7])
            if len(art1) > 0 and len(art2) > 0:
                line[20] = art1[0]  # ele[12]  # Verbindlich Zweckgebunden V
                line[21] = art2[0]  #
            else:
                line[20] = ele[7]  # ele[12]  # Verbindlich Zweckgebunden V
                line[21] = ""
            line[22] = str(ele[8]) + " "  # Nr
            # ab hier
            line[27] = "Q" + ele1[0]
            tmp1  = ele1[5].replace("X",".")
            line[28] = tmp1  # Typ Objekt
            tmpobjekt = ele1[2].split(":")
            line[29] = tmpobjekt[0]
            line[30] = ele1[3]
            line[31] = ele1[4]
            line[32] = tmpobjekt[1]
            data.append(line)

        for ele1 in ele[15]: # abgebende Haushaltsstellen
            line = [""] * max
            line[0] = "v_ziel"
            loadVorspann(line, [ele[1], ele[4], "", "", ""], anker=ele)  # x=[adr, funktion, tgr, flex, bereich]
            # Kopie
            line[18] = ele[0]  # Anker
            line[19] = ele[6]  # Typ
            art1 = re.findall(r"art=(.*?),", ele[7])
            art2 = re.findall(r"kennung=(.{3})", ele[7])
            if len(art1) > 0 and len(art2) > 0:
                line[20] = art1[0]  # ele[12]  # Verbindlich Zweckgebunden V
                line[21] = art2[0]
            else:
                line[20] = ele[7]  #art2[0]  #art1[0]  # ele[12]  # Verbindlich Zweckgebunden V
                line[21] = ""
            line[22] = str(ele[8]) + " "  # Nr
            # ab hier
            line[27] = "Z" + ele1[0]
            tmp1  = ele1[5].replace("X",".")
            line[28] = tmp1  # Typ Objekt
            tmpobjekt = ele1[2].split(":")
            line[29] = tmpobjekt[0]
            line[30] = ele1[3]
            line[31] = ele1[4]
            line[32] = tmpobjekt[1]
            data.append(line)
            if hhDict is not None:
                loadHHSt(ele1,line, hhDict)
            else:
                logger.info(f"vermerkTitel {hhDict}")
        if False:
            for ele1 in ele[15]:  # abgebende Haushaltsstellen
                # logger.info(f" empfangende HHSt {ele1=}")
                line = [""] * max
                line[0] = "vermerk_titel"
                line[1] = ele[1]  # adr
                line[2] = ele[2]
                line[3] = ele[3]
                line[4] = ele[4]  # tgr
                #
                line[24] = ele1[0]
                line[25] = ele1[1]
                line[26] = ele1[2]
                line[27] = ele1[3]
                # logger.info(f"Vempfangend: {ele1}")
                data.append(line)
            # if len(ele[12]) > 0:
            #    logger.info(f"loadTitel: XXXX {ele=} {ele[12]=}")
            for ele1 in ele[16]:
                # logger.info(f"loadTitel: VmErlNr {ele1=}")
                line[0] = "VmErlNrSoll"
                line[24] = ""
                line[25] = ""
                line[26] = ""
                line[27] = ""
                line[38] = str(ele1)
                data.append(line)
            for ele1 in ele[13]:
                # logger.info(f"loadTitel: VmErlNrIst {ele1=}")
                line[0] = "VmErlNrIst"
                line[24] = ""
                line[25] = ""
                line[26] = ""
                line[27] = ""
                line[38] = str(ele1[0])  # erlNr
                line[43] = ele1[1]
                data.append(line)

def loadHHSt(ele1,line,hhDict):
    #logger.info(f"HHST {ele1}")
    pass

def loadNonTitel(data, v, hhDict=None):
    # nur Vermerke übernehmen
    for ele0 in v[2]:
        if len(ele0) > 0:
            #logger.info(f"  ==> loadNonTitel {ele0}")
            loadVermerk(data,   ele0, hhDict=hhDict)

        #for ele1 in ele0:
        #    loadVermerk(data, ele1)
        #    logger.info(f"  ==> VM1 {ele1=}")

class neon():
    max = 42
    def __init__(self):
        self.data = []
        self.line = [""] * max
        self.firstLine = []
        self.colDict = {} # "attribut", vermerkNr
        self.code = []
        self.hhDict = {}
        self.nr = -1
        self.info = "info"
    def getCellNr(self,col):
        pos = self.colDict.get(col)
        if pos is None:
            self.nr += 1
            self.colDict.update({col: self.nr})
            self.code.append(col)
            #logger.info(f"code {self.code}")
            #logger.info(f"Dict {self.colDict}")

            return self.nr
        else:
            return pos
    def wc(self,col,value):
        nr = self.getCellNr(col)
        self.line[nr] = value
    def writeLine(self):
        self.data.append(self.line)
        self.line = [""] * max
    def writeIt(self):
        #code = [list(self.colDict.keys())]
        writeCSV([self.code], self.data,filename="test1.csv")
        #logger.info(f"data {self.data}")

    def loadVorspann(self,x, anker=None):
        # linke identische Spalte versuchen zu laden
        self.wc("Haushaltsstelle", x[0])  # adr
        self.wc("Epl", x[0][0:2])
        self.wc("Kap", x[0][2:4])
        self.wc("Tgr", x[1])
        if anker is None:  # Trennung nach Hauptgruppe
            if x[0][4:5] > "3":
                self.wc("EA", "A")
            else:
                self.wc("EA", "E")
        elif anker[0] == "K" or anker[0] == "E":  # keine Trennung möglich
            self.wc("EA", "X")
        else:  # Trennung nach e oder a
            if anker[4][2:3] == "e":
                self.wc("EA", "E")
            else:
                self.wc("EA", "A")
        self.wc("Funktion", x[2])
        self.wc("Flex", x[3])
        self.wc("Bereich", x[4])

    def title(self,v):
        self.wc(self.info,"titel")
        x = v[0]
        # [[adr, tgr, funktion, flexibilisiert, bereichsausnahme, zweck],
        #                                  [betragSoll, betragIst, betragRest], veListOut, vermerkOut, [erlOut, erlOut2]]})
        self.loadVorspann(x)
        self.wc("Zweckbestimmung",x[5])  # zweck
        y = v[1]
        self.wc("Ansatz",y[0])  # ansatz
        self.wc("Soll Einnahme",y[1])  # ansatz
        self.wc("Soll Ausgabe",y[2])  # ansatz
        self.writeLine()
        ve = v[2]  # ve
        self.getCellNr("VE Jahr")  # ansatz
        self.getCellNr("VE Ansatz")  # ansatz
        for ele in ve:
            self.wc(self.info, "titelve")
            self.loadVorspann(x)
            self.wc("VE Jahr", ele[0])  # ansatz
            self.wc("VE Ansatz", ele[1])  # ansatz
            self.writeLine()
        vm = v[3]  # vermerk
        self.loadVermerk(vm)
        for ele in v[4][0]:
            self.loadErlaeuterung(x,ele,text="1")
        for ele in v[4][1]:
            self.loadErlaeuterung(x,ele,text="2")
    #logger.info(self.code)

    def loadVermerk(self, vm, op=None, hhDict=None):
        for ele in vm:
            self.wc(self.info, "titel")
            self.loadVorspann([ele[1], ele[4], "", "", ""], anker=ele)  # x=[adr, funktion, tgr, flex, bereich]
            #logger.info(f"load vermerk {ele[1]}")
            #  Hinweis           eintrag = [parObjekt, adr, epl, kap, tgr, titel, vermerkTyp, vermerkArt, vermerknr, s4,...]
            # eintrag = [parObjekt, adr 1, epl 2, kap 3, tgr 4, titel 5, vermerkTyp 6, vermerkArt 7, vermerknr 8, s4 9,
            #          erlList 10, erl(..frei) 11, vb 12, erlInfo 13] # in analyse from 14  from t0 15 rest 16
            art1 = re.findall(r"art=(.*?),", ele[7])
            art2 = re.findall(r"kennung=(.{3})", ele[7])
            if len(art1) == 0 :
                art1 = [" "]
            if len(art2) == 0 :
                art2 = [" "]
            self.wc("Vm.Anker", ele[0])  #
            self.wc("Vm.Typ", ele[6])  #
            self.wc("Vm.Art",art1[0])  # 20
            self.wc("Vm.Klasse",art2[0])  # 21
            self.wc("Vm.Nr"," " + str(ele[8]) + " ")  # 22
            self.wc("Vm.Text",ele[9].replace("NrX", "Nr."))
            self.wc("Vm.Erläuterug",ele[11])  # 24
            if len(ele[10]) > 0:  # Erläuterungen
                self.wc("Vm.Zuordnung",ele[10])
            else:
                self.wc("Vm.Zuordnung","")
            if len(ele[13]) > 0:  # Erläuterungen Umsetzung
                self.wc("Vm.Zuordnung",ele[13])
            else:
                self.wc("Vm.Zuordnung","")
            self.wc("Vm.verbindlich",ele[12])  # 26
            self.writeLine()
            for ele1 in ele[14]:
                self.loadHaushaltVermerk(ele,ele1,richtung="Q",text="quelle")
            for ele1 in ele[15]:
                self.loadHaushaltVermerk(ele,ele1,richtung="Z",text="Ziel")

    def loadHaushaltVermerk(self,ele,ele1,richtung=None,text=None):
        self.wc(self.info, "v_" + text)
        self.loadVorspann([ele[1], ele[4], "", "", ""], anker=ele)  # x=[adr, funktion, tgr, flex, bereich]
        # Kopie
        # ab hier
        self.wc("Vh.Quelle/Ziel", richtung + ele1[0])
        #logger.info(f"{ele=}")
        #logger.info(f"{ele1=}")
        tmp1 = ele1[5].replace("X", ".")
        self.wc("Vh.Objekttyp", tmp1)
        #
        tmpobjekt = ele1[2].split(":")
        #logger.info(f"{tmpobjekt=} {ele1=} ")

        self.wc("Vh.ObjektTitel", tmpobjekt[0])
        self.wc("Vh.ErlNr", tmpobjekt[1]+" ")
        #
        self.wc("Vh.ObjektGrp", ele1[3])
        self.wc("Vh.Flexinfo", ele1[4])
        #self.wc("Vh.ErlNr", ele1[5])
        self.writeLine()

    def loadErlaeuterung(self,x,ele,text="",hhDict=None):
        if hhDict is not None:
            logger.info(f"======> {ele=}")
        self.wc(self.info, "v_" + "erlaeuterung"+text)
        self.loadVorspann(x)
        self.wc("erl.Typ",ele[0])  # typ
        self.wc("erl.Adresse",ele[1])  # adr
        self.wc("erl.Epl",ele[1][0:2])  # adr
        self.wc("erl.Kap",ele[1][2:4])  # adr
        if len(ele[1]) == 6:
            #logger.info(f"   -- Erlaeuterung {x}")
            #logger.info(f"   -- Erlaeuterung {ele}")
            self.wc("erl.Tgr",ele[1][4:7])  # adr
        else:
            self.wc("erl.Tgr","")  # adr
        self.wc("erl.Adresse",ele[1])  # adr

        self.wc("erl.ErlNr", " " +str(ele[2]))  # vermerkNr
        self.wc("erl.ErlNrNeu", " "+ str(ele[3]))  # nrneu
        self.wc("erl.ErlText", ele[4])  # text
        self.wc("erl.ErlAnsatz", ele[5])  # ansatzr
        self.wc("erl.ErlRest",ele[6])  # reste
        self.wc("erl.VermerkNr", ele[7]) # VermerkNr
        self.writeLine()

    def loadNonTitel(self,v,hhDict=None):
        # nur Vermerke übernehmen
        #logger.info(f"nonTitel    {v[0]=}{v[1]=}{len(v[2])} ")
        #if len(v) > 2:
        #    logger.info(f"            {v} ")
        # Texte einladen
        adr = v[0]
        if len(adr) == 2:
            self.loadEpl(adr[0:2], v[1])
        elif len(adr) == 4:
            self.loadKap(adr[0:2], adr[2:4], v[1])
        else:
            self.loadTgr(adr[0:2], adr[2:4],adr[4:7],v[1])

        if len(v) > 2:
            for ele0 in v[2]:
                if len(ele0) > 0:
                    #logger.info(f"  ==> loadNonTitel {ele0}")
                    self.loadVermerk(ele0, hhDict=hhDict)
        if len(v) > 3:
            for ele0 in v[3]:
                if len(ele0) > 0:
                    #logger.info(f"--> {ele0} ")
                    pass
                    # updateNonTitel((aktAdr + aktea), aktText, resultList, erlOut, aktTgr])
                    self.loadErlaeuterung([v[0]," ","","",""],ele0, hhDict=hhDict)
        return

    def loadEpl(self,epl, text):
        self.wc(self.info, "epl")
        self.wc("Epl",epl)
        self.wc("Kap","")
        self.wc("Tgr","")
        self.wc("EA","X")
        self.wc("Text",text)
        self.writeLine()

    def loadKap(self,epl, kap, text):
        #logger.info(f"Loading {kap} Kapitel zu {epl} mit {text}")
        self.wc(self.info, "kap")
        self.wc("Epl",epl)
        self.wc("Kap",text)
        self.wc("EA","X")
        self.wc("Text",text)
        self.writeLine()

    def loadTgr(self,epl, kap,tgr, text):
        self.wc(self.info, "tgr")
        self.wc("Epl",epl)
        self.wc("Kap",kap)
        self.wc("Tgr",tgr)
        if tgr[2:3] == "e":
            self.wc("EA","E")
        else:
            self.wc("EA","A")
        self.wc("Text",text)
        self.writeLine()


