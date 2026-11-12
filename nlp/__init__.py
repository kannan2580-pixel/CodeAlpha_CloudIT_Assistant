"""
NLP Package for AI Cloud & IT Support Assistant.

Exposes the ChatbotEngine class for intent matching and response retrieval.
"""

from .chatbot_engine import ChatbotEngine
from .semantic_engine import SemanticSearchEngine, TechnicalNormalizer

__all__ = ["ChatbotEngine", "SemanticSearchEngine", "TechnicalNormalizer"]
