'''
h Hh ist das Haushaltsobjekt
'''
import logging
#from curses.ascii import isdigit

import os
import re
from http.cookiejar import uppercase_escaped_char

import fplConst
from fplConst import loadKap, neon, loadNonTitel, loadTgr

logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class Hobjekt():
    hDict = {}
    def __init__(self, adr, tgr=None):
        self.typ = ""
        self.adr =  adr.ljust(7, "0")
        self.tgr = tgr
        self.ea = ""
        self.setEA()
        Hobjekt.hDict.update({self.adr:self})
    def getpk(self):
        return self.adr
    def getEpl(self):
        return self.adr[0:2]
    def getKap(self):
        return self.adr[2:4]
    def getTgr(self):
        return self.adr[5:2]
    def setEA(self,tgr):
        if self.typ == "E" or self.typ == "K":
            self.ea = "X"
        elif self.typ == "Tgr":
            self.ea = self.tgr[2].uppercase()
        else:
            if self.adr[4] >= "4" and self.adr[4] <= "9" :
                self.ea = "A"
            elif self.adr[4] >= "0" and self.adr[4] <= "3" :
                self.ea = "E"
            else:
                self.ea = "Y"

class Titel(Hobjekt):
    tDict = {}
    def __init__(self, adr, tgr=None):
        super().__init__(adr, tgr=None)
        Titel.tDict.update({self.adr:self})
        self.funktion
        self.zweck = ""
        self.status = ""
        self.betragAusgabe= ""
        self.betragEinnahme = ""
        self.betragRest =  ""
        self.bereichsKennzeichen = ""
        self.flexKennzeichen = ""
        self.erl = {}


    def setFunktion(self,funktion):
        self.funktion = funktion

