"""
Smart Diagram Selection Engine for AI Cloud & IT Support Assistant.
Identifies relevant technical architecture topics, resolves ambiguity between AWS and general networking,
and returns diagram metadata and component breakdowns alongside technical answers.
"""

import re
from typing import Dict, List, Optional, Any
from copy import deepcopy
from .diagram_registry import DIAGRAM_REGISTRY


class DiagramSelector:
    """
    Intelligently selects the most appropriate architecture diagram
    based on the user's technical query, matched knowledge tag, and context.
    """

    VISUAL_INTENT_PATTERNS = [
        r"\bdiagram\b",
        r"\barchitecture\b",
        r"\bvisual(ly)?\b",
        r"\bshow\s+(me|a)?\b",
        r"\bflow\b",
        r"\btopology\b",
        r"\bhow\s+it\s+looks?\b",
        r"\bpicture\b",
        r"\billustrat(e|ion)\b",
        r"\bschematic\b",
        r"\bdraw\b",
        r"\bgraph\b",
        r"\bworkflow\b",
        r"\blifecycle\b",
        r"\bhierarchy\b",
        r"\bmodel\b",
    ]

    NON_DIAGRAM_QUERIES = [
        r"^(hi|hello|hey|good\s+morning|good\s+afternoon|good\s+evening)",
        r"^(thank|thanks|appreciate|no\s+problem|welcome)",
        r"^(i\s+have\s+(one\s+)?(doubt|question)|can\s+i\s+ask|are\s+you\s+free|listen)",
        r"\b(grep|awk|sed|tar|chmod|chown|head|tail|cat|echo|touch|mkdir|rm)\s+[a-z0-9_\-\.\*]+$",
    ]

    def __init__(self, registry: Optional[Dict[str, Dict[str, Any]]] = None):
        self.registry = registry or DIAGRAM_REGISTRY

    def has_visual_intent(self, text: str) -> bool:
        """Check if user explicitly asked for a visual explanation or diagram."""
        lowered = text.lower().strip()
        return any(re.search(pat, lowered) for pat in self.VISUAL_INTENT_PATTERNS)

    def is_suppressed(self, text: str) -> bool:
        """Check if query is general conversation or simple command where diagrams should be suppressed."""
        lowered = text.lower().strip()
        return any(re.search(pat, lowered) for pat in self.NON_DIAGRAM_QUERIES)

    def select_diagram(
        self,
        query: str,
        matched_tag: Optional[str] = None,
        session_history: Optional[List[Dict[str, str]]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Evaluate user query and matched tag to select the most relevant diagram.
        Returns diagram dict with component explanation breakdown, or None if no match.
        """
        if not query or self.is_suppressed(query):
            return None

        clean_query = query.lower().strip()
        visual_intent = self.has_visual_intent(clean_query)

        # Context lookback: If user asks a follow-up ("show me a diagram", "explain visually")
        # inspect previous assistant/user messages to find technical context.
        context_text = clean_query
        if session_history and len(session_history) > 0 and len(clean_query.split()) <= 5:
            recent_msgs = session_history[-3:]
            prev_context = " ".join([m.get("content", "") for m in recent_msgs if isinstance(m, dict)])
            context_text = f"{clean_query} {prev_context.lower()}"

        best_diagram_id = None
        best_score = 0.0

        for diag_id, meta in self.registry.items():
            score = 0.0

            # 1. Matched tag score (exact or hierarchical prefix match)
            if matched_tag:
                for ttag in meta.get("trigger_tags", []):
                    if matched_tag == ttag or matched_tag.startswith(ttag) or ttag.startswith(matched_tag):
                        score += 40.0
                        break

            # 2. Trigger keywords matching
            for kw in meta.get("trigger_keywords", []):
                kw_lowered = kw.lower()
                if " " in kw_lowered:
                    # Multi-word phrase exact match
                    if kw_lowered in clean_query:
                        score += 35.0
                    elif kw_lowered in context_text:
                        score += 20.0
                else:
                    # Single word match with word boundary
                    if re.search(r"\b" + re.escape(kw_lowered) + r"\b", clean_query):
                        score += 15.0
                    elif re.search(r"\b" + re.escape(kw_lowered) + r"\b", context_text):
                        score += 8.0

            # 3. Avoid keywords penalty (Disambiguation)
            for avoid in meta.get("avoid_keywords", []):
                if re.search(r"\b" + re.escape(avoid.lower()) + r"\b", clean_query):
                    score -= 50.0

            # 4. Domain & Concept specific disambiguation boosts/penalties
            score += self._disambiguate(diag_id, clean_query, context_text)

            # 5. Visual intent boost
            if visual_intent and score > 15.0:
                score += 25.0

            if score > best_score:
                best_score = score
                best_diagram_id = diag_id

        # Determine threshold
        threshold = 28.0
        if visual_intent:
            threshold = 20.0

        if best_diagram_id and best_score >= threshold:
            diagram_data = deepcopy(self.registry[best_diagram_id])
            diagram_data["relevance_score"] = round(best_score, 2)
            diagram_data["explicit_visual_request"] = visual_intent
            return diagram_data

        return None

    def _disambiguate(self, diag_id: str, query: str, context: str) -> float:
        """Apply strict disambiguation rules between similar concepts across domains."""
        bonus = 0.0

        # Disambiguation: NAT (AWS Managed NAT Gateway vs General Networking NAT/PAT)
        if "nat" in query:
            if diag_id == "aws_nat_gateway":
                if any(w in query for w in ["aws", "vpc", "gateway", "subnet", "elastic ip"]):
                    bonus += 30.0
                else:
                    bonus -= 20.0
            elif diag_id == "net_nat_architecture":
                if any(w in query for w in ["pat", "port address", "router", "table", "local", "global", "snat"]):
                    bonus += 30.0
                elif "aws" in query:
                    bonus -= 40.0

        # Disambiguation: Subnetting (General CIDR math vs AWS Public/Private Subnets)
        if "subnet" in query:
            if diag_id == "aws_subnets_public_private":
                if any(w in query for w in ["public", "private", "dmz", "aws", "internet gateway"]):
                    bonus += 30.0
            elif diag_id == "net_subnetting_architecture":
                if any(w in query for w in ["cidr", "calculate", "bits", "borrow", "mask", "usable", "/24", "/26", "/28"]):
                    bonus += 35.0

        # Disambiguation: TCP/IP Model vs OSI Model vs TCP Handshake
        if "handshake" in query or "syn" in query:
            if diag_id == "net_tcp_handshake":
                bonus += 50.0
        elif "tcp" in query and "osi" in query:
            if diag_id == "net_tcp_ip_model":
                bonus += 50.0
            elif diag_id == "net_osi_model":
                bonus -= 15.0
        elif "tcp/ip" in query or "tcp ip" in query:
            if diag_id == "net_tcp_ip_model":
                bonus += 45.0
        elif "osi" in query:
            if diag_id == "net_osi_model":
                bonus += 35.0
            elif diag_id == "net_tcp_ip_model":
                if any(w in query for w in ["compare", "dod", "difference"]):
                    bonus += 30.0

        # Disambiguation: Jenkins Master-Agent vs CI/CD Pipeline
        if "jenkins" in query:
            if diag_id == "devops_jenkins_architecture":
                bonus += 45.0
            elif diag_id == "devops_cicd_pipeline":
                if any(w in query for w in ["staging", "prod", "delivery"]):
                    bonus += 15.0

        # Disambiguation: Docker Architecture vs Docker Container Lifecycle
        if "docker" in query or "container" in query:
            if diag_id == "devops_container_lifecycle":
                if any(w in query for w in ["lifecycle", "state", "states", "pause", "paused", "stop", "kill", "rm", "exit"]):
                    bonus += 35.0
            elif diag_id == "devops_docker_architecture":
                if any(w in query for w in ["architecture", "daemon", "dockerd", "client", "registry", "engine", "hub"]):
                    bonus += 35.0

        # Disambiguation: CI/CD Pipeline vs DevOps Infinity Workflow
        if "devops" in query or "ci/cd" in query or "cicd" in query or "pipeline" in query:
            if diag_id == "devops_cicd_pipeline":
                if any(w in query for w in ["ci/cd", "cicd", "pipeline", "continuous integration", "continuous delivery", "staging"]):
                    bonus += 35.0
            elif diag_id == "devops_workflow":
                if any(w in query for w in ["infinity", "loop", "calms", "lifecycle", "culture", "feedback", "what is devops"]):
                    bonus += 35.0

        # Disambiguation: Security Group vs NACL
        if "security group" in query or "nacl" in query:
            if diag_id == "aws_security_group_nacl":
                bonus += 35.0

        # Disambiguation: Linux Permissions vs File Hierarchy vs Boot
        if any(w in query for w in ["chmod", "chown", "permission", "rwx", "octal"]):
            if diag_id == "linux_permission_model":
                bonus += 40.0
        if any(w in query for w in ["boot", "grub", "initramfs", "systemd", "post"]):
            if diag_id == "linux_boot_process":
                bonus += 40.0
        if any(w in query for w in ["hierarchy", "/etc", "/var", "/proc", "fhs", "filesystem"]):
            if diag_id == "linux_fs_hierarchy":
                bonus += 35.0
        if any(w in query for w in ["zombie", "process", "kill", "sigterm", "sigkill", "fork"]):
            if diag_id == "linux_process_management":
                bonus += 35.0

        return bonus
