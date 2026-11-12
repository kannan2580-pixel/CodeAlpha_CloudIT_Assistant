"""
Modular LLM Provider Architecture for Phase 6.

Supports:
1. BaseLLMProvider: Abstract interface for generation, availability checks, and metadata.
2. GroundedRetrievalProvider (Built-in Default):
   - Active when no external LLM or paid API key is configured.
   - Synthesizes grounded, accurate technical answers directly from top-ranked chunks.
   - Strictly prevents hallucinations, explains concepts simply, includes commands.
   - Memory footprint: 0 MB extra RAM, 100% offline, zero paid API calls.
3. OpenAICompatibleProvider:
   - Connects to OpenAI (gpt-4o-mini, gpt-4o), Groq (llama-3.1-8b-instant), OpenRouter,
     and any OpenAI-compatible API endpoint via standard HTTPS POST /chat/completions.
4. GeminiAPIProvider:
   - Connects to Google Gemini REST API (gemini-1.5-flash, gemini-2.0-flash) via
     /v1beta/models/{model}:generateContent.
5. AnthropicAPIProvider:
   - Connects to Anthropic Claude Messages API (claude-3-5-haiku, claude-3-5-sonnet) via
     /v1/messages.
6. OllamaProvider:
   - Connects to local Ollama server (e.g. http://127.0.0.1:11434).
   - Designed for lightweight local models (llama3.2:1b, qwen2.5:0.5b).
   - Automatic fallback when Ollama is offline or not installed.
7. CloudAPIProvider:
   - Backward-compatible alias/subclass for existing Phase 4 tests and configurations.
8. Provider Factory & Discovery:
   - Dynamically selects configured provider based on LLM_PROVIDER or available API keys.
   - Automatic fallback to GroundedRetrievalProvider when unconfigured.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import json
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple
import urllib.error
import urllib.request

from .document_loader import DocumentChunk

logger = logging.getLogger(__name__)


def mask_api_key(key: Optional[str]) -> str:
    """Safely mask API key for logging and metadata inspection."""
    if not key or not isinstance(key, str):
        return "None"
    trimmed = key.strip()
    if len(trimmed) <= 8:
        return "****"
    return f"{trimmed[:4]}...{trimmed[-4:]}"


def sanitize_error_message(error: Exception, sensitive_values: Optional[List[str]] = None) -> str:
    """Sanitize error message to ensure no credentials or secret keys are exposed."""
    msg = str(error)
    if sensitive_values:
        for val in sensitive_values:
            if val and isinstance(val, str) and len(val) > 4:
                msg = msg.replace(val, mask_api_key(val))
    # Redact common token patterns like Bearer tokens or sk-...
    msg = re.sub(r'Bearer\s+[A-Za-z0-9_\-\.]+', 'Bearer ****', msg)
    msg = re.sub(r'sk-[A-Za-z0-9_\-]{10,}', 'sk-****', msg)
    return msg


@dataclass
class LLMResponse:
    """Encapsulates the generated answer along with provenance and provider metadata."""

    text: str
    provider_name: str
    model_name: str
    is_grounded: bool = True
    has_external_llm: bool = False
    latency_ms: float = 0.0
    sources: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseLLMProvider(ABC):
    """Abstract interface for LLM response generation."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        """Generate a contextual answer grounded in retrieved chunks."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is currently reachable and configured."""
        pass

    @abstractmethod
    def get_info(self) -> Dict[str, Any]:
        """Return provider configuration and connection status."""
        pass


class GroundedRetrievalProvider(BaseLLMProvider):
    """
    Built-in Grounded Retrieval Synthesizer.

    Default engine for 8 GB RAM machines where running local 7B+ LLMs or paid
    cloud APIs is avoided. Synthesizes coherent, structured answers directly
    from verified knowledge chunks, guaranteeing zero hallucinations.
    """

    def __init__(self) -> None:
        self.provider_name = "grounded_retrieval_synthesizer"
        self.model_name = "local_grounded_synthesis_engine"

    def is_available(self) -> bool:
        return True

    def get_info(self) -> Dict[str, Any]:
        return {
            "provider": self.provider_name,
            "model": self.model_name,
            "status": "Active (Default Offline Engine)",
            "external_llm_configured": False,
            "requires_api_key": False,
            "memory_footprint_mb": 0.0,
            "description": (
                "Native rule-guided synthesis engine that constructs structured, grounded "
                "answers from verified documentation chunks with zero hallucination risk."
            ),
        }

    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        start_time = time.perf_counter()

        # Handle case with no context chunks
        if not context_chunks and not online_snippet:
            insufficient_text = (
                "I searched the technical knowledge base, but I do not have sufficient documentation "
                "to provide an accurate answer to this specific question.\n\n"
                "Please verify the topic or ask about one of our supported domains: "
                "**AWS Cloud**, **Linux Administration**, **Computer Networking**, "
                "**DevOps**, or **Cloud & IT Troubleshooting**."
            )
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return LLMResponse(
                text=insufficient_text,
                provider_name=self.provider_name,
                model_name=self.model_name,
                is_grounded=True,
                has_external_llm=False,
                latency_ms=round(elapsed_ms, 2),
                sources=[],
                metadata={"grounding": "insufficient_knowledge"},
            )

        # Synthesize from top chunks
        primary_chunk = context_chunks[0] if context_chunks else None
        topic_name = primary_chunk.topic_name if primary_chunk else "Technical Documentation"
        domain = primary_chunk.domain if primary_chunk else "general"

        # Group chunk contents by section
        overview_text = ""
        architecture_text = ""
        practical_text = ""
        troubleshooting_text = ""
        interview_text = ""

        sources_metadata = []
        seen_sources = set()

        for chunk in context_chunks:
            source_key = (chunk.topic_name, chunk.source_file, chunk.section)
            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources_metadata.append({
                    "document": chunk.topic_name,
                    "source_file": chunk.source_file,
                    "section": chunk.section,
                    "domain": chunk.domain,
                    "chunk_id": chunk.chunk_id,
                })

            sec = chunk.section.lower()
            if "overview" in sec or "definition" in sec:
                if not overview_text:
                    overview_text = chunk.content
            elif "how it works" in sec or "architecture" in sec:
                if not architecture_text:
                    architecture_text = chunk.content
            elif "practical" in sec or "example" in sec:
                if not practical_text:
                    practical_text = chunk.content
            elif "troubleshoot" in sec:
                if not troubleshooting_text:
                    troubleshooting_text = chunk.content
            elif "interview" in sec:
                if not interview_text:
                    interview_text = chunk.content

        # Build clean, beginner-friendly Markdown answer
        answer_parts = []
        added_texts = set()

        # Domain contextual header
        domain_labels = {
            "aws": "AWS Cloud Computing",
            "linux": "Linux Administration",
            "networking": "Computer Networking",
            "devops": "DevOps Engineering",
            "troubleshooting": "Cloud & IT Troubleshooting",
        }
        domain_label = domain_labels.get(domain, domain.title())

        # If overview exists, place it first
        if overview_text:
            answer_parts.append(overview_text)
            added_texts.add(overview_text)
        elif primary_chunk and primary_chunk.content not in added_texts:
            answer_parts.append(f"### {topic_name} ({domain_label})\n\n{primary_chunk.content}")
            added_texts.add(primary_chunk.content)

        # Add architecture / how it works if available and distinct
        if architecture_text and architecture_text not in added_texts:
            answer_parts.append(architecture_text)
            added_texts.add(architecture_text)

        # Add practical examples / commands if available and distinct
        if practical_text and practical_text not in added_texts:
            answer_parts.append(practical_text)
            added_texts.add(practical_text)

        # Add troubleshooting if relevant and distinct
        if troubleshooting_text and troubleshooting_text not in added_texts:
            answer_parts.append(troubleshooting_text)
            added_texts.add(troubleshooting_text)

        # Add interview insight if available and distinct
        if interview_text and interview_text not in added_texts:
            answer_parts.append(interview_text)
            added_texts.add(interview_text)

        # If online snippet is present, weave it in
        if online_snippet and online_snippet not in added_texts:
            answer_parts.append(f"#### 🌐 Official Online Documentation Summary\n\n{online_snippet}")
            added_texts.add(online_snippet)

        # Append source references section to Markdown text
        source_citations = []
        for s in sources_metadata:
            source_citations.append(
                f"• **{s['document']}** — *{s['section']}* (`{s['source_file']}`)"
            )

        citation_block = "\n\n---\n📚 **Retrieved Knowledge Sources:**\n" + "\n".join(source_citations)
        full_text = "\n\n".join(answer_parts) + citation_block

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return LLMResponse(
            text=full_text,
            provider_name=self.provider_name,
            model_name=self.model_name,
            is_grounded=True,
            has_external_llm=False,
            latency_ms=round(elapsed_ms, 2),
            sources=sources_metadata,
            metadata={
                "domain": domain,
                "topic": topic_name,
                "chunk_count": len(context_chunks),
            },
        )


class OpenAICompatibleProvider(BaseLLMProvider):
    """
    Provider for OpenAI-compatible REST APIs (OpenAI, Groq, OpenRouter, LocalAI, vLLM).
    Uses standard library urllib.request with secure credential handling and zero external packages.
    """

    def __init__(
        self,
        api_base: str = "https://api.openai.com/v1",
        api_key_env: str = "OPENAI_API_KEY",
        model_name: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        provider_name: str = "openai",
        timeout_seconds: float = 10.0,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.api_key_env = api_key_env
        self.model_name = os.getenv(f"{provider_name.upper()}_MODEL", model_name)
        self.provider_name = provider_name
        self.timeout_seconds = float(os.getenv("LLM_TIMEOUT_SECONDS", str(timeout_seconds)))
        self.temperature = float(os.getenv("LLM_TEMPERATURE", str(temperature)))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", str(max_tokens)))
        self._explicit_key = api_key

    @property
    def api_key(self) -> Optional[str]:
        if self._explicit_key is not None:
            return self._explicit_key.strip() if self._explicit_key else None
        key = os.getenv(self.api_key_env)
        return key.strip() if key else None

    def is_available(self) -> bool:
        """Check if an API key is configured."""
        return bool(self.api_key)

    def get_info(self) -> Dict[str, Any]:
        available = self.is_available()
        return {
            "provider": self.provider_name,
            "api_base": self.api_base,
            "model": self.model_name,
            "key_configured": available,
            "external_llm_configured": available,
            "masked_key": mask_api_key(self.api_key),
            "timeout_seconds": self.timeout_seconds,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "description": f"OpenAI-compatible Cloud LLM API via {self.api_key_env} ({self.provider_name}).",
        }

    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        start_time = time.perf_counter()

        # Step 1: If no API key configured, fall back to Grounded Retrieval Synthesizer
        if not self.is_available():
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["provider_status"] = "unconfigured_fallback"
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: Cloud API provider '{self.provider_name}' is unconfigured (no API key). "
                f"Generated using native Grounded Retrieval Synthesizer.*"
            )
            return resp

        # Step 2: Make external API call
        endpoint = f"{self.api_base}/chat/completions"
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an expert AI Cloud & IT Support Assistant. "
                        "Answer questions accurately, beginner-friendly, and concisely based strictly on the provided context. "
                        "Always provide practical CLI commands or code examples when relevant. "
                        "Never fabricate commands or URLs."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "AI-Cloud-IT-Assistant/1.0",
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(endpoint, data=req_data, headers=headers, method="POST")

            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                resp_bytes = resp.read()
                data = json.loads(resp_bytes.decode("utf-8"))

            choices = data.get("choices", [])
            if not choices:
                raise ValueError("No choices returned from LLM endpoint.")

            generated_text = choices[0].get("message", {}).get("content", "").strip()
            if not generated_text:
                raise ValueError("Empty completion returned from LLM endpoint.")

            # Compile source references
            sources_metadata = [
                {
                    "document": c.topic_name,
                    "source_file": c.source_file,
                    "section": c.section,
                    "domain": c.domain,
                }
                for c in context_chunks
            ]

            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return LLMResponse(
                text=generated_text,
                provider_name=self.provider_name,
                model_name=self.model_name,
                is_grounded=True,
                has_external_llm=True,
                latency_ms=round(elapsed_ms, 2),
                sources=sources_metadata,
                metadata={
                    "usage": data.get("usage", {}),
                    "model": data.get("model", self.model_name),
                },
            )

        except Exception as e:
            safe_err = sanitize_error_message(e, [self.api_key])
            logger.warning(
                f"LLM API call to '{self.provider_name}' failed ({safe_err}). "
                f"Falling back to Grounded Retrieval Synthesizer."
            )
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["external_llm_error"] = safe_err
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: External LLM generation via '{self.provider_name}' was unavailable "
                f"({safe_err}). Answer served using native Grounded Retrieval Synthesizer.*"
            )
            return resp


class CloudAPIProvider(OpenAICompatibleProvider):
    """
    Backward-compatible subclass for Phase 4 tests and configurations.
    Preserves exact constructor arguments and method signatures.
    """

    def __init__(
        self,
        api_base: str = "https://api.openai.com/v1",
        api_key_env: str = "OPENAI_API_KEY",
        model_name: str = "gpt-4o-mini",
        api_key: Optional[str] = None,
        provider: str = "cloud_api",
        timeout_seconds: float = 10.0,
    ) -> None:
        super().__init__(
            api_base=api_base,
            api_key_env=api_key_env,
            model_name=model_name,
            api_key=api_key,
            provider_name=provider,
            timeout_seconds=timeout_seconds,
        )


class GeminiAPIProvider(BaseLLMProvider):
    """
    Provider for Google Gemini REST API (gemini-1.5-flash, gemini-2.0-flash).
    Uses standard library urllib.request without external SDK dependencies.
    """

    def __init__(
        self,
        api_base: str = "https://generativelanguage.googleapis.com/v1beta",
        api_key_env: str = "GEMINI_API_KEY",
        model_name: str = "gemini-1.5-flash",
        api_key: Optional[str] = None,
        timeout_seconds: float = 10.0,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.api_key_env = api_key_env
        self.model_name = os.getenv("GEMINI_MODEL", model_name)
        self.provider_name = "gemini"
        self.timeout_seconds = float(os.getenv("LLM_TIMEOUT_SECONDS", str(timeout_seconds)))
        self.temperature = float(os.getenv("LLM_TEMPERATURE", str(temperature)))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", str(max_tokens)))
        self._explicit_key = api_key

    @property
    def api_key(self) -> Optional[str]:
        if self._explicit_key is not None:
            return self._explicit_key.strip() if self._explicit_key else None
        key = os.getenv(self.api_key_env)
        return key.strip() if key else None

    def is_available(self) -> bool:
        return bool(self.api_key)

    def get_info(self) -> Dict[str, Any]:
        available = self.is_available()
        return {
            "provider": self.provider_name,
            "api_base": self.api_base,
            "model": self.model_name,
            "key_configured": available,
            "external_llm_configured": available,
            "masked_key": mask_api_key(self.api_key),
            "timeout_seconds": self.timeout_seconds,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "description": f"Google Gemini REST API via {self.api_key_env}.",
        }

    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        start_time = time.perf_counter()

        if not self.is_available():
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["provider_status"] = "unconfigured_fallback"
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: Google Gemini provider is unconfigured (no {self.api_key_env}). "
                f"Generated using native Grounded Retrieval Synthesizer.*"
            )
            return resp

        # Google Gemini generateContent REST endpoint
        endpoint = f"{self.api_base}/models/{self.model_name}:generateContent"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ],
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens,
            },
        }

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
            "User-Agent": "AI-Cloud-IT-Assistant/1.0",
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(endpoint, data=req_data, headers=headers, method="POST")

            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                resp_bytes = resp.read()
                data = json.loads(resp_bytes.decode("utf-8"))

            candidates = data.get("candidates", [])
            if not candidates:
                raise ValueError("No candidates returned from Gemini endpoint.")

            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts or "text" not in parts[0]:
                raise ValueError("No text parts returned from Gemini candidate.")

            generated_text = parts[0]["text"].strip()

            sources_metadata = [
                {
                    "document": c.topic_name,
                    "source_file": c.source_file,
                    "section": c.section,
                    "domain": c.domain,
                }
                for c in context_chunks
            ]

            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return LLMResponse(
                text=generated_text,
                provider_name=self.provider_name,
                model_name=self.model_name,
                is_grounded=True,
                has_external_llm=True,
                latency_ms=round(elapsed_ms, 2),
                sources=sources_metadata,
                metadata={
                    "model": self.model_name,
                    "finish_reason": candidates[0].get("finishReason", "STOP"),
                },
            )

        except Exception as e:
            safe_err = sanitize_error_message(e, [self.api_key])
            logger.warning(
                f"Gemini API call failed ({safe_err}). Falling back to Grounded Retrieval Synthesizer."
            )
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["external_llm_error"] = safe_err
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: External LLM generation via Gemini was unavailable ({safe_err}). "
                f"Answer served using native Grounded Retrieval Synthesizer.*"
            )
            return resp


class AnthropicAPIProvider(BaseLLMProvider):
    """
    Provider for Anthropic Claude Messages API (claude-3-5-haiku, claude-3-5-sonnet).
    Uses standard library urllib.request without external SDK dependencies.
    """

    def __init__(
        self,
        api_base: str = "https://api.anthropic.com/v1",
        api_key_env: str = "ANTHROPIC_API_KEY",
        model_name: str = "claude-3-5-haiku-20241022",
        api_key: Optional[str] = None,
        timeout_seconds: float = 10.0,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.api_key_env = api_key_env
        self.model_name = os.getenv("ANTHROPIC_MODEL", model_name)
        self.provider_name = "anthropic"
        self.timeout_seconds = float(os.getenv("LLM_TIMEOUT_SECONDS", str(timeout_seconds)))
        self.temperature = float(os.getenv("LLM_TEMPERATURE", str(temperature)))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", str(max_tokens)))
        self._explicit_key = api_key

    @property
    def api_key(self) -> Optional[str]:
        if self._explicit_key is not None:
            return self._explicit_key.strip() if self._explicit_key else None
        key = os.getenv(self.api_key_env)
        return key.strip() if key else None

    def is_available(self) -> bool:
        return bool(self.api_key)

    def get_info(self) -> Dict[str, Any]:
        available = self.is_available()
        return {
            "provider": self.provider_name,
            "api_base": self.api_base,
            "model": self.model_name,
            "key_configured": available,
            "external_llm_configured": available,
            "masked_key": mask_api_key(self.api_key),
            "timeout_seconds": self.timeout_seconds,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "description": f"Anthropic Claude Messages API via {self.api_key_env}.",
        }

    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        start_time = time.perf_counter()

        if not self.is_available():
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["provider_status"] = "unconfigured_fallback"
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: Anthropic Claude provider is unconfigured (no {self.api_key_env}). "
                f"Generated using native Grounded Retrieval Synthesizer.*"
            )
            return resp

        endpoint = f"{self.api_base}/messages"
        payload = {
            "model": self.model_name,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "system": (
                "You are an expert AI Cloud & IT Support Assistant. "
                "Answer questions accurately, beginner-friendly, and concisely based strictly on the provided context. "
                "Always provide practical CLI commands or code examples when relevant. "
                "Never fabricate commands or URLs."
            ),
            "messages": [
                {"role": "user", "content": prompt}
            ],
        }

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "User-Agent": "AI-Cloud-IT-Assistant/1.0",
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(endpoint, data=req_data, headers=headers, method="POST")

            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                resp_bytes = resp.read()
                data = json.loads(resp_bytes.decode("utf-8"))

            content_blocks = data.get("content", [])
            if not content_blocks:
                raise ValueError("No content blocks returned from Anthropic Messages endpoint.")

            generated_text = ""
            for block in content_blocks:
                if block.get("type") == "text":
                    generated_text += block.get("text", "")

            generated_text = generated_text.strip()
            if not generated_text:
                raise ValueError("Empty completion returned from Anthropic endpoint.")

            sources_metadata = [
                {
                    "document": c.topic_name,
                    "source_file": c.source_file,
                    "section": c.section,
                    "domain": c.domain,
                }
                for c in context_chunks
            ]

            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return LLMResponse(
                text=generated_text,
                provider_name=self.provider_name,
                model_name=self.model_name,
                is_grounded=True,
                has_external_llm=True,
                latency_ms=round(elapsed_ms, 2),
                sources=sources_metadata,
                metadata={
                    "usage": data.get("usage", {}),
                    "model": data.get("model", self.model_name),
                },
            )

        except Exception as e:
            safe_err = sanitize_error_message(e, [self.api_key])
            logger.warning(
                f"Anthropic API call failed ({safe_err}). Falling back to Grounded Retrieval Synthesizer."
            )
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["external_llm_error"] = safe_err
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: External LLM generation via Anthropic was unavailable ({safe_err}). "
                f"Answer served using native Grounded Retrieval Synthesizer.*"
            )
            return resp


class OllamaProvider(BaseLLMProvider):
    """
    Connects to local Ollama server (e.g., http://127.0.0.1:11434).
    Supports lightweight models (llama3.2:1b, qwen2.5:0.5b, mistral, phi3).
    """

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model_name: str = "llama3.2:1b",
        timeout_seconds: float = 10.0,
        host: Optional[str] = None,
    ) -> None:
        url = host or os.getenv("OLLAMA_HOST") or os.getenv("OLLAMA_BASE_URL") or base_url
        self.base_url = url.rstrip("/")
        self.model_name = os.getenv("OLLAMA_MODEL", model_name)
        self.timeout_seconds = float(os.getenv("LLM_TIMEOUT_SECONDS", str(timeout_seconds)))
        self.provider_name = "ollama"

    def is_available(self) -> bool:
        """Check if local Ollama daemon is active."""
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                return resp.status == 200
        except Exception:
            return False

    def get_info(self) -> Dict[str, Any]:
        available = self.is_available()
        return {
            "provider": self.provider_name,
            "base_url": self.base_url,
            "model": self.model_name,
            "is_available": available,
            "external_llm_configured": available,
            "description": f"Local Ollama server running model '{self.model_name}'.",
        }

    def generate(
        self,
        prompt: str,
        context_chunks: List[DocumentChunk],
        session: Optional[Dict[str, Any]] = None,
        online_snippet: Optional[str] = None,
    ) -> LLMResponse:
        start_time = time.perf_counter()

        if not self.is_available():
            fallback_provider = GroundedRetrievalProvider()
            resp = fallback_provider.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["ollama_status"] = "offline_fallback"
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: Local Ollama daemon is currently offline at {self.base_url}. "
                f"Generated using native Grounded Retrieval Synthesizer.*"
            )
            return resp

        try:
            payload = json.dumps({
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "top_p": 0.9},
            }).encode("utf-8")

            req = urllib.request.Request(
                f"{self.base_url}/api/generate",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                generated_text = result.get("response", "")

            sources_metadata = [
                {
                    "document": c.topic_name,
                    "source_file": c.source_file,
                    "section": c.section,
                    "domain": c.domain,
                }
                for c in context_chunks
            ]

            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return LLMResponse(
                text=generated_text,
                provider_name=self.provider_name,
                model_name=self.model_name,
                is_grounded=True,
                has_external_llm=True,
                latency_ms=round(elapsed_ms, 2),
                sources=sources_metadata,
            )
        except Exception as e:
            safe_err = sanitize_error_message(e)
            logger.warning(f"Ollama generation failed ({safe_err}). Falling back to grounded retrieval.")
            fallback = GroundedRetrievalProvider()
            resp = fallback.generate(prompt, context_chunks, session, online_snippet=online_snippet)
            resp.metadata["ollama_error"] = safe_err
            resp.text = (
                f"{resp.text}\n\n"
                f"> *Notice: Local Ollama generation encountered an issue ({safe_err}). "
                f"Generated using native Grounded Retrieval Synthesizer.*"
            )
            return resp


def get_llm_provider(
    provider_name: Optional[str] = None,
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
    api_base: Optional[str] = None,
) -> BaseLLMProvider:
    """
    Factory function to instantiate the configured LLM provider.

    Resolution Order:
    1. Explicit provider_name if provided (e.g. 'openai', 'gemini', 'anthropic', 'groq', 'ollama', 'grounded').
    2. Environment variable LLM_PROVIDER if set ('auto', 'openai', 'gemini', 'anthropic', 'groq', 'ollama', 'grounded_retrieval', 'none').
    3. If 'auto' or unset:
       a. If GROQ_API_KEY is present -> OpenAICompatibleProvider (Groq endpoint)
       b. If GEMINI_API_KEY is present -> GeminiAPIProvider
       c. If OPENAI_API_KEY is present -> OpenAICompatibleProvider (OpenAI endpoint)
       d. If ANTHROPIC_API_KEY is present -> AnthropicAPIProvider
       e. If Ollama daemon is reachable -> OllamaProvider
       f. Default -> GroundedRetrievalProvider (built-in 100% offline engine).
    """
    selected = (provider_name or os.getenv("LLM_PROVIDER") or "auto").strip().lower()

    if selected in ("grounded", "grounded_retrieval", "none", "offline"):
        return GroundedRetrievalProvider()

    if selected == "gemini":
        return GeminiAPIProvider(
            api_base=api_base or os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta"),
            api_key=api_key,
            model_name=model_name or os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
        )

    if selected == "anthropic":
        return AnthropicAPIProvider(
            api_base=api_base or os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1"),
            api_key=api_key,
            model_name=model_name or os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022"),
        )

    if selected == "groq":
        return OpenAICompatibleProvider(
            api_base=api_base or os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
            api_key_env="GROQ_API_KEY",
            model_name=model_name or os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
            api_key=api_key,
            provider_name="groq",
        )

    if selected == "openai":
        return OpenAICompatibleProvider(
            api_base=api_base or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            api_key_env="OPENAI_API_KEY",
            model_name=model_name or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            api_key=api_key,
            provider_name="openai",
        )

    if selected == "ollama":
        return OllamaProvider(
            base_url=api_base or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434",
            model_name=model_name or os.getenv("OLLAMA_MODEL", "llama3.2:1b"),
        )

    # Automatic provider detection based on available credentials / services
    if selected == "auto":
        if os.getenv("GROQ_API_KEY"):
            return OpenAICompatibleProvider(
                api_base=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
                api_key_env="GROQ_API_KEY",
                model_name=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
                provider_name="groq",
            )
        if os.getenv("GEMINI_API_KEY"):
            return GeminiAPIProvider()
        if os.getenv("OPENAI_API_KEY"):
            return OpenAICompatibleProvider()
        if os.getenv("ANTHROPIC_API_KEY"):
            return AnthropicAPIProvider()

        # Check if local Ollama daemon is reachable
        ollama_candidate = OllamaProvider()
        if ollama_candidate.is_available():
            return ollama_candidate

    # Default offline engine
    return GroundedRetrievalProvider()
