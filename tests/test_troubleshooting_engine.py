"""
Unit and Integration Test Suite for Advanced Troubleshooting Engine (Phase 9).

Covers:
1. Scenario inventory and domain coverage (30 scenarios across AWS 8, Linux 8, Networking 7, DevOps 7).
2. Strict 7-part diagnostic format validation (Summary, Causes, Commands, Output, Resolution, Verification, Prevention).
3. Safe command analyzer classification (read_only, modifying, destructive) and zero credential leakage.
4. Multi-turn dialogue context tracking (ambiguous starter -> symptom triage -> focused resolution -> sub-component follow-up).
5. REST API endpoints (/api/troubleshooting/scenarios and /api/troubleshooting/diagnose).
6. ChatbotEngine integration and diagram attachment.
"""

import json
import os
import sys
import unittest

# Ensure project root is on sys.path
_tests_dir = os.path.dirname(os.path.abspath(__file__))
_proj_root = os.path.dirname(_tests_dir)
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

from nlp.troubleshooting_engine import (
    SafeCommandAnalyzer,
    TroubleshootingEngine,
    TROUBLESHOOTING_SCENARIOS,
)
from nlp.chatbot_engine import ChatbotEngine
from app import app


class TestTroubleshootingScenarioCatalog(unittest.TestCase):
    """Verify that all 30 real-world scenarios are properly registered and structured."""

    def setUp(self):
        self.engine = TroubleshootingEngine()

    def test_total_scenario_count(self):
        """Must register exactly 30 troubleshooting workflows."""
        self.assertEqual(len(TROUBLESHOOTING_SCENARIOS), 30)

    def test_domain_distribution(self):
        """Validate distribution: AWS (8), Linux (8), Networking (7), DevOps (7)."""
        aws_scenarios = self.engine.list_scenarios(domain="aws")
        linux_scenarios = self.engine.list_scenarios(domain="linux")
        net_scenarios = self.engine.list_scenarios(domain="networking")
        devops_scenarios = self.engine.list_scenarios(domain="devops")

        self.assertEqual(len(aws_scenarios), 8, f"Expected 8 AWS scenarios, got {len(aws_scenarios)}")
        self.assertEqual(len(linux_scenarios), 8, f"Expected 8 Linux scenarios, got {len(linux_scenarios)}")
        self.assertEqual(len(net_scenarios), 7, f"Expected 7 Networking scenarios, got {len(net_scenarios)}")
        self.assertEqual(len(devops_scenarios), 7, f"Expected 7 DevOps scenarios, got {len(devops_scenarios)}")

    def test_scenario_required_fields(self):
        """Every scenario must include all 7 diagnostic fields plus metadata."""
        required_fields = [
            "id", "domain", "title", "trigger_keywords",
            "summary", "causes", "diagnostic_commands",
            "expected_output", "resolution_steps", "verification_steps",
            "prevention"
        ]
        for s_id, s in TROUBLESHOOTING_SCENARIOS.items():
            for field in required_fields:
                self.assertIn(field, s, f"Scenario '{s_id}' missing field '{field}'")
                self.assertTrue(s[field], f"Scenario '{s_id}' field '{field}' must not be empty")

    def test_expected_output_structure(self):
        """Every scenario's expected_output must contain healthy and unhealthy explanations."""
        for s_id, s in TROUBLESHOOTING_SCENARIOS.items():
            exp = s["expected_output"]
            self.assertIsInstance(exp, dict, f"Scenario '{s_id}' expected_output must be dict")
            self.assertIn("healthy", exp, f"Scenario '{s_id}' expected_output missing 'healthy'")
            self.assertIn("unhealthy", exp, f"Scenario '{s_id}' expected_output missing 'unhealthy'")
            self.assertTrue(exp["healthy"].strip())
            self.assertTrue(exp["unhealthy"].strip())


class TestSevenPartDiagnosticFormatting(unittest.TestCase):
    """Verify that formatted responses strictly adhere to the 7-part diagnostic structure."""

    def setUp(self):
        self.engine = TroubleshootingEngine()

    def test_seven_parts_present_in_all_scenarios(self):
        """Every scenario formatted output must contain all 7 numbered section headers."""
        headers = [
            "#### 1. Problem Summary",
            "#### 2. Possible Causes",
            "#### 3. Diagnostic Commands or Checks",
            "#### 4. Explanation of Expected Output",
            "#### 5. Step-by-Step Resolution",
            "#### 6. Verification Steps",
            "#### 7. Prevention Recommendations",
        ]
        for s_id, s in TROUBLESHOOTING_SCENARIOS.items():
            formatted = self.engine.format_diagnostic_response(s)
            for h in headers:
                self.assertIn(h, formatted, f"Scenario '{s_id}' output missing header '{h}'")

    def test_diagnostic_commands_have_safety_badges(self):
        """Formatted diagnostic commands must display safety badges."""
        s = TROUBLESHOOTING_SCENARIOS["aws_ec2_ssh"]
        formatted = self.engine.format_diagnostic_response(s)
        self.assertIn("🛡️ READ-ONLY DIAGNOSTIC", formatted)


class TestSafeCommandAnalyzer(unittest.TestCase):
    """Verify that commands are accurately categorized into read-only, modifying, and destructive."""

    def test_read_only_diagnostic_commands(self):
        """Common diagnostic commands must be classified as safe read_only."""
        safe_commands = [
            "top", "htop", "free -m", "df -h", "uptime", "ps aux",
            "cat /etc/resolv.conf", "dig +trace example.com", "nslookup google.com",
            "curl -I https://example.com", "nc -zv -w 5 192.168.1.1 22",
            "netstat -tlpn", "ss -tulpn", "ip a", "traceroute 8.8.8.8",
            "docker ps", "docker logs --tail 100 my-app",
            "kubectl get pods -n prod", "kubectl describe pod my-pod",
            "aws ec2 describe-instances", "aws s3 ls s3://my-bucket"
        ]
        for cmd in safe_commands:
            with self.subTest(cmd=cmd):
                result = SafeCommandAnalyzer.analyze(cmd)
                self.assertEqual(result["safety"], "read_only")
                self.assertTrue(result["is_safe"])
                self.assertEqual(result["badge"], "🛡️ READ-ONLY DIAGNOSTIC")

    def test_all_scenario_diagnostic_commands_are_read_only(self):
        """Every command listed in diagnostic_commands across all 30 scenarios must be read-only."""
        for s_id, s in TROUBLESHOOTING_SCENARIOS.items():
            for item in s["diagnostic_commands"]:
                cmd = item["cmd"]
                result = SafeCommandAnalyzer.analyze(cmd)
                self.assertEqual(
                    result["safety"],
                    "read_only",
                    f"Scenario '{s_id}' command '{cmd}' should be read_only, got {result['safety']}"
                )

    def test_modifying_commands(self):
        """State-changing commands must be flagged as modifying actions."""
        mod_commands = [
            "chmod 400 my-key.pem",
            "chown -R www-data:www-data /var/www",
            "systemctl restart nginx",
            "docker restart my-container",
            "kubectl scale deployment my-app --replicas=3",
            "aws ec2 stop-instances --instance-ids i-12345"
        ]
        for cmd in mod_commands:
            with self.subTest(cmd=cmd):
                result = SafeCommandAnalyzer.analyze(cmd)
                self.assertEqual(result["safety"], "modifying")
                self.assertEqual(result["badge"], "⚠️ MODIFYING ACTION")

    def test_destructive_commands(self):
        """High-risk commands must be flagged as destructive with explicit warnings."""
        dest_commands = [
            "rm -rf /var/log/app/*",
            "kill -9 1234",
            "fdisk /dev/sdb",
            "dd if=/dev/zero of=/dev/sda",
            "reboot",
            "iptables -F"
        ]
        for cmd in dest_commands:
            with self.subTest(cmd=cmd):
                result = SafeCommandAnalyzer.analyze(cmd)
                self.assertEqual(result["safety"], "destructive")
                self.assertEqual(result["badge"], "⚠️ DESTRUCTIVE ACTION")
                self.assertFalse(result["is_safe"])
                self.assertIsNotNone(result["warning"])

    def test_zero_credential_requests(self):
        """Scenarios must never ask the user to input private passwords or AWS secret keys."""
        forbidden_terms = [
            "aws_secret_access_key", "paste your private key",
            "enter your password", "give me your root credentials",
            "enter your secret key", "paste your aws credentials"
        ]
        for s_id, s in TROUBLESHOOTING_SCENARIOS.items():
            full_text = json.dumps(s).lower()
            for term in forbidden_terms:
                self.assertNotIn(term, full_text, f"Scenario '{s_id}' contains unsafe prompt '{term}'")


class TestMultiTurnContextAwareness(unittest.TestCase):
    """Test state-aware multi-turn troubleshooting conversations."""

    def setUp(self):
        self.engine = TroubleshootingEngine()

    def test_ambiguous_starter_triggers_triage(self):
        """Query 'My EC2 is not connecting' triggers symptom triage clarification."""
        session = {}
        res = self.engine.diagnose("My EC2 is not connecting", session)

        self.assertIsNotNone(res)
        self.assertTrue(res.get("is_clarification"))
        self.assertEqual(session.get("troubleshooting_state", {}).get("stage"), "clarifying")
        self.assertEqual(session.get("troubleshooting_state", {}).get("scenario_id"), "aws_ec2_ssh")
        self.assertIn("Connection timed out", res["response"])
        self.assertIn("Permission denied (publickey)", res["response"])

    def test_clarification_response_advances_to_diagnosis(self):
        """Responding to triage with symptom 'Connection timed out' delivers full diagnostic guide."""
        session = {
            "troubleshooting_state": {
                "active": True,
                "scenario_id": "aws_ec2_ssh",
                "stage": "clarifying",
                "domain": "aws",
                "turn_count": 1
            }
        }
        res = self.engine.diagnose("Connection timed out", session)

        self.assertIsNotNone(res)
        self.assertFalse(res.get("is_fallback"))
        self.assertEqual(session["troubleshooting_state"]["stage"], "diagnosing")
        self.assertIn("#### 1. Problem Summary", res["response"])
        self.assertIn("Security Group", res["response"])

    def test_contextual_subcomponent_followup(self):
        """Asking 'How do I check the Security Group?' provides targeted commands while retaining EC2 context."""
        session = {
            "troubleshooting_state": {
                "active": True,
                "scenario_id": "aws_ec2_ssh",
                "stage": "diagnosing",
                "domain": "aws",
                "turn_count": 2
            }
        }
        res = self.engine.diagnose("How do I check the Security Group?", session)

        self.assertIsNotNone(res)
        self.assertEqual(res["troubleshooting_scenario"], "aws_ec2_ssh")
        self.assertIn("EC2 Security Group Diagnostic Check", res["response"])
        self.assertIn("aws ec2 describe-security-groups", res["response"])
        self.assertIn("curl -s https://checkip.amazonaws.com", res["response"])

    def test_contextual_ssh_key_permissions_followup(self):
        """Asking 'How do I fix key permission denied?' provides chmod 400 instructions."""
        session = {
            "troubleshooting_state": {
                "active": True,
                "scenario_id": "aws_ec2_ssh",
                "stage": "diagnosing",
                "domain": "aws",
                "turn_count": 2
            }
        }
        res = self.engine.diagnose("How do I fix key permission denied chmod?", session)

        self.assertIsNotNone(res)
        self.assertIn("chmod 400", res["response"])
        self.assertIn("ubuntu@<ec2-public-ip>", res["response"])

    def test_contextual_verification_followup(self):
        """Asking 'How do I verify?' provides verification steps for active scenario."""
        session = {
            "troubleshooting_state": {
                "active": True,
                "scenario_id": "linux_high_cpu",
                "stage": "diagnosing",
                "domain": "linux",
                "turn_count": 2
            }
        }
        res = self.engine.diagnose("How do I verify?", session)

        self.assertIsNotNone(res)
        self.assertIn("Verification Steps", res["response"])


class TestChatbotEngineTroubleshootingIntegration(unittest.TestCase):
    """Test integration between ChatbotEngine and TroubleshootingEngine."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine(confidence_threshold=0.35)

    def test_direct_ec2_status_check_failure(self):
        """Query for EC2 status check failure returns high confidence 7-part guide."""
        res = self.engine.get_response("How to troubleshoot EC2 instance status check failure?")
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertFalse(res["is_fallback"])
        self.assertIn("#### 1. Problem Summary", res["response"])
        self.assertIn("SystemStatus", res["response"])

    def test_direct_linux_high_cpu(self):
        """Query for Linux high CPU returns troubleshooting guidance with top/htop."""
        res = self.engine.get_response("How to troubleshoot high CPU usage in Linux?")
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertFalse(res["is_fallback"])
        self.assertIn("#### 3. Diagnostic Commands or Checks", res["response"])

    def test_direct_k8s_crashloop(self):
        """Query for Kubernetes CrashLoopBackOff returns structured k8s troubleshooting."""
        res = self.engine.get_response("How to debug Kubernetes CrashLoopBackOff error?")
        self.assertEqual(res["domain"], "troubleshooting")
        self.assertFalse(res["is_fallback"])
        self.assertIn("kubectl logs", res["response"])

    def test_diagram_attachment_for_troubleshooting(self):
        """Troubleshooting response automatically attaches recommended architecture diagram."""
        res = self.engine.get_response("How to troubleshoot EC2 SSH connection timed out on port 22?")
        # Should attach security group / nacl diagram or related network diagram
        self.assertIsNotNone(res.get("diagram"))
        self.assertTrue(res["diagram"]["filename"].endswith(".svg"))


class TestTroubleshootingRESTAPI(unittest.TestCase):
    """Verify Flask REST API endpoints for Troubleshooting."""

    def setUp(self):
        self.client = app.test_client()

    def test_list_all_scenarios(self):
        """GET /api/troubleshooting/scenarios returns all 30 scenarios."""
        resp = self.client.get("/api/troubleshooting/scenarios")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["count"], 30)
        self.assertEqual(len(data["scenarios"]), 30)

    def test_list_scenarios_filtered_by_domain(self):
        """GET /api/troubleshooting/scenarios?domain=aws filters to 8 scenarios."""
        resp = self.client.get("/api/troubleshooting/scenarios?domain=aws")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["count"], 8)

        resp_linux = self.client.get("/api/troubleshooting/scenarios?domain=linux")
        self.assertEqual(resp_linux.get_json()["count"], 8)

        resp_net = self.client.get("/api/troubleshooting/scenarios?domain=networking")
        self.assertEqual(resp_net.get_json()["count"], 7)

        resp_devops = self.client.get("/api/troubleshooting/scenarios?domain=devops")
        self.assertEqual(resp_devops.get_json()["count"], 7)

    def test_get_single_scenario(self):
        """GET /api/troubleshooting/scenarios/<id> returns complete scenario metadata."""
        resp = self.client.get("/api/troubleshooting/scenarios/aws_ec2_ssh")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["scenario"]["id"], "aws_ec2_ssh")
        self.assertEqual(data["scenario"]["title"], "Amazon EC2 SSH Connection Failure")

    def test_get_nonexistent_scenario_404(self):
        """GET /api/troubleshooting/scenarios/invalid_id returns 404."""
        resp = self.client.get("/api/troubleshooting/scenarios/non_existent_scenario_xyz")
        self.assertEqual(resp.status_code, 404)
        data = resp.get_json()
        self.assertFalse(data["success"])

    def test_diagnose_endpoint(self):
        """POST /api/troubleshooting/diagnose processes question and returns diagnosis."""
        payload = {"message": "How to troubleshoot S3 Access Denied 403 error?"}
        resp = self.client.post("/api/troubleshooting/diagnose", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("#### 1. Problem Summary", data["response"])
        self.assertEqual(data["domain"], "troubleshooting")

    def test_diagnose_endpoint_empty_message_400(self):
        """POST /api/troubleshooting/diagnose with empty message returns 400."""
        resp = self.client.post("/api/troubleshooting/diagnose", json={"message": ""})
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
