"""Blueprint de l'API REST, documentée par Flask-RESTX sur /api/docs."""
from flask import Blueprint, request
from flask_restx import Api, Resource, fields, reqparse

from ..services import salles as service

bp = Blueprint("api", __name__)
api = Api(bp, version="1.0", title="API des salles de cours", doc="/docs",
          description="Consultation et gestion des salles")
ns = api.namespace("salles", description="Opérations sur les salles")

salle_entree = ns.model("SalleEntree", {
    "code": fields.String(required=True, example="D110", description="Lettre + trois chiffres"),
    "batiment": fields.String(required=True, example="D"),
    "capacite": fields.Integer(required=True, min=1, max=1000, example=50),
    "type": fields.String(required=True, enum=list(service.TYPES), example="cours"),
    "projecteur": fields.Boolean(default=False),
})
salle_sortie = ns.inherit("Salle", salle_entree, {"id": fields.Integer(readonly=True)})

filtres = reqparse.RequestParser()
filtres.add_argument("capacite_min", type=int, location="args", help="Capacité minimale (entier)")
filtres.add_argument("type", choices=service.TYPES, location="args", help="Type de salle")


@ns.errorhandler(service.DonneesInvalides)
def donnees_invalides(erreur):
    return {"message": "Données invalides", "erreurs": erreur.erreurs}, 400


@ns.errorhandler(service.CodeExistant)
def code_existant(_erreur):
    return {"message": "Ce code de salle existe déjà."}, 409


@ns.errorhandler(service.SalleIntrouvable)
def salle_introuvable(_erreur):
    return {"message": "Salle introuvable."}, 404


@ns.route("")
class SalleListe(Resource):
    @ns.expect(filtres)
    @ns.marshal_list_with(salle_sortie)
    def get(self):
        """Lister les salles"""
        args = filtres.parse_args()
        return service.lister(args["capacite_min"], args["type"])

    @ns.expect(salle_entree)
    @ns.marshal_with(salle_sortie, code=201)
    @ns.response(400, "Données invalides")
    @ns.response(409, "Code déjà utilisé")
    def post(self):
        """Créer une salle"""
        salle = service.creer(request.get_json())
        return salle, 201, {"Location": api.url_for(SalleDetail, salle_id=salle["id"])}


@ns.route("/<int:salle_id>")
@ns.response(404, "Salle introuvable")
class SalleDetail(Resource):
    @ns.marshal_with(salle_sortie)
    def get(self, salle_id):
        """Consulter une salle"""
        return service.obtenir(salle_id)

    @ns.expect(salle_entree)
    @ns.marshal_with(salle_sortie)
    def put(self, salle_id):
        """Remplacer une salle"""
        return service.remplacer(salle_id, request.get_json())

    @ns.response(204, "Salle supprimée")
    def delete(self, salle_id):
        """Supprimer une salle"""
        service.supprimer(salle_id)
        return "", 204
