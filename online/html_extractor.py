"""
Lightweight HTML Parser and Technical Content Extractor for Phase 5.

Features:
- Pure Python standard library implementation (html.parser.HTMLParser).
- Zero external dependencies (no BeautifulSoup/lxml required, preserving 8 GB RAM).
- Strips non-content elements (<script>, <style>, <nav>, <header>, <footer>, <svg>, <iframe>, <noscript>).
- Extracts <title>, headings, <p> paragraphs, and <pre>/<code> technical commands.
- Intelligent paragraph relevance selector based on query keyword density.
- HTML sanitization to ensure security and prevent XSS.
"""

import html
from html.parser import HTMLParser
import re
from typing import Any, Dict, List, Optional, Tuple


class DocumentTextExtractor(HTMLParser):
    """
    Fast streaming HTML parser that strips noise and extracts
    structured technical documentation paragraphs.
    """

    # HTML tags whose contents should be completely ignored
    IGNORED_TAGS = {
        "script",
        "style",
        "noscript",
        "nav",
        "header",
        "footer",
        "svg",
        "iframe",
        "form",
        "button",
        "input",
        "select",
        "textarea",
    }

    # Block-level tags that signify paragraph or section breaks
    BLOCK_TAGS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "div", "section", "article", "li", "td"}

    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.in_title = False
        self.ignored_stack: List[str] = []
        self.current_block: List[str] = []
        self.paragraphs: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_lower = tag.lower()

        if tag_lower in self.IGNORED_TAGS:
            self.ignored_stack.append(tag_lower)
            return

        if tag_lower == "title":
            self.in_title = True
            return

        if tag_lower in self.BLOCK_TAGS:
            self._flush_current_block()

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()

        if self.ignored_stack and self.ignored_stack[-1] == tag_lower:
            self.ignored_stack.pop()
            return

        if tag_lower == "title":
            self.in_title = False
            return

        if tag_lower in self.BLOCK_TAGS:
            self._flush_current_block()

    def handle_data(self, data: str) -> None:
        if self.ignored_stack:
            return

        text = data.strip()
        if not text:
            return

        if self.in_title and not self.title:
            self.title = text
        else:
            self.current_block.append(text)

    def _flush_current_block(self) -> None:
        if self.current_block:
            combined = " ".join(self.current_block).strip()
            # Normalize whitespace
            combined = re.sub(r"\s+", " ", combined)
            # Filter out tiny or unhelpful fragments (e.g. "Privacy Policy", single numbers)
            if len(combined) >= 30:
                self.paragraphs.append(combined)
            self.current_block = []

    def close(self) -> None:
        super().close()
        self._flush_current_block()


class HTMLExtractor:
    """High-level utility for processing and sanitizing HTML documentation."""

    @classmethod
    def sanitize(cls, raw_text: str) -> str:
        """Sanitize text to prevent XSS and strip dangerous characters."""
        if not raw_text:
            return ""
        # Unescape entities first to normalize, then escape HTML special chars
        clean = html.unescape(raw_text)
        clean = clean.replace("<", "&lt;").replace(">", "&gt;")
        return clean.strip()

    @classmethod
    def extract_documentation(cls, raw_html: str, query: str = "") -> Dict[str, Any]:
        """
        Parse raw HTML content, extract clean title and paragraphs,
        and select the most relevant technical paragraphs.
        """
        if not raw_html:
            return {
                "title": "",
                "paragraphs": [],
                "relevant_snippet": "",
            }

        # Check if content is plain text (e.g. RFC plain text files)
        if raw_html.startswith("RFC") or "Network Working Group" in raw_html[:200] or "<html" not in raw_html[:300].lower():
            lines = [line.strip() for line in raw_html.split("\n") if len(line.strip()) >= 30]
            paragraphs = lines[:30]
            title = lines[0] if lines else "RFC Specification"
            snippet = cls.select_relevant_paragraphs(paragraphs, query)
            return {
                "title": cls.sanitize(title[:100]),
                "paragraphs": paragraphs,
                "relevant_snippet": snippet,
            }

        parser = DocumentTextExtractor()
        try:
            parser.feed(raw_html)
            parser.close()
        except Exception:
            # Fallback regex extraction if parser encounters severely malformed HTML
            title = "Official Documentation"
            title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.IGNORECASE | re.DOTALL)
            if title_m:
                title = title_m.group(1).strip()
            # Strip tags
            stripped = re.sub(r"<[^>]+>", " ", raw_html)
            stripped = re.sub(r"\s+", " ", stripped)
            paragraphs = [p.strip() for p in stripped.split(". ") if len(p.strip()) >= 40]
            parser.title = title
            parser.paragraphs = paragraphs[:20]

        title = parser.title or "Official Documentation"
        # Clean title suffix (e.g., " - AWS Documentation", " - Docker Docs")
        title = re.sub(r"\s*\|\s*.*$", "", title)

        paragraphs = parser.paragraphs
        relevant_snippet = cls.select_relevant_paragraphs(paragraphs, query)

        return {
            "title": cls.sanitize(title),
            "paragraphs": paragraphs,
            "relevant_snippet": relevant_snippet,
        }

    @classmethod
    def select_relevant_paragraphs(cls, paragraphs: List[str], query: str, max_paragraphs: int = 3) -> str:
        """
        Score and select the most relevant paragraphs for a user query
        based on keyword overlap and technical information density.
        """
        if not paragraphs:
            return ""

        if not query:
            return "\n\n".join(paragraphs[:max_paragraphs])

        # Tokenize query, ignoring very common English stopwords
        stopwords = {"what", "is", "the", "a", "an", "and", "or", "how", "to", "do", "does", "in", "on", "for", "with", "about"}
        query_tokens = [w.lower() for w in re.findall(r"\w+", query) if w.lower() not in stopwords]

        scored: List[Tuple[float, str]] = []
        for p in paragraphs:
            score = 0.0
            p_lower = p.lower()
            tokens_in_p = set(re.findall(r"\w+", p_lower))

            # Query token overlap
            for qt in query_tokens:
                if qt in tokens_in_p:
                    score += 2.0
                elif qt in p_lower:
                    score += 1.0

            # Favor paragraphs with concrete technical terms or command keywords
            technical_cues = ["command", "syntax", "example", "policy", "instance", "subnet", "cidr", "port", "driver", "version", "spec"]
            for cue in technical_cues:
                if cue in p_lower:
                    score += 0.5

            # Penalize navigation/copyright sentences
            if any(cue in p_lower for cue in ["cookie", "privacy policy", "terms of use", "all rights reserved", "feedback"]):
                score -= 3.0

            if score > 0:
                scored.append((score, p))

        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)

        if scored:
            selected = [p for _, p in scored[:max_paragraphs]]
            return "\n\n".join(selected)

        # Fallback to the first 2 substantive paragraphs
        return "\n\n".join(paragraphs[:max_paragraphs])

