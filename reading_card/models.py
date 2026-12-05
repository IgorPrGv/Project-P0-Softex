"""Data types of the reading card."""

from dataclasses import dataclass
from enum import Enum


class StudyType(str, Enum):
    """Allowed values for the "tipo_estudo" field."""

    EMPIRICAL = "empirico"
    METHOD_PROPOSAL = "proposta_de_metodo"
    REVIEW = "revisao"
    THEORETICAL = "teorico"
    OTHER = "outro"


@dataclass(frozen=True)
class ReadingCard:
    """Reading card built from one abstract. Text fields are in Portuguese."""

    tipo_estudo: StudyType
    problema: str
    metodo: str
    dados: str
    resultados: str
    limitacoes: str


# JSON keys the model must return, in display order, with their labels.
FIELD_LABELS = {
    "tipo_estudo": "Tipo de estudo",
    "problema": "Problema",
    "metodo": "Método",
    "dados": "Dados",
    "resultados": "Resultados",
    "limitacoes": "Limitações",
}
