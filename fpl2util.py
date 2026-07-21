"""
File enthält Protokoll
"""

import logging

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

import unicodedata
import chardet


class Const:
    """
    Protokolldaten
    """
    protoTab = []  # für das Protokoll die Ausgabedaten
    protoFields = ["Wo", "Was", "Hinweis"]  # und die Überschriften
    anyCounter = [0] * 40  # irgendwelche Zähle
    isOk = True

    @staticmethod
    def protokoll(f1, f2, f3):
        """
        Protokolldaten, einfache Tabelle mit 3 Spalten
        :param f1:  erste Spalte
        :param f2:  zweite Spalte
        :param f3:  dritte Spalte
        :return:
        """
        logger.info(f"Protokoll {f1, f2, f3}")
        Const.protoTab.append([f1, f2, f3])

    @staticmethod
    def protolollfehler(f1, f2, f3):
        Const.isOk = False
        Const.protokoll(f1, f2, f3)


    @staticmethod
    def getTitelCSV(titel):
        """
        Setzt dem Titel ein Hochkomma voraus, um in den csv/excel die führenden Nullen zu erhalten
        :param titel:
        :return: ergänzter Titel
        """
        return str(f"\'{titel}")

    @staticmethod
    def cleanText(parText):
        """
        Ersetzt Zeichen, die nicht übertragbar (beim Ziel csv) waren.
        :param parText:
        :return: parText bereinigt
        """
        s3 = parText.replace("\n", " ") # Entfernt Zeilenumbrüche, macht den Text einzeilig.
        s4 = s3.replace("\ufeff", " ") # Entfernt das Byte Order Mark (BOM), das oft bei UTF‑8/UTF‑16 vorkommt
        s5 = s4.replace("\xa0", " ").replace("\u2010", "").replace("\u2212", " ").replace("\u2013","")
        # Entfernt non‑breaking spaces, Hyphen (weicher Trennstrich), minus Zeichen, Halbgeviertstrich
        s6 = unicodedata.normalize("NFC", s5)
        s7 = s6.replace("\u2192", " ") # entfernt den Pfeil
        result = " ".join(s7.split())
        return result

    @staticmethod
    def replacefett(path: str) -> None:
        """
        Liest die Datei binär ein, erkennt Encoding automatisch,
        ersetzt <fett>, </fett>, <br/> durch Leerzeichen
        und schreibt die Datei zurück als utf-8.
        Achtung: Hier nur einfachste Lösung, überschreibt die Originaldatei direkt.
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
                logger.info(f"Gefunden    --> {line.strip()}")
            new_lines.append(line)
        # Datei als UTF-8 speichern
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)


    @staticmethod
    def getStuff(parDict, *keys):
        """
        Extraktion aus den Dicts Zug um Zug je Keyword  
        :param parDict: das Dict aus xmltodict
        :param keys:  die tags aus xml
        :return:
        """
        cur = parDict
        for k in keys:
            if cur is None or not isinstance(cur, dict):
                return None
            cur = cur.get(k)
        return cur

    """ def getStuff(parDict, a=None, b=None, c=None, d=None, e=None):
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
    """

    def getAsList(par):
        """
        Normalisiert ein dict oder str in list form
        (xmltodict gibt mal Liste, mal Dict oder str zurück. Wird hier normalisiert.)
        Parameter
        :param par: Liste, Str oder Dict
        :return: Liste oder None
        """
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

