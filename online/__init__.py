"""
Online Documentation Retrieval Package for AI Cloud & IT Support Assistant.

Exports:
- OnlineRetriever, OnlineDocResult
- OfficialDocRouter, SecurityValidator, ALLOWED_DOMAINS, OFFICIAL_SOURCES
- HTMLExtractor, DocumentTextExtractor
- OnlineDocCache
- HybridSynthesizer
"""

from .cache_manager import OnlineDocCache
from .doc_sources import ALLOWED_DOMAINS, OFFICIAL_SOURCES, OfficialDocRouter, SecurityValidator
from .html_extractor import DocumentTextExtractor, HTMLExtractor
from .hybrid_synthesizer import HybridSynthesizer
from .online_retriever import OnlineDocResult, OnlineRetriever

__all__ = [
    "ALLOWED_DOMAINS",
    "DocumentTextExtractor",
    "HTMLExtractor",
    "HybridSynthesizer",
    "OFFICIAL_SOURCES",
    "OfficialDocRouter",
    "OnlineDocCache",
    "OnlineDocResult",
    "OnlineRetriever",
    "SecurityValidator",
]

