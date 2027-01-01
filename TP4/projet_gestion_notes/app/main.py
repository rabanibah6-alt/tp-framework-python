from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .database import Base, engine
from .routers import etudiants, modules, notes
from .services import Conflit, Introuvable


@asynccontextmanager
async def cycle_de_vie(_app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="API des résultats académiques",
    description="Gestion des étudiants, des modules et des notes. Données fictives.",
    version="1.0.0",
    lifespan=cycle_de_vie,
)
for module in (etudiants, modules, notes):
    app.include_router(module.router)


@app.exception_handler(Introuvable)
async def erreur_introuvable(_requete: Request, erreur: Introuvable):
    return JSONResponse(status_code=404, content={"detail": str(erreur)})


@app.exception_handler(Conflit)
async def erreur_conflit(_requete: Request, erreur: Conflit):
    return JSONResponse(status_code=409, content={"detail": str(erreur)})
