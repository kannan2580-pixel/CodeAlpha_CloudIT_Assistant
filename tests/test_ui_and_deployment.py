"""
Unit and Integration Test Suite for Professional UI and Deployment Preparation (Phase 10).

Covers:
1. Health Check Endpoints (/health and /api/health)
2. Document Upload Validation (TXT, MD, PDF)
3. Security & Exploit Defense (Extension whitelist, Magic byte detection, Path traversal prevention, Size limits)
4. Document Contextual Q&A Grounding via ChatbotEngine
5. Document CRUD Endpoints (List, Get, Delete)
6. Feedback REST API (/api/feedback)
7. Configuration Hierarchy (Development, Production, Testing)
8. WSGI Entrypoint & Application Factory
9. HTTP Error Handlers (400, 404, 413)
"""

import io
import json
import os
import sys
import unittest

# Ensure project root is on sys.path
_tests_dir = os.path.dirname(os.path.abspath(__file__))
_proj_root = os.path.dirname(_tests_dir)
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

from app import app, chatbot_engine
from config import BaseConfig, DevelopmentConfig, ProductionConfig, TestingConfig, get_config
from nlp.document_manager import DocumentManager, DocumentSecurityError
import wsgi


class TestHealthCheckEndpoints(unittest.TestCase):
    """Verify system health check endpoints for production monitoring."""

    def setUp(self):
        self.client = app.test_client()

    def test_health_root_endpoint(self):
        """GET /health must return HTTP 200 and valid JSON health status."""
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data.get("status"), "healthy")
        self.assertIn("service", data)
        self.assertIn("memory_mb", data)
        self.assertIn("components", data)
        self.assertTrue(data["components"].get("chatbot_engine"))
        self.assertTrue(data["components"].get("sqlite_storage"))

    def test_api_health_endpoint(self):
        """GET /api/health must return HTTP 200 and matching schema."""
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data.get("status"), "healthy")
        self.assertIsInstance(data.get("memory_mb"), (int, float))
        self.assertGreater(data.get("memory_mb"), 0)


class TestDocumentUploadAndSecurity(unittest.TestCase):
    """Verify document upload security, magic byte filtering, and extraction."""

    def setUp(self):
        self.client = app.test_client()
        self.doc_manager = DocumentManager()
        self.created_doc_ids = []

    def tearDown(self):
        for doc_id in self.created_doc_ids:
            try:
                self.doc_manager.delete_document(doc_id)
            except Exception:
                pass

    @classmethod
    def tearDownClass(cls):
        dm = DocumentManager()
        for doc in dm.list_documents():
            if "test" in doc.get("session_id", "").lower() or any(k in doc.get("filename", "").lower() for k in ["beanstalk", "docker_notes", "locking", "huge", "innocent", "system", "archive", "passwd"]):
                try:
                    dm.delete_document(doc["id"])
                except Exception:
                    pass

    def test_upload_valid_text_file(self):
        """Upload a valid UTF-8 plain text file."""
        content = b"AWS Elastic Beanstalk automates deployment, scaling, and provisioning of web applications."
        data = {
            "file": (io.BytesIO(content), "aws_beanstalk.txt"),
            "conversation_id": "test_conv_txt",
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 201)
        res_data = resp.get_json()
        self.assertTrue(res_data.get("success"))
        doc = res_data.get("document")
        self.assertIsNotNone(doc)
        self.created_doc_ids.append(doc["id"])
        self.assertEqual(doc["filename"], "aws_beanstalk.txt")
        self.assertEqual(doc["file_type"], "txt")

    def test_upload_valid_markdown_file(self):
        """Upload a valid Markdown file."""
        content = b"# Docker Swarm\nDocker Swarm is a container orchestration tool built into Docker engine."
        data = {
            "file": (io.BytesIO(content), "docker_notes.md"),
            "conversation_id": "test_conv_md",
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 201)
        res_data = resp.get_json()
        self.assertTrue(res_data.get("success"))
        doc = res_data.get("document")
        self.created_doc_ids.append(doc["id"])
        self.assertEqual(doc["file_type"], "md")

    def test_upload_valid_pdf_file(self):
        """Upload a minimal valid PDF document."""
        # Minimal valid PDF 1.4 stream
        pdf_bytes = (
            b"%PDF-1.4\n"
            b"1 0 obj <</Type /Catalog /Pages 2 0 R>> endobj\n"
            b"2 0 obj <</Type /Pages /Kids [3 0 R] /Count 1>> endobj\n"
            b"3 0 obj <</Type /Page /Parent 2 0 R /Contents 4 0 R>> endobj\n"
            b"4 0 obj <</Length 44>> stream\n"
            b"BT /F1 12 Tf (Terraform State Locking with DynamoDB) Tj ET\n"
            b"endstream\nendobj\n"
            b"xref\n0 5\n0000000000 65535 f \n"
            b"trailer <</Size 5 /Root 1 0 R>>\nstartxref\n250\n%%EOF"
        )
        data = {
            "file": (io.BytesIO(pdf_bytes), "terraform_locking.pdf"),
            "conversation_id": "test_conv_pdf",
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 201)
        res_data = resp.get_json()
        self.assertTrue(res_data.get("success"))
        doc = res_data.get("document")
        self.created_doc_ids.append(doc["id"])
        self.assertEqual(doc["file_type"], "pdf")

    def test_reject_unsupported_extension(self):
        """Upload with disallowed file extension (.exe, .py, .sh) must be rejected with HTTP 400."""
        for bad_name in ["malware.exe", "exploit.py", "script.sh", "library.dll"]:
            data = {
                "file": (io.BytesIO(b"echo evil"), bad_name),
            }
            resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
            self.assertEqual(resp.status_code, 400, f"Expected 400 for {bad_name}")
            res_data = resp.get_json()
            self.assertFalse(res_data.get("success"))
            self.assertIn("unsupported", res_data.get("error").lower())

    def test_reject_executable_pe_magic_header(self):
        """File disguised as .txt but starting with 'MZ' (Windows PE) must be blocked."""
        fake_pe = b"MZ\x90\x00\x03\x00\x00\x00This is an executable payload disguised as text."
        data = {
            "file": (io.BytesIO(fake_pe), "innocent_notes.txt"),
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 400)
        res_data = resp.get_json()
        self.assertIn("windows pe", res_data.get("error").lower())

    def test_reject_elf_magic_header(self):
        """File disguised as .txt but starting with '\\x7fELF' (Linux binary) must be blocked."""
        fake_elf = b"\x7fELF\x02\x01\x01\x00Binary ELF Linux executable disguised as text."
        data = {
            "file": (io.BytesIO(fake_elf), "system_notes.txt"),
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 400)
        res_data = resp.get_json()
        self.assertIn("linux elf", res_data.get("error").lower())

    def test_reject_zip_magic_header(self):
        """File disguised as .txt but starting with 'PK\\x03\\x04' (ZIP/JAR) must be blocked."""
        fake_zip = b"PK\x03\x04\x14\x00\x00\x00Archive file disguised as plain text."
        data = {
            "file": (io.BytesIO(fake_zip), "archive_notes.txt"),
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 400)
        res_data = resp.get_json()
        self.assertIn("archive", res_data.get("error").lower())

    def test_path_traversal_prevention(self):
        """Malicious relative paths in filenames must be sanitized and contained in upload directory."""
        content = b"Safe configuration parameters for internal load balancer."
        data = {
            "file": (io.BytesIO(content), "../../../etc/passwd.txt"),
        }
        resp = self.client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
        self.assertEqual(resp.status_code, 201)
        res_data = resp.get_json()
        doc = res_data.get("document")
        self.created_doc_ids.append(doc["id"])

        # Fetch actual stored record to inspect safe_filename and path
        stored = self.doc_manager.get_document(doc["id"])
        self.assertNotIn("..", stored["safe_filename"])
        self.assertTrue(os.path.realpath(stored["file_path"]).startswith(os.path.realpath(self.doc_manager.upload_dir)))

    def test_file_size_limit_rejection(self):
        """Files exceeding 5 MB limit must be rejected."""
        oversized_bytes = b"X" * (5 * 1024 * 1024 + 1024)  # 5 MB + 1 KB
        with self.assertRaises(DocumentSecurityError):
            self.doc_manager.save_document(oversized_bytes, "huge_file.txt")


class TestDocumentContextualQA(unittest.TestCase):
    """Verify document-grounded question answering via ChatbotEngine."""

    def setUp(self):
        self.doc_manager = DocumentManager()
        self.session_id = "test_doc_qa_session"
        content = (
            "Company Internal Cloud Policy:\n\n"
            "All EC2 instances must use the gp3 EBS volume type with encrypted flags enabled.\n"
            "SSH access to production bastion hosts requires VPN connection and port 2222.\n"
            "Direct root login via SSH is strictly forbidden across all environments."
        ).encode("utf-8")
        self.doc = self.doc_manager.save_document(content, "company_cloud_policy.txt", session_id=self.session_id)

    def tearDown(self):
        if self.doc and "id" in self.doc:
            self.doc_manager.delete_document(self.doc["id"])

    @classmethod
    def tearDownClass(cls):
        dm = DocumentManager()
        for doc in dm.list_documents():
            if "test" in doc.get("session_id", "").lower() or "policy" in doc.get("filename", "").lower():
                try:
                    dm.delete_document(doc["id"])
                except Exception:
                    pass

    def test_grounded_answer_retrieval(self):
        """Asking a specific question covered in the document returns cited excerpt."""
        res = chatbot_engine.get_response(
            "What EBS volume type is required for EC2 instances in the company policy?",
            session_id=self.session_id,
        )
        self.assertEqual(res.get("tag"), "document_qa")
        self.assertEqual(res.get("domain"), "document")
        self.assertIn("company_cloud_policy.txt", res.get("response"))
        self.assertIn("gp3", res.get("response"))
        self.assertTrue(res.get("confidence") >= 0.5)

    def test_document_list_and_delete_api(self):
        """Test GET /api/documents and DELETE /api/documents/<id>."""
        client = app.test_client()

        # 1. List
        list_resp = client.get(f"/api/documents?session_id={self.session_id}")
        self.assertEqual(list_resp.status_code, 200)
        docs = list_resp.get_json().get("documents", [])
        self.assertTrue(any(d["id"] == self.doc["id"] for d in docs))

        # 2. Get Single
        get_resp = client.get(f"/api/documents/{self.doc['id']}")
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.get_json()["document"]["filename"], "company_cloud_policy.txt")

        # 3. Delete
        del_resp = client.delete(f"/api/documents/{self.doc['id']}")
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.get_json()["success"])

        # 4. Verify 404 after deletion
        get_after = client.get(f"/api/documents/{self.doc['id']}")
        self.assertEqual(get_after.status_code, 404)


class TestFeedbackAPI(unittest.TestCase):
    """Verify user thumbs-up and thumbs-down feedback submission."""

    def setUp(self):
        self.client = app.test_client()

    def test_submit_thumbs_up_feedback(self):
        """Valid thumbs_up feedback must return HTTP 200."""
        payload = {
            "conversation_id": "test_conv_fb",
            "feedback": "thumbs_up",
            "message_content": "AWS IAM policies allow fine-grained access control.",
        }
        resp = self.client.post("/api/feedback", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))

    def test_submit_thumbs_down_feedback(self):
        """Valid thumbs_down feedback must return HTTP 200."""
        payload = {
            "conversation_id": "test_conv_fb",
            "feedback": "thumbs_down",
            "message_content": "Response lacked specific subnet configuration example.",
        }
        resp = self.client.post("/api/feedback", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))

    def test_invalid_feedback_rating(self):
        """Invalid rating value must return HTTP 400."""
        payload = {
            "feedback": "neutral",
        }
        resp = self.client.post("/api/feedback", json=payload)
        self.assertEqual(resp.status_code, 400)


class TestConfigurationAndDeployment(unittest.TestCase):
    """Verify production configuration classes, environment safety, and WSGI entrypoint."""

    def test_config_classes_structure(self):
        """Verify Development, Production, and Testing configuration classes."""
        self.assertTrue(issubclass(DevelopmentConfig, BaseConfig))
        self.assertTrue(issubclass(ProductionConfig, BaseConfig))
        self.assertTrue(issubclass(TestingConfig, BaseConfig))

        self.assertFalse(ProductionConfig.DEBUG)
        self.assertTrue(ProductionConfig.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(ProductionConfig.SESSION_COOKIE_SAMESITE, "Lax")
        self.assertEqual(ProductionConfig.MAX_CONTENT_LENGTH, 5 * 1024 * 1024)

    def test_config_factory_resolver(self):
        """Verify get_config() resolves based on FLASK_ENV or testing parameter."""
        test_cfg = get_config("testing")
        self.assertTrue(test_cfg.TESTING)

        prod_cfg = get_config("production")
        self.assertFalse(prod_cfg.DEBUG)

    def test_wsgi_module_interface(self):
        """Verify wsgi.py exports the Flask app instance."""
        self.assertTrue(hasattr(wsgi, "app"))
        self.assertEqual(wsgi.app.name, app.name)


class TestJSONErrorHandlers(unittest.TestCase):
    """Verify application-level error handlers return consistent JSON responses."""

    def setUp(self):
        self.client = app.test_client()

    def test_404_not_found_json(self):
        """Non-existent route must return JSON 404."""
        resp = self.client.get("/non_existent_route_12345")
        self.assertEqual(resp.status_code, 404)
        data = resp.get_json()
        self.assertFalse(data.get("success"))
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
