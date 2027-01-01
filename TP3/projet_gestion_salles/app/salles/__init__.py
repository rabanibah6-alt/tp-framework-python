"""Blueprint de l'interface web."""
from flask import Blueprint, abort, render_template, request

from ..services import salles as service

bp = Blueprint("salles", __name__)


@bp.get("/")
def liste():
    capacite = request.args.get("capacite_min", type=int)
    type_salle = request.args.get("type", "")
    return render_template(
        "salles/liste.html",
        salles=service.lister(capacite, type_salle),
        types=service.TYPES,
        capacite_min=capacite,
        type_choisi=type_salle,
    )


@bp.get("/<int:salle_id>")
def detail(salle_id):
    try:
        return render_template("salles/detail.html", salle=service.obtenir(salle_id))
    except service.SalleIntrouvable:
        abort(404)
