"""
Unit Test Suite for Smart Question Understanding Engine (Phase 2).

Verifies:
1. All target IAM question variations map to aws_iam.
2. Technical typo handling (dockr, jenkns, subnt, permision, linx).
3. Topic and domain recognition across AWS, Linux, Networking, DevOps, and Troubleshooting.
4. Natural conversation recognition (greetings, gratitude, starters, follow-ups).
5. Confidence tier handling (High, Medium, Low) and safe fallback without answer fabrication.
6. Multi-turn session context isolation during question rephrasing and follow-ups.
7. Flask API integration with domain and confidence level tracking.
8. Hardware and algorithmic comparison between Sentence Transformers and TF-IDF.
"""

import json
import os
import unittest
import sys

# Ensure cloud-support-assistant is importable
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app import app
from nlp.chatbot_engine import ChatbotEngine
from nlp.semantic_engine import SemanticSearchEngine, TechnicalNormalizer


class TestIAMQuestionVariations(unittest.TestCase):
    """
    Validate that all target IAM phrasing variations correctly identify 'aws_iam'.
    Required benchmark:
    - What is AWS IAM?
    - Explain IAM in AWS.
    - Tell me about IAM.
    - Why do we use IAM?
    - What is the purpose of IAM?
    """

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_required_iam_benchmark_variations(self):
        variations = [
            "What is AWS IAM?",
            "Explain IAM in AWS.",
            "Tell me about IAM.",
            "Why do we use IAM?",
            "What is the purpose of IAM?",
        ]
        for query in variations:
            with self.subTest(query=query):
                result = self.engine.get_response(query)
                self.assertEqual(
                    result["tag"],
                    "aws_iam",
                    f"Query {query!r} failed to match 'aws_iam'. Matched: {result['tag']}",
                )
                self.assertEqual(result["domain"], "aws")
                self.assertFalse(result["is_fallback"])
                self.assertEqual(result["confidence_level"], "high")
                self.assertGreaterEqual(result["confidence"], 0.65)
                self.assertIn("IAM", result["response"])

    def test_additional_iam_variations(self):
        additional_queries = [
            "What is IAM?",
            "what is iam in aws",
            "What does IAM do?",
            "Explain AWS IAM",
            "Can you explain IAM?",
            "tell me about aws iam",
            "why do we use aws iam",
            "what is the purpose of aws iam",
        ]
        for query in additional_queries:
            with self.subTest(query=query):
                result = self.engine.get_response(query)
                self.assertEqual(result["tag"], "aws_iam")
                self.assertEqual(result["domain"], "aws")
                self.assertFalse(result["is_fallback"])


class TestTechnicalTypoCorrection(unittest.TestCase):
    """
    Validate that common technical typos are automatically corrected and matched.
    """

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_typo_correction_docker(self):
        result = self.engine.get_response("What is dockr?")
        self.assertEqual(result["tag"], "docker")
        self.assertEqual(result["domain"], "devops")
        self.assertFalse(result["is_fallback"])

    def test_typo_correction_jenkins(self):
        result = self.engine.get_response("What is jenkns?")
        self.assertEqual(result["tag"], "jenkins")
        self.assertEqual(result["domain"], "devops")
        self.assertFalse(result["is_fallback"])

    def test_typo_correction_subnetting(self):
        result = self.engine.get_response("Explain subnt in networking")
        self.assertEqual(result["tag"], "networking_subnetting")
        self.assertEqual(result["domain"], "networking")
        self.assertFalse(result["is_fallback"])

    def test_typo_correction_permissions(self):
        result = self.engine.get_response("How does permision work in linux?")
        self.assertEqual(result["tag"], "linux_permissions")
        self.assertEqual(result["domain"], "linux")
        self.assertFalse(result["is_fallback"])


class TestDomainRecognition(unittest.TestCase):
    """
    Validate proper domain classification across all five core technical domains.
    """

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_aws_domain_questions(self):
        queries = [
            ("What is Amazon EC2?", "aws_ec2"),
            ("Explain S3 in AWS", "aws_s3"),
            ("What is AWS VPC?", "aws_vpc"),
            ("Why do we use IAM?", "aws_iam"),
        ]
        for query, expected_tag in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertEqual(res["domain"], "aws")
                self.assertFalse(res["is_fallback"])

    def test_linux_domain_questions(self):
        queries = [
            ("What are common Linux commands?", "linux_commands"),
            ("Explain chmod and linux permissions", "linux_permissions"),
            ("How to monitor processes in linux", "linux_processes"),
        ]
        for query, expected_tag in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertEqual(res["domain"], "linux")
                self.assertFalse(res["is_fallback"])

    def test_networking_domain_questions(self):
        queries = [
            ("What is an IP address?", "networking_ip"),
            ("How does DNS work?", "networking_dns"),
            ("What is TCP IP?", "networking_tcp_ip"),
            ("What is subnetting?", "networking_subnetting"),
        ]
        for query, expected_tag in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertEqual(res["domain"], "networking")
                self.assertFalse(res["is_fallback"])

    def test_devops_domain_questions(self):
        queries = [
            ("What is Docker?", "docker"),
            ("Explain Jenkins CI/CD", "jenkins"),
        ]
        for query, expected_tag in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertEqual(res["domain"], "devops")
                self.assertFalse(res["is_fallback"])

    def test_troubleshooting_domain_questions(self):
        queries = [
            ("How to troubleshoot 502 bad gateway?", "troubleshooting"),
            ("How to fix permission denied publickey error on aws ec2", "troubleshooting"),
        ]
        for query, expected_tag in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertEqual(res["domain"], "troubleshooting")
                self.assertFalse(res["is_fallback"])


class TestConfidenceTiersAndClarification(unittest.TestCase):
    """
    Validate multi-tier confidence handling (High, Medium, Low) and safe fallback.
    """

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_high_confidence_tier(self):
        res = self.engine.get_response("What is Docker?")
        self.assertEqual(res["confidence_level"], "high")
        self.assertFalse(res["is_fallback"])
        self.assertNotIn("I matched your question to", res["response"])

    def test_out_of_domain_low_confidence_fallback(self):
        res = self.engine.get_response("How do I make chocolate ice cream?")
        self.assertEqual(res["confidence_level"], "low")
        self.assertTrue(res["is_fallback"])
        self.assertEqual(res["tag"], "fallback")
        self.assertEqual(res["domain"], "general")
        # Ensure answer is not fabricated
        self.assertNotIn("chocolate", res["response"].lower())

    def test_short_unclear_input_clarification(self):
        res = self.engine.get_response("xyz123")
        self.assertEqual(res["confidence_level"], "low")
        self.assertTrue(res["is_fallback"])
        self.assertEqual(res["tag"], "clarification")
        self.assertEqual(res["domain"], "general")


class TestNaturalConversationPreservation(unittest.TestCase):
    """
    Validate that natural conversation starters, greetings, gratitude, and follow-ups
    remain fully preserved and properly tagged as 'conversational'.
    """

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_conversation_starters(self):
        starters = [
            ("I have one doubt.", "Sure! Go ahead. What's your doubt?"),
            ("I have a question.", "Of course! What's your question?"),
            ("Can I ask you something?", "Absolutely! Ask me anything."),
            ("I need your help.", "Sure! Tell me what you need help with."),
        ]
        for query, expected_response in starters:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertEqual(res["response"], expected_response)
                self.assertEqual(res["domain"], "conversational")
                self.assertFalse(res["is_fallback"])

    def test_multi_turn_followup_with_session(self):
        session_id = "test_phase2_session"
        # Turn 1: Ask about EC2
        res1 = self.engine.get_response("What is Amazon EC2?", session_id=session_id)
        self.assertEqual(res1["tag"], "aws_ec2")
        self.assertEqual(res1["domain"], "aws")

        # Turn 2: Follow-up asking for an example
        res2 = self.engine.get_response("Give an example.", session_id=session_id)
        self.assertEqual(res2["tag"], "aws_ec2")
        self.assertIn("Ubuntu", res2["response"])
        self.assertFalse(res2["is_fallback"])

        # Turn 3: Follow-up asking why
        res3 = self.engine.get_response("Why do we use it?", session_id=session_id)
        self.assertEqual(res3["tag"], "aws_ec2")
        self.assertIn("Scalability", res3["response"])
        self.assertFalse(res3["is_fallback"])


class TestFlaskAPISmartUnderstanding(unittest.TestCase):
    """
    Validate Flask API endpoint /chat returns domain and confidence metadata.
    """

    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    def test_api_iam_question_understanding(self):
        payload = {"message": "Why do we use IAM?", "session_id": "api_test_sess"}
        response = self.client.post("/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["tag"], "aws_iam")
        self.assertEqual(data["domain"], "aws")
        self.assertEqual(data["confidence_level"], "high")
        self.assertFalse(data["is_fallback"])

    def test_api_docker_typo_understanding(self):
        payload = {"message": "What is dockr?", "session_id": "api_test_sess"}
        response = self.client.post("/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["tag"], "docker")
        self.assertEqual(data["domain"], "devops")
        self.assertFalse(data["is_fallback"])


class TestDualEngineComparison(unittest.TestCase):
    """
    Validate that evaluate_engines_comparison provides valid metrics for 8 GB RAM.
    """

    def test_engine_comparison_metrics(self):
        comparison = SemanticSearchEngine.evaluate_engines_comparison()
        self.assertIn("sentence_transformers", comparison)
        self.assertIn("lightweight_tfidf", comparison)

        st = comparison["sentence_transformers"]
        tfidf = comparison["lightweight_tfidf"]

        self.assertEqual(st["model_name"], "sentence-transformers/all-MiniLM-L6-v2")
        self.assertEqual(st["parameters"], "22.7M")
        self.assertEqual(st["disk_size_mb"], 80.0)
        self.assertEqual(st["ram_usage_mb"], 120.0)

        self.assertEqual(tfidf["ram_usage_mb"], 0.0)
        self.assertLess(tfidf["cpu_latency_ms"], 5.0)


if __name__ == "__main__":
    unittest.main()

