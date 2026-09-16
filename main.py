# FPL Schnittstelle
#
import logging
import os
import re
import xmltodict

from fplObjects import Version, HaushaltsObjekt, Epl, Kap, Tgr, Titel, Vermerk, Erl, VermerkObjekt, VermerkTitel
from fpl2util import Const
from fpl2CSV import Fpl2CSV
from fpldemo import Demo
from fplextract import Extract

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

titelInList = []
startverzeichnis = r"C:\Users\georg\desktop\fpl"


if __name__ == ('__main__'):
    # -- 1 Zusammenstellen der Fileliste der XML's
    # -- 1.1 Ausgabedateien werden hierhin geschrieben
    work = os.path.dirname(__file__)
    print(work)
    # -- 1.2 Eingabeverzeichnis und Dateien festlegen (sollten Parameter werden)
    work = startverzeichnis
    print(work)
    # -- erste Ergänzung zu work1
    work1 = os.path.join(work, "xmlfettfrei")
    #work1 = os.path.join(work, "xmls")
    # -- zweite Ergänzung zu work2 oder ..2a
    #work2 = os.path.join(work1, "test")
    work2 = os.path.join(work1, "2026-2")
    #work2a = os.path.join(work1, "vorl25")
    work2a = os.path.join(work1, "2025-2")
    #work2 = os.path.join(work1, "2024")
    # -- dritte Ergänzung auswahl der Files
    #work3 = os.path.join(work2, "druckstueck_einzelplan_09.xml")
    #work3 = os.path.join(work2, "druckvariante_einzelplan_09.xml")
    #work3 = os.path.join(work2, "epl10_a.xml")
    work3a = os.path.join(work2a, "*.xml")
    work3 = os.path.join(work2, "*.xml")
    # -- 1.3 Fileliste zusammenstellen
    logger.info(f"Verzeichnis {work3}")
    import glob
    print(glob.glob(work3))
    filelista = glob.glob(work3a) # ggf. weiteres Verzeichnis usw.
    filelist = glob.glob(work3)
    # filelist = filelista  + filelist  # falls 2 Verzeichnisse z.B. alt und neu benutzt werden (bei Delta)
    logger.info(f"Dateiliste {filelist=}")

    # -- 2 Verarbeitung aller Files aus der filelist

    for fx in filelist:
        # -- 2.1 Eliminieren der Tags zu fett - Kann geschaltet werden, oder separat laufen
        if False:
            #Test der Datei encodings
            #raw = open(fx, "rb").read()
            #print(raw[1000:2000])
            #break
            Const.replacefett(fx) # überschreibt Datei fx.
            logger.info(f"... {fx}")
        # -- 2.2 XML in Dicts umlagern
        with open(fx, encoding="utf-8") as f:
            try:
                data = xmltodict.parse(f.read(), force_list=("kapitel",))
            except Exception as e:
                logger.error("XML konnte nicht geparst werden: %s", e)
                break
        # -- 2.3 Anhand der Headerdaten das Haushaltsjahr und die Version bestimmen
        #        notwendig für die Deltafunktionen
        headerInfo =  Const.getStuff(data,"liste","kopf-par","zbea","haushalt")
        headerJahr = ""
        headerText = ""
        if isinstance(headerInfo, dict):
            logger.info(f"Header: {headerInfo=}")
            headerText = headerInfo.get("#text")
            tmp = headerText.split()
            headerJahr = tmp[1]
            headerText = headerText.replace(" ", "")
        else:
            tmp = headerInfo.split()
            headerJahr = tmp[1]
            headerText = headerInfo.replace(" ","")
        # -- Version rausfischen
        headerVersion =  Const.getStuff(data,"liste","kopf-par","guiadru","layout")
        headerVersion1 = headerVersion.replace(" ","")
        headerVersion2 = headerJahr + headerVersion1 # identifiziert eine Version
        versionRef = Version.addVersion(headerVersion2) # ggf. Anlagen der Version
        versionRef.setHeaderText(headerText) #
        logger.info(f"Import von Header {headerVersion2=} Version {versionRef.version=} aus Text {headerText=}")

        # -- 2.4 Aufbereitung des Epl
        dateiname = fx.split("\\") # Das Verzeichnis interessiert nicht
        Const.protokoll("Datei",dateiname[-1],f"{headerInfo} Version {headerVersion1} ")
        Extract.extractEplKap(data, f)
        # --- Abstimmung alt deprecated
        logger.info(f"   ---  Ende Epl Abstimmung Ende Epl  ")
        logger.info(f"        Summe hier {Const.anyCounter[16]=} {Const.anyCounter[17]=}")

    anzahlVermerke = 0
    anzTitelOut = 0

    logger.info(f"--------------------------------")
    logger.info(f"Anzahl der importierten Versionen {len(Version.versionDict)=}")
    #  -- 3 Verarbeitung insgesamt je Version
    for version, versionRef in Version.versionDict.items():
        # -- 3.1 TitelReferenzen erstellen
        # HaushaltsObjekt.genTitel(versionRef)
        # -- 3.2 Titel <-> Titel Beziehungen aufgrund der Vermerke erstellen
        # HaushaltsObjekt.genNetto(versionRef)
        logger.info(f"Version {versionRef.version=} {versionRef.infoVersion()}")

        # -- 3.3 Protokollkrams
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
        # -- 3.4 Abstimmung der Summen aus XML vs Summen in Objekten
        logger.info(f" === Abstimmung Kap und Summen Epl ===== ")
        for ref, v in versionRef.invertedKapDict.items():  # Kapitel
            if not ref.isAbstimmungOk:
                logger.info(
                    f"Kap {version}  {ref.getAdrCSV()}  {ref.isAbstimmungOk()} XML gefunden E-A {ref.abstimmungEinnahmenOk}-{ref.abstimmungAusgabenOk} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}  EA {ref.getBetrag("EA")} AA {ref.getBetrag("AA")}")
            logger.info(f"     {ref.getAdrCSV()}  {ref.isAbstimmungOk()} XML gefunden E-A {ref.abstimmungEinnahmenOk}-{ref.abstimmungAusgabenOk} Einnahmen90 {ref.getBetrag("E90")} Ausgaben90 "
                        f"{ref.getBetrag("A90")}  EA90 {ref.getBetrag("EA90")} AA90 {ref.getBetrag("AA90")} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}")
        for ref, v in versionRef.invertedEplDict.items():  # Epl
            logger.info(
                f"Epl {version} {ref.getAdrCSV()}  {ref.isAbstimmungOk()} Einnahmen {ref.getBetrag("E")} Ausgaben {ref.getBetrag("A")}  EA {ref.getBetrag("EA")} AA {ref.getBetrag("AA")}")

    # -- 4 Delta erstellen und Delta als CSV ausgeben
    Version.genDelta()
    deltaCSV = Fpl2CSV()
    Version.writeDelta(deltaCSV)
    deltaCSV.writeIt(filename="Delta")

    # -- 5 Ausgeben der CSV
    # CSV erstellen, Name aus letztem XML Vorspann siehe oben.
    for version, versionRef in Version.versionDict.items():
        filename = versionRef.getHeaderVersionText()
        theCSV = Fpl2CSV()
        for k,v in versionRef.invertedHaushaltsObjektDict.items():
            theCSV.load(v)
        if filename is None:
            filename = "test" + version
        theCSV.writeIt(filename=filename)

    # -- 6 Protokolleinträge für die Summen erstellen und als CSV rausgeben
    Const.protokoll("Gesamt","Einnahmen",Const.anyCounter[0])
    Const.protokoll("      ","Ausgaben ",Const.anyCounter[1])
    Const.protokoll("      ","Einnahmen Kap > 88",Const.anyCounter[14])
    Const.protokoll("      ","Ausgaben Kap > 88",Const.anyCounter[15])
    Const.protokoll("Titel" ,anzTitelOut,"")
    Const.protokoll("Erläuterungen",f"{Const.anyCounter[22]}","")
    Const.protokoll("Vermerke", f"{Const.anyCounter[21]}","")
    #Const.protokoll("Erläuterung im Vermerk ohne Referenz", {Const.anyCounter[9]})
    #Const.protokoll("Erläuterung im Vermerk ohne Referenz", {Const.anyCounter[9]})
    Fpl2CSV.writeProt(Const.protoFields,Const.protoTab, filename=filename)
    # -- 7 Protokoll im log
    logger.info(f"Ende gelesen und geschrieben {anzTitelOut} ")
    logger.info(f"Summe Ansatz Einnahmen    {Const.anyCounter[0]}   Ausgaben   {Const.anyCounter[1]} ")
    logger.info(f"Summe Ansatz Einnahmen90  {Const.anyCounter[14]}  Ausgaben90 {Const.anyCounter[15]} ")
    logger.info(f"Vermerke: verbindlich {Const.anyCounter[2]} Erläuterung {Const.anyCounter[3]} beides {Const.anyCounter[4]} Vermerke gesamt {Const.anyCounter[20]} Erstelte VermerkObjekte {Const.anyCounter[21]} ")
    logger.info(f"Vermerk-Erläuterung Referenz auf Erläuterung nicht gefunden {Const.anyCounter[5]} gefunden {Const.anyCounter[6]}  Erläuterungen gesamt   {Const.anyCounter[22]}")
    logger.info(f"Erläuterung: ohne Text Format1 {Const.anyCounter[7]} Format2  {Const.anyCounter[8]}")
    logger.info(f"Doppelte Eintragungen für HVObjekte aufgrund der Vermerkanalyse {Const.anyCounter[9]}")
