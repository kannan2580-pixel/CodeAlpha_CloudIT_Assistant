"""
Comprehensive Unit & Integration Test Suite for Phase 3 Complete Technical Knowledge Base.

Validates:
1. Knowledge Base Directory Structure and Multi-domain File Organization.
2. Complete Topic Schema Compliance:
   - tag, domain, topic_name, definition, detailed_explanation, how_it_works,
     practical_example, real_world_use_case, related_concepts, interview_questions,
     troubleshooting_guidance, difficulty_level, patterns, responses.
3. Domain Coverage Targets:
   - AWS Cloud (>= 24 topics)
   - Linux Administration (>= 18 topics)
   - Computer Networking (>= 18 topics)
   - DevOps Engineering (>= 17 topics)
   - Real-World Troubleshooting (>= 16 scenarios)
4. Beginner, Intermediate, and Advanced Multi-Level Explanations.
5. Natural Question Retrieval across all 5 Technical Domains.
6. Multi-turn Follow-up Conversations on newly introduced topics.
"""

import os
import sys
import unittest
from typing import Any, Dict, List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from nlp.chatbot_engine import ChatbotEngine
from nlp.knowledge_loader import KnowledgeLoader


class TestKnowledgeBaseStructureAndSchema(unittest.TestCase):
    """Verify JSON structure, complete metadata schemas, and topic coverage counts."""

    @classmethod
    def setUpClass(cls):
        cls.current_dir = os.path.dirname(os.path.abspath(__file__))
        cls.project_root = os.path.dirname(cls.current_dir)
        cls.loader = KnowledgeLoader(cls.project_root)
        cls.loader.load_all()

    def test_total_topic_count_meets_target(self):
        """Ensure total structured topics meet or exceed the Phase 3 requirement (>= 89 topics)."""
        total_topics = len(self.loader.topics)
        self.assertGreaterEqual(
            total_topics,
            89,
            f"Expected at least 89 structured topics, found {total_topics}",
        )

    def test_aws_domain_coverage(self):
        """Verify Domain 1: AWS Cloud Computing contains at least 24 topics."""
        aws_topics = self.loader.get_topics_by_domain("aws")
        self.assertGreaterEqual(
            len(aws_topics),
            24,
            f"Expected >= 24 AWS topics, found {len(aws_topics)}",
        )

    def test_linux_domain_coverage(self):
        """Verify Domain 2: Linux Administration contains at least 18 topics."""
        linux_topics = self.loader.get_topics_by_domain("linux")
        self.assertGreaterEqual(
            len(linux_topics),
            18,
            f"Expected >= 18 Linux topics, found {len(linux_topics)}",
        )

    def test_networking_domain_coverage(self):
        """Verify Domain 3: Computer Networking contains at least 18 topics."""
        net_topics = self.loader.get_topics_by_domain("networking")
        self.assertGreaterEqual(
            len(net_topics),
            18,
            f"Expected >= 18 Networking topics, found {len(net_topics)}",
        )

    def test_devops_domain_coverage(self):
        """Verify Domain 4: DevOps Engineering contains at least 17 topics."""
        devops_topics = self.loader.get_topics_by_domain("devops")
        self.assertGreaterEqual(
            len(devops_topics),
            17,
            f"Expected >= 17 DevOps topics, found {len(devops_topics)}",
        )

    def test_troubleshooting_domain_coverage(self):
        """Verify Domain 5: Real-World Troubleshooting contains at least 16 scenarios."""
        tb_topics = self.loader.get_topics_by_domain("troubleshooting")
        self.assertGreaterEqual(
            len(tb_topics),
            16,
            f"Expected >= 16 Troubleshooting scenarios, found {len(tb_topics)}",
        )

    def test_topic_schema_completeness(self):
        """Every topic must satisfy all required fields with non-empty values."""
        required_fields = [
            "tag",
            "domain",
            "topic_name",
            "definition",
            "detailed_explanation",
            "how_it_works",
            "practical_example",
            "real_world_use_case",
            "related_concepts",
            "interview_questions",
            "troubleshooting_guidance",
            "difficulty_level",
            "patterns",
            "responses",
        ]

        for tag, topic in self.loader.topics.items():
            for field in required_fields:
                self.assertIn(
                    field,
                    topic,
                    f"Topic '{tag}' is missing required field '{field}'",
                )
                val = topic[field]
                if isinstance(val, (str, list)):
                    self.assertTrue(
                        len(val) > 0,
                        f"Field '{field}' in topic '{tag}' must not be empty.",
                    )

            # Validate interview_questions structure
            for q in topic["interview_questions"]:
                self.assertIn("question", q, f"Interview item in '{tag}' missing 'question'")
                self.assertIn("answer", q, f"Interview item in '{tag}' missing 'answer'")

            # Validate patterns count
            self.assertGreaterEqual(
                len(topic["patterns"]),
                5,
                f"Topic '{tag}' should have at least 5 natural question patterns",
            )


class TestMultiLevelExplanations(unittest.TestCase):
    """Test beginner, intermediate, and advanced dynamic explanation generators."""

    @classmethod
    def setUpClass(cls):
        cls.current_dir = os.path.dirname(os.path.abspath(__file__))
        cls.project_root = os.path.dirname(cls.current_dir)
        cls.loader = KnowledgeLoader(cls.project_root)
        cls.loader.load_all()

    def test_beginner_explanation_format(self):
        """Beginner overview should contain Definition and Key Takeaway."""
        explanation = self.loader.get_explanation("devops_kubernetes_fundamentals", level="beginner")
        self.assertIsNotNone(explanation)
        self.assertIn("Beginner Overview", explanation)
        self.assertIn("**Definition**:", explanation)
        self.assertIn("**Key Takeaway**:", explanation)

    def test_intermediate_explanation_format(self):
        """Intermediate overview should contain Detailed Overview and Practical Example."""
        explanation = self.loader.get_explanation("networking_osi_model", level="intermediate")
        self.assertIsNotNone(explanation)
        self.assertIn("**Detailed Overview**:", explanation)
        self.assertIn("**Practical Example / Usage**:", explanation)
        self.assertIn("**Real-World Use Case**:", explanation)

    def test_advanced_explanation_format(self):
        """Advanced deep dive should include Architecture, Troubleshooting, and Interview Question."""
        explanation = self.loader.get_explanation("aws_auto_scaling", level="advanced")
        self.assertIsNotNone(explanation)
        self.assertIn("Advanced Deep Dive", explanation)
        self.assertIn("**Architecture & How It Works**:", explanation)
        self.assertIn("**Production Example**:", explanation)
        self.assertIn("**Troubleshooting & Best Practices**:", explanation)
        self.assertIn("**Common Interview Question**:", explanation)


class TestChatbotEngineKnowledgeRetrieval(unittest.TestCase):
    """Test natural query matching across all 5 technical domains."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_domain_1_aws_retrieval(self):
        """Verify queries correctly map to Domain 1 (AWS) topics."""
        test_queries = [
            ("What is an AWS availability zone?", "aws"),
            ("How does AWS auto scaling work?", "aws"),
            ("Explain Route 53 DNS in AWS", "aws"),
            ("What is AWS Lambda serverless?", "aws"),
        ]
        for query, expected_domain in test_queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertFalse(res["is_fallback"])
                self.assertEqual(res["domain"], expected_domain)
                self.assertIn(res["confidence_level"], ["high", "medium"])

    def test_domain_2_linux_retrieval(self):
        """Verify queries correctly map to Domain 2 (Linux) topics."""
        test_queries = [
            ("What is the linux filesystem hierarchy?", "linux"),
            ("How does systemd work in linux?", "linux"),
            ("How to schedule a cron job in linux?", "linux"),
            ("How to write a bash script?", "linux"),
        ]
        for query, expected_domain in test_queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertFalse(res["is_fallback"])
                self.assertEqual(res["domain"], expected_domain)

    def test_domain_3_networking_retrieval(self):
        """Verify queries correctly map to Domain 3 (Networking) topics."""
        test_queries = [
            ("What are the 7 layers of OSI model?", "networking"),
            ("What is the difference between IPv4 and IPv6?", "networking"),
            ("What is a VLAN and how does it segment networks?", "networking"),
            ("What is the difference between NAT and PAT?", "networking"),
        ]
        for query, expected_domain in test_queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertFalse(res["is_fallback"])
                self.assertEqual(res["domain"], expected_domain)

    def test_domain_4_devops_retrieval(self):
        """Verify queries correctly map to Domain 4 (DevOps) topics."""
        test_queries = [
            ("What is Git branching strategy and pull request?", "devops"),
            ("What are Kubernetes pods and services?", "devops"),
            ("What is Terraform Infrastructure as Code?", "devops"),
            ("Explain blue green deployment vs canary release", "devops"),
        ]
        for query, expected_domain in test_queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertFalse(res["is_fallback"])
                self.assertEqual(res["domain"], expected_domain)

    def test_domain_5_troubleshooting_retrieval(self):
        """Verify queries correctly map to Domain 5 (Troubleshooting) topics."""
        test_queries = [
            ("How to troubleshoot EC2 SSH connection timed out?", "troubleshooting"),
            ("Why does docker container exit with code 137?", "troubleshooting"),
            ("How to fix HTTP 502 bad gateway in nginx?", "troubleshooting"),
            ("How to debug DNS resolution failure in linux?", "troubleshooting"),
        ]
        for query, expected_domain in test_queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertFalse(res["is_fallback"])
                self.assertEqual(res["domain"], expected_domain)


class TestDynamicMultiTurnFollowupsOnNewTopics(unittest.TestCase):
    """Test contextual multi-turn follow-ups dynamically generated on new modular topics."""

    def setUp(self):
        self.engine = ChatbotEngine()

    def test_kubernetes_multi_turn_followup_flow(self):
        """Validate dynamic follow-ups for a newly added DevOps topic."""
        session_id = "test-session-k8s-followup"

        # Turn 1: Primary Question
        res1 = self.engine.get_response("What is Kubernetes architecture?", session_id=session_id)
        self.assertFalse(res1["is_fallback"])
        self.assertEqual(res1["tag"], "devops_kubernetes_fundamentals")

        # Turn 2: Follow-up requesting an example
        res2 = self.engine.get_response("Give me an example.", session_id=session_id)
        self.assertFalse(res2["is_fallback"])
        self.assertTrue(res2.get("is_followup"))
        self.assertIn("kubectl", res2["response"])

        # Turn 3: Follow-up requesting how it works
        res3 = self.engine.get_response("How does it work?", session_id=session_id)
        self.assertFalse(res3["is_fallback"])
        self.assertTrue(res3.get("is_followup"))
        self.assertIn("under the hood", res3["response"].lower())

    def test_network_osi_multi_turn_followup_flow(self):
        """Validate dynamic follow-ups for a newly added Networking topic."""
        session_id = "test-session-osi-followup"

        # Turn 1: Primary Question
        res1 = self.engine.get_response("Explain the OSI Model in networking", session_id=session_id)
        self.assertFalse(res1["is_fallback"])
        self.assertEqual(res1["tag"], "networking_osi_model")

        # Turn 2: Follow-up in simple words
        res2 = self.engine.get_response("Explain in simple words", session_id=session_id)
        self.assertFalse(res2["is_fallback"])
        self.assertTrue(res2.get("is_followup"))
        self.assertIn("simple words", res2["response"].lower())


if __name__ == "__main__":
    unittest.main()
