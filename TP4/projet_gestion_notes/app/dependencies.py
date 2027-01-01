from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from .database import get_session
from .schemas import Erreur

SessionDep = Annotated[Session, Depends(get_session)]


@dataclass
class Pagination:
    decalage: Annotated[int, Query(ge=0, description="Nombre d'éléments à sauter")] = 0
    limite: Annotated[int, Query(ge=1, le=100, description="Taille de la page")] = 20


# Erreurs métier à faire apparaître dans la documentation OpenAPI.
ERREUR_404 = {404: {"model": Erreur, "description": "Identifiant introuvable"}}
ERREUR_409 = {409: {"model": Erreur, "description": "Conflit avec une donnée existante"}}

PaginationDep = Annotated[Pagination, Depends()]
