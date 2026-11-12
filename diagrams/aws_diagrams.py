"""
AWS Architecture SVG Diagrams Generator for AI Cloud & IT Support Assistant.
Produces 10 accurate, professional, dark-themed SVG diagrams for AWS Cloud Computing.
"""

import os
from typing import List, Tuple
from .generate_diagrams import svg_header, svg_footer


def generate_aws_vpc_architecture() -> str:
    xml = svg_header(
        title="AWS Virtual Private Cloud (VPC) Architecture",
        category="AWS Cloud",
        subtitle="Public & Private Subnets, Route Tables, Internet Gateway, and NAT Gateway",
        height=520,
    )
    xml += '''
  <!-- Region Frame -->
  <g transform="translate(30, 70)">
    <rect width="780" height="425" rx="10" fill="#141824" stroke="#3b82f6" stroke-dasharray="4,4" stroke-width="1.5" />
    <text x="18" y="22" class="box-title" fill="#60a5fa">AWS Region: us-east-1 (N. Virginia)</text>

    <!-- Internet Gateway Box -->
    <g transform="translate(310, -18)">
      <rect width="160" height="42" rx="6" fill="#1e3a8a" stroke="#38bdf8" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="80" y="20" text-anchor="middle" class="box-title" fill="#ffffff">Internet Gateway</text>
      <text x="80" y="34" text-anchor="middle" class="box-sub" fill="#bae6fd">igw-09a44b1c</text>
    </g>

    <!-- VPC Boundary -->
    <g transform="translate(20, 42)">
      <rect width="740" height="365" rx="8" fill="#182032" stroke="#2563eb" stroke-width="1.8" />
      <text x="18" y="24" class="box-title" fill="#93c5fd">VPC: vpc-prod-01 (10.0.0.0/16)</text>

      <!-- Public Subnet (10.0.1.0/24) -->
      <g transform="translate(20, 40)">
        <rect width="335" height="305" rx="6" fill="#1a2e3b" stroke="#06b6d4" stroke-width="1.5" />
        <rect x="0" y="0" width="130" height="22" rx="4" fill="#0e7490" />
        <text x="65" y="15" text-anchor="middle" class="box-sub" fill="#ffffff" font-weight="700">PUBLIC SUBNET</text>
        <text x="140" y="16" class="box-sub" fill="#67e8f9">10.0.1.0/24 (AZ-a)</text>

        <!-- Route Table Public -->
        <g transform="translate(15, 32)">
          <rect width="305" height="42" rx="4" fill="#132431" stroke="#155e75" stroke-width="1" />
          <text x="10" y="18" class="box-sub" fill="#a5f3fc">Route Table: rtb-public</text>
          <text x="10" y="32" class="box-detail" fill="#cbd5e1">0.0.0.0/0 &#8594; igw-09a44b1c (Direct Internet)</text>
        </g>

        <!-- Web EC2 Instance -->
        <g transform="translate(15, 85)">
          <rect width="305" height="95" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.2" filter="url(#boxShadow)" />
          <text x="15" y="24" class="box-title" fill="#f8fafc">EC2: Web Server (Frontend)</text>
          <text x="15" y="42" class="box-detail" fill="#94a3b8">Private IP: 10.0.1.15 | Public IP: 54.210.12.34</text>
          <text x="15" y="60" class="box-detail" fill="#94a3b8">Security Group: Allow Ports 80, 443, 22</text>
          <text x="15" y="78" class="box-detail" fill="#38bdf8">&#10003; Accessible directly from internet via IGW</text>
        </g>

        <!-- NAT Gateway -->
        <g transform="translate(15, 192)">
          <rect width="305" height="95" rx="6" fill="#2d1b4e" stroke="#c084fc" stroke-width="1.2" filter="url(#boxShadow)" />
          <text x="15" y="24" class="box-title" fill="#f3e8ff">NAT Gateway: nat-01bf92a</text>
          <text x="15" y="42" class="box-detail" fill="#d8b4fe">Private IP: 10.0.1.80 | Elastic IP: 52.14.88.20</text>
          <text x="15" y="60" class="box-detail" fill="#e9d5ff">Resides in Public Subnet to route internet traffic</text>
          <text x="15" y="78" class="box-detail" fill="#a855f7">&#8594; Forwards outbound requests for private instances</text>
        </g>
      </g>

      <!-- Private Subnet (10.0.2.0/24) -->
      <g transform="translate(385, 40)">
        <rect width="335" height="305" rx="6" fill="#1c253b" stroke="#3b82f6" stroke-width="1.5" />
        <rect x="0" y="0" width="135" height="22" rx="4" fill="#1d4ed8" />
        <text x="67" y="15" text-anchor="middle" class="box-sub" fill="#ffffff" font-weight="700">PRIVATE SUBNET</text>
        <text x="145" y="16" class="box-sub" fill="#93c5fd">10.0.2.0/24 (AZ-a)</text>

        <!-- Route Table Private -->
        <g transform="translate(15, 32)">
          <rect width="305" height="42" rx="4" fill="#172033" stroke="#1e3a8a" stroke-width="1" />
          <text x="10" y="18" class="box-sub" fill="#bfdbfe">Route Table: rtb-private</text>
          <text x="10" y="32" class="box-detail" fill="#cbd5e1">0.0.0.0/0 &#8594; nat-01bf92a (Outbound via NAT)</text>
        </g>

        <!-- App EC2 Instance -->
        <g transform="translate(15, 85)">
          <rect width="305" height="95" rx="6" fill="#1e293b" stroke="#60a5fa" stroke-width="1.2" filter="url(#boxShadow)" />
          <text x="15" y="24" class="box-title" fill="#f8fafc">EC2: Backend Application</text>
          <text x="15" y="42" class="box-detail" fill="#94a3b8">Private IP: 10.0.2.45 | Public IP: None</text>
          <text x="15" y="60" class="box-detail" fill="#94a3b8">Inbound: Allow Port 5000 only from Public SG</text>
          <text x="15" y="78" class="box-detail" fill="#60a5fa">&#8594; Outbound updates go through NAT Gateway</text>
        </g>

        <!-- Database RDS Instance -->
        <g transform="translate(15, 192)">
          <rect width="305" height="95" rx="6" fill="#1e293b" stroke="#10b981" stroke-width="1.2" filter="url(#boxShadow)" />
          <text x="15" y="24" class="box-title" fill="#f8fafc">Amazon RDS: PostgreSQL Database</text>
          <text x="15" y="42" class="box-detail" fill="#94a3b8">Private IP: 10.0.2.110 | Public IP: None</text>
          <text x="15" y="60" class="box-detail" fill="#94a3b8">Inbound: Port 5432 allowed only from App SG</text>
          <text x="15" y="78" class="box-detail" fill="#34d399">&#10003; 100% Isolated from direct external access</text>
        </g>
      </g>
    </g>
  </g>

  <!-- Flow Arrows connecting IGW and Subnets -->
  <path d="M 390 52 L 390 10 L 200 10 L 200 140" fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="4,4" marker-end="url(#arrowBlue)" />
  <path d="M 540 230 L 480 230 L 480 285 L 340 285" fill="none" stroke="#c084fc" stroke-width="1.8" marker-end="url(#arrowPurple)" />
'''
    xml += svg_footer()
    return xml


def generate_aws_subnets_public_private() -> str:
    xml = svg_header(
        title="AWS Public Subnet vs Private Subnet Architecture",
        category="AWS Cloud",
        subtitle="Comparing Routing, IP Addressing, Security, and Typical Workloads",
        height=500,
    )
    xml += '''
  <g transform="translate(30, 80)">
    <!-- Public Subnet Card -->
    <g transform="translate(0, 0)">
      <rect width="375" height="390" rx="10" fill="#162234" stroke="#06b6d4" stroke-width="2" filter="url(#boxShadow)" />
      
      <!-- Card Header -->
      <path d="M 0 10 Q 0 0 10 0 L 365 0 Q 375 0 375 10 L 375 48 L 0 48 Z" fill="#0e7490" />
      <text x="187" y="28" text-anchor="middle" class="box-title" fill="#ffffff" font-size="15px">PUBLIC SUBNET</text>
      <text x="187" y="42" text-anchor="middle" class="box-sub" fill="#cffafe">Direct Internet Routing (IGW)</text>

      <!-- Property Grid -->
      <g transform="translate(18, 62)">
        <rect width="339" height="50" rx="6" fill="#132338" stroke="#1e3a5f" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#38bdf8">&#9881; Route Table</text>
        <text x="12" y="38" class="box-sub" fill="#e2e8f0">0.0.0.0/0 &#8594; Internet Gateway (igw-xxxx)</text>
      </g>

      <g transform="translate(18, 122)">
        <rect width="339" height="50" rx="6" fill="#132338" stroke="#1e3a5f" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#38bdf8">&#127760; Public IP Assignment</text>
        <text x="12" y="38" class="box-sub" fill="#4ade80">&#10003; Enabled (Instances get Public + Private IPv4)</text>
      </g>

      <g transform="translate(18, 182)">
        <rect width="339" height="50" rx="6" fill="#132338" stroke="#1e3a5f" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#38bdf8">&#128274; Inbound Internet Traffic</text>
        <text x="12" y="38" class="box-sub" fill="#e2e8f0">&#10003; Allowed directly (filtered by Security Group)</text>
      </g>

      <g transform="translate(18, 242)">
        <rect width="339" height="65" rx="6" fill="#132338" stroke="#1e3a5f" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#38bdf8">&#128187; Typical Workloads</text>
        <text x="12" y="38" class="box-detail" fill="#cbd5e1">&#8226; Application Load Balancers (ALB / NLB)</text>
        <text x="12" y="52" class="box-detail" fill="#cbd5e1">&#8226; NAT Gateways, Bastion Hosts, Public Web APIs</text>
      </g>

      <g transform="translate(18, 317)">
        <rect width="339" height="55" rx="6" fill="#0e3a4e" stroke="#06b6d4" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="11.5px" fill="#67e8f9">&#9888; Security Best Practice</text>
        <text x="12" y="38" class="box-detail" fill="#cbd5e1">Never put database engines directly in public subnets.</text>
      </g>
    </g>

    <!-- Private Subnet Card -->
    <g transform="translate(405, 0)">
      <rect width="375" height="390" rx="10" fill="#1c2234" stroke="#3b82f6" stroke-width="2" filter="url(#boxShadow)" />
      
      <!-- Card Header -->
      <path d="M 0 10 Q 0 0 10 0 L 365 0 Q 375 0 375 10 L 375 48 L 0 48 Z" fill="#1d4ed8" />
      <text x="187" y="28" text-anchor="middle" class="box-title" fill="#ffffff" font-size="15px">PRIVATE SUBNET</text>
      <text x="187" y="42" text-anchor="middle" class="box-sub" fill="#dbeafe">Isolated Routing (NAT Gateway / Internal)</text>

      <!-- Property Grid -->
      <g transform="translate(18, 62)">
        <rect width="339" height="50" rx="6" fill="#171f30" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#60a5fa">&#9881; Route Table</text>
        <text x="12" y="38" class="box-sub" fill="#e2e8f0">0.0.0.0/0 &#8594; NAT Gateway (nat-xxxx) or None</text>
      </g>

      <g transform="translate(18, 122)">
        <rect width="339" height="50" rx="6" fill="#171f30" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#60a5fa">&#127760; Public IP Assignment</text>
        <text x="12" y="38" class="box-sub" fill="#f87171">&#10007; Disabled (Private IP RFC 1918 addresses only)</text>
      </g>

      <g transform="translate(18, 182)">
        <rect width="339" height="50" rx="6" fill="#171f30" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#60a5fa">&#128274; Inbound Internet Traffic</text>
        <text x="12" y="38" class="box-sub" fill="#f87171">&#10007; Completely blocked; no direct public internet path</text>
      </g>

      <g transform="translate(18, 242)">
        <rect width="339" height="65" rx="6" fill="#171f30" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="12px" fill="#60a5fa">&#128187; Typical Workloads</text>
        <text x="12" y="38" class="box-detail" fill="#cbd5e1">&#8226; RDS / Aurora Databases, DynamoDB endpoints</text>
        <text x="12" y="52" class="box-detail" fill="#cbd5e1">&#8226; Application Backend APIs, Payment Gateways, Redis</text>
      </g>

      <g transform="translate(18, 317)">
        <rect width="339" height="55" rx="6" fill="#163056" stroke="#3b82f6" stroke-width="1" />
        <text x="12" y="22" class="box-title" font-size="11.5px" fill="#93c5fd">&#10003; High Security Posture</text>
        <text x="12" y="38" class="box-detail" fill="#cbd5e1">Shields backend code & customer data from internet attackers.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_internet_gateway() -> str:
    xml = svg_header(
        title="AWS Internet Gateway (IGW) Architecture",
        category="AWS Cloud",
        subtitle="Horizontally Scaled, Redundant VPC Edge Gateway & 1:1 NAT Address Translation",
        height=500,
    )
    xml += '''
  <g transform="translate(40, 85)">
    <!-- Public Internet Box -->
    <g transform="translate(0, 100)">
      <rect width="170" height="150" rx="8" fill="#1e293b" stroke="#64748b" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="85" y="30" text-anchor="middle" class="box-title" fill="#f8fafc">PUBLIC INTERNET</text>
      <text x="85" y="55" text-anchor="middle" class="box-detail" fill="#94a3b8">Clients, Browsers, APIs</text>
      <circle cx="85" cy="95" r="24" fill="#334155" />
      <path d="M 68 95 Q 85 80 102 95 Q 85 110 68 95 Z" fill="#38bdf8" />
      <text x="85" y="132" text-anchor="middle" class="box-sub" fill="#38bdf8">IPv4 & IPv6 Traffic</text>
    </g>

    <!-- Internet Gateway in center -->
    <g transform="translate(265, 80)">
      <rect width="230" height="190" rx="10" fill="#1e3a8a" stroke="#38bdf8" stroke-width="2" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="230" height="32" rx="10" fill="#2563eb" />
      <text x="115" y="22" text-anchor="middle" class="box-title" fill="#ffffff">INTERNET GATEWAY (IGW)</text>
      <text x="115" y="55" text-anchor="middle" class="box-sub" fill="#bfdbfe">igw-08a12bc</text>

      <g transform="translate(15, 75)">
        <rect width="200" height="42" rx="4" fill="#172554" stroke="#1d4ed8" stroke-width="1" />
        <text x="100" y="18" text-anchor="middle" class="box-sub" fill="#93c5fd">1:1 NAT Mapping</text>
        <text x="100" y="32" text-anchor="middle" class="box-detail" fill="#ffffff">Public IP &#8596; Private IP</text>
      </g>

      <text x="115" y="142" text-anchor="middle" class="box-detail" fill="#e0f2fe">&#10003; Highly available by default</text>
      <text x="115" y="160" text-anchor="middle" class="box-detail" fill="#e0f2fe">&#10003; No bandwidth bottleneck</text>
      <text x="115" y="178" text-anchor="middle" class="box-detail" fill="#e0f2fe">&#10003; Zero maintenance</text>
    </g>

    <!-- VPC Box on right -->
    <g transform="translate(585, 40)">
      <rect width="175" height="270" rx="8" fill="#162032" stroke="#2563eb" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="87" y="24" text-anchor="middle" class="box-title" fill="#93c5fd">AWS VPC (10.0.0.0/16)</text>
      
      <!-- Public Subnet inside VPC -->
      <g transform="translate(12, 38)">
        <rect width="151" height="215" rx="6" fill="#132c3f" stroke="#06b6d4" stroke-width="1.2" />
        <text x="75" y="20" text-anchor="middle" class="box-sub" fill="#67e8f9">Public Subnet</text>
        <text x="75" y="34" text-anchor="middle" class="box-detail" fill="#94a3b8">10.0.1.0/24</text>

        <!-- EC2 Instance -->
        <g transform="translate(10, 48)">
          <rect width="131" height="150" rx="5" fill="#1e293b" stroke="#38bdf8" stroke-width="1" />
          <text x="65" y="22" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">EC2 Instance</text>
          <text x="65" y="42" text-anchor="middle" class="box-detail" fill="#94a3b8">Private IP:</text>
          <text x="65" y="58" text-anchor="middle" class="box-sub" fill="#4ade80">10.0.1.50</text>
          <path d="M 15 70 L 115 70" stroke="#334155" stroke-width="1" />
          <text x="65" y="86" text-anchor="middle" class="box-detail" fill="#94a3b8">Public IPv4:</text>
          <text x="65" y="102" text-anchor="middle" class="box-sub" fill="#38bdf8">54.210.12.34</text>
          <text x="65" y="125" text-anchor="middle" class="box-detail" fill="#cbd5e1">Listening :80</text>
        </g>
      </g>
    </g>

    <!-- Connectors -->
    <path d="M 170 175 L 265 175" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arrowBlue)" marker-start="url(#arrowBlue)" />
    <path d="M 495 175 L 585 175" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arrowBlue)" marker-start="url(#arrowBlue)" />
    <text x="218" y="165" text-anchor="middle" class="box-sub" fill="#38bdf8">Bi-directional</text>
    <text x="540" y="165" text-anchor="middle" class="box-sub" fill="#38bdf8">VPC Route</text>
  </g>

  <!-- Explanation footer bar -->
  <g transform="translate(40, 415)">
    <rect width="760" height="52" rx="6" fill="#141c2b" stroke="#1e293b" stroke-width="1" />
    <text x="18" y="22" class="box-sub" fill="#f8fafc">&#10024; How It Works:</text>
    <text x="18" y="38" class="box-detail" fill="#94a3b8">The Internet Gateway performs automatic address translation: inbound packets targeting 54.210.12.34 are rewritten to 10.0.1.50 before hitting the EC2 network interface.</text>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_nat_gateway() -> str:
    xml = svg_header(
        title="AWS Managed NAT Gateway Architecture",
        category="AWS Cloud",
        subtitle="Outbound Internet Access for Private Subnets with Complete Inbound Protection",
        height=500,
    )
    xml += '''
  <g transform="translate(40, 80)">
    <!-- VPC Boundary -->
    <rect width="760" height="340" rx="10" fill="#141a29" stroke="#2563eb" stroke-width="1.8" />
    <text x="20" y="24" class="box-title" fill="#93c5fd">VPC: 10.0.0.0/16</text>

    <!-- Public Subnet (Left) -->
    <g transform="translate(20, 40)">
      <rect width="345" height="280" rx="8" fill="#16293d" stroke="#06b6d4" stroke-width="1.5" />
      <text x="15" y="22" class="box-sub" fill="#67e8f9" font-weight="700">PUBLIC SUBNET (10.0.1.0/24)</text>

      <!-- NAT Gateway Box -->
      <g transform="translate(20, 40)">
        <rect width="305" height="135" rx="8" fill="#2d1b4e" stroke="#c084fc" stroke-width="1.8" filter="url(#boxShadow)" />
        <rect x="0" y="0" width="305" height="28" rx="8" fill="#581c87" />
        <text x="152" y="20" text-anchor="middle" class="box-title" fill="#ffffff" font-size="13px">AWS MANAGED NAT GATEWAY</text>
        <text x="152" y="52" text-anchor="middle" class="box-sub" fill="#e9d5ff">Private IP: 10.0.1.80</text>
        <text x="152" y="72" text-anchor="middle" class="box-sub" fill="#fbbf24">&#9889; Elastic IP: 54.198.30.22</text>
        <text x="152" y="96" text-anchor="middle" class="box-detail" fill="#cbd5e1">&#8226; Performs Source NAT (SNAT)</text>
        <text x="152" y="112" text-anchor="middle" class="box-detail" fill="#cbd5e1">&#8226; Replaces internal private IP with Elastic IP</text>
      </g>

      <!-- IGW connection -->
      <g transform="translate(20, 195)">
        <rect width="305" height="65" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1" />
        <text x="152" y="22" text-anchor="middle" class="box-sub" fill="#38bdf8">Route: 0.0.0.0/0 &#8594; igw-xxxx</text>
        <text x="152" y="42" text-anchor="middle" class="box-detail" fill="#cbd5e1">Forwards NAT translated traffic to Internet</text>
      </g>
    </g>

    <!-- Private Subnet (Right) -->
    <g transform="translate(395, 40)">
      <rect width="345" height="280" rx="8" fill="#18233c" stroke="#3b82f6" stroke-width="1.5" />
      <text x="15" y="22" class="box-sub" fill="#93c5fd" font-weight="700">PRIVATE SUBNET (10.0.2.0/24)</text>

      <!-- Private EC2 / DB -->
      <g transform="translate(20, 40)">
        <rect width="305" height="135" rx="8" fill="#1e293b" stroke="#60a5fa" stroke-width="1.5" filter="url(#boxShadow)" />
        <text x="152" y="26" text-anchor="middle" class="box-title" fill="#f8fafc">EC2 Backend Instance</text>
        <text x="152" y="48" text-anchor="middle" class="box-sub" fill="#94a3b8">Private IP: 10.0.2.50 (No Public IP)</text>
        <text x="152" y="74" text-anchor="middle" class="box-detail" fill="#cbd5e1">&#128260; Action: Needs yum update / apt upgrade</text>
        <text x="152" y="94" text-anchor="middle" class="box-detail" fill="#cbd5e1">&#128683; Inbound internet is blocked completely</text>
        <text x="152" y="114" text-anchor="middle" class="box-detail" fill="#4ade80">&#10003; Outbound permitted via NAT Gateway</text>
      </g>

      <!-- Route Table snippet -->
      <g transform="translate(20, 195)">
        <rect width="305" height="65" rx="6" fill="#1e293b" stroke="#1e3a8a" stroke-width="1" />
        <text x="152" y="22" text-anchor="middle" class="box-sub" fill="#bfdbfe">Route Table: rtb-private</text>
        <text x="152" y="42" text-anchor="middle" class="box-detail" fill="#93c5fd">Destination: 0.0.0.0/0 &#8594; Target: nat-01bf92a</text>
      </g>
    </g>

    <!-- Outbound Flow Arrow -->
    <path d="M 415 105 L 345 105" stroke="#a855f7" stroke-width="3" marker-end="url(#arrowPurple)" />
    <text x="380" y="95" text-anchor="middle" class="box-sub" fill="#c084fc">Outbound</text>
  </g>

  <!-- Summary Footer -->
  <g transform="translate(40, 435)">
    <rect width="760" height="45" rx="6" fill="#111827" stroke="#1f2937" stroke-width="1" />
    <text x="18" y="28" class="box-detail" fill="#cbd5e1"><tspan fill="#f59e0b" font-weight="700">Key Takeaway:</tspan> NAT Gateway is one-way only: private instances can initiate connections outbound to the internet, but outside internet actors can never establish inbound sessions into private instances.</text>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_ec2_architecture() -> str:
    xml = svg_header(
        title="Amazon EC2 Instance Architecture & Hardware Stack",
        category="AWS Cloud",
        subtitle="Nitro System Hypervisor, Compute, Memory, EBS Block Storage, and Network ENI",
        height=500,
    )
    xml += '''
  <g transform="translate(40, 80)">
    <!-- Physical Server Stack Box -->
    <rect width="760" height="390" rx="10" fill="#141824" stroke="#334155" stroke-width="1.8" />
    <text x="20" y="24" class="box-title" fill="#94a3b8">AWS Data Center Physical Host Hardware (Nitro / Xen Platform)</text>

    <!-- Hypervisor Layer -->
    <g transform="translate(20, 38)">
      <rect width="720" height="34" rx="4" fill="#1e3a8a" stroke="#2563eb" stroke-width="1" />
      <text x="360" y="22" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">&#9889; AWS Nitro Card & Hypervisor (CPU / Memory / Storage Virtualization & Hardware Isolation)</text>
    </g>

    <!-- EC2 Instance Box -->
    <g transform="translate(20, 85)">
      <rect width="720" height="280" rx="8" fill="#182032" stroke="#38bdf8" stroke-width="1.8" filter="url(#boxShadow)" />
      
      <!-- Header -->
      <path d="M 0 8 Q 0 0 8 0 L 712 0 Q 720 0 720 8 L 720 36 L 0 36 Z" fill="#0369a1" />
      <text x="20" y="23" class="box-title" fill="#ffffff">Amazon EC2 Instance: t3.medium (AMI: Ubuntu Server 22.04 LTS)</text>
      <text x="560" y="23" class="box-sub" fill="#e0f2fe">State: RUNNING &#9679;</text>

      <!-- 4 Pillars inside EC2 -->
      <!-- 1. Compute & RAM -->
      <g transform="translate(20, 52)">
        <rect width="155" height="205" rx="6" fill="#1e293b" stroke="#3b82f6" stroke-width="1.2" />
        <rect x="0" y="0" width="155" height="26" rx="6" fill="#1d4ed8" />
        <text x="77" y="18" text-anchor="middle" class="box-sub" fill="#ffffff">Compute & RAM</text>
        <text x="12" y="52" class="box-title" font-size="12px" fill="#93c5fd">vCPUs: 2 Cores</text>
        <text x="12" y="70" class="box-detail" fill="#94a3b8">Intel Xeon / AMD EPYC</text>
        <text x="12" y="98" class="box-title" font-size="12px" fill="#93c5fd">Memory: 4 GiB</text>
        <text x="12" y="116" class="box-detail" fill="#94a3b8">DDR4 ECC Protected</text>
        <text x="12" y="144" class="box-title" font-size="12px" fill="#93c5fd">Burstable Mode</text>
        <text x="12" y="162" class="box-detail" fill="#94a3b8">CPU Credits system</text>
        <text x="12" y="180" class="box-detail" fill="#94a3b8">Baseline: 20%</text>
      </g>

      <!-- 2. Persistent Storage (EBS) -->
      <g transform="translate(190, 52)">
        <rect width="165" height="205" rx="6" fill="#1e293b" stroke="#f59e0b" stroke-width="1.2" />
        <rect x="0" y="0" width="165" height="26" rx="6" fill="#b45309" />
        <text x="82" y="18" text-anchor="middle" class="box-sub" fill="#ffffff">Storage: EBS Volume</text>
        <text x="12" y="52" class="box-title" font-size="12px" fill="#fcd34d">Root Volume: /dev/sda1</text>
        <text x="12" y="70" class="box-detail" fill="#94a3b8">30 GiB General Purpose (gp3)</text>
        <text x="12" y="98" class="box-title" font-size="12px" fill="#fcd34d">Performance</text>
        <text x="12" y="116" class="box-detail" fill="#94a3b8">3,000 IOPS / 125 MB/s</text>
        <text x="12" y="144" class="box-title" font-size="12px" fill="#fcd34d">Persistence</text>
        <text x="12" y="162" class="box-detail" fill="#94a3b8">Data persists across stops</text>
        <text x="12" y="180" class="box-detail" fill="#4ade80">&#10003; EBS Snapshots to S3</text>
      </g>

      <!-- 3. Instance Store -->
      <g transform="translate(370, 52)">
        <rect width="155" height="205" rx="6" fill="#1e293b" stroke="#64748b" stroke-width="1.2" />
        <rect x="0" y="0" width="155" height="26" rx="6" fill="#334155" />
        <text x="77" y="18" text-anchor="middle" class="box-sub" fill="#ffffff">Instance Store</text>
        <text x="12" y="52" class="box-title" font-size="12px" fill="#cbd5e1">Ephemeral NVMe</text>
        <text x="12" y="70" class="box-detail" fill="#94a3b8">Physically attached SSD</text>
        <text x="12" y="98" class="box-title" font-size="12px" fill="#cbd5e1">Ultra-Low Latency</text>
        <text x="12" y="116" class="box-detail" fill="#94a3b8">High random IOPS</text>
        <text x="12" y="144" class="box-title" font-size="12px" fill="#ef4444">&#9888; Non-Persistent</text>
        <text x="12" y="162" class="box-detail" fill="#94a3b8">Data is lost if instance is</text>
        <text x="12" y="180" class="box-detail" fill="#f87171">stopped or terminated</text>
      </g>

      <!-- 4. Networking & Security -->
      <g transform="translate(540, 52)">
        <rect width="160" height="205" rx="6" fill="#1e293b" stroke="#10b981" stroke-width="1.2" />
        <rect x="0" y="0" width="160" height="26" rx="6" fill="#047857" />
        <text x="80" y="18" text-anchor="middle" class="box-sub" fill="#ffffff">Networking & SG</text>
        <text x="12" y="52" class="box-title" font-size="12px" fill="#6ee7b7">Network ENI (eth0)</text>
        <text x="12" y="70" class="box-detail" fill="#94a3b8">Private IP: 10.0.1.25</text>
        <text x="12" y="98" class="box-title" font-size="12px" fill="#6ee7b7">Public IPv4 / EIP</text>
        <text x="12" y="116" class="box-detail" fill="#94a3b8">54.210.12.34</text>
        <text x="12" y="144" class="box-title" font-size="12px" fill="#6ee7b7">Security Group</text>
        <text x="12" y="162" class="box-detail" fill="#94a3b8">Stateful virtual firewall</text>
        <text x="12" y="180" class="box-detail" fill="#34d399">&#10003; Instance Profile IAM</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_alb() -> str:
    xml = svg_header(
        title="AWS Application Load Balancer (ALB) Routing Flow",
        category="AWS Cloud",
        subtitle="Layer 7 Content-Based Routing (Path & Host), SSL Offloading, and Target Groups",
        height=500,
    )
    xml += '''
  <g transform="translate(30, 80)">
    <!-- Clients -->
    <g transform="translate(0, 110)">
      <rect width="120" height="150" rx="8" fill="#1e293b" stroke="#64748b" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="60" y="28" text-anchor="middle" class="box-title" fill="#f8fafc">Clients</text>
      <text x="60" y="50" text-anchor="middle" class="box-detail" fill="#94a3b8">Browser / Mobile</text>
      <circle cx="60" cy="88" r="18" fill="#334155" />
      <text x="60" y="125" text-anchor="middle" class="box-sub" fill="#38bdf8">HTTP / HTTPS</text>
    </g>

    <!-- ALB Listener -->
    <g transform="translate(180, 80)">
      <rect width="210" height="210" rx="8" fill="#1e3a8a" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="210" height="30" rx="8" fill="#2563eb" />
      <text x="105" y="20" text-anchor="middle" class="box-title" fill="#ffffff">Application Load Balancer</text>
      <text x="105" y="52" text-anchor="middle" class="box-sub" fill="#bfdbfe">alb-prod-01 (Layer 7)</text>

      <g transform="translate(12, 68)">
        <rect width="186" height="40" rx="4" fill="#172554" stroke="#1d4ed8" stroke-width="1" />
        <text x="93" y="18" text-anchor="middle" class="box-sub" fill="#93c5fd">HTTPS Listener :443</text>
        <text x="93" y="32" text-anchor="middle" class="box-detail" fill="#cbd5e1">ACM SSL/TLS Offloading</text>
      </g>

      <!-- Rules Engine -->
      <g transform="translate(12, 118)">
        <rect width="186" height="75" rx="4" fill="#172554" stroke="#1d4ed8" stroke-width="1" />
        <text x="10" y="18" class="box-title" font-size="11px" fill="#fcd34d">&#9881; Rule Evaluation:</text>
        <text x="10" y="36" class="box-detail" fill="#93c5fd">IF path is /api/* &#8594; TG-API</text>
        <text x="10" y="52" class="box-detail" fill="#93c5fd">IF path is /* &#8594; TG-Web</text>
        <text x="10" y="68" class="box-detail" fill="#4ade80">&#10003; Target Health Checks</text>
      </g>
    </g>

    <!-- Target Groups on Right -->
    <!-- Target Group 1: API -->
    <g transform="translate(460, 20)">
      <rect width="320" height="150" rx="8" fill="#1a2e3b" stroke="#06b6d4" stroke-width="1.5" />
      <text x="15" y="24" class="box-title" fill="#67e8f9">Target Group: tg-api-backend (:8080)</text>
      <text x="15" y="42" class="box-sub" fill="#a5f3fc">Health Check: GET /api/health (200 OK)</text>

      <!-- Targets -->
      <g transform="translate(15, 55)">
        <rect width="135" height="80" rx="5" fill="#1e293b" stroke="#0891b2" stroke-width="1" />
        <text x="67" y="24" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">EC2 API - AZ-a</text>
        <text x="67" y="44" text-anchor="middle" class="box-detail" fill="#94a3b8">10.0.2.14:8080</text>
        <text x="67" y="65" text-anchor="middle" class="box-sub" fill="#4ade80">&#9679; Healthy</text>
      </g>
      <g transform="translate(165, 55)">
        <rect width="135" height="80" rx="5" fill="#1e293b" stroke="#0891b2" stroke-width="1" />
        <text x="67" y="24" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">EC2 API - AZ-b</text>
        <text x="67" y="44" text-anchor="middle" class="box-detail" fill="#94a3b8">10.0.3.22:8080</text>
        <text x="67" y="65" text-anchor="middle" class="box-sub" fill="#4ade80">&#9679; Healthy</text>
      </g>
    </g>

    <!-- Target Group 2: Web -->
    <g transform="translate(460, 195)">
      <rect width="320" height="150" rx="8" fill="#1e2238" stroke="#8b5cf6" stroke-width="1.5" />
      <text x="15" y="24" class="box-title" fill="#c084fc">Target Group: tg-web-frontend (:80)</text>
      <text x="15" y="42" class="box-sub" fill="#e9d5ff">Health Check: GET /index.html (200 OK)</text>

      <!-- Targets -->
      <g transform="translate(15, 55)">
        <rect width="135" height="80" rx="5" fill="#1e293b" stroke="#7c3aed" stroke-width="1" />
        <text x="67" y="24" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Web App - AZ-a</text>
        <text x="67" y="44" text-anchor="middle" class="box-detail" fill="#94a3b8">10.0.1.10:80</text>
        <text x="67" y="65" text-anchor="middle" class="box-sub" fill="#4ade80">&#9679; Healthy</text>
      </g>
      <g transform="translate(165, 55)">
        <rect width="135" height="80" rx="5" fill="#1e293b" stroke="#7c3aed" stroke-width="1" />
        <text x="67" y="24" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Web App - AZ-b</text>
        <text x="67" y="44" text-anchor="middle" class="box-detail" fill="#94a3b8">10.0.4.18:80</text>
        <text x="67" y="65" text-anchor="middle" class="box-sub" fill="#4ade80">&#9679; Healthy</text>
      </g>
    </g>

    <!-- Connecting Arrows -->
    <path d="M 120 185 L 180 185" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arrowBlue)" />
    <path d="M 390 140 L 460 95" stroke="#06b6d4" stroke-width="2" marker-end="url(#arrowCyan)" />
    <path d="M 390 230 L 460 270" stroke="#8b5cf6" stroke-width="2" marker-end="url(#arrowPurple)" />
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_auto_scaling() -> str:
    xml = svg_header(
        title="AWS Auto Scaling Group (ASG) Architecture",
        category="AWS Cloud",
        subtitle="Dynamic Elasticity: CloudWatch Alarms, Launch Templates, Scale-Out & Scale-In Lifecycle",
        height=500,
    )
    xml += '''
  <g transform="translate(30, 80)">
    <!-- CloudWatch Alarm on Left -->
    <g transform="translate(0, 50)">
      <rect width="210" height="260" rx="8" fill="#1f2430" stroke="#f59e0b" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="210" height="32" rx="8" fill="#b45309" />
      <text x="105" y="22" text-anchor="middle" class="box-title" fill="#ffffff">Amazon CloudWatch</text>

      <g transform="translate(15, 48)">
        <rect width="180" height="60" rx="5" fill="#141a24" stroke="#78350f" stroke-width="1" />
        <text x="10" y="22" class="box-title" font-size="11.5px" fill="#fbbf24">&#128200; Metric Monitor</text>
        <text x="10" y="40" class="box-detail" fill="#cbd5e1">CPUUtilization &gt; 70%</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Duration: 2 consecutive periods</text>
      </g>

      <g transform="translate(15, 120)">
        <rect width="180" height="60" rx="5" fill="#141a24" stroke="#78350f" stroke-width="1" />
        <text x="10" y="22" class="box-title" font-size="11.5px" fill="#ef4444">&#9888; Alarm Trigger</text>
        <text x="10" y="40" class="box-detail" fill="#fca5a5">State: ALARM (High Load)</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Dispatches Scaling Policy</text>
      </g>

      <g transform="translate(15, 192)">
        <rect width="180" height="50" rx="5" fill="#141a24" stroke="#78350f" stroke-width="1" />
        <text x="10" y="20" class="box-sub" fill="#38bdf8">Scale-In Condition</text>
        <text x="10" y="36" class="box-detail" fill="#cbd5e1">CPU &lt; 30% for 5 min &#8594; Terminate</text>
      </g>
    </g>

    <!-- ASG Controller (Center) -->
    <g transform="translate(250, 40)">
      <rect width="250" height="280" rx="8" fill="#1c253b" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="250" height="32" rx="8" fill="#1d4ed8" />
      <text x="125" y="22" text-anchor="middle" class="box-title" fill="#ffffff">Auto Scaling Group (ASG)</text>

      <g transform="translate(15, 48)">
        <rect width="220" height="65" rx="5" fill="#161e30" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11.5px" fill="#93c5fd">&#9881; Capacity Limits</text>
        <text x="10" y="38" class="box-detail" fill="#e2e8f0">&#8226; Min Instances: 2 (Availability)</text>
        <text x="10" y="52" class="box-detail" fill="#e2e8f0">&#8226; Desired: 4 | Max: 10 (Peak burst)</text>
      </g>

      <g transform="translate(15, 125)">
        <rect width="220" height="75" rx="5" fill="#161e30" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11.5px" fill="#93c5fd">&#128196; Launch Template</text>
        <text x="10" y="38" class="box-detail" fill="#cbd5e1">&#8226; AMI: ami-0c7217cdde317cfec</text>
        <text x="10" y="52" class="box-detail" fill="#cbd5e1">&#8226; Type: t3.micro | SG: sg-web</text>
        <text x="10" y="66" class="box-detail" fill="#cbd5e1">&#8226; UserData: auto-bootstrap script</text>
      </g>

      <g transform="translate(15, 212)">
        <rect width="220" height="52" rx="5" fill="#1e3a8a" stroke="#60a5fa" stroke-width="1" />
        <text x="110" y="20" text-anchor="middle" class="box-sub" fill="#ffffff">&#9878; Multi-AZ Rebalancing</text>
        <text x="110" y="36" text-anchor="middle" class="box-detail" fill="#bfdbfe">Balances equally across AZ-a & AZ-b</text>
      </g>
    </g>

    <!-- Scaled Fleet (Right) -->
    <g transform="translate(540, 20)">
      <rect width="240" height="320" rx="8" fill="#162032" stroke="#10b981" stroke-width="1.5" />
      <text x="120" y="24" text-anchor="middle" class="box-title" fill="#34d399">Dynamic Instance Fleet</text>

      <g transform="translate(15, 45)">
        <rect width="210" height="52" rx="5" fill="#1e293b" stroke="#059669" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#a7f3d0">EC2 Node 1 (AZ-a)</text>
        <text x="10" y="36" class="box-detail" fill="#94a3b8">10.0.1.12 | InService &#9679;</text>
      </g>

      <g transform="translate(15, 105)">
        <rect width="210" height="52" rx="5" fill="#1e293b" stroke="#059669" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#a7f3d0">EC2 Node 2 (AZ-b)</text>
        <text x="10" y="36" class="box-detail" fill="#94a3b8">10.0.2.19 | InService &#9679;</text>
      </g>

      <g transform="translate(15, 165)">
        <rect width="210" height="52" rx="5" fill="#1e293b" stroke="#34d399" stroke-width="1.5" stroke-dasharray="3,3" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#34d399">&#10024; EC2 Node 3 (Scaled Out)</text>
        <text x="10" y="36" class="box-detail" fill="#94a3b8">10.0.1.48 | Added under load</text>
      </g>

      <g transform="translate(15, 225)">
        <rect width="210" height="52" rx="5" fill="#1e293b" stroke="#34d399" stroke-width="1.5" stroke-dasharray="3,3" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#34d399">&#10024; EC2 Node 4 (Scaled Out)</text>
        <text x="10" y="36" class="box-detail" fill="#94a3b8">10.0.2.82 | Added under load</text>
      </g>
    </g>

    <!-- Connectors -->
    <path d="M 210 180 L 250 180" stroke="#fbbf24" stroke-width="2.5" marker-end="url(#arrowAmber)" />
    <path d="M 500 180 L 540 180" stroke="#34d399" stroke-width="2.5" marker-end="url(#arrowGreen)" />
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_iam_role_flow() -> str:
    xml = svg_header(
        title="AWS IAM Role Assumption & Temporary Security Credentials Flow",
        category="AWS Cloud",
        subtitle="Secure, Credential-Free Access via AWS STS (Security Token Service) & Instance Profiles",
        height=500,
    )
    xml += '''
  <g transform="translate(30, 80)">
    <!-- 1. EC2 Instance -->
    <g transform="translate(0, 110)">
      <rect width="180" height="170" rx="8" fill="#1a253a" stroke="#38bdf8" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="180" height="28" rx="8" fill="#0284c7" />
      <text x="90" y="18" text-anchor="middle" class="box-title" fill="#ffffff">EC2 Instance</text>
      <text x="90" y="48" text-anchor="middle" class="box-sub" fill="#e0f2fe">Instance Profile Attached</text>
      
      <g transform="translate(10, 60)">
        <rect width="160" height="50" rx="4" fill="#0f172a" stroke="#1e293b" stroke-width="1" />
        <text x="8" y="18" class="box-detail" fill="#94a3b8">Calls Instance Metadata:</text>
        <text x="8" y="32" class="box-sub" fill="#38bdf8" font-size="9.5px">169.254.169.254/latest/meta-data</text>
      </g>
      <text x="90" y="132" text-anchor="middle" class="box-detail" fill="#a5f3fc">&#10003; Zero long-term keys stored</text>
      <text x="90" y="148" text-anchor="middle" class="box-detail" fill="#a5f3fc">&#10003; Automatic credential rotation</text>
    </g>

    <!-- 2. AWS STS & IAM Role (Center) -->
    <g transform="translate(240, 20)">
      <rect width="280" height="340" rx="8" fill="#241b3d" stroke="#8b5cf6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="280" height="32" rx="8" fill="#6d28d9" />
      <text x="140" y="22" text-anchor="middle" class="box-title" fill="#ffffff">AWS Security Token Service (STS)</text>

      <!-- Trust Policy -->
      <g transform="translate(15, 45)">
        <rect width="250" height="85" rx="5" fill="#19132d" stroke="#581c87" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11.5px" fill="#c084fc">1. Trust Policy (Who can assume?)</text>
        <text x="10" y="36" class="box-detail" fill="#e9d5ff">Principal: "Service": "ec2.amazonaws.com"</text>
        <text x="10" y="52" class="box-detail" fill="#e9d5ff">Action: "sts:AssumeRole"</text>
        <text x="10" y="68" class="box-sub" fill="#34d399">&#10003; Trust verified for EC2 service</text>
      </g>

      <!-- Token Generator -->
      <g transform="translate(15, 140)">
        <rect width="250" height="85" rx="5" fill="#19132d" stroke="#581c87" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11.5px" fill="#c084fc">2. Temporary Credentials Issued</text>
        <text x="10" y="36" class="box-detail" fill="#e9d5ff">&#8226; Access Key ID: ASIA48X92KLP1...</text>
        <text x="10" y="50" class="box-detail" fill="#e9d5ff">&#8226; Secret Access Key: wJalrXUtn...</text>
        <text x="10" y="64" class="box-detail" fill="#e9d5ff">&#8226; Session Token (Valid: 1 Hour)</text>
      </g>

      <!-- Permissions Policy -->
      <g transform="translate(15, 235)">
        <rect width="250" height="90" rx="5" fill="#19132d" stroke="#581c87" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11.5px" fill="#c084fc">3. Permissions Policy (What is allowed?)</text>
        <text x="10" y="36" class="box-detail" fill="#e9d5ff">Effect: Allow</text>
        <text x="10" y="50" class="box-detail" fill="#e9d5ff">Action: ["s3:GetObject", "s3:PutObject"]</text>
        <text x="10" y="66" class="box-detail" fill="#e9d5ff">Resource: "arn:aws:s3:::company-bucket/*"</text>
      </g>
    </g>

    <!-- 3. Target S3 Bucket (Right) -->
    <g transform="translate(580, 110)">
      <rect width="180" height="170" rx="8" fill="#1f2a24" stroke="#10b981" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect x="0" y="0" width="180" height="28" rx="8" fill="#047857" />
      <text x="90" y="18" text-anchor="middle" class="box-title" fill="#ffffff">Amazon S3</text>
      <text x="90" y="48" text-anchor="middle" class="box-sub" fill="#a7f3d0">arn:aws:s3:::company-bucket</text>

      <g transform="translate(10, 60)">
        <rect width="160" height="50" rx="4" fill="#0d1f17" stroke="#065f46" stroke-width="1" />
        <text x="8" y="18" class="box-detail" fill="#6ee7b7">&#128272; Evaluates Token</text>
        <text x="8" y="32" class="box-detail" fill="#cbd5e1">Confirms policy allows action</text>
      </g>
      <text x="90" y="132" text-anchor="middle" class="box-detail" fill="#a7f3d0">&#10003; Secure object read/write</text>
      <text x="90" y="148" text-anchor="middle" class="box-sub" fill="#34d399">HTTP 200 OK</text>
    </g>

    <!-- Connectors -->
    <path d="M 180 180 L 240 180" stroke="#8b5cf6" stroke-width="2.5" marker-end="url(#arrowPurple)" />
    <path d="M 520 180 L 580 180" stroke="#10b981" stroke-width="2.5" marker-end="url(#arrowGreen)" />
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_s3_architecture() -> str:
    xml = svg_header(
        title="Amazon S3 Object Storage & Lifecycle Architecture",
        category="AWS Cloud",
        subtitle="Global Flat Namespace, Storage Tiers, Server-Side Encryption, and Lifecycle Transitions",
        height=500,
    )
    xml += '''
  <g transform="translate(40, 80)">
    <!-- Bucket Boundary -->
    <rect width="760" height="385" rx="10" fill="#132328" stroke="#10b981" stroke-width="1.8" />
    <text x="20" y="26" class="box-title" fill="#6ee7b7">S3 Bucket: s3://production-enterprise-data-store (Region: us-east-1)</text>

    <!-- Anatomy of an S3 Object (Top) -->
    <g transform="translate(20, 42)">
      <rect width="720" height="85" rx="6" fill="#182c30" stroke="#059669" stroke-width="1.2" />
      <text x="15" y="20" class="box-title" font-size="12px" fill="#a7f3d0">&#128451; S3 Object Anatomy (Key-Value Model)</text>
      
      <g transform="translate(15, 30)">
        <rect width="160" height="42" rx="4" fill="#0f2022" stroke="#047857" stroke-width="1" />
        <text x="10" y="18" class="box-title" font-size="11px" fill="#ffffff">Key (Name / Prefix)</text>
        <text x="10" y="32" class="box-sub" fill="#6ee7b7">uploads/2026/report.pdf</text>
      </g>
      <g transform="translate(190, 30)">
        <rect width="160" height="42" rx="4" fill="#0f2022" stroke="#047857" stroke-width="1" />
        <text x="10" y="18" class="box-title" font-size="11px" fill="#ffffff">Value (Data Payload)</text>
        <text x="10" y="32" class="box-sub" fill="#6ee7b7">0 Bytes to 5 Terabytes</text>
      </g>
      <g transform="translate(365, 30)">
        <rect width="160" height="42" rx="4" fill="#0f2022" stroke="#047857" stroke-width="1" />
        <text x="10" y="18" class="box-title" font-size="11px" fill="#ffffff">Metadata & Headers</text>
        <text x="10" y="32" class="box-sub" fill="#6ee7b7">Content-Type, Custom Tags</text>
      </g>
      <g transform="translate(540, 30)">
        <rect width="165" height="42" rx="4" fill="#0f2022" stroke="#047857" stroke-width="1" />
        <text x="10" y="18" class="box-title" font-size="11px" fill="#ffffff">Security & Versioning</text>
        <text x="10" y="32" class="box-sub" fill="#6ee7b7">SSE-KMS, Version ID</text>
      </g>
    </g>

    <!-- Storage Classes & Lifecycle Transitions (Bottom) -->
    <g transform="translate(20, 140)">
      <text x="0" y="18" class="box-title" font-size="12px" fill="#e2e8f0">&#9203; Automated Storage Lifecycle Cost Optimization Workflow:</text>

      <!-- Tier 1: Standard -->
      <g transform="translate(0, 30)">
        <rect width="130" height="185" rx="6" fill="#1e293b" stroke="#3b82f6" stroke-width="1.2" />
        <rect x="0" y="0" width="130" height="24" rx="6" fill="#1d4ed8" />
        <text x="65" y="16" text-anchor="middle" class="box-sub" fill="#ffffff">S3 Standard</text>
        <text x="10" y="44" class="box-title" font-size="11px" fill="#93c5fd">Active Data</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">Frequently accessed</text>
        <text x="10" y="85" class="box-title" font-size="11px" fill="#93c5fd">Durability</text>
        <text x="10" y="100" class="box-detail" fill="#cbd5e1">99.999999999%</text>
        <text x="10" y="112" class="box-detail" fill="#4ade80">(11 9's Multi-AZ)</text>
        <text x="10" y="140" class="box-sub" fill="#f59e0b">Day 0 &#8594; Day 30</text>
        <text x="10" y="160" class="box-detail" fill="#94a3b8">Highest storage fee</text>
      </g>

      <!-- Tier 2: Intelligent Tiering -->
      <g transform="translate(148, 30)">
        <rect width="130" height="185" rx="6" fill="#1e293b" stroke="#06b6d4" stroke-width="1.2" />
        <rect x="0" y="0" width="130" height="24" rx="6" fill="#0891b2" />
        <text x="65" y="16" text-anchor="middle" class="box-sub" fill="#ffffff">Intelligent-Tier</text>
        <text x="10" y="44" class="box-title" font-size="11px" fill="#67e8f9">Automatic AI</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">Moves based on usage</text>
        <text x="10" y="85" class="box-title" font-size="11px" fill="#67e8f9">No Retrieval Fee</text>
        <text x="10" y="100" class="box-detail" fill="#cbd5e1">Ideal for unknown</text>
        <text x="10" y="112" class="box-detail" fill="#cbd5e1">access patterns</text>
        <text x="10" y="140" class="box-sub" fill="#f59e0b">Auto-evaluates</text>
        <text x="10" y="160" class="box-detail" fill="#4ade80">Saves up to 40%</text>
      </g>

      <!-- Tier 3: Standard-IA -->
      <g transform="translate(296, 30)">
        <rect width="130" height="185" rx="6" fill="#1e293b" stroke="#f59e0b" stroke-width="1.2" />
        <rect x="0" y="0" width="130" height="24" rx="6" fill="#d97706" />
        <text x="65" y="16" text-anchor="middle" class="box-sub" fill="#ffffff">Standard-IA</text>
        <text x="10" y="44" class="box-title" font-size="11px" fill="#fde68a">Infrequent Access</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">Millisecond retrieval</text>
        <text x="10" y="85" class="box-title" font-size="11px" fill="#fde68a">Cost Model</text>
        <text x="10" y="100" class="box-detail" fill="#cbd5e1">Lower storage price</text>
        <text x="10" y="112" class="box-detail" fill="#cbd5e1">+ per-GB retrieval fee</text>
        <text x="10" y="140" class="box-sub" fill="#f59e0b">After Day 30</text>
        <text x="10" y="160" class="box-detail" fill="#4ade80">Backup archives</text>
      </g>

      <!-- Tier 4: Glacier Flexible -->
      <g transform="translate(444, 30)">
        <rect width="130" height="185" rx="6" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.2" />
        <rect x="0" y="0" width="130" height="24" rx="6" fill="#7c3aed" />
        <text x="65" y="16" text-anchor="middle" class="box-sub" fill="#ffffff">S3 Glacier</text>
        <text x="10" y="44" class="box-title" font-size="11px" fill="#ddd6fe">Cold Storage</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">Retrieval: Minutes to</text>
        <text x="10" y="72" class="box-detail" fill="#cbd5e1">several hours</text>
        <text x="10" y="95" class="box-title" font-size="11px" fill="#ddd6fe">Low Cost</text>
        <text x="10" y="110" class="box-detail" fill="#cbd5e1">Up to 68% cheaper</text>
        <text x="10" y="140" class="box-sub" fill="#f59e0b">After Day 90</text>
        <text x="10" y="160" class="box-detail" fill="#4ade80">Compliance data</text>
      </g>

      <!-- Tier 5: Glacier Deep Archive -->
      <g transform="translate(592, 30)">
        <rect width="128" height="185" rx="6" fill="#1e293b" stroke="#64748b" stroke-width="1.2" />
        <rect x="0" y="0" width="128" height="24" rx="6" fill="#475569" />
        <text x="64" y="16" text-anchor="middle" class="box-sub" fill="#ffffff">Deep Archive</text>
        <text x="10" y="44" class="box-title" font-size="11px" fill="#cbd5e1">Lowest Cost Tier</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">~$1 per TB / month</text>
        <text x="10" y="85" class="box-title" font-size="11px" fill="#cbd5e1">Retrieval Time</text>
        <text x="10" y="100" class="box-detail" fill="#cbd5e1">12 hours standard</text>
        <text x="10" y="112" class="box-detail" fill="#cbd5e1">Long-term retention</text>
        <text x="10" y="140" class="box-sub" fill="#f59e0b">After Day 365</text>
        <text x="10" y="160" class="box-detail" fill="#4ade80">7-10 yr compliance</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_aws_security_group_nacl() -> str:
    xml = svg_header(
        title="AWS Security Groups vs Network ACLs (NACL) Architecture",
        category="AWS Cloud",
        subtitle="Two-Layer Defense-in-Depth: Stateless Subnet Firewalls vs Stateful Instance Firewalls",
        height=500,
    )
    xml += '''
  <g transform="translate(30, 80)">
    <!-- Layer 1: Subnet Boundary (NACL) -->
    <rect width="780" height="390" rx="10" fill="#151b29" stroke="#06b6d4" stroke-width="1.8" />
    <text x="20" y="24" class="box-title" fill="#67e8f9">Subnet Boundary: Evaluated by Network ACL (NACL)</text>

    <!-- NACL Table Box (Left) -->
    <g transform="translate(20, 42)">
      <rect width="360" height="325" rx="8" fill="#132338" stroke="#0891b2" stroke-width="1.5" filter="url(#boxShadow)" />
      <path d="M 0 8 Q 0 0 8 0 L 352 0 Q 360 0 360 8 L 360 36 L 0 36 Z" fill="#0e7490" />
      <text x="180" y="24" text-anchor="middle" class="box-title" fill="#ffffff">NETWORK ACL (Stateless)</text>

      <g transform="translate(15, 48)">
        <text x="0" y="16" class="box-title" font-size="12px" fill="#a5f3fc">&#9889; Key Characteristics:</text>
        <text x="0" y="34" class="box-detail" fill="#e2e8f0">&#8226; Operates at the <tspan fill="#38bdf8" font-weight="700">Subnet boundary level</tspan></text>
        <text x="0" y="50" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#fca5a5" font-weight="700">STATELESS</tspan>: Inbound & outbound evaluated separately</text>
        <text x="0" y="66" class="box-detail" fill="#e2e8f0">&#8226; Supports both <tspan fill="#4ade80">ALLOW</tspan> and <tspan fill="#f87171">DENY</tspan> rules explicitly</text>
        <text x="0" y="82" class="box-detail" fill="#e2e8f0">&#8226; Rules evaluated sequentially by lowest rule number</text>
      </g>

      <!-- Rule Table Visual -->
      <g transform="translate(15, 145)">
        <rect width="330" height="155" rx="5" fill="#0e1726" stroke="#155e75" stroke-width="1" />
        <text x="10" y="20" class="box-sub" fill="#67e8f9">NACL Rule Table Example:</text>
        <text x="10" y="40" class="box-sub" font-size="10px" fill="#cbd5e1">Rule # | Type | Port | Source | Action</text>
        <path d="M 10 46 L 320 46" stroke="#1e293b" stroke-width="1" />
        <text x="10" y="64" class="box-sub" font-size="10px" fill="#4ade80">100 | HTTP | 80 | 0.0.0.0/0 | ALLOW</text>
        <text x="10" y="80" class="box-sub" font-size="10px" fill="#4ade80">110 | HTTPS | 443 | 0.0.0.0/0 | ALLOW</text>
        <text x="10" y="96" class="box-sub" font-size="10px" fill="#f87171">120 | ALL | ALL | 198.51.100.0/24 | DENY (Blacklist)</text>
        <text x="10" y="112" class="box-sub" font-size="10px" fill="#4ade80">130 | Ephemeral | 1024-65535 | 0.0.0.0/0 | ALLOW (Outbound)</text>
        <text x="10" y="132" class="box-sub" font-size="10px" fill="#f87171">* | ALL | ALL | 0.0.0.0/0 | DENY (Default Catch-all)</text>
      </g>
    </g>

    <!-- Security Group Box (Right) -->
    <g transform="translate(400, 42)">
      <rect width="360" height="325" rx="8" fill="#182033" stroke="#2563eb" stroke-width="1.5" filter="url(#boxShadow)" />
      <path d="M 0 8 Q 0 0 8 0 L 352 0 Q 360 0 360 8 L 360 36 L 0 36 Z" fill="#1d4ed8" />
      <text x="180" y="24" text-anchor="middle" class="box-title" fill="#ffffff">SECURITY GROUP (Stateful)</text>

      <g transform="translate(15, 48)">
        <text x="0" y="16" class="box-title" font-size="12px" fill="#93c5fd">&#9889; Key Characteristics:</text>
        <text x="0" y="34" class="box-detail" fill="#e2e8f0">&#8226; Operates at the <tspan fill="#60a5fa" font-weight="700">Instance / ENI level</tspan></text>
        <text x="0" y="50" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#4ade80" font-weight="700">STATEFUL</tspan>: Return traffic automatically permitted</text>
        <text x="0" y="66" class="box-detail" fill="#e2e8f0">&#8226; Supports <tspan fill="#4ade80">ALLOW rules only</tspan> (Implicit deny all else)</text>
        <text x="0" y="82" class="box-detail" fill="#e2e8f0">&#8226; All rules evaluated before deciding to allow traffic</text>
      </g>

      <!-- SG Rule Table Visual -->
      <g transform="translate(15, 145)">
        <rect width="330" height="155" rx="5" fill="#0e1726" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="20" class="box-sub" fill="#93c5fd">Security Group Ruleset:</text>
        <text x="10" y="40" class="box-sub" font-size="10px" fill="#cbd5e1">Protocol | Port | Source | Description</text>
        <path d="M 10 46 L 320 46" stroke="#1e293b" stroke-width="1" />
        <text x="10" y="64" class="box-sub" font-size="10px" fill="#4ade80">TCP | 80 (HTTP) | 0.0.0.0/0 | Public web traffic</text>
        <text x="10" y="80" class="box-sub" font-size="10px" fill="#4ade80">TCP | 443 (HTTPS) | 0.0.0.0/0 | Secure web traffic</text>
        <text x="10" y="96" class="box-sub" font-size="10px" fill="#4ade80">TCP | 22 (SSH) | 203.0.113.5/32 | Admin Bastion only</text>
        <text x="10" y="118" class="box-detail" fill="#94a3b8">&#10003; Return response traffic automatically bypasses</text>
        <text x="10" y="132" class="box-detail" fill="#94a3b8">outbound filter due to stateful connection tracking.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def build_all_aws_diagrams(output_dir: str) -> List[Tuple[str, str]]:
    """Build and write all 10 AWS SVG diagrams to disk."""
    os.makedirs(output_dir, exist_ok=True)
    diagrams = [
        ("aws_vpc_architecture.svg", generate_aws_vpc_architecture()),
        ("aws_subnets_public_private.svg", generate_aws_subnets_public_private()),
        ("aws_internet_gateway.svg", generate_aws_internet_gateway()),
        ("aws_nat_gateway.svg", generate_aws_nat_gateway()),
        ("aws_ec2_architecture.svg", generate_aws_ec2_architecture()),
        ("aws_alb.svg", generate_aws_alb()),
        ("aws_auto_scaling.svg", generate_aws_auto_scaling()),
        ("aws_iam_role_flow.svg", generate_aws_iam_role_flow()),
        ("aws_s3_architecture.svg", generate_aws_s3_architecture()),
        ("aws_security_group_nacl.svg", generate_aws_security_group_nacl()),
    ]
    results = []
    for filename, content in diagrams:
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        results.append((filename, filepath))
    return results
