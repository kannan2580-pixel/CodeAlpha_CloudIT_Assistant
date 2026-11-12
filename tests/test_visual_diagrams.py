"""
Unit & Integration Tests for Phase 8: Visual Explanations & Technical Architecture Diagrams.
Verifies all 28 SVG diagrams, DiagramRegistry, DiagramSelector, disambiguation,
security sanitization, component breakdown explanations, and Flask REST endpoints.
"""

import os
import sys
import xml.etree.ElementTree as ET
import unittest

# Ensure project root is in path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import app as flask_app_module
from nlp.chatbot_engine import ChatbotEngine
from diagrams.diagram_registry import DIAGRAM_REGISTRY
from diagrams.diagram_selector import DiagramSelector


class TestDiagramSVGIntegrity(unittest.TestCase):
    """Validates physical SVG file existence, XML well-formedness, and security."""

    STATIC_DIAGRAMS_DIR = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "static", "diagrams")
    )

    EXPECTED_DIAGRAMS = {
        "aws": [
            "aws_vpc_architecture.svg",
            "aws_subnets_public_private.svg",
            "aws_internet_gateway.svg",
            "aws_nat_gateway.svg",
            "aws_ec2_architecture.svg",
            "aws_alb.svg",
            "aws_auto_scaling.svg",
            "aws_iam_role_flow.svg",
            "aws_s3_architecture.svg",
            "aws_security_group_nacl.svg",
        ],
        "linux": [
            "linux_fs_hierarchy.svg",
            "linux_boot_process.svg",
            "linux_process_management.svg",
            "linux_permission_model.svg",
        ],
        "networking": [
            "net_osi_model.svg",
            "net_tcp_ip_model.svg",
            "net_dns_resolution.svg",
            "net_tcp_handshake.svg",
            "net_public_vs_private.svg",
            "net_subnetting_architecture.svg",
            "net_nat_architecture.svg",
            "net_vpn_connectivity.svg",
        ],
        "devops": [
            "devops_docker_architecture.svg",
            "devops_container_lifecycle.svg",
            "devops_kubernetes_architecture.svg",
            "devops_jenkins_architecture.svg",
            "devops_cicd_pipeline.svg",
            "devops_workflow.svg",
        ],
    }

    def test_total_diagram_count_is_28(self):
        total = sum(len(files) for files in self.EXPECTED_DIAGRAMS.values())
        self.assertEqual(total, 28)

    def test_all_28_svg_files_exist_on_disk(self):
        for domain, files in self.EXPECTED_DIAGRAMS.items():
            domain_dir = os.path.join(self.STATIC_DIAGRAMS_DIR, domain)
            self.assertTrue(os.path.isdir(domain_dir), f"Directory missing: {domain_dir}")
            for filename in files:
                filepath = os.path.join(domain_dir, filename)
                self.assertTrue(os.path.isfile(filepath), f"Diagram file missing: {filepath}")
                self.assertGreater(os.path.getsize(filepath), 500, f"Diagram file too small: {filepath}")

    def test_all_svgs_are_valid_xml_with_proper_attributes(self):
        for domain, files in self.EXPECTED_DIAGRAMS.items():
            for filename in files:
                filepath = os.path.join(self.STATIC_DIAGRAMS_DIR, domain, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                # Must parse cleanly as XML
                root = ET.fromstring(content)
                self.assertTrue(root.tag.endswith("svg"), f"Root element is not svg in {filename}")
                self.assertIn("viewBox", root.attrib, f"viewBox missing in {filename}")
                self.assertEqual(root.attrib.get("role"), "img", f"role='img' missing in {filename}")

    def test_security_zero_script_tags_in_any_svg(self):
        """Strict verification: No executable scripts or XSS vectors allowed in SVGs."""
        for domain, files in self.EXPECTED_DIAGRAMS.items():
            for filename in files:
                filepath = os.path.join(self.STATIC_DIAGRAMS_DIR, domain, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().lower()

                self.assertNotIn("<script", content, f"Security violation: <script> found in {filename}")
                self.assertNotIn("javascript:", content, f"Security violation: javascript: in {filename}")
                self.assertNotIn("onload", content, f"Security violation: onload in {filename}")
                self.assertNotIn("onerror", content, f"Security violation: onerror in {filename}")

    def test_all_svgs_are_fully_self_contained_zero_external_links(self):
        """Zero external image downloads or CDN requests inside SVGs."""
        for domain, files in self.EXPECTED_DIAGRAMS.items():
            for filename in files:
                filepath = os.path.join(self.STATIC_DIAGRAMS_DIR, domain, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().lower()

                # Exclude standard W3C XML namespace declaration
                content_no_xmlns = content.replace('xmlns="http://www.w3.org/2000/svg"', "")
                self.assertNotIn("http://", content_no_xmlns, f"External insecure link in {filename}")
                self.assertNotIn("https://", content_no_xmlns, f"External link in {filename}")
                self.assertNotIn("xlink:href=\"http", content, f"External xlink image in {filename}")
                self.assertNotIn("href=\"http", content, f"External href image in {filename}")


class TestDiagramRegistry(unittest.TestCase):
    """Validates registry entries, metadata completeness, and component breakdowns."""

    def test_registry_contains_exactly_28_entries(self):
        self.assertEqual(len(DIAGRAM_REGISTRY), 28)

    def test_domain_distribution(self):
        domains = [meta["domain"] for meta in DIAGRAM_REGISTRY.values()]
        self.assertEqual(domains.count("aws"), 10)
        self.assertEqual(domains.count("linux"), 4)
        self.assertEqual(domains.count("networking"), 8)
        self.assertEqual(domains.count("devops"), 6)

    def test_required_fields_present_in_every_entry(self):
        required_keys = [
            "id", "title", "domain", "filename", "relative_url",
            "caption", "components", "trigger_tags", "trigger_keywords"
        ]
        for diag_id, meta in DIAGRAM_REGISTRY.items():
            for key in required_keys:
                self.assertIn(key, meta, f"Missing key '{key}' in diagram '{diag_id}'")
                self.assertTrue(meta[key], f"Empty value for key '{key}' in diagram '{diag_id}'")

    def test_every_diagram_has_component_breakdown(self):
        for diag_id, meta in DIAGRAM_REGISTRY.items():
            components = meta["components"]
            self.assertIsInstance(components, list, f"components must be list in '{diag_id}'")
            self.assertGreaterEqual(len(components), 3, f"At least 3 components required in '{diag_id}'")
            for comp in components:
                self.assertTrue(comp.get("name"), f"Component missing name in '{diag_id}'")
                self.assertTrue(comp.get("desc"), f"Component missing desc in '{diag_id}'")


class TestDiagramSelector(unittest.TestCase):
    """Verifies diagram selection accuracy, domain disambiguation, and suppression rules."""

    @classmethod
    def setUpClass(cls):
        cls.selector = DiagramSelector()

    def test_aws_vpc_diagram_selection(self):
        res = self.selector.select_diagram("Explain AWS VPC architecture with diagram")
        self.assertIsNotNone(res)
        self.assertEqual(res["id"], "aws_vpc_architecture")
        self.assertEqual(res["domain"], "aws")
        self.assertGreaterEqual(len(res["components"]), 4)

    def test_aws_nat_gateway_vs_general_nat_disambiguation(self):
        # AWS NAT Gateway query
        aws_nat = self.selector.select_diagram("How does AWS NAT Gateway work in a public subnet?")
        self.assertIsNotNone(aws_nat)
        self.assertEqual(aws_nat["id"], "aws_nat_gateway")

        # General Networking NAT / PAT query
        general_nat = self.selector.select_diagram("Explain network address translation and PAT port table")
        self.assertIsNotNone(general_nat)
        self.assertEqual(general_nat["id"], "net_nat_architecture")

    def test_subnetting_disambiguation(self):
        # AWS public vs private subnet query
        aws_subnets = self.selector.select_diagram("What is the difference between public and private subnets in AWS?")
        self.assertIsNotNone(aws_subnets)
        self.assertEqual(aws_subnets["id"], "aws_subnets_public_private")

        # General CIDR subnet calculation query
        cidr = self.selector.select_diagram("How to subnet a /24 network into /26 CIDR blocks?")
        self.assertIsNotNone(cidr)
        self.assertEqual(cidr["id"], "net_subnetting_architecture")

    def test_networking_models_disambiguation(self):
        # OSI Model
        osi = self.selector.select_diagram("Explain the 7 layers of the OSI model")
        self.assertIsNotNone(osi)
        self.assertEqual(osi["id"], "net_osi_model")

        # TCP/IP Model vs OSI
        tcp_ip = self.selector.select_diagram("Compare TCP/IP 4-layer model with OSI model")
        self.assertIsNotNone(tcp_ip)
        self.assertEqual(tcp_ip["id"], "net_tcp_ip_model")

        # TCP 3-Way Handshake
        handshake = self.selector.select_diagram("Explain TCP three-way handshake SYN SYN-ACK ACK")
        self.assertIsNotNone(handshake)
        self.assertEqual(handshake["id"], "net_tcp_handshake")

    def test_linux_diagram_selection(self):
        # Filesystem Hierarchy
        fs = self.selector.select_diagram("Explain Linux filesystem hierarchy /etc /var /proc")
        self.assertIsNotNone(fs)
        self.assertEqual(fs["id"], "linux_fs_hierarchy")

        # Boot Process
        boot = self.selector.select_diagram("Explain Linux boot process from GRUB to systemd")
        self.assertIsNotNone(boot)
        self.assertEqual(boot["id"], "linux_boot_process")

        # Process Management & Zombie
        proc = self.selector.select_diagram("What are Linux process states and zombie processes?")
        self.assertIsNotNone(proc)
        self.assertEqual(proc["id"], "linux_process_management")

        # Permissions Model
        perm = self.selector.select_diagram("How do Linux file permissions chmod 755 work?")
        self.assertIsNotNone(perm)
        self.assertEqual(perm["id"], "linux_permission_model")

    def test_devops_diagram_selection(self):
        # Docker Architecture
        docker_arch = self.selector.select_diagram("What is Docker architecture dockerd and client?")
        self.assertIsNotNone(docker_arch)
        self.assertEqual(docker_arch["id"], "devops_docker_architecture")

        # Container Lifecycle
        lifecycle = self.selector.select_diagram("What are Docker container lifecycle states paused stopped?")
        self.assertIsNotNone(lifecycle)
        self.assertEqual(lifecycle["id"], "devops_container_lifecycle")

        # Kubernetes Architecture
        k8s = self.selector.select_diagram("Explain Kubernetes cluster architecture control plane and worker nodes")
        self.assertIsNotNone(k8s)
        self.assertEqual(k8s["id"], "devops_kubernetes_architecture")

        # Jenkins Architecture
        jenkins = self.selector.select_diagram("Explain Jenkins distributed build architecture master and agents")
        self.assertIsNotNone(jenkins)
        self.assertEqual(jenkins["id"], "devops_jenkins_architecture")

        # CI/CD Pipeline
        cicd = self.selector.select_diagram("Explain CI/CD pipeline workflow with staging and prod")
        self.assertIsNotNone(cicd)
        self.assertEqual(cicd["id"], "devops_cicd_pipeline")

        # DevOps Infinity Loop
        workflow = self.selector.select_diagram("What is the DevOps lifecycle infinity loop?")
        self.assertIsNotNone(workflow)
        self.assertEqual(workflow["id"], "devops_workflow")

    def test_conversational_suppression_zero_diagrams(self):
        """Conversational phrases and simple commands must NOT trigger architecture diagrams."""
        suppressed_queries = [
            "Hello!",
            "Good morning assistant",
            "I have one doubt.",
            "Can I ask you something?",
            "Thank you very much!",
            "Are you free right now?",
            "Listen to me.",
            "Tell me something interesting",
        ]
        for query in suppressed_queries:
            diag = self.selector.select_diagram(query)
            self.assertIsNone(diag, f"Expected no diagram for query: '{query}', got {diag}")


class TestEngineDiagramIntegration(unittest.TestCase):
    """Verifies that ChatbotEngine attaches diagram metadata in response payloads."""

    @classmethod
    def setUpClass(cls):
        cls.engine = ChatbotEngine()

    def test_get_response_attaches_diagram_for_technical_question(self):
        res = self.engine.get_response("Explain AWS VPC architecture with a diagram")
        self.assertIn("diagram", res)
        self.assertIsNotNone(res["diagram"])
        self.assertEqual(res["diagram"]["id"], "aws_vpc_architecture")
        self.assertEqual(res["diagram"]["relative_url"], "/static/diagrams/aws/aws_vpc_architecture.svg")
        self.assertGreaterEqual(len(res["diagram"]["components"]), 4)

    def test_get_response_suppresses_diagram_for_greeting(self):
        res = self.engine.get_response("Hello!")
        self.assertIsNone(res.get("diagram"))

    def test_query_rag_attaches_diagram(self):
        res = self.engine.query_rag("Show Kubernetes cluster architecture", session_id="test_diag_rag_session")
        self.assertIn("diagram", res)
        self.assertIsNotNone(res.get("diagram"))
        self.assertEqual(res["diagram"]["id"], "devops_kubernetes_architecture")

    def test_query_llm_attaches_diagram(self):
        res = self.engine.query_llm("Explain TCP three-way handshake with diagram", session_id="test_diag_llm_session")
        self.assertIn("diagram", res)
        self.assertIsNotNone(res.get("diagram"))
        self.assertEqual(res["diagram"]["id"], "net_tcp_handshake")


class TestDiagramRESTEndpoints(unittest.TestCase):
    """Verifies /api/diagrams and /api/diagrams/<id> Flask endpoints."""

    @classmethod
    def setUpClass(cls):
        flask_app_module.app.config["TESTING"] = True
        cls.client = flask_app_module.app.test_client()

    def test_get_all_diagrams_endpoint(self):
        response = self.client.get("/api/diagrams")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["count"], 28)
        self.assertEqual(len(data["diagrams"]), 28)

    def test_filter_diagrams_by_domain_endpoint(self):
        # AWS domain filter
        aws_res = self.client.get("/api/diagrams?domain=aws")
        self.assertEqual(aws_res.status_code, 200)
        aws_data = aws_res.get_json()
        self.assertEqual(aws_data["count"], 10)
        self.assertTrue(all(d["domain"] == "aws" for d in aws_data["diagrams"]))

        # Linux domain filter
        linux_res = self.client.get("/api/diagrams?domain=linux")
        self.assertEqual(linux_res.status_code, 200)
        linux_data = linux_res.get_json()
        self.assertEqual(linux_data["count"], 4)

        # Networking domain filter
        net_res = self.client.get("/api/diagrams?domain=networking")
        self.assertEqual(net_res.status_code, 200)
        net_data = net_res.get_json()
        self.assertEqual(net_data["count"], 8)

        # DevOps domain filter
        devops_res = self.client.get("/api/diagrams?domain=devops")
        self.assertEqual(devops_res.status_code, 200)
        devops_data = devops_res.get_json()
        self.assertEqual(devops_data["count"], 6)

    def test_get_single_diagram_by_id_endpoint(self):
        response = self.client.get("/api/diagrams/aws_vpc_architecture")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        diag = data["diagram"]
        self.assertEqual(diag["id"], "aws_vpc_architecture")
        self.assertEqual(diag["title"], "AWS Virtual Private Cloud (VPC) Architecture")
        self.assertGreaterEqual(len(diag["components"]), 4)

    def test_get_single_diagram_not_found(self):
        response = self.client.get("/api/diagrams/non_existent_diagram_id")
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertIn("not found", data["error"].lower())

    def test_chat_endpoint_returns_diagram_payload(self):
        response = self.client.post("/chat", json={
            "message": "Explain AWS VPC architecture with diagram"
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("diagram", data)
        self.assertIsNotNone(data["diagram"])
        self.assertEqual(data["diagram"]["id"], "aws_vpc_architecture")


if __name__ == "__main__":
    unittest.main()
