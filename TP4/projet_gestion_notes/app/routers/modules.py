from fastapi import APIRouter
from sqlalchemy import select

from .. import schemas, services
from ..dependencies import ERREUR_404, ERREUR_409, PaginationDep, SessionDep
from ..models import Module

router = APIRouter(prefix="/modules", tags=["Modules"])


@router.get("", response_model=list[schemas.ModuleLecture], summary="Lister les modules")
def lister(session: SessionDep, page: PaginationDep):
    return session.scalars(select(Module).order_by(Module.id).offset(page.decalage).limit(page.limite))


@router.post(
    "", response_model=schemas.ModuleLecture, status_code=201, summary="Créer un module",
    responses={**ERREUR_409},
)
def creer(donnees: schemas.ModuleCreation, session: SessionDep):
    return services.enregistrer(session, Module(**donnees.model_dump()), "Ce code de module existe déjà")


@router.get(
    "/{module_id}", response_model=schemas.ModuleLecture, summary="Consulter un module",
    responses={**ERREUR_404},
)
def consulter(module_id: int, session: SessionDep):
    return services.obtenir(session, Module, module_id)
