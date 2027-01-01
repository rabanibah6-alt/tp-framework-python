from fastapi import APIRouter
from sqlalchemy import select

from .. import schemas, services
from ..dependencies import ERREUR_404, ERREUR_409, PaginationDep, SessionDep
from ..models import Etudiant, Module, Note

router = APIRouter(prefix="/notes", tags=["Notes"])


@router.get("", response_model=list[schemas.NoteLecture], summary="Lister les notes")
def lister(session: SessionDep, page: PaginationDep, module_id: int | None = None):
    requete = select(Note).order_by(Note.id)
    if module_id is not None:
        requete = requete.where(Note.module_id == module_id)
    return session.scalars(requete.offset(page.decalage).limit(page.limite))


@router.post(
    "", response_model=schemas.NoteLecture, status_code=201, summary="Enregistrer une note",
    responses={**ERREUR_404, **ERREUR_409},
)
def creer(donnees: schemas.NoteCreation, session: SessionDep):
    services.obtenir(session, Etudiant, donnees.etudiant_id)
    services.obtenir(session, Module, donnees.module_id)
    return services.enregistrer(
        session, Note(**donnees.model_dump()), "Cet étudiant a déjà une note dans ce module"
    )


@router.patch(
    "/{note_id}", response_model=schemas.NoteLecture, summary="Corriger une note",
    responses={**ERREUR_404},
)
def modifier(note_id: int, donnees: schemas.NoteModification, session: SessionDep):
    note = services.obtenir(session, Note, note_id)
    note.valeur = donnees.valeur
    return services.enregistrer(session, note, "Modification impossible")


@router.delete(
    "/{note_id}", status_code=204, summary="Supprimer une note",
    responses={**ERREUR_404},
)
def supprimer(note_id: int, session: SessionDep):
    session.delete(services.obtenir(session, Note, note_id))
    session.commit()
