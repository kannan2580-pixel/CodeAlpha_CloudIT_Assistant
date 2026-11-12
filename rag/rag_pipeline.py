"""
Retrieval-Augmented Generation (RAG) Pipeline Orchestrator.

Implements the end-to-end RAG lifecycle:
1. Question Analysis & Preprocessing.
2. Vector Index Search & Relevant Chunk Retrieval.
3. Relevance Ranking, Domain Filtering & Deduplication.
4. Context-Aware Prompt Construction (incorporating session memory and live online docs).
5. Grounded LLM Provider Dispatch (OpenAI, Gemini, Anthropic, Groq, Ollama, or Grounded Synthesizer).
6. Clean Technical Answer Generation with Verified Source Citations.
"""

import logging
import os
import time
from typing import Any, Dict, List, Optional, Tuple

from .document_loader import DocumentChunk, DocumentLoader
from .embeddings import BaseEmbeddingModel, LightweightSemanticEmbedding
from .llm_providers import (
    BaseLLMProvider,
    GroundedRetrievalProvider,
    LLMResponse,
    get_llm_provider,
)
from .vector_store import BaseVectorStore, LightweightVectorStore

logger = logging.getLogger(__name__)


class RAGPipeline:
    """End-to-end RAG pipeline for the AI Cloud & IT Support Assistant."""

    def __init__(
        self,
        project_root: Optional[str] = None,
        embedding_model: Optional[BaseEmbeddingModel] = None,
        vector_store: Optional[BaseVectorStore] = None,
        llm_provider: Optional[BaseLLMProvider] = None,
        top_k: int = 4,
        score_threshold: float = 0.15,
    ) -> None:
        if project_root is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.project_root = os.path.dirname(current_dir)
        else:
            self.project_root = project_root

        # Document loading & chunking
        self.loader = DocumentLoader(self.project_root)
        self.chunks: List[DocumentChunk] = []

        # Embedding model & Vector store
        self.embedding_model = embedding_model or LightweightSemanticEmbedding()
        self.vector_store = vector_store or LightweightVectorStore()

        # Configured LLM provider (resolved via factory or explicit instance)
        self.llm_provider = llm_provider or get_llm_provider()

        # Retrieval hyperparameters
        self.top_k = top_k
        self.score_threshold = score_threshold
        self.is_initialized = False

        # Build index on instantiation
        self.initialize()

    def set_llm_provider(self, provider: BaseLLMProvider) -> None:
        """Dynamically set or switch the active LLM provider."""
        self.llm_provider = provider

    def initialize(self) -> None:
        """Load knowledge documents, compute embeddings, and build the vector index."""
        start_time = time.perf_counter()
        logger.info("Initializing RAG Pipeline: loading and chunking documents...")

        self.chunks = self.loader.load_and_chunk_all()
        if not self.chunks:
            logger.warning("No document chunks were loaded for RAG Pipeline.")
            return

        # Fit embedding model on chunk collection texts
        chunk_texts = [c.clean_text for c in self.chunks]
        self.embedding_model.fit(chunk_texts)

        # Generate normalized vector embeddings
        embeddings = self.embedding_model.embed_documents(chunk_texts)

        # Index vectors in the vector store
        self.vector_store.add_documents(self.chunks, embeddings)
        self.is_initialized = True

        elapsed = time.perf_counter() - start_time
        logger.info(
            f"RAG Pipeline successfully initialized {len(self.chunks)} chunks "
            f"in {elapsed:.2f}s ({self.vector_store.get_total_documents()} vectors)."
        )

    def analyze_question(self, user_query: str) -> Dict[str, Any]:
        """
        Analyze user question for technical keywords, domain signals, and inquiry phrasing.
        """
        cleaned = self.loader.clean_text(user_query.lower())
        tokens = set(cleaned.split())

        # Domain signals
        domain_hint = None
        if any(w in tokens for w in ["aws", "ec2", "s3", "iam", "vpc", "route53", "dynamodb", "lambda", "cloudwatch", "cloudtrail", "ebs", "ami", "nacl", "cidr"]):
            domain_hint = "aws"
        elif any(w in tokens for w in ["linux", "chmod", "chown", "bash", "systemd", "cron", "crontab", "grep", "find", "ssh", "systemctl", "journalctl", "distro", "ubuntu", "rhel", "debian", "alpine"]):
            domain_hint = "linux"
        elif any(w in tokens for w in ["networking", "network", "osi", "tcp", "udp", "ip", "ipv4", "ipv6", "subnet", "subnetting", "vlan", "nat", "pat", "dns", "dhcp", "firewall", "router", "switch"]):
            domain_hint = "networking"
        elif any(w in tokens for w in ["devops", "docker", "container", "containers", "containerization", "dockerfile", "dockerfiles", "kubernetes", "k8s", "pod", "jenkins", "pipeline", "ci", "cd", "terraform", "ansible", "git", "github", "canary"]):
            domain_hint = "devops"
        elif any(w in tokens for w in ["troubleshoot", "troubleshooting", "error", "failed", "crash", "502", "503", "timed out", "refused", "oom", "leak"]):
            domain_hint = "troubleshooting"

        return {
            "cleaned_query": cleaned,
            "domain_hint": domain_hint,
            "tokens": tokens,
        }

    def retrieve(
        self,
        user_query: str,
        domain_hint: Optional[str] = None,
        top_k: Optional[int] = None,
    ) -> List[Tuple[DocumentChunk, float]]:
        """
        Retrieve and rank the most semantically relevant document chunks.
        """
        if not self.is_initialized or self.vector_store.get_total_documents() == 0:
            return []

        k = top_k or self.top_k
        query_vector = self.embedding_model.embed_query(user_query)

        # Retrieve candidates from vector store with pre-filter to allow domain boosting
        pre_filter_threshold = max(0.04, self.score_threshold * 0.4)
        candidates = self.vector_store.similarity_search(
            query_vector,
            top_k=k * 4,  # Fetch wider pool for domain/keyword reranking
            score_threshold=pre_filter_threshold,
        )

        if not candidates:
            return []

        # Rerank and boost chunks matching domain hint and technical keywords
        query_lower = user_query.lower()
        reranked: List[Tuple[DocumentChunk, float]] = []

        for chunk, score in candidates:
            boosted_score = score

            # Domain alignment boost
            if domain_hint and chunk.domain == domain_hint:
                boosted_score += 0.08

            # Exact topic title in query boost
            if chunk.topic_name.lower() in query_lower or chunk.topic_tag.replace("_", " ") in query_lower:
                boosted_score += 0.12

            # Section boost: Overview & Practical examples preferred for direct questions
            if "overview" in chunk.section.lower() or "example" in chunk.section.lower():
                boosted_score += 0.03

            if boosted_score >= self.score_threshold:
                reranked.append((chunk, round(boosted_score, 4)))

        # Sort by boosted score descending
        reranked.sort(key=lambda x: x[1], reverse=True)

        # Deduplicate multiple chunks from the exact same section if identical
        seen_sections = set()
        final_results: List[Tuple[DocumentChunk, float]] = []

        for chunk, score in reranked:
            key = (chunk.topic_tag, chunk.section)
            if key not in seen_sections:
                seen_sections.add(key)
                final_results.append((chunk, score))
            if len(final_results) >= k:
                break

        return final_results

    def construct_context_prompt(
        self,
        user_query: str,
        retrieved_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
        online_sources: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """
        Construct a strict, context-grounded prompt incorporating:
        1. System Role & Grounding Instructions.
        2. Technical Context Blocks from local chunks.
        3. Official Online Documentation References (if available).
        4. Prior Conversation Context (if follow-up question).
        5. User Question.
        """
        context_blocks = []
        for idx, chunk in enumerate(retrieved_chunks):
            block = (
                f"[DOCUMENT CHUNK {idx+1}]\n"
                f"Source: {chunk.source_file}\n"
                f"Topic: {chunk.topic_name} (Tag: {chunk.topic_tag}, Domain: {chunk.domain})\n"
                f"Section: {chunk.section}\n"
                f"Content:\n{chunk.content}\n"
            )
            context_blocks.append(block)

        formatted_context = "\n".join(context_blocks)

        # Append official online documentation snippet if present
        if online_snippet:
            source_labels = ""
            if online_sources:
                source_labels = " (" + ", ".join(s.get("title", "Official Doc") for s in online_sources if s.get("title")) + ")"
            formatted_context += (
                f"\n\n[OFFICIAL ONLINE DOCUMENTATION{source_labels}]\n"
                f"{online_snippet}\n"
            )

        # Include prior conversation context if available
        prior_context = ""
        if session and session.get("last_topic"):
            prior_context = (
                f"PREVIOUS SESSION CONTEXT:\n"
                f"- Last Discussed Topic: {session.get('last_topic')}\n"
                f"- Last User Question: {session.get('last_user_query', 'N/A')}\n\n"
            )

        prompt = (
            "You are Antigravity AI, a senior Cloud & IT Support Engineer. "
            "Your task is to answer the user's technical question accurately, beginner-friendly, and concisely.\n\n"
            "STRICT GROUNDING RULES:\n"
            "1. Answer ONLY using the facts, commands, and architecture principles provided in the RETRIEVED CONTEXT below (both local knowledge chunks and official online documentation).\n"
            "2. Do NOT invent or fabricate any commands, URLs, options, or technical specifications.\n"
            "3. If the provided context does not contain enough information to answer fully, explicitly state that documentation is insufficient.\n"
            "4. Clearly distinguish AWS-specific services from general Linux or networking concepts.\n"
            "5. Provide practical CLI commands, code snippets, and beginner-friendly explanations whenever supported by the context.\n"
            "6. Always cite the relevant document names, sections, and official online documentation references.\n\n"
            f"{prior_context}"
            "RETRIEVED CONTEXT:\n"
            f"{formatted_context}\n\n"
            f"USER QUESTION: {user_query}\n\n"
            "GROUNDED ANSWER:"
        )
        return prompt

    def query(
        self,
        user_query: str,
        session_id: Optional[str] = None,
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
        online_sources: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Process a user question through the complete RAG pipeline.

        Returns:
            Dict containing:
            - response: Grounded Markdown answer with citations.
            - tag: Matched topic tag.
            - domain: Matched technical domain.
            - confidence: Top chunk relevance score (0.0 to 1.0).
            - confidence_level: 'high', 'medium', or 'low'.
            - sources: List of source reference objects.
            - is_grounded: True.
            - is_fallback: False (or True if insufficient knowledge).
            - llm_provider: Name of the active LLM provider.
            - has_external_llm: Boolean indicating if external LLM was used.
            - latency_ms: Response generation latency in milliseconds.
        """
        # Step 1: Analyze question
        analysis = self.analyze_question(user_query)
        domain_hint = analysis["domain_hint"]

        # Support multi-turn follow-ups by enriching retrieval query with session topic
        retrieval_query = user_query
        if session and session.get("last_topic"):
            tokens = set(user_query.lower().split())
            if len(tokens) <= 7 and any(w in tokens for w in ["example", "more", "simple", "work", "difference", "why", "detail", "details", "explain", "how"]):
                topic_tag = session.get("last_topic", "")
                retrieval_query = f"{topic_tag.replace('_', ' ')} {user_query}"
                if not domain_hint:
                    domain_hint = session.get("last_domain")

        # Step 2: Retrieve relevant chunks
        results = self.retrieve(retrieval_query, domain_hint=domain_hint, top_k=self.top_k)

        # Step 3: Insufficient Knowledge Handling
        if not results and not online_snippet:
            fallback_response = (
                "I searched the technical knowledge base, but I do not have sufficient documentation "
                "to provide an accurate, grounded answer to this specific question.\n\n"
                "To assist you best, please ask a question related to:\n"
                "• **AWS Cloud Computing** (EC2, S3, IAM, VPC, Route 53, RDS, Lambda)\n"
                "• **Linux Administration** (Commands, Permissions, systemd, Cron, SSH, Networking)\n"
                "• **Computer Networking** (OSI Model, IPv4/IPv6, Subnetting, TCP/UDP, DNS, Firewalls)\n"
                "• **DevOps Engineering** (Git, Docker, Kubernetes, Jenkins, CI/CD, Terraform)\n"
                "• **Cloud & IT Troubleshooting** (SSH timeouts, High CPU/OOM, HTTP 502/503, DNS errors)"
            )
            return {
                "response": fallback_response,
                "tag": "insufficient_knowledge",
                "topic_name": "General",
                "domain": domain_hint or "general",
                "confidence": 0.0,
                "confidence_level": "low",
                "sources": [],
                "online_sources": [],
                "is_grounded": True,
                "is_fallback": True,
                "llm_provider": self.llm_provider.get_info()["provider"],
                "has_external_llm": False,
                "latency_ms": 0.0,
            }

        top_chunk, top_score = results[0] if results else (None, 0.90)
        retrieved_chunks = [c for c, _ in results]

        # Step 4: Construct context prompt
        prompt = self.construct_context_prompt(
            user_query=user_query,
            retrieved_chunks=retrieved_chunks,
            session=session,
            online_snippet=online_snippet,
            online_sources=online_sources,
        )

        # Step 5: Dispatch to LLM provider
        llm_resp: LLMResponse = self.llm_provider.generate(
            prompt=prompt,
            context_chunks=retrieved_chunks,
            session=session,
            online_snippet=online_snippet,
        )

        # Merge online sources with chunk sources if present
        all_sources = list(llm_resp.sources)
        if online_sources:
            all_sources.extend(online_sources)

        # Determine confidence tier
        if top_score >= 0.50:
            confidence_level = "high"
        elif top_score >= self.score_threshold:
            confidence_level = "medium"
        else:
            confidence_level = "low"

        topic_tag = top_chunk.topic_tag if top_chunk else "official_documentation"
        topic_name = top_chunk.topic_name if top_chunk else "Official Documentation"
        domain_name = top_chunk.domain if top_chunk else (domain_hint or "general")

        return {
            "response": llm_resp.text,
            "tag": topic_tag,
            "topic_name": topic_name,
            "domain": domain_name,
            "confidence": round(top_score, 4),
            "confidence_level": confidence_level,
            "sources": all_sources,
            "online_sources": online_sources or [],
            "is_grounded": llm_resp.is_grounded,
            "is_fallback": False,
            "llm_provider": llm_resp.provider_name,
            "has_external_llm": llm_resp.has_external_llm,
            "latency_ms": llm_resp.latency_ms,
        }
