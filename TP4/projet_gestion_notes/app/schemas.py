"""Schémas Pydantic : ce que l'API accepte et ce qu'elle promet de retourner."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Valeur = Annotated[float, Field(ge=0, le=20, description="Note sur 20", examples=[14.5])]
Nom = Annotated[str, Field(min_length=2, max_length=120)]


class Entree(BaseModel):
    # Un champ inconnu (faute de frappe) est refusé au lieu d'être ignoré.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Sortie(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Erreur(BaseModel):
    detail: str


class EtudiantCreation(Entree):
    matricule: str = Field(pattern=r"^E\d{4}$", examples=["E0003"])
    nom: Nom = Field(examples=["Étudiant Test"])


class EtudiantLecture(Sortie):
    id: int
    matricule: str
    nom: str


class ModuleCreation(Entree):
    code: str = Field(pattern=r"^[A-Z]{2,4}\d{2}$", examples=["WEB01"])
    intitule: Nom = Field(examples=["Frameworks Python"])
    coefficient: int = Field(ge=1, le=10, examples=[3])


class ModuleLecture(Sortie):
    id: int
    code: str
    intitule: str
    coefficient: int


class NoteCreation(Entree):
    etudiant_id: int = Field(gt=0, examples=[1])
    module_id: int = Field(gt=0, examples=[1])
    valeur: Valeur


class NoteModification(Entree):
    valeur: Valeur


class NoteLecture(Sortie):
    id: int
    etudiant_id: int
    module_id: int
    valeur: float


class LigneReleve(BaseModel):
    module: str
    coefficient: int
    valeur: float


class Releve(BaseModel):
    etudiant: EtudiantLecture
    notes: list[LigneReleve]
    moyenne: float | None = Field(description="Moyenne pondérée, null si aucune note")
