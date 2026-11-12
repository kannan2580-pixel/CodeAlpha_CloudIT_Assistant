"""
Secure Document Manager for AI Cloud & IT Support Assistant.

Handles:
- Upload validation (extension whitelist, magic bytes, size limits, path traversal defense).
- Safe text extraction for PDF, TXT, and Markdown files.
- Pure Python fallback for PDF text extraction (zero external dependencies required).
- Secure disk storage and SQLite metadata tracking.
- Contextual search and grounded question answering over uploaded documents.
- Safe document removal without executing uploaded code.
"""

from contextlib import contextmanager
from datetime import datetime, timezone
import logging
import os
import re
import sqlite3
from typing import Any, Dict, List, Optional, Tuple
import uuid
import zlib
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


class DocumentSecurityError(ValueError):
    """Raised when an uploaded file violates security or format policies."""
    pass


class DocumentManager:
    """
    Manages user-uploaded documents (PDF, TXT, MD) with security validation,
    text extraction, and contextual search over document contents.
    """

    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB maximum

    # Binary executable signatures to block malicious uploads disguised as text
    BLOCKED_MAGIC_BYTES = [
        (b"MZ", "Windows PE executable or DLL"),
        (b"\x7fELF", "Linux ELF executable"),
        (b"PK\x03\x04", "ZIP / JAR archive"),
        (b"\x1f\x8b", "GZIP compressed archive"),
        (b"Rar!\x1a\x07", "RAR archive"),
        (b"\xca\xfe\xba\xbe", "Java Class or Mach-O binary"),
    ]

    def __init__(self, db_path: Optional[str] = None, upload_dir: Optional[str] = None) -> None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)

        # Configure upload directory
        if upload_dir is None:
            self.upload_dir = os.path.join(project_root, "data", "uploads")
        else:
            self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

        # Configure SQLite database
        if db_path is None:
            self.db_path = os.path.join(project_root, "data", "chat_history.db")
        else:
            self.db_path = db_path
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

        self._init_database()

    @contextmanager
    def _conn(self):
        """Thread-safe context manager yielding an SQLite connection."""
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"SQLite document transaction failed: {e}")
            raise
        finally:
            conn.close()

    def _init_database(self) -> None:
        """Create uploaded_documents table and indexes."""
        with self._conn() as conn:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS uploaded_documents (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    safe_filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    file_type TEXT NOT NULL,
                    text_content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_uploaded_docs_session
                ON uploaded_documents(session_id);
            """)

    # -------------------------------------------------------------------------
    # VALIDATION AND TEXT EXTRACTION
    # -------------------------------------------------------------------------

    def validate_file(self, filename: str, file_bytes: bytes) -> Tuple[str, str]:
        """
        Validate file extension, size, and magic bytes.
        Returns: (file_ext, file_type)
        Raises: DocumentSecurityError on invalid or unsafe files.
        """
        if not filename or not isinstance(filename, str):
            raise DocumentSecurityError("Filename is missing or invalid.")

        _, ext = os.path.splitext(filename.lower())
        if ext not in self.ALLOWED_EXTENSIONS:
            allowed = ", ".join(sorted(self.ALLOWED_EXTENSIONS))
            raise DocumentSecurityError(f"Unsupported file extension '{ext}'. Allowed extensions: {allowed}")

        if not file_bytes or len(file_bytes) == 0:
            raise DocumentSecurityError("Uploaded file is empty (0 bytes).")

        if len(file_bytes) > self.MAX_FILE_SIZE:
            mb_limit = self.MAX_FILE_SIZE / (1024 * 1024)
            raise DocumentSecurityError(f"File size exceeds maximum allowed limit of {mb_limit:.1f} MB.")

        # Check for blocked executable signatures
        for sig, desc in self.BLOCKED_MAGIC_BYTES:
            if file_bytes.startswith(sig):
                raise DocumentSecurityError(f"Security block: File matches blocked binary signature ({desc}).")

        # Specific type validations
        file_type = ext.lstrip(".")
        if file_type == "pdf":
            if not file_bytes.startswith(b"%PDF-"):
                raise DocumentSecurityError("Invalid PDF file: Missing standard %PDF- header.")

        return ext, file_type

    def extract_text(self, file_bytes: bytes, file_type: str) -> str:
        """
        Safely extract text from PDF, TXT, or Markdown bytes.
        Does not execute any scripts or active content.
        """
        if file_type in ("txt", "md"):
            return self._extract_plain_text(file_bytes)
        elif file_type == "pdf":
            return self._extract_pdf_text(file_bytes)
        else:
            raise DocumentSecurityError(f"Unsupported file type '{file_type}'.")

    def _extract_plain_text(self, file_bytes: bytes) -> str:
        """Extract text from TXT or MD using UTF-8 with fallback to Latin-1."""
        try:
            return file_bytes.decode("utf-8").strip()
        except UnicodeDecodeError:
            try:
                return file_bytes.decode("latin-1", errors="replace").strip()
            except Exception as e:
                logger.warning(f"Error decoding text file: {e}")
                return file_bytes.decode("ascii", errors="ignore").strip()

    def _extract_pdf_text(self, file_bytes: bytes) -> str:
        """
        Extract text from PDF.
        Tries pypdf if available, else falls back to built-in pure Python extractor.
        """
        # 1. Try pypdf if installed
        try:
            import io
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            pages_text = []
            for idx, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    pages_text.append(text.strip())
            if pages_text:
                return "\n\n".join(pages_text)
        except ImportError:
            pass
        except Exception as e:
            logger.debug(f"pypdf extraction failed, falling back to pure Python extractor: {e}")

        # 2. Pure Python fallback extractor (zero dependencies, zlib + regex)
        text_chunks = []
        stream_pattern = re.compile(b"stream[\r\n]+(.*?)[\r\n]+endstream", re.DOTALL)
        for match in stream_pattern.finditer(file_bytes):
            raw_stream = match.group(1)
            data = None
            try:
                data = zlib.decompress(raw_stream)
            except Exception:
                data = raw_stream

            if data:
                # Extract text operator patterns: (text) Tj
                tj_pattern = re.compile(rb"\((.*?)\)\s*Tj")
                for tj in tj_pattern.finditer(data):
                    try:
                        clean = tj.group(1).decode("utf-8", errors="ignore").strip()
                        if clean:
                            text_chunks.append(clean)
                    except Exception:
                        pass

                # Extract text array operator: [ (part1) -10 (part2) ] TJ
                array_pattern = re.compile(rb"\[(.*?)\]\s*TJ")
                for arr in array_pattern.finditer(data):
                    sub_strings = re.findall(rb"\((.*?)\)", arr.group(1))
                    try:
                        line = b" ".join(sub_strings).decode("utf-8", errors="ignore").strip()
                        if line:
                            text_chunks.append(line)
                    except Exception:
                        pass

        if text_chunks:
            return "\n".join(text_chunks)

        # Fallback: Scan printable ASCII sequences
        printable = re.findall(b"[a-zA-Z0-9.,;:!?'\"()\\-\\/ ]{5,}", file_bytes)
        clean_printable = [p.decode("ascii", errors="ignore") for p in printable]
        return "\n".join(clean_printable) if clean_printable else "No readable text content extracted from document."

    # -------------------------------------------------------------------------
    # PERSISTENCE & MANAGEMENT
    # -------------------------------------------------------------------------

    def save_document(
        self,
        file_bytes: bytes,
        original_filename: str,
        session_id: str = "default",
    ) -> Dict[str, Any]:
        """
        Validate, extract text, store securely on disk, and record in SQLite.
        """
        if not session_id or not isinstance(session_id, str):
            session_id = "default"
        session_id = session_id.strip() or "default"

        ext, file_type = self.validate_file(original_filename, file_bytes)
        text_content = self.extract_text(file_bytes, file_type)

        doc_id = f"doc_{uuid.uuid4().hex[:12]}"
        safe_base = secure_filename(os.path.basename(original_filename)) or f"document{ext}"
        safe_name = f"{doc_id}_{safe_base}"
        stored_path = os.path.join(self.upload_dir, safe_name)

        # Verify against path traversal attacks
        real_upload_dir = os.path.realpath(self.upload_dir)
        real_target_path = os.path.realpath(stored_path)
        if not real_target_path.startswith(real_upload_dir):
            raise DocumentSecurityError("Path traversal attempt detected. Upload rejected.")

        # Write file bytes to disk safely
        with open(stored_path, "wb") as f:
            f.write(file_bytes)

        file_size = len(file_bytes)
        created_at = utc_now_iso()

        # Insert metadata into SQLite
        with self._conn() as conn:
            conn.execute("""
                INSERT INTO uploaded_documents (
                    id, session_id, original_filename, safe_filename,
                    file_path, file_size, file_type, text_content, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                doc_id, session_id, original_filename, safe_name,
                stored_path, file_size, file_type, text_content, created_at
            ))

        return {
            "id": doc_id,
            "session_id": session_id,
            "filename": original_filename,
            "file_type": file_type,
            "file_size": file_size,
            "char_count": len(text_content),
            "created_at": created_at,
        }

    def list_documents(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List uploaded documents, optionally filtered by conversation/session ID."""
        with self._conn() as conn:
            if session_id:
                cursor = conn.execute("""
                    SELECT id, session_id, original_filename, file_size, file_type, created_at
                    FROM uploaded_documents
                    WHERE session_id = ?
                    ORDER BY created_at DESC;
                """, (session_id,))
            else:
                cursor = conn.execute("""
                    SELECT id, session_id, original_filename, file_size, file_type, created_at
                    FROM uploaded_documents
                    ORDER BY created_at DESC;
                """)
            rows = cursor.fetchall()

        return [
            {
                "id": r["id"],
                "session_id": r["session_id"],
                "filename": r["original_filename"],
                "file_size": r["file_size"],
                "file_type": r["file_type"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve full document record including text_content."""
        with self._conn() as conn:
            cursor = conn.execute("""
                SELECT id, session_id, original_filename, safe_filename, file_path,
                       file_size, file_type, text_content, created_at
                FROM uploaded_documents
                WHERE id = ?;
            """, (doc_id,))
            row = cursor.fetchone()

        if not row:
            return None

        return {
            "id": row["id"],
            "session_id": row["session_id"],
            "filename": row["original_filename"],
            "safe_filename": row["safe_filename"],
            "file_path": row["file_path"],
            "file_size": row["file_size"],
            "file_type": row["file_type"],
            "text_content": row["text_content"],
            "created_at": row["created_at"],
        }

    def delete_document(self, doc_id: str) -> bool:
        """Safely remove document file from disk and record from SQLite."""
        doc = self.get_document(doc_id)
        if not doc:
            return False

        file_path = doc.get("file_path")
        if file_path and os.path.exists(file_path):
            real_upload_dir = os.path.realpath(self.upload_dir)
            real_file_path = os.path.realpath(file_path)
            if real_file_path.startswith(real_upload_dir):
                try:
                    os.remove(real_file_path)
                except OSError as e:
                    logger.warning(f"Could not remove physical file '{file_path}': {e}")

        with self._conn() as conn:
            conn.execute("DELETE FROM uploaded_documents WHERE id = ?;", (doc_id,))

        return True

    # -------------------------------------------------------------------------
    # CONTEXTUAL DOCUMENT SEARCH & QA GROUNDING
    # -------------------------------------------------------------------------

    STOP_WORDS = {
        "what", "when", "where", "which", "with", "that", "this", "from",
        "have", "does", "explain", "about", "tell", "help", "please", "some",
        "your", "the", "for", "and", "are", "how", "can", "you", "show", "give", "is"
    }

    def search_documents(self, session_id: Optional[str], query: str) -> Optional[Dict[str, Any]]:
        """
        Search uploaded documents in the session for content matching the user query.
        Returns the best matching excerpt, filename, and score.
        """
        clean_query = query.lower().strip()
        has_doc_intent = any(w in clean_query for w in ["document", "file", "upload", "uploaded", "pdf", "policy", "handbook", "attachment", "notes"])

        docs = self.list_documents(session_id)
        if not docs and session_id and has_doc_intent:
            docs = self.list_documents(None)
        if not docs:
            return None

        raw_terms = set(re.findall(r"\b[a-zA-Z0-9_\-\.]{3,}\b", clean_query))
        content_terms = raw_terms - self.STOP_WORDS
        if not content_terms:
            content_terms = raw_terms
        if not content_terms:
            return None

        best_match = None
        best_score = 0.0
        best_common = set()

        for doc_meta in docs:
            full_doc = self.get_document(doc_meta["id"])
            if not full_doc or not full_doc.get("text_content"):
                continue

            content = full_doc["text_content"]
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]
            if not paragraphs:
                paragraphs = [content]

            for para in paragraphs:
                para_lower = para.lower()
                para_words = set(re.findall(r"\b[a-zA-Z0-9_\-\.]{3,}\b", para_lower))
                common = content_terms.intersection(para_words)
                if not common:
                    continue

                score = len(common) / len(content_terms)
                if clean_query in para_lower:
                    score += 0.5

                if score > best_score:
                    best_score = score
                    best_common = common
                    excerpt = para if len(para) <= 600 else para[:597] + "..."
                    best_match = {
                        "document_id": full_doc["id"],
                        "filename": full_doc["filename"],
                        "file_type": full_doc["file_type"],
                        "excerpt": excerpt,
                        "relevance_score": round(best_score, 4),
                    }

        # Qualify match: exact query substring match or at least 2 common content terms and score >= 0.50
        if best_match and (clean_query in best_match["excerpt"].lower() or (best_score >= 0.50 and len(best_common) >= 2)):
            return best_match

        return None

    def answer_document_query(self, session_id: Optional[str], query: str) -> Optional[Dict[str, Any]]:
        """
        Produce a grounded answer with document citations when a user asks about an uploaded document.
        """
        clean_query = query.lower().strip()
        has_doc_intent = any(w in clean_query for w in ["document", "file", "upload", "uploaded", "pdf", "policy", "handbook", "attachment", "notes"])

        match = self.search_documents(session_id, query)
        if not match:
            docs = self.list_documents(session_id)
            if not docs and session_id and has_doc_intent:
                docs = self.list_documents(None)
            if docs and has_doc_intent:
                doc_names = ", ".join([f"`{d['filename']}`" for d in docs])
                return {
                    "response": (
                        f"I checked your uploaded document(s) ({doc_names}), but did not find a direct answer to your question. "
                        "Please ask a more specific question regarding the topics covered in the document."
                    ),
                    "tag": "document_qa",
                    "domain": "document",
                    "confidence": 0.60,
                    "is_fallback": False,
                    "source_type": "document",
                    "sources": [{"title": d["filename"], "type": "uploaded_document"} for d in docs],
                }
            return None

        response_text = (
            f"Based on your uploaded document **`{match['filename']}`**:\n\n"
            f"> {match['excerpt']}\n\n"
            f"*Source: Uploaded document `{match['filename']}` (Relevance: {int(match['relevance_score']*100)}%)*"
        )

        return {
            "response": response_text,
            "tag": "document_qa",
            "domain": "document",
            "topic_name": f"Document: {match['filename']}",
            "confidence": min(0.95, round(match["relevance_score"], 2)),
            "confidence_level": "high",
            "is_fallback": False,
            "source_type": "document",
            "sources": [
                {
                    "title": match["filename"],
                    "document_id": match["document_id"],
                    "type": "uploaded_document",
                    "excerpt": match["excerpt"],
                }
            ],
        }
