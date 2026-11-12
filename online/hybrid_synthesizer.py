"""
Hybrid Knowledge Synthesizer for Phase 5.

Combines verified local knowledge (from RAG & local knowledge base) with
official online documentation (from OnlineRetriever).

Features:
- Seamlessly merges local and live online documentation.
- Prioritizes official documentation sources (AWS, Linux man7, RFC, Docker, K8s, etc.).
- Never invents source URLs; always includes genuine title and clickable URL.
- Clearly flags source type: 'local', 'online', or 'combined'.
- If online retrieval fails, uses local knowledge and explains the limitation clearly.
"""

from typing import Any, Dict, List, Optional
from .online_retriever import OnlineDocResult


class HybridSynthesizer:
    """
    Synthesizes grounded technical answers combining local knowledge
    and retrieved official documentation.
    """

    @classmethod
    def synthesize(
        cls,
        user_query: str,
        local_result: Dict[str, Any],
        online_result: Optional[OnlineDocResult] = None,
    ) -> Dict[str, Any]:
        """
        Merge local RAG/KB response with online documentation.
        """
        local_text = (local_result.get("response") or "").strip()
        local_sources = local_result.get("sources", [])
        is_local_fallback = local_result.get("is_fallback", False)
        tag = local_result.get("tag", "general")
        domain = local_result.get("domain", "general")
        confidence = local_result.get("confidence", 0.0)

        # Case 1: Online retrieval succeeded
        if online_result and online_result.success and online_result.snippet:
            online_sources = [
                {
                    "title": online_result.title,
                    "url": online_result.url,
                    "domain": online_result.domain,
                    "source_name": online_result.source_name,
                    "type": "official_online_doc",
                }
            ]

            # All source references combined
            combined_sources = list(local_sources) + online_sources

            # Check if local answer was insufficient
            if is_local_fallback:
                # Answer primarily served from official online documentation
                combined_response = (
                    f"### {online_result.title}\n\n"
                    f"{online_result.snippet}\n\n"
                    f"**Official Source Documentation**:\n"
                    f"• [{online_result.title}]({online_result.url})\n\n"
                    f"*Information retrieved from {online_result.source_name}*"
                )
                source_type = "online"
                final_is_fallback = False
            else:
                # Combine local verified knowledge + online documentation
                combined_response = (
                    f"{local_text}\n\n"
                    f"---\n\n"
                    f"#### 🌐 Official Documentation Reference: {online_result.title}\n\n"
                    f"{online_result.snippet}\n\n"
                    f"**Official Source Documentation**:\n"
                    f"• [{online_result.title}]({online_result.url})\n\n"
                    f"*Source: Combined (Local Knowledge Base + {online_result.source_name})*"
                )
                source_type = "combined"
                final_is_fallback = False

            return {
                "response": combined_response,
                "tag": tag,
                "domain": domain,
                "confidence": max(confidence, 0.90),
                "confidence_level": "high",
                "is_fallback": final_is_fallback,
                "source_type": source_type,
                "sources": combined_sources,
                "online_sources": online_sources,
                "online_status": online_result.status,
                "online_latency_ms": online_result.latency_ms,
                "is_grounded": True,
            }

        # Case 2: Online retrieval attempted but failed (e.g. timeout, DNS block, network offline)
        if online_result and not online_result.success:
            limitation_note = (
                f"\n\n> ℹ️ **Notice on Online Retrieval**: "
                f"Live documentation from **{online_result.source_name}** was unreachable "
                f"({online_result.error_message or 'connection timeout'}). "
                f"This answer is provided using our verified local technical knowledge base."
            )
            final_response = local_text + limitation_note

            return {
                "response": final_response,
                "tag": tag,
                "domain": domain,
                "confidence": confidence,
                "confidence_level": local_result.get("confidence_level", "medium"),
                "is_fallback": is_local_fallback,
                "source_type": "local",
                "sources": local_sources,
                "online_sources": [
                    {
                        "title": online_result.title,
                        "url": online_result.url,
                        "domain": online_result.domain,
                        "source_name": online_result.source_name,
                        "status": "unreachable",
                    }
                ],
                "online_status": "failed",
                "online_error": online_result.error_message,
                "online_latency_ms": online_result.latency_ms,
                "is_grounded": True,
            }

        # Case 3: Local knowledge only (no online retrieval needed or requested)
        return {
            "response": local_text,
            "tag": tag,
            "domain": domain,
            "confidence": confidence,
            "confidence_level": local_result.get("confidence_level", "high"),
            "is_fallback": is_local_fallback,
            "source_type": "local",
            "sources": local_sources,
            "online_sources": [],
            "online_status": "disabled",
            "is_grounded": local_result.get("is_grounded", True),
        }

