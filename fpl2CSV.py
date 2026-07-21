""""
fpl2CSV
Schreiben der CSVs
Encoding windows-1252 explizit gesetzt
"""
import os
import csv
import logging

from fplObjects import Epl, Kap, Tgr, Titel, Vermerk, Erl, VermerkObjekt , VermerkTitel
from fpl2util import Const
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def writeCSV(codeData, valueData, filename="test2.csv"):
    """
    schreibenCSV Schreiben in eine csv aus den Tabellen codeDate und valueData
    :param filename:  ggf. überschreiben
    :param codeData:  Attribute als Tabelle
    :param valueData: Values als Tabelle
    :return:
    """
    if len(valueData) == 0 or len(codeData) == 0:
        return
    try:
        if filename == filename:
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
            csv_writer.writerow(fields)
        # -- 2 Inhalte auswerfen
        for tupel in valueData:
            csv_writer.writerows(tupel)
    print(f"Erstellt {filename} mit {len(valueData[0])} Zeilen ")

class Fpl2CSV:
        """
        Klasse Fpl2CSV

        """
        max = 70 # Spalten in Excel nachher als Höchstzahl
        def __init__(self):
            # der Header als Tabelle und als Dict
            self.code = []
            self.colDict = {} # enthält Attribut:Spalte
            # die Tabelle für jede Zeile
            self.data = []
            # aktuelle Zeile
            self.line = [""] * Fpl2CSV.max
            self.hhDict = {}
            self.nr = -1 # Spalte aktuell
            self.info = "info" # Überschrift für die erste Spalte

        def getCellNr(self,col):
            """
            Gibt die Spalte für ein Attribut zurück bzw. legt neue Attribute erstmals an
            :param col:
            :return:
            """
            pos = self.colDict.get(col)
            if pos is None:
                self.nr += 1
                self.colDict.update({col: self.nr})
                self.code.append(col)
                return self.nr
            else:
                return pos

        def wc(self,col,value):
            """
            Schreibt einen Wert in die passende Spalte (w.... c...) der aktuellen Zeile
            :param col:
            :param value:
            :return:
            """
            nr = self.getCellNr(col)
            self.line[nr] = value

        def writeLine(self):
            """
            Zeile an Data anhängen, initialisieren
            :return:
            """
            self.data.append(self.line)
            self.line = [""] * Fpl2CSV.max

        def writeIt(self,filename="test2"):
            """
            Erstellt via Funktion writeCSV die csv der Daten
            :param filename:
            :return:
            """
            filename = filename + ".csv"
            writeCSV([self.code], self.data,filename=filename)

        @staticmethod
        def writeProt(code, value, filename=None):
            """
            Erstellt die Protokolldatei nach gleichem Muster, die Protokolldaten liegen in Const
            - kann auch außerhalb der Klasse liegen
            :param code:
            :param value:
            :param filename:
            :return:
            """
            if filename is None:
                filename = "prot.csv"
            else:
                filename = filename + "_prot.csv"
            writeCSV([code], value,filename=filename)


        def loadVorspann(self,ref):
            """
            Links die identischen Spalten der CSV laden
            :param ref: ist ein Haushaltsobjekt
            :return:
            """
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
            """
            Zeile für Titel
            :param ref: Haushaltsobjekt für Titel
            :return:
            """
            self.wc(self.info,"titel")
            self.loadVorspann(ref)
            self.wc("Flex",ref.flexKennzeichen)
            self.wc("Bereich",ref.bereichsKennzeichen)
            self.wc("Zweckbestimmung",ref.zweck)
            self.wc("Soll (Einnahmen)",ref.getBetrag("E"))
            self.wc("Soll (Ausgaben)",ref.getBetrag("A"))
            self.wc("Reste",ref.betragR)
            self.wc("Funktion",ref.funktion)
            self.wc("Gesperrt",ref.getGesperrt())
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
            """
            Zeile für VE
            :param ref:
            :return:
            """
            tmp = False
            for ele in ref.ve:
                tmp = True
                self.wc(self.info, "Titel VE")
                self.loadVorspann(ref)
                self.wc("VE Jahr", ele[0])  # ansatz
                self.wc("VE Ansatz", ele[1])  # ansatz
                self.writeLine()
            if not tmp: # sicherstellen, dass VE an gleicher Stelle ist
                self.wc("VE Jahr", "")  # ansatz
                self.wc("VE Ansatz", "")  # ansatz


        def loadVermerk(self, ref):
                """
                Zeile Vermerk
                :param ref:
                :return:
                """
                self.wc(self.info, "vermerk")
                self.loadVorspann(ref.hhObjektRef)
                self.wc("Vm.Anker", ref.hhObjektRef.otyp)
                self.wc("Vm.Typ", ref.vermerkTyp)
                self.wc("Vm.Art",ref.vermerkArt)
                self.wc("Vm.Kennung",ref.vermerkKennung)
                self.wc("Vm.Nr"," " + ref.vermerkNr)
                self.wc("Vm.Text",ref.text)
                self.wc("Vm.AnzErläuterungen", ref.getAnzErlDict())
                self.wc("Vm.Erläuterung", ref.getErlInfo())
                self.wc("Vm.BetragInfo",ref.getBetragVermerk())
                self.wc("Vm.Q-Titel",str(ref.qNetto))  # 26
                self.wc("Vm.Z-Titel",str(ref.zNetto)) # 26
                self.wc("Vm.Kategorie",ref.cat)  # 26
                self.wc("Vm.von",ref.cata)  # 26
                self.wc("Vm.nach",ref.catb)  # 26

        def loadVermerkH(self,ref):
            """
            Zeile Vermerk - Haushaltsstellen getrennt nach Q und Z
            :param ref:
            :return:
            """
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
            self.wc(self.info, "Erläuterung")
            self.loadVorspann(ref.hhObjektRef)
            self.wc("erl.Format",ref.format)  # typ
            self.wc("erl.Typ",ref.erlTyp)  # typ
            self.wc("erl.Epl",ref.hhObjektRef.getEpl())  # adr
            self.wc("erl.Kap",ref.hhObjektRef.getKap())  # adr
            if len(ref.hhObjektRef.getTgr())>0:
                self.wc("erl.Tgr",ref.hhObjektRef.getTgr())  # adr
            else:
                self.wc("erl.Tgr","")
            self.wc("erl.Adr",ref.hhObjektRef.getPk())
            self.wc("erl.Nr", " " +str(ref.erlNr))
            #self.wc("erl.ErlNrNeu", " "+ str(ele[3]))
            self.wc("erl.Text", ref.text)  # text
            self.wc("erl.AnzSpalten",str(len(ref.info)))
            self.wc("erl.ResteSpalten",ref.info)
            self.wc("erl.Betrag", ref.erlBetrag)
            self.wc("erl.AnzahlVermerke", ref.getAnzVermerke())
            self.wc("erl.Vermerke", ref.getVermerke())

        def loadEpl(self,ref):
            """
            Zeile Epl
            :param ref:
            :return:
            """
            self.wc(self.info, "epl")
            self.wc("Epl",ref.getEpl())
            self.wc("Kap","")
            self.wc("Tgr","")
            self.wc("EA","X")
            self.wc("Text",ref.text)
            self.writeLine()

        def loadKap(self,ref):
            """
            Zeile Kap
            :param ref:
            :return:
            """
            self.wc(self.info, "kap")
            self.wc("Epl",ref.getEpl())
            self.wc("Kap",ref.getKap())
            self.wc("EA",ref.getEA())
            self.wc("Text",ref.text)
            self.writeLine()

        def loadTgr(self,ref):
            """
            Zeile Tgr
            :param ref:
            :return:
            """
            self.wc(self.info, "tgr")
            self.wc("Epl",ref.getEpl())
            self.wc("Kap",ref.getKap())
            self.wc("Tgr",ref.getTgr())
            self.wc("Text",ref.text)
            self.writeLine()

        def load(self, ref):
            """
            Irgendein Haushaltsobjekt auswerfen in csv
            :param ref:
            :return:
            """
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
                self.loadVermerk(ref)
                self.writeLine()
            elif isinstance(ref, VermerkObjekt):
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

        def loadDelta(self, adr, reflist):
            """
            Ausgabe der Deltaliste
            :param adr:
            :param reflist:
            :return:
            """
            self.wc(self.info, "delta")
            self.wc("Titel", Const.getTitelCSV(adr))
            eList = []
            aList = []
            vList = []
            for tupel in reflist:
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

        @staticmethod
        def allEqual(lst):
            if not lst:
                return True
            first_second = lst[0][1]
            return all(item[1] == first_second for item in lst)


