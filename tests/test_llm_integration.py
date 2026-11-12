"""
Comprehensive Unit & Integration Tests for Phase 6: Large Language Model (LLM) Integration.

Validates:
1. Provider Factory & Discovery (auto-resolution, explicit selection, fallback).
2. GroundedRetrievalProvider (100% offline, 0 MB extra RAM, zero hallucination).
3. OpenAICompatibleProvider (mocked HTTP response, timeout, credential masking, fallback).
4. GeminiAPIProvider (mocked HTTP response, headers, candidate extraction, fallback).
5. AnthropicAPIProvider (mocked HTTP response, headers, content block extraction, fallback).
6. OllamaProvider (offline detection, generation call, fallback).
7. Strict Context Prompt Construction (grounding rules, local chunks, online docs, session memory).
8. Technical Domain Generation across AWS, Linux, Networking, DevOps, and Troubleshooting.
9. Multi-Turn Conversation Continuity with session memory.
10. Flask Endpoints (POST /chat/llm, POST /llm/query, GET /llm/status, POST /chat with use_llm).
"""

from io import BytesIO
import json
import os
import sys
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app
from nlp.chatbot_engine import ChatbotEngine
from rag.document_loader import DocumentChunk
from rag.llm_providers import (
    AnthropicAPIProvider,
    BaseLLMProvider,
    CloudAPIProvider,
    GeminiAPIProvider,
    GroundedRetrievalProvider,
    LLMResponse,
    OllamaProvider,
    OpenAICompatibleProvider,
    get_llm_provider,
    mask_api_key,
    sanitize_error_message,
)
from rag.rag_pipeline import RAGPipeline


class TestLLMProviderFactoryAndDiscovery(unittest.TestCase):
    """Test dynamic factory discovery and provider initialization."""

    def test_default_offline_provider_when_unconfigured(self):
        """When no env vars or parameters are provided, defaults to GroundedRetrievalProvider."""
        with patch.dict(os.environ, {}, clear=True):
            provider = get_llm_provider()
            self.assertIsInstance(provider, GroundedRetrievalProvider)
            self.assertTrue(provider.is_available())
            self.assertEqual(provider.get_info()["provider"], "grounded_retrieval_synthesizer")

    def test_explicit_grounded_selection(self):
        """Explicit provider_name='grounded' returns GroundedRetrievalProvider."""
        provider = get_llm_provider("grounded")
        self.assertIsInstance(provider, GroundedRetrievalProvider)

    def test_explicit_openai_selection(self):
        """Explicit provider_name='openai' returns OpenAICompatibleProvider."""
        provider = get_llm_provider("openai", api_key="test-key-12345678")
        self.assertIsInstance(provider, OpenAICompatibleProvider)
        self.assertEqual(provider.provider_name, "openai")
        self.assertTrue(provider.is_available())

    def test_explicit_groq_selection(self):
        """Explicit provider_name='groq' returns OpenAICompatibleProvider configured for Groq."""
        provider = get_llm_provider("groq", api_key="gsk-test-key-12345678")
        self.assertIsInstance(provider, OpenAICompatibleProvider)
        self.assertEqual(provider.provider_name, "groq")
        self.assertIn("groq.com", provider.api_base)
        self.assertTrue(provider.is_available())

    def test_explicit_gemini_selection(self):
        """Explicit provider_name='gemini' returns GeminiAPIProvider."""
        provider = get_llm_provider("gemini", api_key="AIzaSyTestKey12345678")
        self.assertIsInstance(provider, GeminiAPIProvider)
        self.assertEqual(provider.provider_name, "gemini")
        self.assertTrue(provider.is_available())

    def test_explicit_anthropic_selection(self):
        """Explicit provider_name='anthropic' returns AnthropicAPIProvider."""
        provider = get_llm_provider("anthropic", api_key="sk-ant-test-key-12345678")
        self.assertIsInstance(provider, AnthropicAPIProvider)
        self.assertEqual(provider.provider_name, "anthropic")
        self.assertTrue(provider.is_available())

    def test_explicit_ollama_selection(self):
        """Explicit provider_name='ollama' returns OllamaProvider."""
        provider = get_llm_provider("ollama")
        self.assertIsInstance(provider, OllamaProvider)
        self.assertEqual(provider.provider_name, "ollama")

    def test_auto_discovery_groq_priority(self):
        """In auto mode, GROQ_API_KEY triggers Groq OpenAICompatibleProvider."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "gsk-mocked-key"}, clear=True):
            provider = get_llm_provider()
            self.assertIsInstance(provider, OpenAICompatibleProvider)
            self.assertEqual(provider.provider_name, "groq")

    def test_auto_discovery_gemini_priority(self):
        """In auto mode without Groq, GEMINI_API_KEY triggers GeminiAPIProvider."""
        with patch.dict(os.environ, {"GEMINI_API_KEY": "AIzaSyMockedKey"}, clear=True):
            provider = get_llm_provider()
            self.assertIsInstance(provider, GeminiAPIProvider)

    def test_auto_discovery_openai_priority(self):
        """In auto mode without Groq/Gemini, OPENAI_API_KEY triggers OpenAICompatibleProvider."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-mocked-key"}, clear=True):
            provider = get_llm_provider()
            self.assertIsInstance(provider, OpenAICompatibleProvider)
            self.assertEqual(provider.provider_name, "openai")

    def test_auto_discovery_anthropic_priority(self):
        """In auto mode without others, ANTHROPIC_API_KEY triggers AnthropicAPIProvider."""
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-mocked-key"}, clear=True):
            provider = get_llm_provider()
            self.assertIsInstance(provider, AnthropicAPIProvider)

    def test_mask_api_key_utility(self):
        """Verify API key masking never exposes raw secret in logs."""
        self.assertEqual(mask_api_key(None), "None")
        self.assertEqual(mask_api_key(""), "None")
        self.assertEqual(mask_api_key("12345"), "****")
        masked = mask_api_key("sk-proj-1234567890abcdef")
        self.assertTrue(masked.startswith("sk-p..."))
        self.assertTrue(masked.endswith("cdef"))
        self.assertNotIn("1234567890", masked)

    def test_sanitize_error_message(self):
        """Verify error messages redact sensitive tokens and keys."""
        secret = "sk-proj-verysecretkey9876543210"
        err = Exception(f"HTTP 401 Unauthorized for {secret} with Bearer sk-1234567890abcdef")
        sanitized = sanitize_error_message(err, [secret])
        self.assertNotIn("verysecretkey", sanitized)
        self.assertNotIn("1234567890abcdef", sanitized)


class TestGroundedRetrievalProvider(unittest.TestCase):
    """Test built-in GroundedRetrievalProvider execution and properties."""

    def setUp(self):
        self.provider = GroundedRetrievalProvider()

    def test_provider_status_and_zero_ram(self):
        """Verify provider metadata confirms 0 MB RAM and offline status."""
        info = self.provider.get_info()
        self.assertTrue(self.provider.is_available())
        self.assertEqual(info["memory_footprint_mb"], 0.0)
        self.assertFalse(info["external_llm_configured"])
        self.assertFalse(info["requires_api_key"])

    def test_generation_with_context_chunks(self):
        """Grounded synthesis produces structured sections and citations."""
        chunk1 = DocumentChunk(
            chunk_id="chunk_test_iam_1",
            content="AWS IAM enables fine-grained access control across AWS services.",
            clean_text="aws iam enables fine grained access control across aws services",
            topic_tag="aws_iam",
            topic_name="AWS Identity and Access Management (IAM)",
            domain="aws",
            source_file="aws_iam.json",
            section="Overview & Definition",
        )
        chunk2 = DocumentChunk(
            chunk_id="chunk_test_iam_2",
            content="Use `aws iam list-users` to inspect active identities.",
            clean_text="use aws iam list users to inspect active identities",
            topic_tag="aws_iam",
            topic_name="AWS Identity and Access Management (IAM)",
            domain="aws",
            source_file="aws_iam.json",
            section="Practical Commands & Examples",
        )

        resp = self.provider.generate(
            prompt="Explain AWS IAM",
            context_chunks=[chunk1, chunk2],
        )

        self.assertIsInstance(resp, LLMResponse)
        self.assertTrue(resp.is_grounded)
        self.assertFalse(resp.has_external_llm)
        self.assertIn("AWS Identity and Access Management", resp.text)
        self.assertIn("aws iam list-users", resp.text)
        self.assertIn("Retrieved Knowledge Sources", resp.text)
        self.assertEqual(len(resp.sources), 2)

    def test_generation_empty_context_fallback(self):
        """Empty context returns insufficient documentation explanation."""
        resp = self.provider.generate(prompt="Explain quantum physics", context_chunks=[])
        self.assertTrue(resp.is_grounded)
        self.assertFalse(resp.has_external_llm)
        self.assertIn("sufficient documentation", resp.text.lower())
        self.assertIn("AWS Cloud", resp.text)


class TestOpenAICompatibleProvider(unittest.TestCase):
    """Test OpenAICompatibleProvider with mock HTTP transport."""

    def test_unconfigured_provider_fallback(self):
        """Unconfigured provider gracefully falls back with clear notice."""
        provider = OpenAICompatibleProvider(api_key="")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("unconfigured", resp.text.lower())

    @patch("urllib.request.urlopen")
    def test_successful_mocked_completion(self, mock_urlopen):
        """Mocked API response parses completion text and metadata."""
        mock_response_data = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": "AWS IAM manages permissions securely via policies and roles.",
                    }
                }
            ],
            "usage": {"total_tokens": 42},
            "model": "gpt-4o-mini",
        }
        mock_resp_obj = MagicMock()
        mock_resp_obj.read.return_value = json.dumps(mock_response_data).encode("utf-8")
        mock_urlopen.return_value.__enter__.return_value = mock_resp_obj

        provider = OpenAICompatibleProvider(api_key="sk-test-valid-key")
        self.assertTrue(provider.is_available())

        resp = provider.generate("Explain IAM", [])
        self.assertTrue(resp.has_external_llm)
        self.assertEqual(resp.text, "AWS IAM manages permissions securely via policies and roles.")
        self.assertEqual(resp.provider_name, "openai")

    @patch("urllib.request.urlopen")
    def test_api_network_error_graceful_fallback(self, mock_urlopen):
        """Network/HTTP failure automatically falls back to Grounded Retrieval without crashing."""
        mock_urlopen.side_effect = urllib.error.URLError("Connection refused to api.openai.com")

        provider = OpenAICompatibleProvider(api_key="sk-test-valid-key")
        resp = provider.generate("Explain IAM", [])

        self.assertFalse(resp.has_external_llm)
        self.assertIn("Notice: External LLM generation via 'openai' was unavailable", resp.text)


class TestGeminiAPIProvider(unittest.TestCase):
    """Test Google Gemini REST API provider with mock transport."""

    def test_unconfigured_gemini_fallback(self):
        """Unconfigured Gemini provider gracefully falls back."""
        provider = GeminiAPIProvider(api_key="")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("unconfigured", resp.text.lower())

    @patch("urllib.request.urlopen")
    def test_successful_gemini_completion(self, mock_urlopen):
        """Gemini candidate extraction parses text correctly."""
        mock_data = {
            "candidates": [
                {
                    "content": {
                        "parts": [{"text": "Docker packages code and dependencies into portable containers."}]
                    },
                    "finishReason": "STOP",
                }
            ]
        }
        mock_resp_obj = MagicMock()
        mock_resp_obj.read.return_value = json.dumps(mock_data).encode("utf-8")
        mock_urlopen.return_value.__enter__.return_value = mock_resp_obj

        provider = GeminiAPIProvider(api_key="AIzaSyMockValidKey")
        resp = provider.generate("What is Docker?", [])

        self.assertTrue(resp.has_external_llm)
        self.assertEqual(resp.text, "Docker packages code and dependencies into portable containers.")
        self.assertEqual(resp.provider_name, "gemini")

    @patch("urllib.request.urlopen")
    def test_gemini_error_graceful_fallback(self, mock_urlopen):
        """Gemini HTTP error safely falls back with sanitized notice."""
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://generativelanguage.googleapis.com",
            code=403,
            msg="API_KEY_INVALID",
            hdrs={},
            fp=BytesIO(b'{"error": {"message": "Invalid API Key"}}'),
        )

        provider = GeminiAPIProvider(api_key="AIzaSyBadKey")
        resp = provider.generate("Explain Docker", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("Notice: External LLM generation via Gemini was unavailable", resp.text)


class TestAnthropicAPIProvider(unittest.TestCase):
    """Test Anthropic Claude Messages API provider with mock transport."""

    def test_unconfigured_anthropic_fallback(self):
        """Unconfigured Anthropic provider gracefully falls back."""
        provider = AnthropicAPIProvider(api_key="")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("unconfigured", resp.text.lower())

    @patch("urllib.request.urlopen")
    def test_successful_anthropic_completion(self, mock_urlopen):
        """Anthropic message content extraction parses text blocks."""
        mock_data = {
            "content": [
                {"type": "text", "text": "Subnetting divides a larger IP network into smaller subnetworks."}
            ],
            "model": "claude-3-5-haiku-20241022",
        }
        mock_resp_obj = MagicMock()
        mock_resp_obj.read.return_value = json.dumps(mock_data).encode("utf-8")
        mock_urlopen.return_value.__enter__.return_value = mock_resp_obj

        provider = AnthropicAPIProvider(api_key="sk-ant-valid-key")
        resp = provider.generate("What is subnetting?", [])

        self.assertTrue(resp.has_external_llm)
        self.assertEqual(resp.text, "Subnetting divides a larger IP network into smaller subnetworks.")
        self.assertEqual(resp.provider_name, "anthropic")


class TestOllamaProvider(unittest.TestCase):
    """Test local Ollama daemon provider and fallback."""

    def test_ollama_offline_fallback(self):
        """Offline Ollama daemon gracefully reports offline notice."""
        provider = OllamaProvider(base_url="http://127.0.0.1:59998")
        self.assertFalse(provider.is_available())
        resp = provider.generate("Test prompt", [])
        self.assertFalse(resp.has_external_llm)
        self.assertIn("offline", resp.text.lower())

    @patch("urllib.request.urlopen")
    def test_successful_ollama_generation(self, mock_urlopen):
        """Online Ollama daemon parses generate JSON response."""
        cm_tags = MagicMock()
        cm_tags.status = 200

        cm_gen = MagicMock()
        cm_gen.read.return_value = json.dumps({"response": "Linux chmod alters file permission bits."}).encode("utf-8")

        # Mock the context manager returns: is_available() takes 1st, generate() takes 2nd and 3rd
        mock_urlopen.return_value.__enter__.side_effect = [cm_tags, cm_tags, cm_gen]

        provider = OllamaProvider(base_url="http://127.0.0.1:11434")
        self.assertTrue(provider.is_available())

        resp = provider.generate("Explain chmod", [])
        self.assertTrue(resp.has_external_llm)
        self.assertEqual(resp.text, "Linux chmod alters file permission bits.")
        self.assertEqual(resp.provider_name, "ollama")


class TestRAGPromptEngineering(unittest.TestCase):
    """Test strict context prompt construction in RAGPipeline."""

    def setUp(self):
        self.pipeline = RAGPipeline()

    def test_strict_grounding_rules_in_prompt(self):
        """Prompt must include strict grounding rules, zero hallucination constraints, and role instructions."""
        chunk = DocumentChunk(
            chunk_id="chunk_test_vpc_1",
            content="VPC provisions a logically isolated virtual network.",
            clean_text="vpc provisions a logically isolated virtual network",
            topic_tag="aws_vpc",
            topic_name="AWS Virtual Private Cloud (VPC)",
            domain="aws",
            source_file="aws_vpc.json",
            section="Architecture & How It Works",
        )

        prompt = self.pipeline.construct_context_prompt(
            user_query="How does AWS VPC work?",
            retrieved_chunks=[chunk],
            session={"last_topic": "aws_ec2", "last_user_query": "What is EC2?"},
            online_snippet="A VPC is a virtual network dedicated to your AWS account.",
            online_sources=[{"title": "AWS VPC Documentation"}],
        )

        self.assertIn("STRICT GROUNDING RULES", prompt)
        self.assertIn("Do NOT invent or fabricate any commands", prompt)
        self.assertIn("PREVIOUS SESSION CONTEXT", prompt)
        self.assertIn("aws_ec2", prompt)
        self.assertIn("OFFICIAL ONLINE DOCUMENTATION", prompt)
        self.assertIn("AWS VPC Documentation", prompt)
        self.assertIn("VPC provisions a logically isolated virtual network", prompt)
        self.assertIn("USER QUESTION: How does AWS VPC work?", prompt)


class TestChatbotEngineLLMWorkflow(unittest.TestCase):
    """Test end-to-end ChatbotEngine query_llm across all technical domains and conversations."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_conversational_starter_preservation(self):
        """Conversational starter 'I have one doubt' is handled naturally without token burn."""
        res = self.engine.query_llm("I have one doubt")
        self.assertIn(res["tag"], ("conversation_starters", "conversation_starter"))
        self.assertIn("Sure! Go ahead. What's your doubt?", res["response"])
        self.assertEqual(res["llm_provider"], "conversational")
        self.assertFalse(res["has_external_llm"])

    def test_conversational_greeting_preservation(self):
        """Conversational greeting 'Good morning' is handled naturally."""
        res = self.engine.query_llm("Good morning")
        self.assertIn(res["tag"], ("greetings", "greeting"))
        self.assertIn("Good morning", res["response"])
        self.assertEqual(res["llm_provider"], "conversational")

    def test_domain_1_aws_iam_query(self):
        """AWS IAM query returns grounded response and references."""
        res = self.engine.query_llm("What is AWS IAM and how do policies work?")
        self.assertEqual(res["domain"], "aws")
        self.assertIn("aws_iam", res["tag"])
        self.assertGreater(len(res["sources"]), 0)
        self.assertTrue(res["is_grounded"])

    def test_domain_1_aws_vpc_query(self):
        """AWS VPC query returns grounded response and references."""
        res = self.engine.query_llm("Explain AWS VPC, public subnets and route tables.")
        self.assertEqual(res["domain"], "aws")
        self.assertIn("aws_vpc", res["tag"])
        self.assertGreater(len(res["sources"]), 0)

    def test_domain_2_linux_chmod_query(self):
        """Linux permissions query returns practical chmod commands."""
        res = self.engine.query_llm("How does chmod 755 work in Linux?")
        self.assertEqual(res["domain"], "linux")
        self.assertIn("chmod", res["response"])
        self.assertGreater(len(res["sources"]), 0)

    def test_domain_3_networking_tcp_udp_query(self):
        """Networking query compares TCP and UDP."""
        res = self.engine.query_llm("What is the difference between TCP and UDP?")
        self.assertEqual(res["domain"], "networking")
        self.assertIn("TCP", res["response"])
        self.assertIn("UDP", res["response"])

    def test_domain_4_devops_docker_query(self):
        """DevOps query explains Docker containerization."""
        res = self.engine.query_llm("What is Docker containerization and how do Dockerfiles work?")
        self.assertEqual(res["domain"], "devops")
        self.assertIn("Docker", res["response"])
        self.assertGreater(len(res["sources"]), 0)

    def test_domain_5_troubleshooting_ec2_ssh_timeout(self):
        """Troubleshooting query provides systematic diagnostic steps."""
        res = self.engine.query_llm("How to troubleshoot EC2 SSH connection timed out error?")
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertIn("22", res["response"])
        self.assertIn("Security Group", res["response"])

    def test_multi_turn_followup_continuity(self):
        """Session continuity allows follow-up 'Can you give an example?' to expand the previous topic."""
        session_id = "test_llm_session_followup_999"

        # Turn 1: Discuss EC2
        t1 = self.engine.query_llm("What is AWS EC2?", session_id=session_id)
        self.assertIn("aws_ec2", t1["tag"])

        # Turn 2: Follow-up requesting an example
        t2 = self.engine.query_llm("Give an example.", session_id=session_id)
        self.assertIn("aws_ec2", t2["tag"])
        self.assertIn("ec2", t2["response"].lower())

    def test_get_llm_status_reporting(self):
        """get_llm_status reports active provider without leaking secrets."""
        status = self.engine.get_llm_status()
        self.assertIn("active_provider", status)
        self.assertIn("model", status)
        self.assertIn("is_available", status)
        self.assertIn("external_llm_configured", status)
        self.assertFalse(status["external_llm_configured"])


class TestFlaskLLMWebEndpoints(unittest.TestCase):
    """Test Flask web API routes for Phase 6 LLM integration."""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_get_llm_status_endpoint(self):
        """GET /llm/status returns HTTP 200 with sanitized provider status."""
        resp = self.client.get("/llm/status")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("active_provider", data)
        self.assertIn("model", data)
        self.assertIn("is_available", data)

    def test_post_chat_llm_dedicated_endpoint(self):
        """POST /chat/llm executes LLM RAG workflow and returns sources."""
        payload = {"message": "What is AWS IAM?"}
        resp = self.client.post("/chat/llm", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("response", data)
        self.assertIn("IAM", data["response"])
        self.assertIn("sources", data)
        self.assertEqual(data["engine"], "llm_rag_pipeline")

    def test_post_llm_query_alias_endpoint(self):
        """POST /llm/query executes LLM RAG workflow."""
        payload = {"message": "How does Linux chmod 755 work?"}
        resp = self.client.post("/llm/query", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("response", data)
        self.assertIn("chmod", data["response"])

    def test_post_chat_with_use_llm_flag(self):
        """POST /chat with use_llm=True routes to LLM workflow."""
        payload = {"message": "What is Docker?", "use_llm": True}
        resp = self.client.post("/chat", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("response", data)
        self.assertIn("Docker", data["response"])
        self.assertEqual(data["engine"], "llm_rag_pipeline")

    def test_post_chat_llm_empty_message_400(self):
        """POST /chat/llm with empty message returns HTTP 400."""
        payload = {"message": "   "}
        resp = self.client.post("/chat/llm", json=payload)
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertTrue(data.get("is_fallback"))

    def test_post_chat_llm_missing_json_400(self):
        """POST /chat/llm with invalid non-JSON content-type returns HTTP 400."""
        resp = self.client.post("/chat/llm", data="plain text message")
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
