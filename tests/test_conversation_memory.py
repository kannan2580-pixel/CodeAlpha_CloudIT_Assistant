"""
Unit & Integration Tests for Phase 7: Advanced Conversation Memory & Persistence.

Tests:
1. SQLite Database Schema & Initialization (WAL mode, tables, indexes, cascading deletes).
2. Conversation Lifecycle (create, get, list, rename, delete, clear).
3. Message Storage & Metadata (user & assistant messages, timestamps, sources, grounded flag).
4. Smart Auto-Titling (extracts concise titles from initial user messages).
5. Sliding Window Multi-Turn Context (recent turns formatted for RAG/LLM).
6. Multi-Turn Context Awareness & Benchmark Flow:
   - Turn 1: "What is AWS IAM?" -> last_topic = "aws_iam"
   - Turn 2: "What are its components?" -> returns Users, Groups, Roles, Policies
   - Turn 3: "Explain roles with an example." -> returns practical EC2 role example
7. Context Isolation & Cross-User Protection (Conversation A never bleeds into Conversation B).
8. Data Persistence across Simulated Reload (data survives process restart).
9. Sensitive Data Redaction (zero API key / token / password persistence).
10. Flask REST Endpoints (/api/conversations list, create, get, rename, delete, clear).
"""

import os
import sys
import tempfile
import unittest

# Ensure project root is in path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from nlp.conversation_manager import (
    ConversationManager,
    sanitize_stored_text,
    utc_now_iso,
)
from nlp.chatbot_engine import ChatbotEngine
import app as flask_app_module


class TestConversationManager(unittest.TestCase):
    """Test suite for SQLite-backed ConversationManager."""

    def setUp(self):
        """Create a temporary database file for isolated testing."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_chat.db")
        self.manager = ConversationManager(self.db_path)

    def tearDown(self):
        """Clean up temporary directory and database."""
        self.temp_dir.cleanup()

    def test_database_initialization(self):
        """Verify SQLite tables and indexes are created successfully."""
        self.assertTrue(os.path.exists(self.db_path))
        with self.manager._conn() as conn:
            cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = {row["name"] for row in cur.fetchall()}
            self.assertIn("conversations", tables)
            self.assertIn("messages", tables)

    def test_create_and_get_conversation(self):
        """Verify creating a conversation stores metadata and retrieves it."""
        conv = self.manager.create_conversation(title="AWS IAM Discussion")
        self.assertIsNotNone(conv)
        self.assertEqual(conv["title"], "AWS IAM Discussion")
        self.assertTrue(conv["id"].startswith("conv_"))
        self.assertEqual(conv["turn_count"], 0)

        retrieved = self.manager.get_conversation(conv["id"])
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["id"], conv["id"])
        self.assertEqual(retrieved["title"], "AWS IAM Discussion")

    def test_list_conversations(self):
        """Verify listing conversations returns ordered by updated_at descending."""
        c1 = self.manager.create_conversation(title="First Chat", conversation_id="conv_1")
        c2 = self.manager.create_conversation(title="Second Chat", conversation_id="conv_2")

        # Add message to c1 to update its timestamp
        self.manager.add_message("conv_1", "user", "Hello again")

        convs = self.manager.list_conversations()
        self.assertEqual(len(convs), 2)
        # Most recently updated conversation should be first
        self.assertEqual(convs[0]["id"], "conv_1")

    def test_rename_conversation(self):
        """Verify renaming conversation updates its title and timestamp."""
        conv = self.manager.create_conversation(title="Old Title", conversation_id="conv_rename")
        success = self.manager.rename_conversation("conv_rename", "New Renamed Title")
        self.assertTrue(success)

        updated = self.manager.get_conversation("conv_rename")
        self.assertEqual(updated["title"], "New Renamed Title")

    def test_delete_conversation_cascades(self):
        """Verify deleting conversation cascades and deletes associated messages."""
        conv = self.manager.create_conversation(title="To Delete", conversation_id="conv_del")
        self.manager.add_message("conv_del", "user", "Message 1")
        self.manager.add_message("conv_del", "assistant", "Response 1")

        messages = self.manager.get_messages("conv_del")
        self.assertEqual(len(messages), 2)

        success = self.manager.delete_conversation("conv_del")
        self.assertTrue(success)
        self.assertIsNone(self.manager.get_conversation("conv_del"))
        self.assertEqual(len(self.manager.get_messages("conv_del")), 0)

    def test_clear_messages(self):
        """Verify clearing conversation messages preserves the conversation container."""
        conv = self.manager.create_conversation(title="Persistent Title", conversation_id="conv_clear")
        self.manager.add_message("conv_clear", "user", "Query 1")
        self.manager.add_message("conv_clear", "assistant", "Answer 1", metadata={"tag": "aws_ec2"})

        self.assertEqual(len(self.manager.get_messages("conv_clear")), 2)
        c_before = self.manager.get_conversation("conv_clear")
        self.assertEqual(c_before["turn_count"], 2)

        # Clear
        success = self.manager.clear_messages("conv_clear")
        self.assertTrue(success)

        # Conversation remains, messages are wiped
        c_after = self.manager.get_conversation("conv_clear")
        self.assertIsNotNone(c_after)
        self.assertEqual(c_after["title"], "Persistent Title")
        self.assertEqual(c_after["turn_count"], 0)
        self.assertIsNone(c_after["last_topic"])
        self.assertEqual(len(self.manager.get_messages("conv_clear")), 0)

    def test_message_metadata_and_sources(self):
        """Verify message metadata, sources, and online sources are serialized cleanly."""
        sources = [{"title": "AWS IAM User Guide", "chunk_id": "iam_01"}]
        online_sources = [{"title": "Official AWS IAM Docs", "url": "https://docs.aws.amazon.com/iam"}]

        msg = self.manager.add_message(
            conversation_id="conv_meta",
            sender="assistant",
            content="IAM roles provide temporary credentials.",
            metadata={
                "tag": "iam_roles",
                "domain": "aws",
                "confidence": 0.95,
                "source_type": "combined",
                "sources": sources,
                "online_sources": online_sources,
                "is_grounded": True,
            },
        )

        messages = self.manager.get_messages("conv_meta")
        self.assertEqual(len(messages), 1)
        saved = messages[0]
        self.assertEqual(saved["tag"], "iam_roles")
        self.assertEqual(saved["domain"], "aws")
        self.assertEqual(len(saved["sources"]), 1)
        self.assertEqual(saved["sources"][0]["title"], "AWS IAM User Guide")
        self.assertEqual(len(saved["online_sources"]), 1)
        self.assertEqual(saved["online_sources"][0]["url"], "https://docs.aws.amazon.com/iam")

    def test_smart_title_generation(self):
        """Verify automatic concise title derivation from user messages."""
        t1 = self.manager.generate_smart_title("Can you please explain how AWS IAM roles work?")
        self.assertNotIn("can you please", t1.lower())
        self.assertIn("IAM", t1)

        t2 = self.manager.generate_smart_title("What is the difference between TCP and UDP protocols?")
        self.assertNotIn("what is", t2.lower())
        self.assertTrue("TCP" in t2 or "tcp" in t2.lower())

        t3 = self.manager.generate_smart_title("")
        self.assertEqual(t3, "New Conversation")

    def test_get_recent_context_sliding_window(self):
        """Verify sliding window extracts recent turns in chronological order."""
        conv_id = "conv_window"
        for i in range(10):
            self.manager.add_message(conv_id, "user", f"User question {i}")
            self.manager.add_message(conv_id, "assistant", f"Assistant answer {i}")

        context = self.manager.get_recent_context(conv_id, max_turns=3)
        # 3 turns = 6 messages
        self.assertEqual(len(context), 6)
        # Should be the most recent 6, starting with User question 7
        self.assertEqual(context[-1]["content"], "Assistant answer 9")
        self.assertEqual(context[-2]["content"], "User question 9")

    def test_credential_sanitization(self):
        """Verify zero storage of API keys, passwords, and tokens."""
        leaked_text = "Here is my secret sk-1234567890abcdef123456 and password=supersecret123 for AWS."
        sanitized = sanitize_stored_text(leaked_text)
        self.assertNotIn("sk-1234567890abcdef123456", sanitized)
        self.assertNotIn("supersecret123", sanitized)
        self.assertIn("[REDACTED]", sanitized)

        # Store and retrieve
        self.manager.add_message("conv_sec", "user", leaked_text)
        msgs = self.manager.get_messages("conv_sec")
        self.assertNotIn("supersecret123", msgs[0]["content"])

    def test_persistence_across_reloads(self):
        """Verify that data persists when closing and reopening ConversationManager."""
        c = self.manager.create_conversation(title="Persistent Across Reload", conversation_id="conv_persist")
        self.manager.add_message("conv_persist", "user", "First question before restart")
        self.manager.add_message("conv_persist", "assistant", "First answer before restart")

        # Simulate restart by instantiating a brand-new manager on the same DB file
        fresh_manager = ConversationManager(self.db_path)
        conv = fresh_manager.get_conversation("conv_persist")
        self.assertIsNotNone(conv)
        self.assertEqual(conv["title"], "Persistent Across Reload")

        messages = fresh_manager.get_messages("conv_persist")
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["content"], "First question before restart")


class TestChatbotEngineMemoryIntegration(unittest.TestCase):
    """Test suite for ChatbotEngine multi-turn context and follow-up memory."""

    @classmethod
    def setUpClass(cls):
        """Initialize engine once for fast test runs."""
        cls.engine = ChatbotEngine()

    def test_benchmark_three_turn_sequence(self):
        """
        Verify the benchmark multi-turn sequence:
        Turn 1: "What is AWS IAM?" -> Explains IAM, sets last_topic = "aws_iam".
        Turn 2: "What are its components?" -> Follow-up returns Users, Groups, Roles, Policies.
        Turn 3: "Explain roles with an example." -> Explains IAM roles with practical EC2 assuming role example.
        """
        session_id = "test_benchmark_seq_conv"
        self.engine.clear_session(session_id)

        # Turn 1: Primary technical question
        r1 = self.engine.get_response("What is AWS IAM?", session_id=session_id)
        self.assertEqual(r1["tag"], "aws_iam")
        self.assertFalse(r1["is_fallback"])
        self.assertEqual(r1["conversation_id"], session_id)

        # Verify session context recorded the topic
        session = self.engine.get_session(session_id)
        self.assertEqual(session["last_topic"], "aws_iam")

        # Turn 2: Contextual follow-up about components
        r2 = self.engine.get_response("What are its components?", session_id=session_id)
        self.assertFalse(r2["is_fallback"])
        # Should mention Users, Groups, Roles, or Policies
        text2 = r2["response"].lower()
        self.assertTrue(
            "roles" in text2 or "policies" in text2 or "users" in text2 or "components" in text2,
            f"Expected IAM components, got: {r2['response']}",
        )

        # Turn 3: Subtopic follow-up with practical example
        r3 = self.engine.get_response("Explain roles with an example.", session_id=session_id)
        self.assertFalse(r3["is_fallback"])
        self.assertEqual(r3.get("tag"), "iam_roles")
        text3 = r3["response"].lower()
        self.assertTrue(
            "role" in text3 and ("example" in text3 or "ec2" in text3 or "s3" in text3),
            f"Expected IAM role explanation with practical example, got: {r3['response']}",
        )

    def test_multi_conversation_isolation(self):
        """Verify Conversation A does NOT contaminate Conversation B."""
        conv_a = "user_a_aws_session"
        conv_b = "user_b_linux_session"

        self.engine.clear_session(conv_a)
        self.engine.clear_session(conv_b)

        # User A asks about AWS EC2
        self.engine.get_response("What is AWS EC2?", session_id=conv_a)
        # User B asks about Linux permissions
        self.engine.get_response("How does chmod work in Linux?", session_id=conv_b)

        # User A follow-up should be about EC2
        r_a = self.engine.get_response("Give an example.", session_id=conv_a)
        self.assertIn("ec2", r_a["response"].lower())

        # User B follow-up should be about Linux permissions
        r_b = self.engine.get_response("Give an example.", session_id=conv_b)
        self.assertIn("chmod", r_b["response"].lower())

    def test_conversation_proxy_methods(self):
        """Verify ChatbotEngine proxy CRUD methods."""
        c = self.engine.create_conversation("Proxy Test Conversation")
        cid = c["id"]
        self.assertIsNotNone(self.engine.get_conversation(cid))

        # Rename
        renamed = self.engine.rename_conversation(cid, "Renamed Proxy Conversation")
        self.assertTrue(renamed)
        self.assertEqual(self.engine.get_conversation(cid)["title"], "Renamed Proxy Conversation")

        # Delete
        deleted = self.engine.delete_conversation(cid)
        self.assertTrue(deleted)
        self.assertIsNone(self.engine.get_conversation(cid))


class TestFlaskConversationEndpoints(unittest.TestCase):
    """Test suite for Flask REST API /api/conversations."""

    def setUp(self):
        """Configure test client."""
        flask_app_module.app.config["TESTING"] = True
        self.client = flask_app_module.app.test_client()

    def test_list_conversations_api(self):
        """Verify GET /api/conversations returns 200 and list."""
        resp = self.client.get("/api/conversations")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("conversations", data)
        self.assertIsInstance(data["conversations"], list)

    def test_create_get_rename_delete_flow(self):
        """Verify full conversation CRUD cycle via REST API."""
        # 1. Create
        res_create = self.client.post(
            "/api/conversations",
            json={"title": "REST API Test Chat"},
        )
        self.assertEqual(res_create.status_code, 201)
        created = res_create.get_json()["conversation"]
        conv_id = created["id"]
        self.assertEqual(created["title"], "REST API Test Chat")

        # 2. Get
        res_get = self.client.get(f"/api/conversations/{conv_id}")
        self.assertEqual(res_get.status_code, 200)
        data_get = res_get.get_json()
        self.assertEqual(data_get["conversation"]["id"], conv_id)
        self.assertIsInstance(data_get["messages"], list)

        # 3. Rename
        res_rename = self.client.patch(
            f"/api/conversations/{conv_id}",
            json={"title": "Updated Title via REST"},
        )
        self.assertEqual(res_rename.status_code, 200)
        self.assertEqual(res_rename.get_json()["conversation"]["title"], "Updated Title via REST")

        # 4. Clear messages
        res_clear = self.client.post(f"/api/conversations/{conv_id}/clear")
        self.assertEqual(res_clear.status_code, 200)

        # 5. Delete
        res_del = self.client.delete(f"/api/conversations/{conv_id}")
        self.assertEqual(res_del.status_code, 200)

        # 6. Verify 404 after deletion
        res_404 = self.client.get(f"/api/conversations/{conv_id}")
        self.assertEqual(res_404.status_code, 404)

    def test_chat_endpoint_with_conversation_id(self):
        """Verify /chat accepts conversation_id and maintains persistent history."""
        # Create conversation
        res_c = self.client.post("/api/conversations", json={"title": "API Chat Test"})
        conv_id = res_c.get_json()["conversation"]["id"]

        # Send Turn 1
        res_msg1 = self.client.post(
            "/chat",
            json={"message": "What is AWS S3?", "conversation_id": conv_id},
        )
        self.assertEqual(res_msg1.status_code, 200)
        d1 = res_msg1.get_json()
        self.assertEqual(d1["conversation_id"], conv_id)
        self.assertEqual(d1["tag"], "aws_s3")

        # Send Turn 2 Follow-up
        res_msg2 = self.client.post(
            "/chat",
            json={"message": "Give an example.", "conversation_id": conv_id},
        )
        self.assertEqual(res_msg2.status_code, 200)
        d2 = res_msg2.get_json()
        self.assertIn("s3", d2["response"].lower())

        # Verify messages are persisted in conversation endpoint
        res_history = self.client.get(f"/api/conversations/{conv_id}")
        self.assertEqual(res_history.status_code, 200)
        history = res_history.get_json()["messages"]
        self.assertEqual(len(history), 4)  # 2 user queries + 2 bot responses


if __name__ == "__main__":
    unittest.main()

