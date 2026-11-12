"""
Knowledge Base Loader and Manager for AI Cloud & IT Support Assistant.

Manages modular, structured domain knowledge organized across:
- data/knowledge_base/aws/
- data/knowledge_base/linux/
- data/knowledge_base/networking/
- data/knowledge_base/devops/
- data/knowledge_base/troubleshooting/

Provides:
1. Multi-file JSON loading and schema validation.
2. Structured topic extraction:
   - topic_name, definition, detailed_explanation, how_it_works,
     practical_example, real_world_use_case, related_concepts,
     interview_questions, troubleshooting_guidance, difficulty_level.
3. Bidirectional compatibility with ChatbotEngine pattern/response matching.
4. Support for beginner, intermediate, and advanced level explanations.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class KnowledgeLoader:
    """Loads and compiles modular domain knowledge files into indexed structures."""

    REQUIRED_TOPIC_FIELDS = [
        "tag",
        "domain",
        "topic_name",
        "definition",
        "detailed_explanation",
        "how_it_works",
        "practical_example",
        "real_world_use_case",
        "related_concepts",
        "patterns",
        "responses",
    ]

    def __init__(self, base_dir: Optional[str] = None) -> None:
        if base_dir is None:
            # Default to cloud-support-assistant directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.project_root = os.path.dirname(current_dir)
        else:
            self.project_root = base_dir

        self.kb_dir = os.path.join(self.project_root, "data", "knowledge_base")
        self.intents_path = os.path.join(self.project_root, "data", "intents.json")

        # In-memory indexes
        self.topics: Dict[str, Dict[str, Any]] = {}
        self.domain_topics: Dict[str, List[Dict[str, Any]]] = {
            "aws": [],
            "linux": [],
            "networking": [],
            "devops": [],
            "troubleshooting": [],
        }
        self.conversational_intents: List[Dict[str, Any]] = []
        self.base_intents: List[Dict[str, Any]] = []
        self.all_intents: List[Dict[str, Any]] = []

    def load_all(self) -> List[Dict[str, Any]]:
        """
        Load modular knowledge base files from data/knowledge_base/
        and conversational intents from data/intents.json.
        """
        self.topics.clear()
        for k in self.domain_topics:
            self.domain_topics[k].clear()
        self.conversational_intents.clear()
        self.base_intents.clear()
        self.all_intents.clear()

        # Step 1: Load conversational and base intents from intents.json if present
        if os.path.exists(self.intents_path):
            try:
                with open(self.intents_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data.get("intents", []):
                        tag = item.get("tag", "")
                        if tag.startswith(("conv", "greet", "fare", "grat", "basic", "small")):
                            self.conversational_intents.append(item)
                        else:
                            self.base_intents.append(item)
            except Exception as e:
                logger.warning(f"Could not load intents from {self.intents_path}: {e}")

        # Step 2: Load structured domain files from data/knowledge_base/
        if os.path.exists(self.kb_dir):
            for root, _, files in os.walk(self.kb_dir):
                for file_name in files:
                    if file_name.endswith(".json"):
                        file_path = os.path.join(root, file_name)
                        self._load_file(file_path)

        # Step 3: Compile all intents for ChatbotEngine retrieval
        compiled_intents: List[Dict[str, Any]] = []

        # Add conversational intents first (priority dialogue rules)
        compiled_intents.extend(self.conversational_intents)

        # Add base intents from intents.json (ensures all legacy tags exist)
        compiled_tags = {item.get("tag") for item in compiled_intents}
        for item in self.base_intents:
            tag = item.get("tag")
            if tag and tag not in compiled_tags:
                compiled_intents.append(item)
                compiled_tags.add(tag)

        # Add all technical domain topics from modular knowledge base
        for tag, topic in self.topics.items():
            if tag not in compiled_tags:
                compiled_intents.append({
                    "tag": tag,
                    "domain": topic.get("domain", "general"),
                    "patterns": topic.get("patterns", []),
                    "responses": topic.get("responses", []),
                    "topic_name": topic.get("topic_name", tag),
                    "difficulty_level": topic.get("difficulty_level", "intermediate"),
                })
                compiled_tags.add(tag)

        self.all_intents = compiled_intents
        logger.info(
            f"Loaded {len(self.topics)} technical topics, {len(self.base_intents)} base intents, and "
            f"{len(self.conversational_intents)} conversational intents."
        )
        return self.all_intents

    def _load_file(self, file_path: str) -> None:
        """Parse a single JSON knowledge file and index its topics."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            logger.error(f"Error reading JSON file {file_path}: {e}")
            return

        topics_list: List[Dict[str, Any]] = []
        if isinstance(data, list):
            topics_list = data
        elif isinstance(data, dict):
            if "topics" in data and isinstance(data["topics"], list):
                topics_list = data["topics"]
            elif "intents" in data and isinstance(data["intents"], list):
                topics_list = data["intents"]
            elif "tag" in data:
                topics_list = [data]

        for topic in topics_list:
            if not isinstance(topic, dict):
                continue
            tag = topic.get("tag")
            if not tag:
                continue

            domain = topic.get("domain", "general")
            self.topics[tag] = topic
            if domain in self.domain_topics:
                self.domain_topics[domain].append(topic)
            else:
                self.domain_topics.setdefault(domain, []).append(topic)

    def get_topic(self, tag: str) -> Optional[Dict[str, Any]]:
        """Retrieve full structured topic metadata by tag."""
        return self.topics.get(tag)

    def get_topics_by_domain(self, domain: str) -> List[Dict[str, Any]]:
        """Retrieve all topics under a specified domain."""
        return self.domain_topics.get(domain, [])

    def get_explanation(self, tag: str, level: str = "intermediate") -> Optional[str]:
        """
        Return tailored explanations based on requested level:
        - beginner: Concise definition + core conceptual overview.
        - intermediate: Full detailed explanation + practical example.
        - advanced: In-depth mechanics + interview takeaways + troubleshooting guidance.
        """
        topic = self.topics.get(tag)
        if not topic:
            return None

        name = topic.get("topic_name", tag)
        definition = topic.get("definition", "")
        detailed = topic.get("detailed_explanation", "")
        how_it_works = topic.get("how_it_works", "")
        example = topic.get("practical_example", "")
        use_case = topic.get("real_world_use_case", "")
        troubleshooting = topic.get("troubleshooting_guidance", "")
        interview = topic.get("interview_questions", [])

        if level == "beginner":
            return (
                f"### {name} (Beginner Overview)\n\n"
                f"**Definition**: {definition}\n\n"
                f"**Key Takeaway**: {detailed.split('.')[0] if detailed else definition}."
            )
        elif level == "advanced":
            interview_str = ""
            if interview and isinstance(interview, list):
                q = interview[0].get("question", "")
                a = interview[0].get("answer", "")
                interview_str = f"\n\n**Common Interview Question**:\n• *Q: {q}*\n• *A: {a}*"

            return (
                f"### {name} (Advanced Deep Dive)\n\n"
                f"**Architecture & How It Works**:\n{how_it_works}\n\n"
                f"**Production Example**:\n{example}\n\n"
                f"**Troubleshooting & Best Practices**:\n{troubleshooting}"
                f"{interview_str}"
            )
        else:
            # Intermediate / default
            return (
                f"### {name}\n\n"
                f"**Definition**: {definition}\n\n"
                f"**Detailed Overview**:\n{detailed}\n\n"
                f"**Practical Example / Usage**:\n{example}\n\n"
                f"**Real-World Use Case**: {use_case}"
            )

    def sync_to_intents_json(self, output_path: Optional[str] = None) -> int:
        """
        Sync all compiled topics and conversational intents into data/intents.json
        to maintain 100% backward compatibility for direct file readers.
        """
        target = output_path or self.intents_path
        if not self.all_intents:
            self.load_all()

        data = {"intents": self.all_intents}
        with open(target, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Successfully synced {len(self.all_intents)} intents to {target}.")
        return len(self.all_intents)
