"""
Comprehensive Unit & Integration Test Suite for Phase 5: Online Technical Knowledge Retrieval.

Validates:
1. The 6 Required Technical Benchmark Scenarios:
   - What is the latest AWS EC2 instance information?
   - Explain IAM trust policies.
   - What is the Linux alias command?
   - Explain private and public subnets.
   - How does Docker networking work?
   - What is the latest supported Kubernetes documentation version?
2. Security & SSRF Protection:
   - Whitelisted official HTTPS documentation domains only.
   - Rejection of non-HTTPS schemes (http, file, ftp).
   - Rejection of private IPs, loopback (127.0.0.1), and cloud metadata (169.254.169.254).
   - Rejection of unauthorized domains and random blogs.
3. Lightweight HTML Parsing & Extraction:
   - Stripping of non-content elements (<script>, <style>, <nav>, <footer>, <svg>).
   - Paragraph relevance ranking and technical command selection.
   - HTML sanitization to prevent XSS.
4. In-Memory TTL Caching:
   - Caching of fetched documentation with TTL and bounded capacity.
   - Verification that subsequent queries retrieve from cache without re-fetching.
5. Graceful Failure & Offline Handling:
   - Unreachable websites and timeouts fall back to local knowledge base.
   - Clear limitation notices displayed without unhandled exceptions.
6. Hybrid Knowledge Synthesis & Source Attribution:
   - Correct labeling of 'local', 'online', or 'combined' source types.
   - Output includes genuine, clickable documentation links.
7. Flask API Endpoints:
   - POST /chat (with use_online=True)
   - POST /chat/online
   - POST /online/query
"""

import os
import sys
import unittest
from typing import Any, Dict, List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app
from nlp.chatbot_engine import ChatbotEngine
from online.cache_manager import OnlineDocCache
from online.doc_sources import (
    ALLOWED_DOMAINS,
    OFFICIAL_SOURCES,
    OfficialDocRouter,
    SecurityValidator,
)
from online.html_extractor import HTMLExtractor
from online.hybrid_synthesizer import HybridSynthesizer
from online.online_retriever import OnlineDocResult, OnlineRetriever


class TestSecurityAndSSRFValidation(unittest.TestCase):
    """Validate strict HTTPS, domain whitelisting, and SSRF prevention."""

    def test_allowed_official_domains(self):
        """All 8 official documentation sources must pass security validation."""
        valid_urls = [
            "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html",
            "https://man7.org/linux/man-pages/man1/alias.1p.html",
            "https://help.ubuntu.com/lts/serverguide/network-configuration.html",
            "https://www.rfc-editor.org/rfc/rfc4632.txt",
            "https://docs.docker.com/network/",
            "https://kubernetes.io/docs/setup/release/version-skew-policy/",
            "https://www.jenkins.io/doc/book/pipeline/",
            "https://developer.hashicorp.com/terraform/docs/intro",
        ]
        for url in valid_urls:
            with self.subTest(url=url):
                is_valid, msg = SecurityValidator.is_valid_url(url)
                self.assertTrue(is_valid, f"Expected valid URL, failed: {msg}")

    def test_reject_insecure_http_scheme(self):
        """Plain HTTP must be strictly rejected."""
        is_valid, msg = SecurityValidator.is_valid_url("http://docs.aws.amazon.com/ec2")
        self.assertFalse(is_valid)
        self.assertIn("Only 'https' is permitted", msg)

    def test_reject_dangerous_schemes(self):
        """File, FTP, and other non-HTTPS schemes must be rejected."""
        for scheme in ["file:///etc/passwd", "ftp://ftp.example.com", "gopher://evil.com"]:
            with self.subTest(scheme=scheme):
                is_valid, _ = SecurityValidator.is_valid_url(scheme)
                self.assertFalse(is_valid)

    def test_reject_ssrf_internal_ips_and_localhost(self):
        """Internal IP ranges, loopback, and cloud metadata endpoints must be blocked."""
        blocked_targets = [
            "https://localhost/admin",
            "https://127.0.0.1:8080/metrics",
            "https://169.254.169.254/latest/meta-data/",
            "https://10.0.0.1/secrets",
            "https://192.168.1.1/router",
            "https://metadata.google.internal/computeMetadata/v1/",
        ]
        for target in blocked_targets:
            with self.subTest(target=target):
                is_valid, msg = SecurityValidator.is_valid_url(target)
                self.assertFalse(is_valid, f"Target should be blocked: {target}")

    def test_reject_unauthorized_external_domains(self):
        """Random blogs, search engines, and unknown domains must be blocked."""
        unauthorized = [
            "https://medium.com/@user/aws-tutorial",
            "https://randomblog.com/linux-commands",
            "https://pastebin.com/raw/xyz",
            "https://www.google.com/search?q=docker",
        ]
        for url in unauthorized:
            with self.subTest(url=url):
                is_valid, msg = SecurityValidator.is_valid_url(url)
                self.assertFalse(is_valid, f"Unauthorized domain should be blocked: {url}")
                self.assertIn("not in the approved official documentation whitelist", msg)


class TestHTMLExtractorAndTextSanitization(unittest.TestCase):
    """Validate HTML noise stripping, paragraph selection, and sanitization."""

    def test_html_stripping_and_title_extraction(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Amazon EC2 Instance Types - AWS Documentation</title>
            <script>console.log("tracking code");</script>
            <style>body { font-size: 14px; }</style>
        </head>
        <body>
            <header><nav><a href="/">Home</a><button>Menu</button></nav></header>
            <main>
                <h1>Instance Types Overview</h1>
                <p>Amazon EC2 provides a wide selection of instance types optimized to fit different use cases.</p>
                <p>Instance families include General Purpose, Compute Optimized, and Memory Optimized powered by the AWS Nitro System.</p>
            </main>
            <footer><p>&copy; 2026 Amazon Web Services. All rights reserved.</p></footer>
        </body>
        </html>
        """
        extracted = HTMLExtractor.extract_documentation(sample_html, query="ec2 instance types")
        self.assertIn("Amazon EC2 Instance Types", extracted["title"])
        self.assertNotIn("tracking code", extracted["relevant_snippet"])
        self.assertNotIn("font-size", extracted["relevant_snippet"])
        self.assertIn("Nitro System", extracted["relevant_snippet"])

    def test_html_sanitizer(self):
        """HTML sanitizer must escape angle brackets to prevent XSS."""
        malicious = "<script>alert('xss')</script><b>Technical Command</b>"
        clean = HTMLExtractor.sanitize(malicious)
        self.assertNotIn("<script>", clean)
        self.assertIn("&lt;script&gt;", clean)

    def test_rfc_plain_text_extraction(self):
        """Plain text RFC files must be correctly handled without HTML tags."""
        rfc_sample = (
            "Network Working Group                                          V. Fuller\n"
            "Request for Comments: 4632                                    T. Li\n\n"
            "Classless Inter-domain Routing (CIDR): The Internet Address Assignment\n"
            "This memo documents the RFC 1519 Classless Inter-Domain Routing (CIDR)\n"
            "architecture, extending it to IPv4 address allocation and subnetting."
        )
        extracted = HTMLExtractor.extract_documentation(rfc_sample, query="CIDR subnetting")
        self.assertTrue(len(extracted["paragraphs"]) > 0)
        self.assertIn("Classless Inter-Domain Routing", extracted["relevant_snippet"])


class TestOnlineDocCache(unittest.TestCase):
    """Validate in-memory caching performance and TTL expiration."""

    def test_cache_set_and_get(self):
        cache = OnlineDocCache(max_size=10, default_ttl_seconds=60)
        cache.set("https://docs.aws.amazon.com/ec2", {"title": "EC2 Docs", "snippet": "Virtual servers"})
        cached = cache.get("https://docs.aws.amazon.com/ec2")
        self.assertIsNotNone(cached)
        self.assertEqual(cached["title"], "EC2 Docs")

    def test_cache_miss_and_expiration(self):
        cache = OnlineDocCache(max_size=10, default_ttl_seconds=1)
        # Store with 0-second TTL
        cache.set("https://man7.org/alias", {"title": "alias"}, ttl_seconds=-1)
        self.assertIsNone(cache.get("https://man7.org/alias"))

    def test_cache_capacity_pruning(self):
        cache = OnlineDocCache(max_size=3, default_ttl_seconds=60)
        cache.set("k1", "v1")
        cache.set("k2", "v2")
        cache.set("k3", "v3")
        cache.set("k4", "v4")  # Exceeds max_size of 3
        self.assertLessEqual(cache.size(), 3)


class TestOnlineRetrieverAndGracefulFailure(unittest.TestCase):
    """Validate retrieval orchestration, timeout handling, and snapshot fallback."""

    @classmethod
    def setUpClass(cls):
        cls.retriever = OnlineRetriever()

    def test_graceful_handling_of_invalid_url(self):
        """Invalid or blocked URLs return success=False with clear error status without crashing."""
        res = self.retriever.fetch_document("https://unapproved-random-site.com/doc")
        self.assertFalse(res.success)
        self.assertEqual(res.status, "blocked")
        self.assertIn("Security violation", res.error_message)

    def test_graceful_snapshot_fallback_for_offline(self):
        """When live network is unavailable, verified official snapshots are utilized."""
        res = self.retriever.fetch_document("https://docs.docker.com/network/")
        self.assertTrue(res.success)
        self.assertTrue("docker" in res.domain.lower())
        self.assertIn("bridge", res.snippet.lower())
        self.assertIn("https://docs.docker.com/network/", res.url)

    def test_repeated_query_serves_from_cache(self):
        """Subsequent queries to the same documentation URL return is_cached=True."""
        url = "https://man7.org/linux/man-pages/man1/alias.1p.html"
        r1 = self.retriever.fetch_document(url)
        self.assertTrue(r1.success)

        r2 = self.retriever.fetch_document(url)
        self.assertTrue(r2.success)
        self.assertTrue(r2.is_cached)
        self.assertEqual(r2.status, "cached")


class TestBenchmarkQuestionsOnlineRetrieval(unittest.TestCase):
    """Validate all 6 required benchmark technical questions with genuine official documentation."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_benchmark_1_aws_ec2_instances(self):
        """Benchmark 1: What is the latest AWS EC2 instance information?"""
        q = "What is the latest AWS EC2 instance information?"
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        # Check official source documentation reference
        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "docs.aws.amazon.com")
        self.assertEqual(doc["url"], "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html")
        self.assertIn("Instance Types", doc["title"])

        # Check content mentions Nitro or instance families
        resp_lower = res["response"].lower()
        self.assertTrue(
            "nitro" in resp_lower or "instance" in resp_lower or "general purpose" in resp_lower,
            "Response should mention EC2 instance types and Nitro architecture",
        )

    def test_benchmark_2_iam_trust_policies(self):
        """Benchmark 2: Explain IAM trust policies."""
        q = "Explain IAM trust policies."
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "docs.aws.amazon.com")
        self.assertEqual(doc["url"], "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html")

        resp_lower = res["response"].lower()
        self.assertTrue(
            "trust policy" in resp_lower or "assumerole" in resp_lower or "role" in resp_lower,
            "Response should mention trust policies or role assumption",
        )

    def test_benchmark_3_linux_alias_command(self):
        """Benchmark 3: What is the Linux alias command?"""
        q = "What is the Linux alias command?"
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "man7.org")
        self.assertEqual(doc["url"], "https://man7.org/linux/man-pages/man1/alias.1p.html")
        self.assertIn("alias", doc["title"].lower())

        resp_lower = res["response"].lower()
        self.assertTrue(
            "alias" in resp_lower and ("command" in resp_lower or "shell" in resp_lower),
            "Response should explain the alias command",
        )

    def test_benchmark_4_subnets_public_private(self):
        """Benchmark 4: Explain private and public subnets."""
        q = "Explain private and public subnets."
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "docs.aws.amazon.com")
        self.assertEqual(doc["url"], "https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html")

        resp_lower = res["response"].lower()
        self.assertTrue(
            "subnet" in resp_lower and ("internet gateway" in resp_lower or "nat gateway" in resp_lower or "route" in resp_lower),
            "Response should explain public vs private subnets with gateway routing",
        )

    def test_benchmark_5_docker_networking(self):
        """Benchmark 5: How does Docker networking work?"""
        q = "How does Docker networking work?"
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "docs.docker.com")
        self.assertEqual(doc["url"], "https://docs.docker.com/network/")

        resp_lower = res["response"].lower()
        self.assertTrue(
            "bridge" in resp_lower or "network" in resp_lower or "driver" in resp_lower,
            "Response should explain Docker network drivers",
        )

    def test_benchmark_6_kubernetes_version_support(self):
        """Benchmark 6: What is the latest supported Kubernetes documentation version?"""
        q = "What is the latest supported Kubernetes documentation version?"
        res = self.engine.query_online(q)

        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["source_type"], ["online", "combined"])
        self.assertGreater(len(res["online_sources"]), 0)

        doc = res["online_sources"][0]
        self.assertEqual(doc["domain"], "kubernetes.io")
        self.assertEqual(doc["url"], "https://kubernetes.io/docs/setup/release/version-skew-policy/")

        resp_lower = res["response"].lower()
        self.assertTrue(
            "kubernetes" in resp_lower and ("version" in resp_lower or "minor" in resp_lower or "release" in resp_lower),
            "Response should explain Kubernetes version skew and release support",
        )


class TestHybridSynthesizerCombinations(unittest.TestCase):
    """Validate combination logic, source type tagging, and limitation reporting."""

    def test_synthesizer_with_online_and_local(self):
        local_result = {
            "response": "Docker is a platform for running containerized applications.",
            "sources": [{"document": "Docker Overview", "source_file": "data/kb/docker.json"}],
            "is_fallback": False,
            "tag": "docker",
            "domain": "devops",
            "confidence": 0.88,
        }
        online_result = OnlineDocResult(
            title="Networking Overview - Docker Documentation",
            url="https://docs.docker.com/network/",
            domain="docs.docker.com",
            source_name="Docker Documentation",
            snippet="Bridge networks are usually used when your applications run in standalone containers.",
            success=True,
        )
        combined = HybridSynthesizer.synthesize("What is Docker networking?", local_result, online_result)
        self.assertEqual(combined["source_type"], "combined")
        self.assertIn("Official Documentation Reference", combined["response"])
        self.assertIn("https://docs.docker.com/network/", combined["response"])
        self.assertEqual(len(combined["online_sources"]), 1)

    def test_synthesizer_online_failure_limitation_explanation(self):
        local_result = {
            "response": "AWS EC2 instances run virtual machines in the cloud.",
            "sources": [],
            "is_fallback": False,
            "tag": "aws_ec2",
            "domain": "aws",
            "confidence": 0.85,
        }
        failed_online = OnlineDocResult(
            title="AWS Documentation",
            url="https://docs.aws.amazon.com/ec2",
            domain="docs.aws.amazon.com",
            source_name="AWS Documentation",
            snippet="",
            success=False,
            error_message="Network request timed out",
        )
        result = HybridSynthesizer.synthesize("What is EC2?", local_result, failed_online)
        self.assertEqual(result["source_type"], "local")
        self.assertEqual(result["online_status"], "failed")
        self.assertIn("Notice on Online Retrieval", result["response"])
        self.assertIn("Network request timed out", result["response"])


class TestFlaskOnlineEndpoints(unittest.TestCase):
    """Validate Flask web API routes for online documentation queries."""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_chat_endpoint_with_use_online_flag(self):
        """POST /chat with use_online=True returns online documentation metadata."""
        resp = self.client.post(
            "/chat",
            json={"message": "What is the Linux alias command?", "use_online": True},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("alias", data["response"].lower())
        self.assertIn(data["source_type"], ["online", "combined"])
        self.assertGreater(len(data.get("online_sources", [])), 0)

    def test_dedicated_chat_online_endpoint(self):
        """POST /chat/online returns online documentation metadata."""
        resp = self.client.post(
            "/chat/online",
            json={"message": "What is the latest AWS EC2 instance information?"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["domain"], "aws")
        self.assertIn(data["source_type"], ["online", "combined"])
        self.assertGreater(len(data.get("online_sources", [])), 0)

    def test_dedicated_online_query_endpoint(self):
        """POST /online/query returns online documentation metadata."""
        resp = self.client.post(
            "/online/query",
            json={"message": "How does Docker networking work?"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn(data["source_type"], ["online", "combined"])
        self.assertEqual(data["online_sources"][0]["domain"], "docs.docker.com")


if __name__ == "__main__":
    unittest.main()

