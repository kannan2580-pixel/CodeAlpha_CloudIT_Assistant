"""
Comprehensive Test Suite for Conversational Intelligence in AI Cloud & IT Support Assistant.

Tests coverage:
1. Exact required conversation starters and exact expected responses.
2. Natural linguistic variations (doubts, questions, ask permission, help requests, availability, listening, tell me).
3. Capitalization, punctuation, and extra whitespace handling.
4. Greeting-prefixed conversational phrases.
5. Technical question disambiguation (never confuse conversational phrases with technical topics).
6. Preservation of existing greetings, gratitude, farewells, identity, and small talk.
7. Flask /chat endpoint integration testing.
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


class TestRequiredConversationStarters(unittest.TestCase):
    """Test exact required phrases and their mandatory responses."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_i_have_one_doubt(self):
        result = self.engine.get_response("I have one doubt.")
        self.assertEqual(result["response"], "Sure! Go ahead. What's your doubt?")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_i_have_a_question(self):
        result = self.engine.get_response("I have a question.")
        self.assertEqual(result["response"], "Of course! What's your question?")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_can_i_ask_you_something(self):
        result = self.engine.get_response("Can I ask you something?")
        self.assertEqual(result["response"], "Absolutely! Ask me anything.")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_i_need_your_help(self):
        result = self.engine.get_response("I need your help.")
        self.assertEqual(result["response"], "Sure! Tell me what you need help with.")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_can_you_help_me(self):
        result = self.engine.get_response("Can you help me?")
        self.assertEqual(result["response"], "Sure! Tell me what you need help with.")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_are_you_free(self):
        result = self.engine.get_response("Are you free?")
        self.assertEqual(result["response"], "Yes, I'm free and ready to help! What's on your mind?")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_listen(self):
        result = self.engine.get_response("Listen.")
        self.assertEqual(result["response"], "I'm listening! Go ahead, what's on your mind?")
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_tell_me_something(self):
        result = self.engine.get_response("Tell me something.")
        self.assertEqual(
            result["response"],
            "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"
        )
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])

    def test_are_you_there(self):
        result = self.engine.get_response("Are you there?")
        self.assertEqual(
            result["response"],
            "Yes, I'm right here and ready to help! What can I assist you with?"
        )
        self.assertEqual(result["tag"], "conversation_starters")
        self.assertFalse(result["is_fallback"])


class TestFormattingAndPunctuationVariations(unittest.TestCase):
    """Test resilience against punctuation, capitalization, and whitespace."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_doubt_formatting_variations(self):
        variations = [
            "I have one doubt",
            "i have one doubt",
            "I HAVE ONE DOUBT",
            "  I   have   one   doubt.  ",
            "I have one doubt??",
            "I have one doubt!",
            "i have one doubt...",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Sure! Go ahead. What's your doubt?")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_question_formatting_variations(self):
        variations = [
            "I have a question",
            "i have a question",
            "I HAVE A QUESTION!",
            "   i have a question...   ",
            "I have a question???",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Of course! What's your question?")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_ask_something_formatting_variations(self):
        variations = [
            "Can I ask you something",
            "can i ask you something",
            "CAN I ASK YOU SOMETHING?",
            "  Can   I   ask   you   something ?  ",
            "Can I ask you something????",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Absolutely! Ask me anything.")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_help_formatting_variations(self):
        variations = [
            "I need your help",
            "i need your help",
            "I NEED YOUR HELP!",
            "   I   need   your   help .  ",
            "Can you help me",
            "can you help me",
            "CAN YOU HELP ME??",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Sure! Tell me what you need help with.")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_free_formatting_variations(self):
        variations = [
            "are you free",
            "ARE YOU FREE?",
            "  are   you   free  ??  ",
            "Are you free.",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Yes, I'm free and ready to help! What's on your mind?")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_listen_formatting_variations(self):
        variations = [
            "listen",
            "LISTEN!",
            "Listen...",
            "  listen   ",
            "Listen to me.",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "I'm listening! Go ahead, what's on your mind?")
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])

    def test_tell_me_formatting_variations(self):
        variations = [
            "tell me something",
            "TELL ME SOMETHING",
            "Tell me something!",
            "   tell   me   something   ...   ",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(
                    res["response"],
                    "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"
                )
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])


class TestNaturalLinguisticVariations(unittest.TestCase):
    """Test natural linguistic variations for each conversation starter type."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_doubt_linguistic_variations(self):
        variations = [
            "I have a doubt",
            "i have a doubt.",
            "I have doubts",
            "I have some doubts",
            "One doubt",
            "A doubt",
            "Got a doubt",
            "Have a doubt",
            "I have a small doubt",
            "I have one small doubt",
            "I have a quick doubt",
            "Quick doubt",
            "Can I ask a doubt",
            "Can I clear a doubt",
            "Clear my doubt",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Sure! Go ahead. What's your doubt?")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_question_linguistic_variations(self):
        variations = [
            "I have one question",
            "I have questions",
            "I have some questions",
            "I have a quick question",
            "Quick question",
            "Got a question",
            "Have a question",
            "One question",
            "A question",
            "Just a question",
            "I have a query",
            "I have one query",
            "Quick query",
            "Got a query",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Of course! What's your question?")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_ask_something_linguistic_variations(self):
        variations = [
            "Can I ask something?",
            "May I ask you something?",
            "May I ask something?",
            "Could I ask you something?",
            "Could I ask something?",
            "Can I ask one thing?",
            "Can I ask you one thing?",
            "Can I ask?",
            "May I ask?",
            "I want to ask you something",
            "I want to ask something",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Absolutely! Ask me anything.")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_help_linguistic_variations(self):
        variations = [
            "I need help",
            "I need some help",
            "Need your help",
            "Need help",
            "I need assistance",
            "Can you help?",
            "Could you help me?",
            "Can you please help me?",
            "Can you help me out?",
            "Help me please",
            "Please help me",
            "Help me",
            "Can you assist me",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Sure! Tell me what you need help with.")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_free_linguistic_variations(self):
        variations = [
            "Are you free now?",
            "Are you free right now?",
            "Are you free today?",
            "Are you free to talk?",
            "Are you free to help?",
            "You free?",
            "You free right now?",
            "Are you available?",
            "Are you available now?",
            "Are you available right now?",
            "You available?",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "Yes, I'm free and ready to help! What's on your mind?")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_listen_linguistic_variations(self):
        variations = [
            "Listen to me",
            "Hey listen",
            "Listen please",
            "Please listen",
            "Please listen to me",
            "Listen up",
            "Just listen",
            "Are you listening?",
            "Are you listening to me?",
            "Can you listen?",
            "Can you listen to me?",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], "I'm listening! Go ahead, what's on your mind?")
                self.assertEqual(res["tag"], "conversation_starters")

    def test_tell_me_linguistic_variations(self):
        variations = [
            "Tell me something new",
            "Tell me something interesting",
            "Tell me something cool",
            "Tell me anything",
            "Say something",
            "Say something to me",
            "Talk to me",
        ]
        for query in variations:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(
                    res["response"],
                    "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"
                )
                self.assertEqual(res["tag"], "conversation_starters")


class TestGreetingPrefixedStarters(unittest.TestCase):
    """Test conversation starters that are prepended with conversational greetings."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_prefixed_phrases(self):
        test_cases = [
            ("Hi, I have one doubt.", "Sure! Go ahead. What's your doubt?"),
            ("Hello! I have a question.", "Of course! What's your question?"),
            ("Hey! Can I ask you something?", "Absolutely! Ask me anything."),
            ("Good morning, I need your help.", "Sure! Tell me what you need help with."),
            ("Hello assistant, are you free?", "Yes, I'm free and ready to help! What's on your mind?"),
            ("Hey, listen!", "I'm listening! Go ahead, what's on your mind?"),
            ("Hi assistant, tell me something.", "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"),
            ("Hello! Can you help me?", "Sure! Tell me what you need help with."),
            ("Hey there, I have a doubt", "Sure! Go ahead. What's your doubt?"),
            ("Good afternoon, I have a question", "Of course! What's your question?"),
        ]
        for query, expected_resp in test_cases:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["response"], expected_resp)
                self.assertEqual(res["tag"], "conversation_starters")
                self.assertFalse(res["is_fallback"])


class TestNoTechnicalConfusion(unittest.TestCase):
    """Ensure technical questions are never confused with conversation starters."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_technical_queries_not_confused(self):
        tech_cases = [
            ("What is Amazon EC2?", "aws_ec2"),
            ("Tell me about AWS EC2", "aws_ec2"),
            ("Tell me about docker containers", "docker"),
            ("I have a question about S3 buckets", "aws_s3"),
            ("I have one doubt about IAM roles and policies", "iam_roles"),
            ("Can I ask you something about subnets?", "networking_subnetting"),
            ("Can you help me troubleshoot permission denied publickey error on ec2?", "troubleshooting"),
            ("I need your help with 502 bad gateway", "troubleshooting"),
            ("What is free -h command in linux?", "linux_commands"),
            ("How to check free memory in linux?", "linux_commands"),
            ("Explain chmod and linux permissions", "linux_permissions"),
            ("What is the difference between TCP and UDP?", "networking_tcp_ip"),
            ("What is an IAM user in AWS?", "iam_users"),
            ("What is AWS VPC?", "aws_vpc"),
            ("What is Jenkins CI CD pipeline?", "jenkins"),
        ]
        for query, expected_tag in tech_cases:
            with self.subTest(query=query):
                res = self.engine.get_response(query)
                self.assertEqual(res["tag"], expected_tag)
                self.assertFalse(res["is_fallback"])
                self.assertNotEqual(res["tag"], "conversation_starters")


class TestPreservedConversationalIntents(unittest.TestCase):
    """Ensure existing greetings, gratitude, farewells, identity, and small talk remain intact."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_greetings(self):
        for q in ["hi", "hello", "good morning", "how are you", "what's up"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "greetings")
                self.assertFalse(res["is_fallback"])

    def test_gratitude(self):
        res_thank = self.engine.get_response("thank you")
        self.assertEqual(res_thank["tag"], "gratitude")
        self.assertEqual(res_thank["response"], "You're welcome! Happy to help.")

        for q in ["thanks", "thank you so much", "appreciate it"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "gratitude")
                self.assertFalse(res["is_fallback"])

        for q in ["you're welcome", "you are welcome", "no problem"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "gratitude")
                self.assertFalse(res["is_fallback"])

    def test_farewells(self):
        for q in ["bye", "goodbye", "see you later", "talk to you later"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "farewells")
                self.assertFalse(res["is_fallback"])

    def test_identity_and_basic_conversations(self):
        for q in ["who are you", "what can you do", "introduce yourself", "what topics do you support"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "basic_conversations")
                self.assertFalse(res["is_fallback"])

    def test_small_talk(self):
        for q in ["how are you doing", "nice to meet you"]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "small_talk")
                self.assertFalse(res["is_fallback"])

    def test_clarification_for_short_nonsense(self):
        for q in ["svg", "SVG", "   asdf   "]:
            with self.subTest(query=q):
                res = self.engine.get_response(q)
                self.assertEqual(res["tag"], "clarification")
                self.assertTrue(res["is_fallback"])

    def test_fallback_for_out_of_domain(self):
        res = self.engine.get_response("How to make a chocolate cake?")
        self.assertEqual(res["tag"], "fallback")
        self.assertTrue(res["is_fallback"])


class TestFlaskChatEndpoint(unittest.TestCase):
    """Test the Flask /chat API endpoint with all conversation starters."""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_chat_endpoint_starters(self):
        test_payloads = [
            ("I have one doubt.", "Sure! Go ahead. What's your doubt?"),
            ("I have a question.", "Of course! What's your question?"),
            ("Can I ask you something?", "Absolutely! Ask me anything."),
            ("I need your help.", "Sure! Tell me what you need help with."),
            ("Can you help me?", "Sure! Tell me what you need help with."),
            ("Are you free?", "Yes, I'm free and ready to help! What's on your mind?"),
            ("Listen.", "I'm listening! Go ahead, what's on your mind?"),
            ("Tell me something.", "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"),
        ]
        for query, expected_resp in test_payloads:
            with self.subTest(query=query):
                response = self.client.post(
                    "/chat",
                    json={"message": query},
                    content_type="application/json"
                )
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertEqual(data["response"], expected_resp)
                self.assertEqual(data["tag"], "conversation_starters")
                self.assertFalse(data["is_fallback"])


if __name__ == "__main__":
    unittest.main()
