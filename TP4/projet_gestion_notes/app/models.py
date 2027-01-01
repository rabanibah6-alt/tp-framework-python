"""Tables de la base de données (SQLAlchemy)."""
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Etudiant(Base):
    __tablename__ = "etudiant"
    id: Mapped[int] = mapped_column(primary_key=True)
    matricule: Mapped[str] = mapped_column(unique=True)
    nom: Mapped[str]


class Module(Base):
    __tablename__ = "module"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    intitule: Mapped[str]
    coefficient: Mapped[int]


class Note(Base):
    __tablename__ = "note"
    __table_args__ = (
        UniqueConstraint("etudiant_id", "module_id"),
        CheckConstraint("valeur >= 0 AND valeur <= 20"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    etudiant_id: Mapped[int] = mapped_column(ForeignKey("etudiant.id"))
    module_id: Mapped[int] = mapped_column(ForeignKey("module.id"))
    valeur: Mapped[float]
    module: Mapped[Module] = relationship()
