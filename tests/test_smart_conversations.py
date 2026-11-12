"""
Comprehensive Test Suite for Smart Conversation Capabilities in AI Cloud & IT Support Assistant.

Tests verify:
1. Conversation starters: exact phrases, mandatory responses, and natural variations.
2. Natural greetings: hi/hello/hey, time-of-day greetings, how are you, what's up.
3. Gratitude & acknowledgements: thank you, you're welcome, appreciate it, no problem.
4. Follow-up conversation: explain more, give an example, simple words, why, how it works, difference.
5. Context awareness: multi-turn context retention, topic transitions, and avoiding confusion on unrelated queries.
6. Multi-user session isolation: concurrent sessions remain completely isolated.
7. Response improvements: response variety, concise fallbacks without full list dumping.
8. Technical accuracy & preservation: AWS, Linux, Networking, and DevOps knowledge remains fully functional.
9. Flask API integration: verifies /chat endpoint with session_id support.
"""

import os
import sys
import unittest

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app
from nlp.chatbot_engine import ChatbotEngine


class TestSmartConversationStarters(unittest.TestCase):
    """Test required conversation starters and exact expected responses."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_i_have_one_doubt(self):
        res = self.engine.get_response("I have one doubt.")
        self.assertEqual(res["response"], "Sure! Go ahead. What's your doubt?")
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_i_have_a_question(self):
        res = self.engine.get_response("I have a question.")
        self.assertEqual(res["response"], "Of course! What's your question?")
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_can_i_ask_you_something(self):
        res = self.engine.get_response("Can I ask you something?")
        self.assertEqual(res["response"], "Absolutely! Ask me anything.")
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_i_need_your_help(self):
        res = self.engine.get_response("I need your help.")
        self.assertEqual(res["response"], "Sure! Tell me what you need help with.")
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_listen(self):
        res = self.engine.get_response("Listen.")
        self.assertEqual(res["response"], "I'm listening! Go ahead, what's on your mind?")
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_are_you_there(self):
        res = self.engine.get_response("Are you there?")
        self.assertEqual(
            res["response"],
            "Yes, I'm right here and ready to help! What can I assist you with?"
        )
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_are_you_free(self):
        res = self.engine.get_response("Are you free?")
        self.assertEqual(
            res["response"],
            "Yes, I'm free and ready to help! What's on your mind?"
        )
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_tell_me_something(self):
        res = self.engine.get_response("Tell me something.")
        self.assertEqual(
            res["response"],
            "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"
        )
        self.assertEqual(res["tag"], "conversation_starters")
        self.assertFalse(res["is_fallback"])

    def test_starter_formatting_variations(self):
        queries = [
            ("i have one doubt", "Sure! Go ahead. What's your doubt?"),
            ("  I HAVE A QUESTION.  ", "Of course! What's your question?"),
            ("Can I ask you something???", "Absolutely! Ask me anything."),
            ("i need your help!", "Sure! Tell me what you need help with."),
            ("LISTEN", "I'm listening! Go ahead, what's on your mind?"),
            ("are you there", "Yes, I'm right here and ready to help! What can I assist you with?"),
        ]
        for query, expected_resp in queries:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], expected_resp)
                self.assertEqual(res["tag"], "conversation_starters")


class TestNaturalGreetingsAndGratitude(unittest.TestCase):
    """Test natural greetings, time-of-day greetings, gratitude, and response variation."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_standard_greetings(self):
        for q in ["hi", "hello", "hey", "hey there", "greetings"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "greetings")
                self.assertFalse(res["is_fallback"])

    def test_time_of_day_greetings(self):
        time_greetings = [
            ("good morning", "Good morning!"),
            ("good afternoon", "Good afternoon!"),
            ("good evening", "Good evening!"),
        ]
        for q, prefix in time_greetings:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "greetings")
                self.assertTrue(res["response"].startswith(prefix))

    def test_how_are_you_and_whats_up(self):
        for q in ["how are you", "how are you today", "what's up", "whats up"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "greetings")
                self.assertFalse(res["is_fallback"])

    def test_gratitude_responses(self):
        # Exact thank you
        res = self.engine.get_response("thank you", session_id="test_gratitude_session")
        self.assertEqual(res["response"], "You're welcome! Happy to help.")
        self.assertEqual(res["tag"], "gratitude")

        for q in ["thanks", "thank you so much", "appreciate it", "much appreciated"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "gratitude")
                self.assertFalse(res["is_fallback"])

    def test_welcome_acknowledgement(self):
        for q in ["you're welcome", "you are welcome", "no problem", "no worries", "anytime"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "gratitude")
                self.assertFalse(res["is_fallback"])

    def test_response_variation_in_session(self):
        """Verify that identical greetings or acknowledgements vary within a session."""
        session_id = "test_variation_session"
        responses = set()
        for _ in range(3):
            res = self.engine.get_response("hello", session_id=session_id)
            responses.add(res["response"])
        # Should have generated more than 1 distinct response
        self.assertGreaterEqual(len(responses), 2)


class TestFollowUpConversationsAndContext(unittest.TestCase):
    """Test follow-up questions referencing technical topics and context maintenance."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_ec2_followup_flow(self):
        session = "session_ec2_flow"
        # 1. Base technical question
        res1 = self.engine.get_response("What is Amazon EC2?", session_id=session)
        self.assertEqual(res1["tag"], "aws_ec2")
        self.assertFalse(res1["is_fallback"])

        # 2. Follow-up: Give an example
        res2 = self.engine.get_response("Give an example.", session_id=session)
        self.assertEqual(res2["tag"], "aws_ec2")
        self.assertTrue("Ubuntu" in res2["response"] or "chmod 400" in res2["response"])
        self.assertTrue(res2.get("is_followup"))

        # 3. Follow-up: Explain in simple words
        res3 = self.engine.get_response("Explain in simple words.", session_id=session)
        self.assertEqual(res3["tag"], "aws_ec2")
        self.assertTrue("simple words" in res3["response"].lower() or "renting a virtual computer" in res3["response"].lower())

        # 4. Follow-up: Why
        res4 = self.engine.get_response("Why do we use it?", session_id=session)
        self.assertEqual(res4["tag"], "aws_ec2")
        self.assertTrue("Scalability" in res4["response"] or "Expenditure" in res4["response"])

        # 5. Follow-up: What is the difference
        res5 = self.engine.get_response("What is the difference?", session_id=session)
        self.assertEqual(res5["tag"], "aws_ec2")
        self.assertTrue("Lambda" in res5["response"])

        # 6. Follow-up: Explain more
        res6 = self.engine.get_response("Explain more.", session_id=session)
        self.assertEqual(res6["tag"], "aws_ec2")
        self.assertTrue("Spot Instances" in res6["response"] or "Reserved Instances" in res6["response"])

    def test_docker_followup_flow(self):
        session = "session_docker_flow"
        res1 = self.engine.get_response("What is Docker?", session_id=session)
        self.assertEqual(res1["tag"], "docker")

        res_ex = self.engine.get_response("Can you give an example?", session_id=session)
        self.assertEqual(res_ex["tag"], "docker")
        self.assertTrue("Dockerfile" in res_ex["response"] or "docker run" in res_ex["response"])

        res_diff = self.engine.get_response("What is the difference?", session_id=session)
        self.assertEqual(res_diff["tag"], "docker")
        self.assertTrue("Virtual Machines" in res_diff["response"])

        res_how = self.engine.get_response("How does it work?", session_id=session)
        self.assertEqual(res_how["tag"], "docker")
        self.assertTrue("Namespaces" in res_how["response"] or "cgroups" in res_how["response"])

    def test_context_retention_across_conversational_turn(self):
        """Conversational pleasantries should NOT wipe out the technical context."""
        session = "session_pleasantry_retention"
        self.engine.get_response("What is AWS S3?", session_id=session)

        # Conversational turn
        res_gratitude = self.engine.get_response("Thank you!", session_id=session)
        self.assertEqual(res_gratitude["tag"], "gratitude")

        # Follow-up should still resolve to S3
        res_example = self.engine.get_response("Give an example.", session_id=session)
        self.assertEqual(res_example["tag"], "aws_s3")
        self.assertTrue("Static Website" in res_example["response"] or "bucket" in res_example["response"].lower())

    def test_topic_transition(self):
        """Asking a new technical question transitions context to the new topic."""
        session = "session_topic_transition"
        # Start on EC2
        self.engine.get_response("What is Amazon EC2?", session_id=session)

        # Ask about Jenkins
        res_jenkins = self.engine.get_response("What is Jenkins?", session_id=session)
        self.assertEqual(res_jenkins["tag"], "jenkins")

        # Follow-up should now resolve to Jenkins, NOT EC2
        res_ex = self.engine.get_response("Give an example.", session_id=session)
        self.assertEqual(res_ex["tag"], "jenkins")
        self.assertTrue("Jenkinsfile" in res_ex["response"] or "pipeline" in res_ex["response"].lower())

    def test_uncontextualized_followup_prompts_clarification(self):
        """Asking a follow-up without prior context politely prompts user to specify a topic."""
        session = "session_no_prior_context"
        res = self.engine.get_response("Give an example.", session_id=session)
        self.assertEqual(res["tag"], "followup_clarification")
        self.assertFalse(res["is_fallback"])
        self.assertTrue("Which topic would you like an example of?" in res["response"])

    def test_unrelated_questions_do_not_confuse_previous_topics(self):
        """Out-of-domain questions return fallback and do NOT emit previous topic answers."""
        session = "session_unrelated_test"
        self.engine.get_response("What is AWS EC2?", session_id=session)

        # Out-of-domain question
        res_cake = self.engine.get_response("How to make a chocolate cake?", session_id=session)
        self.assertEqual(res_cake["tag"], "fallback")
        self.assertTrue(res_cake["is_fallback"])
        # Must NOT return an EC2 answer
        self.assertFalse("EC2" in res_cake["response"])


class TestMultiUserSessionIsolation(unittest.TestCase):
    """Test concurrent multi-user session context isolation."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_multi_user_isolation(self):
        user_alice = "user_alice_123"
        user_bob = "user_bob_456"

        # Alice asks about Linux permissions
        res_a1 = self.engine.get_response("Explain chmod and linux permissions", session_id=user_alice)
        self.assertEqual(res_a1["tag"], "linux_permissions")

        # Bob asks about Networking TCP/IP
        res_b1 = self.engine.get_response("Explain TCP and UDP", session_id=user_bob)
        self.assertEqual(res_b1["tag"], "networking_tcp_ip")

        # Alice asks for an example -> should receive chmod/chown example
        res_a2 = self.engine.get_response("Give an example.", session_id=user_alice)
        self.assertEqual(res_a2["tag"], "linux_permissions")
        self.assertTrue("chmod 400" in res_a2["response"] or "chmod 755" in res_a2["response"])

        # Bob asks for an example -> should receive TCP vs UDP example
        res_b2 = self.engine.get_response("Give an example.", session_id=user_bob)
        self.assertEqual(res_b2["tag"], "networking_tcp_ip")
        self.assertTrue("HTTP/HTTPS" in res_b2["response"] or "Zoom" in res_b2["response"])


class TestTechnicalDisambiguationAndPreservation(unittest.TestCase):
    """Ensure technical questions containing conversational words are never misrouted."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_technical_queries_with_conversational_words(self):
        cases = [
            ("How to check free memory in linux?", "linux_commands"),
            ("What is free -h command in linux?", "linux_commands"),
            ("Can you help me troubleshoot permission denied publickey error on ec2?", "troubleshooting"),
            ("I need your help with 502 bad gateway", "troubleshooting"),
            ("I have a question about S3 buckets", "aws_s3"),
            ("Can I ask you something about subnets?", "networking_subnetting"),
            ("I have one doubt about IAM roles and policies", "iam_roles"),
        ]
        for query, expected_tag in cases:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertFalse(res["is_fallback"])

    def test_fallback_does_not_dump_entire_list(self):
        """Unknown queries return a concise 1-2 sentence fallback without 15 bullet points."""
        res = self.engine.get_response("What is the recipe for baking sourdough bread?")
        self.assertEqual(res["tag"], "fallback")
        self.assertTrue(res["is_fallback"])
        # Should NOT contain bullet point list with 15 topics
        self.assertFalse("• **AWS Services**:" in res["response"])
        self.assertLess(len(res["response"]), 250)


class TestFlaskAPIWithSessionId(unittest.TestCase):
    """Test Flask /chat endpoint handling of messages and session_id."""

    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    def test_api_session_context_flow(self):
        session_id = "test_flask_api_session_1"

        # 1. Ask technical question
        payload1 = {"message": "What is Docker?", "session_id": session_id}
        res1 = self.client.post("/chat", json=payload1)
        self.assertEqual(res1.status_code, 200)
        data1 = res1.get_json()
        self.assertEqual(data1["tag"], "docker")
        self.assertEqual(data1.get("session_id"), session_id)

        # 2. Ask follow-up
        payload2 = {"message": "Give an example.", "session_id": session_id}
        res2 = self.client.post("/chat", json=payload2)
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertEqual(data2["tag"], "docker")
        self.assertTrue("Dockerfile" in data2["response"] or "docker run" in data2["response"])


if __name__ == "__main__":
    unittest.main()

