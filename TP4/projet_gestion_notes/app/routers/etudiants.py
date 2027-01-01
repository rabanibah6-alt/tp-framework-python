from fastapi import APIRouter
from sqlalchemy import select

from .. import schemas, services
from ..dependencies import ERREUR_404, ERREUR_409, PaginationDep, SessionDep
from ..models import Etudiant, Module, Note

router = APIRouter(prefix="/etudiants", tags=["Étudiants"])


@router.get("", response_model=list[schemas.EtudiantLecture], summary="Lister les étudiants")
def lister(session: SessionDep, page: PaginationDep):
    return session.scalars(select(Etudiant).order_by(Etudiant.id).offset(page.decalage).limit(page.limite))


@router.post(
    "", response_model=schemas.EtudiantLecture, status_code=201, summary="Créer un étudiant",
    responses={**ERREUR_409},
)
def creer(donnees: schemas.EtudiantCreation, session: SessionDep):
    return services.enregistrer(session, Etudiant(**donnees.model_dump()), "Ce matricule existe déjà")


@router.get(
    "/{etudiant_id}", response_model=schemas.EtudiantLecture, summary="Consulter un étudiant",
    responses={**ERREUR_404},
)
def consulter(etudiant_id: int, session: SessionDep):
    return services.obtenir(session, Etudiant, etudiant_id)


@router.get(
    "/{etudiant_id}/notes", response_model=schemas.Releve, summary="Relevé de notes et moyenne",
    responses={**ERREUR_404},
)
def releve(etudiant_id: int, session: SessionDep):
    etudiant = services.obtenir(session, Etudiant, etudiant_id)
    lignes = session.execute(
        select(Module.code, Module.coefficient, Note.valeur)
        .join(Note, Note.module_id == Module.id)
        .where(Note.etudiant_id == etudiant_id)
        .order_by(Module.code)
    ).all()
    return schemas.Releve(
        etudiant=schemas.EtudiantLecture.model_validate(etudiant),
        notes=[schemas.LigneReleve(module=c, coefficient=k, valeur=v) for c, k, v in lignes],
        moyenne=services.moyenne_ponderee([(v, k) for _, k, v in lignes]),
    )
