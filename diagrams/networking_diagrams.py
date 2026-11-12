"""
Computer Networking Architecture SVG Diagrams Generator for AI Cloud & IT Support Assistant.
Produces 8 accurate, professional, dark-themed SVG diagrams for Computer Networking:
1. net_osi_model.svg - 7-Layer OSI Reference Model
2. net_tcp_ip_model.svg - TCP/IP 4-Layer vs OSI Model Mapping
3. net_dns_resolution.svg - Recursive DNS Resolution Process
4. net_tcp_handshake.svg - TCP 3-Way Handshake (SYN, SYN-ACK, ACK)
5. net_public_vs_private.svg - Public vs Private IP Addressing (RFC 1918)
6. net_subnetting_architecture.svg - Subnetting & CIDR Address Allocation
7. net_nat_architecture.svg - Network Address Translation (NAT / PAT)
8. net_vpn_connectivity.svg - Site-to-Site & Remote Access VPN Tunnels
"""

import os
from typing import List, Tuple
from .generate_diagrams import svg_header, svg_footer


def generate_net_osi_model() -> str:
    xml = svg_header(
        title="OSI 7-Layer Reference Model & Protocol Data Units",
        category="Computer Networking",
        subtitle="Layer Functions, Common Protocols, and Encapsulation PDUs (Data &#8594; Bits)",
        height=520,
    )
    xml += '''
  <!-- Main 7 Layers Stack -->
  <g transform="translate(30, 75)">
    <!-- Layer 7: Application -->
    <g transform="translate(0, 0)">
      <rect width="780" height="42" rx="6" fill="#1e1b2e" stroke="#c084fc" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#6d28d9" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 7</text>
      <text x="130" y="20" class="box-title" fill="#e9d5ff">APPLICATION LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">End-user interface &amp; network APIs</text>
      <text x="370" y="26" class="box-sub" fill="#38bdf8">HTTP, HTTPS, DNS, SSH, FTP, SMTP, DHCP</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#3b0764" stroke="#a855f7" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#f3e8ff">Data</text>
    </g>

    <!-- Layer 6: Presentation -->
    <g transform="translate(0, 48)">
      <rect width="780" height="42" rx="6" fill="#1b2032" stroke="#818cf8" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#4338ca" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 6</text>
      <text x="130" y="20" class="box-title" fill="#c7d2fe">PRESENTATION LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">Data translation, encryption &amp; compression</text>
      <text x="370" y="26" class="box-sub" fill="#38bdf8">TLS/SSL, JSON, XML, ASCII, JPEG, GZIP</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#1e1b4b" stroke="#6366f1" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#e0e7ff">Data</text>
    </g>

    <!-- Layer 5: Session -->
    <g transform="translate(0, 96)">
      <rect width="780" height="42" rx="6" fill="#142138" stroke="#38bdf8" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#0284c7" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 5</text>
      <text x="130" y="20" class="box-title" fill="#bae6fd">SESSION LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">Dialog control, auth tokens &amp; session checkpoints</text>
      <text x="370" y="26" class="box-sub" fill="#38bdf8">RPC, NetBIOS, PPTP, Sockets, Session IDs</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#0c4a6e" stroke="#0ea5e9" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#e0f2fe">Data</text>
    </g>

    <!-- Layer 4: Transport -->
    <g transform="translate(0, 144)">
      <rect width="780" height="42" rx="6" fill="#132a22" stroke="#34d399" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#047857" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 4</text>
      <text x="130" y="20" class="box-title" fill="#a7f3d0">TRANSPORT LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">End-to-end reliability, flow control &amp; ports</text>
      <text x="370" y="26" class="box-sub" fill="#4ade80">TCP (Reliable), UDP (Fast), SCTP, Ports 1-65535</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#064e3b" stroke="#10b981" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#d1fae5">Segment / UDP</text>
    </g>

    <!-- Layer 3: Network -->
    <g transform="translate(0, 192)">
      <rect width="780" height="42" rx="6" fill="#2d2218" stroke="#fbbf24" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#b45309" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 3</text>
      <text x="130" y="20" class="box-title" fill="#fde68a">NETWORK LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">Logical IP addressing &amp; packet path routing</text>
      <text x="370" y="26" class="box-sub" fill="#fbbf24">IPv4, IPv6, ICMP, IPsec, OSPF, BGP, Routers</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#451a03" stroke="#f59e0b" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#fef3c7">Packet</text>
    </g>

    <!-- Layer 2: Data Link -->
    <g transform="translate(0, 240)">
      <rect width="780" height="42" rx="6" fill="#132431" stroke="#22d3ee" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#0e7490" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 2</text>
      <text x="130" y="20" class="box-title" fill="#a5f3fc">DATA LINK LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">Physical addressing (MAC) &amp; hop-to-hop framing</text>
      <text x="370" y="26" class="box-sub" fill="#22d3ee">Ethernet (802.3), Wi-Fi (802.11), VLAN (802.1Q), Switches</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#164e63" stroke="#06b6d4" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#cffafe">Frame</text>
    </g>

    <!-- Layer 1: Physical -->
    <g transform="translate(0, 288)">
      <rect width="780" height="42" rx="6" fill="#242b3d" stroke="#94a3b8" stroke-width="1.2" filter="url(#boxShadow)" />
      <rect width="110" height="42" rx="6" fill="#475569" />
      <text x="55" y="26" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Layer 1</text>
      <text x="130" y="20" class="box-title" fill="#e2e8f0">PHYSICAL LAYER</text>
      <text x="130" y="34" class="box-sub" font-size="10px" fill="#94a3b8">Raw transmission of electrical/optical signals</text>
      <text x="370" y="26" class="box-sub" fill="#cbd5e1">RJ-45 Cat6, Fiber Optic, Radio Frequencies, Hubs</text>
      <rect x="670" y="8" width="95" height="26" rx="4" fill="#1e293b" stroke="#64748b" stroke-width="1" />
      <text x="717" y="25" text-anchor="middle" class="box-sub" font-size="11px" fill="#e2e8f0">Bits (0 / 1)</text>
    </g>

    <!-- Encapsulation / Decapsulation Flow Indicator -->
    <g transform="translate(0, 345)">
      <rect width="780" height="85" rx="8" fill="#141824" stroke="#06b6d4" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#22d3ee">&#8645; Encapsulation (Sender) vs Decapsulation (Receiver):</text>
      <text x="20" y="42" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Sending Data (Top-Down):</tspan> Each layer adds its protocol header: Application Data &#8594; + TCP Port &#8594; + IP Addresses &#8594; + MAC Frame &#8594; Bits onto Wire.</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Receiving Data (Bottom-Up):</tspan> Each layer strips its header, validates checksum, and hands the payload to the higher layer protocol.</text>
      <text x="20" y="76" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#f59e0b" font-weight="700">Hardware Level:</tspan> Switches operate at Layer 2 (MAC tables); Routers operate at Layer 3 (IP routing tables); Firewalls inspect up to Layer 7.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_tcp_ip_model() -> str:
    xml = svg_header(
        title="TCP/IP 4-Layer DoD Architecture vs OSI Model",
        category="Computer Networking",
        subtitle="Layer Mapping, Protocol Stack, and Packet Header Encapsulation",
        height=520,
    )
    xml += '''
  <!-- Comparison Canvas -->
  <g transform="translate(30, 75)">
    <!-- OSI Column Header -->
    <text x="140" y="20" text-anchor="middle" class="box-title" fill="#93c5fd">OSI 7-LAYER MODEL</text>
    <!-- TCP/IP Column Header -->
    <text x="420" y="20" text-anchor="middle" class="box-title" fill="#67e8f9">TCP/IP 4-LAYER MODEL</text>
    <!-- Protocols Column Header -->
    <text x="680" y="20" text-anchor="middle" class="box-title" fill="#a78bfa">PROTOCOLS / PDUs</text>

    <!-- Application Layer (OSI 7, 6, 5 mapped to TCP/IP 4) -->
    <g transform="translate(0, 35)">
      <!-- OSI Box 7, 6, 5 -->
      <rect x="20" y="0" width="240" height="96" rx="6" fill="#1e1b2e" stroke="#a855f7" stroke-width="1.2" />
      <text x="140" y="24" text-anchor="middle" class="box-sub" fill="#e9d5ff">7. Application</text>
      <text x="140" y="48" text-anchor="middle" class="box-sub" fill="#c084fc">6. Presentation</text>
      <text x="140" y="72" text-anchor="middle" class="box-sub" fill="#a855f7">5. Session</text>

      <!-- Arrow -->
      <path d="M 265 48 L 295 48" stroke="#a855f7" stroke-width="1.5" marker-end="url(#arrowPurple)" />

      <!-- TCP/IP Application Box -->
      <rect x="300" y="0" width="240" height="96" rx="6" fill="#2e1065" stroke="#c084fc" stroke-width="1.8" filter="url(#boxShadow)" />
      <text x="420" y="42" text-anchor="middle" class="box-title" fill="#ffffff">1. APPLICATION</text>
      <text x="420" y="60" text-anchor="middle" class="box-sub" fill="#e9d5ff">User APIs &amp; Formats</text>

      <!-- Protocols Box -->
      <rect x="560" y="0" width="220" height="96" rx="6" fill="#141824" stroke="#4c1d95" stroke-width="1" />
      <text x="575" y="28" class="box-sub" fill="#c084fc">HTTP, HTTPS, SSH, DNS,</text>
      <text x="575" y="48" class="box-sub" fill="#c084fc">FTP, SMTP, TLS, JSON</text>
      <text x="575" y="74" class="box-detail" fill="#94a3b8">PDU: <tspan fill="#e9d5ff" font-weight="700">Application Data</tspan></text>
    </g>

    <!-- Transport Layer (OSI 4 to TCP/IP 3) -->
    <g transform="translate(0, 140)">
      <!-- OSI Box 4 -->
      <rect x="20" y="0" width="240" height="54" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.2" />
      <text x="140" y="32" text-anchor="middle" class="box-sub" fill="#6ee7b7">4. Transport</text>

      <!-- Arrow -->
      <path d="M 265 27 L 295 27" stroke="#10b981" stroke-width="1.5" marker-end="url(#arrowGreen)" />

      <!-- TCP/IP Transport Box -->
      <rect x="300" y="0" width="240" height="54" rx="6" fill="#064e3b" stroke="#34d399" stroke-width="1.8" filter="url(#boxShadow)" />
      <text x="420" y="24" text-anchor="middle" class="box-title" fill="#ffffff">2. TRANSPORT</text>
      <text x="420" y="40" text-anchor="middle" class="box-sub" fill="#a7f3d0">Host-to-Host Communication</text>

      <!-- Protocols Box -->
      <rect x="560" y="0" width="220" height="54" rx="6" fill="#141824" stroke="#047857" stroke-width="1" />
      <text x="575" y="22" class="box-sub" fill="#34d399">TCP (Segments), UDP (Datagrams)</text>
      <text x="575" y="40" class="box-detail" fill="#94a3b8">PDU: <tspan fill="#34d399" font-weight="700">TCP Segment / UDP Datagram</tspan></text>
    </g>

    <!-- Internet Layer (OSI 3 to TCP/IP 2) -->
    <g transform="translate(0, 204)">
      <!-- OSI Box 3 -->
      <rect x="20" y="0" width="240" height="54" rx="6" fill="#2d2218" stroke="#f59e0b" stroke-width="1.2" />
      <text x="140" y="32" text-anchor="middle" class="box-sub" fill="#fde68a">3. Network</text>

      <!-- Arrow -->
      <path d="M 265 27 L 295 27" stroke="#f59e0b" stroke-width="1.5" marker-end="url(#arrowAmber)" />

      <!-- TCP/IP Internet Box -->
      <rect x="300" y="0" width="240" height="54" rx="6" fill="#78350f" stroke="#fbbf24" stroke-width="1.8" filter="url(#boxShadow)" />
      <text x="420" y="24" text-anchor="middle" class="box-title" fill="#ffffff">3. INTERNET</text>
      <text x="420" y="40" text-anchor="middle" class="box-sub" fill="#fde68a">Logical Addressing &amp; Routing</text>

      <!-- Protocols Box -->
      <rect x="560" y="0" width="220" height="54" rx="6" fill="#141824" stroke="#b45309" stroke-width="1" />
      <text x="575" y="22" class="box-sub" fill="#fbbf24">IPv4, IPv6, ICMP, ARP, IPsec</text>
      <text x="575" y="40" class="box-detail" fill="#94a3b8">PDU: <tspan fill="#fbbf24" font-weight="700">IP Packet</tspan></text>
    </g>

    <!-- Network Access / Link Layer (OSI 2, 1 to TCP/IP 1) -->
    <g transform="translate(0, 268)">
      <!-- OSI Box 2, 1 -->
      <rect x="20" y="0" width="240" height="70" rx="6" fill="#132431" stroke="#06b6d4" stroke-width="1.2" />
      <text x="140" y="26" text-anchor="middle" class="box-sub" fill="#67e8f9">2. Data Link</text>
      <text x="140" y="52" text-anchor="middle" class="box-sub" fill="#22d3ee">1. Physical</text>

      <!-- Arrow -->
      <path d="M 265 35 L 295 35" stroke="#06b6d4" stroke-width="1.5" marker-end="url(#arrowCyan)" />

      <!-- TCP/IP Link Box -->
      <rect x="300" y="0" width="240" height="70" rx="6" fill="#164e63" stroke="#22d3ee" stroke-width="1.8" filter="url(#boxShadow)" />
      <text x="420" y="30" text-anchor="middle" class="box-title" fill="#ffffff">4. NETWORK ACCESS</text>
      <text x="420" y="48" text-anchor="middle" class="box-sub" fill="#a5f3fc">Link &amp; Physical Hardware</text>

      <!-- Protocols Box -->
      <rect x="560" y="0" width="220" height="70" rx="6" fill="#141824" stroke="#0e7490" stroke-width="1" />
      <text x="575" y="24" class="box-sub" fill="#22d3ee">Ethernet (802.3), Wi-Fi (802.11),</text>
      <text x="575" y="42" class="box-sub" fill="#22d3ee">Fiber, MAC addressing</text>
      <text x="575" y="60" class="box-detail" fill="#94a3b8">PDU: <tspan fill="#22d3ee" font-weight="700">Ethernet Frame / Bits</tspan></text>
    </g>

    <!-- Encapsulation Header Strip at Bottom -->
    <g transform="translate(20, 350)">
      <rect width="760" height="80" rx="6" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="20" class="box-title" fill="#60a5fa">Packet Encapsulation on Wire:</text>
      <g transform="translate(20, 32)">
        <rect x="0" y="0" width="130" height="34" rx="4" fill="#0e7490" stroke="#22d3ee" stroke-width="1" />
        <text x="65" y="22" text-anchor="middle" class="box-sub" fill="#cffafe">Ethernet Hdr</text>

        <rect x="135" y="0" width="130" height="34" rx="4" fill="#78350f" stroke="#fbbf24" stroke-width="1" />
        <text x="200" y="22" text-anchor="middle" class="box-sub" fill="#fef3c7">IP Header</text>

        <rect x="270" y="0" width="130" height="34" rx="4" fill="#064e3b" stroke="#34d399" stroke-width="1" />
        <text x="335" y="22" text-anchor="middle" class="box-sub" fill="#d1fae5">TCP Header</text>

        <rect x="405" y="0" width="220" height="34" rx="4" fill="#2e1065" stroke="#c084fc" stroke-width="1" />
        <text x="515" y="22" text-anchor="middle" class="box-sub" fill="#f3e8ff">Payload / Application Data</text>

        <rect x="630" y="0" width="90" height="34" rx="4" fill="#334155" stroke="#94a3b8" stroke-width="1" />
        <text x="675" y="22" text-anchor="middle" class="box-sub" fill="#cbd5e1">FCS Trailer</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_dns_resolution() -> str:
    xml = svg_header(
        title="Recursive DNS Resolution Flow",
        category="Computer Networking",
        subtitle="Browser &#8594; Local DNS Resolver &#8594; Root Server &#8594; TLD Server &#8594; Authoritative Nameserver &#8594; A Record",
        height=520,
    )
    xml += '''
  <!-- DNS Resolution Architecture Canvas -->
  <g transform="translate(20, 75)">
    <!-- Client Browser -->
    <g transform="translate(10, 140)">
      <rect width="135" height="110" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="135" height="26" rx="8" fill="#047857" />
      <text x="67" y="18" text-anchor="middle" class="box-title" fill="#ffffff">Client / Browser</text>
      <text x="12" y="48" class="box-sub" fill="#a7f3d0">Host Machine</text>
      <text x="12" y="66" class="box-detail" fill="#cbd5e1">&#8226; Browser Cache</text>
      <text x="12" y="82" class="box-detail" fill="#cbd5e1">&#8226; OS /etc/hosts</text>
      <text x="12" y="98" class="box-detail" fill="#6ee7b7">Query: api.app.com</text>
    </g>

    <!-- Recursive Resolver (ISP / 8.8.8.8 / 1.1.1.1) -->
    <g transform="translate(230, 130)">
      <rect width="170" height="130" rx="8" fill="#1e293b" stroke="#3b82f6" stroke-width="2" filter="url(#boxShadow)" />
      <rect width="170" height="28" rx="8" fill="#1d4ed8" />
      <text x="85" y="20" text-anchor="middle" class="box-title" fill="#ffffff">Recursive Resolver</text>
      <g transform="translate(12, 42)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">8.8.8.8 / 1.1.1.1</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Checks Local Cache</text>
        <text x="0" y="50" class="box-detail" fill="#cbd5e1">&#8226; Iterates across</text>
        <text x="0" y="66" class="box-detail" fill="#cbd5e1">hierarchical servers</text>
        <text x="0" y="84" class="box-detail" fill="#93c5fd">&#8226; Caches with TTL</text>
      </g>
    </g>

    <!-- Query Step 1: Client to Resolver -->
    <path d="M 145 170 L 226 170" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <text x="185" y="162" text-anchor="middle" class="flow-label" font-size="9px">1. Query A</text>

    <!-- Response Step 8: Resolver to Client -->
    <path d="M 226 215 L 149 215" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />
    <text x="187" y="232" text-anchor="middle" class="flow-label" font-size="9px" fill="#34d399">8. IP: 93.184.216.34</text>

    <!-- Right Side: Hierarchical Nameservers -->
    <!-- 1. Root DNS Server -->
    <g transform="translate(530, 20)">
      <rect width="250" height="80" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="250" height="24" rx="8" fill="#b45309" />
      <text x="125" y="17" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Root Nameserver (.)</text>
      <text x="15" y="42" class="box-sub" fill="#fde68a">13 Global Root Server Clusters [a-m]</text>
      <text x="15" y="58" class="box-detail" fill="#cbd5e1">Does not know IP; delegates to .com TLD</text>
      <text x="15" y="72" class="box-sub" font-size="10px" fill="#fbbf24">Referral: Go ask .com TLD</text>
    </g>

    <!-- Steps 2 & 3: Resolver <-> Root Server -->
    <path d="M 400 150 Q 450 60 525 60" stroke="#fbbf24" stroke-width="1.8" fill="none" marker-end="url(#arrowAmber)" />
    <text x="440" y="90" class="flow-label" font-size="9px" fill="#fbbf24">2. Who has .com?</text>
    <path d="M 530 75 Q 460 75 404 165" stroke="#fbbf24" stroke-width="1.5" stroke-dasharray="3,3" fill="none" marker-end="url(#arrowAmber)" />
    <text x="475" y="130" class="flow-label" font-size="9px" fill="#fbbf24">3. TLD NS List</text>

    <!-- 2. TLD Nameserver -->
    <g transform="translate(530, 140)">
      <rect width="250" height="80" rx="8" fill="#1e1b2e" stroke="#8b5cf6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="250" height="24" rx="8" fill="#6d28d9" />
      <text x="125" y="17" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">TLD Nameserver (.com)</text>
      <text x="15" y="42" class="box-sub" fill="#e9d5ff">Managed by registry (e.g. Verisign)</text>
      <text x="15" y="58" class="box-detail" fill="#cbd5e1">Knows Authoritative NS for app.com</text>
      <text x="15" y="72" class="box-sub" font-size="10px" fill="#c084fc">Referral: Go ask ns1.app.com</text>
    </g>

    <!-- Steps 4 & 5: Resolver <-> TLD Server -->
    <path d="M 400 185 L 526 185" stroke="#c084fc" stroke-width="1.8" marker-end="url(#arrowPurple)" />
    <text x="460" y="178" class="flow-label" font-size="9px" fill="#c084fc">4. Who has app.com?</text>
    <path d="M 526 205 L 404 205" stroke="#c084fc" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arrowPurple)" />
    <text x="460" y="220" class="flow-label" font-size="9px" fill="#c084fc">5. Auth NS info</text>

    <!-- 3. Authoritative Nameserver -->
    <g transform="translate(530, 260)">
      <rect width="250" height="85" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="250" height="24" rx="8" fill="#0e7490" />
      <text x="125" y="17" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Authoritative NS (Route 53)</text>
      <text x="15" y="42" class="box-sub" fill="#a5f3fc">Holds authoritative DNS zone file</text>
      <text x="15" y="58" class="box-detail" fill="#cbd5e1">Has actual record: api.app.com A</text>
      <text x="15" y="74" class="box-sub" font-size="10px" fill="#22d3ee">Answer: 93.184.216.34 (TTL 300s)</text>
    </g>

    <!-- Steps 6 & 7: Resolver <-> Authoritative Server -->
    <path d="M 400 230 Q 450 280 525 285" stroke="#22d3ee" stroke-width="1.8" fill="none" marker-end="url(#arrowCyan)" />
    <text x="445" y="270" class="flow-label" font-size="9px" fill="#22d3ee">6. Resolve api?</text>
    <path d="M 530 315 Q 460 315 404 250" stroke="#22d3ee" stroke-width="1.5" stroke-dasharray="3,3" fill="none" marker-end="url(#arrowCyan)" />
    <text x="450" y="325" class="flow-label" font-size="9px" fill="#22d3ee">7. A = 93.184.216.34</text>

    <!-- Common DNS Record Types Banner at Bottom -->
    <g transform="translate(10, 360)">
      <rect width="770" height="70" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="18" y="20" class="box-title" fill="#60a5fa">&#128214; Fundamental DNS Record Types:</text>
      <text x="18" y="38" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">A Record:</tspan> Maps hostname to IPv4 (api.com &#8594; 93.184.216.34) | <tspan fill="#34d399" font-weight="700">AAAA Record:</tspan> Maps hostname to IPv6 (2606:2800:220:1:248:1893:25c8:1946)</text>
      <text x="18" y="54" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#fbbf24" font-weight="700">CNAME:</tspan> Canonical alias (www.app.com &#8594; app.com) | <tspan fill="#c084fc" font-weight="700">MX:</tspan> Mail exchange mail servers | <tspan fill="#f43f5e" font-weight="700">TXT:</tspan> Verification, SPF, DKIM</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_tcp_handshake() -> str:
    xml = svg_header(
        title="TCP 3-Way Handshake & Connection Teardown",
        category="Computer Networking",
        subtitle="SYN &#8594; SYN-ACK &#8594; ACK Sequence &amp; FIN/ACK Termination Flow",
        height=520,
    )
    xml += '''
  <!-- Handshake Timeline Canvas -->
  <g transform="translate(30, 75)">
    <!-- Client Host Timeline Header -->
    <g transform="translate(60, 0)">
      <rect width="180" height="40" rx="6" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="90" y="24" text-anchor="middle" class="box-title" fill="#ffffff">CLIENT (Initiator)</text>
      <!-- Timeline vertical dashed line -->
      <path d="M 90 40 L 90 350" stroke="#3b82f6" stroke-dasharray="4,4" stroke-width="2" />
    </g>

    <!-- Server Host Timeline Header -->
    <g transform="translate(540, 0)">
      <rect width="180" height="40" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="90" y="24" text-anchor="middle" class="box-title" fill="#ffffff">SERVER (Listener)</text>
      <!-- Timeline vertical dashed line -->
      <path d="M 90 40 L 90 350" stroke="#10b981" stroke-dasharray="4,4" stroke-width="2" />
    </g>

    <!-- Initial States -->
    <rect x="70" y="55" width="160" height="22" rx="4" fill="#1e293b" />
    <text x="150" y="70" text-anchor="middle" class="box-sub" fill="#94a3b8">State: CLOSED</text>

    <rect x="550" y="55" width="160" height="22" rx="4" fill="#064e3b" />
    <text x="630" y="70" text-anchor="middle" class="box-sub" fill="#34d399">State: LISTEN (Port 443)</text>

    <!-- STEP 1: SYN -->
    <g transform="translate(0, 95)">
      <path d="M 150 0 L 626 50" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
      <rect x="270" y="10" width="240" height="26" rx="4" fill="#0c4a6e" stroke="#0284c7" stroke-width="1" />
      <text x="390" y="27" text-anchor="middle" class="box-sub" fill="#e0f2fe" font-weight="700">1. SYN: Seq = 1000 (SYN=1, ACK=0)</text>
    </g>

    <!-- Client transitions to SYN_SENT -->
    <rect x="70" y="110" width="160" height="22" rx="4" fill="#1e3a8a" />
    <text x="150" y="125" text-anchor="middle" class="box-sub" fill="#93c5fd">State: SYN_SENT</text>

    <!-- Server transitions to SYN_RCVD -->
    <rect x="550" y="155" width="160" height="22" rx="4" fill="#78350f" />
    <text x="630" y="170" text-anchor="middle" class="box-sub" fill="#fde68a">State: SYN_RCVD</text>

    <!-- STEP 2: SYN-ACK -->
    <g transform="translate(0, 175)">
      <path d="M 630 0 L 154 50" stroke="#fbbf24" stroke-width="2" marker-end="url(#arrowAmber)" />
      <rect x="250" y="10" width="280" height="26" rx="4" fill="#451a03" stroke="#d97706" stroke-width="1" />
      <text x="390" y="27" text-anchor="middle" class="box-sub" fill="#fef3c7" font-weight="700">2. SYN-ACK: Seq = 5000, Ack = 1001</text>
    </g>

    <!-- Client transitions to ESTABLISHED -->
    <rect x="70" y="235" width="160" height="22" rx="4" fill="#065f46" />
    <text x="150" y="250" text-anchor="middle" class="box-sub" fill="#4ade80" font-weight="700">ESTABLISHED</text>

    <!-- STEP 3: ACK -->
    <g transform="translate(0, 245)">
      <path d="M 150 0 L 626 45" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />
      <rect x="270" y="8" width="240" height="26" rx="4" fill="#064e3b" stroke="#059669" stroke-width="1" />
      <text x="390" y="25" text-anchor="middle" class="box-sub" fill="#d1fae5" font-weight="700">3. ACK: Seq = 1001, Ack = 5001</text>
    </g>

    <!-- Server transitions to ESTABLISHED -->
    <rect x="550" y="300" width="160" height="22" rx="4" fill="#065f46" />
    <text x="630" y="315" text-anchor="middle" class="box-sub" fill="#4ade80" font-weight="700">ESTABLISHED</text>

    <!-- Bidirectional Data Flow Active -->
    <g transform="translate(230, 305)">
      <rect width="320" height="34" rx="6" fill="#141824" stroke="#4ade80" stroke-width="1.5" />
      <text x="160" y="22" text-anchor="middle" class="box-title" font-size="12px" fill="#4ade80">&#8646; FULL-DUPLEX DATA TRANSFER</text>
    </g>

    <!-- Summary Box at Bottom -->
    <g transform="translate(10, 360)">
      <rect width="760" height="70" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="20" class="box-title" fill="#60a5fa">&#128269; Why 3 Steps? (Reliability &amp; Synchronization):</text>
      <text x="20" y="38" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Sequence Number Sync:</tspan> Both parties must agree on Initial Sequence Numbers (ISNs) to detect lost or out-of-order packets.</text>
      <text x="20" y="54" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#fbbf24" font-weight="700">Connection Termination (4-Way):</tspan> Handled via FIN &#8594; ACK &#8594; FIN &#8594; ACK with Client entering TIME_WAIT (2xMSL) to ensure clean shutdown.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_public_vs_private() -> str:
    xml = svg_header(
        title="Public vs Private IP Networks (RFC 1918)",
        category="Computer Networking",
        subtitle="Non-Routable Private Ranges, Public Internet Routing, and Boundary NAT Router",
        height=520,
    )
    xml += '''
  <!-- Main Dual Zone Architecture -->
  <g transform="translate(30, 75)">
    <!-- Zone 1: Private Intranet (Left Half) -->
    <g transform="translate(0, 0)">
      <rect width="360" height="330" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" />
      <rect width="360" height="30" rx="8" fill="#0e7490" />
      <text x="180" y="20" text-anchor="middle" class="box-title" fill="#ffffff">PRIVATE INTRANET (LAN / VPC)</text>

      <g transform="translate(15, 42)">
        <text x="0" y="16" class="box-sub" fill="#a5f3fc">RFC 1918 Non-Routable IP Ranges:</text>
        
        <!-- Class A -->
        <rect x="0" y="26" width="330" height="42" rx="4" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="44" class="box-sub" fill="#22d3ee" font-weight="700">Class A: 10.0.0.0/8</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">10.0.0.0 &#8594; 10.255.255.255 (16.7M hosts) - Enterprises &amp; AWS VPCs</text>

        <!-- Class B -->
        <rect x="0" y="74" width="330" height="42" rx="4" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="92" class="box-sub" fill="#22d3ee" font-weight="700">Class B: 172.16.0.0/12</text>
        <text x="10" y="108" class="box-detail" fill="#cbd5e1">172.16.0.0 &#8594; 172.31.255.255 (1M hosts) - Mid-sized orgs &amp; Docker</text>

        <!-- Class C -->
        <rect x="0" y="122" width="330" height="42" rx="4" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="140" class="box-sub" fill="#22d3ee" font-weight="700">Class C: 192.168.0.0/16</text>
        <text x="10" y="156" class="box-detail" fill="#cbd5e1">192.168.0.0 &#8594; 192.168.255.255 (65k hosts) - Home/Office LANs</text>

        <!-- Characteristics -->
        <text x="0" y="185" class="box-title" font-size="12px" fill="#67e8f9">&#128274; Security Attributes:</text>
        <text x="0" y="202" class="box-detail" fill="#e2e8f0">&#8226; Cannot be routed on the global public Internet.</text>
        <text x="0" y="218" class="box-detail" fill="#e2e8f0">&#8226; Reusable across millions of separate private networks.</text>
        <text x="0" y="234" class="box-detail" fill="#e2e8f0">&#8226; Protected from direct external inbound cyber attacks.</text>
        <text x="0" y="250" class="box-detail" fill="#a5f3fc">&#8226; Requires NAT or Proxy to initiate outbound web traffic.</text>
      </g>
    </g>

    <!-- NAT Boundary Gateway (Center) -->
    <g transform="translate(330, 130)">
      <rect width="120" height="70" rx="8" fill="#1e3a8a" stroke="#38bdf8" stroke-width="2" filter="url(#boxShadow)" />
      <text x="60" y="25" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">EDGE ROUTER</text>
      <text x="60" y="42" text-anchor="middle" class="box-sub" fill="#bae6fd">NAT / PAT</text>
      <text x="60" y="58" text-anchor="middle" class="box-detail" fill="#93c5fd">Translates IPs</text>
    </g>

    <!-- Arrows crossing boundary -->
    <path d="M 280 165 L 326 165" stroke="#06b6d4" stroke-width="2" marker-end="url(#arrowCyan)" />
    <path d="M 454 165 L 500 165" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- Zone 2: Public Internet (Right Half) -->
    <g transform="translate(420, 0)">
      <rect width="360" height="330" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" />
      <rect width="360" height="30" rx="8" fill="#1d4ed8" />
      <text x="180" y="20" text-anchor="middle" class="box-title" fill="#ffffff">PUBLIC INTERNET (WAN / BGP)</text>

      <g transform="translate(15, 42)">
        <text x="0" y="16" class="box-sub" fill="#93c5fd">Globally Unique &amp; Routable IP Space:</text>

        <!-- Public IP Examples -->
        <rect x="0" y="26" width="330" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="44" class="box-sub" fill="#60a5fa" font-weight="700">8.8.8.8 &amp; 1.1.1.1 (DNS)</text>
        <text x="10" y="60" class="box-detail" fill="#cbd5e1">Anycast DNS resolvers routed across all global ISPs</text>

        <rect x="0" y="74" width="330" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="92" class="box-sub" fill="#60a5fa" font-weight="700">Cloud Elastic IPs / Endpoints</text>
        <text x="10" y="108" class="box-detail" fill="#cbd5e1">52.216.0.0/15 (AWS S3), 142.250.0.0/15 (Google)</text>

        <rect x="0" y="122" width="330" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="140" class="box-sub" fill="#60a5fa" font-weight="700">Governed by IANA &amp; RIRs</text>
        <text x="10" y="156" class="box-detail" fill="#cbd5e1">ARIN, RIPE NCC, APNIC, LACNIC, AFRINIC</text>

        <!-- Characteristics -->
        <text x="0" y="185" class="box-title" font-size="12px" fill="#93c5fd">&#127760; Routing Attributes:</text>
        <text x="0" y="202" class="box-detail" fill="#e2e8f0">&#8226; Globally unique; no two devices can share same public IP.</text>
        <text x="0" y="218" class="box-detail" fill="#e2e8f0">&#8226; Advertised via Autonomous Systems using BGP routing.</text>
        <text x="0" y="234" class="box-detail" fill="#e2e8f0">&#8226; Directly reachable from anywhere across the globe.</text>
        <text x="0" y="250" class="box-detail" fill="#93c5fd">&#8226; Requires robust firewall &amp; security groups protection.</text>
      </g>
    </g>

    <!-- Bottom Key Difference Table -->
    <g transform="translate(0, 345)">
      <rect width="780" height="85" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#60a5fa">&#9878; Comparison Summary:</text>
      <text x="20" y="42" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#22d3ee" font-weight="700">Private IPs:</tspan> Free, unlimited re-use, isolated, unreachable from Internet without port forwarding or VPN.</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Public IPs:</tspan> Scarce (IPv4 exhaustion), allocated by ISPs/Cloud providers, charged per hour/month, public-facing.</text>
      <text x="20" y="76" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#fbbf24" font-weight="700">CGNAT (Carrier-Grade NAT):</tspan> ISPs place multiple residential customers behind 100.64.0.0/10 shared pools.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_subnetting_architecture() -> str:
    xml = svg_header(
        title="Subnetting & CIDR Address Space Division",
        category="Computer Networking",
        subtitle="Network Bits vs Host Bits, /24 Subdivided into /26 Subnets, and Reserved Addresses",
        height=520,
    )
    xml += '''
  <!-- Subnetting Visualization Canvas -->
  <g transform="translate(30, 75)">
    <!-- CIDR /24 Parent Network Container -->
    <g transform="translate(0, 0)">
      <rect width="780" height="70" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <text x="20" y="24" class="box-title" fill="#60a5fa">Parent CIDR Block: <tspan fill="#ffffff">192.168.1.0/24</tspan> (Subnet Mask: 255.255.255.0)</text>
      <text x="20" y="44" class="box-sub" fill="#93c5fd">Total Addresses: 2^(32 - 24) = 2^8 = <tspan fill="#34d399" font-weight="700">256 IP Addresses</tspan> (Range: 192.168.1.0 &#8594; 192.168.1.255)</text>

      <!-- Binary Bit Breakdown Bar -->
      <g transform="translate(480, 16)">
        <rect width="180" height="24" rx="4" fill="#1d4ed8" />
        <text x="90" y="16" text-anchor="middle" class="box-sub" font-size="10px" fill="#ffffff">24 Network Bits (11111111...)</text>
        <rect x="185" y="0" width="75" height="24" rx="4" fill="#047857" />
        <text x="222" y="16" text-anchor="middle" class="box-sub" font-size="10px" fill="#d1fae5">8 Host Bits</text>
      </g>
    </g>

    <!-- Subdividing /24 into Four /26 Subnets -->
    <text x="390" y="100" text-anchor="middle" class="flow-label" fill="#38bdf8">&#8595; Subdividing by borrowing 2 host bits (2^2 = 4 Subnets of 64 IPs each, Mask: 255.255.255.192 /26) &#8595;</text>

    <!-- 4 Subnet Boxes -->
    <g transform="translate(0, 115)">
      <!-- Subnet 1 -->
      <g transform="translate(0, 0)">
        <rect width="185" height="205" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="185" height="28" rx="8" fill="#047857" />
        <text x="92" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">SUBNET #1 (/26)</text>

        <g transform="translate(10, 38)">
          <text x="0" y="14" class="box-sub" fill="#6ee7b7">192.168.1.0/26</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Total IPs: <tspan fill="#34d399">64</tspan></text>
          <text x="0" y="48" class="box-detail" fill="#cbd5e1">&#8226; Usable Hosts: <tspan fill="#34d399">62</tspan></text>
          <path d="M 0 56 L 165 56" stroke="#047857" stroke-width="1" />
          <text x="0" y="72" class="box-detail" fill="#94a3b8">Network ID: .0</text>
          <text x="0" y="88" class="box-detail" fill="#e2e8f0">First Usable: <tspan fill="#4ade80">.1</tspan></text>
          <text x="0" y="104" class="box-detail" fill="#e2e8f0">Last Usable: <tspan fill="#4ade80">.62</tspan></text>
          <text x="0" y="120" class="box-detail" fill="#f87171">Broadcast: .63</text>
          <text x="0" y="142" class="box-sub" font-size="10px" fill="#a7f3d0">Purpose: Web Tier</text>
        </g>
      </g>

      <!-- Subnet 2 -->
      <g transform="translate(198, 0)">
        <rect width="185" height="205" rx="8" fill="#142138" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="185" height="28" rx="8" fill="#1d4ed8" />
        <text x="92" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">SUBNET #2 (/26)</text>

        <g transform="translate(10, 38)">
          <text x="0" y="14" class="box-sub" fill="#93c5fd">192.168.1.64/26</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Total IPs: <tspan fill="#60a5fa">64</tspan></text>
          <text x="0" y="48" class="box-detail" fill="#cbd5e1">&#8226; Usable Hosts: <tspan fill="#60a5fa">62</tspan></text>
          <path d="M 0 56 L 165 56" stroke="#1d4ed8" stroke-width="1" />
          <text x="0" y="72" class="box-detail" fill="#94a3b8">Network ID: .64</text>
          <text x="0" y="88" class="box-detail" fill="#e2e8f0">First Usable: <tspan fill="#60a5fa">.65</tspan></text>
          <text x="0" y="104" class="box-detail" fill="#e2e8f0">Last Usable: <tspan fill="#60a5fa">.126</tspan></text>
          <text x="0" y="120" class="box-detail" fill="#f87171">Broadcast: .127</text>
          <text x="0" y="142" class="box-sub" font-size="10px" fill="#93c5fd">Purpose: App Tier</text>
        </g>
      </g>

      <!-- Subnet 3 -->
      <g transform="translate(396, 0)">
        <rect width="185" height="205" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="185" height="28" rx="8" fill="#b45309" />
        <text x="92" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">SUBNET #3 (/26)</text>

        <g transform="translate(10, 38)">
          <text x="0" y="14" class="box-sub" fill="#fde68a">192.168.1.128/26</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Total IPs: <tspan fill="#fbbf24">64</tspan></text>
          <text x="0" y="48" class="box-detail" fill="#cbd5e1">&#8226; Usable Hosts: <tspan fill="#fbbf24">62</tspan></text>
          <path d="M 0 56 L 165 56" stroke="#b45309" stroke-width="1" />
          <text x="0" y="72" class="box-detail" fill="#94a3b8">Network ID: .128</text>
          <text x="0" y="88" class="box-detail" fill="#e2e8f0">First Usable: <tspan fill="#fbbf24">.129</tspan></text>
          <text x="0" y="104" class="box-detail" fill="#e2e8f0">Last Usable: <tspan fill="#fbbf24">.190</tspan></text>
          <text x="0" y="120" class="box-detail" fill="#f87171">Broadcast: .191</text>
          <text x="0" y="142" class="box-sub" font-size="10px" fill="#fde68a">Purpose: Database Tier</text>
        </g>
      </g>

      <!-- Subnet 4 -->
      <g transform="translate(595, 0)">
        <rect width="185" height="205" rx="8" fill="#1e1b2e" stroke="#8b5cf6" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="185" height="28" rx="8" fill="#6d28d9" />
        <text x="92" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">SUBNET #4 (/26)</text>

        <g transform="translate(10, 38)">
          <text x="0" y="14" class="box-sub" fill="#e9d5ff">192.168.1.192/26</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Total IPs: <tspan fill="#c084fc">64</tspan></text>
          <text x="0" y="48" class="box-detail" fill="#cbd5e1">&#8226; Usable Hosts: <tspan fill="#c084fc">62</tspan></text>
          <path d="M 0 56 L 165 56" stroke="#6d28d9" stroke-width="1" />
          <text x="0" y="72" class="box-detail" fill="#94a3b8">Network ID: .192</text>
          <text x="0" y="88" class="box-detail" fill="#e2e8f0">First Usable: <tspan fill="#c084fc">.193</tspan></text>
          <text x="0" y="104" class="box-detail" fill="#e2e8f0">Last Usable: <tspan fill="#c084fc">.254</tspan></text>
          <text x="0" y="120" class="box-detail" fill="#f87171">Broadcast: .255</text>
          <text x="0" y="142" class="box-sub" font-size="10px" fill="#e9d5ff">Purpose: Management</text>
        </g>
      </g>
    </g>

    <!-- Formula & Reserved IP Rules -->
    <g transform="translate(0, 335)">
      <rect width="780" height="95" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="24" class="box-title" fill="#60a5fa">&#128290; Subnet Formulas &amp; Cloud Differences:</text>
      <text x="20" y="44" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Standard Networking Usable Hosts:</tspan> 2^(Host Bits) - 2 (subtracts Network ID and Broadcast Address).</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#f59e0b" font-weight="700">AWS VPC Subnet Reserved IPs (5 Total):</tspan> AWS reserves the first 4 IPs (.0 Network, .1 VPC Router, .2 DNS, .3 Future) plus the last IP (.255 Broadcast). So in AWS, a /26 has 64 - 5 = <tspan fill="#38bdf8" font-weight="700">59 usable IPs</tspan>.</text>
      <text x="20" y="78" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#c084fc" font-weight="700">CIDR Cheat Sheet:</tspan> /24 = 256 IPs | /25 = 128 IPs | /26 = 64 IPs | /27 = 32 IPs | /28 = 16 IPs | /30 = 4 IPs (Point-to-Point links).</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_nat_architecture() -> str:
    xml = svg_header(
        title="Network Address Translation (NAT) & PAT Table Flow",
        category="Computer Networking",
        subtitle="Private Source IP:Port Translation to Public IP:Port and Session Tracking",
        height=520,
    )
    xml += '''
  <!-- NAT Architecture Flow Canvas -->
  <g transform="translate(25, 75)">
    <!-- Private Hosts (Left) -->
    <g transform="translate(0, 20)">
      <rect width="180" height="240" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="180" height="28" rx="8" fill="#0e7490" />
      <text x="90" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Private Local LAN</text>

      <!-- Host A -->
      <g transform="translate(10, 40)">
        <rect width="160" height="85" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#67e8f9">Client Host A</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#22d3ee">192.168.1.50</text>
        <text x="10" y="56" class="box-detail" fill="#cbd5e1">Src Port: <tspan fill="#4ade80">54001</tspan></text>
        <text x="10" y="74" class="box-detail" fill="#94a3b8">Dest: 93.184.216.34:80</text>
      </g>

      <!-- Host B -->
      <g transform="translate(10, 135)">
        <rect width="160" height="85" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#67e8f9">Client Host B</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#22d3ee">192.168.1.60</text>
        <text x="10" y="56" class="box-detail" fill="#cbd5e1">Src Port: <tspan fill="#4ade80">54002</tspan></text>
        <text x="10" y="74" class="box-detail" fill="#94a3b8">Dest: 142.250.190.46:443</text>
      </g>
    </g>

    <!-- Outbound Flow Arrows from Hosts to NAT Router -->
    <path d="M 180 80 L 256 80" stroke="#06b6d4" stroke-width="2" marker-end="url(#arrowCyan)" />
    <path d="M 180 180 L 256 180" stroke="#06b6d4" stroke-width="2" marker-end="url(#arrowCyan)" />

    <!-- NAT Router / PAT Gateway (Center) -->
    <g transform="translate(260, 10)">
      <rect width="260" height="260" rx="8" fill="#1e293b" stroke="#3b82f6" stroke-width="2" filter="url(#boxShadow)" />
      <rect width="260" height="30" rx="8" fill="#1d4ed8" />
      <text x="130" y="20" text-anchor="middle" class="box-title" fill="#ffffff">NAT / PAT ROUTER</text>

      <g transform="translate(10, 42)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">Public WAN IP: <tspan fill="#ffffff" font-weight="700">203.0.113.195</tspan></text>
        <text x="0" y="30" class="box-detail" fill="#cbd5e1">Overload Port Address Translation</text>

        <!-- Dynamic NAT Table -->
        <rect x="0" y="40" width="240" height="135" rx="5" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="8" y="56" class="box-sub" font-size="10px" fill="#60a5fa">NAT State Translation Table:</text>
        <text x="8" y="72" class="box-sub" font-size="9px" fill="#94a3b8">Inside Local &#8594; Inside Global &#8594; Dest</text>
        <path d="M 8 78 L 232 78" stroke="#1e293b" stroke-width="1" />
        
        <!-- Entry 1 -->
        <text x="8" y="94" class="box-detail" font-size="9px" fill="#4ade80">192.168.1.50:54001</text>
        <text x="8" y="106" class="box-detail" font-size="9px" fill="#38bdf8">&#8594; 203.0.113.195:40001 &#8594; :80</text>

        <!-- Entry 2 -->
        <text x="8" y="126" class="box-detail" font-size="9px" fill="#4ade80">192.168.1.60:54002</text>
        <text x="8" y="138" class="box-detail" font-size="9px" fill="#38bdf8">&#8594; 203.0.113.195:40002 &#8594; :443</text>

        <text x="8" y="162" class="box-detail" font-size="9.5px" fill="#cbd5e1">&#10003; Return packets demultiplexed</text>
      </g>
    </g>

    <!-- Outbound Flow Arrows from NAT Router to Internet -->
    <path d="M 520 80 L 596 80" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 520 180 L 596 180" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- External Servers on Internet (Right) -->
    <g transform="translate(600, 20)">
      <rect width="190" height="240" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="190" height="28" rx="8" fill="#1d4ed8" />
      <text x="95" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Public Web Servers</text>

      <!-- Web Server 1 -->
      <g transform="translate(10, 40)">
        <rect width="170" height="85" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#93c5fd">example.com HTTP</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#60a5fa">93.184.216.34:80</text>
        <text x="10" y="56" class="box-detail" fill="#cbd5e1">Sees incoming Src:</text>
        <text x="10" y="74" class="box-detail" fill="#4ade80">203.0.113.195:40001</text>
      </g>

      <!-- Web Server 2 -->
      <g transform="translate(10, 135)">
        <rect width="170" height="85" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="20" class="box-title" font-size="11px" fill="#93c5fd">google.com HTTPS</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#60a5fa">142.250.190.46:443</text>
        <text x="10" y="56" class="box-detail" fill="#cbd5e1">Sees incoming Src:</text>
        <text x="10" y="74" class="box-detail" fill="#4ade80">203.0.113.195:40002</text>
      </g>
    </g>

    <!-- Key Distinctions Banner at Bottom -->
    <g transform="translate(0, 290)">
      <rect width="790" height="135" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#60a5fa">&#128736; Types of Network Address Translation:</text>
      
      <g transform="translate(20, 38)">
        <text x="0" y="14" class="box-sub" fill="#38bdf8">1. Static NAT (1-to-1):</text>
        <text x="160" y="14" class="box-detail" fill="#e2e8f0">One private IP mapped permanently to one public IP (e.g. AWS Elastic IP attached directly to EC2).</text>

        <text x="0" y="32" class="box-sub" fill="#34d399">2. Dynamic NAT (Pool):</text>
        <text x="160" y="32" class="box-detail" fill="#e2e8f0">Private IPs mapped dynamically to the first available public IP from a pool. Reverted when session closes.</text>

        <text x="0" y="50" class="box-sub" fill="#f59e0b">3. PAT / NAT Overload:</text>
        <text x="160" y="50" class="box-detail" fill="#e2e8f0"><tspan fill="#f59e0b" font-weight="700">Most widely used.</tspan> Thousands of private hosts share ONE public IP using unique ephemeral source port numbers.</text>

        <text x="0" y="68" class="box-sub" fill="#c084fc">AWS NAT Gateway:</text>
        <text x="160" y="68" class="box-detail" fill="#e2e8f0">AWS's managed, highly-available PAT service deployed in a Public Subnet with an Elastic IP to give Private Subnets egress access.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_net_vpn_connectivity() -> str:
    xml = svg_header(
        title="VPN Connectivity: Site-to-Site & Remote Access IPsec Tunnels",
        category="Computer Networking",
        subtitle="Encrypted Encapsulation over Untrusted Internet, IKEv2 Phase 1 & 2 Handshake",
        height=520,
    )
    xml += '''
  <!-- VPN Topology Canvas -->
  <g transform="translate(30, 75)">
    <!-- Site A: Corporate On-Premises HQ (Left) -->
    <g transform="translate(0, 20)">
      <rect width="220" height="220" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="220" height="28" rx="8" fill="#0e7490" />
      <text x="110" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Corporate HQ (On-Premises)</text>

      <g transform="translate(15, 42)">
        <text x="0" y="14" class="box-sub" fill="#67e8f9">LAN CIDR: 192.168.10.0/24</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; App Servers, Active Directory</text>
        <text x="0" y="50" class="box-detail" fill="#cbd5e1">&#8226; Developer Workstations</text>

        <!-- Customer Gateway Appliance -->
        <rect x="0" y="70" width="190" height="70" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="10" y="90" class="box-title" font-size="11px" fill="#a5f3fc">Customer Gateway (CGW)</text>
        <text x="10" y="108" class="box-sub" font-size="10px" fill="#22d3ee">Firewall / Router Appliance</text>
        <text x="10" y="126" class="box-detail" fill="#cbd5e1">Public IP: 198.51.100.25</text>
      </g>
    </g>

    <!-- Center: Untrusted Public Internet with Encrypted Tunnel -->
    <g transform="translate(235, 30)">
      <!-- Cloud Outline -->
      <rect width="310" height="200" rx="10" fill="#161b26" stroke="#475569" stroke-dasharray="4,4" stroke-width="1.5" />
      <text x="155" y="25" text-anchor="middle" class="box-sub" fill="#94a3b8">Untrusted Public Internet (WAN)</text>

      <!-- IPSec Encrypted Tunnel Pipe -->
      <g transform="translate(15, 60)">
        <rect width="280" height="80" rx="40" fill="#1e1b2e" stroke="#a855f7" stroke-width="2" filter="url(#boxShadow)" />
        <text x="140" y="32" text-anchor="middle" class="box-title" fill="#c084fc">&#128274; IPsec / IKEv2 TUNNEL</text>
        <text x="140" y="52" text-anchor="middle" class="box-sub" font-size="10px" fill="#e9d5ff">AES-256 Encryption + SHA-256 HMAC</text>
        <text x="140" y="68" text-anchor="middle" class="box-detail" font-size="9.5px" fill="#cbd5e1">ESP Encapsulating Security Payload (Proto 50)</text>
      </g>

      <!-- Bidirectional Arrow inside Tunnel -->
      <path d="M 30 145 L 280 145" stroke="#c084fc" stroke-width="2" marker-start="url(#arrowPurple)" marker-end="url(#arrowPurple)" />
    </g>

    <!-- Site B: Cloud VPC (Right) -->
    <g transform="translate(560, 20)">
      <rect width="220" height="220" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="220" height="28" rx="8" fill="#1d4ed8" />
      <text x="110" y="18" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">Cloud VPC (AWS / Azure)</text>

      <g transform="translate(15, 42)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">VPC CIDR: 10.100.0.0/16</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Production Microservices</text>
        <text x="0" y="50" class="box-detail" fill="#cbd5e1">&#8226; RDS Multi-AZ Databases</text>

        <!-- Virtual Private Gateway -->
        <rect x="0" y="70" width="190" height="70" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="10" y="90" class="box-title" font-size="11px" fill="#93c5fd">Virtual Gateway (VGW)</text>
        <text x="10" y="108" class="box-sub" font-size="10px" fill="#60a5fa">Cloud VPN Endpoint / VGW</text>
        <text x="10" y="126" class="box-detail" fill="#cbd5e1">Public IP: 203.0.113.88</text>
      </g>
    </g>

    <!-- Bottom Architecture Breakdown -->
    <g transform="translate(0, 260)">
      <rect width="780" height="165" rx="8" fill="#141824" stroke="#8b5cf6" stroke-width="1.2" />
      <text x="20" y="24" class="box-title" fill="#c084fc">&#128272; IPsec Packet Encapsulation &amp; Phases:</text>
      
      <g transform="translate(20, 42)">
        <!-- Packet visual -->
        <rect x="0" y="0" width="120" height="30" rx="4" fill="#1e3a8a" stroke="#3b82f6" stroke-width="1" />
        <text x="60" y="20" text-anchor="middle" class="box-sub" font-size="10px" fill="#bae6fd">New Outer IP Header</text>

        <rect x="125" y="0" width="110" height="30" rx="4" fill="#6d28d9" stroke="#a855f7" stroke-width="1" />
        <text x="180" y="20" text-anchor="middle" class="box-sub" font-size="10px" fill="#e9d5ff">ESP Header</text>

        <rect x="240" y="0" width="360" height="30" rx="4" fill="#064e3b" stroke="#10b981" stroke-width="1" />
        <text x="420" y="20" text-anchor="middle" class="box-sub" font-size="10px" fill="#a7f3d0">&#128274; ENCRYPTED: Original Inner IP Header (192.168.10.x &#8594; 10.100.x.x) + Data</text>

        <rect x="605" y="0" width="120" height="30" rx="4" fill="#6d28d9" stroke="#a855f7" stroke-width="1" />
        <text x="665" y="20" text-anchor="middle" class="box-sub" font-size="10px" fill="#e9d5ff">ESP Trailer / Auth</text>
      </g>

      <g transform="translate(20, 90)">
        <text x="0" y="16" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">IKE Phase 1:</tspan> Negotiates ISAKMP security association (SA), authenticate peers (Pre-Shared Key or X.509 cert), creates secure management channel.</text>
        <text x="0" y="34" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">IKE Phase 2:</tspan> Negotiates IPsec SA parameters, establishes symmetric encryption keys (Diffie-Hellman), and builds the data tunnel.</text>
        <text x="0" y="52" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#fbbf24" font-weight="700">Client-to-Site (Remote Access):</tspan> Individual road-warrior laptops use software clients (OpenVPN, WireGuard, AWS Client VPN) to securely join the corporate LAN.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def build_all_networking_diagrams(output_dir: str) -> List[Tuple[str, str]]:
    """Build and write all 8 Computer Networking SVG diagrams to disk."""
    os.makedirs(output_dir, exist_ok=True)
    diagrams = [
        ("net_osi_model.svg", generate_net_osi_model()),
        ("net_tcp_ip_model.svg", generate_net_tcp_ip_model()),
        ("net_dns_resolution.svg", generate_net_dns_resolution()),
        ("net_tcp_handshake.svg", generate_net_tcp_handshake()),
        ("net_public_vs_private.svg", generate_net_public_vs_private()),
        ("net_subnetting_architecture.svg", generate_net_subnetting_architecture()),
        ("net_nat_architecture.svg", generate_net_nat_architecture()),
        ("net_vpn_connectivity.svg", generate_net_vpn_connectivity()),
    ]
    results = []
    for filename, content in diagrams:
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        results.append((filename, filepath))
    return results

