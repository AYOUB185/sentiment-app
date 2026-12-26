"""API REST du classifier de sentiment (TP3).

Lancer : uvicorn api.main:app --reload
Doc    : http://localhost:8000/docs
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.model import load_model
from api.rag import RagError, RagNotReadyError, RagService
from api.schemas import (
    HealthResponse,
    PredictRequest,
    PredictResponse,
    RagAnswerResponse,
    RagHealthResponse,
    RagIndexResponse,
    RagQuestion,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("sentiment_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Charge le modèle une seule fois, avant la première requête."""
    logger.info("Démarrage de l'API...")
    app.state.classifier = load_model()
    rag_service = RagService()
    app.state.rag_service = rag_service
    logger.info("Modèle chargé avec succès : %s", app.state.classifier.model_name)
    try:
        yield
    finally:
        rag_service.close()
        logger.info("Arrêt de l'API")


app = FastAPI(
    title="Sentiment Analysis API",
    description="Classifie le sentiment d'un avis en français (modèle du TP2).",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS : indispensable pour un frontend web (TP5). En production, lister les domaines autorisés.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _classifier():
    clf = getattr(app.state, "classifier", None)
    if clf is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")
    return clf


@app.get("/", summary="Accueil")
async def root():
    return {"message": "Sentiment Analysis API", "docs": "/docs", "health": "/health"}


@app.get("/health", response_model=HealthResponse, summary="Santé de l'API")
async def health_check():
    """Répond 200 si le modèle est chargé, 503 sinon. Appelé par les outils de déploiement (TP4)."""
    return {"status": "OK", "model": _classifier().model_name}


@app.post("/predict", response_model=PredictResponse, summary="Classifier un texte")
async def predict(request: PredictRequest):
    """Renvoie le sentiment (POSITIVE, NEGATIVE ou INDETERMINE) et la confiance.

    - 422 : texte vide ou trop long (Pydantic)
    - 503 : modèle non chargé
    - 500 : erreur inattendue (journalisée côté serveur, jamais renvoyée au client)
    """
    clf = _classifier()
    try:
        result = clf.predict(request.text)
    except Exception:
        logger.exception("Erreur lors de la prédiction")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur") from None
    logger.info("predict: %r -> %s (%.2f)", request.text[:50], result["label"], result["score"])
    return result


@app.get("/rag/health", response_model=RagHealthResponse, summary="Santé du service RAG")
def rag_health():
    try:
        app.state.rag_service.health()
    except RagError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return {"status": "OK", "ollama": "available"}


@app.post("/rag/index", response_model=RagIndexResponse, summary="Indexer les documents locaux")
def rag_index():
    try:
        return app.state.rag_service.index_documents()
    except RagNotReadyError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except RagError as error:
        logger.exception("Erreur lors de l'indexation RAG")
        raise HTTPException(status_code=503, detail=str(error)) from error


@app.post("/rag/ask", response_model=RagAnswerResponse, summary="Poser une question au corpus local")
def rag_ask(request: RagQuestion):
    try:
        return app.state.rag_service.ask(request.question, request.top_k)
    except RagNotReadyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except RagError as error:
        logger.exception("Erreur lors de la génération RAG")
        raise HTTPException(status_code=503, detail=str(error)) from error


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, log_level="info")
