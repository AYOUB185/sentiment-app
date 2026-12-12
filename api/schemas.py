"""Contrats d'entrée et de sortie de l'API (Pydantic v2)."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Label = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class PredictRequest(BaseModel):
    """Requête de prédiction."""
    text: str = Field(..., min_length=1, max_length=2000, description="Texte à classifier",
                      examples=["Livraison rapide, produit conforme, très satisfait"])

    @field_validator("text")
    @classmethod
    def valider_texte_non_vide(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Le texte ne peut pas être vide ou composé uniquement d'espaces.")
        return v


class PredictResponse(BaseModel):
    """Réponse de prédiction."""
    label: Label = Field(..., description="POSITIVE, NEGATIVE ou INDETERMINE")
    score: float = Field(..., ge=0, le=1, description="Confiance de la classe prédite")
    text: str = Field(..., description="Aperçu du texte analysé (100 caractères)")


class HealthResponse(BaseModel):
    """Réponse de l'endpoint de santé."""
    status: str = Field(..., description="OK si le modèle est chargé")
    model: str = Field(..., description="Nom du modèle servi")


class ErrorResponse(BaseModel):
    """Format standard des erreurs FastAPI."""
    detail: str


class RagIndexResponse(BaseModel):
    indexed_documents: int
    indexed_chunks: int


class RagQuestion(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=8)

    @field_validator("question")
    @classmethod
    def valider_question_non_vide(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("La question ne peut pas être vide ou composée uniquement d'espaces.")
        return v


class RagCitation(BaseModel):
    source: str
    chunk_id: str


class RagAnswerResponse(BaseModel):
    answer: str
    citations: list[RagCitation]
    citations_verified: bool


class RagHealthResponse(BaseModel):
    status: str
    ollama: str
