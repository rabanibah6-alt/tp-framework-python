import logging
import time

logger = logging.getLogger("bibliotheque")


class JournalRequetesMiddleware:
    """Mesure la durée de chaque requête et l'écrit dans le journal."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        debut = time.perf_counter()
        response = self.get_response(request)
        duree = (time.perf_counter() - debut) * 1000
        response["X-Duree-Ms"] = f"{duree:.1f}"
        logger.info("%s %s -> %s (%.1f ms)", request.method, request.path, response.status_code, duree)
        return response
