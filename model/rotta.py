from datetime import timedelta
from dataclasses import dataclass

@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: timedelta
    anno: int

    def __hash__(self):
        return hash(self.id)