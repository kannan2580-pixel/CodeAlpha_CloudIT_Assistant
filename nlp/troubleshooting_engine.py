"""
Advanced Troubleshooting Engine for AI Cloud & IT Support Assistant.
Provides structured 7-part diagnostic workflows across 30 real-world scenarios:
- AWS (8 scenarios): EC2 SSH, Instance Status Checks, S3 403, IAM AccessDenied, VPC, Security Groups, NAT Gateway, ALB 502/503.
- Linux (8 scenarios): High CPU, High Memory, Disk Full, Permission Denied, SSH Refused, Service Failed, Process Hang, Network Failure.
- Networking (7 scenarios): DNS Failure, Connection Timeout, Packet Loss, IP Conflict, Port Reachability, Routing, Firewall Blocking.
- DevOps (7 scenarios): Docker Crash, Docker Build Failure, Jenkins Pipeline, K8s CrashLoopBackOff, Deployment Failure, Git Merge Conflict, CI/CD Errors.

Key Capabilities:
1. Standard 7-Part Diagnostic Response Format (Summary, Causes, Diagnostic Commands, Expected Output, Resolution, Verification, Prevention).
2. Safe Command Handling: Clear separation of Read-Only vs Modifying vs Destructive commands with explicit warnings. Zero credentials requested.
3. Multi-Step Context Awareness: State machine maintaining active troubleshooting context across multiple turns.
4. Integrated SVG Architecture Diagram recommendation for visual triage.
"""

import re
from typing import Dict, List, Optional, Any, Tuple


class SafeCommandAnalyzer:
    """Classifies terminal commands into read-only (safe), modifying, or destructive tiers."""

    DESTRUCTIVE_PATTERNS = [
        (r"\brm\s+-(r|f|rf|fr)\b", "Permanently deletes files and directories from the filesystem without trash recovery."),
        (r"\bkill\s+-9\b|\bkill\s+-s\s+(SIGKILL|KILL)\b", "Forcibly terminates process without allowing buffers to flush or state to save."),
        (r"\bfdisk\b|\bparted\b|\bmkfs\b", "Modifies raw disk partition tables or formats block devices, causing data loss."),
        (r"\bdd\s+if=", "Low-level block byte overwrite; can destroy boot records or overwrite active disks if target is wrong."),
        (r"\b(reboot|shutdown|init\s+0|poweroff)\b", "Halts or restarts the operating system, severing active network connections."),
        (r"\biptables\s+-F\b", "Flushes all firewall filter rules, potentially locking remote administrative access."),
    ]

    MODIFYING_PATTERNS = [
        (r"\bchmod\b", "Changes file permission bits; improper usage can lock out services or expose sensitive keys."),
        (r"\bchown\b", "Changes user and group ownership of files or directories."),
        (r"\bsystemctl\s+(restart|stop|reload)\b", "Restarts or stops system services, momentarily interrupting active traffic."),
        (r"\bdocker\s+(stop|rm|restart)\b", "Alters container lifecycle states."),
        (r"\bkubectl\s+(delete|scale|rollout\s+undo)\b", "Alters Kubernetes workloads or terminates running pods."),
        (r"\baws\s+ec2\s+(stop-instances|terminate-instances|reboot-instances)\b", "Changes EC2 instance state."),
    ]

    @classmethod
    def analyze(cls, command: str) -> Dict[str, Any]:
        """Analyze a command string and return its safety classification and warning."""
        clean = command.strip()

        for pattern, warning in cls.DESTRUCTIVE_PATTERNS:
            if re.search(pattern, clean, re.IGNORECASE):
                return {
                    "safety": "destructive",
                    "badge": "⚠️ DESTRUCTIVE ACTION",
                    "warning": warning,
                    "is_safe": False,
                }

        for pattern, warning in cls.MODIFYING_PATTERNS:
            if re.search(pattern, clean, re.IGNORECASE):
                return {
                    "safety": "modifying",
                    "badge": "⚠️ MODIFYING ACTION",
                    "warning": warning,
                    "is_safe": True,
                }

        return {
            "safety": "read_only",
            "badge": "🛡️ READ-ONLY DIAGNOSTIC",
            "warning": None,
            "is_safe": True,
        }


# =============================================================================
# SCENARIOS DATABASE: 30 REAL-WORLD TECHNICAL DIAGNOSTIC WORKFLOWS
# =============================================================================

TROUBLESHOOTING_SCENARIOS: Dict[str, Dict[str, Any]] = {
    # -------------------------------------------------------------------------
    # DOMAIN 1: AWS CLOUD COMPUTING (8 Scenarios)
    # -------------------------------------------------------------------------
    "aws_ec2_ssh": {
        "id": "aws_ec2_ssh",
        "domain": "aws",
        "title": "Amazon EC2 SSH Connection Failure",
        "trigger_keywords": [
            "ec2 ssh", "ssh ec2", "ec2 connection timed out", "ec2 permission denied publickey",
            "cannot connect to ec2", "cant ssh into ec2", "ssh into ec2 failed", "ec2 host key verification",
            "ssh permission denied ec2", "ec2 is not connecting", "ec2 not connecting", "my ec2 is not connecting",
            "cant connect to ec2", "can't connect to ec2", "unable to connect to ec2", "not connecting to ec2",
            "connect to my ec2", "connect to ec2", "ssh to ec2", "ssh into ec2"
        ],
        "ambiguity_check": r"(my\s+)?ec2.*(not\s+connect|fail.*connect|cannot\s+connect|cant\s+connect|can\'t\s+connect|unable\s+to\s+connect)|^.*(cannot|can\'t|unable\s+to|how\s+to)\s*(connect|ssh)\s*(in)?to\s*(my\s+)?ec2(\s+instance)?$",
        "clarification_prompt": (
            "To give you the exact diagnostic steps, which specific error or symptom are you observing?\n\n"
            "1. **`Connection timed out`** — Network path, Security Group, or Public IP issue.\n"
            "2. **`Permission denied (publickey)`** — SSH private key, file permissions, or username mismatch.\n"
            "3. **`Connection refused`** — Port 22 is open, but `sshd` daemon is stopped or crashed on the instance.\n"
            "4. **`Host key verification failed`** — The instance was re-created with a new IP/key signature."
        ),
        "summary": "SSH connection to the Amazon EC2 instance fails, typically caused by security group firewall blocks, missing public IP, invalid private key permissions, or crashed sshd daemon.",
        "causes": [
            "Security Group does not allow inbound TCP port 22 from client's current public IP.",
            "Instance is located in a private subnet without public IP or route to Internet Gateway.",
            "Local SSH private key permissions are too open (must be chmod 400).",
            "Wrong remote default username (e.g., using 'root' instead of 'ubuntu', 'ec2-user', or 'admin').",
            "SSHD daemon crashed or stopped inside the guest operating system."
        ],
        "diagnostic_commands": [
            {"cmd": "curl -s https://checkip.amazonaws.com", "desc": "Determine your current public egress IP address.", "safety": "read_only"},
            {"cmd": "nc -zv -w 5 <ec2-public-ip> 22", "desc": "Test whether TCP port 22 is reachable across the internet path.", "safety": "read_only"},
            {"cmd": "ssh -vvv -i ~/.ssh/my-key.pem ubuntu@<ec2-public-ip>", "desc": "Execute SSH with triple-verbose debug logging to isolate the exact handshake failure step.", "safety": "read_only"},
            {"cmd": "aws ec2 describe-instance-status --instance-ids <instance-id>", "desc": "Verify whether instance passed both System and Instance status checks (2/2 passing).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Netcat reports 'Connection to <ip> 22 port [tcp/ssh] succeeded!' and SSH authenticates into remote shell.",
            "unhealthy": "Netcat hangs with 'Connection timed out' or reports 'Connection refused'; SSH reports 'Permission denied (publickey)'."
        },
        "resolution_steps": [
            "Update EC2 Security Group: In AWS Console -> EC2 -> Security Groups -> Edit Inbound Rules -> Add Rule: SSH (TCP 22), Source: 'My IP' (CIDR /32).",
            "Verify Subnet Route Table: Ensure public subnet route table contains `0.0.0.0/0 -> igw-xxxx`.",
            "Fix Local Key Permissions: Run `chmod 400 ~/.ssh/my-key.pem` on your local machine.",
            "Use Correct Default Username: Amazon Linux/RHEL: `ec2-user`, Ubuntu: `ubuntu`, Debian: `admin`, CentOS: `centos`.",
            "If SSH remains blocked: Connect via AWS Systems Manager Session Manager (`aws ssm start-session --target <id>`) or EC2 Instance Connect."
        ],
        "verification_steps": [
            "Re-run `nc -zv -w 5 <ec2-public-ip> 22` to confirm open port reachability.",
            "Connect using `ssh -i ~/.ssh/my-key.pem <user>@<ec2-public-ip>` and confirm successful login prompt."
        ],
        "prevention": [
            "Use AWS Systems Manager (SSM) Session Manager to access instances over outbound HTTPS port 443 without opening inbound port 22.",
            "Never open SSH port 22 to 0.0.0.0/0; restrict access to corporate VPN or specific office static IPs.",
            "Configure EC2 Serial Console access in advance to rescue instances with broken network configurations."
        ],
        "recommended_diagram": "aws_security_group_nacl"
    },

    "aws_instance_status_check": {
        "id": "aws_instance_status_check",
        "domain": "aws",
        "title": "Amazon EC2 Instance Status Check Failure (1/2 or 0/2 Checks)",
        "trigger_keywords": [
            "instance status check", "system status check", "1/2 checks", "0/2 checks",
            "status check failed", "ec2 status check failed", "impaired ec2"
        ],
        "summary": "Amazon EC2 instance is reporting impaired status (1/2 or 0/2 checks passing) in the AWS Management Console.",
        "causes": [
            "System Status Check Failure (0/2): Underlying AWS physical host hardware, network, or power loss.",
            "Instance Status Check Failure (1/2): Guest OS corruption, kernel panic, exhausted memory/file handles, or corrupted filesystem.",
            "Corrupted /etc/fstab entry preventing the Linux kernel from mounting root or secondary EBS volumes upon boot."
        ],
        "diagnostic_commands": [
            {"cmd": "aws ec2 describe-instance-status --instance-ids <instance-id>", "desc": "Check whether SystemStatus or InstanceStatus is reporting 'impaired'.", "safety": "read_only"},
            {"cmd": "aws ec2 get-console-output --instance-id <instance-id>", "desc": "Retrieve boot console logs to inspect for kernel panic, OOM errors, or fsck failures.", "safety": "read_only"},
            {"cmd": "aws ec2 get-console-screenshot --instance-id <instance-id>", "desc": "Capture screenshot of the instance display during boot hang.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "SystemStatus: {Status: 'ok'}, InstanceStatus: {Status: 'ok'}. Both status checks 2/2 passing.",
            "unhealthy": "SystemStatus: {Status: 'impaired'} or InstanceStatus: {Status: 'impaired'} with console errors like 'Kernel panic - not syncing' or 'Emergency mode'."
        },
        "resolution_steps": [
            "For System Status Check Failure (AWS Hardware Issue): Stop the instance and start it again (`aws ec2 stop-instances` then `aws ec2 start-instances`). This forces AWS to migrate your instance to a fresh physical host machine.",
            "For Instance Status Check Failure (OS Issue): Inspect console log for fstab errors or disk full.",
            "Rescue via Detached Volume: Stop impaired instance, detach its root EBS volume, attach it as `/dev/xvdf` to a healthy recovery instance, mount it, fix `/etc/fstab` or corrupted drivers, reattach as root `/dev/xvda`, and boot."
        ],
        "verification_steps": [
            "Monitor instance status: `aws ec2 describe-instance-status --instance-ids <id>` until Status reports 'ok' for both checks (2/2 passing).",
            "Verify SSH and application services are responding."
        ],
        "prevention": [
            "Set up AWS CloudWatch Alarms with EC2 Auto Recovery to automatically migrate instances when System Status Checks fail.",
            "Always test `/etc/fstab` changes with `sudo mount -a` before rebooting.",
            "Maintain automated daily AMI snapshots using AWS Backup."
        ],
        "recommended_diagram": "aws_ec2_architecture"
    },

    "aws_s3_access_denied": {
        "id": "aws_s3_access_denied",
        "domain": "aws",
        "title": "Amazon S3 Access Denied (HTTP 403 Forbidden)",
        "trigger_keywords": [
            "s3 access denied", "s3 403", "403 forbidden s3", "s3 accessdenied",
            "cannot access s3 bucket", "s3 permission denied", "s3 getobject denied"
        ],
        "summary": "Amazon S3 requests return HTTP 403 Forbidden Access Denied when attempting to upload, download, or list objects.",
        "causes": [
            "IAM user, role, or instance profile lacks explicit `s3:GetObject` or `s3:PutObject` permissions.",
            "S3 Bucket Policy contains an explicit `Deny` statement overriding allow permissions.",
            "S3 Block Public Access is enabled at the account or bucket level blocking anonymous or public policies.",
            "Object is encrypted with AWS KMS, and the IAM principal lacks `kms:Decrypt` or `kms:GenerateDataKey` permissions.",
            "Cross-account access: Destination bucket policy does not grant permission to the calling account's role."
        ],
        "diagnostic_commands": [
            {"cmd": "aws sts get-caller-identity", "desc": "Confirm which exact IAM ARN principal is making the S3 request.", "safety": "read_only"},
            {"cmd": "aws s3api get-bucket-policy --bucket <bucket-name>", "desc": "Inspect bucket policy for explicit Deny rules or condition blocks.", "safety": "read_only"},
            {"cmd": "aws s3api get-public-access-block --bucket <bucket-name>", "desc": "Check whether S3 Block Public Access is enforcing restrictions.", "safety": "read_only"},
            {"cmd": "aws s3 ls s3://<bucket-name>/", "desc": "Test whether listing permissions (s3:ListBucket) are functioning.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "S3 operations succeed with HTTP 200 OK and return object bytes or directory listing.",
            "unhealthy": "An error occurred (AccessDenied) when calling the GetObject/PutObject operation: Access Denied (HTTP 403)."
        },
        "resolution_steps": [
            "Verify IAM Identity Permissions: Ensure calling IAM role contains `s3:GetObject`, `s3:PutObject`, and `s3:ListBucket` on `arn:aws:s3:::bucket-name` and `arn:aws:s3:::bucket-name/*`.",
            "Review Bucket Policy: Look for condition statements restricting `aws:sourceIp` or `aws:PrincipalArn` that might exclude your current IP/role.",
            "Check KMS Key Policy: If bucket uses SSE-KMS, add `kms:Decrypt` and `kms:GenerateDataKey` on the KMS key policy for the principal.",
            "Resolve Cross-Account Ownership: When writing objects cross-account, use bucket owner enforced (`BucketOwnerEnforced`) to disable object ACLs."
        ],
        "verification_steps": [
            "Run `aws s3 cp test.txt s3://<bucket-name>/test.txt` and `aws s3 cp s3://<bucket-name>/test.txt -` to confirm read/write success.",
            "Verify CloudTrail event logs record `AccessDenied: false`."
        ],
        "prevention": [
            "Use S3 IAM Policy Simulator (`aws iam simulate-principal-policy`) to test permissions before deploying.",
            "Standardize on S3 Object Ownership: Bucket Owner Enforced to eliminate legacy ACL permission conflicts.",
            "Enable S3 Server Access Logging and CloudTrail data events to monitor permission blocks."
        ],
        "recommended_diagram": "aws_s3_architecture"
    },

    "aws_iam_access_denied": {
        "id": "aws_iam_access_denied",
        "domain": "aws",
        "title": "AWS IAM AccessDenied & Policy Authorization Failures",
        "trigger_keywords": [
            "iam access denied", "iam accessdenied", "explicit deny", "implicit deny",
            "not authorized to perform", "iam policy error", "scp blocking", "permission boundary"
        ],
        "summary": "AWS API calls fail with 'ClientError: An error occurred (AccessDenied) when calling the ... operation: User ... is not authorized to perform ...'",
        "causes": [
            "Implicit Deny: No policy statement explicitly grants permission for the requested action on the target resource.",
            "Explicit Deny: An attached Identity policy, Resource policy, or Service Control Policy (SCP) explicitly denies the action.",
            "AWS Organizations Service Control Policy (SCP) at the OU or account level blocking the action.",
            "IAM Permissions Boundary attached to the user/role restricting maximum allowable permissions.",
            "Session Policy or STS token scope reduced during AssumeRole."
        ],
        "diagnostic_commands": [
            {"cmd": "aws sts get-caller-identity", "desc": "Identify active principal ARN, User ID, and AWS Account ID.", "safety": "read_only"},
            {"cmd": "aws iam list-attached-user-policies --user-name <user>", "desc": "List managed policies attached to the user.", "safety": "read_only"},
            {"cmd": "aws iam simulate-principal-policy --policy-source-arn <arn> --action-names <service:action>", "desc": "Simulate authorization decision to isolate which policy denies the call.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "API call returns status code 200 with requested resource payload; Policy Simulator returns 'evalDecision: allowed'.",
            "unhealthy": "User: arn:aws:iam::123:user/dev is not authorized to perform: ec2:RunInstances on resource: arn:aws:ec2:... with an explicit deny."
        },
        "resolution_steps": [
            "Decode Authorization Failure Message: If using STS, run `aws sts decode-authorization-message --encoded-message <token>` to see the exact reason and policy type.",
            "Check for Explicit Deny: Search all attached policies for `\"Effect\": \"Deny\"` statements matching the action.",
            "Check Permissions Boundary: If user has a permissions boundary, the action must be allowed in BOTH the boundary AND the identity policy.",
            "Check SCPs: In AWS Organizations master account, review SCPs applied to the member account's Organizational Unit."
        ],
        "verification_steps": [
            "Re-run the failing AWS CLI command with `--debug` and confirm HTTP 200 OK.",
            "Check AWS CloudTrail for eventName matching the action and verify errorCode is empty."
        ],
        "prevention": [
            "Follow Principle of Least Privilege using AWS IAM Access Analyzer to generate scoped policies from CloudTrail logs.",
            "Use Service Control Policies strictly for guardrails (e.g. denying disabling CloudTrail or deleting VPCs) rather than day-to-day permissions."
        ],
        "recommended_diagram": "aws_iam_role_flow"
    },

    "aws_vpc_connectivity": {
        "id": "aws_vpc_connectivity",
        "domain": "aws",
        "title": "AWS VPC Subnet Routing & Gateway Connectivity Issues",
        "trigger_keywords": [
            "vpc connectivity", "vpc routing problem", "cannot reach internet vpc",
            "vpc peering timeout", "route table issue", "vpc internet gateway not working"
        ],
        "summary": "Instances inside an Amazon VPC cannot reach the public internet, on-premises networks, or peered VPCs due to missing route table entries or gateway misconfigurations.",
        "causes": [
            "Public subnet route table lacks default route `0.0.0.0/0 -> igw-xxxx` pointing to the Internet Gateway.",
            "Private subnet route table lacks route `0.0.0.0/0 -> nat-xxxx` pointing to a functional NAT Gateway.",
            "VPC Peering connection established, but route tables in one or both VPCs were not updated with the peer CIDR block.",
            "Overlapping CIDR blocks between peering VPCs or on-premises VPN networks.",
            "Network ACL outbound rules blocking ephemeral return ports (1024-65535)."
        ],
        "diagnostic_commands": [
            {"cmd": "aws ec2 describe-route-tables --filters 'Name=association.subnet-id,Values=<subnet-id>'", "desc": "Inspect active route entries for the subnet.", "safety": "read_only"},
            {"cmd": "aws ec2 describe-nat-gateways --nat-gateway-ids <nat-id>", "desc": "Check whether NAT Gateway state is 'available' and verify its public subnet placement.", "safety": "read_only"},
            {"cmd": "aws ec2 describe-network-acls --filters 'Name=association.subnet-id,Values=<subnet-id>'", "desc": "Check Network ACL inbound and outbound rules.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Route table contains active target routes; Reachability Analyzer confirms open network path.",
            "unhealthy": "Route state displays 'blackhole' (target gateway deleted), or route 0.0.0.0/0 is entirely absent."
        },
        "resolution_steps": [
            "Fix Public Subnet Route: Add route `0.0.0.0/0` with target set to Internet Gateway (`igw-xxxx`).",
            "Fix Private Subnet Route: Add route `0.0.0.0/0` with target set to NAT Gateway (`nat-xxxx`).",
            "Clean Blackhole Routes: If target gateway was replaced, delete stale blackhole route and re-add with new gateway ID.",
            "Fix VPC Peering: In VPC A route table, add `<VPC-B-CIDR> -> pcx-xxxx`. In VPC B route table, add `<VPC-A-CIDR> -> pcx-xxxx`."
        ],
        "verification_steps": [
            "Run AWS VPC Reachability Analyzer between instance ENI and destination gateway.",
            "From inside the instance, test ICMP ping or HTTP curl to public endpoints."
        ],
        "prevention": [
            "Maintain separate, clearly named Route Tables for Public (`rtb-public`) and Private (`rtb-private`) tiers.",
            "Plan VPC CIDR blocks systematically (e.g. 10.0.0.0/16, 10.1.0.0/16) to avoid overlapping ranges."
        ],
        "recommended_diagram": "aws_vpc_architecture"
    },

    "aws_security_group_errors": {
        "id": "aws_security_group_errors",
        "domain": "aws",
        "title": "AWS Security Group Misconfigurations & Blocked Traffic",
        "trigger_keywords": [
            "security group error", "security group not working", "sg blocking traffic",
            "security group inbound rule", "security group rules missing"
        ],
        "summary": "Inbound or outbound traffic to EC2 instances, RDS databases, or ALBs is silently dropped due to missing or misconfigured Security Group rules.",
        "causes": [
            "Security Groups have an implicit deny: Any traffic not explicitly permitted by an ALLOW rule is dropped.",
            "Inbound rule specifies incorrect protocol (e.g., UDP instead of TCP) or incorrect port number.",
            "Source CIDR restriction is outdated (e.g. dynamic home IP changed).",
            "Security Group Chaining issue: Target instance references source SG ID, but traffic passes through an ALB that changes source IP.",
            "Outbound rules were modified: Default outbound allow-all (0.0.0.0/0) rule was removed."
        ],
        "diagnostic_commands": [
            {"cmd": "aws ec2 describe-security-groups --group-ids <sg-id>", "desc": "Dump all inbound (IpPermissions) and outbound (IpPermissionsEgress) rules.", "safety": "read_only"},
            {"cmd": "aws ec2 describe-instances --instance-ids <id> --query 'Reservations[].Instances[].SecurityGroups'", "desc": "Check which exact Security Groups are currently attached to the instance ENI.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Inbound rule allows expected port (e.g. 443) from expected CIDR; outbound rule allows 0.0.0.0/0.",
            "unhealthy": "No rule matching incoming traffic port/CIDR; packets are dropped without sending RST or ICMP error."
        },
        "resolution_steps": [
            "Add Missing Inbound Rule: In AWS Console -> Security Groups -> Edit Inbound Rules -> Protocol: TCP, Port: <port>, Source: <source-ip/32 or sg-id>.",
            "Use Security Group Referencing (Chaining): In multi-tier apps, allow App SG as source on Database SG (e.g. Port 5432, Source: `sg-app123`) instead of hardcoding IPs.",
            "Remember Statefulness: Security Groups are stateful; return traffic is automatically allowed. Do not create outbound rules for inbound requests."
        ],
        "verification_steps": [
            "Run netcat from client: `nc -zv <instance-ip> <port>` to verify handshake success.",
            "Check VPC Flow Logs for action `ACCEPT` on the ENI interface."
        ],
        "prevention": [
            "Tag Security Groups with clear environment and tier names (`sg-prod-web`, `sg-prod-db`).",
            "Enable VPC Flow Logs to monitor rejected connections and verify firewall rule enforcement."
        ],
        "recommended_diagram": "aws_security_group_nacl"
    },

    "aws_nat_gateway_failure": {
        "id": "aws_nat_gateway_failure",
        "domain": "aws",
        "title": "AWS NAT Gateway Connectivity & Egress Failure",
        "trigger_keywords": [
            "nat gateway failure", "nat gateway not working", "private subnet no internet nat",
            "nat gateway timeout", "nat gateway status check"
        ],
        "summary": "Private subnet instances cannot reach external internet endpoints through the AWS Managed NAT Gateway.",
        "causes": [
            "NAT Gateway was mistakenly deployed into a Private Subnet instead of a Public Subnet.",
            "The Public Subnet containing the NAT Gateway lacks a route `0.0.0.0/0 -> igw-xxxx` to the Internet Gateway.",
            "Private subnet route table has not been configured with `0.0.0.0/0 -> nat-xxxx`.",
            "NAT Gateway is in state 'failed' or 'deleting' due to Elastic IP allocation limits or subnet errors."
        ],
        "diagnostic_commands": [
            {"cmd": "aws ec2 describe-nat-gateways --nat-gateway-ids <nat-id>", "desc": "Verify State ('available') and SubnetId of the NAT Gateway.", "safety": "read_only"},
            {"cmd": "aws ec2 describe-route-tables --filters 'Name=association.subnet-id,Values=<nat-subnet-id>'", "desc": "Confirm the NAT Gateway's subnet has a route to the Internet Gateway (igw-xxxx).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "NAT Gateway state is 'available', SubnetId is a public subnet with IGW route, Elastic IP is attached.",
            "unhealthy": "NAT Gateway state is 'failed', or its subnet has no route to an Internet Gateway."
        },
        "resolution_steps": [
            "Ensure Proper Placement: The NAT Gateway MUST reside in a Public Subnet with an allocated Elastic IP.",
            "Update Public Subnet Route: Ensure the subnet where NAT Gateway resides has route `0.0.0.0/0 -> igw-xxxx`.",
            "Update Private Subnet Route: In private subnet route tables, add `0.0.0.0/0 -> nat-xxxx`.",
            "Recreate if Failed: If state is 'failed', delete and re-provision NAT Gateway in a valid public subnet."
        ],
        "verification_steps": [
            "From an instance in the private subnet, run `curl -I https://aws.amazon.com` or `curl ifconfig.me`.",
            "Verify the returned public IP matches the Elastic IP attached to the NAT Gateway."
        ],
        "prevention": [
            "Deploy one NAT Gateway per Availability Zone for high availability across multi-AZ workloads.",
            "Use VPC Endpoints (Gateway endpoints for S3/DynamoDB) to keep internal traffic off the NAT Gateway and save data transfer costs."
        ],
        "recommended_diagram": "aws_nat_gateway"
    },

    "aws_alb_502_503": {
        "id": "aws_alb_502_503",
        "domain": "aws",
        "title": "AWS Application Load Balancer HTTP 502 / 503 Errors",
        "trigger_keywords": [
            "alb 502", "alb 503", "502 bad gateway alb", "503 service unavailable alb",
            "load balancer 502", "load balancer 503", "target group unhealthy"
        ],
        "summary": "Requests routed through an AWS Application Load Balancer (ALB) fail with HTTP 502 Bad Gateway or HTTP 503 Service Unavailable.",
        "causes": [
            "HTTP 502 Bad Gateway: Target instance closed connection with TCP RST or FIN before sending complete response, or target response exceeded idle timeout.",
            "HTTP 502 Bad Gateway: Target returned a malformed HTTP response or invalid headers.",
            "HTTP 503 Service Unavailable: No healthy targets registered in the Target Group (all targets failed health checks).",
            "HTTP 503 Service Unavailable: Target Group capacity is zero, or targets cannot handle request volume."
        ],
        "diagnostic_commands": [
            {"cmd": "aws elbv2 describe-target-health --target-group-arn <tg-arn>", "desc": "Check health state of all registered targets (healthy, unhealthy, draining).", "safety": "read_only"},
            {"cmd": "aws elbv2 describe-load-balancers --names <alb-name>", "desc": "Inspect ALB state, security groups, and idle timeout settings.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "TargetHealth: {State: 'healthy'}. ALB forwards traffic and returns backend HTTP 200/301.",
            "unhealthy": "TargetHealth: {State: 'unhealthy', Reason: 'Target.FailedHealthChecks', Description: 'Connection refused'}."
        },
        "resolution_steps": [
            "For 503 (No Healthy Targets): Check Target Group Health Check settings (path, port, HTTP code matcher 200). Ensure backend service is running (`systemctl status nginx`).",
            "Check Target Security Group: Ensure backend instance Security Group allows inbound traffic on the service port directly from the ALB's Security Group.",
            "For 502 (Premature Close): Ensure target server keep-alive timeout is LONGER than ALB idle timeout (e.g. ALB = 60s, Node.js/Nginx keepAliveTimeout = 65s).",
            "Inspect Target Logs: Check `/var/log/nginx/error.log` or application logs on the backend instance for crashes."
        ],
        "verification_steps": [
            "Run `curl -Iv https://<alb-dns-name>/` to confirm HTTP 200 OK from client.",
            "Check CloudWatch metric `HTTPCode_Target_5XX_Count` drops to zero."
        ],
        "prevention": [
            "Always set application web server keep-alive timeout higher than the ALB idle timeout.",
            "Configure Auto Scaling Groups attached to Target Groups to replace unhealthy instances automatically.",
            "Set up CloudWatch Alarms for `UnHealthyHostCount >= 1`."
        ],
        "recommended_diagram": "aws_alb"
    },

    # -------------------------------------------------------------------------
    # DOMAIN 2: LINUX ADMINISTRATION (8 Scenarios)
    # -------------------------------------------------------------------------
    "linux_high_cpu": {
        "id": "linux_high_cpu",
        "domain": "linux",
        "title": "Linux High CPU Utilization & Runaway Processes",
        "trigger_keywords": [
            "high cpu linux", "linux cpu 100", "cpu spike linux", "cpu utilization high",
            "kill runaway process", "load average high linux", "troubleshoot high cpu"
        ],
        "summary": "Linux system CPU utilization spikes to near 100% or load average significantly exceeds the number of available CPU cores.",
        "causes": [
            "Runaway process executing infinite compute loop.",
            "Too many concurrent worker threads (e.g. Apache/PHP-FPM/Node.js).",
            "High CPU I/O wait (`%wa` in top) indicating storage disk bottleneck rather than pure CPU computation.",
            "Cryptominer malware or rogue background cron task."
        ],
        "diagnostic_commands": [
            {"cmd": "top -b -n 1 | head -n 20", "desc": "Inspect real-time CPU breakdown (us, sy, wa, id) and top consuming processes.", "safety": "read_only"},
            {"cmd": "ps aux --sort=-%cpu | head -n 10", "desc": "List the top 10 CPU-consuming processes with PID, User, and Command path.", "safety": "read_only"},
            {"cmd": "uptime", "desc": "Check 1, 5, and 15-minute load averages against available CPU core count (`nproc`).", "safety": "read_only"},
            {"cmd": "vmstat 1 5", "desc": "Monitor CPU context switching, system interrupts, and run queue depth.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Idle CPU (`%id`) > 30%, load average is less than or equal to total CPU cores (`nproc`).",
            "unhealthy": "Idle CPU (`%id`) < 5%, single process consuming 99%+ CPU, load average > 4x core count."
        },
        "resolution_steps": [
            "Identify Rogue PID: Use `ps aux --sort=-%cpu | head -n 5` to locate offending PID.",
            "Graceful Termination: Send SIGTERM first: `kill -15 <PID>`. Allow process up to 10 seconds to flush state.",
            "Forced Termination (Only if unresponsive): If process ignores SIGTERM, send SIGKILL: `kill -9 <PID>`.",
            "Throttle CPU Priority: If process must keep running, lower its priority with `renice +10 -p <PID>`."
        ],
        "verification_steps": [
            "Run `top -b -n 1 | head -n 12` to confirm `%id` (idle) recovers above 50%.",
            "Confirm load average begins declining towards normal core count."
        ],
        "prevention": [
            "Set systemd resource limits (`CPUQuota=50%` in unit file) or Docker cgroup limits (`--cpus 1.5`).",
            "Configure alerts in Prometheus / Datadog when CPU exceeds 85% for more than 5 minutes."
        ],
        "recommended_diagram": "linux_process_management"
    },

    "linux_high_memory": {
        "id": "linux_high_memory",
        "domain": "linux",
        "title": "Linux High Memory Usage & Out-Of-Memory (OOM) Killer",
        "trigger_keywords": [
            "high memory linux", "linux oom", "out of memory linux", "oom killer",
            "linux ram full", "memory leak linux", "swap usage high"
        ],
        "summary": "Linux system memory is exhausted, swap space is thrashing, or the Linux kernel OOM Killer is terminating critical processes.",
        "causes": [
            "Application memory leak gradually consuming heap space over time.",
            "Misinterpreting Linux buffer/cache as used RAM (Linux uses free RAM for disk caching).",
            "JVM or database buffer pool configured with max heap exceeding available physical RAM.",
            "Heavy swap thrashing degrading I/O throughput."
        ],
        "diagnostic_commands": [
            {"cmd": "free -h", "desc": "Inspect total, used, free, shared, buff/cache, and available RAM.", "safety": "read_only"},
            {"cmd": "ps aux --sort=-%mem | head -n 10", "desc": "Identify the top 10 memory-consuming processes by Resident Set Size (RSS).", "safety": "read_only"},
            {"cmd": "dmesg -T | grep -i -E 'oom|out of memory|killed process'", "desc": "Check kernel ring buffer for invoked OOM Killer events and terminated PIDs.", "safety": "read_only"},
            {"cmd": "vmstat -s", "desc": "Display memory statistics including active/inactive memory and page fault counts.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Available RAM (`available` column in `free -h`) is > 20% of total RAM; swap usage is minimal.",
            "unhealthy": "Available RAM < 100MB; swap is 100% full; dmesg shows 'Out of memory: Kill process 1234 (mysqld)'."
        },
        "resolution_steps": [
            "Evaluate 'available' vs 'free': Remember `available` is the true metric; memory in `buff/cache` is instantly reclaimed by kernel when apps need it.",
            "Identify Memory Leaks: Use `ps -eo pid,ppid,cmd,%mem,--sort=-%mem | head` to locate high-RSS processes.",
            "Restart Leaking Service: Gracefully restart the offending service: `sudo systemctl restart <service>`.",
            "Configure Swap Space: If system lacks swap, create a temporary swap file: `sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile`."
        ],
        "verification_steps": [
            "Check `free -h` to verify available memory returns to safe thresholds.",
            "Verify the service restarted with clean base memory footprint."
        ],
        "prevention": [
            "Configure systemd `MemoryMax=` or `MemoryHigh=` to cap memory consumption per service.",
            "Tune application max heaps (e.g., `-Xmx4g` on an 8 GB system, leaving 4 GB for OS and buffers)."
        ],
        "recommended_diagram": "linux_process_management"
    },

    "linux_disk_space_full": {
        "id": "linux_disk_space_full",
        "domain": "linux",
        "title": "Linux Disk Space Full & Inode Exhaustion (No space left on device)",
        "trigger_keywords": [
            "disk space full", "no space left on device", "linux disk 100", "df -h full",
            "clean disk linux", "inode full", "disk full linux"
        ],
        "summary": "Linux commands fail with 'No space left on device' when storage volume blocks or filesystem inodes reach 100% capacity.",
        "causes": [
            "Runaway log files in `/var/log` (e.g. bloated syslog, nginx error.log, systemd journal).",
            "Accumulation of unused Docker container images, layers, and volumes in `/var/lib/docker`.",
            "Deleted open files: A process holds an open file descriptor to a deleted file; disk space is NOT freed until the process closes.",
            "Inode Exhaustion: Millions of tiny files (sessions, mail queue) exhausted filesystem inodes (`df -i` = 100%) even if gigabytes of disk space remain."
        ],
        "diagnostic_commands": [
            {"cmd": "df -h", "desc": "Check disk space utilization across all mounted partitions.", "safety": "read_only"},
            {"cmd": "df -i", "desc": "Check inode utilization percentage (crucial for detecting tiny file exhaustion).", "safety": "read_only"},
            {"cmd": "sudo du -sh /* 2>/dev/null | sort -h", "desc": "Locate largest top-level directories consuming space.", "safety": "read_only"},
            {"cmd": "sudo lsof +L1", "desc": "Find unlinked/deleted files still held open by running processes holding disk space.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "All partitions show Use% < 80% and IUse% < 80%.",
            "unhealthy": "Root partition `/` shows `Use% 100%` or `IUse% 100%`."
        },
        "resolution_steps": [
            "Locate Large Log Directories: Run `sudo du -sh /var/log/* | sort -h`. Truncate bloated logs safely without breaking handles: `sudo truncate -s 0 /var/log/<file>.log`.",
            "Vacuum Systemd Journal: Reclaim journal logs older than 3 days: `sudo journalctl --vacuum-time=3d`.",
            "Clean Docker System: Reclaim unused images, stopped containers, and build cache: `docker system prune -a --volumes`.",
            "Release Deleted Open Files: If `sudo lsof +L1` shows deleted files holding space, restart the holding process: `sudo systemctl restart <service>`."
        ],
        "verification_steps": [
            "Run `df -h /` and verify disk utilization drops below 80%.",
            "Test writing a test file: `touch /tmp/disk_test && rm /tmp/disk_test`."
        ],
        "prevention": [
            "Configure `logrotate` (`/etc/logrotate.conf`) with `maxsize` and `rotate` limits for all logs.",
            "Set up disk alerts at 80% and 90% capacity thresholds before total outage occurs."
        ],
        "recommended_diagram": "linux_fs_hierarchy"
    },

    "linux_permission_denied": {
        "id": "linux_permission_denied",
        "domain": "linux",
        "title": "Linux File Permission Denied & Ownership Errors",
        "trigger_keywords": [
            "permission denied linux", "chmod error", "chown error", "permission denied bash",
            "cannot execute permission denied", "selinux permission denied"
        ],
        "summary": "Users, scripts, or service daemons receive 'Permission denied' when trying to read, write, or execute files or directories.",
        "causes": [
            "User does not have read (4), write (2), or execute (1) permissions in the target file's rwx triad.",
            "Missing execute (`x`) permission on parent directory (execute is mandatory to enter/traverse directories).",
            "File is owned by a different user or group (`root:root` instead of `www-data:www-data`).",
            "SELinux is enforcing mandatory access controls, blocking access despite standard POSIX permissions being 777.",
            "Filesystem is mounted as read-only (`ro`) due to underlying hardware disk I/O errors."
        ],
        "diagnostic_commands": [
            {"cmd": "ls -la <path-to-file>", "desc": "Check exact file permission string, owner, group, and size.", "safety": "read_only"},
            {"cmd": "namei -l <path-to-file>", "desc": "Check permission permissions recursively for every parent directory in the path.", "safety": "read_only"},
            {"cmd": "id", "desc": "Check current user UID, GID, and supplementary group memberships.", "safety": "read_only"},
            {"cmd": "getenforce", "desc": "Check whether SELinux is active ('Enforcing', 'Permissive', or 'Disabled').", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "File has appropriate permissions (e.g. `-rwxr-xr-x 1 user group`) and user can access/run it.",
            "unhealthy": "Permission string lacks required bits (e.g. `-rw-r--r--` for an executable script) or parent dir lacks `+x`."
        },
        "resolution_steps": [
            "Make Script Executable: `chmod +x script.sh` (or `chmod 755 script.sh`).",
            "Fix Directory Traversal: Ensure all parent directories have execute rights: `chmod 755 /var/www/html`.",
            "Fix Ownership: Change ownership to service user: `sudo chown -R www-data:www-data /var/www/html`.",
            "Check SELinux Contexts: If SELinux is Enforcing, restore file context: `sudo restorecon -Rv /var/www/html`."
        ],
        "verification_steps": [
            "Test executing or reading the target file as the intended user: `sudo -u <user> head -n 1 <file>`.",
            "Confirm zero permission denied errors in terminal."
        ],
        "prevention": [
            "Follow standard permission conventions: 644 for files, 755 for directories and executables, 600/400 for private keys.",
            "Avoid running applications as `root`; use dedicated system service accounts."
        ],
        "recommended_diagram": "linux_permission_model"
    },

    "linux_ssh_refused": {
        "id": "linux_ssh_refused",
        "domain": "linux",
        "title": "Linux SSH Connection Refused (port 22: Connection refused)",
        "trigger_keywords": [
            "ssh connection refused", "connection refused port 22", "ssh connect to host port 22",
            "sshd connection refused", "ssh refused linux"
        ],
        "summary": "Connecting to a Linux machine via SSH fails immediately with 'ssh: connect to host <host> port 22: Connection refused'.",
        "causes": [
            "SSH service (`sshd`) is stopped, disabled, or crashed on the remote machine.",
            "`sshd_config` was edited with invalid syntax, causing `sshd` to fail on restart.",
            "SSH daemon was configured to listen on a non-standard port (e.g., 2222 instead of 22).",
            "Local Linux firewall (`ufw` or `iptables`) actively rejecting TCP SYN packets with RST."
        ],
        "diagnostic_commands": [
            {"cmd": "sudo systemctl status ssh || sudo systemctl status sshd", "desc": "Check if the SSH daemon service is active and running.", "safety": "read_only"},
            {"cmd": "sudo ss -tulpn | grep -i ssh", "desc": "Verify which IP address and port number sshd is actually listening on.", "safety": "read_only"},
            {"cmd": "sudo sshd -t", "desc": "Test SSH daemon configuration file syntax for errors.", "safety": "read_only"},
            {"cmd": "sudo ufw status verbose || sudo iptables -L -n", "desc": "Check local firewall rules for active rejection of port 22.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Service is 'active (running)', `ss -tulpn` shows `LISTEN 0 128 *:22 *:* users:((\"sshd\"))`.",
            "unhealthy": "Service is 'inactive (dead)' or 'failed'; `ss -tulpn` returns nothing for port 22."
        },
        "resolution_steps": [
            "Start SSH Service: Run `sudo systemctl start ssh` (Ubuntu/Debian) or `sudo systemctl start sshd` (RHEL/CentOS).",
            "Enable at Boot: Run `sudo systemctl enable ssh` to survive reboots.",
            "Fix Syntax Errors: Run `sudo sshd -t`. If errors are reported, correct `/etc/ssh/sshd_config` and restart: `sudo systemctl restart ssh`.",
            "Allow Through Firewall: `sudo ufw allow 22/tcp` or `sudo firewall-cmd --add-service=ssh --permanent && sudo firewall-cmd --reload`."
        ],
        "verification_steps": [
            "Test port reachability locally: `nc -zv 127.0.0.1 22`.",
            "Test from remote client: `ssh <user>@<host>` and confirm connection banner."
        ],
        "prevention": [
            "Always run `sudo sshd -t` before restarting SSH service after modifying `/etc/ssh/sshd_config`.",
            "Keep an existing active SSH terminal session open when editing SSH configs to prevent locking yourself out."
        ],
        "recommended_diagram": "net_tcp_handshake"
    },

    "linux_service_failed": {
        "id": "linux_service_failed",
        "domain": "linux",
        "title": "Linux systemd Service Startup Failure (Failed to start)",
        "trigger_keywords": [
            "systemd service failed", "service failed to start", "systemctl status failed",
            "unit failed linux", "journalctl service error", "service crash linux"
        ],
        "summary": "A Linux systemd service fails to start or crashes immediately upon startup, reporting 'Active: failed (Result: exit-code)'.",
        "causes": [
            "Syntax error in application configuration file (e.g. nginx.conf syntax error).",
            "Port conflict: Another service is already bound to the required TCP/UDP port (`EADDRINUSE`).",
            "Missing environment variables, config files, or secrets specified in unit file `EnvironmentFile=`.",
            "Incorrect file permissions preventing the service user from accessing its working directory.",
            "Invalid executable path in unit file `ExecStart=`."
        ],
        "diagnostic_commands": [
            {"cmd": "sudo systemctl status <service-name>", "desc": "Check current unit status, exit code, and recent log snippet.", "safety": "read_only"},
            {"cmd": "sudo journalctl -u <service-name> -xe --no-pager | tail -n 30", "desc": "Read detailed systemd journal logs to find the exact stack trace or configuration error.", "safety": "read_only"},
            {"cmd": "sudo ss -tulpn | grep :<port>", "desc": "Check if another process is already occupying the service's target port.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Active: active (running) with PID, uptime, and clean logs.",
            "unhealthy": "Active: failed (Result: exit-code) with 'code=exited, status=1/FAILURE'."
        },
        "resolution_steps": [
            "Check Syntax: Test config file syntax directly (e.g. `sudo nginx -t` or `sudo apachectl configtest`).",
            "Resolve Port Conflicts: If port is occupied by another process, stop the rogue process or reconfigure port numbers.",
            "Reload Unit Files: If unit file was edited, reload systemd daemon: `sudo systemctl daemon-reload`.",
            "Restart Service: `sudo systemctl restart <service-name>`."
        ],
        "verification_steps": [
            "Run `sudo systemctl is-active <service-name>` — should return `active`.",
            "Verify process listening on intended port via `sudo ss -tulpn`."
        ],
        "prevention": [
            "Always test config syntax using application validation flags (`nginx -t`, `sshd -t`, `haproxy -c`) before restarting.",
            "Configure systemd automatic restart policies: `Restart=on-failure`, `RestartSec=5s` in the unit `[Service]` section."
        ],
        "recommended_diagram": "linux_boot_process"
    },

    "linux_process_unresponsive": {
        "id": "linux_process_unresponsive",
        "domain": "linux",
        "title": "Linux Unresponsive Process, Zombie (Z), & Uninterruptible Sleep (D)",
        "trigger_keywords": [
            "process unresponsive linux", "zombie process linux", "kill unresponsive process",
            "uninterruptible sleep d", "defunct process", "cannot kill process linux"
        ],
        "summary": "A Linux process is frozen, hung, unkillable with kill -9, or stuck as a defunct zombie process.",
        "causes": [
            "Uninterruptible Sleep (`D` state in top/ps): Process is blocked waiting for slow or hung hardware I/O (e.g., dead NFS mount or failing hard drive). The kernel will NOT deliver any signals (even SIGKILL) to a process in D state.",
            "Zombie Process (`Z` / `<defunct>`): Process has terminated, but its parent process has failed to call `wait()` to collect its exit status. It occupies a PID table entry but zero memory/CPU.",
            "Resource Deadlock: Threads waiting on mutexes or file locks."
        ],
        "diagnostic_commands": [
            {"cmd": "ps aux | grep -E 'Z|D'", "desc": "Locate all processes in Zombie (Z) or Disk Sleep (D) states.", "safety": "read_only"},
            {"cmd": "ps -eo pid,ppid,stat,cmd | grep defunct", "desc": "Identify defunct zombie processes and their parent PIDs (PPID).", "safety": "read_only"},
            {"cmd": "cat /proc/<PID>/stack", "desc": "Inspect kernel call stack of a D-state process to see which syscall/I/O is blocking it.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Processes are in `S` (Interruptible Sleep) or `R` (Running) states; zero defunct zombies.",
            "unhealthy": "STAT column displays `D` (Disk sleep) or `Z` (Zombie/defunct)."
        },
        "resolution_steps": [
            "For Standard Hung Processes: First try graceful termination: `kill -15 <PID>`. Wait 5s. If unresponsive, force kill: `kill -9 <PID>`.",
            "For Zombie (`Z`) Processes: You cannot kill a zombie (it is already dead). Kill the PARENT process (`kill -15 <PPID>`). The zombie will be adopted by PID 1 (systemd) and immediately reaped.",
            "For Uninterruptible Sleep (`D`) Processes: Resolve the underlying hung NFS share or hardware I/O. If NFS is dead, force unmount: `umount -f -l <mountpoint>`. If disk is hung, server reboot may be required."
        ],
        "verification_steps": [
            "Run `ps aux | grep <PID>` and verify the process is no longer listed in the PID table.",
            "Confirm system load average begins decreasing."
        ],
        "prevention": [
            "Always mount network shares (NFS) with `soft,timeo=50` options to prevent infinite kernel unkillable hangs.",
            "Ensure parent application code handles `SIGCHLD` signals and calls `waitpid()` properly."
        ],
        "recommended_diagram": "linux_process_management"
    },

    "linux_network_failure": {
        "id": "linux_network_failure",
        "domain": "linux",
        "title": "Linux Local Network Interface & Connectivity Failure",
        "trigger_keywords": [
            "network failure linux", "linux cannot ping", "network interface down linux",
            "no internet linux", "network unreachable linux", "default gateway unreachable linux"
        ],
        "summary": "Linux machine has no network connectivity, cannot ping default gateway, or reports 'Network is unreachable'.",
        "causes": [
            "Network interface card (NIC) is in `DOWN` state.",
            "No IP address assigned (DHCP lease failed or static configuration error).",
            "Missing default gateway in kernel routing table.",
            "Physical link down or virtual bridge disconnected."
        ],
        "diagnostic_commands": [
            {"cmd": "ip a", "desc": "Check state of all network interfaces and verify assigned IP addresses.", "safety": "read_only"},
            {"cmd": "ip r", "desc": "Inspect kernel IP routing table for valid `default via <gateway>` route.", "safety": "read_only"},
            {"cmd": "ping -c 4 <gateway-ip>", "desc": "Test Layer 3 connectivity to local default gateway.", "safety": "read_only"},
            {"cmd": "ip link show <interface>", "desc": "Check whether interface has carrier flag (LOWER_UP).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Interface state is `UP`, valid IP assigned, `default via <ip>` present in routing table, gateway responds to ping.",
            "unhealthy": "Interface state is `DOWN`, no IP assigned (inet line missing), or `ip r` returns empty table."
        },
        "resolution_steps": [
            "Bring Interface UP: Run `sudo ip link set <interface> up`.",
            "Request DHCP Lease: Run `sudo dhclient <interface>` or restart NetworkManager: `sudo systemctl restart NetworkManager`.",
            "Add Default Gateway: If missing, add gateway route: `sudo ip route add default via <gateway-ip> dev <interface>`.",
            "Restart Networking: `sudo systemctl restart systemd-networkd`."
        ],
        "verification_steps": [
            "Ping gateway: `ping -c 3 <gateway-ip>`.",
            "Ping external DNS: `ping -c 3 8.8.8.8` to confirm end-to-end routing."
        ],
        "prevention": [
            "Use declarative configuration tools (`/etc/netplan/` on Ubuntu, `nmtui` on RHEL) instead of temporary CLI routes.",
            "Test network configuration changes with safe rollback timers."
        ],
        "recommended_diagram": "net_tcp_ip_model"
    },

    # -------------------------------------------------------------------------
    # DOMAIN 3: COMPUTER NETWORKING (7 Scenarios)
    # -------------------------------------------------------------------------
    "net_dns_resolution": {
        "id": "net_dns_resolution",
        "domain": "networking",
        "title": "DNS Resolution Failure (NXDOMAIN, SERVFAIL, Timeout)",
        "trigger_keywords": [
            "dns resolution failure", "cannot resolve domain", "dns failure", "nxdomain",
            "servfail", "dns lookup failed", "nslookup failed", "dig failed"
        ],
        "summary": "Client machines or applications cannot resolve hostnames to IP addresses, reporting 'Could not resolve host' or 'Name or service not known'.",
        "causes": [
            "`/etc/resolv.conf` has unreachable or non-functional nameserver entries.",
            "Local DNS resolver service (`systemd-resolved` or `dnsmasq`) crashed or hung.",
            "DNS record does not exist on authoritative server (`NXDOMAIN`).",
            "DNSSEC validation failure on authoritative server returning `SERVFAIL`.",
            "Outbound UDP/TCP port 53 blocked by upstream firewall."
        ],
        "diagnostic_commands": [
            {"cmd": "dig +trace <domain>", "desc": "Perform iterative trace from root servers to authoritative server to pinpoint lookup failure.", "safety": "read_only"},
            {"cmd": "nslookup <domain> 8.8.8.8", "desc": "Bypass local resolver and query Google Public DNS directly.", "safety": "read_only"},
            {"cmd": "cat /etc/resolv.conf", "desc": "Check configured DNS nameserver IP addresses.", "safety": "read_only"},
            {"cmd": "systemd-resolve --status || resolvectl status", "desc": "Inspect systemd-resolved DNS cache and per-link servers.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Query returns `status: NOERROR` with valid `ANSWER SECTION` containing `A` record IP address.",
            "unhealthy": "Query returns `status: NXDOMAIN` (domain doesn't exist), `SERVFAIL` (DNSSEC/nameserver fail), or 'connection timed out; no servers could be reached'."
        },
        "resolution_steps": [
            "Update Nameservers: Edit `/etc/resolv.conf` to add public fallback resolvers: `nameserver 8.8.8.8` and `nameserver 1.1.1.1`.",
            "Restart Local Resolver: `sudo systemctl restart systemd-resolved`.",
            "Flush Local DNS Cache: `sudo resolvectl flush-caches`.",
            "Verify Authoritative Record: In domain registrar / Route 53, confirm `A` record points to correct IP and TTL has propagated."
        ],
        "verification_steps": [
            "Run `curl -I https://<domain>` and verify successful connection.",
            "Run `dig <domain> +short` to confirm instant IP resolution."
        ],
        "prevention": [
            "Always configure at least two geographically diverse DNS resolvers (primary and secondary).",
            "Set appropriate TTLs (e.g. 300s during migrations, 86400s for stable static records)."
        ],
        "recommended_diagram": "net_dns_resolution"
    },

    "net_connection_timeout": {
        "id": "net_connection_timeout",
        "domain": "networking",
        "title": "Network Connection Timeout & Silent Packet Drops",
        "trigger_keywords": [
            "connection timeout networking", "connection timed out network", "syn dropped timeout",
            "network timeout", "packets dropped timeout"
        ],
        "summary": "Network connections hang until timeout expires without receiving any response or error packet.",
        "causes": [
            "Firewall silently dropping TCP SYN packets without sending TCP RST.",
            "Routing blackhole: Routing table directs packets to non-existent gateway.",
            "Path MTU Discovery failure: Packets exceeding MTU are dropped by routers with 'Don't Fragment' bit set.",
            "Asymmetric routing where return packets are blocked by stateful firewalls."
        ],
        "diagnostic_commands": [
            {"cmd": "traceroute -n -T -p <port> <dest-ip>", "desc": "Trace path using TCP SYN packets to locate the exact hop where traffic is dropped.", "safety": "read_only"},
            {"cmd": "ping -c 4 -M do -s 1472 <dest-ip>", "desc": "Test MTU sizing with Don't Fragment flag (1472 payload + 28 bytes header = 1500 MTU).", "safety": "read_only"},
            {"cmd": "ip route get <dest-ip>", "desc": "Check which interface and gateway the Linux kernel routing table selects.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Traceroute reaches destination IP within low hop count (< 15 hops); ping returns 0% packet loss.",
            "unhealthy": "Traceroute shows `* * *` repeatedly starting at a specific router hop; ping reports '100% packet loss'."
        },
        "resolution_steps": [
            "Identify Dropping Hop: Review `traceroute -n -T` to locate the IP of the last responding router.",
            "Check Firewalls at Intermediate Hop: Ensure security rules permit outbound traffic and return stateful connections.",
            "Clamp MSS for VPN/Tunnels: If traversing GRE/IPsec tunnel, clamp MSS in firewall: `iptables -t mangle -A POSTROUTING -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu`."
        ],
        "verification_steps": [
            "Run netcat with timeout: `nc -zv -w 5 <dest-ip> <port>` and confirm handshake success.",
            "Verify ping returns 0% packet loss."
        ],
        "prevention": [
            "Configure firewalls to send ICMP unreachable / TCP reset rather than silent drops during development.",
            "Ensure consistent MTU configuration (1500 bytes for standard Ethernet, 9001 bytes for Jumbo frames)."
        ],
        "recommended_diagram": "net_tcp_handshake"
    },

    "net_packet_loss": {
        "id": "net_packet_loss",
        "domain": "networking",
        "title": "Network Packet Loss & Latency Degradation",
        "trigger_keywords": [
            "packet loss", "high packet loss", "network latency spike", "ping packet loss",
            "jitter networking", "mtr packet loss"
        ],
        "summary": "Network transmission experiences dropped packets, high jitter, and retransmissions, degrading application throughput.",
        "causes": [
            "Network congestion saturating bandwidth capacity on upstream links.",
            "Duplex mismatch between switch port and network interface card (Half-Duplex vs Full-Duplex).",
            "Damaged Ethernet cabling, dirty fiber optic transceivers, or wireless interference.",
            "Faulty intermediate ISP transit router dropping packets under load."
        ],
        "diagnostic_commands": [
            {"cmd": "mtr --report --report-cycles 20 <dest-ip>", "desc": "Run combined traceroute and ping over 20 cycles to pinpoint packet loss per hop.", "safety": "read_only"},
            {"cmd": "ping -c 50 -i 0.2 <dest-ip>", "desc": "Send rapid ping burst to measure packet loss percentage and jitter.", "safety": "read_only"},
            {"cmd": "netstat -s | grep -i retrans", "desc": "Check TCP stack statistics for total retransmitted segments.", "safety": "read_only"},
            {"cmd": "sudo ethtool <interface>", "desc": "Inspect link speed, duplex mode, and auto-negotiation status.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "MTR reports 0.0% loss across all hops; ping reports 0% loss with standard deviation < 5ms.",
            "unhealthy": "MTR shows significant loss (e.g. 20% - 50%) originating at a specific hop and propagating to destination."
        },
        "resolution_steps": [
            "Locate Problem Node: If packet loss occurs only at destination, destination is overloaded. If loss begins at hop 3 and persists through all downstream hops, hop 3 router has issues.",
            "Fix Duplex Mismatch: Ensure auto-negotiation is enabled: `sudo ethtool -s <interface> autoneg on`.",
            "Reroute Traffic: If intermediate ISP hop is dropping packets, switch BGP route or connect through secondary WAN link / VPN."
        ],
        "verification_steps": [
            "Re-run `mtr --report --report-cycles 10 <dest-ip>` and confirm loss drops to 0.0%.",
            "Verify steady low round-trip times (RTT)."
        ],
        "prevention": [
            "Implement Quality of Service (QoS) to prioritize critical VoIP and database traffic during periods of congestion.",
            "Use redundant diverse WAN uplinks with automated SD-WAN failover."
        ],
        "recommended_diagram": "net_osi_model"
    },

    "net_ip_conflict": {
        "id": "net_ip_conflict",
        "domain": "networking",
        "title": "IP Address Conflict & Duplicate IP Addressing",
        "trigger_keywords": [
            "ip conflict", "ip address conflict", "duplicate ip address", "arp conflict",
            "two devices same ip", "ip collision networking"
        ],
        "summary": "Two devices on the same local network share an identical IP address, causing intermittent connectivity drops as switches flap MAC addresses in their ARP tables.",
        "causes": [
            "Static IP manually assigned to a host within the dynamic DHCP scope pool.",
            "Rogue DHCP server leasing addresses already allocated to static servers.",
            "Cloned virtual machine booted with identical static network configuration."
        ],
        "diagnostic_commands": [
            {"cmd": "sudo arping -D -I <interface> -c 2 <ip-address>", "desc": "Send Duplicate Address Detection (DAD) ARP requests; exits with code 1 if duplicate exists.", "safety": "read_only"},
            {"cmd": "ip neigh show", "desc": "Inspect local ARP / neighbor cache for conflicting MAC addresses.", "safety": "read_only"},
            {"cmd": "sudo arp-scan --interface=<interface> --localnet", "desc": "Scan local subnet to list all active IP-to-MAC address mappings.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Every IP address maps to exactly one unique hardware MAC address; arping reports 0 replies.",
            "unhealthy": "arping reports 'Received 1 response(s)'; arp-scan shows two distinct MAC addresses sharing identical IP."
        },
        "resolution_steps": [
            "Isolate Duplicate MAC: Locate the conflicting MAC address from `arp-scan` output.",
            "Change Conflicting Host IP: Reconfigure the conflicting machine with an unused static IP outside the DHCP pool.",
            "Configure DHCP Reservations: Add static MAC-to-IP DHCP reservations on the router to prevent dynamic lease collisions."
        ],
        "verification_steps": [
            "Run `sudo arping -I <interface> -c 2 <ip>` and verify only ONE reply is received from intended MAC.",
            "Verify intermittent packet drops cease."
        ],
        "prevention": [
            "Never assign static IPs from inside the active DHCP dynamic lease pool.",
            "Enable DHCP Snooping and Dynamic ARP Inspection (DAI) on managed switches."
        ],
        "recommended_diagram": "net_public_vs_private"
    },

    "net_port_connectivity": {
        "id": "net_port_connectivity",
        "domain": "networking",
        "title": "Port Connectivity & Firewall Reachability Failure",
        "trigger_keywords": [
            "port connectivity failure", "cannot reach port", "port closed", "port filtered",
            "port check failed", "nc zv failed", "check open port"
        ],
        "summary": "Client cannot establish a TCP/UDP socket connection to a specific remote service port (e.g. 443, 8080, 3306).",
        "causes": [
            "Service daemon is not running on destination machine.",
            "Service daemon is bound to `127.0.0.1` (localhost only) instead of `0.0.0.0` (all interfaces).",
            "Host-level firewall (`ufw`, `iptables`, Windows Defender) blocking the port.",
            "Network perimeter firewall or Cloud Security Group dropping traffic."
        ],
        "diagnostic_commands": [
            {"cmd": "nc -zv -w 5 <dest-ip> <port>", "desc": "Quickly probe TCP port reachability from client machine.", "safety": "read_only"},
            {"cmd": "sudo ss -tulpn | grep :<port>", "desc": "(On Server) Check if service is actively listening and verify bound IP address.", "safety": "read_only"},
            {"cmd": "nmap -p <port> <dest-ip>", "desc": "Scan remote port status (open, closed, or filtered).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Port status is `open`; netcat reports 'Connection to <ip> <port> succeeded!'.",
            "unhealthy": "Port status is `closed` (packets rejected with RST by OS) or `filtered` (packets dropped by firewall without response)."
        },
        "resolution_steps": [
            "If Port is CLOSED: Service is not listening on that port. Start service: `sudo systemctl start <service>`.",
            "If Service Bound to Localhost: Change config binding from `127.0.0.1` to `0.0.0.0` (e.g. In `nginx.conf` or `redis.conf`) and restart service.",
            "If Port is FILTERED: A firewall is dropping packets. Open firewall port: `sudo ufw allow <port>/tcp` or update cloud Security Group."
        ],
        "verification_steps": [
            "Run `nc -zv <dest-ip> <port>` and confirm success.",
            "Test application protocol handshake (e.g. `curl -I https://<dest-ip>:<port>`)."
        ],
        "prevention": [
            "Maintain an authoritative network architecture diagram documenting required listening ports and firewall rules.",
            "Automate firewall audits using vulnerability scanners."
        ],
        "recommended_diagram": "net_tcp_handshake"
    },

    "net_routing_problems": {
        "id": "net_routing_problems",
        "domain": "networking",
        "title": "IP Routing Loops & Missing Gateway Routes",
        "trigger_keywords": [
            "routing problems", "ip route error", "routing loop", "ttl expired in transit",
            "no route to host", "network unreachable routing"
        ],
        "summary": "Packets cannot find a path to destination network, failing with 'No route to host' or 'Time to live exceeded in transit'.",
        "causes": [
            "Missing default gateway in operating system routing table.",
            "Routing Loop: Two routers route packets back and forth until TTL decrements to 0 (`TTL expired in transit`).",
            "Asymmetric routing: Forward path takes Router A, return path takes Router B which drops traffic as non-stateful.",
            "Incorrect subnet mask causing host to believe a remote IP is on local LAN."
        ],
        "diagnostic_commands": [
            {"cmd": "ip route show", "desc": "Display complete kernel IP routing table.", "safety": "read_only"},
            {"cmd": "traceroute -n <dest-ip>", "desc": "Trace path to detect bouncing hops indicative of a routing loop.", "safety": "read_only"},
            {"cmd": "ip route get <dest-ip>", "desc": "Query kernel routing cache for the exact next-hop gateway selected for target IP.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Traceroute proceeds linearly to destination; `ip route get` selects valid gateway and interface.",
            "unhealthy": "Traceroute loops between two IP hops; ping returns 'Time to live exceeded' or 'Network is unreachable'."
        },
        "resolution_steps": [
            "Add Missing Default Route: `sudo ip route add default via <gateway-ip> dev <interface>`.",
            "Fix Static Route: If communicating with a private subnet: `sudo ip route add 10.200.0.0/16 via 192.168.1.1 dev eth0`.",
            "Break Routing Loop: Inspect routing protocols (OSPF / BGP) or static router routes to eliminate circular routing paths."
        ],
        "verification_steps": [
            "Run `ip route get <dest-ip>` and verify valid gateway.",
            "Run `ping -c 4 <dest-ip>` and verify 0% packet loss."
        ],
        "prevention": [
            "Use dynamic routing protocols (BGP/OSPF) with loop prevention mechanisms (Split Horizon, Route Poisoning) instead of complex static routes."
        ],
        "recommended_diagram": "net_subnetting_architecture"
    },

    "net_firewall_blocking": {
        "id": "net_firewall_blocking",
        "domain": "networking",
        "title": "Linux Firewall (iptables / UFW / nftables) Blocking Traffic",
        "trigger_keywords": [
            "firewall blocking traffic", "iptables blocking", "ufw blocking",
            "firewall drop packets", "check iptables rules", "nftables blocking"
        ],
        "summary": "Legitimate network traffic is dropped by local Linux firewall filters (`iptables`, `ufw`, or `nftables`).",
        "causes": [
            "Default policy for `INPUT` chain is set to `DROP`, and no rule permits incoming port.",
            "Order of rules: Drop rule placed before Allow rule in iptables chain.",
            "Missing stateful connection rule allowing established return traffic (`--state RELATED,ESTABLISHED`).",
            "Docker modifying iptables rules unexpectedly bypassing local UFW rules."
        ],
        "diagnostic_commands": [
            {"cmd": "sudo ufw status verbose", "desc": "Check UFW status, default policies, and active allowed ports.", "safety": "read_only"},
            {"cmd": "sudo iptables -L -n -v --line-numbers", "desc": "List all iptables filter rules with packet drop counters.", "safety": "read_only"},
            {"cmd": "sudo nft list ruleset", "desc": "Inspect modern nftables ruleset on newer Linux kernels.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Incoming traffic matches ACCEPT rule and packet counter increments; connection completes.",
            "unhealthy": "Packet counters increment on DROP / REJECT rules; client connections time out."
        },
        "resolution_steps": [
            "Allow Traffic with UFW: `sudo ufw allow <port>/tcp comment 'Web traffic'`.",
            "Allow Traffic with iptables: `sudo iptables -I INPUT 1 -p tcp --dport <port> -j ACCEPT`.",
            "Ensure Stateful Connections Allowed: `sudo iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT`.",
            "Save Rules: Save iptables rules so they survive reboot: `sudo iptables-save | sudo tee /etc/iptables/rules.v4`."
        ],
        "verification_steps": [
            "Run `sudo iptables -L INPUT -v -n` while generating traffic; observe packet counter increasing on the ACCEPT rule.",
            "Test client connection via `curl` or `nc -zv`."
        ],
        "prevention": [
            "Use UFW (`sudo ufw`) for simplified rule management rather than editing raw iptables chains.",
            "Never run `iptables -F` while connected over remote SSH without default policy set to ACCEPT."
        ],
        "recommended_diagram": "net_osi_model"
    },

    # -------------------------------------------------------------------------
    # DOMAIN 4: DEVOPS AUTOMATION (7 Scenarios)
    # -------------------------------------------------------------------------
    "devops_docker_not_starting": {
        "id": "devops_docker_not_starting",
        "domain": "devops",
        "title": "Docker Container Crash on Startup (Exited / Restarting)",
        "trigger_keywords": [
            "docker container not starting", "docker container crash", "container exited",
            "docker crash on start", "docker container keeps stopping", "docker exit code 1"
        ],
        "summary": "Docker container exits immediately after running `docker run` or enters a continuous restart loop (`Restarting (1)`).",
        "causes": [
            "Main process (PID 1 defined in `ENTRYPOINT` or `CMD`) exited or terminated.",
            "Missing environment variables or missing configuration file inside container.",
            "Port binding conflict: Container port is already allocated by another process on the host (`Bind for 0.0.0.0:80 failed: port is already allocated`).",
            "Out Of Memory (OOM): Container memory limit exceeded; Linux kernel killed container process (Exit Code 137).",
            "Syntax or permission error in entrypoint shell script."
        ],
        "diagnostic_commands": [
            {"cmd": "docker ps -a", "desc": "Inspect container status and exit code (e.g. Exited (1), Exited (137)).", "safety": "read_only"},
            {"cmd": "docker logs --tail 50 <container-name>", "desc": "Read stdout/stderr logs emitted right before the container died.", "safety": "read_only"},
            {"cmd": "docker inspect <container-name> --format '{{.State.ExitCode}} {{.State.OOMKilled}} {{.State.Error}}'", "desc": "Check if OOMKilled is true and examine exact error string.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Status is `Up <duration>`, container main process running with PID > 0.",
            "unhealthy": "Status is `Exited (1)` or `Exited (137)`; logs show fatal exceptions or configuration missing."
        },
        "resolution_steps": [
            "Decode Exit Codes: Exit code 0 = Success/Task finished; Exit code 1 = App error; Exit code 137 = OOM killed (128 + 9 SIGKILL); Exit code 139 = Segmentation fault.",
            "Debug Interactively: Override entrypoint to keep container alive for debugging: `docker run --rm -it --entrypoint sh <image-name>`.",
            "Fix Port Conflict: If port is occupied, map container to alternative host port: `-p 8080:80`.",
            "Increase Memory Limit: If exit code 137, allocate more memory: `--memory 2g`."
        ],
        "verification_steps": [
            "Run `docker ps` and confirm status stays `Up` for more than 30 seconds.",
            "Verify health check status is `healthy`."
        ],
        "prevention": [
            "Ensure container entrypoints execute foreground processes (e.g. `nginx -g 'daemon off;'` instead of backgrounding daemons).",
            "Define explicit Docker health checks in Dockerfile (`HEALTHCHECK CMD curl -f http://localhost/ || exit 1`)."
        ],
        "recommended_diagram": "devops_container_lifecycle"
    },

    "devops_docker_build_failure": {
        "id": "devops_docker_build_failure",
        "domain": "devops",
        "title": "Docker Image Build Failure (docker build error)",
        "trigger_keywords": [
            "docker image build failure", "docker build failed", "dockerfile build error",
            "failed to build docker image", "docker build non-zero code"
        ],
        "summary": "Building a Docker image fails at a specific instruction step with 'The command ... returned a non-zero code: 1'.",
        "causes": [
            "Package manager command (`apt-get`, `npm install`, `pip install`) failed due to network error or missing dependency.",
            "`COPY` or `ADD` instruction specifies a file path that does not exist in the build context.",
            "Docker build context is massive (gigabytes) because `.dockerignore` is missing (copying `node_modules` or `.git`).",
            "Base image tag no longer exists or repository rate limit reached."
        ],
        "diagnostic_commands": [
            {"cmd": "docker build --no-cache --progress=plain -t test-img .", "desc": "Build without cache with plain text output to see the exact failing shell command and stderr.", "safety": "read_only"},
            {"cmd": "cat .dockerignore", "desc": "Check if .dockerignore excludes heavy local folders (node_modules, .git, venv).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Build completes all stages and outputs `Successfully tagged test-img:latest`.",
            "unhealthy": "Build fails with `ERROR: failed to solve: process ... did not complete successfully: exit code: 1`."
        },
        "resolution_steps": [
            "Inspect Failing Step: Identify which `RUN` or `COPY` line triggered the error.",
            "Fix Package Update: In Debian/Ubuntu images, always chain update and install: `RUN apt-get update && apt-get install -y --no-install-recommends <pkg> && rm -rf /var/lib/apt/lists/*`.",
            "Add .dockerignore: Create `.dockerignore` containing: `node_modules`, `.git`, `*.log`, `dist`.",
            "Multi-Stage Build: Use multi-stage builds to compile in a heavy builder stage and copy only binaries into a lightweight distroless/alpine runtime."
        ],
        "verification_steps": [
            "Run `docker build -t app:v1 .` and verify clean completion.",
            "Run `docker images app:v1` and verify image size is optimized."
        ],
        "prevention": [
            "Pin explicit base image version tags (`python:3.11-slim` rather than `python:latest`).",
            "Order Dockerfile instructions from least-frequently-changing (`COPY package.json`) to most-frequently-changing (`COPY . .`) for optimal layer caching."
        ],
        "recommended_diagram": "devops_docker_architecture"
    },

    "devops_jenkins_failure": {
        "id": "devops_jenkins_failure",
        "domain": "devops",
        "title": "Jenkins Pipeline Execution & Agent Build Failures",
        "trigger_keywords": [
            "jenkins pipeline failure", "jenkins build failed", "jenkins agent offline",
            "jenkins build error", "jenkins console output error", "jenkinsfile syntax error"
        ],
        "summary": "Jenkins automation job or declarative pipeline fails with status FAILURE (red ball).",
        "causes": [
            "Failing shell command in a `sh` stage step (non-zero exit code).",
            "Syntax error in Declarative `Jenkinsfile` (e.g., missing stage block, invalid directive).",
            "Jenkins build agent is offline, disconnected, or lacks the requested label.",
            "Build executor disk space full (`$JENKINS_HOME` or workspace exhausted).",
            "Credentials binding failure: Secret text or credentials ID not found in Jenkins store."
        ],
        "diagnostic_commands": [
            {"cmd": "Read Jenkins Console Output: Open Job -> Build # -> Console Output.", "desc": "Inspect raw output to find the first stack trace or error indicator.", "safety": "read_only"},
            {"cmd": "df -h /var/lib/jenkins", "desc": "(On Jenkins Server) Verify workspace storage disk has sufficient free space.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Console output concludes with `Finished: SUCCESS`.",
            "unhealthy": "Console output concludes with `ERROR: script returned exit code 1` and `Finished: FAILURE`."
        },
        "resolution_steps": [
            "Inspect Console Output: Search for `FAILURE` or `ERROR` in the console log to find the specific failing line.",
            "Validate Jenkinsfile Syntax: Use the Jenkins Pipeline Linter CLI or VS Code Jenkins extension to test declarative syntax.",
            "Verify Agent Label: Confirm the `agent { label 'my-agent' }` matches an active node in Manage Jenkins -> Nodes.",
            "Clean Workspace: Add `cleanWs()` in post block to prevent disk bloat: `post { always { cleanWs() } }`."
        ],
        "verification_steps": [
            "Re-trigger build in Jenkins UI and confirm green status ball.",
            "Verify build artifacts are archived successfully."
        ],
        "prevention": [
            "Store pipeline definitions exclusively in version-controlled `Jenkinsfile` repositories.",
            "Use ephemeral Docker or Kubernetes pod agents to eliminate dirty workspace state between builds."
        ],
        "recommended_diagram": "devops_jenkins_architecture"
    },

    "devops_k8s_crashloop": {
        "id": "devops_k8s_crashloop",
        "domain": "devops",
        "title": "Kubernetes Pod CrashLoopBackOff & Error States",
        "trigger_keywords": [
            "crashloopbackoff", "kubernetes pod crashing", "k8s crashloopbackoff",
            "pod keeps restarting k8s", "crashloopbackoff fix", "kubectl describe pod crash"
        ],
        "summary": "A Kubernetes pod repeatedly crashes, exits, and restarts with status `CrashLoopBackOff`, with backoff delay increasing exponentially.",
        "causes": [
            "Application process inside the container crashes on startup (uncaught exception, missing dependency).",
            "Failed Liveness Probe: Kubernetes kills the container because the configured health check endpoint timed out or failed.",
            "Missing ConfigMap or Secret: The pod references a non-existent environment variable or mounted volume.",
            "Insufficient Memory (OOMKilled): Container memory consumption exceeded the pod's `resources.limits.memory`."
        ],
        "diagnostic_commands": [
            {"cmd": "kubectl get pods", "desc": "Check pod status, restart count, and ready state.", "safety": "read_only"},
            {"cmd": "kubectl describe pod <pod-name>", "desc": "Inspect pod Events section, Last State, Exit Code, and Reason (e.g. OOMKilled).", "safety": "read_only"},
            {"cmd": "kubectl logs <pod-name> --previous", "desc": "Read logs from the crashed container instance before it restarted.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Pod status is `Running`, Ready is `1/1`, Restarts is 0.",
            "unhealthy": "Pod status is `CrashLoopBackOff` or `Error`, Restarts is > 5, Last State shows `Exit Code: 1` or `OOMKilled: true`."
        },
        "resolution_steps": [
            "Read Previous Logs: Run `kubectl logs <pod-name> -c <container> --previous`. This reveals the exact uncaught error or fatal panic.",
            "If OOMKilled: Increase container memory limit in deployment YAML: `resources.limits.memory: \"1Gi\"`.",
            "If Liveness Probe Failing: Temporarily increase `initialDelaySeconds` (e.g. from 5s to 30s) to give the application adequate time to warm up.",
            "Check Missing ConfigMaps: Run `kubectl get configmap,secret` to ensure referenced configs exist in the target namespace."
        ],
        "verification_steps": [
            "Watch pod restart behavior: `kubectl get pods -w` and verify state remains `Running` without further restarts.",
            "Confirm endpoints are registered: `kubectl get endpoints <service-name>`."
        ],
        "prevention": [
            "Always set both `resources.requests` and `resources.limits` based on realistic load testing.",
            "Configure a Startup Probe (`startupProbe`) separate from Liveness Probe for slow-starting applications."
        ],
        "recommended_diagram": "devops_kubernetes_architecture"
    },

    "devops_k8s_deployment_failure": {
        "id": "devops_k8s_deployment_failure",
        "domain": "devops",
        "title": "Kubernetes Deployment Failure (ImagePullBackOff / ErrImagePull)",
        "trigger_keywords": [
            "deployment failure k8s", "imagepullbackoff", "errimagepull", "k8s deployment stuck",
            "rollout stuck k8s", "kubernetes deployment not updating"
        ],
        "summary": "A Kubernetes Deployment rollout is stuck, new pods fail to launch, or pods remain in `ImagePullBackOff` state.",
        "causes": [
            "ImagePullBackOff / ErrImagePull: Image tag does not exist in registry, or image repository name is misspelled.",
            "Registry Authentication Failure: K8s cluster lacks `imagePullSecrets` to pull from private Docker Hub or AWS ECR.",
            "Insufficient Cluster Resources: Worker nodes lack sufficient CPU or RAM to satisfy the pod's `resources.requests` (Pod status `Pending`).",
            "Readiness Probe failing preventing deployment rollout from progressing to 100%."
        ],
        "diagnostic_commands": [
            {"cmd": "kubectl rollout status deployment/<deployment-name>", "desc": "Check progress of the active rollout.", "safety": "read_only"},
            {"cmd": "kubectl describe pod <pod-name>", "desc": "Inspect Events for 'Failed to pull image' or 'Insufficient cpu' messages.", "safety": "read_only"},
            {"cmd": "kubectl get events --sort-by='.metadata.creationTimestamp'", "desc": "View chronological cluster warning events.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "Deployment successfully rolled out: `deployment \"<name>\" successfully rolled out`.",
            "unhealthy": "Pods stuck in `ImagePullBackOff` or `Pending`; rollout status hangs."
        },
        "resolution_steps": [
            "Fix Image Tag: Verify image exists in registry and correct the tag in deployment YAML: `kubectl set image deployment/<name> <container>=<image>:<correct-tag>`.",
            "Configure imagePullSecret: Create docker-registry secret: `kubectl create secret docker-registry regcred --docker-server=<server> --docker-username=<user> --docker-password=<pass>` and reference under `imagePullSecrets`.",
            "Rollback Immediate Outage: Instantly revert to previous working revision: `kubectl rollout undo deployment/<deployment-name>`."
        ],
        "verification_steps": [
            "Run `kubectl rollout status deployment/<name>` until it reports successful rollout.",
            "Verify all desired replicas are updated and ready: `kubectl get deployment <name>`."
        ],
        "prevention": [
            "Never use mutable tags like `:latest` in Kubernetes production manifests; always deploy with immutable Git commit SHA tags (`:sha-9d8f3b`).",
            "Implement automated pre-deployment image existence validation in CI/CD pipeline."
        ],
        "recommended_diagram": "devops_kubernetes_architecture"
    },

    "devops_git_merge_conflict": {
        "id": "devops_git_merge_conflict",
        "domain": "devops",
        "title": "Git Merge Conflict Resolution & Markers",
        "trigger_keywords": [
            "git merge conflict", "resolve merge conflict", "conflict content merge error",
            "merge conflict git", "how to fix git merge conflict", "git markers"
        ],
        "summary": "Git merge, rebase, or pull fails with 'CONFLICT (content): Merge conflict in <file>. Automatic merge failed; fix conflicts and then commit the result.'",
        "causes": [
            "Two developers modified the same lines in the same file across divergent branches.",
            "One developer deleted a file while another developer modified it.",
            "Branch diverged significantly from `main` without regular rebasing."
        ],
        "diagnostic_commands": [
            {"cmd": "git status", "desc": "Identify exactly which files have unresolved conflicts ('both modified').", "safety": "read_only"},
            {"cmd": "git diff", "desc": "Display raw merge conflict markers (<<<<<<<, =======, >>>>>>>).", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "`git status` shows 'All conflicts fixed but you are still merging' and working tree clean.",
            "unhealthy": "`git status` displays 'Unmerged paths: both modified: <file>'."
        },
        "resolution_steps": [
            "Open Conflicted File: Look for conflict markers:\n  `<<<<<<< HEAD` (your current branch code)\n  `=======` (separator)\n  `>>>>>>> branch` (incoming branch code).",
            "Edit and Resolve: Choose the correct code, combine changes as appropriate, and delete all `<<<<<<<`, `=======`, and `>>>>>>>` marker lines.",
            "Stage Resolved File: Mark conflict as resolved: `git add <file>`.",
            "Complete Merge: Finalize the merge commit: `git commit -m 'Merge branch X and resolve conflicts'` (or `git rebase --continue`).",
            "Abort If Needed: To cancel merge and return to original clean state: `git merge --abort`."
        ],
        "verification_steps": [
            "Run `git status` and verify 'working tree clean'.",
            "Run automated unit test suite to ensure code compiles and functions correctly."
        ],
        "prevention": [
            "Keep feature branches small and short-lived (< 2 days).",
            "Rebase feature branches against `main` frequently: `git pull --rebase origin main`."
        ],
        "recommended_diagram": "devops_cicd_pipeline"
    },

    "devops_cicd_errors": {
        "id": "devops_cicd_errors",
        "domain": "devops",
        "title": "CI/CD Pipeline Failure (Tests, Quality Gates, Auth)",
        "trigger_keywords": [
            "ci/cd pipeline error", "cicd failure", "pipeline failed", "quality gate blocked",
            "github actions failed", "ci test failure"
        ],
        "summary": "Automated CI/CD pipeline halts on a pull request or release branch, preventing code deployment.",
        "causes": [
            "Automated unit or integration tests failed in CI environment.",
            "Static code analysis / SAST quality gate blocked rollout (e.g., SonarQube security vulnerability detected).",
            "Expired authentication token or secret when publishing image to registry.",
            "Environment discrepancy: Code runs locally but fails in CI runner due to different Node/Python/Java runtime versions."
        ],
        "diagnostic_commands": [
            {"cmd": "Check CI Run Logs: Review failed pipeline step in GitHub Actions / GitLab CI / Jenkins.", "desc": "Locate exact failing test or command exit code.", "safety": "read_only"},
            {"cmd": "git log -n 1 --stat", "desc": "Inspect latest commit changes that triggered the failing pipeline run.", "safety": "read_only"}
        ],
        "expected_output": {
            "healthy": "All pipeline stages report green checkmarks: Build -> Test -> Security Scan -> Deploy.",
            "unhealthy": "Pipeline stops at Test or Security Scan stage with red cross and exit code 1."
        },
        "resolution_steps": [
            "Reproduce Test Failure Locally: Run tests in an isolated clean container matching the CI runner: `docker run --rm -v $(pwd):/app -w /app python:3.11 pytest`.",
            "Fix Failing Code / Regressions: Resolve code bugs or update test assertions.",
            "Refresh Expired Secrets: In repository settings -> Secrets, update expired API keys, Docker registry credentials, or AWS assumed role tokens.",
            "Push Fix: Commit fix to branch: `git commit -m 'fix: resolve pipeline regression' && git push`."
        ],
        "verification_steps": [
            "Monitor re-triggered pipeline run until all stages pass successfully.",
            "Confirm PR status checks display green."
        ],
        "prevention": [
            "Use pre-commit hooks (`pre-commit install`) to run linters and fast unit tests before pushing code.",
            "Pin exact dependency versions using lockfiles (`package-lock.json`, `poetry.lock`, `Pipfile.lock`)."
        ],
        "recommended_diagram": "devops_cicd_pipeline"
    }
}


# =============================================================================
# TROUBLESHOOTING ENGINE IMPLEMENTATION
# =============================================================================

class TroubleshootingEngine:
    """
    Intelligent diagnostic engine providing structured 7-part troubleshooting guidance,
    safe command handling, multi-turn dialogue context, and visual diagram recommendations.
    """

    def __init__(self, scenarios: Optional[Dict[str, Dict[str, Any]]] = None):
        self.scenarios = scenarios or TROUBLESHOOTING_SCENARIOS
        self.safe_analyzer = SafeCommandAnalyzer()

    def identify_scenario(self, query: str) -> Optional[Dict[str, Any]]:
        """Identify which of the 30 troubleshooting workflows matches the user's query."""
        clean_query = query.lower().strip()

        best_scenario = None
        best_match_count = 0

        for s_id, s_data in self.scenarios.items():
            match_count = 0
            for kw in s_data.get("trigger_keywords", []):
                if kw in clean_query:
                    match_count += len(kw.split())

            if match_count > best_match_count:
                best_match_count = match_count
                best_scenario = s_data

        if best_scenario and best_match_count >= 1:
            return best_scenario

        return None

    def is_ambiguous_starter(self, query: str, scenario: Dict[str, Any]) -> bool:
        """Check if query is a broad ambiguous starter needing symptom clarification."""
        pattern = scenario.get("ambiguity_check")
        if pattern:
            return bool(re.search(pattern, query.lower().strip()))
        return False

    def _handle_contextual_followup(
        self,
        active_scenario: Dict[str, Any],
        clean_query: str,
        session: Dict[str, Any],
    ) -> Optional[str]:
        """Generate targeted contextual guidance when user asks a follow-up during active troubleshooting."""
        scenario_id = active_scenario["id"]

        # Specific sub-component handling for EC2 SSH
        if scenario_id == "aws_ec2_ssh":
            if any(k in clean_query for k in ["security group", "sg", "firewall", "inbound"]):
                return (
                    "### 🔒 EC2 Security Group Diagnostic Check (Context: EC2 SSH Connection Failure)\n\n"
                    "To verify and configure your Security Group for EC2 SSH access:\n\n"
                    "1. **Check Inbound Rules (CLI)**:\n"
                    "   `🛡️ READ-ONLY DIAGNOSTIC`\n"
                    "   ```bash\n"
                    "   aws ec2 describe-security-groups --group-ids <sg-id> --query \"SecurityGroups[*].IpPermissions\"\n"
                    "   ```\n"
                    "2. **Find Your Current Public IP**:\n"
                    "   `🛡️ READ-ONLY DIAGNOSTIC`\n"
                    "   ```bash\n"
                    "   curl -s https://checkip.amazonaws.com\n"
                    "   ```\n"
                    "3. **Authorize Inbound Port 22 for Your IP**:\n"
                    "   `⚠️ MODIFYING ACTION`\n"
                    "   ```bash\n"
                    "   aws ec2 authorize-security-group-ingress --group-id <sg-id> --protocol tcp --port 22 --cidr <your-ip>/32\n"
                    "   ```\n\n"
                    "> 💡 **Security Warning**: Never authorize `0.0.0.0/0` for SSH. Always restrict access to your `/32` IP."
                )
            if any(k in clean_query for k in ["key", "pem", "chmod", "permission denied", "publickey"]):
                return (
                    "### 🔑 SSH Private Key & Permissions Check (Context: EC2 SSH Connection Failure)\n\n"
                    "To fix `Permission denied (publickey)`:\n\n"
                    "1. **Inspect Current Permissions**:\n"
                    "   `🛡️ READ-ONLY DIAGNOSTIC`\n"
                    "   ```bash\n"
                    "   ls -l ~/.ssh/my-key.pem\n"
                    "   ```\n"
                    "2. **Fix File Permissions (Owner Read-Only)**:\n"
                    "   `⚠️ MODIFYING ACTION`\n"
                    "   ```bash\n"
                    "   chmod 400 ~/.ssh/my-key.pem\n"
                    "   ```\n"
                    "3. **Verify Remote Username**:\n"
                    "   Ubuntu: `ubuntu`, Amazon Linux: `ec2-user`, Debian: `admin`, RHEL/CentOS: `ec2-user` or `centos`.\n\n"
                    "4. **Connect with Verbose Debugging**:\n"
                    "   `🛡️ READ-ONLY DIAGNOSTIC`\n"
                    "   ```bash\n"
                    "   ssh -vvv -i ~/.ssh/my-key.pem ubuntu@<ec2-public-ip>\n"
                    "   ```"
                )
            if any(k in clean_query for k in ["route table", "route", "igw", "internet gateway", "subnet"]):
                return (
                    "### 🌐 VPC Route Table & Subnet Check (Context: EC2 SSH Connection Failure)\n\n"
                    "To verify whether your EC2 instance subnet has an internet route:\n\n"
                    "1. **Describe Route Table for Subnet**:\n"
                    "   `🛡️ READ-ONLY DIAGNOSTIC`\n"
                    "   ```bash\n"
                    "   aws ec2 describe-route-tables --filters \"Name=association.subnet-id,Values=<subnet-id>\"\n"
                    "   ```\n"
                    "2. **Verify Public Route**:\n"
                    "   Public subnets require a default route pointing to an Internet Gateway:\n"
                    "   `0.0.0.0/0 -> igw-xxxx`\n"
                    "3. **Check Public IPv4 Address**:\n"
                    "   Ensure the instance has a public IP assigned or associate an Elastic IP."
                )

        # General component queries across any scenario
        if any(k in clean_query for k in ["expected output", "what should i see", "healthy", "unhealthy"]):
            exp = active_scenario.get("expected_output", {})
            return (
                f"### 📊 Expected Output: {active_scenario['title']}\n\n"
                f"• **Healthy Output**: {exp.get('healthy', 'Normal operation without errors.')}\n\n"
                f"• **Unhealthy Output**: {exp.get('unhealthy', 'Error condition detected.')}"
            )

        if any(k in clean_query for k in ["verification", "how to verify", "verify"]):
            steps = active_scenario.get("verification_steps", [])
            lines = [f"### ✅ Verification Steps: {active_scenario['title']}\n"]
            for idx, s in enumerate(steps, 1):
                lines.append(f"{idx}. {s}")
            return "\n".join(lines)

        if any(k in clean_query for k in ["prevention", "how to prevent", "prevent"]):
            prev = active_scenario.get("prevention", [])
            lines = [f"### 🛡️ Prevention Recommendations: {active_scenario['title']}\n"]
            for idx, p in enumerate(prev, 1):
                lines.append(f"• {p}")
            return "\n".join(lines)

        if any(w in clean_query for w in ["how", "check", "command", "fix", "timed out", "timeout", "refused", "denied", "key", "why", "status", "1", "2", "3", "4"]):
            return self.format_diagnostic_response(active_scenario, user_query=clean_query, session=session)

        return None

    def diagnose(
        self,
        query: str,
        session: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Process troubleshooting query within session context.
        Returns structured 7-part response dictionary or None if not a troubleshooting query.
        """
        clean_query = query.lower().strip()
        ts_state = session.get("troubleshooting_state") or {}

        # 1. First check if user query directly matches a specific troubleshooting scenario
        scenario = self.identify_scenario(query)

        # If it matched a different scenario than active, or if no active scenario, treat as that scenario
        if scenario:
            active_id = ts_state.get("scenario_id") if ts_state.get("active") else None
            # If no active scenario OR user asked about a completely different scenario:
            if not active_id or scenario["id"] != active_id:
                # Check if it's an ambiguous starter for this new scenario
                if self.is_ambiguous_starter(query, scenario):
                    session["troubleshooting_state"] = {
                        "active": True,
                        "scenario_id": scenario["id"],
                        "stage": "clarifying",
                        "domain": "troubleshooting",
                        "target_domain": scenario.get("domain", "aws"),
                        "turn_count": 1,
                    }
                    clarification = scenario.get("clarification_prompt", "Could you provide the exact error message or symptom?")
                    return {
                        "response": f"### 🔍 Diagnostic Triage: {scenario['title']}\n\n{clarification}",
                        "tag": f"troubleshoot_{scenario['id']}_triage",
                        "domain": "troubleshooting",
                        "target_domain": scenario.get("domain", "aws"),
                        "category": scenario.get("domain", "aws"),
                        "topic_name": scenario["title"],
                        "confidence": 0.90,
                        "confidence_level": "high",
                        "is_fallback": False,
                        "is_troubleshooting": True,
                        "troubleshooting_scenario": scenario["id"],
                        "is_clarification": True,
                    }

                # Otherwise standard direct diagnostic guide for new scenario
                session["troubleshooting_state"] = {
                    "active": True,
                    "scenario_id": scenario["id"],
                    "stage": "resolved",
                    "domain": "troubleshooting",
                    "target_domain": scenario.get("domain", "aws"),
                    "turn_count": 1,
                }
                response_text = self.format_diagnostic_response(scenario, user_query=clean_query, session=session)
                return {
                    "response": response_text,
                    "tag": f"troubleshoot_{scenario['id']}",
                    "domain": "troubleshooting",
                    "target_domain": scenario.get("domain", "aws"),
                    "category": scenario.get("domain", "aws"),
                    "topic_name": scenario["title"],
                    "confidence": 0.95,
                    "confidence_level": "high",
                    "is_fallback": False,
                    "is_troubleshooting": True,
                    "troubleshooting_scenario": scenario["id"],
                    "recommended_diagram": scenario.get("recommended_diagram"),
                }

        # 2. If no new scenario matched, check if user is in an active troubleshooting session
        if ts_state.get("active") and ts_state.get("scenario_id"):
            active_scenario_id = ts_state["scenario_id"]
            active_scenario = self.scenarios.get(active_scenario_id)

            if active_scenario:
                followup_text = self._handle_contextual_followup(active_scenario, clean_query, session)
                if followup_text:
                    session["troubleshooting_state"]["last_query"] = clean_query
                    session["troubleshooting_state"]["stage"] = "diagnosing"
                    session["troubleshooting_state"]["turn_count"] = session["troubleshooting_state"].get("turn_count", 0) + 1

                    return {
                        "response": followup_text,
                        "tag": f"troubleshoot_{active_scenario_id}",
                        "domain": "troubleshooting",
                        "target_domain": active_scenario.get("domain", "aws"),
                        "category": active_scenario.get("domain", "aws"),
                        "topic_name": active_scenario["title"],
                        "confidence": 0.95,
                        "confidence_level": "high",
                        "is_fallback": False,
                        "is_troubleshooting": True,
                        "troubleshooting_scenario": active_scenario_id,
                        "recommended_diagram": active_scenario.get("recommended_diagram"),
                    }

        return None

    def format_diagnostic_response(
        self,
        scenario: Dict[str, Any],
        user_query: str = "",
        session: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Format the technical scenario into the strict 7-part diagnostic structure:
        1. Problem Summary
        2. Possible Causes
        3. Diagnostic Commands or Checks (with safety classifications)
        4. Explanation of Expected Output
        5. Step-by-Step Resolution
        6. Verification Steps
        7. Prevention Recommendations
        """
        lines = []

        # Header Title
        lines.append(f"### 🛠️ Diagnostic Guide: {scenario['title']}")
        lines.append("")

        # 1. Problem Summary
        lines.append("#### 1. Problem Summary")
        lines.append(scenario["summary"])
        lines.append("")

        # 2. Possible Causes
        lines.append("#### 2. Possible Causes")
        for idx, cause in enumerate(scenario["causes"], 1):
            lines.append(f"{idx}. {cause}")
        lines.append("")

        # 3. Diagnostic Commands or Checks
        lines.append("#### 3. Diagnostic Commands or Checks")
        lines.append("*Execute safe read-only inspection commands to isolate the failure state:*")
        lines.append("")
        for item in scenario["diagnostic_commands"]:
            cmd = item["cmd"]
            desc = item["desc"]
            safety_meta = self.safe_analyzer.analyze(cmd)

            lines.append(f"• **{desc}**")
            lines.append(f"  `{safety_meta['badge']}`")
            if safety_meta.get("warning"):
                lines.append(f"  > **Warning**: {safety_meta['warning']}")
            lines.append(f"  ```bash\n  {cmd}\n  ```")
        lines.append("")

        # 4. Explanation of Expected Output
        lines.append("#### 4. Explanation of Expected Output")
        exp = scenario["expected_output"]
        lines.append(f"• **Healthy Output**: {exp['healthy']}")
        lines.append(f"• **Unhealthy Output**: {exp['unhealthy']}")
        lines.append("")

        # 5. Step-by-Step Resolution
        lines.append("#### 5. Step-by-Step Resolution")
        for idx, step in enumerate(scenario["resolution_steps"], 1):
            # Analyze safety if step contains bash backticks
            lines.append(f"{idx}. {step}")
        lines.append("")

        # 6. Verification Steps
        lines.append("#### 6. Verification Steps")
        for idx, ver in enumerate(scenario["verification_steps"], 1):
            lines.append(f"{idx}. {ver}")
        lines.append("")

        # 7. Prevention Recommendations
        lines.append("#### 7. Prevention Recommendations")
        for idx, prev in enumerate(scenario["prevention"], 1):
            lines.append(f"• {prev}")

        return "\n".join(lines)

    def list_scenarios(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all 30 scenarios filtered optionally by domain."""
        scenarios_list = []
        for s in self.scenarios.values():
            if domain:
                d = domain.lower()
                if s.get("domain") != d and s.get("category") != d and s.get("target_domain") != d:
                    continue
            scenarios_list.append({
                "id": s["id"],
                "domain": s.get("domain", "troubleshooting"),
                "category": s.get("domain", "general"),
                "title": s["title"],
                "summary": s["summary"],
                "recommended_diagram": s.get("recommended_diagram"),
            })
        return scenarios_list

    def get_scenario(self, scenario_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve full details of a specific troubleshooting scenario."""
        scenario = self.scenarios.get(scenario_id)
        if not scenario:
            return None
        return dict(scenario)
