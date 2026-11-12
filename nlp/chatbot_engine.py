"""
Chatbot Engine Module for AI Cloud & IT Support Assistant.

This module implements a hybrid NLP chatbot engine combining:
1. High-precision conversational intent matching (greetings, farewells, gratitude,
   identity questions, and small talk) with natural multi-response variations.
2. Scikit-learn TF-IDF Vectorizer and Cosine Similarity for technical domain retrieval
   (AWS Cloud, Linux administration, Networking protocols, and DevOps troubleshooting).
"""

import json
import os
import random
import re
from typing import Any, Dict, List, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .knowledge_loader import KnowledgeLoader
from .semantic_engine import SemanticSearchEngine, TechnicalNormalizer
from .conversation_manager import ConversationManager

try:
    from rag.rag_pipeline import RAGPipeline
    from rag.llm_providers import BaseLLMProvider, get_llm_provider
except ImportError:
    import sys
    _proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _proj_root not in sys.path:
        sys.path.insert(0, _proj_root)
    from rag.rag_pipeline import RAGPipeline
    from rag.llm_providers import BaseLLMProvider, get_llm_provider

try:
    from online.online_retriever import OnlineRetriever
    from online.hybrid_synthesizer import HybridSynthesizer
    from online.doc_sources import OfficialDocRouter
except ImportError:
    import sys
    _proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _proj_root not in sys.path:
        sys.path.insert(0, _proj_root)
    from online.online_retriever import OnlineRetriever
    from online.hybrid_synthesizer import HybridSynthesizer
    from online.doc_sources import OfficialDocRouter

try:
    from diagrams.diagram_selector import DiagramSelector
except ImportError:
    import sys
    _proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _proj_root not in sys.path:
        sys.path.insert(0, _proj_root)
    from diagrams.diagram_selector import DiagramSelector

try:
    from nlp.troubleshooting_engine import TroubleshootingEngine
except ImportError:
    try:
        from .troubleshooting_engine import TroubleshootingEngine
    except ImportError:
        import sys
        _proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if _proj_root not in sys.path:
            sys.path.insert(0, _proj_root)
        from nlp.troubleshooting_engine import TroubleshootingEngine

try:
    from nlp.document_manager import DocumentManager, DocumentSecurityError
except ImportError:
    try:
        from .document_manager import DocumentManager, DocumentSecurityError
    except ImportError:
        import sys
        _proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if _proj_root not in sys.path:
            sys.path.insert(0, _proj_root)
        from nlp.document_manager import DocumentManager, DocumentSecurityError



class ChatbotEngine:
    """Hybrid retrieval-based NLP chatbot engine powered by Scikit-learn."""

    # Conversational intent tags prioritized for natural dialogue
    CONVERSATIONAL_TAGS = {
        "conversation_starters",
        "greetings",
        "farewells",
        "gratitude",
        "basic_conversations",
        "small_talk",
    }

    # Core technical keywords to prevent technical questions from matching conversational rules
    TECHNICAL_KEYWORDS = {
        "ec2", "s3", "iam", "vpc", "cidr", "subnet", "subnets", "subnetting",
        "linux", "chmod", "chown", "pwd", "whoami", "which", "df", "free",
        "grep", "find", "history", "alias", "unalias", "top", "htop", "ps", "kill",
        "dns", "tcp", "udp", "ip", "ipv4", "ipv6", "http", "https", "port", "ports",
        "docker", "container", "containers", "jenkins", "pipeline", "ci", "cd",
        "troubleshoot", "troubleshooting", "ssh", "502", "gateway", "permission"
    }

    # Regex patterns for conversation starters
    DOUBT_PATTERNS = [
        r"^(i\s+(have|got|have\s+got)|have|got|there\s+is)?\s*(a|an|one|some|just\s+a|just\s+one)?\s*(small|quick)?\s*(doubt|doubts)$",
        r"^(can|may|could)\s+(i|you)\s+(ask|clear)\s+(a|an|one|my)?\s*(small|quick)?\s*(doubt|doubts)$",
        r"^clear\s+(my|a|this)\s+(doubt|doubts)$",
    ]

    QUESTION_PATTERNS = [
        r"^(i\s+(have|got|have\s+got)|have|got|there\s+is)?\s*(a|an|one|some|just\s+a|just\s+one)?\s*(quick|small|simple|short)?\s*(question|questions|query|queries)$",
        r"^(can|may|could)\s+i\s+(ask|raise)\s+(a|an|one)?\s*(quick|small)?\s*(question|query)$",
    ]

    ASK_PATTERNS = [
        r"^(can|may|could)\s+i\s+(ask|ask\s+you)(\s+(something|anything|one\s+thing|a\s+thing))?$",
        r"^i\s+(want|would\s+like|\'d\s+like)\s+to\s+ask(\s+you)?(\s+(something|anything|one\s+thing|a\s+question))?$",
    ]

    HELP_PATTERNS = [
        r"^(i\s+)?(need|require)\s+(your\s+|some\s+)?(help|assistance)$",
        r"^(can|could)\s+you\s+(please\s+)?(help|assist)(\s+me)?(\s+out)?(\s+please)?$",
        r"^(please\s+)?help(\s+me)?(\s+out)?(\s+please)?$",
        r"^(i\s+need|can\s+you\s+help\s+me\s+with)\s+(help\s+with\s+)?something$",
    ]

    FREE_PATTERNS = [
        r"^(are\s+you|you)\s+(free|available)(\s+(now|right\s+now|today|to\s+talk|to\s+help|to\s+chat))?$",
    ]

    LISTEN_PATTERNS = [
        r"^(hey\s+|please\s+|just\s+)?listen(\s+(to\s+me|up|please))?$",
        r"^(are\s+you|can\s+you)\s+listening(\s+to\s+me)?$",
        r"^(can\s+you\s+)?listen\s+to\s+me$",
    ]

    TELL_PATTERNS = [
        r"^(can\s+you\s+|please\s+)?tell\s+me\s+(something|anything)(\s+(new|interesting|cool))?$",
        r"^(can\s+you\s+|please\s+)?(say\s+(something|anything)(\s+to\s+me)?|talk\s+to\s+me)$",
    ]

    THERE_PATTERNS = [
        r"^(are\s+you|you)\s+there(\s+(now|today|right\s+now))?$",
        r"^(are\s+you\s+)?still\s+there$",
        r"^anyone\s+(there|here)$",
    ]

    # Follow-up intent recognition patterns
    FOLLOWUP_EXAMPLE_PATTERNS = [
        r"^(can\s+you\s+|please\s+)?(give|show|provide)(\s+me)?\s+(an\s+|some\s+)?example(s)?(\s+please)?$",
        r"^example(s)?(\s+please)?$",
        r"^(can\s+i\s+see|show\s+me)\s+(an\s+)?example$",
        r"^practical\s+example(s)?$",
    ]

    FOLLOWUP_SIMPLE_PATTERNS = [
        r"^(can\s+you\s+|please\s+)?explain(\s+this|\s+it)?\s+in\s+simple\s+(words|terms)(\s+please)?$",
        r"^(can\s+you\s+|please\s+)?explain(\s+this|\s+it)?\s+simply(\s+please)?$",
        r"^(make|keep)\s+it\s+simple$",
        r"^in\s+simple\s+(words|terms)$",
        r"^simple\s+words$",
        r"^(explain\s+)?like\s+i(\s+a)?m\s+5$",
        r"^eli5$",
    ]

    FOLLOWUP_MORE_PATTERNS = [
        r"^(can\s+you\s+|please\s+)?(explain|tell\s+me)\s+more(\s+about\s+it|\s+please)?$",
        r"^tell\s+me\s+more$",
        r"^(can\s+you\s+|please\s+)?elaborate(\s+on\s+this|\s+on\s+it|\s+more)?$",
        r"^(give\s+me\s+|more\s+)?details(\s+please)?$",
        r"^more\s+details$",
        r"^continue(\s+please)?$",
    ]

    FOLLOWUP_WHY_PATTERNS = [
        r"^why(\s+is\s+that|\s+so|\s+please)?$",
        r"^why\s+(do\s+we\s+use|is\s+it\s+used|do\s+we\s+need|is\s+it\s+needed|use)(\s+this|\s+it)?$",
        r"^why\s+is\s+it\s+important$",
        r"^what\s+is\s+the\s+(benefit|advantage|purpose|reason)$",
    ]

    FOLLOWUP_HOW_PATTERNS = [
        r"^how\s+does\s+(it|this)\s+work(\s+under\s+the\s+hood)?$",
        r"^how\s+it\s+works$",
        r"^how\s+do\s+they\s+work$",
        r"^how\s+does\s+that\s+work$",
    ]

    FOLLOWUP_DIFF_PATTERNS = [
        r"^what\s+is\s+the\s+difference$",
        r"^what\s+is\s+the\s+difference\s+(between\s+them)?$",
        r"^how\s+does\s+(it|this)\s+differ$",
        r"^compare(\s+them)?$",
        r"^difference$",
    ]

    FOLLOWUP_COMPONENTS_PATTERNS = [
        r"^(what\s+are\s+)?(its|the|these|their)?\s*(core\s+|main\s+)?components(\s+of\s+it)?(\s+please)?$",
        r"^(what\s+are\s+)?(its|the|these|their)?\s*(core\s+|main\s+)?(parts|elements|building\s+blocks)(\s+please)?$",
        r"^(what\s+does\s+it\s+consist\s+of|what\s+is\s+it\s+composed\s+of)(\s+please)?$",
        r"^components(\s+please)?$",
        r"^what\s+are\s+its\s+components$",
        r"^what\s+are\s+the\s+components$",
    ]

    # Contextual knowledge for smart follow-ups across technical domains
    FOLLOWUP_KNOWLEDGE = {
        "aws_ec2": {
            "example": (
                "Here is a practical AWS EC2 deployment example:\n\n"
                "• **Scenario**: Hosting a Flask/Node.js web application.\n"
                "• **Workflow Steps**:\n"
                "  1. Choose an AMI: `Ubuntu Server 22.04 LTS` (free-tier eligible).\n"
                "  2. Select Instance Type: `t3.micro` (2 vCPUs, 1 GiB RAM for light workloads).\n"
                "  3. Configure Security Group: Allow inbound Port 22 (SSH) from your IP and Ports 80/443 (HTTP/HTTPS) from anywhere.\n"
                "  4. Connect via terminal:\n"
                "     ```bash\n"
                "     chmod 400 my-key.pem\n"
                "     ssh -i my-key.pem ubuntu@<EC2-Public-IP>\n"
                "     ```\n"
                "  5. Install packages, pull your Git repo, and run your web service behind systemd or Nginx."
            ),
            "simple_words": (
                "In simple words: EC2 is like renting a virtual computer in Amazon's data center instead of buying and maintaining a physical server in your office. "
                "You can turn it on in 30 seconds, pick how much RAM and CPU it has, install whatever OS you like, and only pay for the exact minutes you use it."
            ),
            "why": (
                "Why use AWS EC2 instead of on-premises hardware?\n\n"
                "• **Zero Capital Expenditure**: No purchasing expensive physical server racks, power generators, or cooling.\n"
                "• **Instant Scalability**: Upgrade from 1 GB RAM to 128 GB RAM with a reboot, or use Auto Scaling to add servers automatically during traffic spikes.\n"
                "• **Global Footprint**: Spin up virtual machines in 30+ AWS regions across North America, Europe, and Asia in minutes."
            ),
            "how_it_works": (
                "How EC2 works under the hood:\n\n"
                "1. **Hypervisor Slicing**: AWS physical servers run high-performance Nitro hypervisors, dividing physical hardware into isolated virtual machines.\n"
                "2. **AMIs**: Operating system snapshots containing kernel, libraries, and launch scripts.\n"
                "3. **Network & EBS**: Virtual network cards (ENIs) connect to your VPC, while Elastic Block Store (EBS) attaches network-persisted SSD storage."
            ),
            "more": (
                "More key EC2 capabilities:\n\n"
                "• **Spot Instances**: Bid on unused AWS capacity for up to 90% discount (ideal for batch jobs).\n"
                "• **Reserved Instances / Savings Plans**: Commit to 1-3 years for up to 72% cost savings.\n"
                "• **Instance Families**: Compute-optimized (`C`), Memory-optimized (`R`), Storage-optimized (`I`), and General-purpose (`T`/`M`)."
            ),
            "difference": (
                "EC2 Instances vs AWS Lambda:\n\n"
                "• **AWS EC2**: Persistent virtual server where you control the OS, runtime, and background daemons (ideal for sustained workloads, long-running services, and legacy apps).\n"
                "• **AWS Lambda**: Serverless event-driven compute where AWS provisions and scales containers automatically, billing only for millisecond execution time."
            ),
        },
        "aws_s3": {
            "example": (
                "Here is a practical AWS S3 example:\n\n"
                "• **Static Website Hosting**:\n"
                "  1. Create a globally unique bucket: `my-portfolio-app-2026`.\n"
                "  2. Upload `index.html`, `style.css`, and images.\n"
                "  3. Enable 'Static Website Hosting' in bucket properties.\n"
                "  4. Add a public read Bucket Policy for `s3:GetObject`.\n"
                "  5. Your site is globally accessible via the S3 website endpoint without running a single virtual server!"
            ),
            "simple_words": (
                "In simple words: S3 is like an infinite cloud drive for your applications. "
                "You create top-level folders called 'Buckets', upload any files ('Objects'), and each file gets its own unique web address to download anytime."
            ),
            "why": (
                "Why use S3 for file storage?\n\n"
                "• **11 Nines Durability (99.999999999%)**: Data is automatically replicated across multiple physical Availability Zones.\n"
                "• **Infinite Scaling**: Never worry about running out of disk space; S3 scales automatically from 1 MB to petabytes.\n"
                "• **Cost Optimization**: Transition older backups to S3 Glacier for pennies per gigabyte per month."
            ),
            "how_it_works": (
                "How S3 works:\n\n"
                "• **Object Architecture**: S3 stores data as objects (file data + metadata + key), not in traditional hierarchical filesystem blocks.\n"
                "• **RESTful Interface**: All operations (read, write, delete) operate via standard HTTP `GET`, `PUT`, `DELETE` API requests."
            ),
            "more": (
                "More S3 features:\n\n"
                "• **Lifecycle Rules**: Automatically move files to Glacier after 30 days and delete after 365 days.\n"
                "• **Versioning**: Protect against accidental deletes or ransomware by keeping previous file revisions.\n"
                "• **Cross-Region Replication**: Replicate critical backups to another geographic AWS region for disaster recovery."
            ),
            "difference": (
                "S3 Object Storage vs EBS Block Storage:\n\n"
                "• **Amazon S3**: Object storage accessible globally via HTTP/HTTPS APIs. Infinite capacity, ideal for images, backups, and static website hosting.\n"
                "• **Amazon EBS**: Block storage attached directly to a single EC2 instance like a local SSD hard drive, ideal for database files and operating system root volumes."
            ),
        },
        "aws_iam": {
            "example": (
                "Here is a practical AWS IAM example:\n\n"
                "• **Scenario**: An EC2 application needs to read invoices from an S3 bucket.\n"
                "• **Best Practice Solution**:\n"
                "  1. Author an IAM Role named `EC2InvoiceReader`.\n"
                "  2. Trust Policy allows `ec2.amazonaws.com` to assume the role.\n"
                "  3. Permission Policy grants `s3:GetObject` on `arn:aws:s3:::my-invoices/*`.\n"
                "  4. Attach role to EC2 via an Instance Profile. No hardcoded AWS access keys on the server!"
            ),
            "simple_words": (
                "In simple words: IAM is the security guard of your AWS account. "
                "It verifies your identity card (Authentication) to see who you are, and checks the permission rules (Authorization) to decide which services you are allowed to touch."
            ),
            "why": (
                "Why is IAM critical?\n\n"
                "• **Root Account Protection**: Keep your master root account locked with MFA and never use it for daily tasks.\n"
                "• **Principle of Least Privilege**: Grant team members only the minimum access needed for their job, limiting damage if a laptop is lost or a key is leaked."
            ),
            "how_it_works": (
                "How IAM evaluates requests:\n\n"
                "1. Default is Deny for all API calls.\n"
                "2. Explicit Deny in any policy immediately overrides everything.\n"
                "3. If there is an explicit Allow and no Deny, access is granted."
            ),
            "difference": (
                "IAM User vs IAM Role:\n\n"
                "• **IAM User**: Permanent credentials (password, access keys) for human team members.\n"
                "• **IAM Role**: Temporary credentials issued by STS without passwords, assumed by EC2, Lambda, or cross-account entities."
            ),
            "more": (
                "More IAM capabilities:\n\n"
                "• **IAM Groups**: Apply policies collectively to teams (e.g. `Developers`, `DevOpsAdmins`).\n"
                "• **Access Analyzer**: Identifies resources shared outside your AWS account.\n"
                "• **Credential Rotation**: Best practice is to rotate access keys every 90 days."
            ),
            "components": (
                "The core components of **AWS Identity and Access Management (IAM)** are:\n\n"
                "1. **IAM Users**: Individual identities (people or applications) created in your AWS account with permanent credentials (passwords and access keys).\n"
                "2. **IAM Groups**: Collections of IAM users used to specify permissions for multiple users simultaneously (e.g. `Developers`, `SecurityAuditors`).\n"
                "3. **IAM Roles**: Secure identities that can be assumed by trusted entities (like EC2 instances, Lambda functions, or other AWS accounts) for temporary STS security credentials without storing permanent access keys.\n"
                "4. **IAM Policies**: JSON documents defining explicit Allow or Deny permissions that attach to Users, Groups, or Roles."
            ),
        },
        "aws_vpc": {
            "example": (
                "Here is a practical AWS VPC example:\n\n"
                "• **Two-Tier Web Architecture**:\n"
                "  1. **VPC CIDR**: `10.0.0.0/16`\n"
                "  2. **Public Subnet (`10.0.1.0/24`)**: Connected to an Internet Gateway (IGW). Hosts your public web server.\n"
                "  3. **Private Subnet (`10.0.2.0/24`)**: Has no direct internet route. Hosts your MySQL database.\n"
                "  4. Traffic flow: Internet reaches web server only; web server queries database internally over private IP."
            ),
            "simple_words": (
                "In simple words: A VPC is your own private, fenced-off network inside the AWS cloud. "
                "You build the fences, decide which doors open to the public internet, and keep your sensitive databases safely hidden inside."
            ),
            "why": (
                "Why use a VPC?\n\n"
                "• **Security & Isolation**: Protects sensitive databases from direct internet exposure.\n"
                "• **Enterprise Connectivity**: Connect your AWS resources to on-premises enterprise data centers over secure Site-to-Site VPN or AWS Direct Connect."
            ),
            "how_it_works": (
                "How VPC routing works:\n\n"
                "• **Subnets**: Subdivisions of your IP range in specific Availability Zones.\n"
                "• **Route Tables**: Route lists directing traffic (e.g. `0.0.0.0/0 -> igw-xxxx` for public subnets).\n"
                "• **NAT Gateways**: Allow private instances to download security updates without receiving inbound internet connections."
            ),
            "more": (
                "More VPC networking features:\n\n"
                "• **Security Groups**: Stateful firewalls at the EC2 instance level.\n"
                "• **Network ACLs**: Stateless firewalls at the subnet boundary level.\n"
                "• **VPC Peering**: Connect two different VPCs together over AWS private fiber."
            ),
            "difference": (
                "Security Groups vs Network ACLs (NACLs):\n\n"
                "• **Security Groups**: Stateful virtual firewalls at the EC2 instance level. Return traffic is automatically allowed regardless of inbound rules.\n"
                "• **Network ACLs**: Stateless subnet-level firewalls. Inbound and outbound traffic rules must be explicitly configured."
            ),
            "components": (
                "The key components of an **AWS Virtual Private Cloud (VPC)** are:\n\n"
                "1. **Subnets (Public & Private)**: Segmented IP ranges inside Availability Zones.\n"
                "2. **Internet Gateway (IGW)**: Connects public subnets to the public internet.\n"
                "3. **Route Tables**: Sets of rules determining where network traffic is directed.\n"
                "4. **NAT Gateway**: Allows private subnet instances outbound internet access without exposing them to inbound connections.\n"
                "5. **Security Groups & NACLs**: Stateful instance-level firewalls (Security Groups) and stateless subnet-level firewalls (Network ACLs)."
            ),
        },
        "linux_commands": {
            "example": (
                "Practical Linux command line examples:\n\n"
                "```bash\n"
                "# 1. Search for error patterns in logs with line numbers:\n"
                "grep -in \"error\" /var/log/syslog\n\n"
                "# 2. Check disk usage in human-readable gigabytes:\n"
                "df -h\n\n"
                "# 3. Check physical RAM and swap memory usage:\n"
                "free -h\n\n"
                "# 4. Find all .conf files modified in the last 24 hours:\n"
                "find /etc -name \"*.conf\" -mtime -1\n\n"
                "# 5. Check listening network ports and services:\n"
                "sudo ss -tulpn\n"
                "```"
            ),
            "simple_words": (
                "In simple words: Linux commands are text instructions you type into a terminal window to control the computer directly without needing a mouse or graphical desktop. "
                "It is faster, consumes almost no memory, and allows automating tasks through shell scripts."
            ),
            "why": (
                "Why learn Linux commands?\n\n"
                "• **Industry Standard**: More than 90% of cloud servers, containers, and web infrastructure run Linux.\n"
                "• **Headless Operation**: Cloud servers run without a GUI (graphical user interface) to dedicate 100% of RAM and CPU to applications.\n"
                "• **Automation**: Commands can be piped (`|`) and chained together into powerful deployment scripts."
            ),
            "how_it_works": (
                "How Linux executes commands:\n\n"
                "1. Shell (`bash`/`zsh`) parses input.\n"
                "2. Resolves aliases and shell builtins.\n"
                "3. Searches executable paths in `$PATH`.\n"
                "4. Forks a process and executes binary with system calls (`fork`, `execve`)."
            ),
            "more": (
                "Key daily Linux utilities:\n\n"
                "• **`top` / `htop`**: Real-time interactive CPU and memory monitoring.\n"
                "• **`tail -f /var/log/nginx/error.log`**: Stream real-time log output.\n"
                "• **`tar -czvf backup.tar.gz /folder`**: Create compressed archive backups."
            ),
            "difference": (
                "Linux Shell Builtins vs External Commands:\n\n"
                "• **Builtin Commands**: Built directly into the shell binary (`cd`, `pwd`, `alias`, `exit`). Fast execution with zero process fork overhead.\n"
                "• **External Commands**: Separate executable binary files located on disk in `$PATH` (`/bin/ls`, `/usr/bin/grep`, `/usr/bin/find`)."
            ),
        },
        "linux_permissions": {
            "example": (
                "Practical `chmod` & `chown` permission examples:\n\n"
                "```bash\n"
                "# 1. Set AWS EC2 SSH key permissions (read-only for owner):\n"
                "chmod 400 my-key.pem\n\n"
                "# 2. Make deployment script executable:\n"
                "chmod 755 deploy.sh\n\n"
                "# 3. Standard secure web directory permissions:\n"
                "sudo chmod 755 /var/www/html\n"
                "sudo chown -R www-data:www-data /var/www/html\n"
                "```"
            ),
            "simple_words": (
                "In simple words: Linux permissions are three numbers for three categories of people: Owner, Group, and Everyone else. "
                "Each number is calculated from Read (4), Write (2), and Execute (1). For example, 7 means 4+2+1 (full access), and 5 means 4+1 (read and execute, but no editing)."
            ),
            "why": (
                "Why are Linux permissions important?\n\n"
                "• **Security**: Prevents unauthorized users or compromised web apps from reading confidential passwords or modifying system binaries.\n"
                "• **System Integrity**: Protects critical files like `/etc/shadow` from being read by unprivileged users."
            ),
            "how_it_works": (
                "How Linux evaluates permissions:\n\n"
                "• Every file inode stores 9 permission bits: `rwxrwxrwx` (User, Group, Other).\n"
                "• Kernel checks identity: If user ID matches file owner, User bits apply. Else if group matches, Group bits apply. Otherwise, Other bits apply."
            ),
            "more": (
                "Important permission safety tips:\n\n"
                "• **Never use `chmod 777` in production**: It gives anyone the ability to rewrite or execute code on your server.\n"
                "• **SSH Key Rule**: SSH rejects keys with permissions broader than `400` or `600` for security."
            ),
            "difference": (
                "chmod vs chown:\n\n"
                "• **`chmod` (Change Mode)**: Modifies access permissions (read `4`, write `2`, execute `1`) for User, Group, and Others.\n"
                "• **`chown` (Change Owner)**: Changes user and group ownership of files and directories (e.g. `chown -R www-data:www-data /var/www`)."
            ),
        },
        "linux_processes": {
            "example": (
                "Practical Linux Process Management commands:\n\n"
                "```bash\n"
                "# 1. List all active processes with CPU and memory usage:\n"
                "ps aux | head -20\n\n"
                "# 2. Find process ID by service name:\n"
                "pgrep -l nginx\n\n"
                "# 3. Gracefully stop a service process (SIGTERM):\n"
                "kill -15 <PID>\n\n"
                "# 4. Force kill a hung process (SIGKILL):\n"
                "kill -9 <PID>\n"
                "```"
            ),
            "simple_words": (
                "In simple words: A process is any program or command currently executing in the computer's memory. Every command you run in the terminal launches a process with its own unique Process ID (PID)."
            ),
            "why": (
                "Why monitor and manage Linux processes?\n\n"
                "• **Resource Optimization**: Identify rogue processes consuming 100% CPU or leaking RAM before servers crash.\n"
                "• **High Availability**: Restart failed background services and keep web servers healthy."
            ),
            "how_it_works": (
                "How Linux manages processes:\n\n"
                "• When Linux boots, `systemd` (PID 1) is launched as the root ancestor of all processes.\n"
                "• New processes are created via `fork()` (cloning parent) and `execve()` (replacing code with new binary).\n"
                "• The kernel tracks process status in the virtual `/proc` filesystem."
            ),
            "difference": (
                "SIGTERM (15) vs SIGKILL (9):\n\n"
                "• **SIGTERM (`kill -15 <PID>`)**: Polite request asking the process to finish active transactions, close files, and exit cleanly.\n"
                "• **SIGKILL (`kill -9 <PID>`)**: Kernel forcibly removes process from memory immediately without cleanup."
            ),
            "more": (
                "Key process utilities:\n\n"
                "• **`systemctl status <service>`**: Check systemd daemon health.\n"
                "• **`htop`**: Interactive, colorized process viewer.\n"
                "• **`nice` and `renice`**: Adjust CPU scheduling priority."
            ),
        },
        "networking_ip": {
            "example": (
                "Practical IP address examples:\n\n"
                "• **Public IP**: `54.210.12.34` (globally routable on the internet, assigned to an AWS EC2 instance or website).\n"
                "• **Private IP**: `10.0.1.25` (used inside your VPC subnet; inaccessible from the outside internet).\n"
                "• **Loopback / Localhost**: `127.0.0.1` (points back to your local computer, used for testing servers locally)."
            ),
            "simple_words": (
                "In simple words: An IP address is like the digital postal address of a computer. "
                "Just like a letter needs a street address to reach your home mailbox, network packets need IP addresses to reach the right server across the internet."
            ),
            "why": (
                "Why do we need Public vs Private IPs?\n\n"
                "• **Address Conservation**: IPv4 has only ~4.3 billion addresses. Private IP ranges (RFC 1918) allow millions of home and cloud networks to reuse addresses internally.\n"
                "• **Security**: Private IPs cannot be reached directly by internet attackers."
            ),
            "difference": (
                "IPv4 vs IPv6:\n\n"
                "• **IPv4**: 32-bit format (`192.168.1.1`), ~4.3 billion total addresses.\n"
                "• **IPv6**: 128-bit hexadecimal format (`2001:0db8::1`), virtually infinite addresses, eliminating the need for NAT."
            ),
            "how_it_works": (
                "How IP routing works:\n\n"
                "• Routers inspect the destination IP address in the packet header.\n"
                "• Using routing tables and longest prefix matching, routers forward packets hop-by-hop across internet backbones to destination networks."
            ),
            "more": (
                "More on IP Addressing:\n\n"
                "• **RFC 1918 Private Ranges**: `10.0.0.0/8`, `172.16.0.0/12`, and `192.168.0.0/16`.\n"
                "• **Static vs Dynamic IP**: Static IPs remain constant (vital for servers), while Dynamic IPs are assigned temporarily by DHCP.\n"
                "• **Elastic IP (AWS)**: A static, public IPv4 address designed for dynamic cloud rerouting."
            ),
        },
        "networking_dns": {
            "example": (
                "Practical DNS Resolution workflow:\n\n"
                "When you navigate to `https://www.example.com`:\n"
                "1. Browser checks local DNS cache.\n"
                "2. Recursive Resolver queries the Root Nameserver (`.`).\n"
                "3. Root points to the `.com` TLD Nameserver.\n"
                "4. TLD server points to Authoritative Nameserver (e.g., AWS Route 53).\n"
                "5. Route 53 returns the A Record (`93.184.216.34`), and the browser connects."
            ),
            "simple_words": (
                "In simple words: DNS is the internet's phonebook. Humans remember names like 'google.com', but servers communicate using IP numbers like '142.250.190.46'. DNS translates names into numbers in milliseconds."
            ),
            "why": (
                "Why is DNS essential in Cloud Computing?\n\n"
                "• **User Experience**: Users don't need to memorize changing numeric IP addresses.\n"
                "• **Traffic Management**: Services like AWS Route 53 provide latency-based routing, geo-routing, and automatic health-check failover across regions."
            ),
            "how_it_works": (
                "How DNS lookup works:\n\n"
                "• Operates primarily on UDP Port 53 for fast queries.\n"
                "• Traversal hierarchy: Client -> Recursive Resolver -> Root (`.`) -> TLD (`.com`) -> Authoritative Nameserver -> Client Cache (TTL)."
            ),
            "difference": (
                "A Record vs CNAME Record:\n\n"
                "• **A Record**: Maps a domain directly to an IPv4 address (e.g. `example.com` -> `93.184.216.34`).\n"
                "• **CNAME Record**: Maps an alias hostname to another domain name (e.g. `www.example.com` -> `example.com`)."
            ),
            "more": (
                "Common DNS record types:\n\n"
                "• **AAAA**: IPv6 mapping.\n"
                "• **MX**: Mail exchange servers.\n"
                "• **TXT**: Domain verification (SPF, DKIM, SSL certificates).\n"
                "• **TTL (Time to Live)**: How long DNS resolvers cache the answer."
            ),
        },
        "networking_tcp_ip": {
            "example": (
                "Practical TCP vs UDP examples in daily IT:\n\n"
                "• **TCP Use Cases**: Web browsing (HTTP/HTTPS ports 80/443), file transfers (SFTP port 22), and database queries (MySQL port 3306). Every byte must be delivered reliably.\n"
                "• **UDP Use Cases**: Live video streaming (Zoom, Twitch), multiplayer gaming, and DNS lookups (port 53). Low latency matters more than a single dropped frame."
            ),
            "simple_words": (
                "In simple words: TCP is like a phone call (both people say hello, confirm they can hear each other, and verify every sentence). "
                "UDP is like shouting through a megaphone (fast, broadcasts immediately, but doesn't check if anyone heard)."
            ),
            "difference": (
                "TCP vs UDP Comparison:\n\n"
                "| Feature | TCP | UDP |\n"
                "|---|---|---|\n"
                "| **Connection** | Connection-oriented (3-way handshake) | Connectionless |\n"
                "| **Reliability** | Guaranteed delivery & sequencing | Best-effort, packets can drop |\n"
                "| **Speed** | Slower (acknowledgment overhead) | Ultra-fast (low overhead) |\n"
                "| **Common Ports** | 80/443 (HTTP/S), 22 (SSH) | 53 (DNS), 123 (NTP) |"
            ),
            "how_it_works": (
                "How the TCP 3-Way Handshake works:\n\n"
                "1. **SYN**: Client sends synchronize packet to server requesting connection.\n"
                "2. **SYN-ACK**: Server acknowledges and sends its own synchronize packet.\n"
                "3. **ACK**: Client acknowledges server response. Connection is now established."
            ),
            "why": (
                "Why choose TCP over UDP?\n\n"
                "• **Data Integrity**: Automatically detects dropped packets and retransmits them.\n"
                "• **Flow & Congestion Control**: Prevents a fast sender from overwhelming a slow receiver or a congested network."
            ),
            "more": (
                "More TCP/IP details:\n\n"
                "• **TCP Windowing**: Dynamically adjusts how many packets can be sent before waiting for an ACK.\n"
                "• **Common Ports**: SSH (22), DNS (53), HTTP (80), HTTPS (443), MySQL (3306).\n"
                "• **Packet Inspection**: Tools like `tcpdump` and `Wireshark` allow analyzing live packets on network interfaces."
            ),
        },
        "networking_subnetting": {
            "example": (
                "Practical CIDR Subnetting in AWS VPC:\n\n"
                "• **VPC Range**: `10.0.0.0/16` (65,536 total IP addresses).\n"
                "• Subnets created:\n"
                "  - `10.0.1.0/24`: 256 total IPs -> 251 usable (Public Subnet for web servers).\n"
                "  - `10.0.2.0/24`: 256 total IPs -> 251 usable (Private Subnet for databases).\n"
                "• **AWS Rule**: AWS always reserves **5 IPs** in every subnet (`.0` network, `.1` VPC router, `.2` DNS, `.3` future, `.255` broadcast)."
            ),
            "simple_words": (
                "In simple words: Subnetting is like dividing a large office floor into smaller private cubicles and rooms with locked doors between them so teams don't distract each other."
            ),
            "why": (
                "Why do we subnet in cloud networks?\n\n"
                "• **Security Isolation**: Keeps private databases away from public web servers.\n"
                "• **Network Performance**: Reduces broadcast storms by keeping traffic local to smaller subnets."
            ),
            "how_it_works": (
                "How CIDR notation works:\n\n"
                "• In `10.0.1.0/24`, `/24` means the first 24 bits are locked for the network ID.\n"
                "• Remaining bits for hosts: $32 - 24 = 8$ bits.\n"
                "• Total addresses: $2^8 = 256$."
            ),
            "difference": (
                "Public Subnet vs Private Subnet:\n\n"
                "• **Public Subnet**: Route table points `0.0.0.0/0` to an Internet Gateway (IGW). Instances receive internet traffic directly.\n"
                "• **Private Subnet**: No direct route to an Internet Gateway. Outbound traffic must pass through a NAT Gateway."
            ),
            "more": (
                "Subnetting quick reference:\n\n"
                "• `/24`: 256 addresses (251 usable in AWS)\n"
                "• `/28`: 16 addresses (11 usable in AWS)\n"
                "• `/16`: 65,536 addresses (standard VPC size)\n"
                "• **AWS Reserved IPs**: `.0` (Network), `.1` (VPC Router), `.2` (DNS), `.3` (Future use), `.255` (Broadcast)."
            ),
        },
        "docker": {
            "example": (
                "Practical Docker container example:\n\n"
                "```dockerfile\n"
                "# Dockerfile\n"
                "FROM python:3.11-slim\n"
                "WORKDIR /app\n"
                "COPY requirements.txt .\n"
                "RUN pip install --no-cache-dir -r requirements.txt\n"
                "COPY . .\n"
                "EXPOSE 5000\n"
                "CMD [\"python\", \"app.py\"]\n"
                "```\n\n"
                "```bash\n"
                "# Build image:\n"
                "docker build -t cloud-app:1.0 .\n\n"
                "# Run container in background on port 5000:\n"
                "docker run -d -p 5000:5000 --name my-web-app cloud-app:1.0\n"
                "```"
            ),
            "simple_words": (
                "In simple words: Docker is like packaging an application with all its tools, libraries, and runtime inside a sealed shipping container. "
                "Anyone who receives the container can run it instantly on Windows, Mac, or Linux without installing software or dealing with missing dependencies."
            ),
            "why": (
                "Why do DevOps teams love Docker?\n\n"
                "• **Eliminates 'It works on my machine'**: Guaranteed identical runtime in development, staging, and production.\n"
                "• **Lightweight & Fast**: Containers start in seconds and share the host kernel, consuming a fraction of the RAM of virtual machines."
            ),
            "difference": (
                "Containers vs Virtual Machines:\n\n"
                "• **Virtual Machines (VMs)**: Include a full Guest OS on top of a hypervisor (heavy, gigabytes in size, minutes to boot).\n"
                "• **Containers**: Share the host OS kernel and package only the application dependencies (lightweight, megabytes in size, seconds to boot)."
            ),
            "how_it_works": (
                "How Docker works:\n\n"
                "• **Linux Namespaces**: Provide process, network, and mount isolation.\n"
                "• **cgroups**: Enforce memory and CPU resource limits.\n"
                "• **Union Filesystem (OverlayFS)**: Builds images in cached, reusable layers."
            ),
            "more": (
                "More Docker essentials:\n\n"
                "• **Docker Compose**: Define and run multi-container applications using `docker-compose.yml`.\n"
                "• **Docker Volumes**: Persist database files across container updates and restarts.\n"
                "• **Multi-stage Builds**: Minimize production image sizes by excluding compilation dependencies."
            ),
        },
        "jenkins": {
            "example": (
                "Practical Jenkins Pipeline (`Jenkinsfile`):\n\n"
                "```groovy\n"
                "pipeline {\n"
                "    agent any\n"
                "    stages {\n"
                "        stage('Build') {\n"
                "            steps { sh 'mvn clean package' }\n"
                "        }\n"
                "        stage('Test') {\n"
                "            steps { sh 'pytest tests/' }\n"
                "        }\n"
                "        stage('Deploy') {\n"
                "            steps { sh 'docker run -d -p 80:80 my-app:latest' }\n"
                "        }\n"
                "    }\n"
                "}\n"
                "```"
            ),
            "simple_words": (
                "In simple words: Jenkins is like an automated robot on a factory assembly line. "
                "Whenever a developer pushes new code to GitHub, Jenkins automatically tests it, builds the software, and deploys it to cloud servers without human error."
            ),
            "why": (
                "Why use Jenkins for CI/CD?\n\n"
                "• **Catch Bugs Early**: Runs automated unit tests on every Git commit before code reaches production.\n"
                "• **Accelerate Velocity**: Reduces manual deployment steps from hours to seconds."
            ),
            "how_it_works": (
                "How Jenkins CI/CD works:\n\n"
                "1. Developer pushes code to Git repository.\n"
                "2. Webhook triggers a Jenkins Pipeline job.\n"
                "3. Jenkins Controller dispatches work to an Agent node.\n"
                "4. Stages execute sequentially: Checkout -> Build -> Test -> Deploy."
            ),
            "difference": (
                "Continuous Integration (CI) vs Continuous Deployment (CD):\n\n"
                "• **Continuous Integration (CI)**: Automatically building and running test suites on every Git commit to catch regressions.\n"
                "• **Continuous Deployment (CD)**: Automatically releasing and deploying approved builds to production environments without human intervention."
            ),
            "more": (
                "More Jenkins features:\n\n"
                "• **Distributed Builds**: Master/Controller orchestrates jobs across remote Linux/Windows worker nodes.\n"
                "• **Plugin Ecosystem**: Over 1,800 plugins for GitHub, Slack, AWS, and Docker.\n"
                "• **Shared Libraries**: Reusable Groovy code shared across enterprise pipelines."
            ),
        },
        "troubleshooting": {
            "example": (
                "Practical troubleshooting steps for SSH error:\n\n"
                "```bash\n"
                "# Error: 'Permission denied (publickey)' on AWS EC2\n"
                "# Step 1: Restrict private key permissions:\n"
                "chmod 400 my-key.pem\n\n"
                "# Step 2: Use the correct default OS user:\n"
                "# Ubuntu: ubuntu | Amazon Linux: ec2-user | CentOS: centos\n"
                "ssh -i my-key.pem ubuntu@<EC2-Public-IP>\n"
                "```"
            ),
            "simple_words": (
                "In simple words: IT troubleshooting is like detective work. "
                "You inspect error logs for clues, verify that network doors (firewalls and ports) are open, and ensure access keys (permissions) are secure."
            ),
            "why": (
                "Why do common cloud errors occur?\n\n"
                "• **SSH Permission Denied**: SSH client refuses to authenticate if permissions on the private key file are too open.\n"
                "• **Connection Timed Out**: Almost always a Security Group or firewall blocking inbound traffic on Port 22 or 80/443.\n"
                "• **502 Bad Gateway**: Nginx web proxy is running, but the backend application server (Flask/Node.js) crashed or is not listening on the configured port."
            ),
            "how_it_works": (
                "Troubleshooting methodology:\n\n"
                "1. **Check Service Status**: `sudo systemctl status <service>`\n"
                "2. **Inspect Error Logs**: `sudo journalctl -u <service> -n 50 --no-pager`\n"
                "3. **Verify Listening Ports**: `sudo ss -tulpn`\n"
                "4. **Test Local Connectivity**: `curl -I http://127.0.0.1:5000`"
            ),
            "difference": (
                "502 Bad Gateway vs 504 Gateway Timeout:\n\n"
                "• **502 Bad Gateway**: The reverse proxy (Nginx) connected to the backend app (Node.js/Flask/Gunicorn), but received an invalid or crashed response.\n"
                "• **504 Gateway Timeout**: The reverse proxy connected to the upstream backend, but the backend took longer than the configured timeout to respond."
            ),
            "more": (
                "Essential Cloud Troubleshooting commands:\n\n"
                "• `curl -Iv http://localhost:5000`: Test local HTTP response and headers.\n"
                "• `nc -zv <host> <port>`: Test if a remote firewall/port is open without sending data.\n"
                "• `traceroute <host>`: Locate network packet drops hop-by-hop across routers."
            ),
        },
    }

    # Welcome / acknowledgement expressions (user saying welcome / no problem)
    WELCOME_PATTERNS = {
        "you are welcome",
        "welcome",
        "no problem",
        "not a problem",
        "no worries",
        "anytime",
        "you are most welcome",
        "most welcome",
    }

    GREETING_RESPONSES = [
        "Hello! I am your AI Cloud & IT Support Assistant. How can I help you with AWS, Linux, Networking, or DevOps today?",
        "Hi there! Welcome. Ready to explore cloud computing, troubleshoot a server error, or learn Linux commands? What's on your mind?",
        "Hey! I'm here to assist with your cloud architecture, networking protocols, terminal commands, and DevOps questions. How can I assist you today?",
        "Greetings! I am ready to help you with AWS services, Linux administration, and network troubleshooting. What would you like to explore?",
    ]

    # Contextual responses when user acknowledges help with "you're welcome" / "no problem"
    WELCOME_RESPONSES = [
        "Anytime! Let me know if you need help with anything else in AWS, Linux, or DevOps.",
        "Glad to assist! What technical topic would you like to explore next?",
        "Much appreciated! Feel free to ask whenever you have questions about cloud, networking, or Linux.",
        "Happy to be of service! What can I help you troubleshoot or configure today?",
    ]

    # Contextual responses when user expresses gratitude to the assistant
    THANK_YOU_RESPONSES = [
        "You're welcome! Happy to help.",
        "You're very welcome! Let me know if you need help with anything else in AWS, Linux, or Networking.",
        "Glad I could help! Feel free to ask anytime you run into another technical question or error.",
        "Anytime! Happy to support your cloud and DevOps learning journey.",
        "Always happy to help! Best of luck with your infrastructure and learning.",
    ]

    HOW_ARE_YOU_RESPONSES = [
        "I'm doing great, thank you for asking! How can I assist you with your cloud or IT questions today?",
        "I'm doing well and ready to help! What technical topic are you working on today?",
        "All systems operational and ready to assist! How can I help you with AWS, Linux, or Networking?",
    ]

    WHATS_UP_RESPONSES = [
        "Not much! Ready to dive into cloud computing, Linux commands, or troubleshooting. What's on your mind?",
        "Just here, ready to help you with AWS, Linux, Networking, or DevOps. What are you working on?",
        "All good here! What technical challenge can we tackle today?",
    ]

    FALLBACK_RESPONSES = [
        "I'm not completely sure I understood your question. Could you please rephrase it or mention a specific AWS, Linux, Networking, or DevOps topic?",
        "I didn't quite get that. Could you please clarify your question? I'm ready to help with AWS, Linux, Networking, and DevOps.",
        "I'm sorry, I couldn't find a matching technical answer for that. Could you please rephrase or specify which cloud, Linux, or networking topic you'd like to discuss?",
    ]

    CLARIFICATION_RESPONSES = [
        "I didn't quite catch that. Could you please clarify what you'd like assistance with?",
        "That was a bit unclear to me. Could you please provide a few more details or ask in a complete sentence?",
        "I'm not sure what you mean. Could you please clarify your question about AWS, Linux, Networking, or DevOps?",
    ]

    # Map sub-intents to their parent domain in FOLLOWUP_KNOWLEDGE
    TOPIC_PARENT_MAP = {
        "iam_users": "aws_iam",
        "iam_groups": "aws_iam",
        "iam_roles": "aws_iam",
        "iam_policies": "aws_iam",
        "aws_managed_policies": "aws_iam",
        "customer_managed_policies": "aws_iam",
        "inline_policies": "aws_iam",
        "trust_policies": "aws_iam",
        "permission_policies": "aws_iam",
        "assume_role": "aws_iam",
        "temporary_security_credentials": "aws_iam",
        "least_privilege_princilege": "aws_iam",
        "iam_access_keys": "aws_iam",
        "iam_mfa": "aws_iam",
        "diff_iam_user_vs_role": "aws_iam",
        "diff_trust_vs_permission_policy": "aws_iam",
        "diff_managed_vs_inline_policy": "aws_iam",
        "aws_iam_roles": "aws_iam",
        "aws_iam_policies": "aws_iam",
        "aws_iam_users": "aws_iam",
        "aws_iam_groups": "aws_iam",
        "aws_vpc_subnets": "aws_vpc",
        "linux_processes": "linux_processes",
        "networking_dns": "networking_dns",
    }

    def __init__(
        self,
        data_path: Optional[str] = None,
        confidence_threshold: float = 0.35,
    ) -> None:
        """
        Initialize the ChatbotEngine.

        :param data_path: Path to the JSON knowledge base file.
                          If None, defaults to '../data/intents.json' relative to this file.
        :param confidence_threshold: Minimum cosine similarity score (0.0 to 1.0)
                                     required to accept a match. Defaults to 0.35.
        """
        # Resolve the default knowledge base file path reliably
        if data_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.project_root = os.path.dirname(current_dir)
            self.data_path = os.path.join(self.project_root, "data", "intents.json")
        else:
            self.data_path = data_path
            self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(data_path)))

        # Modular Knowledge Loader for structured domain content
        self.knowledge_loader = KnowledgeLoader(self.project_root)

        # Configurable similarity threshold
        self.confidence_threshold = confidence_threshold

        # In-memory session tracking for multi-turn smart conversations
        self.sessions: Dict[str, Dict[str, Any]] = {}

        # Semantic Search Engine (dual-mode: Sentence Transformers with lightweight TF-IDF fallback)
        self.semantic_search = SemanticSearchEngine(confidence_threshold=self.confidence_threshold)
        self.active_engine = self.semantic_search.active_engine

        # Data structures for training patterns and intent lookups
        self.raw_intents: List[Dict[str, Any]] = []
        self.patterns: List[str] = []
        self.pattern_intent_map: List[Dict[str, Any]] = []
        self.exact_pattern_map: Dict[str, Dict[str, Any]] = {}

        # Scikit-learn TF-IDF components
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.pattern_vectors: Optional[Any] = None

        # Load data and train the engine on startup
        self.load_knowledge_base()
        self.train_vectorizer()

        # Modular LLM Provider Architecture (Phase 6)
        self.llm_provider: BaseLLMProvider = get_llm_provider()

        # Retrieval-Augmented Generation (RAG) Pipeline (lightweight vector store + grounded synthesis)
        self.rag_pipeline = RAGPipeline(
            project_root=self.project_root,
            score_threshold=0.15,
            top_k=4,
            llm_provider=self.llm_provider,
        )

        # Online Technical Documentation Retriever and Hybrid Synthesizer (Phase 5)
        self.online_retriever = OnlineRetriever()
        self.hybrid_synthesizer = HybridSynthesizer()

        # Persistent SQLite Conversation & Memory Manager (Phase 7)
        self.conversation_manager = ConversationManager(
            os.path.join(self.project_root, "data", "chat_history.db")
        )

        # Smart Visual Architecture Diagram Selector (Phase 8)
        self.diagram_selector = DiagramSelector()

        # Advanced Troubleshooting Engine (Phase 9)
        self.troubleshooting_engine = TroubleshootingEngine()

        # Secure Document Manager for Uploaded Files (Phase 10)
        self.document_manager = DocumentManager(
            db_path=os.path.join(self.project_root, "data", "chat_history.db"),
            upload_dir=os.path.join(self.project_root, "data", "uploads"),
        )

    def get_session(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve or initialize a persistent conversation session context for multi-turn tracking.
        Backed by SQLite persistence via ConversationManager.
        """
        if not session_id or not isinstance(session_id, str):
            session_id = "default"
        session_id = session_id.strip()
        if not session_id:
            session_id = "default"

        if session_id not in self.sessions:
            conv = self.conversation_manager.get_conversation(session_id)
            if not conv:
                conv = self.conversation_manager.create_conversation(
                    title="New Conversation",
                    conversation_id=session_id,
                )
            self.sessions[session_id] = {
                "session_id": session_id,
                "conversation_id": session_id,
                "title": conv.get("title", "New Conversation"),
                "last_topic": conv.get("last_topic"),
                "last_domain": conv.get("last_domain"),
                "last_user_query": None,
                "last_bot_response": None,
                "recent_responses": [],
                "turn_count": conv.get("turn_count", 0),
            }
        return self.sessions[session_id]

    def clear_session(self, session_id: Optional[str] = None) -> None:
        """Clear conversation context and messages for a given session."""
        target = session_id or "default"
        if target in self.sessions:
            self.sessions[target]["last_topic"] = None
            self.sessions[target]["last_domain"] = None
            self.sessions[target]["last_user_query"] = None
            self.sessions[target]["last_bot_response"] = None
            self.sessions[target]["recent_responses"] = []
            self.sessions[target]["turn_count"] = 0
        self.conversation_manager.clear_messages(target)

    def preprocess_text(self, text: str) -> str:
        """
        Clean and standardize text for accurate comparison using TechnicalNormalizer.

        Handles:
        1. Non-string or null inputs safely.
        2. Normalizes Unicode apostrophes and quotation marks to standard ASCII '.
        3. Lowercasing and outer whitespace trimming.
        4. Common contractions and apostrophe variations (e.g. you're/youre -> you are).
        5. Strips noisy punctuation while preserving meaningful technical symbols (-, /, ., /var/log, 127.0.0.1).
        6. Removes trailing or isolated dots (e.g. 'later...' -> 'later').
        7. Technical typo correction (dockr -> docker, subnt -> subnet, permision -> permission).
        8. Normalizes whitespace.

        :param text: Raw input string.
        :return: Normalized, cleaned string.
        """
        return TechnicalNormalizer.preprocess_query(text)

    def load_knowledge_base(self) -> None:
        """
        Load and validate the JSON knowledge base from disk.

        Extracts all question patterns, builds the exact-pattern lookup map,
        and associates each pattern with its parent intent. Combines baseline
        intents with modular domain topics from KnowledgeLoader.
        """
        # Load structured knowledge base
        if self.knowledge_loader:
            self.knowledge_loader.load_all()

        if not os.path.exists(self.data_path):
            raise FileNotFoundError(
                f"Knowledge base file not found at: {self.data_path}"
            )

        try:
            with open(self.data_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON format in {self.data_path}: {error}"
            ) from error

        self.raw_intents = list(data.get("intents", []))

        if not self.raw_intents:
            raise ValueError(
                f"No intents found in knowledge base: {self.data_path}"
            )

        # Incorporate all modular knowledge base topics
        existing_tags = {intent.get("tag") for intent in self.raw_intents}
        if self.knowledge_loader:
            for tag, topic in self.knowledge_loader.topics.items():
                if tag not in existing_tags:
                    self.raw_intents.append({
                        "tag": tag,
                        "domain": topic.get("domain", "general"),
                        "patterns": topic.get("patterns", []),
                        "responses": topic.get("responses", []),
                        "topic_name": topic.get("topic_name", tag),
                        "difficulty_level": topic.get("difficulty_level", "intermediate"),
                    })
                    existing_tags.add(tag)

        # Reset pattern lists and lookup maps
        self.patterns = []
        self.pattern_intent_map = []
        self.exact_pattern_map = {}

        # Flatten all patterns and map each one back to its parent intent
        for intent in self.raw_intents:
            tag = intent.get("tag", "unknown")
            patterns = intent.get("patterns", [])
            responses = intent.get("responses", [])
            domain = intent.get("domain") or self.semantic_search.get_domain(tag)
            topic_name = intent.get("topic_name") or tag.replace("_", " ").title()

            for pattern in patterns:
                cleaned_pattern = self.preprocess_text(pattern)
                if cleaned_pattern:
                    mapping = {
                        "tag": tag,
                        "domain": domain,
                        "topic_name": topic_name,
                        "responses": responses,
                        "original_pattern": pattern,
                        "cleaned_pattern": cleaned_pattern,
                    }
                    self.patterns.append(cleaned_pattern)
                    self.pattern_intent_map.append(mapping)
                    # Index in exact lookup map for fast O(1) matching
                    self.exact_pattern_map[cleaned_pattern] = mapping

        if not self.patterns:
            raise ValueError(
                "Knowledge base loaded, but no valid question patterns were extracted."
            )

    def train_vectorizer(self) -> None:
        """
        Train the TfidfVectorizer on all extracted question patterns
        and initialize the semantic search engine index.
        """
        # sublinear_tf=True dampens term frequency saturation
        # ngram_range=(1, 2) captures single words and two-word pairs ('bad gateway', 'chmod 755')
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w[\w\-\/\.]*\b",
        )

        # Fit vectorizer and transform our pattern library into a mathematical matrix
        self.pattern_vectors = self.vectorizer.fit_transform(self.patterns)

        # Initialize the semantic search engine index
        self.semantic_search.train_patterns(self.pattern_intent_map)

    def get_fallback_message(self, session: Optional[Dict[str, Any]] = None) -> str:
        """
        Return a friendly, helpful, and concise fallback response without dumping
        the full technical capability list.
        """
        return self._select_varied_response(self.FALLBACK_RESPONSES, session)

    def get_clarification_message(
        self,
        query: str = "",
        session: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Return a polite, concise clarification prompt for unclear short inputs.
        Does NOT display the full technical capability list.
        """
        return self._select_varied_response(self.CLARIFICATION_RESPONSES, session)

    def _is_short_unclear_input(self, cleaned_query: str) -> bool:
        """
        Determine if an unrecognized query is a very short or accidental input (e.g., 'svg', 'asdf').
        Such inputs receive a concise clarification prompt instead of the full technical capability list.
        """
        tokens = cleaned_query.split()
        # Single token up to 15 characters (e.g. 'svg', 'asdf', 'xyz123')
        if len(tokens) == 1 and len(cleaned_query) <= 15:
            return True
        # Up to 2 short tokens totaling <= 12 characters (e.g. 'svg file', 'what now')
        if len(tokens) == 2 and len(cleaned_query) <= 12:
            return True
        # Very short string <= 5 characters
        if len(cleaned_query) <= 5:
            return True
        return False

    def _select_varied_response(
        self,
        candidates: List[str],
        session: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Select a response from candidate options, avoiding immediate repetition in the same session.
        """
        if not candidates:
            return ""
        if len(candidates) == 1 or session is None:
            return candidates[0]

        recent = session.get("recent_responses", [])
        fresh_candidates = [c for c in candidates if c not in recent]
        if fresh_candidates:
            return random.choice(fresh_candidates)
        return random.choice(candidates)

    def _record_session_response(
        self,
        session: Dict[str, Any],
        user_query: str,
        bot_response: str,
        topic: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Update session tracking state with recent turn and response history,
        and persist both user query and assistant response to SQLite.
        """
        session["last_user_query"] = user_query
        session["last_bot_response"] = bot_response
        if topic:
            session["last_topic"] = topic
            if metadata and metadata.get("domain"):
                session["last_domain"] = metadata.get("domain")

        recent = session.setdefault("recent_responses", [])
        recent.append(bot_response)
        if len(recent) > 6:
            recent.pop(0)

        # Persistent storage via ConversationManager
        conv_id = session.get("session_id", "default")
        meta = dict(metadata or {})
        if topic and "tag" not in meta:
            meta["tag"] = topic

        try:
            # 1. Record user message
            self.conversation_manager.add_message(
                conversation_id=conv_id,
                sender="user",
                content=user_query,
            )
            # 2. Record bot response
            self.conversation_manager.add_message(
                conversation_id=conv_id,
                sender="assistant",
                content=bot_response,
                metadata=meta,
            )
            # Refresh title and updated turn_count
            conv = self.conversation_manager.get_conversation(conv_id)
            if conv:
                session["title"] = conv.get("title", session.get("title", "New Conversation"))
                session["turn_count"] = conv.get("turn_count", session.get("turn_count", 0))
        except Exception as e:
            # Non-blocking logging to guarantee zero interruption to chat execution
            import logging
            logging.getLogger(__name__).error(f"Error persisting message to SQLite: {e}")

    def _get_gratitude_response(
        self,
        cleaned_query: str,
        session: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Select a context-appropriate response for gratitude expressions.

        Contexts:
        1. When user says "thank you": responds with "You're welcome! Happy to help."
        2. When user says "you're welcome" / "no problem" / "welcome": responds naturally
           acknowledging the gesture without showing the unknown-question fallback.
        3. Other thanking expressions ("thanks", "thanks bro", "appreciate it"): selects from
           friendly gratitude responses.
        """
        # Check if the query is a welcome/acknowledgement expression
        is_welcome = (
            cleaned_query in self.WELCOME_PATTERNS
            or any(p in cleaned_query for p in self.WELCOME_PATTERNS)
        )
        if is_welcome:
            return self._select_varied_response(self.WELCOME_RESPONSES, session)

        # Context: User explicitly says "thank you"
        if cleaned_query == "thank you":
            recent = session.get("recent_responses", []) if session else []
            default_resp = "You're welcome! Happy to help."
            if default_resp not in recent:
                return default_resp
            return self._select_varied_response(self.THANK_YOU_RESPONSES, session)

        # Context: General thanking expressions (thanks, thank you so much, appreciate it, etc.)
        return self._select_varied_response(self.THANK_YOU_RESPONSES, session)

    def _get_conversation_starter_response(self, cleaned_query: str) -> Optional[str]:
        """
        Return the exact, natural contextual response for a recognized conversation starter.
        """
        # 1. Doubts -> "Sure! Go ahead. What's your doubt?"
        for pattern in self.DOUBT_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Sure! Go ahead. What's your doubt?"

        # 2. Questions / queries -> "Of course! What's your question?"
        for pattern in self.QUESTION_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Of course! What's your question?"

        # 3. Can I ask you something? / Asking permission -> "Absolutely! Ask me anything."
        for pattern in self.ASK_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Absolutely! Ask me anything."

        # 4. Help requests ("I need your help", "Can you help me?") -> "Sure! Tell me what you need help with."
        for pattern in self.HELP_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Sure! Tell me what you need help with."

        # 5. Availability queries ("Are you free?") -> "Yes, I'm free and ready to help! What's on your mind?"
        for pattern in self.FREE_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Yes, I'm free and ready to help! What's on your mind?"

        # 6. Listen queries ("Listen.") -> "I'm listening! Go ahead, what's on your mind?"
        for pattern in self.LISTEN_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "I'm listening! Go ahead, what's on your mind?"

        # 7. Tell me something ("Tell me something.") -> "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"
        for pattern in self.TELL_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Sure! I'd love to share something with you. Would you like to learn about AWS Cloud, Linux, Networking, or DevOps?"

        # 8. Presence queries ("Are you there?") -> "Yes, I'm right here and ready to help! What can I assist you with?"
        for pattern in self.THERE_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "Yes, I'm right here and ready to help! What can I assist you with?"

        return None

    def _check_conversation_starter(self, cleaned_query: str) -> Optional[Dict[str, Any]]:
        """
        Check if query is a conversational starter.
        Guarantees technical questions are NEVER incorrectly captured.
        """
        # Guard: If query contains explicit technical keywords, don't treat as conversation starter.
        # Note: 'free' is in self.TECHNICAL_KEYWORDS for Linux 'free -h', but in 'are you free' it is conversational.
        tokens = set(cleaned_query.split())
        tech_keywords = self.TECHNICAL_KEYWORDS - {"free"}
        if tokens.intersection(tech_keywords):
            return None

        # Direct match on the cleaned query
        resp = self._get_conversation_starter_response(cleaned_query)
        if resp:
            return {
                "response": resp,
                "tag": "conversation_starters",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        # Check greeting-prefix stripped query (e.g. "hello assistant i have a question")
        stripped = re.sub(
            r"^(hi|hello|hey|hey there|greetings|good morning|good afternoon|good evening)\s+(assistant\s+|there\s+)?",
            "",
            cleaned_query,
        ).strip()

        if stripped and stripped != cleaned_query:
            # Re-verify technical keyword guard on stripped query
            stripped_tokens = set(stripped.split())
            if not stripped_tokens.intersection(tech_keywords):
                resp_stripped = self._get_conversation_starter_response(stripped)
                if resp_stripped:
                    return {
                        "response": resp_stripped,
                        "tag": "conversation_starters",
                        "confidence": 0.98,
                        "is_fallback": False,
                        "matched_pattern": stripped,
                    }

        return None

    def _detect_followup_type(self, cleaned_query: str) -> Optional[str]:
        """
        Detect if a query is a conversational follow-up (e.g. 'give an example', 'why?').
        Guarantees that queries containing explicit technical keywords are NOT treated
        as uncontextualized follow-ups.
        """
        # Guard: If query contains explicit technical keywords, route to domain retrieval
        tokens = set(cleaned_query.split())
        tech_keywords = self.TECHNICAL_KEYWORDS - {"free"}
        if tokens.intersection(tech_keywords):
            return None

        # 1. Examples
        for pattern in self.FOLLOWUP_EXAMPLE_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "example"

        # 2. Simple words / ELI5
        for pattern in self.FOLLOWUP_SIMPLE_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "simple_words"

        # 3. Tell me more / elaborate / details
        for pattern in self.FOLLOWUP_MORE_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "more"

        # 4. Why / benefits / reasons
        for pattern in self.FOLLOWUP_WHY_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "why"

        # 5. How does it work / mechanism
        for pattern in self.FOLLOWUP_HOW_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "how_it_works"

        # 6. Differences / compare
        for pattern in self.FOLLOWUP_DIFF_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "difference"

        # 7. Components / parts / building blocks
        for pattern in self.FOLLOWUP_COMPONENTS_PATTERNS:
            if re.search(pattern, cleaned_query):
                return "components"

        return None

    def _get_topic_followup(self, topic_tag: str, followup_type: str) -> Optional[str]:
        """
        Retrieve topic-specific follow-up content for a recognized technical topic.
        Checks curated FOLLOWUP_KNOWLEDGE first, then dynamically checks KnowledgeLoader topics.
        """
        # Direct lookup in curated follow-up knowledge
        knowledge = self.FOLLOWUP_KNOWLEDGE.get(topic_tag)
        if not knowledge and topic_tag in self.TOPIC_PARENT_MAP:
            parent_tag = self.TOPIC_PARENT_MAP[topic_tag]
            knowledge = self.FOLLOWUP_KNOWLEDGE.get(parent_tag)

        if knowledge and followup_type in knowledge:
            return knowledge[followup_type]

        # Dynamic lookup from modular KnowledgeLoader topics
        if self.knowledge_loader:
            topic = self.knowledge_loader.get_topic(topic_tag)
            if topic:
                name = topic.get("topic_name", topic_tag.replace("_", " ").title())
                if followup_type == "example":
                    ex = topic.get("practical_example")
                    if ex:
                        return f"Here is a practical example for **{name}**:\n\n{ex}"
                elif followup_type == "simple_words":
                    defn = topic.get("definition")
                    if defn:
                        return f"In simple words: {defn}"
                elif followup_type == "how_it_works":
                    how = topic.get("how_it_works")
                    if how:
                        return f"How **{name}** works under the hood:\n\n{how}"
                elif followup_type == "why":
                    use_case = topic.get("real_world_use_case")
                    trouble = topic.get("troubleshooting_guidance")
                    if use_case:
                        extra = f"\n\n**Troubleshooting Guidance**:\n{trouble}" if trouble else ""
                        return f"Why **{name}** is important:\n\n{use_case}{extra}"
                elif followup_type == "difference":
                    interview = topic.get("interview_questions")
                    if interview and isinstance(interview, list) and len(interview) > 0:
                        q = interview[0].get("question", "")
                        a = interview[0].get("answer", "")
                        return f"Key Technical Difference & Interview Insight for **{name}**:\n\n• **Q**: {q}\n• **A**: {a}"
                elif followup_type == "more":
                    return self.knowledge_loader.get_explanation(topic_tag, level="advanced")

        return None

    def get_topic_explanation(self, tag: str, level: str = "intermediate") -> Optional[str]:
        """
        Return structured multi-level technical explanation from KnowledgeLoader.
        Levels: 'beginner', 'intermediate', 'advanced'.
        """
        if self.knowledge_loader:
            return self.knowledge_loader.get_explanation(tag, level=level)
        return None

    def _get_uncontextualized_followup_prompt(self, followup_type: str) -> str:
        """
        Return a polite, helpful prompt asking the user which technical topic
        they want a follow-up for when no prior technical context is established.
        """
        prompts = {
            "example": (
                "Which topic would you like an example of? I can provide examples for "
                "AWS (EC2, S3, IAM, VPC), Linux commands and permissions, "
                "Networking (IP, DNS, TCP/IP, Subnetting), or DevOps (Docker, Jenkins)."
            ),
            "simple_words": (
                "What topic would you like me to explain simply? You can ask about "
                "AWS services, Linux commands, Networking concepts, or DevOps tools."
            ),
            "more": (
                "What topic would you like to explore further? Let me know which "
                "AWS, Linux, Networking, or DevOps concept you're interested in."
            ),
            "why": (
                "What specific tool or concept are you asking about? Let me know, "
                "and I'll explain the key reasons and benefits behind it."
            ),
            "how_it_works": (
                "Which technology would you like to explore under the hood? "
                "For example: EC2, Docker containers, DNS resolution, or the TCP handshake."
            ),
            "difference": (
                "Which technologies or concepts would you like to compare? "
                "For example: TCP vs UDP, Containers vs VMs, or IAM Users vs Roles."
            ),
            "components": (
                "Which technology's components would you like to explore? "
                "For example: AWS IAM (Users, Groups, Roles, Policies) or AWS VPC (Subnets, Route Tables, Gateways)."
            ),
        }
        return prompts.get(
            followup_type,
            "Could you please specify which topic in AWS, Linux, Networking, or DevOps you're referring to?",
        )

    def _check_subtopic_followup(
        self,
        cleaned_query: str,
        session: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Check if the query refers to a subtopic or specific aspect of the active session topic
        (e.g., in an IAM conversation: 'explain roles with an example', 'tell me about policies',
        'what about users', or in VPC: 'explain subnets', 'tell me about route tables').
        """
        last_topic = session.get("last_topic")
        if not last_topic:
            return None

        # IAM domain subtopics
        if last_topic in {
            "aws_iam", "iam_users", "iam_groups", "iam_roles", "iam_policies",
            "aws_iam_roles", "aws_iam_policies", "aws_iam_users", "aws_iam_groups",
        }:
            if re.search(r"\b(role|roles)\b", cleaned_query):
                target_tag = "iam_roles"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "roles",
                            }
            elif re.search(r"\b(policy|policies)\b", cleaned_query):
                target_tag = "iam_policies"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "policies",
                            }
            elif re.search(r"\b(user|users)\b", cleaned_query):
                target_tag = "iam_users"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "users",
                            }
            elif re.search(r"\b(group|groups)\b", cleaned_query):
                target_tag = "iam_groups"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "groups",
                            }
            elif re.search(r"\b(access\s+key|access\s+keys)\b", cleaned_query):
                target_tag = "iam_access_keys"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "access_keys",
                            }
            elif re.search(r"\bmfa\b", cleaned_query):
                target_tag = "iam_mfa"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "mfa",
                            }

        # VPC domain subtopics
        if last_topic in {"aws_vpc", "aws_vpc_subnets"}:
            if re.search(r"\b(subnet|subnets|subnetting)\b", cleaned_query):
                target_tag = "networking_subnetting"
                for intent in self.raw_intents:
                    if intent.get("tag") == target_tag:
                        responses = intent.get("responses", [])
                        ans = self._select_varied_response(responses, session) if responses else None
                        if ans:
                            return {
                                "response": ans,
                                "tag": target_tag,
                                "confidence": 0.98,
                                "is_fallback": False,
                                "matched_pattern": cleaned_query,
                                "is_followup": True,
                                "subtopic": "subnets",
                            }

        return None

    def _check_followup(
        self,
        cleaned_query: str,
        session: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Check if the user input is a conversational follow-up question referencing
        the previous topic in the chat session.
        """
        # Step 1: Check subtopic continuation first (e.g. 'explain roles with an example' when active topic is aws_iam)
        subtopic_match = self._check_subtopic_followup(cleaned_query, session)
        if subtopic_match is not None:
            return subtopic_match

        # Step 2: Check generic follow-up patterns
        followup_type = self._detect_followup_type(cleaned_query)
        if not followup_type:
            return None

        last_topic = session.get("last_topic")

        # Case 1: Session has a valid prior technical topic
        if last_topic:
            answer = self._get_topic_followup(last_topic, followup_type)
            if answer:
                return {
                    "response": answer,
                    "tag": last_topic,
                    "confidence": 0.95,
                    "is_fallback": False,
                    "matched_pattern": cleaned_query,
                    "is_followup": True,
                }

        # Case 2: No prior topic in session -> Ask for clarification
        prompt = self._get_uncontextualized_followup_prompt(followup_type)
        return {
            "response": prompt,
            "tag": "followup_clarification",
            "confidence": 0.90,
            "is_fallback": False,
            "matched_pattern": cleaned_query,
            "is_followup": True,
        }

    def _check_conversational_match(
        self,
        cleaned_query: str,
        session: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Evaluate conversational intents with high precision.

        Returns match for conversation starters, greetings, farewells, gratitude,
        identity/help, and small talk.
        Ensures technical questions are NEVER incorrectly captured by conversational rules.
        """
        # Step A1: High-precision conversation starters matching
        starter_match = self._check_conversation_starter(cleaned_query)
        if starter_match is not None:
            return starter_match

        # Step A2: Time-of-day greetings
        if cleaned_query in {"good morning", "good afternoon", "good evening"}:
            greeting_map = {
                "good morning": "Good morning! How can I assist you with AWS, Linux, Networking, or DevOps today?",
                "good afternoon": "Good afternoon! How can I assist you with AWS, Linux, Networking, or DevOps today?",
                "good evening": "Good evening! How can I assist you with AWS, Linux, Networking, or DevOps today?",
            }
            return {
                "response": greeting_map[cleaned_query],
                "tag": "greetings",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        # Step A3: Conversational natural greetings: "how are you" and "what's up"
        if cleaned_query in {"how are you", "how are you today"}:
            return {
                "response": self._select_varied_response(self.HOW_ARE_YOU_RESPONSES, session),
                "tag": "greetings",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        if cleaned_query in {"how are you doing"}:
            return {
                "response": self._select_varied_response(self.HOW_ARE_YOU_RESPONSES, session),
                "tag": "small_talk",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        if any(p == cleaned_query for p in ["what is up", "what's up", "whats up", "sup"]):
            return {
                "response": self._select_varied_response(self.WHATS_UP_RESPONSES, session),
                "tag": "greetings",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        # Step A4: Welcome / gratitude expressions
        if (
            cleaned_query in self.WELCOME_PATTERNS
            or any(p in cleaned_query for p in self.WELCOME_PATTERNS)
        ):
            return {
                "response": self._select_varied_response(self.WELCOME_RESPONSES, session),
                "tag": "gratitude",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        if cleaned_query in {
            "thank you", "thanks", "thank you so much",
            "thank you very much", "appreciate it", "much appreciated",
            "thanks bro", "thanks mate",
        }:
            return {
                "response": self._get_gratitude_response(cleaned_query, session),
                "tag": "gratitude",
                "confidence": 1.0,
                "is_fallback": False,
                "matched_pattern": cleaned_query,
            }

        # Step A5: Direct exact match against any indexed conversational pattern
        if cleaned_query in self.exact_pattern_map:
            matched_intent = self.exact_pattern_map[cleaned_query]
            tag = matched_intent["tag"]
            if tag in self.CONVERSATIONAL_TAGS:
                if tag == "gratitude":
                    answer = self._get_gratitude_response(cleaned_query, session)
                elif tag == "conversation_starters":
                    answer = self._get_conversation_starter_response(cleaned_query)
                    if not answer:
                        responses = matched_intent.get("responses", [])
                        answer = self._select_varied_response(responses, session) if responses else "Hello! How can I help you today?"
                elif tag == "greetings":
                    answer = self._select_varied_response(self.GREETING_RESPONSES, session)
                elif tag == "small_talk":
                    if any(p in cleaned_query for p in ["how are you", "how are you doing", "how are you today"]):
                        answer = self._select_varied_response(self.HOW_ARE_YOU_RESPONSES, session)
                    elif any(p in cleaned_query for p in ["what is up", "what's up", "whats up", "sup"]):
                        answer = self._select_varied_response(self.WHATS_UP_RESPONSES, session)
                    else:
                        responses = matched_intent.get("responses", [])
                        answer = self._select_varied_response(responses, session) if responses else "Hello!"
                else:
                    responses = matched_intent.get("responses", [])
                    answer = self._select_varied_response(responses, session) if responses else "Hello!"
                return {
                    "response": answer,
                    "tag": tag,
                    "confidence": 1.0,
                    "is_fallback": False,
                    "matched_pattern": matched_intent.get("original_pattern", cleaned_query),
                }

        # Step B: If query contains known technical keywords, DO NOT apply conversational heuristics
        tokens = set(cleaned_query.split())
        if tokens.intersection(self.TECHNICAL_KEYWORDS):
            return None

        # Step C: Conversational phrase matching with prefix stripping
        stripped_prefix = re.sub(
            r"^(hi|hello|hey|hey there|greetings|good morning|good afternoon|good evening)\s+(assistant\s+|there\s+)?",
            "",
            cleaned_query,
        ).strip()

        if stripped_prefix and stripped_prefix in self.exact_pattern_map:
            matched_intent = self.exact_pattern_map[stripped_prefix]
            tag = matched_intent["tag"]
            if tag in self.CONVERSATIONAL_TAGS:
                if tag == "gratitude":
                    answer = self._get_gratitude_response(stripped_prefix, session)
                elif tag == "conversation_starters":
                    answer = self._get_conversation_starter_response(stripped_prefix)
                    if not answer:
                        responses = matched_intent.get("responses", [])
                        answer = self._select_varied_response(responses, session) if responses else "Hello!"
                elif tag == "greetings":
                    answer = self._select_varied_response(self.GREETING_RESPONSES, session)
                elif tag == "small_talk":
                    if any(p in stripped_prefix for p in ["how are you", "how are you doing", "how are you today"]):
                        answer = self._select_varied_response(self.HOW_ARE_YOU_RESPONSES, session)
                    elif any(p in stripped_prefix for p in ["what is up", "what's up", "whats up", "sup"]):
                        answer = self._select_varied_response(self.WHATS_UP_RESPONSES, session)
                    else:
                        responses = matched_intent.get("responses", [])
                        answer = self._select_varied_response(responses, session) if responses else "Hello!"
                else:
                    responses = matched_intent.get("responses", [])
                    answer = self._select_varied_response(responses, session) if responses else "Hello!"
                return {
                    "response": answer,
                    "tag": tag,
                    "confidence": 0.98,
                    "is_fallback": False,
                    "matched_pattern": matched_intent.get("original_pattern", stripped_prefix),
                }

        # Step D: Substring containment check for specific multi-word conversational queries
        priority_conversational_tags = [
            "conversation_starters",
            "basic_conversations",
            "gratitude",
            "farewells",
            "small_talk",
            "greetings",
        ]

        for target_tag in priority_conversational_tags:
            for intent in self.raw_intents:
                if intent.get("tag") != target_tag:
                    continue

                for pattern in intent.get("patterns", []):
                    cleaned_p = self.preprocess_text(pattern)
                    if len(cleaned_p) >= 4 and cleaned_p in cleaned_query:
                        if target_tag == "gratitude":
                            answer = self._get_gratitude_response(cleaned_query, session)
                        elif target_tag == "conversation_starters":
                            answer = (
                                self._get_conversation_starter_response(cleaned_query)
                                or self._get_conversation_starter_response(cleaned_p)
                                or "Hello! How can I help you today?"
                            )
                        elif target_tag == "greetings":
                            answer = self._select_varied_response(self.GREETING_RESPONSES, session)
                        elif target_tag == "small_talk":
                            if any(p in cleaned_query for p in ["how are you", "how are you doing", "how are you today"]):
                                answer = self._select_varied_response(self.HOW_ARE_YOU_RESPONSES, session)
                            elif any(p in cleaned_query for p in ["what is up", "what's up", "whats up", "sup"]):
                                answer = self._select_varied_response(self.WHATS_UP_RESPONSES, session)
                            else:
                                responses = intent.get("responses", [])
                                answer = self._select_varied_response(responses, session) if responses else "Hello!"
                        else:
                            responses = intent.get("responses", [])
                            answer = self._select_varied_response(responses, session) if responses else "Hello!"
                        return {
                            "response": answer,
                            "tag": target_tag,
                            "confidence": 0.95,
                            "is_fallback": False,
                            "matched_pattern": pattern,
                        }

        return None

    def _enrich_response(
        self,
        result: Dict[str, Any],
        session: Dict[str, Any],
        user_query: Optional[str] = None
    ) -> Dict[str, Any]:
        """Attach standard session, conversation tracking metadata, and visual diagram to response payload."""
        result["session_id"] = session["session_id"]
        result["conversation_id"] = session["session_id"]
        result["conversation_title"] = session.get("title", "New Conversation")

        query = user_query or session.get("last_user_query")
        tag = result.get("tag")
        is_fallback = result.get("is_fallback", False)

        if "diagram" not in result:
            if query and not is_fallback and tag not in self.CONVERSATIONAL_TAGS and tag != "invalid_input":
                diagram = self.diagram_selector.select_diagram(
                    query=query,
                    matched_tag=tag,
                    session_history=session.get("history", []),
                )
                result["diagram"] = diagram
            else:
                result["diagram"] = None

        return result

    def get_response(
        self,
        user_query: str,
        session_id: Optional[str] = None,
        use_rag: bool = False,
        use_online: bool = False,
    ) -> Dict[str, Any]:
        """
        Process a user's question and return the most relevant answer.

        :param user_query: Question string sent by user.
        :param session_id: Optional session identifier for maintaining multi-turn context.
        :param use_rag: If True, routes query to the RAG pipeline for chunk retrieval
                        and grounded synthesis with source references.
                        Defaults to False for 100% backward compatibility.
        :param use_online: If True, executes online documentation retrieval and hybrid synthesis.
        :return: Dictionary containing response, matched tag, confidence score, fallback status, and session_id.
        """
        if use_online:
            return self.query_online(user_query, session_id=session_id)
        if use_rag:
            return self.query_rag(user_query, session_id=session_id)

        # Step 1: In-memory session tracking
        session = self.get_session(session_id)
        session["turn_count"] += 1
        session["last_user_query"] = user_query

        # Step 2: Input Validation
        if not user_query or not isinstance(user_query, str) or not user_query.strip():
            return self._enrich_response({
                "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
                "tag": "invalid_input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "engine": self.semantic_search.active_engine,
            }, session)

        # Step 3: Preprocessing with technical typo normalization
        cleaned_query = self.preprocess_text(user_query)

        if not cleaned_query:
            return self._enrich_response({
                "response": "Your question contained only special characters. Please ask a technical question in plain words.",
                "tag": "invalid_input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "engine": self.semantic_search.active_engine,
            }, session)

        # Step 3-TS: Active Troubleshooting Multi-turn Dialogue
        if session.get("troubleshooting_state", {}).get("active"):
            ts_res = self.troubleshooting_engine.diagnose(user_query, session)
            if ts_res is not None:
                self._record_session_response(
                    session,
                    user_query,
                    ts_res["response"],
                    topic=ts_res.get("tag"),
                )
                session["last_topic"] = ts_res.get("tag")
                session["last_domain"] = ts_res.get("domain", "troubleshooting")
                rec_diag = ts_res.get("recommended_diagram")
                if rec_diag and rec_diag in self.diagram_selector.registry:
                    ts_res["diagram"] = self.diagram_selector.registry[rec_diag]
                return self._enrich_response(ts_res, session, user_query)

        # Step 3A: Check conversational follow-up questions
        followup_result = self._check_followup(cleaned_query, session)
        if followup_result is not None:
            self._record_session_response(
                session,
                user_query,
                followup_result["response"],
            )
            followup_result.setdefault("confidence_level", "high")
            tag = followup_result.get("tag", "conversational")
            followup_result.setdefault("domain", self.semantic_search.get_domain(tag))
            followup_result.setdefault("engine", self.semantic_search.active_engine)
            return self._enrich_response(followup_result, session)

        # Step 3B: High-precision conversational intent matching
        conv_result = self._check_conversational_match(cleaned_query, session)
        if conv_result is not None:
            self._record_session_response(
                session,
                user_query,
                conv_result["response"],
            )
            conv_result.setdefault("confidence_level", "high")
            conv_result.setdefault("domain", "conversational")
            conv_result.setdefault("engine", self.semantic_search.active_engine)
            return self._enrich_response(conv_result, session)

        # Step 3C: Direct exact match against technical patterns (O(1) lookup)
        if cleaned_query in self.exact_pattern_map:
            matched_intent = self.exact_pattern_map[cleaned_query]
            tag = matched_intent["tag"]
            responses = matched_intent.get("responses", [])
            answer = self._select_varied_response(responses, session) if responses else "No response configured for this topic."
            self._record_session_response(session, user_query, answer, topic=tag)
            return self._enrich_response({
                "response": answer,
                "tag": tag,
                "confidence": 1.0,
                "confidence_level": "high",
                "domain": self.semantic_search.get_domain(tag),
                "is_fallback": False,
                "matched_pattern": matched_intent.get("original_pattern", cleaned_query),
                "engine": self.semantic_search.active_engine,
            }, session)

        # Step 3D: Advanced Structured Troubleshooting Engine (Phase 9)
        ts_res = self.troubleshooting_engine.diagnose(user_query, session)
        if ts_res is not None:
            self._record_session_response(
                session,
                user_query,
                ts_res["response"],
                topic=ts_res.get("tag"),
            )
            session["last_topic"] = ts_res.get("tag")
            session["last_domain"] = ts_res.get("domain", "troubleshooting")
            rec_diag = ts_res.get("recommended_diagram")
            if rec_diag and rec_diag in self.diagram_selector.registry:
                ts_res["diagram"] = self.diagram_selector.registry[rec_diag]
            return self._enrich_response(ts_res, session, user_query)

        # Step 3E: Uploaded Document Contextual Search & QA (Phase 10)
        doc_res = self.document_manager.answer_document_query(session["session_id"], user_query)
        if doc_res is not None:
            self._record_session_response(
                session,
                user_query,
                doc_res["response"],
                topic=doc_res.get("tag"),
            )
            session["last_topic"] = doc_res.get("tag")
            session["last_domain"] = doc_res.get("domain", "document")
            return self._enrich_response(doc_res, session, user_query)

        # Step 4: Semantic Question Matching across Technical Domains
        matched_data, highest_score, engine_used = self.semantic_search.match_question(
            cleaned_query,
            conversational_tags_to_mask=self.CONVERSATIONAL_TAGS,
        )

        # Step 5: Confidence Threshold & Multi-tier Response Handling
        if matched_data is not None and highest_score >= self.confidence_threshold:
            tag = matched_data["tag"]
            responses = matched_data.get("responses", [])
            base_answer = (
                self._select_varied_response(responses, session)
                if responses
                else "No response configured for this topic."
            )
            domain = self.semantic_search.get_domain(tag)
            confidence_level = self.semantic_search.get_confidence_tier(highest_score)

            if confidence_level == "high":
                answer = base_answer
            else:
                # Medium confidence: provide best match with contextual clarification note
                answer = self.semantic_search.format_medium_confidence_clarification(tag, base_answer)

            self._record_session_response(session, user_query, answer, topic=tag)

            return self._enrich_response({
                "response": answer,
                "tag": tag,
                "confidence": round(highest_score, 4),
                "confidence_level": confidence_level,
                "domain": domain,
                "is_fallback": False,
                "matched_pattern": matched_data.get("original_pattern"),
                "engine": engine_used,
            }, session)
        else:
            # Low confidence: below threshold or zero technical vocabulary overlap
            if self._is_short_unclear_input(cleaned_query):
                answer = self.get_clarification_message(cleaned_query, session)
                tag = "clarification"
            else:
                answer = self.get_fallback_message(session)
                tag = "fallback"

            self._record_session_response(session, user_query, answer)

            return self._enrich_response({
                "response": answer,
                "tag": tag,
                "confidence": round(highest_score, 4) if matched_data is not None else 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "engine": engine_used,
            }, session)

    def query_rag(
        self,
        user_query: str,
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Execute Retrieval-Augmented Generation (RAG) query.

        Workflow:
        1. Validates query and retrieves or initializes session context.
        2. Normalizes input text using TechnicalNormalizer.
        3. High-precision conversational intent matching (starters, greetings,
           gratitude, farewells) returning natural conversational responses.
        4. Conversational follow-ups (e.g. 'explain more', 'give an example', 'why?')
           referring to the session's active topic.
        5. For technical questions, calls RAGPipeline:
           - Retrieves relevant knowledge chunks from vector store.
           - Checks topic/confidence thresholds.
           - Synthesizes grounded answer using the configured LLM provider.
           - Attaches verified source citations.
        6. Updates session context and returns structured result.
        """
        session = self.get_session(session_id)
        session["turn_count"] = session.get("turn_count", 0) + 1
        session["last_user_query"] = user_query

        # Step 1: Input Validation
        if not user_query or not isinstance(user_query, str) or not user_query.strip():
            return self._enrich_response({
                "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "is_grounded": False,
                "llm_provider": "none",
                "has_external_llm": False,
                "engine": "rag_lightweight_vector_store",
            }, session)

        cleaned_query = self.preprocess_text(user_query)
        if not cleaned_query:
            return self._enrich_response({
                "response": "Your question contained only special characters. Please ask a technical question in plain words.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "is_grounded": False,
                "llm_provider": "none",
                "has_external_llm": False,
                "engine": "rag_lightweight_vector_store",
            }, session)

        # Step 2: Conversational starters / greetings / gratitude / farewells
        conv_result = self._check_conversational_match(cleaned_query, session)
        if conv_result is not None:
            self._record_session_response(session, user_query, conv_result["response"])
            conv_result.setdefault("confidence_level", "high")
            conv_result.setdefault("domain", "conversational")
            conv_result.setdefault("engine", "conversational_rule_engine")
            conv_result.setdefault("sources", [])
            conv_result.setdefault("is_grounded", False)
            conv_result.setdefault("llm_provider", "conversational")
            conv_result.setdefault("has_external_llm", False)
            return self._enrich_response(conv_result, session)

        # Step 3: Conversational follow-ups (e.g. 'give an example', 'explain more', 'why?')
        followup_result = self._check_followup(cleaned_query, session)
        if followup_result is not None:
            self._record_session_response(session, user_query, followup_result["response"])
            followup_result.setdefault("confidence_level", "high")
            tag = followup_result.get("tag", "conversational")
            followup_result.setdefault("domain", self.semantic_search.get_domain(tag))
            followup_result.setdefault("engine", "rag_lightweight_vector_store")
            followup_result.setdefault("sources", [])
            followup_result.setdefault("is_grounded", True)
            followup_result.setdefault("llm_provider", "grounded_retrieval")
            followup_result.setdefault("has_external_llm", False)
            return self._enrich_response(followup_result, session)

        # Step 4: Dispatch to RAG Pipeline
        rag_result = self.rag_pipeline.query(
            user_query=user_query,
            session_id=session["session_id"],
            session=session,
        )

        # Update session tracking
        matched_tag = rag_result.get("tag")
        matched_domain = rag_result.get("domain")
        if matched_tag and matched_tag != "insufficient_knowledge":
            session["last_topic"] = matched_tag
            session["last_domain"] = matched_domain
        self._record_session_response(
            session,
            user_query,
            rag_result["response"],
            topic=matched_tag,
        )

        return self._enrich_response({
            "response": rag_result["response"],
            "tag": rag_result.get("tag", "rag_retrieval"),
            "topic_name": rag_result.get("topic_name", "General"),
            "domain": rag_result.get("domain", "general"),
            "confidence": rag_result.get("confidence", 0.0),
            "confidence_level": rag_result.get("confidence_level", "high"),
            "sources": rag_result.get("sources", []),
            "is_grounded": rag_result.get("is_grounded", True),
            "is_fallback": rag_result.get("is_fallback", False),
            "llm_provider": rag_result.get("llm_provider", "grounded_retrieval"),
            "has_external_llm": rag_result.get("has_external_llm", False),
            "latency_ms": rag_result.get("latency_ms", 0.0),
            "engine": "rag_lightweight_vector_store",
        }, session)

    def query_online(
        self,
        user_query: str,
        session_id: Optional[str] = None,
        force_refresh: bool = False,
    ) -> Dict[str, Any]:
        """
        Execute Online Technical Knowledge Retrieval workflow:
        1. Search local knowledge base first (via RAG).
        2. Check whether retrieved information is sufficient.
        3. If appropriate or requested, retrieve relevant official online documentation.
        4. Combine verified local and online information.
        5. Return structured technical answer with clickable source links.
        """
        session = self.get_session(session_id)
        session["turn_count"] = session.get("turn_count", 0) + 1
        session["last_user_query"] = user_query

        # Step 1: Input Validation
        if not user_query or not isinstance(user_query, str) or not user_query.strip():
            return self._enrich_response({
                "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "online_sources": [],
                "source_type": "local",
                "is_grounded": False,
                "engine": "hybrid_online_retriever",
            }, session)

        cleaned_query = self.preprocess_text(user_query)
        if not cleaned_query:
            return self._enrich_response({
                "response": "Your question contained only special characters. Please ask a technical question in plain words.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "online_sources": [],
                "source_type": "local",
                "is_grounded": False,
                "engine": "hybrid_online_retriever",
            }, session)

        # Step 2: Check conversational starters / greetings / gratitude / farewells
        conv_result = self._check_conversational_match(cleaned_query, session)
        if conv_result is not None:
            self._record_session_response(session, user_query, conv_result["response"])
            conv_result.setdefault("confidence_level", "high")
            conv_result.setdefault("domain", "conversational")
            conv_result.setdefault("engine", "conversational_rule_engine")
            conv_result.setdefault("sources", [])
            conv_result.setdefault("online_sources", [])
            conv_result.setdefault("source_type", "conversational")
            conv_result.setdefault("is_grounded", False)
            conv_result.setdefault("llm_provider", "conversational")
            return self._enrich_response(conv_result, session)

        # Step 3: Check conversational follow-ups
        followup_result = self._check_followup(cleaned_query, session)
        if followup_result is not None:
            self._record_session_response(session, user_query, followup_result["response"])
            followup_result.setdefault("confidence_level", "high")
            tag = followup_result.get("tag", "conversational")
            followup_result.setdefault("domain", self.semantic_search.get_domain(tag))
            followup_result.setdefault("engine", "hybrid_online_retriever")
            followup_result.setdefault("sources", [])
            followup_result.setdefault("online_sources", [])
            followup_result.setdefault("source_type", "local")
            followup_result.setdefault("is_grounded", True)
            return self._enrich_response(followup_result, session)

        # Step 4: Search local knowledge base first (RAG)
        local_result = self.query_rag(user_query, session_id=session["session_id"])

        # Step 5: Retrieve relevant official online documentation
        domain_hint = local_result.get("domain")
        online_doc = self.online_retriever.retrieve_for_query(
            query=user_query,
            domain_hint=domain_hint,
            force_refresh=force_refresh,
        )

        # Step 6: Combine verified local and online information
        synthesized = self.hybrid_synthesizer.synthesize(
            user_query=user_query,
            local_result=local_result,
            online_result=online_doc,
        )

        synthesized["engine"] = "hybrid_online_retriever"

        # Update session tracking
        topic = synthesized.get("tag") or local_result.get("tag")
        if topic and topic != "insufficient_knowledge":
            session["last_topic"] = topic
            session["last_domain"] = synthesized.get("domain")
        self._record_session_response(
            session,
            user_query,
            synthesized["response"],
            topic=topic,
        )

        return self._enrich_response(synthesized, session)

    def get_llm_status(self) -> Dict[str, Any]:
        """Return status and configuration of the active LLM provider (no credentials leaked)."""
        info = self.rag_pipeline.llm_provider.get_info()
        return {
            "active_provider": info.get("provider", "unknown"),
            "model": info.get("model", "unknown"),
            "external_llm_configured": info.get("external_llm_configured", False),
            "is_available": self.rag_pipeline.llm_provider.is_available(),
            "status": info.get("status", "Active"),
            "memory_footprint_mb": info.get("memory_footprint_mb", 0.0),
            "description": info.get("description", ""),
        }

    def set_llm_provider(self, provider: BaseLLMProvider) -> None:
        """Switch or update the active LLM provider."""
        self.llm_provider = provider
        self.rag_pipeline.set_llm_provider(provider)

    def query_llm(
        self,
        user_query: str,
        session_id: Optional[str] = None,
        use_online: bool = True,
        force_refresh: bool = False,
    ) -> Dict[str, Any]:
        """
        Execute Phase 6 End-to-End LLM Response Generation Workflow:
        1. Input validation & text preprocessing.
        2. Conversational check (starters, greetings, gratitude, farewells) -> instant friendly response.
        3. Conversational follow-ups -> contextual continuation.
        4. Local Knowledge Retrieval -> vector search & chunk ranking via RAG.
        5. Online Documentation Retrieval -> retrieve official documentation if enabled.
        6. Grounded Prompt Construction -> assemble local chunks, live online doc, and multi-turn context.
        7. LLM Generation -> dispatch to active provider (OpenAI, Gemini, Anthropic, Groq, Ollama,
           or Grounded Retrieval Synthesizer with automatic fallback).
        8. Return final answer with verified source citations.
        """
        session = self.get_session(session_id)
        session["turn_count"] = session.get("turn_count", 0) + 1
        session["last_user_query"] = user_query

        # Step 1: Input Validation
        if not user_query or not isinstance(user_query, str) or not user_query.strip():
            return self._enrich_response({
                "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "online_sources": [],
                "source_type": "local",
                "is_grounded": False,
                "llm_provider": "none",
                "has_external_llm": False,
                "engine": "llm_rag_pipeline",
            }, session)

        cleaned_query = self.preprocess_text(user_query)
        if not cleaned_query:
            return self._enrich_response({
                "response": "Your question contained only special characters. Please ask a technical question in plain words.",
                "tag": "invalid_input",
                "topic_name": "Invalid Input",
                "confidence": 0.0,
                "confidence_level": "low",
                "domain": "general",
                "is_fallback": True,
                "matched_pattern": None,
                "sources": [],
                "online_sources": [],
                "source_type": "local",
                "is_grounded": False,
                "llm_provider": "none",
                "has_external_llm": False,
                "engine": "llm_rag_pipeline",
            }, session)

        # Step 2: Check conversational starters / greetings / gratitude / farewells
        conv_result = self._check_conversational_match(cleaned_query, session)
        if conv_result is not None:
            self._record_session_response(session, user_query, conv_result["response"])
            conv_result.setdefault("confidence_level", "high")
            conv_result.setdefault("domain", "conversational")
            conv_result.setdefault("engine", "conversational_rule_engine")
            conv_result.setdefault("sources", [])
            conv_result.setdefault("online_sources", [])
            conv_result.setdefault("source_type", "conversational")
            conv_result.setdefault("is_grounded", False)
            conv_result.setdefault("llm_provider", "conversational")
            conv_result.setdefault("has_external_llm", False)
            return self._enrich_response(conv_result, session)

        # Step 3: Check conversational follow-ups
        followup_result = self._check_followup(cleaned_query, session)
        if followup_result is not None and not (self.rag_pipeline.llm_provider.is_available() and self.rag_pipeline.llm_provider.get_info().get("external_llm_configured")):
            self._record_session_response(session, user_query, followup_result["response"])
            followup_result.setdefault("confidence_level", "high")
            tag = followup_result.get("tag", "conversational")
            followup_result.setdefault("domain", self.semantic_search.get_domain(tag))
            followup_result.setdefault("engine", "llm_rag_pipeline")
            followup_result.setdefault("sources", [])
            followup_result.setdefault("online_sources", [])
            followup_result.setdefault("source_type", "local")
            followup_result.setdefault("is_grounded", True)
            followup_result.setdefault("llm_provider", "grounded_retrieval")
            followup_result.setdefault("has_external_llm", False)
            return self._enrich_response(followup_result, session)

        # Step 4: Retrieve official online documentation if requested/applicable
        online_snippet = None
        online_sources = []
        online_status = "disabled"
        online_error = None

        analysis = self.rag_pipeline.analyze_question(user_query)
        domain_hint = analysis.get("domain_hint")
        if not domain_hint and session.get("last_domain"):
            domain_hint = session.get("last_domain")

        if use_online:
            online_doc = self.online_retriever.retrieve_for_query(
                query=user_query,
                domain_hint=domain_hint,
                force_refresh=force_refresh,
            )
            if online_doc:
                if online_doc.success and online_doc.snippet:
                    online_snippet = online_doc.snippet
                    online_sources = [
                        {
                            "title": online_doc.title,
                            "url": online_doc.url,
                            "domain": online_doc.domain,
                            "source_name": online_doc.source_name,
                            "type": "official_online_doc",
                        }
                    ]
                    online_status = "success"
                else:
                    online_status = online_doc.status or "failed"
                    online_error = online_doc.error_message

        # Step 5: Execute RAG Pipeline with LLM Generation
        rag_result = self.rag_pipeline.query(
            user_query=user_query,
            session_id=session["session_id"],
            session=session,
            online_snippet=online_snippet,
            online_sources=online_sources,
        )

        rag_result["session_id"] = session["session_id"]
        rag_result["engine"] = "llm_rag_pipeline"
        rag_result["online_status"] = online_status
        if online_error:
            rag_result["online_error"] = online_error

        # Determine source type
        has_local = bool(rag_result.get("sources"))
        has_online = bool(online_sources)
        if has_local and has_online:
            rag_result["source_type"] = "combined"
        elif has_online:
            rag_result["source_type"] = "online"
        else:
            rag_result["source_type"] = "local"

        # Step 6: Update session context
        topic = rag_result.get("tag")
        if topic and topic != "insufficient_knowledge":
            session["last_topic"] = topic
            session["last_domain"] = rag_result.get("domain")
        self._record_session_response(
            session,
            user_query,
            rag_result["response"],
            topic=topic,
        )

        rag_result["conversation_id"] = session["session_id"]
        rag_result["conversation_title"] = session.get("title", "New Conversation")
        return self._enrich_response(rag_result, session, user_query)

    # -------------------------------------------------------------------------
    # Conversation Lifecycle Management Proxy Methods (Phase 7)
    # -------------------------------------------------------------------------
    def list_conversations(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List all persistent conversations sorted by updated_at descending."""
        return self.conversation_manager.list_conversations(limit=limit)

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve conversation metadata by ID."""
        return self.conversation_manager.get_conversation(conversation_id)

    def create_conversation(
        self,
        title: Optional[str] = None,
        conversation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a new conversation session."""
        conv = self.conversation_manager.create_conversation(title=title, conversation_id=conversation_id)
        cid = conv["id"]
        self.sessions[cid] = {
            "session_id": cid,
            "conversation_id": cid,
            "title": conv["title"],
            "last_topic": None,
            "last_domain": None,
            "last_user_query": None,
            "last_bot_response": None,
            "recent_responses": [],
            "turn_count": 0,
        }
        return conv

    def rename_conversation(self, conversation_id: str, new_title: str) -> bool:
        """Rename an existing conversation."""
        success = self.conversation_manager.rename_conversation(conversation_id, new_title)
        if success and conversation_id in self.sessions:
            self.sessions[conversation_id]["title"] = new_title.strip()
        return success

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and all its messages."""
        success = self.conversation_manager.delete_conversation(conversation_id)
        if conversation_id in self.sessions:
            del self.sessions[conversation_id]
        return success

    def clear_conversation(self, conversation_id: str) -> bool:
        """Clear all messages inside a conversation."""
        self.clear_session(conversation_id)
        return True

    def get_conversation_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve message history for a conversation."""
        return self.conversation_manager.get_messages(conversation_id, limit=limit)

    # -------------------------------------------------------------------------
    # Advanced Troubleshooting Engine Proxy Methods (Phase 9)
    # -------------------------------------------------------------------------
    def diagnose_troubleshooting(
        self,
        user_query: str,
        session_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Directly query the troubleshooting engine with session context."""
        session = self.get_session(session_id)
        res = self.troubleshooting_engine.diagnose(user_query, session)
        if res:
            rec_diag = res.get("recommended_diagram")
            if rec_diag and rec_diag in self.diagram_selector.registry:
                res["diagram"] = self.diagram_selector.registry[rec_diag]
            return self._enrich_response(res, session, user_query)
        return None

    def list_troubleshooting_scenarios(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all 30 troubleshooting workflows with optional domain filter."""
        return self.troubleshooting_engine.list_scenarios(domain=domain)

    def get_troubleshooting_scenario(self, scenario_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve full details of a specific troubleshooting scenario."""
        return self.troubleshooting_engine.get_scenario(scenario_id)

    # -------------------------------------------------------------------------
    # Document Upload & Knowledge QA Proxy Methods (Phase 10)
    # -------------------------------------------------------------------------
    def save_document(
        self,
        file_bytes: bytes,
        filename: str,
        session_id: str,
    ) -> Dict[str, Any]:
        """Validate and store uploaded document."""
        return self.document_manager.save_document(file_bytes, filename, session_id)

    def list_documents(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List uploaded documents for session or globally."""
        return self.document_manager.list_documents(session_id=session_id)

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve full details of an uploaded document."""
        return self.document_manager.get_document(doc_id)

    def delete_document(self, doc_id: str) -> bool:
        """Safely delete uploaded document from disk and database."""
        return self.document_manager.delete_document(doc_id)


# Self-test block: enables running this file independently from terminal
if __name__ == "__main__":
    print("=" * 70)
    print("AI Cloud & IT Support Assistant - NLP Engine Self-Test")
    print("=" * 70)

    engine = ChatbotEngine(confidence_threshold=0.35)
    print(f"Loaded {len(engine.raw_intents)} intents.")
    print(f"Trained on {len(engine.patterns)} question patterns.\n")

    test_queries = [
        "hi",
        "HELLO!",
        "good morning",
        "how are you?",
        "what's up?",
        "bye",
        "talk to you later...",
        "thanks",
        "thank you",
        "thank you so much",
        "you're welcome",
        "you are welcome",
        "welcome",
        "appreciate it",
        "much appreciated",
        "no problem",
        "thanks bro",
        "thanks mate",
        "svg",
        "SVG",
        "   svg   ",
        "who are you?",
        "what can you do?",
        "introduce yourself",
        "what topics do you support?",
        "how are you doing?",
        "are you there?",
        "nice to meet you",
        # New conversation starters and variations
        "I have one doubt.",
        "I have a doubt",
        "i have one doubt",
        "I have a question.",
        "I have a question",
        "i have a question",
        "Can I ask you something?",
        "can i ask you something",
        "Can I ask something?",
        "Are you free?",
        "are you free",
        "ARE YOU FREE?",
        "Listen.",
        "listen",
        "Listen to me",
        "Tell me something.",
        "tell me something",
        "I need your help.",
        "I need your help",
        "i need your help",
        "Can you help me?",
        "can you help me",
        "help me",
        # Prefixed conversational queries
        "Hi, I have one doubt.",
        "Hello! I have a question.",
        "Hey! Can I ask you something?",
        "Hello, are you free?",
        "Hey, listen!",
        "Hi assistant, tell me something",
        "Hi, I need your help",
        "Hello! Can you help me?",
        # Technical questions (must NOT be confused with conversational starters)
        "What is Amazon EC2?",
        "Tell me about AWS EC2",
        "I have a question about S3 buckets",
        "I have one doubt about IAM roles and policies",
        "Can I ask you something about subnets?",
        "Can you help me troubleshoot permission denied publickey error on ec2?",
        "I need your help with 502 bad gateway",
        "What is free -h command in linux?",
        "How to check free memory in linux?",
        "Explain chmod and linux permissions",
        "What is the difference between TCP and UDP?",
        "How to troubleshoot permission denied publickey error on ec2?",
        "How to make a chocolate cake?",
        "",
    ]

    for query in test_queries:
        result = engine.get_response(query)
        print(f"Query: {query!r:35} -> Tag: {result['tag']:15} | Conf: {result['confidence']:.4f} | Fallback: {str(result['is_fallback']):5} | Resp: {result['response'][:45]}...")

    print("\n" + "=" * 70)
    print("Multi-Turn Context Awareness & Smart Follow-Up Test")
    print("=" * 70)

    # Session 1: EC2 Exploration with multiple follow-ups
    s1 = "session_user_alice"
    alice_flow = [
        "What is Amazon EC2?",
        "Explain more.",
        "Give an example.",
        "Explain in simple words.",
        "Why do we use it?",
        "What is the difference?",
        "Thank you",
    ]
    print(f"\n--- Testing Session 1 ({s1}) ---")
    for q in alice_flow:
        res = engine.get_response(q, session_id=s1)
        print(f"Alice: {q!r:25} -> Tag: {res['tag']:12} | Conf: {res['confidence']:.2f} | Resp: {res['response'][:50]}...")

    # Session 2: Multi-user context isolation (Bob asks about Docker at the same time)
    s2 = "session_user_bob"
    bob_flow = [
        "What is Docker?",
        "Give an example.",
        "How does it work?",
    ]
    print(f"\n--- Testing Session 2 ({s2} - Isolation from Alice) ---")
    for q in bob_flow:
        res = engine.get_response(q, session_id=s2)
        print(f"Bob:   {q!r:25} -> Tag: {res['tag']:12} | Conf: {res['confidence']:.2f} | Resp: {res['response'][:50]}...")

    # Session 3: Follow-up without prior technical context
    s3 = "session_fresh_charlie"
    print(f"\n--- Testing Session 3 ({s3} - Uncontextualized follow-up) ---")
    res_charlie = engine.get_response("Give an example.", session_id=s3)
    print(f"Charlie: 'Give an example.' -> Tag: {res_charlie['tag']:12} | Resp: {res_charlie['response']}")
