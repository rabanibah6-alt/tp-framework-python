from pathlib import Path

from flask import Flask, redirect, url_for

from . import db


def create_app(config=None):
    """Fabrique d'application : chaque test peut créer la sienne avec sa propre base."""
    app = Flask(__name__)
    app.config.update(DATABASE=str(Path(app.root_path).parent / "salles.db"), DONNEES_DEMO=True)
    app.config.update(
        RESTX_ERROR_404_HELP=False,  # garde notre message d'erreur tel quel
        RESTX_JSON={"ensure_ascii": False},  # accents lisibles dans le JSON
        SWAGGER_UI_DOC_EXPANSION="list",
    )
    app.config.update(config or {})

    db.init_app(app)

    from .api import bp as api_bp
    from .salles import bp as salles_bp

    app.register_blueprint(salles_bp, url_prefix="/salles")
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.get("/")
    def accueil():
        return redirect(url_for("salles.liste"))

    return app
