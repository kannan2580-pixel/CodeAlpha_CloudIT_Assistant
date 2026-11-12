"""
Comprehensive Unit & Integration Test Suite for Phase 4: Retrieval-Augmented Generation (RAG).

Validates:
1. DocumentLoader chunking (>= 500 semantic chunks across 93 structured topics).
2. Chunk metadata completeness (document, section, topic_tag, domain, source_file, difficulty).
3. Embedding model and VectorStore performance (< 10 ms query latency, k-NN accuracy).
4. Grounded retrieval and synthesis across required technical scenarios:
   - AWS IAM role questions (trust policies, role assumption)
   - AWS VPC questions (public vs private subnets, NAT Gateway)
   - Linux command questions (chmod, chown, file permissions)
   - Networking subnetting questions (CIDR, subnet masks)
   - Docker questions (containerization, Dockerfile)
   - Jenkins questions (declarative pipelines, CI/CD)
   - Troubleshooting scenarios:
     * EC2 SSH timeout / permission denied
     * Docker container exit code 137 (OOMKilled)
     * HTTP 502 Bad Gateway
5. Zero hallucinations & Insufficient knowledge handling for out-of-domain queries.
6. Source reference verification (valid citations pointing to existing disk files).
7. Multi-turn follow-up conversations using session context.
8. Modular LLM provider architecture (Grounded Retrieval Synthesizer, Ollama fallback, Cloud API fallback).
9. Flask API endpoints (/chat with use_rag=True, /chat/rag, /rag/query).
"""

import os
import sys
import time
import unittest
from typing import Any, Dict, List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app
from nlp.chatbot_engine import ChatbotEngine
from rag.document_loader import DocumentChunk, DocumentLoader
from rag.embeddings import LightweightSemanticEmbedding
from rag.llm_providers import CloudAPIProvider, GroundedRetrievalProvider, OllamaProvider
from rag.rag_pipeline import RAGPipeline
from rag.vector_store import LightweightVectorStore


class TestRAGDocumentLoaderAndChunking(unittest.TestCase):
    """Validate document loading, text cleaning, and semantic chunking."""

    @classmethod
    def setUpClass(cls):
        cls.loader = DocumentLoader(PROJECT_ROOT)
        cls.chunks = cls.loader.load_and_chunk_all()

    def test_total_chunk_count_exceeds_threshold(self):
        """Ensure >= 500 semantic chunks are extracted across all 93 topics and baseline intents."""
        self.assertGreaterEqual(
            len(self.chunks),
            500,
            f"Expected at least 500 chunks, found {len(self.chunks)}",
        )

    def test_chunk_metadata_completeness(self):
        """Every chunk must have all required metadata fields populated."""
        for chunk in self.chunks:
            self.assertTrue(chunk.chunk_id, "chunk_id must not be empty")
            self.assertTrue(chunk.topic_tag, "topic_tag must not be empty")
            self.assertTrue(chunk.topic_name, "topic_name must not be empty")
            self.assertTrue(chunk.domain, "domain must not be empty")
            self.assertTrue(chunk.section, "section must not be empty")
            self.assertTrue(chunk.clean_text, "clean_text must not be empty")
            self.assertTrue(chunk.source_file, "source_file must not be empty")
            # Verify file actually exists on disk
            full_path = os.path.join(PROJECT_ROOT, chunk.source_file) if not os.path.isabs(chunk.source_file) else chunk.source_file
            self.assertTrue(
                os.path.exists(full_path),
                f"Source file does not exist: {full_path}",
            )

    def test_chunk_section_diversity(self):
        """Verify presence of all major structured sections in chunk corpus."""
        sections = {c.section for c in self.chunks}
        expected_sections = {
            "Overview & Definition",
            "Architecture & How It Works",
            "Practical Examples & Commands",
            "Real-World Use Cases",
            "Troubleshooting & Best Practices",
            "Technical Interview Insights",
        }
        for sec in expected_sections:
            self.assertIn(sec, sections, f"Missing section: {sec}")


class TestRAGVectorStoreAndEmbeddings(unittest.TestCase):
    """Validate embedding generation, vector store indexing, and search latency."""

    @classmethod
    def setUpClass(cls):
        cls.loader = DocumentLoader(PROJECT_ROOT)
        cls.chunks = cls.loader.load_and_chunk_all()
        cls.embedding_model = LightweightSemanticEmbedding()
        chunk_texts = [c.clean_text for c in cls.chunks]
        cls.embedding_model.fit(chunk_texts)
        cls.embeddings = cls.embedding_model.embed_documents(chunk_texts)
        cls.vector_store = LightweightVectorStore()
        cls.vector_store.add_documents(cls.chunks, cls.embeddings)

    def test_vector_store_indexing_and_count(self):
        """Vector store must hold exact number of indexed chunks."""
        self.assertEqual(len(self.vector_store), len(self.chunks))

    def test_search_latency_under_10ms(self):
        """Similarity search over the vector store must execute in < 10 ms."""
        query_vector = self.embedding_model.embed_query("AWS IAM roles and policies")
        start = time.perf_counter()
        results = self.vector_store.similarity_search(query_vector, top_k=4)
        elapsed_ms = (time.perf_counter() - start) * 1000.0

        self.assertLess(
            elapsed_ms,
            10.0,
            f"Query latency was {elapsed_ms:.2f} ms (expected < 10 ms)",
        )
        self.assertGreater(len(results), 0)

    def test_vector_similarity_ranking_accuracy(self):
        """IAM query must rank an AWS IAM topic at the top."""
        query_vector = self.embedding_model.embed_query("IAM role trust policy and assume role")
        results = self.vector_store.similarity_search(query_vector, top_k=3)
        self.assertGreater(len(results), 0)
        top_chunk, score = results[0]
        self.assertEqual(top_chunk.domain, "aws")
        self.assertTrue(
            "iam" in top_chunk.topic_tag.lower() or "trust" in top_chunk.topic_tag.lower() or "policy" in top_chunk.topic_tag.lower(),
            f"Expected IAM related topic, got: {top_chunk.topic_tag}",
        )
        self.assertGreater(score, 0.20)


class TestRAGTechnicalScenarios(unittest.TestCase):
    """Validate grounded retrieval and accurate synthesis across all 9 required technical scenarios."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_aws_iam_role_scenario(self):
        """Scenario 1: AWS IAM role questions (trust policies, role assumption)."""
        res = self.engine.query_rag("How do IAM roles work with trust policies and assume role?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "aws")
        self.assertTrue(
            "iam" in res["tag"].lower() or "trust" in res["tag"].lower() or "policy" in res["tag"].lower(),
            f"Expected IAM related tag, got: {res['tag']}",
        )
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "trust" in resp_lower or "role" in resp_lower or "policy" in resp_lower,
            "Response should mention trust policies, roles, or policies",
        )

    def test_aws_vpc_scenario(self):
        """Scenario 2: AWS VPC questions (public vs private subnets, NAT Gateway)."""
        res = self.engine.query_rag("What is the difference between public and private subnets in AWS VPC?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "aws")
        self.assertIn("vpc", res["tag"].lower())
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "subnet" in resp_lower or "gateway" in resp_lower or "internet" in resp_lower,
            "Response should mention subnets, gateways, or routing",
        )

    def test_linux_command_scenario(self):
        """Scenario 3: Linux command questions (chmod, chown, file permissions)."""
        res = self.engine.query_rag("How to change file permissions with chmod and ownership with chown in Linux?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "linux")
        self.assertIn("permission", res["tag"].lower())
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "chmod" in resp_lower and "chown" in resp_lower,
            "Response should mention chmod and chown",
        )

    def test_networking_subnetting_scenario(self):
        """Scenario 4: Networking subnetting questions (CIDR, subnet masks, host calculation)."""
        res = self.engine.query_rag("Explain CIDR notation and subnet masks in computer networking.")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "networking")
        self.assertIn("subnet", res["tag"].lower())
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "cidr" in resp_lower or "subnet" in resp_lower or "mask" in resp_lower,
            "Response should mention CIDR, subnet, or mask",
        )

    def test_docker_containerization_scenario(self):
        """Scenario 5: Docker questions (containerization, Dockerfile, build/run)."""
        res = self.engine.query_rag("What is Docker containerization and how do Dockerfiles work?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "devops")
        self.assertTrue(
            "docker" in res["tag"].lower() or "container" in res["tag"].lower(),
            f"Expected Docker-related tag, got: {res['tag']}",
        )
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "docker" in resp_lower and ("container" in resp_lower or "image" in resp_lower),
            "Response should mention docker, containers, or images",
        )

    def test_jenkins_pipeline_scenario(self):
        """Scenario 6: Jenkins questions (declarative pipelines, CI/CD)."""
        res = self.engine.query_rag("How do Jenkins declarative pipelines automate CI/CD build and deploy?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "devops")
        self.assertTrue("jenkins" in res["tag"].lower())
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "jenkins" in resp_lower and "pipeline" in resp_lower,
            "Response should mention Jenkins and pipelines",
        )

    def test_troubleshooting_ec2_ssh_scenario(self):
        """Scenario 7A: Troubleshooting EC2 SSH timeout or permission denied."""
        res = self.engine.query_rag("How to troubleshoot EC2 SSH connection timed out on port 22?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertIn(res["domain"], ["troubleshooting", "aws"])
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "ssh" in resp_lower or "security group" in resp_lower or "port 22" in resp_lower,
            "Response should mention SSH, security group, or port 22",
        )

    def test_troubleshooting_docker_exit_137_scenario(self):
        """Scenario 7B: Troubleshooting Docker container exiting with code 137 (OOMKilled)."""
        res = self.engine.query_rag("How to troubleshoot Docker container exited with code 137?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertEqual(res["tag"], "troubleshoot_docker_container_not_starting")
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "137" in resp_lower or "oom" in resp_lower or "memory" in resp_lower,
            "Response should mention exit 137, OOM, or memory",
        )

    def test_troubleshooting_http_502_scenario(self):
        """Scenario 7C: Troubleshooting HTTP 502 Bad Gateway error."""
        res = self.engine.query_rag("How to troubleshoot HTTP 502 Bad Gateway error with Nginx?")
        self.assertFalse(res["is_fallback"])
        self.assertTrue(res["is_grounded"])
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertEqual(res["tag"], "troubleshoot_http_502_503_errors")
        self.assertGreater(len(res["sources"]), 0)

        resp_lower = res["response"].lower()
        self.assertTrue(
            "502" in resp_lower or "gateway" in resp_lower or "nginx" in resp_lower or "upstream" in resp_lower,
            "Response should mention 502, gateway, nginx, or upstream",
        )


class TestRAGZeroHallucinationAndInsufficientKnowledge(unittest.TestCase):
    """Validate that out-of-domain queries gracefully trigger insufficient knowledge without hallucinating."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_cooking_recipe_no_hallucination(self):
        """Out-of-domain recipe query must return insufficient knowledge disclaimer."""
        res = self.engine.query_rag("How do I bake a chocolate cake at home?")
        self.assertTrue(res["is_fallback"])
        self.assertEqual(res["tag"], "insufficient_knowledge")
        self.assertEqual(len(res["sources"]), 0)
        self.assertIn("do not have sufficient documentation", res["response"])

    def test_geography_question_no_hallucination(self):
        """Out-of-domain geography query must return insufficient knowledge disclaimer."""
        res = self.engine.query_rag("What is the capital city of Australia?")
        self.assertTrue(res["is_fallback"])
        self.assertEqual(res["tag"], "insufficient_knowledge")
        self.assertEqual(len(res["sources"]), 0)
        self.assertIn("do not have sufficient documentation", res["response"])


class TestRAGSourceReferenceIntegrity(unittest.TestCase):
    """Validate that every grounded response contains verifiable source references."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_source_references_format_and_file_existence(self):
        queries = [
            "What is AWS EC2?",
            "Explain Linux systemd services",
            "What is the difference between TCP and UDP?",
            "What is Kubernetes architecture?",
            "How to troubleshoot high CPU utilization?",
        ]
        for q in queries:
            with self.subTest(query=q):
                res = self.engine.query_rag(q)
                self.assertFalse(res["is_fallback"])
                self.assertGreater(len(res["sources"]), 0)
                for src in res["sources"]:
                    self.assertIn("document", src)
                    self.assertIn("section", src)
                    self.assertIn("source_file", src)
                    full_path = os.path.join(PROJECT_ROOT, src["source_file"]) if not os.path.isabs(src["source_file"]) else src["source_file"]
                    self.assertTrue(
                        os.path.exists(full_path),
                        f"Cited source file does not exist on disk: {full_path}",
                    )


class TestRAGMultiTurnFollowups(unittest.TestCase):
    """Validate multi-turn follow-up conversations using session context."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_session_multi_turn_ec2_flow(self):
        sess_id = "rag_test_session_ec2"
        # Turn 1: Primary query
        r1 = self.engine.query_rag("What is Amazon EC2?", session_id=sess_id)
        self.assertFalse(r1["is_fallback"])
        self.assertEqual(r1["tag"], "aws_ec2")

        # Turn 2: Follow-up asking for practical example
        r2 = self.engine.query_rag("Give an example.", session_id=sess_id)
        self.assertFalse(r2["is_fallback"])
        self.assertTrue(
            "ssh" in r2["response"].lower() or "ec2" in r2["response"].lower() or "instance" in r2["response"].lower(),
            "Follow-up response should stay grounded in EC2 topic context",
        )

    def test_session_multi_turn_docker_flow(self):
        sess_id = "rag_test_session_docker"
        # Turn 1: Primary query
        r1 = self.engine.query_rag("What is Docker?", session_id=sess_id)
        self.assertFalse(r1["is_fallback"])
        self.assertTrue(
            "docker" in r1["tag"].lower() or "container" in r1["tag"].lower(),
            f"Expected Docker-related tag, got: {r1['tag']}",
        )

        # Turn 2: Follow-up asking for how it works
        r2 = self.engine.query_rag("How does it work?", session_id=sess_id)
        self.assertFalse(r2["is_fallback"])
        self.assertTrue(
            "container" in r2["response"].lower() or "image" in r2["response"].lower() or "docker" in r2["response"].lower(),
            "Follow-up response should stay grounded in Docker topic context",
        )


class TestRAGModularLLMProviders(unittest.TestCase):
    """Validate LLM provider abstraction and fallback behavior."""

    def test_grounded_retrieval_provider_default(self):
        """Default provider is GroundedRetrievalProvider running 100% offline."""
        provider = GroundedRetrievalProvider()
        info = provider.get_info()
        self.assertIn("grounded_retrieval", info["provider"])
        self.assertEqual(info["model"], "local_grounded_synthesis_engine")
        self.assertTrue(provider.is_available())

    def test_ollama_provider_fallback_when_offline(self):
        """OllamaProvider gracefully indicates unavailable when local daemon is not running."""
        # Point to an unused local port to simulate offline Ollama daemon
        provider = OllamaProvider(host="http://127.0.0.1:59999", model_name="llama3.2:1b")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("offline", resp.text.lower())

    def test_cloud_api_provider_fallback_when_unconfigured(self):
        """CloudAPIProvider gracefully indicates unconfigured when API key is missing."""
        provider = CloudAPIProvider(provider="openai", api_key="")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("unconfigured", resp.text.lower())


class TestRAGFlaskEndpoints(unittest.TestCase):
    """Validate Flask web API routes for RAG queries."""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_post_chat_with_use_rag_flag(self):
        """POST /chat with use_rag=True returns grounded response with sources."""
        resp = self.client.post(
            "/chat",
            json={"message": "What is AWS IAM?", "use_rag": True},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["tag"], "aws_iam")
        self.assertEqual(data["domain"], "aws")
        self.assertTrue(data["is_grounded"])
        self.assertGreater(len(data["sources"]), 0)

    def test_post_chat_rag_dedicated_endpoint(self):
        """POST /chat/rag returns grounded response with sources."""
        resp = self.client.post(
            "/chat/rag",
            json={"message": "What is Docker?"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(
            "docker" in data["tag"].lower() or "container" in data["tag"].lower(),
            f"Expected Docker-related tag, got: {data['tag']}",
        )
        self.assertEqual(data["domain"], "devops")
        self.assertTrue(data["is_grounded"])
        self.assertGreater(len(data["sources"]), 0)

    def test_post_rag_query_dedicated_endpoint(self):
        """POST /rag/query returns grounded response with sources."""
        resp = self.client.post(
            "/rag/query",
            json={"message": "How to fix HTTP 502 Bad Gateway?"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["tag"], "troubleshoot_http_502_503_errors")
        self.assertEqual(data["domain"], "troubleshooting")
        self.assertTrue(data["is_grounded"])
        self.assertGreater(len(data["sources"]), 0)


if __name__ == "__main__":
    unittest.main()
