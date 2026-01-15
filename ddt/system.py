from datetime import datetime

from docxtpl import DocxTemplate


class SYSTEM:
    def __init__(self, template: DocxTemplate):
        self.template = template

    def date(self, format: str = None) -> str:
        result = datetime.now()
        return str(result.strftime("%d/%m/%Y" if format is None else format))

    def time(self, format: str = None) -> str:
        result = datetime.now()
        return str(result.strftime("%H:%M:%S" if format is None else format))
