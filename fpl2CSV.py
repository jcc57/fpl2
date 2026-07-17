""""
fplCSV
Schreiben der CSVs
Encoding windows-1252 explizit gesetzt
"""
import os
import csv
import logging
import re

from fplConst import loadVorspann
from hHh import HaushaltsObjekt, Epl, Kap, Tgr, Titel, Vermerk, Erl, VermerkObjekt , VermerkTitel
from fpl2util import Const
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def writeCSV(codeData, valueData, filename="test2.csv"):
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
        if (filename == filename):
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

    with open(filename, 'w', encoding='windows-1252', newline='') as write_obj:
        csv_writer = csv.writer(write_obj, delimiter=';')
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
            #csv_writer.writerows([f'"{wert}"' for wert in tupel])
    logger.info(f"Erstellt {filename} mit {len(valueData[0])} Zeilen ")
    print(f"Erstellt {filename} mit {len(valueData[0])} Zeilen ")

class Fpl2CSV():
        max = 70
        def __init__(self):
            self.data = []
            self.line = [""] * Fpl2CSV.max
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
            self.line = [""] * Fpl2CSV.max
        def writeIt(self,filename="test2"):
            filename = filename + ".csv"
            #code = [list(self.colDict.keys())]
            writeCSV([self.code], self.data,filename=filename)
            #logger.info(f"data {self.data}")
        def writeProt(code,value, filename=None):
            if filename is None:
                filename = "prot.csv"
            else:
                filename = filename + "_prot.csv"
            #code = [list(self.colDict.keys())]
            writeCSV([code], value,filename=filename)
            #logger.info(f"data {self.data}")

        def loadVorspann(self,ref):
            # linke identische Spalte versuchen zu laden
            self.wc("Epl", ref.getEpl())
            self.wc("Kap", ref.getKap())
            self.wc("EplKap", ref.getEpl()+ref.getKap())
            self.wc("Tgr", ref.getTgr3())
            self.wc("Titel", ref.getAdrCSV())  # adr
            self.wc("Hgr", ref.adr[4:5])  # adr
            self.wc("Ogr", ref.adr[4:6])  # adr
            self.wc("Grp", ref.adr[4:7])  # adr
            self.wc("EA", ref.getEA())


        def loadTitel(self,ref):
            self.wc(self.info,"titel")
            # [[adr, tgr, funktion, flexibilisiert, bereichsausnahme, zweck],
            #                                  [betragSoll, betragIst, betragRest], veListOut, vermerkOut, [erlOut, erlOut2]]})
            self.loadVorspann(ref)
            self.wc("Flex",ref.flexKennzeichen)  # zweck
            self.wc("Bereich",ref.bereichsKennzeichen)  # zweck
            self.wc("Zweckbestimmung",ref.zweck)  # zweck
            self.wc("Soll (Einnahmen)",ref.getBetrag("E"))  # ansatz
            self.wc("Soll (Ausgaben)",ref.getBetrag("A")) # ansatz
            self.wc("Reste",ref.betragR)  # ansatz
            self.wc("Funktion",ref.funktion)  # ansatz
            self.wc("Gesperrt",ref.getGesperrt())  # ansatz
            self.wc("Übertragbar",ref.getUebertragbar())  # ansatz
            self.wc("Verbindlich",ref.getVerbindlich())  # ansatz
            self.wc("Erl. verbindlich",ref.getVerbindlichMit())  # ansatz
            self.wc("Selbstbewirtschaftung",ref.getSB())  # ansatz
            self.wc("Status",ref.status)  # ansatz
            self.wc("Vorjahr",ref.getVorjahrMV())  # ansatz
            self.wc("Vorjahr Ansatz",ref.getVorjahrMVAnteil())  # ansatz
            self.wc("Anz.Vermerke",ref.getAnzVermerke())  # ansatz
            self.wc("Anz. Erl.",ref.getAnzErl())  # ansatz
            self.wc("Anz.extVermerke",ref.getAnzAnyVermerke())  # ansatz
            self.wc("extVermerke",ref.getAnyVermerke())  # ansatz

        def loadTitelVE(self,ref):
            tmp = False
            for ele in ref.ve:
                tmp = True
                self.wc(self.info, "titelve")
                self.loadVorspann(ref)
                self.wc("VE Jahr", ele[0])  # ansatz
                self.wc("VE Ansatz", ele[1])  # ansatz
                self.writeLine()

            if not tmp:
                self.wc("VE Jahr", "")  # ansatz
                self.wc("VE Ansatz", "")  # ansatz


        #logger.info(self.code)

        def loadVermerk(self, ref):
                self.wc(self.info, "vermerk")
                self.loadVorspann(ref.hhObjektRef)  # x=[adr, funktion, tgr, flex, bereich]
                self.wc("Vm.Anker", ref.hhObjektRef.otyp)  #
                self.wc("Vm.Typ", ref.vermerkTyp) #
                self.wc("Vm.Art",ref.vermerkArt)  # 20
                self.wc("Vm.Kennung",ref.vermerkKennung)  # 21
                self.wc("Vm.Nr"," " + ref.vermerkNr) # 22
                self.wc("Vm.Text",ref.text)
                self.wc("Vm.AnzErläuterugen", ref.getAnzErlDict())  # 24
                self.wc("Vm.Erläuterug", ref.getErlInfo())  # 24
                #self.wc("Vm.Anzahl",ref.anzahlSaetze)
                #self.wc("Vm.verbindlich",ref.verbindlich)  # 26
                self.wc("Vm.BetragInfo",ref.getBetragVermerk())  # 26
                self.wc("Vm.Q-Titel",str(ref.qNetto))  # 26
                self.wc("Vm.Z-Titel",str(ref.zNetto)) # 26
                self.wc("Vm.Kategorie",ref.cat)  # 26
                self.wc("Vm.von",ref.cata)  # 26
                self.wc("Vm.nach",ref.catb)  # 26

        def loadVermerkH(self,ref):
            if ref.richtung == "Q":
                text = "quelle"
            else:
                text = "ziel"
            self.wc(self.info, "v_" + text)
            self.loadVorspann(ref.hhObjektRef.hhObjektRef)  # x=[adr, funktion, tgr, flex, bereich]
            self.wc("Vh.Quelle/Ziel", ref.richtung + ref.vz)
            self.wc("Vh.Vermerk bei", ref.hhObjektRef.hhObjektRef.otyp)
            self.wc("Vh.Ebene", ref.outType)
            self.wc("Vh.Objekt", ref.getHaushaltsobjekt())
            self.wc("Vh.Anzahl", str(ref.getAnzahlTitel()))
            self.wc("Vh.Titel", str(ref.getTitelNr()))
            self.wc("Vh.Info zu Flex", ref.flex)

        def loadVermerkTitel(self,ref):
            self.wc(self.info, "v_titel")
            self.wc("Vh.Titel", ref.titel + " " + ref.erl)

        def loadErlaeuterung(self,ref):
            self.wc(self.info, "erlaeuterung")
            self.loadVorspann(ref.hhObjektRef)
            self.wc("erl.Format",ref.format)  # typ
            self.wc("erl.Typ",ref.erlTyp)  # typ
            self.wc("erl.Epl",ref.hhObjektRef.getEpl())  # adr
            self.wc("erl.Kap",ref.hhObjektRef.getKap())  # adr
            if len(ref.hhObjektRef.getTgr())>0:
                self.wc("erl.Tgr",ref.hhObjektRef.getTgr())  # adr
            else:
                self.wc("erl.Tgr","")  # adr
            self.wc("erl.Adr",ref.hhObjektRef.getPk())  # adr
            self.wc("erl.Nr", " " +str(ref.erlNr))  # vermerkNr
            #self.wc("erl.ErlNrNeu", " "+ str(ele[3]))  # nrneu
            self.wc("erl.Text", ref.text)  # text
            self.wc("erl.AnzSpalten",str(len(ref.info))) # VermerkNr
            self.wc("erl.ResteSpalten",ref.info) # VermerkNr
            self.wc("erl.Betrag", ref.erlBetrag)  # ansatzr
            self.wc("erl.AnzahlVermerke", ref.getAnzVermerke()) # VermerkNr
            self.wc("erl.Vermerke", ref.getVermerke()) # VermerkN

            '''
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
            '''
        def loadEpl(self,eplRef):
            self.wc(self.info, "epl")
            self.wc("Epl",eplRef.getEpl())
            self.wc("Kap","")
            self.wc("Tgr","")
            self.wc("EA","X")
            self.wc("Text",eplRef.text)
            self.writeLine()

        def loadKap(self,kapRef):
            #logger.info(f"Loading {kap} Kapitel zu {epl} mit {text}")
            self.wc(self.info, "kap")
            self.wc("Epl",kapRef.getEpl())
            self.wc("Kap",kapRef.getKap())
            self.wc("EA",kapRef.getEA())
            self.wc("Text",kapRef.text)
            self.writeLine()

        def loadTgr(self,ref):
            self.wc(self.info, "tgr")
            self.wc("Epl",ref.getEpl())
            self.wc("Kap",ref.getKap())
            self.wc("Tgr",ref.getTgr())
            self.wc("Text",ref.text)
            self.writeLine()

        def load(self, ref):
            if isinstance(ref, Epl):
                self.loadEpl(ref)
            elif isinstance(ref, Kap):
                self.loadKap(ref)
            elif isinstance(ref, Tgr):
                self.loadTgr(ref)
            elif isinstance(ref, Titel):
                self.loadTitel(ref)
                self.writeLine()
                self.loadTitelVE(ref)
            elif isinstance(ref, Vermerk):
                self.loadVorspann(ref)
                #if isinstance(ref.hhObjektRef, Titel):
                #    self.loadTitel(ref.hhObjektRef)
                self.loadVermerk(ref)
                self.writeLine()
            elif isinstance(ref, VermerkObjekt):
                #if isinstance(ref.hhObjektRef, Titel):
                #    self.loadTitel(ref.hhObjektRef.hhObjektRef)
                #self.loadVermerk(ref.hhObjektRef)
                self.loadVorspann(ref)
                self.loadVermerkH(ref)
                self.writeLine()
            elif isinstance(ref, Erl):
                self.loadVorspann(ref)
                #if isinstance(ref.hhObjektRef, Titel):
                #    self.loadTitel(ref.hhObjektRef)
                self.loadErlaeuterung(ref)
                self.writeLine()
            elif isinstance(ref, VermerkTitel):
                pass
                #self.loadVermerk(ref.hhObjektRef.hhObjektRef)
                #self.loadVermerkH(ref.hhObjektRef)
                #self.loadVermerkTitel(ref)
                #self.writeLine()

        def loadDelta(self, adr, refList):
            self.wc(self.info, "delta")
            self.wc("Titel", Const.getTitelCSV(adr))
            eList = []
            aList = []
            vList = []
            for tupel in refList:
                praefix = tupel[0].getStrVersion()
                titelRef = tupel[1]
                self.wc(praefix,"X")
                self.wc(praefix+" Einnahmen",titelRef.getBetrag("E"))
                eList.append([praefix,titelRef.getBetrag("E")])
                self.wc(praefix+" Ausgaben",titelRef.getBetrag("A"))
                aList.append([praefix,titelRef.getBetrag("A")])
                self.wc(praefix+" Summe VE", titelRef.getBetrag("VE"))
                vList.append([praefix,titelRef.getBetrag("VE")])
                self.wc(praefix+" Anz VE", titelRef.getAnzahlVE())
            txt = "DeltaEinnahmen"
            if self.allEqual(eList):
                self.wc(txt,"Nein")
            else:
                self.wc(txt,"Ja")
            txt = "DeltaAusgaben"
            if self.allEqual(aList):
                self.wc(txt,"Nein")
            else:
                self.wc(txt,"Ja")
            txt = "DeltaVE"
            if self.allEqual(vList):
                self.wc(txt,"Nein")
            else:
                self.wc(txt,"Ja")
            self.writeLine()

        def allEqual(self,lst):
            if not lst:
                return True
            first_second = lst[0][1]
            return all(item[1] == first_second for item in lst)


