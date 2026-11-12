"""
Retrieval-Augmented Generation (RAG) Package for AI Cloud & IT Support Assistant.

Modules:
- document_loader: Text cleaning, section-based chunking, and metadata extraction.
- embeddings: Pluggable embedding models (LightweightSemanticEmbedding & SentenceTransformers).
- vector_store: Vector store implementations (LightweightVectorStore & FAISSVectorStore).
- llm_providers: Modular LLM provider interfaces (Ollama, Cloud APIs, Grounded Synthesis).
- rag_pipeline: End-to-end RAG orchestrator with grounding and source citations.
"""

from .document_loader import DocumentChunk, DocumentLoader
from .embeddings import BaseEmbeddingModel, LightweightSemanticEmbedding
from .vector_store import BaseVectorStore, LightweightVectorStore
from .llm_providers import BaseLLMProvider, GroundedRetrievalProvider, OllamaProvider, CloudAPIProvider
from .rag_pipeline import RAGPipeline

__all__ = [
    "DocumentChunk",
    "DocumentLoader",
    "BaseEmbeddingModel",
    "LightweightSemanticEmbedding",
    "BaseVectorStore",
    "LightweightVectorStore",
    "BaseLLMProvider",
    "GroundedRetrievalProvider",
    "OllamaProvider",
    "CloudAPIProvider",
    "RAGPipeline",
]

