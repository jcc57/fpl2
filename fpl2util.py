import logging


logging.basicConfig(level=logging.INFO, format='%(name)s %(levelname)s %(message)s')
# logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s:%(message)s')
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class Const:
    protoTab = []  # für das Protokoll
    protoFields = ["Wo", "Was", "Hinweis"]

    @staticmethod
    def protokoll(f1, f2, f3,f4=None,f5=None):
        logger.info(f"Protokoll {f1, f2, f3}")
        # logger.info(f"{xx}")
        Const.protoTab.append([f1, f2, f3])

    @staticmethod
    def getTitelCSV(titel):
        return str(f"\'{titel}")