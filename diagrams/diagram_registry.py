"""
Diagram Registry for AI Cloud & IT Support Assistant.
Defines metadata, component breakdowns, trigger rules, and disambiguation keywords for all 28 diagrams.
"""

from typing import Dict, List, Optional, Any

DIAGRAM_REGISTRY: Dict[str, Dict[str, Any]] = {
    # =========================================================================
    # AWS Cloud Computing (10 Diagrams)
    # =========================================================================
    "aws_vpc_architecture": {
        "id": "aws_vpc_architecture",
        "title": "AWS Virtual Private Cloud (VPC) Architecture",
        "domain": "aws",
        "filename": "aws_vpc_architecture.svg",
        "relative_url": "/static/diagrams/aws/aws_vpc_architecture.svg",
        "caption": "Complete AWS VPC topology featuring Public/Private Subnets across Availability Zones, Route Tables, Internet Gateway, and NAT Gateway.",
        "components": [
            {"name": "VPC Boundary (10.0.0.0/16)", "desc": "Logically isolated software-defined network spanning multiple Availability Zones within an AWS Region."},
            {"name": "Public Subnet (10.0.1.0/24)", "desc": "Subnet with route 0.0.0.0/0 pointing directly to Internet Gateway (igw) for public web-facing instances."},
            {"name": "Private Subnet (10.0.2.0/24)", "desc": "Isolated tier with no direct inbound internet routes; outbound egress routed via managed NAT Gateway."},
            {"name": "Internet Gateway (IGW)", "desc": "Horizontally scaled, redundant VPC component enabling bidirectional IPv4/IPv6 communication with the Internet."},
            {"name": "NAT Gateway", "desc": "Managed network translation service in the Public Subnet granting Private Subnet instances secure outbound egress."}
        ],
        "trigger_tags": ["aws_vpc", "aws_vpc_peering", "aws_transit_gateway"],
        "trigger_keywords": ["vpc", "virtual private cloud", "vpc architecture", "aws vpc", "subnets", "route table", "internet gateway"],
        "avoid_keywords": []
    },
    "aws_subnets_public_private": {
        "id": "aws_subnets_public_private",
        "title": "AWS Public vs Private Subnets",
        "domain": "aws",
        "filename": "aws_subnets_public_private.svg",
        "relative_url": "/static/diagrams/aws/aws_subnets_public_private.svg",
        "caption": "Detailed comparison of Public vs Private Subnet routing, Elastic IP requirements, and security tiering.",
        "components": [
            {"name": "Public Subnet Routing", "desc": "Maintains route 0.0.0.0/0 -> igw-xxx. Instances receive Public IPv4 / Elastic IPs for direct external ingress."},
            {"name": "Private Subnet Routing", "desc": "Maintains route 0.0.0.0/0 -> nat-xxx. Instances receive private RFC 1918 IPs only (10.0.2.0/24)."},
            {"name": "DMZ / Web Tier", "desc": "Hosts Application Load Balancers, Bastion jump hosts, and NAT Gateways."},
            {"name": "Application & Data Tier", "desc": "Backend microservices, EC2 workers, and Amazon RDS databases shielded from external internet scanning."}
        ],
        "trigger_tags": ["aws_vpc", "aws_subnets"],
        "trigger_keywords": ["public subnet", "private subnet", "public vs private subnet", "subnet difference", "dmz"],
        "avoid_keywords": []
    },
    "aws_internet_gateway": {
        "id": "aws_internet_gateway",
        "title": "AWS Internet Gateway (IGW) Ingress & Egress Flow",
        "domain": "aws",
        "filename": "aws_internet_gateway.svg",
        "relative_url": "/static/diagrams/aws/aws_internet_gateway.svg",
        "caption": "How AWS Internet Gateway performs 1-to-1 NAT between Elastic IPs and private ENI addresses for internet connectivity.",
        "components": [
            {"name": "Internet Gateway (IGW)", "desc": "Fully managed, highly available VPC component with zero bandwidth bottlenecks or availability constraints."},
            {"name": "1-to-1 NAT Mapping", "desc": "Translates public Elastic IP (e.g. 54.210.10.5) to internal private instance IP (10.0.1.50) dynamically."},
            {"name": "Public Route Table", "desc": "Configured with default route destination 0.0.0.0/0 target igw-id."},
            {"name": "Elastic IP / Public IP", "desc": "Static public IPv4 address associated with the EC2 Elastic Network Interface (ENI)."}
        ],
        "trigger_tags": ["aws_internet_gateway", "aws_vpc"],
        "trigger_keywords": ["internet gateway", "igw", "aws igw", "attach igw", "route to igw"],
        "avoid_keywords": []
    },
    "aws_nat_gateway": {
        "id": "aws_nat_gateway",
        "title": "AWS Managed NAT Gateway Egress Flow",
        "domain": "aws",
        "filename": "aws_nat_gateway.svg",
        "relative_url": "/static/diagrams/aws/aws_nat_gateway.svg",
        "caption": "Managed AWS NAT Gateway architecture giving Private Subnets secure outbound internet access while blocking all inbound traffic.",
        "components": [
            {"name": "NAT Gateway (nat-xxx)", "desc": "Deployed in Public Subnet with allocated Elastic IP; handles up to 45 Gbps of bandwidth automatically."},
            {"name": "Elastic IP Allocation", "desc": "Dedicated public IPv4 attached to NAT Gateway for translating private source requests."},
            {"name": "Private Route Table", "desc": "Route entry 0.0.0.0/0 -> nat-0abc123 directs all outbound private traffic to the NAT Gateway."},
            {"name": "Inbound Protection", "desc": "Blocks all unsolicited inbound connection requests from the Internet from ever reaching Private instances."}
        ],
        "trigger_tags": ["aws_nat_gateway", "aws_vpc"],
        "trigger_keywords": ["nat gateway", "aws nat gateway", "nat-gateway", "managed nat", "nat gw"],
        "avoid_keywords": []
    },
    "aws_ec2_architecture": {
        "id": "aws_ec2_architecture",
        "title": "Amazon EC2 Instance Architecture & Subsystems",
        "domain": "aws",
        "filename": "aws_ec2_architecture.svg",
        "relative_url": "/static/diagrams/aws/aws_ec2_architecture.svg",
        "caption": "Deep dive into Amazon EC2 instance composition: vCPU, RAM, EBS Persistent Storage, Instance Store, ENI, and IAM Instance Profile.",
        "components": [
            {"name": "Nitro Hypervisor", "desc": "Lightweight hypervisor providing bare-metal performance, hardware isolation, and secure Nitro Enclaves."},
            {"name": "EBS Volume (gp3/io2)", "desc": "Persistent network block storage attached over dedicated EBS-optimized PCIe connection."},
            {"name": "Instance Store (NVMe)", "desc": "Ephemeral high-IOPS physical SSD storage directly attached to host machine (cleared upon instance stop)."},
            {"name": "Elastic Network Interface (ENI)", "desc": "Virtual network card carrying private IP, optional public/elastic IP, MAC address, and Security Groups."},
            {"name": "IAM Instance Profile", "desc": "Secure credential delivery mechanism allowing applications on EC2 to access AWS APIs without hardcoded keys."}
        ],
        "trigger_tags": ["aws_ec2", "aws_ebs"],
        "trigger_keywords": ["ec2", "ec2 instance", "ec2 architecture", "elastic compute cloud", "virtual machine aws", "nitro"],
        "avoid_keywords": []
    },
    "aws_alb": {
        "id": "aws_alb",
        "title": "AWS Application Load Balancer (ALB) Routing",
        "domain": "aws",
        "filename": "aws_alb.svg",
        "relative_url": "/static/diagrams/aws/aws_alb.svg",
        "caption": "Layer 7 Application Load Balancer routing client HTTP/HTTPS requests to Target Groups using path and host rules.",
        "components": [
            {"name": "Client Entry & TLS Offload", "desc": "Terminates HTTPS (port 443) using AWS Certificate Manager (ACM) certificates and HTTP/2 protocol."},
            {"name": "Listener & Rule Engine", "desc": "Evaluates requests based on Path (/api/* vs /static/*), Host headers (api.example.com), or HTTP query params."},
            {"name": "Target Group: API", "desc": "Dynamic group of backend microservices or ECS containers receiving /api/* traffic with health checking."},
            {"name": "Target Group: Static Web", "desc": "EC2 instances handling general static web requests with automatic failed node replacement."},
            {"name": "Active Health Checks", "desc": "Polls HTTP status code endpoints (e.g. GET /health) every 15-30 seconds to route only to healthy targets."}
        ],
        "trigger_tags": ["aws_alb", "aws_elb"],
        "trigger_keywords": ["alb", "application load balancer", "aws alb", "target group", "path based routing", "layer 7 load balancer"],
        "avoid_keywords": []
    },
    "aws_auto_scaling": {
        "id": "aws_auto_scaling",
        "title": "AWS EC2 Auto Scaling Group (ASG) Architecture",
        "domain": "aws",
        "filename": "aws_auto_scaling.svg",
        "relative_url": "/static/diagrams/aws/aws_auto_scaling.svg",
        "caption": "Elastic Auto Scaling Group managing Min, Desired, and Max capacity across Availability Zones using CloudWatch metrics.",
        "components": [
            {"name": "Capacity Boundaries", "desc": "Min (e.g. 2 instances), Desired (e.g. 3 instances), and Max (e.g. 8 instances) enforce predictable scaling limits."},
            {"name": "Multi-AZ Distribution", "desc": "Balances EC2 instances evenly across us-east-1a and us-east-1b for high availability against datacenter failures."},
            {"name": "Launch Template", "desc": "Specifies AMI ID, instance type (t3.medium), key pair, security groups, EBS configuration, and user-data boot script."},
            {"name": "CloudWatch Dynamic Policies", "desc": "Monitors Target Tracking metric (e.g. average CPU utilization at 70%) to trigger scale-out or scale-in."},
            {"name": "Auto Healing", "desc": "Automatically terminates unhealthy EC2 instances failed by ALB health checks and launches fresh replacements."}
        ],
        "trigger_tags": ["aws_auto_scaling", "aws_ec2"],
        "trigger_keywords": ["auto scaling", "asg", "auto scaling group", "scale out", "scale in", "launch template"],
        "avoid_keywords": []
    },
    "aws_iam_role_flow": {
        "id": "aws_iam_role_flow",
        "title": "AWS IAM Role Assumption & STS Temporary Credentials",
        "domain": "aws",
        "filename": "aws_iam_role_flow.svg",
        "relative_url": "/static/diagrams/aws/aws_iam_role_flow.svg",
        "caption": "How EC2 instances and principals assume IAM Roles via AWS Security Token Service (STS) to obtain temporary scoped credentials.",
        "components": [
            {"name": "IAM Role Definition", "desc": "Identity with permission policies determining what AWS API actions are allowed or denied."},
            {"name": "Trust Policy", "desc": "Defines which trusted principal is permitted to assume the role (e.g. Service: ec2.amazonaws.com with sts:AssumeRole)."},
            {"name": "AWS STS (Security Token Service)", "desc": "Validates trust, generates temporary credentials (AccessKeyId, SecretAccessKey, SessionToken) valid for 1-12 hours."},
            {"name": "Instance Metadata Service (IMDSv2)", "desc": "Secure session-oriented HTTP API (169.254.169.254) delivering refreshed credentials to the application transparently."},
            {"name": "Target AWS Resource", "desc": "S3 buckets, DynamoDB tables, or SQS queues that validate incoming signed SigV4 API calls against permissions."}
        ],
        "trigger_tags": ["aws_iam", "aws_security"],
        "trigger_keywords": ["iam role", "assume role", "sts", "temporary credentials", "instance profile", "trust policy"],
        "avoid_keywords": []
    },
    "aws_s3_architecture": {
        "id": "aws_s3_architecture",
        "title": "Amazon S3 Storage Architecture & Lifecycle",
        "domain": "aws",
        "filename": "aws_s3_architecture.svg",
        "relative_url": "/static/diagrams/aws/aws_s3_architecture.svg",
        "caption": "Object storage architecture, 99.999999999% durability, storage tiers, bucket policies, and automated lifecycle transitions.",
        "components": [
            {"name": "S3 Standard", "desc": "Frequent access tier with millisecond latency, replicated across minimum 3 Availability Zones (99.999999999% durability)."},
            {"name": "S3 Standard-IA", "desc": "Infrequent Access tier for data accessed less than once a month with lower storage cost and small retrieval fee."},
            {"name": "S3 Glacier Flexible & Deep Archive", "desc": "Lowest-cost archive storage tier for compliance backups with retrieval times from minutes to 12 hours."},
            {"name": "Lifecycle Transition Rules", "desc": "Automates cost reduction (e.g., transition objects to IA at 30 days, Glacier at 90 days, delete at 365 days)."},
            {"name": "Security & Encryption", "desc": "Server-side encryption (SSE-S3 / SSE-KMS), Bucket Policies, and S3 Block Public Access safeguarding data."}
        ],
        "trigger_tags": ["aws_s3", "aws_storage"],
        "trigger_keywords": ["s3", "simple storage service", "s3 bucket", "s3 storage classes", "s3 lifecycle", "glacier"],
        "avoid_keywords": []
    },
    "aws_security_group_nacl": {
        "id": "aws_security_group_nacl",
        "title": "Security Groups vs Network ACLs (NACL)",
        "domain": "aws",
        "filename": "aws_security_group_nacl.svg",
        "relative_url": "/static/diagrams/aws/aws_security_group_nacl.svg",
        "caption": "Two-tier VPC security comparison: Stateful Security Groups at instance level vs Stateless Network ACLs at subnet boundary.",
        "components": [
            {"name": "Network ACL (Subnet Level)", "desc": "First line of defense; stateless packet filter evaluating numbered allow and deny rules in sequential order."},
            {"name": "NACL Statelessness", "desc": "Return response traffic must be explicitly allowed via ephemeral ports (1024-65535) in outbound rules."},
            {"name": "Security Group (Instance Level)", "desc": "Second line of defense; stateful virtual firewall operating directly on the Elastic Network Interface (ENI)."},
            {"name": "SG Statefulness", "desc": "Automatically permits return traffic for any established inbound connection, regardless of outbound rules."},
            {"name": "Rule Capabilities", "desc": "NACLs support both ALLOW and DENY rules; Security Groups support ALLOW rules only (implicit deny all else)."}
        ],
        "trigger_tags": ["aws_vpc", "aws_security"],
        "trigger_keywords": ["security group vs nacl", "nacl vs security group", "nacl", "security group", "stateful vs stateless"],
        "avoid_keywords": []
    },

    # =========================================================================
    # Linux Administration (4 Diagrams)
    # =========================================================================
    "linux_fs_hierarchy": {
        "id": "linux_fs_hierarchy",
        "title": "Linux Filesystem Hierarchy Standard (FHS)",
        "domain": "linux",
        "filename": "linux_fs_hierarchy.svg",
        "relative_url": "/static/diagrams/linux/linux_fs_hierarchy.svg",
        "caption": "Unified Linux directory tree under Root (/), showing system roles, virtual filesystems (/proc, /sys), and configuration locations.",
        "components": [
            {"name": "/ (Root)", "desc": "The root of the entire filesystem hierarchy where all physical partitions, virtual filesystems, and drives mount."},
            {"name": "/etc", "desc": "System-wide configuration files and startup scripts (passwd, fstab, sshd_config, hosts, nginx.conf)."},
            {"name": "/var", "desc": "Variable data that changes constantly during system operation (/var/log, /var/spool, /var/lib/docker)."},
            {"name": "/proc & /sys", "desc": "Virtual memory filesystems generated dynamically by the Linux kernel exposing runtime metrics and hardware state."},
            {"name": "/bin & /sbin", "desc": "Essential system binary executables needed for single-user mode and system repair (ls, bash, ip, systemctl)."}
        ],
        "trigger_tags": ["linux_filesystem", "linux_basics", "linux_directories"],
        "trigger_keywords": ["linux filesystem", "linux file system", "fhs", "filesystem hierarchy", "/etc", "/var", "/proc", "directory structure linux"],
        "avoid_keywords": []
    },
    "linux_boot_process": {
        "id": "linux_boot_process",
        "title": "Linux 6-Stage Boot Process Flow",
        "domain": "linux",
        "filename": "linux_boot_process.svg",
        "relative_url": "/static/diagrams/linux/linux_boot_process.svg",
        "caption": "Step-by-step sequence from hardware power-on through BIOS/UEFI, GRUB2, Kernel decompression, Initramfs, systemd, and target runlevels.",
        "components": [
            {"name": "1. BIOS / UEFI", "desc": "Executes hardware POST (Power-On Self Test) and loads the initial bootloader code from MBR or ESP partition."},
            {"name": "2. GRUB2 Bootloader", "desc": "Presents OS selection menu (/boot/grub2/grub.cfg), loads kernel (vmlinuz) and initramfs into RAM."},
            {"name": "3. Kernel (vmlinuz)", "desc": "Initializes CPU, memory tables, mounts root filesystem as read-only, and prepares userland."},
            {"name": "4. Initramfs / Initrd", "desc": "Temporary root filesystem in RAM containing drivers needed to unlock storage (LVM, RAID, NVMe, LUKS)."},
            {"name": "5. systemd (PID 1)", "desc": "First user-space process; parses dependency tree and parallel-launches system services, daemons, and mounts."},
            {"name": "6. Target / Runlevel", "desc": "Reaches target operational state (multi-user.target for CLI server, graphical.target for desktop GUI)."}
        ],
        "trigger_tags": ["linux_boot", "linux_systemd"],
        "trigger_keywords": ["linux boot process", "boot process", "how linux boots", "grub", "initramfs", "systemd boot", "vmlinuz"],
        "avoid_keywords": []
    },
    "linux_process_management": {
        "id": "linux_process_management",
        "title": "Linux Process Lifecycle, States & Signals",
        "domain": "linux",
        "filename": "linux_process_management.svg",
        "relative_url": "/static/diagrams/linux/linux_process_management.svg",
        "caption": "Process creation via fork/execve, state transitions (Running, Sleep, Disk Sleep, Stopped, Zombie), and POSIX signals.",
        "components": [
            {"name": "fork() & execve()", "desc": "Parent process duplicates itself with fork(), then replaces memory space with new executable code via execve()."},
            {"name": "Running (R) & Sleep (S)", "desc": "Running: actively executing or in CPU run queue. Sleep: blocked waiting for I/O event or network packet."},
            {"name": "Uninterruptible Sleep (D)", "desc": "Process blocked in deep hardware disk I/O; cannot be killed even by SIGKILL until I/O returns."},
            {"name": "Zombie (Z) State", "desc": "Terminated process whose exit code has not yet been read by parent via wait(); occupies a slot in PID table."},
            {"name": "SIGTERM (15) vs SIGKILL (9)", "desc": "SIGTERM requests clean graceful shutdown (catchable). SIGKILL immediately forcibly terminates process (uncatchable)."}
        ],
        "trigger_tags": ["linux_processes", "linux_signals"],
        "trigger_keywords": ["process lifecycle", "process states", "zombie process", "sigkill", "sigterm", "linux processes", "fork exec"],
        "avoid_keywords": []
    },
    "linux_permission_model": {
        "id": "linux_permission_model",
        "title": "Linux File Permission Model & Ownership",
        "domain": "linux",
        "filename": "linux_permission_model.svg",
        "relative_url": "/static/diagrams/linux/linux_permission_model.svg",
        "caption": "Breakdown of ls -l output, rwx permission triads for User, Group, Others, octal calculations, and special bits (SUID, SGID, Sticky).",
        "components": [
            {"name": "Owner / User (u)", "desc": "Permissions for the account that owns the file (Read = 4, Write = 2, Execute = 1). Total 7 = rwx."},
            {"name": "Group (g)", "desc": "Permissions for all users in the file's assigned group (e.g. 5 = r-x = 4 + 0 + 1)."},
            {"name": "Others (o)", "desc": "Permissions for everyone else on the system (e.g. 4 = r-- = 4 + 0 + 0)."},
            {"name": "Common Octal Modes", "desc": "755 (rwxr-xr-x) for binaries/scripts; 644 (rw-r--r--) for files; 600 (rw-------) for private SSH keys."},
            {"name": "Special Bits", "desc": "SUID (4xxx) executes with owner privileges; SGID (2xxx) inherits group; Sticky Bit (1xxx) protects /tmp."}
        ],
        "trigger_tags": ["linux_permissions", "linux_security"],
        "trigger_keywords": ["chmod", "chown", "file permissions", "linux permissions", "octal permissions", "rwx", "suid", "sticky bit"],
        "avoid_keywords": []
    },

    # =========================================================================
    # Computer Networking (8 Diagrams)
    # =========================================================================
    "net_osi_model": {
        "id": "net_osi_model",
        "title": "OSI 7-Layer Reference Model & Protocol Data Units",
        "domain": "networking",
        "filename": "net_osi_model.svg",
        "relative_url": "/static/diagrams/networking/net_osi_model.svg",
        "caption": "Standard 7-layer OSI model detailing layer responsibilities, common protocols, and data encapsulation PDUs.",
        "components": [
            {"name": "Layer 7 - Application", "desc": "User network interface: HTTP, HTTPS, DNS, SSH, FTP, SMTP (PDU: Application Data)."},
            {"name": "Layer 6 - Presentation", "desc": "Data translation, compression, and encryption: TLS/SSL, JSON, XML, JPEG, ASCII."},
            {"name": "Layer 5 - Session", "desc": "Establishes, manages, and terminates network connections: RPC, Sockets, NetBIOS."},
            {"name": "Layer 4 - Transport", "desc": "End-to-end reliability, flow control, and multiplexing: TCP, UDP, Ports 1-65535 (PDU: Segment/Datagram)."},
            {"name": "Layer 3 - Network", "desc": "Logical addressing and packet path routing: IPv4, IPv6, ICMP, Routers (PDU: Packet)."},
            {"name": "Layer 2 - Data Link", "desc": "Physical addressing and hop-to-hop framing: MAC addresses, Ethernet 802.3, Switches (PDU: Frame)."},
            {"name": "Layer 1 - Physical", "desc": "Raw transmission of electrical/optical bitstreams: Cat6 RJ-45, Fiber Optic, Hubs (PDU: Bits)."}
        ],
        "trigger_tags": ["networking_osi", "networking_basics"],
        "trigger_keywords": ["osi model", "osi 7 layers", "7 layers", "open systems interconnection", "pdu", "encapsulation osi"],
        "avoid_keywords": []
    },
    "net_tcp_ip_model": {
        "id": "net_tcp_ip_model",
        "title": "TCP/IP 4-Layer DoD Architecture vs OSI Model",
        "domain": "networking",
        "filename": "net_tcp_ip_model.svg",
        "relative_url": "/static/diagrams/networking/net_tcp_ip_model.svg",
        "caption": "Direct side-by-side mapping between the 4-layer TCP/IP DoD architecture and the 7-layer OSI model, showing packet encapsulation on the wire.",
        "components": [
            {"name": "Application Layer (OSI 7, 6, 5)", "desc": "Combines Application, Presentation, and Session functions into one unified user-space layer."},
            {"name": "Transport Layer (OSI 4)", "desc": "Host-to-host communication utilizing TCP (reliable connection-oriented) and UDP (connectionless)."},
            {"name": "Internet Layer (OSI 3)", "desc": "Routes packets across heterogeneous networks using IP addresses, ICMP diagnostics, and ARP."},
            {"name": "Network Access Layer (OSI 2, 1)", "desc": "Covers physical hardware drivers, network interface cards (NICs), MAC frames, and physical medium."},
            {"name": "Wire Encapsulation", "desc": "[Ethernet Header] + [IP Header] + [TCP Header] + [Application Payload Data] + [FCS Trailer]."}
        ],
        "trigger_tags": ["networking_tcp_ip", "networking_osi"],
        "trigger_keywords": ["tcp/ip model", "tcp ip model", "dod model", "tcp ip vs osi", "tcp/ip vs osi", "4 layer model"],
        "avoid_keywords": []
    },
    "net_dns_resolution": {
        "id": "net_dns_resolution",
        "title": "Recursive DNS Resolution Flow",
        "domain": "networking",
        "filename": "net_dns_resolution.svg",
        "relative_url": "/static/diagrams/networking/net_dns_resolution.svg",
        "caption": "Step-by-step resolution from client query through Recursive Resolver, Root Nameservers (.), TLD Nameservers (.com), and Authoritative Servers.",
        "components": [
            {"name": "1. Client / Browser", "desc": "Checks local browser cache and OS hosts file before initiating recursive query for hostname."},
            {"name": "2. Recursive Resolver", "desc": "ISP or public DNS (8.8.8.8, 1.1.1.1) that performs iterative lookups across the global DNS hierarchy on client's behalf."},
            {"name": "3. Root Nameserver (.)", "desc": "Top of the DNS tree; directs resolver to the appropriate Top-Level Domain (TLD) nameservers."},
            {"name": "4. TLD Nameserver (.com)", "desc": "Maintains authoritative pointers for all registered domains under that TLD extension."},
            {"name": "5. Authoritative Nameserver", "desc": "Holds the actual DNS zone file and returns the definitive A record IP address with Time-To-Live (TTL)."}
        ],
        "trigger_tags": ["networking_dns", "networking_basics"],
        "trigger_keywords": ["dns resolution", "how dns works", "recursive resolver", "authoritative nameserver", "dns lookup", "dns flow"],
        "avoid_keywords": []
    },
    "net_tcp_handshake": {
        "id": "net_tcp_handshake",
        "title": "TCP 3-Way Handshake & Connection Teardown",
        "domain": "networking",
        "filename": "net_tcp_handshake.svg",
        "relative_url": "/static/diagrams/networking/net_tcp_handshake.svg",
        "caption": "SYN, SYN-ACK, and ACK sequence timeline for reliable TCP connection establishment, sequence number synchronization, and FIN teardown.",
        "components": [
            {"name": "Step 1: SYN (Client -> Server)", "desc": "Client generates random Initial Sequence Number (ISN=x), sets SYN flag = 1, enters SYN_SENT state."},
            {"name": "Step 2: SYN-ACK (Server -> Client)", "desc": "Server acknowledges (Ack=x+1), generates its own ISN (Seq=y), sets SYN=1 & ACK=1, enters SYN_RCVD."},
            {"name": "Step 3: ACK (Client -> Server)", "desc": "Client acknowledges server's sequence (Ack=y+1, Seq=x+1); both sides transition to ESTABLISHED state."},
            {"name": "Full-Duplex Data", "desc": "Both parties can transmit data simultaneously with sequence tracking, window sizing, and retransmission timers."},
            {"name": "Connection Teardown (4-Way)", "desc": "Terminated cleanly via FIN -> ACK -> FIN -> ACK sequence with client entering TIME_WAIT to flush lingering packets."}
        ],
        "trigger_tags": ["networking_tcp", "networking_protocols"],
        "trigger_keywords": ["tcp handshake", "three way handshake", "3 way handshake", "syn ack", "syn ack ack", "tcp connection"],
        "avoid_keywords": []
    },
    "net_public_vs_private": {
        "id": "net_public_vs_private",
        "title": "Public vs Private IP Networks (RFC 1918)",
        "domain": "networking",
        "filename": "net_public_vs_private.svg",
        "relative_url": "/static/diagrams/networking/net_public_vs_private.svg",
        "caption": "Comparison of RFC 1918 non-routable private address ranges vs globally unique routable public IPs, and NAT boundary routing.",
        "components": [
            {"name": "Class A (10.0.0.0/8)", "desc": "10.0.0.0 - 10.255.255.255 (16.7M addresses) - Extensively used by large enterprises and AWS VPCs."},
            {"name": "Class B (172.16.0.0/12)", "desc": "172.16.0.0 - 172.31.255.255 (1M addresses) - Common in mid-sized networks and default Docker bridges."},
            {"name": "Class C (192.168.0.0/16)", "desc": "192.168.0.0 - 192.168.255.255 (65,536 addresses) - Standard for home, office LANs, and small subnets."},
            {"name": "Public IP Space", "desc": "Globally unique, routable over public BGP internet routers; governed by IANA and Regional Internet Registries."},
            {"name": "NAT Boundary", "desc": "Edge firewall or router performs Address Translation to allow private hosts to reach the public internet."}
        ],
        "trigger_tags": ["networking_ip", "networking_basics"],
        "trigger_keywords": ["public vs private ip", "private ip", "rfc 1918", "public ip address", "private ip address", "private vs public network"],
        "avoid_keywords": []
    },
    "net_subnetting_architecture": {
        "id": "net_subnetting_architecture",
        "title": "Subnetting & CIDR Address Space Division",
        "domain": "networking",
        "filename": "net_subnetting_architecture.svg",
        "relative_url": "/static/diagrams/networking/net_subnetting_architecture.svg",
        "caption": "Visual breakdown of borrowing host bits in CIDR notation, splitting a /24 (256 IPs) into four /26 subnets (64 IPs each), and reserved IPs.",
        "components": [
            {"name": "Network Bits vs Host Bits", "desc": "CIDR prefix /24 denotes 24 network bits and 8 host bits (2^8 = 256 total IP addresses)."},
            {"name": "Borrowing 2 Bits (/26)", "desc": "Increases network prefix to /26, dividing the space into 2^2 = 4 equal subnets of 64 addresses each."},
            {"name": "Network ID & Broadcast", "desc": "Standard networking reserves the first IP as Network ID (.0) and the last IP as Broadcast Address (.63)."},
            {"name": "Usable Host Calculation", "desc": "Usable Hosts = 2^(Host Bits) - 2. For a /26 subnet: 2^6 - 2 = 62 usable host addresses."},
            {"name": "Cloud VPC Exception", "desc": "AWS reserves 5 IPs per subnet (.0 network, .1 router, .2 DNS, .3 reserved, .255 broadcast), leaving 59 usable."}
        ],
        "trigger_tags": ["networking_subnetting", "networking_ip"],
        "trigger_keywords": ["subnetting", "cidr", "how to subnet", "subnet mask", "calculate subnet", "/24 /26", "host bits"],
        "avoid_keywords": []
    },
    "net_nat_architecture": {
        "id": "net_nat_architecture",
        "title": "Network Address Translation (NAT) & PAT Table Flow",
        "domain": "networking",
        "filename": "net_nat_architecture.svg",
        "relative_url": "/static/diagrams/networking/net_nat_architecture.svg",
        "caption": "General computer networking Port Address Translation (PAT) flow, tracking translation table mappings between private sockets and public ports.",
        "components": [
            {"name": "Inside Local (Private Host)", "desc": "Private client machine (e.g. 192.168.1.50:54001) initiating connection to an external web server."},
            {"name": "NAT / PAT Router", "desc": "Edge device with one public IP (203.0.113.195) that rewrites the IP and TCP packet header source fields."},
            {"name": "Translation State Table", "desc": "Maps internal private IP:port pairs to external unique public port numbers to track active connections."},
            {"name": "Outside Global (Web Server)", "desc": "Destination server receives packets appearing to originate directly from the NAT router's public IP."},
            {"name": "Return Demultiplexing", "desc": "When responses arrive at NAT router, it checks destination port against state table to forward back to correct client."}
        ],
        "trigger_tags": ["networking_nat", "networking_routing"],
        "trigger_keywords": ["nat architecture", "network address translation", "pat", "port address translation", "how nat works", "nat table"],
        "avoid_keywords": ["aws", "managed nat gateway", "vpc nat"]
    },
    "net_vpn_connectivity": {
        "id": "net_vpn_connectivity",
        "title": "VPN Connectivity: Site-to-Site & Remote Access IPsec Tunnels",
        "domain": "networking",
        "filename": "net_vpn_connectivity.svg",
        "relative_url": "/static/diagrams/networking/net_vpn_connectivity.svg",
        "caption": "Encrypted IPSec / TLS tunnel topology bridging on-premises data centers to Cloud VPCs across the untrusted public Internet.",
        "components": [
            {"name": "Customer Gateway (CGW)", "desc": "On-premises firewall or router appliance terminating the local end of the VPN connection."},
            {"name": "Virtual Private Gateway (VGW)", "desc": "Cloud VPN concentrator attached to the VPC providing redundant tunnel endpoints."},
            {"name": "Encrypted IPsec Tunnel", "desc": "Encapsulating Security Payload (ESP Protocol 50) encrypting entire inner IP packets with AES-256."},
            {"name": "IKE Phase 1 & Phase 2", "desc": "Phase 1 creates secure management channel; Phase 2 negotiates encryption keys and builds the data tunnel."},
            {"name": "Client-to-Site VPN", "desc": "Remote workers running software VPN clients (WireGuard, OpenVPN) to securely reach corporate resources."}
        ],
        "trigger_tags": ["networking_vpn", "networking_security"],
        "trigger_keywords": ["vpn", "site-to-site vpn", "ipsec", "ipsec tunnel", "virtual private network", "vpn architecture"],
        "avoid_keywords": []
    },

    # =========================================================================
    # DevOps Automation (6 Diagrams)
    # =========================================================================
    "devops_docker_architecture": {
        "id": "devops_docker_architecture",
        "title": "Docker Engine Architecture & Core Subsystems",
        "domain": "devops",
        "filename": "devops_docker_architecture.svg",
        "relative_url": "/static/diagrams/devops/devops_docker_architecture.svg",
        "caption": "Docker client-server architecture: Docker CLI commands, dockerd daemon, containerd, storage drivers, containers, and registries.",
        "components": [
            {"name": "Docker Client", "desc": "CLI interface executing docker build, pull, and run commands over REST API / Unix socket (/var/run/docker.sock)."},
            {"name": "Docker Daemon (dockerd)", "desc": "Persistent background service managing images, containers, networks (docker0 bridge), and storage volumes."},
            {"name": "Images (Read-Only)", "desc": "Immutable, layered templates constructed using Union File Systems (overlay2) with content-addressable hashes."},
            {"name": "Containers (R/W)", "desc": "Lightweight, runnable instances of images running with isolated Linux namespaces and cgroups resource limits."},
            {"name": "Docker Registry", "desc": "Central repository (Docker Hub, AWS ECR, Harbor) for versioned image distribution and automated pulling."}
        ],
        "trigger_tags": ["devops_docker", "devops_containers"],
        "trigger_keywords": ["docker architecture", "how docker works", "docker engine", "dockerd", "docker client daemon", "container architecture"],
        "avoid_keywords": []
    },
    "devops_container_lifecycle": {
        "id": "devops_container_lifecycle",
        "title": "Docker Container Lifecycle & State Transitions",
        "domain": "devops",
        "filename": "devops_container_lifecycle.svg",
        "relative_url": "/static/diagrams/devops/devops_container_lifecycle.svg",
        "caption": "Container states from Created through Running, Paused, Stopped, and Removed, with corresponding CLI management commands.",
        "components": [
            {"name": "Created State", "desc": "Container writable layer and network namespaces initialized via 'docker create', but main process not yet started."},
            {"name": "Running State", "desc": "Main PID 1 process active, consuming assigned CPU/RAM resources, serving requests via 'docker run' or 'docker start'."},
            {"name": "Paused State", "desc": "Processes suspended in memory using Linux cgroups freezer subsystem via 'docker pause'."},
            {"name": "Stopped State", "desc": "Main process terminated cleanly (SIGTERM -> SIGKILL) via 'docker stop'; filesystem remains intact on disk."},
            {"name": "Removed State", "desc": "Container metadata and writable layers permanently purged from the host filesystem via 'docker rm'."}
        ],
        "trigger_tags": ["devops_docker", "devops_containers"],
        "trigger_keywords": ["container lifecycle", "docker lifecycle", "container states", "docker run vs create", "docker stop vs kill"],
        "avoid_keywords": []
    },
    "devops_kubernetes_architecture": {
        "id": "devops_kubernetes_architecture",
        "title": "Kubernetes Cluster Architecture: Control Plane & Worker Nodes",
        "domain": "devops",
        "filename": "devops_kubernetes_architecture.svg",
        "relative_url": "/static/diagrams/devops/devops_kubernetes_architecture.svg",
        "caption": "Complete Kubernetes architecture: Control Plane (apiserver, etcd, scheduler, controllers) and Worker Nodes (kubelet, kube-proxy, CRI, Pods).",
        "components": [
            {"name": "kube-apiserver", "desc": "The front-end control plane REST server; validates and configures data for pods, services, and replication."},
            {"name": "etcd", "desc": "Consistent, highly available distributed key-value database backing all cluster data and desired state."},
            {"name": "kube-scheduler", "desc": "Watches for newly created Pods with no assigned node and selects the best worker node for them to run on."},
            {"name": "kube-controller-manager", "desc": "Runs core control loops: Node lifecycle, Deployment rollouts, ReplicaSet sizing, and Endpoints."},
            {"name": "kubelet & kube-proxy", "desc": "Kubelet ensures containers run inside Pods; kube-proxy manages network packet forwarding and iptables/IPVS rules."},
            {"name": "Pods", "desc": "Smallest deployable units in Kubernetes; one or more containers sharing network namespaces and storage volumes."}
        ],
        "trigger_tags": ["devops_kubernetes", "devops_k8s"],
        "trigger_keywords": ["kubernetes architecture", "k8s architecture", "control plane", "worker node", "kubelet", "kube-apiserver", "etcd"],
        "avoid_keywords": []
    },
    "devops_jenkins_architecture": {
        "id": "devops_jenkins_architecture",
        "title": "Jenkins Master-Agent Distributed Build Architecture",
        "domain": "devops",
        "filename": "devops_jenkins_architecture.svg",
        "relative_url": "/static/diagrams/devops/devops_jenkins_architecture.svg",
        "caption": "Distributed Jenkins topology: Controller orchestrating pipelines, parsing Jenkinsfiles, and dispatching jobs to specialized agents.",
        "components": [
            {"name": "Jenkins Controller (Master)", "desc": "Central web dashboard, plugin manager, and pipeline scheduler; dispatches build tasks to remote agents."},
            {"name": "Zero Executor Best Practice", "desc": "Best security practice sets master executors = 0, keeping controller resilient against rogue build scripts."},
            {"name": "Linux Permanent Agent", "desc": "Dedicated bare-metal or VM worker connected over SSH running heavy compilation and unit testing."},
            {"name": "Kubernetes Dynamic Agents", "desc": "Ephemeral Pods spawned on-demand for a single build and immediately destroyed upon pipeline exit."},
            {"name": "Security & Quality Agents", "desc": "Specialized nodes running SAST scans (SonarQube) and container vulnerability assessments (Trivy)."}
        ],
        "trigger_tags": ["devops_jenkins", "devops_cicd"],
        "trigger_keywords": ["jenkins architecture", "jenkins master agent", "jenkins controller", "jenkins distributed builds", "jenkins distributed build", "jenkins agents", "jenkins agent", "jenkins", "distributed build"],
        "avoid_keywords": []
    },
    "devops_cicd_pipeline": {
        "id": "devops_cicd_pipeline",
        "title": "Automated CI/CD End-to-End Pipeline Workflow",
        "domain": "devops",
        "filename": "devops_cicd_pipeline.svg",
        "relative_url": "/static/diagrams/devops/devops_cicd_pipeline.svg",
        "caption": "Continuous Integration and Continuous Delivery pipeline stages: Source commit, Build, Automated Testing, Release, Staging, and Production deployment.",
        "components": [
            {"name": "1. Source (Git)", "desc": "Developer pushes code; webhook triggers pipeline runner across feature branches or pull requests."},
            {"name": "2. Build & Compile", "desc": "Resolves dependencies (npm, maven, pip) and builds optimized multi-stage Docker container images."},
            {"name": "3. Automated Testing", "desc": "Executes unit tests, integration test suites, linting, and SAST static security scans."},
            {"name": "4. Release & Registry", "desc": "Tags image with immutable Git commit SHA and pushes to secure container registry (ECR, Harbor)."},
            {"name": "5. Staging Environment", "desc": "Deploys to replica environment for end-to-end smoke testing, load testing, and QA validation."},
            {"name": "6. Production Deployment", "desc": "Executes Blue/Green or Rolling update with zero downtime, instant rollback, and real-time monitoring."}
        ],
        "trigger_tags": ["devops_cicd", "devops_pipeline"],
        "trigger_keywords": ["ci/cd", "cicd pipeline", "continuous integration", "continuous delivery", "continuous deployment", "ci cd workflow"],
        "avoid_keywords": []
    },
    "devops_workflow": {
        "id": "devops_workflow",
        "title": "The DevOps Lifecycle & Toolchain Infinity Loop",
        "domain": "devops",
        "filename": "devops_workflow.svg",
        "relative_url": "/static/diagrams/devops/devops_workflow.svg",
        "caption": "DevOps infinity loop connecting Plan, Code, Build, Test, Release, Deploy, Operate, and Monitor in a continuous feedback loop.",
        "components": [
            {"name": "Plan & Code", "desc": "Agile backlog planning (Jira, Linear) and collaborative version control (Git, GitHub, GitLab)."},
            {"name": "Build & Test", "desc": "Automated container builds (Docker) and test verification (PyTest, SonarQube, Selenium)."},
            {"name": "Release & Deploy", "desc": "Orchestrated delivery (Jenkins, GitHub Actions, ArgoCD) with Infrastructure as Code (Terraform, Helm)."},
            {"name": "Operate & Monitor", "desc": "High availability runtime (Kubernetes, AWS) and real-time observability (Prometheus, Grafana, ELK)."},
            {"name": "CALMS Framework", "desc": "DevOps culture founded on Culture, Automation, Lean flow, Measurement (DORA metrics), and Sharing."}
        ],
        "trigger_tags": ["devops_basics", "devops_lifecycle"],
        "trigger_keywords": ["devops workflow", "devops loop", "devops lifecycle", "devops infinity", "what is devops", "calms"],
        "avoid_keywords": []
    }
}
