"""
Document Loader and Intelligent Chunking Engine for RAG Pipeline.

Responsible for:
1. Discovering and parsing structured knowledge files from data/knowledge_base/ and data/intents.json.
2. Cleaning, standardizing, and preserving technical commands and code structures.
3. Segmenting knowledge into self-contained, semantically intact section chunks:
   - Overview & Definition
   - Architecture & How It Works
   - Practical Examples & Commands
   - Real-World Use Cases
   - Troubleshooting Guidance
   - Technical Interview Insights
4. Attaching rich metadata (source file, topic tag, domain, section, difficulty level).
"""

from dataclasses import dataclass, field
import json
import logging
import os
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Represents a discrete semantic chunk of technical documentation."""

    chunk_id: str
    content: str
    clean_text: str
    topic_tag: str
    topic_name: str
    domain: str
    source_file: str
    section: str
    difficulty_level: str = "intermediate"
    related_concepts: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def section_name(self) -> str:
        """Alias for section attribute."""
        return self.section

    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk into a serializable dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "content": self.content,
            "topic_tag": self.topic_tag,
            "topic_name": self.topic_name,
            "domain": self.domain,
            "source_file": self.source_file,
            "section": self.section,
            "difficulty_level": self.difficulty_level,
            "related_concepts": self.related_concepts,
            "metadata": self.metadata,
        }


class DocumentLoader:
    """Loads, cleans, and chunks knowledge base documents for vector indexing."""

    def __init__(self, project_root: Optional[str] = None) -> None:
        if project_root is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.project_root = os.path.dirname(current_dir)
        else:
            self.project_root = project_root

        self.kb_dir = os.path.join(self.project_root, "data", "knowledge_base")
        self.intents_path = os.path.join(self.project_root, "data", "intents.json")
        self.chunks: List[DocumentChunk] = []

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Normalize whitespace and clean text while strictly preserving
        technical symbols (-, /, ., _, `, $, %, @, :, ;) and code formatting.
        """
        if not text or not isinstance(text, str):
            return ""
        # Standardize carriage returns
        cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
        # Replace non-breaking spaces with standard spaces
        cleaned = cleaned.replace("\u00a0", " ")
        # Collapse multiple blank lines to at most two
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        # Collapse multiple horizontal spaces to single space
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        return cleaned.strip()

    def load_and_chunk_all(self) -> List[DocumentChunk]:
        """
        Discover and chunk all modular knowledge files from data/knowledge_base/
        and technical intents from data/intents.json.
        """
        self.chunks.clear()
        processed_tags = set()

        # Step 1: Load structured domain files from data/knowledge_base/
        if os.path.exists(self.kb_dir):
            for root, _, files in os.walk(self.kb_dir):
                for file_name in files:
                    if file_name.endswith(".json"):
                        full_path = os.path.join(root, file_name)
                        rel_path = os.path.relpath(full_path, self.project_root).replace("\\", "/")
                        self._load_and_chunk_file(full_path, rel_path, processed_tags)

        # Step 2: Load any baseline technical intents from data/intents.json
        if os.path.exists(self.intents_path):
            self._load_baseline_intents(processed_tags)

        logger.info(f"Loaded and generated {len(self.chunks)} semantic chunks across {len(processed_tags)} topics.")
        return self.chunks

    def _load_and_chunk_file(self, full_path: str, rel_path: str, processed_tags: set) -> None:
        """Parse a single JSON knowledge file and generate section-based chunks."""
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            logger.error(f"Failed to read knowledge file {full_path}: {e}")
            return

        topics = []
        if isinstance(data, list):
            topics = data
        elif isinstance(data, dict):
            topics = data.get("topics", data.get("intents", [data]))

        for topic in topics:
            if not isinstance(topic, dict):
                continue
            tag = topic.get("tag")
            if not tag:
                continue

            processed_tags.add(tag)
            self._chunk_topic(topic, rel_path)

    def _chunk_topic(self, topic: Dict[str, Any], source_file: str) -> None:
        """Split a structured topic into discrete, semantically intact section chunks."""
        tag = topic.get("tag", "unknown")
        domain = topic.get("domain", "general")
        name = topic.get("topic_name", tag.replace("_", " ").title())
        level = topic.get("difficulty_level", "intermediate")
        related = topic.get("related_concepts", [])

        # Chunk 1: Overview, Definition & Conceptual Explanation
        defn = self.clean_text(topic.get("definition", ""))
        detailed = self.clean_text(topic.get("detailed_explanation", ""))
        if defn or detailed:
            content = f"### {name}: Overview & Core Definition\n\n**Definition**: {defn}\n\n**Detailed Explanation**:\n{detailed}"
            chunk_id = f"{tag}::overview"
            self.chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    content=content,
                    clean_text=f"{name} {defn} {detailed}",
                    topic_tag=tag,
                    topic_name=name,
                    domain=domain,
                    source_file=source_file,
                    section="Overview & Definition",
                    difficulty_level=level,
                    related_concepts=related,
                )
            )

        # Chunk 2: Architecture & How It Works
        how = self.clean_text(topic.get("how_it_works", ""))
        if how:
            content = f"### {name}: Architecture & How It Works Under the Hood\n\n{how}"
            chunk_id = f"{tag}::how_it_works"
            self.chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    content=content,
                    clean_text=f"{name} how it works mechanism architecture {how}",
                    topic_tag=tag,
                    topic_name=name,
                    domain=domain,
                    source_file=source_file,
                    section="Architecture & How It Works",
                    difficulty_level=level,
                    related_concepts=related,
                )
            )

        # Chunk 3: Practical Examples, Commands & Configuration
        example = self.clean_text(topic.get("practical_example", ""))
        if example:
            content = f"### {name}: Practical Examples & Implementation\n\n{example}"
            chunk_id = f"{tag}::practical_example"
            self.chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    content=content,
                    clean_text=f"{name} practical example commands tutorial code configuration {example}",
                    topic_tag=tag,
                    topic_name=name,
                    domain=domain,
                    source_file=source_file,
                    section="Practical Examples & Commands",
                    difficulty_level=level,
                    related_concepts=related,
                )
            )

        # Chunk 4: Real-World Use Cases & Applications
        use_case = self.clean_text(topic.get("real_world_use_case", ""))
        if use_case:
            rel_str = ", ".join(related) if related else "None"
            content = f"### {name}: Real-World Industry Use Cases\n\n**Production Application**: {use_case}\n\n**Related Technologies**: {rel_str}"
            chunk_id = f"{tag}::use_case"
            self.chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    content=content,
                    clean_text=f"{name} real world use case scenario enterprise production application {use_case}",
                    topic_tag=tag,
                    topic_name=name,
                    domain=domain,
                    source_file=source_file,
                    section="Real-World Use Cases",
                    difficulty_level=level,
                    related_concepts=related,
                )
            )

        # Chunk 5: Troubleshooting Guidance & Failure Prevention
        trouble = self.clean_text(topic.get("troubleshooting_guidance", ""))
        if trouble:
            content = f"### {name}: Troubleshooting Guidance & Diagnostic Checklist\n\n{trouble}"
            chunk_id = f"{tag}::troubleshooting"
            self.chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    content=content,
                    clean_text=f"{name} troubleshooting guidance diagnosis fix debug errors failure {trouble}",
                    topic_tag=tag,
                    topic_name=name,
                    domain=domain,
                    source_file=source_file,
                    section="Troubleshooting & Best Practices",
                    difficulty_level=level,
                    related_concepts=related,
                )
            )

        # Chunk 6: Interview Questions & Deep-Dive Concepts
        interviews = topic.get("interview_questions", [])
        if interviews and isinstance(interviews, list):
            qa_parts = []
            clean_qa = []
            for idx, qa in enumerate(interviews):
                q = self.clean_text(qa.get("question", ""))
                a = self.clean_text(qa.get("answer", ""))
                if q and a:
                    qa_parts.append(f"**Q{idx+1}: {q}**\n*Answer*: {a}")
                    clean_qa.append(f"{q} {a}")
            if qa_parts:
                content = f"### {name}: Technical Interview Questions & Key Insights\n\n" + "\n\n".join(qa_parts)
                chunk_id = f"{tag}::interview"
                self.chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        content=content,
                        clean_text=f"{name} interview questions differences comparison " + " ".join(clean_qa),
                        topic_tag=tag,
                        topic_name=name,
                        domain=domain,
                        source_file=source_file,
                        section="Technical Interview Insights",
                        difficulty_level="advanced",
                        related_concepts=related,
                    )
                )

    def _load_baseline_intents(self, processed_tags: set) -> None:
        """Load technical intents from intents.json if not already chunked."""
        try:
            with open(self.intents_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            logger.warning(f"Could not load baseline intents from {self.intents_path}: {e}")
            return

        rel_path = "data/intents.json"
        for item in data.get("intents", []):
            tag = item.get("tag", "")
            # Skip conversational intents (handled separately by conversational matcher)
            if tag.startswith(("conv", "greet", "fare", "grat", "basic", "small")):
                continue
            if tag in processed_tags:
                continue

            processed_tags.add(tag)
            name = item.get("topic_name", tag.replace("_", " ").title())
            domain = item.get("domain", "general")
            responses = item.get("responses", [])
            resp_text = self.clean_text(responses[0] if responses else "")

            if resp_text:
                self.chunks.append(
                    DocumentChunk(
                        chunk_id=f"{tag}::base_overview",
                        content=f"### {name}\n\n{resp_text}",
                        clean_text=f"{name} {resp_text}",
                        topic_tag=tag,
                        topic_name=name,
                        domain=domain,
                        source_file=rel_path,
                        section="Overview & Definition",
                        difficulty_level="intermediate",
                        related_concepts=[],
                    )
                )

    def get_chunk_counts(self) -> Dict[str, int]:
        """Return count of loaded chunks grouped by technical domain."""
        counts: Dict[str, int] = {}
        for c in self.chunks:
            counts[c.domain] = counts.get(c.domain, 0) + 1
        return counts

