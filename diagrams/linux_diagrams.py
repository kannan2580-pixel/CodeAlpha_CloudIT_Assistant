"""
Linux Architecture SVG Diagrams Generator for AI Cloud & IT Support Assistant.
Produces 4 accurate, professional, dark-themed SVG diagrams for Linux Administration:
1. linux_fs_hierarchy.svg - Filesystem Hierarchy Standard (FHS)
2. linux_boot_process.svg - Linux 6-stage Boot Process
3. linux_process_management.svg - Process Lifecycle, States & Signals
4. linux_permission_model.svg - Linux Permissions, Octal Modes & Ownership
"""

import os
from typing import List, Tuple
from .generate_diagrams import svg_header, svg_footer


def generate_linux_fs_hierarchy() -> str:
    xml = svg_header(
        title="Linux Filesystem Hierarchy Standard (FHS)",
        category="Linux Administration",
        subtitle="Standard Directory Tree Structure, System Roles, and File Categorization",
        height=520,
    )
    xml += '''
  <!-- Main Tree Canvas -->
  <g transform="translate(30, 75)">
    <!-- Root Node -->
    <g transform="translate(330, 0)">
      <rect width="140" height="44" rx="8" fill="#047857" stroke="#34d399" stroke-width="2" filter="url(#boxShadow)" />
      <text x="70" y="24" text-anchor="middle" class="box-title" font-size="16px" fill="#ffffff">/ (Root)</text>
      <text x="70" y="38" text-anchor="middle" class="box-sub" fill="#d1fae5">Top-level directory</text>
    </g>

    <!-- Branching Lines from Root -->
    <path d="M 400 44 L 400 68" stroke="#34d399" stroke-width="2" />
    <path d="M 95 68 L 705 68" stroke="#34d399" stroke-width="2" />

    <!-- Vertical Drop Lines to Directory Cards -->
    <path d="M 95 68 L 95 85" stroke="#34d399" stroke-width="1.5" />
    <path d="M 245 68 L 245 85" stroke="#34d399" stroke-width="1.5" />
    <path d="M 400 68 L 400 85" stroke="#34d399" stroke-width="1.5" />
    <path d="M 555 68 L 555 85" stroke="#34d399" stroke-width="1.5" />
    <path d="M 705 68 L 705 85" stroke="#34d399" stroke-width="1.5" />

    <!-- Column 1: Core System & Boot -->
    <g transform="translate(20, 85)">
      <!-- /boot -->
      <g transform="translate(0, 0)">
        <rect width="150" height="74" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#065f46" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfdf5">/boot</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#6ee7b7">Kernel &amp; Bootloader</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">vmlinuz, initramfs,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">GRUB2 configuration</text>
      </g>
      <!-- /bin & /sbin -->
      <g transform="translate(0, 84)">
        <rect width="150" height="74" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#065f46" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfdf5">/bin &amp; /sbin</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#6ee7b7">Essential Binaries</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">/bin: ls, cp, bash, cat</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">/sbin: fdisk, reboot, ip</text>
      </g>
      <!-- /lib & /lib64 -->
      <g transform="translate(0, 168)">
        <rect width="150" height="74" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#065f46" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfdf5">/lib &amp; /lib64</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#6ee7b7">Shared Libraries</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Dynamic kernel modules,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">glibc, system .so libs</text>
      </g>
    </g>

    <!-- Column 2: Configuration & Virtual Files -->
    <g transform="translate(180, 85)">
      <!-- /etc -->
      <g transform="translate(0, 0)">
        <rect width="150" height="74" rx="6" fill="#1c2538" stroke="#3b82f6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#1d4ed8" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#eff6ff">/etc</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#93c5fd">System Configuration</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">passwd, fstab, hosts,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">nginx.conf, ssh/sshd_config</text>
      </g>
      <!-- /proc -->
      <g transform="translate(0, 84)">
        <rect width="150" height="74" rx="6" fill="#1c2538" stroke="#3b82f6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#1d4ed8" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#eff6ff">/proc</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Virtual Kernel FS</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">cpuinfo, meminfo,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">PID directories (RAM only)</text>
      </g>
      <!-- /sys -->
      <g transform="translate(0, 168)">
        <rect width="150" height="74" rx="6" fill="#1c2538" stroke="#3b82f6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#1d4ed8" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#eff6ff">/sys</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Hardware Subsystems</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Kernel device tree, bus,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">power, network interfaces</text>
      </g>
    </g>

    <!-- Column 3: Devices & Variables -->
    <g transform="translate(340, 85)">
      <!-- /dev -->
      <g transform="translate(0, 0)">
        <rect width="150" height="74" rx="6" fill="#2d2218" stroke="#f59e0b" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#b45309" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#fffbeb">/dev</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#fde68a">Device Nodes</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">sda, nvme0n1, null,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">zero, urandom, tty1</text>
      </g>
      <!-- /var -->
      <g transform="translate(0, 84)">
        <rect width="150" height="74" rx="6" fill="#2d2218" stroke="#f59e0b" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#b45309" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#fffbeb">/var</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#fde68a">Variable Data</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">/var/log (syslog),</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">/var/spool, /var/lib/docker</text>
      </g>
      <!-- /tmp -->
      <g transform="translate(0, 168)">
        <rect width="150" height="74" rx="6" fill="#2d2218" stroke="#f59e0b" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="150" height="22" rx="6" fill="#b45309" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#fffbeb">/tmp</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#fde68a">Temporary Files</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Volatile scratch files,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">purged upon reboot</text>
      </g>
    </g>

    <!-- Column 4: User Space & Packages -->
    <g transform="translate(500, 85)">
      <!-- /usr -->
      <g transform="translate(0, 0)">
        <rect width="145" height="74" rx="6" fill="#271c36" stroke="#8b5cf6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="145" height="22" rx="6" fill="#6d28d9" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#faf5ff">/usr</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#ddd6fe">User Binaries &amp; Docs</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">/usr/bin, /usr/lib,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">/usr/share/man (read-only)</text>
      </g>
      <!-- /opt -->
      <g transform="translate(0, 84)">
        <rect width="145" height="74" rx="6" fill="#271c36" stroke="#8b5cf6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="145" height="22" rx="6" fill="#6d28d9" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#faf5ff">/opt</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#ddd6fe">Optional Add-ons</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Third-party standalone</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">apps (Google, Datadog)</text>
      </g>
      <!-- /home & /root -->
      <g transform="translate(0, 168)">
        <rect width="145" height="74" rx="6" fill="#271c36" stroke="#8b5cf6" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="145" height="22" rx="6" fill="#6d28d9" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#faf5ff">/home &amp; /root</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#ddd6fe">User Home Dirs</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">/home/user, /root</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">~/.ssh, ~/.bashrc configs</text>
      </g>
    </g>

    <!-- Column 5: Mounts & Runtime -->
    <g transform="translate(660, 85)">
      <!-- /mnt & /media -->
      <g transform="translate(0, 0)">
        <rect width="125" height="74" rx="6" fill="#132431" stroke="#06b6d4" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="125" height="22" rx="6" fill="#0e7490" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfeff">/mnt &amp; /media</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#a5f3fc">Mount Points</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">NFS mounts, USBs,</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">external drives</text>
      </g>
      <!-- /run -->
      <g transform="translate(0, 84)">
        <rect width="125" height="74" rx="6" fill="#132431" stroke="#06b6d4" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="125" height="22" rx="6" fill="#0e7490" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfeff">/run</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#a5f3fc">Runtime Data</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">PID lockfiles, sockets</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">since boot (tmpfs)</text>
      </g>
      <!-- /srv -->
      <g transform="translate(0, 168)">
        <rect width="125" height="74" rx="6" fill="#132431" stroke="#06b6d4" stroke-width="1.2" filter="url(#boxShadow)" />
        <rect width="125" height="22" rx="6" fill="#0e7490" />
        <text x="10" y="16" class="box-title" font-size="12px" fill="#ecfeff">/srv</text>
        <text x="10" y="38" class="box-sub" font-size="10px" fill="#a5f3fc">Service Data</text>
        <text x="10" y="52" class="box-detail" fill="#94a3b8">Site-specific server</text>
        <text x="10" y="66" class="box-detail" fill="#94a3b8">data (web, ftp, git)</text>
      </g>
    </g>

    <!-- Key Concept Banner at Bottom -->
    <g transform="translate(20, 340)">
      <rect width="765" height="75" rx="6" fill="#141824" stroke="#22c55e" stroke-width="1" />
      <text x="15" y="20" class="box-title" font-size="12px" fill="#4ade80">&#128161; Everything in Linux is a File:</text>
      <text x="15" y="38" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#60a5fa" font-weight="600">Virtual Files:</tspan> /proc and /sys do not occupy disk space; they are memory interfaces generated dynamically by the Linux kernel.</text>
      <text x="15" y="54" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#fbbf24" font-weight="600">Hardware Nodes:</tspan> Disks and terminals are represented as character or block device files inside /dev (e.g., /dev/sda1).</text>
      <text x="15" y="70" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="600">Single Unified Root:</tspan> Storage drives, network shares, and RAM disks are mounted as branches under / instead of drive letters (C:, D:).</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_linux_boot_process() -> str:
    xml = svg_header(
        title="Linux 6-Stage Boot Process Flow",
        category="Linux Administration",
        subtitle="Hardware POST &#8594; GRUB2 &#8594; Kernel Initialization &#8594; Initramfs &#8594; systemd (PID 1) &#8594; Target Runlevel",
        height=510,
    )
    xml += '''
  <!-- 6-Stage Horizontal Sequence -->
  <g transform="translate(25, 75)">
    <!-- Stage 1: BIOS / UEFI -->
    <g transform="translate(0, 0)">
      <rect width="118" height="230" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#1d4ed8" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">1. BIOS / UEFI</text>
      
      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#93c5fd">Firmware Init</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Executes POST</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(Power-On Self Test)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Checks RAM, CPU,</text>
        <text x="0" y="84" class="box-detail" fill="#94a3b8">disk drives, devices</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; Reads Boot Order</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Loads MBR (512B)</text>
        <text x="0" y="140" class="box-detail" fill="#94a3b8">or EFI system</text>
        <text x="0" y="156" class="box-detail" fill="#94a3b8">partition (ESP)</text>
      </g>
    </g>

    <!-- Arrow 1 to 2 -->
    <path d="M 120 115 L 132 115" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- Stage 2: GRUB2 Bootloader -->
    <g transform="translate(134, 0)">
      <rect width="118" height="230" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#047857" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">2. GRUB2</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#6ee7b7">Bootloader</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Displays OS menu</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(/boot/grub/grub.cfg)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Kernel Selection</text>
        <text x="0" y="84" class="box-detail" fill="#94a3b8">or recovery mode</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; Loads Kernel into</text>
        <text x="0" y="120" class="box-detail" fill="#6ee7b7">RAM memory</text>
        <text x="0" y="140" class="box-detail" fill="#cbd5e1">&#8226; Transfers CPU</text>
        <text x="0" y="156" class="box-detail" fill="#94a3b8">control to Kernel</text>
      </g>
    </g>

    <!-- Arrow 2 to 3 -->
    <path d="M 254 115 L 266 115" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />

    <!-- Stage 3: Kernel (vmlinuz) -->
    <g transform="translate(268, 0)">
      <rect width="118" height="230" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#b45309" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">3. KERNEL</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#fde68a">OS Core (vmlinuz)</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Self-decompresses</text>
        <text x="0" y="52" class="box-detail" fill="#cbd5e1">&#8226; Inits CPU, memory,</text>
        <text x="0" y="68" class="box-detail" fill="#94a3b8">MMU paging tables</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; Detects built-in</text>
        <text x="0" y="104" class="box-detail" fill="#94a3b8">hardware drivers</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Mounts Root FS</text>
        <text x="0" y="140" class="box-detail" fill="#fde68a">as Read-Only (/)</text>
      </g>
    </g>

    <!-- Arrow 3 to 4 -->
    <path d="M 388 115 L 400 115" stroke="#fbbf24" stroke-width="2" marker-end="url(#arrowAmber)" />

    <!-- Stage 4: Initramfs / Initrd -->
    <g transform="translate(402, 0)">
      <rect width="118" height="230" rx="8" fill="#271c36" stroke="#8b5cf6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#6d28d9" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">4. INITRAMFS</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#ddd6fe">Temp Root in RAM</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Provides storage</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">drivers (NVMe, SATA)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Loads LVM, RAID,</text>
        <text x="0" y="84" class="box-detail" fill="#94a3b8">LUKS crypto modules</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; Finds real disk Root</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Switches root FS</text>
        <text x="0" y="140" class="box-detail" fill="#ddd6fe">pivot_root to disk</text>
      </g>
    </g>

    <!-- Arrow 4 to 5 -->
    <path d="M 522 115 L 534 115" stroke="#c084fc" stroke-width="2" marker-end="url(#arrowPurple)" />

    <!-- Stage 5: systemd (PID 1) -->
    <g transform="translate(536, 0)">
      <rect width="118" height="230" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#0e7490" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">5. systemd (PID 1)</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#a5f3fc">First User Process</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Spawns with PID=1</text>
        <text x="0" y="52" class="box-detail" fill="#cbd5e1">&#8226; Parallel service</text>
        <text x="0" y="68" class="box-detail" fill="#94a3b8">startup with sockets</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; Mounts filesystems</text>
        <text x="0" y="104" class="box-detail" fill="#94a3b8">from /etc/fstab</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Starts journals,</text>
        <text x="0" y="140" class="box-detail" fill="#a5f3fc">network, and daemons</text>
      </g>
    </g>

    <!-- Arrow 5 to 6 -->
    <path d="M 656 115 L 668 115" stroke="#22d3ee" stroke-width="2" marker-end="url(#arrowCyan)" />

    <!-- Stage 6: Target / Runlevel -->
    <g transform="translate(670, 0)">
      <rect width="118" height="230" rx="8" fill="#1e1b2e" stroke="#ec4899" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#be185d" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">6. TARGETS</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#fbcfe8">System State</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; multi-user.target</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(Standard CLI Server)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; graphical.target</text>
        <text x="0" y="84" class="box-detail" fill="#94a3b8">(X11 / Wayland Desktop)</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; rescue.target</text>
        <text x="0" y="120" class="box-detail" fill="#94a3b8">(Single-user repair)</text>
        <text x="0" y="140" class="box-detail" fill="#fbcfe8">&#8226; Displays Login Prompt</text>
      </g>
    </g>
  </g>

  <!-- Troubleshooting & Kernel Space Banner -->
  <g transform="translate(25, 325)">
    <rect width="788" height="95" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
    <text x="20" y="24" class="box-title" fill="#60a5fa">&#128736; Troubleshooting Boot Issues at Different Stages:</text>
    <text x="20" y="44" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Stage 1/2 (No boot disk/GRUB rescue):</tspan> Corrupt MBR/GPT, invalid EFI path, or wrong boot disk order.</text>
    <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#fbbf24" font-weight="700">Stage 3/4 (Kernel Panic / VFS: Unable to mount root fs):</tspan> Missing disk driver in initramfs or invalid root UUID in grub.cfg.</text>
    <text x="20" y="76" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#4ade80" font-weight="700">Stage 5/6 (Emergency Mode / Failed Services):</tspan> Corrupt /etc/fstab entry or failing systemd unit. Inspect via: <tspan fill="#67e8f9" font-family="monospace">journalctl -xb</tspan></text>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_linux_process_management() -> str:
    xml = svg_header(
        title="Linux Process Lifecycle, States & Signal Management",
        category="Linux Administration",
        subtitle="Fork/Exec Mechanism, Process State Transitions, and POSIX Signal Handling",
        height=520,
    )
    xml += '''
  <!-- Process States Canvas -->
  <g transform="translate(30, 75)">
    <!-- Creation Box: fork() & execve() -->
    <g transform="translate(10, 30)">
      <rect width="130" height="90" rx="6" fill="#1e1b2e" stroke="#a855f7" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="65" y="22" text-anchor="middle" class="box-title" fill="#c084fc">Parent Process</text>
      <text x="65" y="38" text-anchor="middle" class="box-sub" fill="#e9d5ff">PPID</text>
      <path d="M 15 50 L 115 50" stroke="#4c1d95" stroke-width="1" />
      <text x="65" y="66" text-anchor="middle" class="box-detail" fill="#cbd5e1">fork() creates child</text>
      <text x="65" y="80" text-anchor="middle" class="box-detail" fill="#cbd5e1">execve() loads code</text>
    </g>

    <!-- Arrow from Fork to Running -->
    <path d="M 140 75 L 188 75" stroke="#c084fc" stroke-width="2" marker-end="url(#arrowPurple)" />
    <text x="165" y="68" text-anchor="middle" class="flow-label" fill="#c084fc">fork()</text>

    <!-- State 1: Running / Runnable (TASK_RUNNING - R) -->
    <g transform="translate(190, 20)">
      <rect width="160" height="110" rx="8" fill="#132a22" stroke="#10b981" stroke-width="2" filter="url(#boxShadow)" />
      <rect width="160" height="26" rx="8" fill="#047857" />
      <text x="80" y="18" text-anchor="middle" class="box-title" fill="#ffffff">RUNNING (R)</text>
      <g transform="translate(12, 38)">
        <text x="0" y="14" class="box-sub" fill="#6ee7b7">TASK_RUNNING</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Executing on CPU</text>
        <text x="0" y="46" class="box-detail" fill="#e2e8f0">&#8226; OR in Run Queue</text>
        <text x="0" y="62" class="box-detail" fill="#94a3b8">waiting for CPU timeslice</text>
      </g>
    </g>

    <!-- State 2: Sleeping (Interruptible - S) -->
    <g transform="translate(420, 20)">
      <rect width="170" height="110" rx="8" fill="#1c2538" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="170" height="26" rx="8" fill="#1d4ed8" />
      <text x="85" y="18" text-anchor="middle" class="box-title" fill="#ffffff">INTERRUPTIBLE (S)</text>
      <g transform="translate(12, 38)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">TASK_INTERRUPTIBLE</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Waiting for I/O / Event</text>
        <text x="0" y="46" class="box-detail" fill="#e2e8f0">&#8226; Wakes on POSIX signals</text>
        <text x="0" y="62" class="box-detail" fill="#94a3b8">Most daemons sleep here</text>
      </g>
    </g>

    <!-- State 3: Uninterruptible Sleep (D) -->
    <g transform="translate(630, 20)">
      <rect width="145" height="110" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="145" height="26" rx="8" fill="#b45309" />
      <text x="72" y="18" text-anchor="middle" class="box-title" fill="#ffffff">DISK SLEEP (D)</text>
      <g transform="translate(12, 38)">
        <text x="0" y="14" class="box-sub" fill="#fde68a">UNINTERRUPTIBLE</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Deep hardware I/O</text>
        <text x="0" y="46" class="box-detail" fill="#e2e8f0">&#8226; Ignores all signals</text>
        <text x="0" y="62" class="box-detail" fill="#ef4444">Cannot kill with SIGKILL</text>
      </g>
    </g>

    <!-- Arrows between Running and Sleep -->
    <path d="M 350 55 L 418 55" stroke="#38bdf8" stroke-width="1.5" marker-end="url(#arrowBlue)" />
    <text x="384" y="48" text-anchor="middle" class="flow-label" font-size="9px">Wait I/O</text>

    <path d="M 418 85 L 352 85" stroke="#34d399" stroke-width="1.5" marker-end="url(#arrowGreen)" />
    <text x="385" y="100" text-anchor="middle" class="flow-label" font-size="9px" fill="#34d399">I/O Ready</text>

    <!-- State 4: Stopped / Traced (T) -->
    <g transform="translate(190, 165)">
      <rect width="160" height="95" rx="8" fill="#242b3d" stroke="#64748b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="160" height="24" rx="8" fill="#334155" />
      <text x="80" y="16" text-anchor="middle" class="box-title" fill="#ffffff">STOPPED (T)</text>
      <g transform="translate(12, 34)">
        <text x="0" y="14" class="box-sub" fill="#cbd5e1">TASK_STOPPED</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Suspended by SIGSTOP / Ctrl+Z</text>
        <text x="0" y="46" class="box-detail" fill="#67e8f9">&#8226; Resumed by SIGCONT (fg/bg)</text>
      </g>
    </g>

    <!-- Arrow Running to Stopped and Back -->
    <path d="M 245 130 L 245 163" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arrowBlue)" />
    <path d="M 290 165 L 290 132" stroke="#34d399" stroke-width="1.5" marker-end="url(#arrowGreen)" />

    <!-- State 5: Zombie / Defunct (Z) -->
    <g transform="translate(420, 165)">
      <rect width="170" height="95" rx="8" fill="#2a1215" stroke="#ef4444" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="170" height="24" rx="8" fill="#991b1b" />
      <text x="85" y="16" text-anchor="middle" class="box-title" fill="#ffffff">ZOMBIE (Z)</text>
      <g transform="translate(12, 34)">
        <text x="0" y="14" class="box-sub" fill="#fca5a5">EXIT_ZOMBIE</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Terminated process</text>
        <text x="0" y="46" class="box-detail" fill="#cbd5e1">&#8226; Parent has not called wait()</text>
        <text x="0" y="60" class="box-detail" fill="#f87171">&#8226; Holds entry in PID table</text>
      </g>
    </g>

    <!-- State 6: Dead / Reaped -->
    <g transform="translate(630, 165)">
      <rect width="145" height="95" rx="8" fill="#141824" stroke="#475569" stroke-width="1.5" />
      <rect width="145" height="24" rx="8" fill="#1e293b" />
      <text x="72" y="16" text-anchor="middle" class="box-title" fill="#94a3b8">TERMINATED (X)</text>
      <g transform="translate(12, 34)">
        <text x="0" y="14" class="box-sub" fill="#64748b">TASK_DEAD</text>
        <text x="0" y="30" class="box-detail" fill="#94a3b8">&#8226; Parent reads exit code</text>
        <text x="0" y="46" class="box-detail" fill="#94a3b8">&#8226; Memory &amp; PID released</text>
      </g>
    </g>

    <!-- Arrow Running to Zombie -->
    <path d="M 350 115 L 420 180" stroke="#f87171" stroke-width="1.5" marker-end="url(#arrowAmber)" />
    <text x="390" y="140" class="flow-label" font-size="9px" fill="#f87171">exit()</text>

    <!-- Arrow Zombie to Dead -->
    <path d="M 590 210 L 628 210" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrowCyan)" />
    <text x="610" y="202" text-anchor="middle" class="flow-label" font-size="9px" fill="#94a3b8">wait()</text>

    <!-- Bottom POSIX Signal Table -->
    <g transform="translate(10, 275)">
      <rect width="765" height="150" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1" />
      <text x="18" y="22" class="box-title" fill="#60a5fa">&#9889; Essential Linux Signals (IPC &amp; Process Control):</text>
      
      <g transform="translate(18, 38)">
        <!-- Header -->
        <text x="0" y="14" class="box-sub" font-weight="700" fill="#93c5fd">Signal</text>
        <text x="110" y="14" class="box-sub" font-weight="700" fill="#93c5fd">Value</text>
        <text x="170" y="14" class="box-sub" font-weight="700" fill="#93c5fd">Action</text>
        <text x="250" y="14" class="box-sub" font-weight="700" fill="#93c5fd">Description / Catchable?</text>
        <path d="M 0 20 L 730 20" stroke="#2563eb" stroke-width="1" />

        <!-- Row 1: SIGHUP -->
        <text x="0" y="38" class="box-sub" fill="#38bdf8">SIGHUP</text>
        <text x="110" y="38" class="box-sub" fill="#cbd5e1">1</text>
        <text x="170" y="38" class="box-detail" fill="#e2e8f0">Terminate / Reload</text>
        <text x="250" y="38" class="box-detail" fill="#cbd5e1">Hangup detected. Daemons use this to reload configs without restarting.</text>

        <!-- Row 2: SIGINT -->
        <text x="0" y="56" class="box-sub" fill="#38bdf8">SIGINT</text>
        <text x="110" y="56" class="box-sub" fill="#cbd5e1">2</text>
        <text x="170" y="56" class="box-detail" fill="#e2e8f0">Interrupt (Ctrl+C)</text>
        <text x="250" y="56" class="box-detail" fill="#cbd5e1">Graceful interruption from terminal keyboard shortcut.</text>

        <!-- Row 3: SIGKILL -->
        <text x="0" y="74" class="box-sub" fill="#f87171" font-weight="700">SIGKILL</text>
        <text x="110" y="74" class="box-sub" fill="#f87171" font-weight="700">9</text>
        <text x="170" y="74" class="box-detail" fill="#f87171" font-weight="700">Immediate Kill</text>
        <text x="250" y="74" class="box-detail" fill="#f87171">CANNOT BE CAUGHT OR IGNORED. Kernel terminates process instantly.</text>

        <!-- Row 4: SIGTERM -->
        <text x="0" y="92" class="box-sub" fill="#4ade80" font-weight="700">SIGTERM</text>
        <text x="110" y="92" class="box-sub" fill="#4ade80">15</text>
        <text x="170" y="92" class="box-detail" fill="#4ade80">Graceful Terminate</text>
        <text x="250" y="92" class="box-detail" fill="#cbd5e1">Default kill signal. Allows process to flush buffers, close files, and clean temp files.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_linux_permission_model() -> str:
    xml = svg_header(
        title="Linux File Permission Model & Ownership",
        category="Linux Administration",
        subtitle="rwx Triads (User, Group, Other), Octal Calculations, and Special Permission Bits",
        height=520,
    )
    xml += '''
  <!-- Main Permission Breakdown -->
  <g transform="translate(30, 75)">
    <!-- ls -l Output Visualization Box -->
    <g transform="translate(0, 0)">
      <rect width="780" height="70" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <text x="20" y="24" class="box-title" fill="#60a5fa">Output of: <tspan fill="#e2e8f0" font-family="monospace">ls -l /var/www/html/index.html</tspan></text>
      
      <!-- Permission String Breakdown Cells -->
      <g transform="translate(20, 36)">
        <!-- File type -->
        <rect x="0" y="0" width="30" height="24" rx="4" fill="#334155" />
        <text x="15" y="16" text-anchor="middle" class="box-sub" font-size="14px" fill="#cbd5e1" font-weight="700">-</text>

        <!-- User rwx -->
        <rect x="36" y="0" width="80" height="24" rx="4" fill="#065f46" stroke="#10b981" stroke-width="1" />
        <text x="76" y="16" text-anchor="middle" class="box-sub" font-size="14px" fill="#6ee7b7" font-weight="700">r w x</text>

        <!-- Group r-x -->
        <rect x="122" y="0" width="80" height="24" rx="4" fill="#1e3a8a" stroke="#3b82f6" stroke-width="1" />
        <text x="162" y="16" text-anchor="middle" class="box-sub" font-size="14px" fill="#93c5fd" font-weight="700">r - x</text>

        <!-- Others r-only -->
        <rect x="208" y="0" width="80" height="24" rx="4" fill="#831843" stroke="#f43f5e" stroke-width="1" />
        <text x="248" y="16" text-anchor="middle" class="box-sub" font-size="14px" fill="#fca5a5" font-weight="700">r - -</text>

        <!-- Links, Owner, Group, Size, Timestamp -->
        <text x="310" y="16" class="box-sub" font-size="13px" fill="#e2e8f0">1</text>
        <text x="340" y="16" class="box-sub" font-size="13px" fill="#6ee7b7" font-weight="700">www-data</text>
        <text x="430" y="16" class="box-sub" font-size="13px" fill="#93c5fd" font-weight="700">www-data</text>
        <text x="520" y="16" class="box-sub" font-size="13px" fill="#e2e8f0">4096</text>
        <text x="580" y="16" class="box-sub" font-size="13px" fill="#cbd5e1">Nov 12 10:30 index.html</text>
      </g>
    </g>

    <!-- Triad Columns: User, Group, Others -->
    <g transform="translate(0, 85)">
      <!-- Column 1: Owner / User (u) -->
      <g transform="translate(0, 0)">
        <rect width="250" height="195" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="250" height="30" rx="8" fill="#047857" />
        <text x="125" y="20" text-anchor="middle" class="box-title" fill="#ffffff">OWNER / USER (u)</text>
        
        <g transform="translate(15, 42)">
          <text x="0" y="14" class="box-sub" fill="#6ee7b7">Applies to the creator / owner</text>
          
          <rect x="0" y="26" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="42" class="box-sub" font-size="11px" fill="#4ade80">r (Read) = 4</text>
          <text x="130" y="42" class="box-detail" fill="#cbd5e1">View file content</text>

          <rect x="0" y="56" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="72" class="box-sub" font-size="11px" fill="#4ade80">w (Write) = 2</text>
          <text x="130" y="72" class="box-detail" fill="#cbd5e1">Modify / edit file</text>

          <rect x="0" y="86" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="102" class="box-sub" font-size="11px" fill="#4ade80">x (Execute) = 1</text>
          <text x="130" y="102" class="box-detail" fill="#cbd5e1">Run binary/script</text>

          <path d="M 0 120 L 220 120" stroke="#047857" stroke-width="1" />
          <text x="0" y="136" class="box-title" font-size="12px" fill="#6ee7b7">Total: 4 + 2 + 1 = 7 (rwx)</text>
        </g>
      </g>

      <!-- Column 2: Group (g) -->
      <g transform="translate(265, 0)">
        <rect width="250" height="195" rx="8" fill="#1c2538" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="250" height="30" rx="8" fill="#1d4ed8" />
        <text x="125" y="20" text-anchor="middle" class="box-title" fill="#ffffff">GROUP MEMBERS (g)</text>

        <g transform="translate(15, 42)">
          <text x="0" y="14" class="box-sub" fill="#93c5fd">Applies to users in assigned group</text>
          
          <rect x="0" y="26" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="42" class="box-sub" font-size="11px" fill="#60a5fa">r (Read) = 4</text>
          <text x="130" y="42" class="box-detail" fill="#cbd5e1">View file content</text>

          <rect x="0" y="56" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="72" class="box-sub" font-size="11px" fill="#94a3b8">- (No Write) = 0</text>
          <text x="130" y="72" class="box-detail" fill="#94a3b8">Cannot modify</text>

          <rect x="0" y="86" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="102" class="box-sub" font-size="11px" fill="#60a5fa">x (Execute) = 1</text>
          <text x="130" y="102" class="box-detail" fill="#cbd5e1">Run binary/script</text>

          <path d="M 0 120 L 220 120" stroke="#1d4ed8" stroke-width="1" />
          <text x="0" y="136" class="box-title" font-size="12px" fill="#93c5fd">Total: 4 + 0 + 1 = 5 (r-x)</text>
        </g>
      </g>

      <!-- Column 3: Others / World (o) -->
      <g transform="translate(530, 0)">
        <rect width="250" height="195" rx="8" fill="#2d1a24" stroke="#f43f5e" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="250" height="30" rx="8" fill="#be123c" />
        <text x="125" y="20" text-anchor="middle" class="box-title" fill="#ffffff">OTHERS / WORLD (o)</text>

        <g transform="translate(15, 42)">
          <text x="0" y="14" class="box-sub" fill="#fca5a5">Applies to all other system users</text>
          
          <rect x="0" y="26" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="42" class="box-sub" font-size="11px" fill="#fb7185">r (Read) = 4</text>
          <text x="130" y="42" class="box-detail" fill="#cbd5e1">View file content</text>

          <rect x="0" y="56" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="72" class="box-sub" font-size="11px" fill="#94a3b8">- (No Write) = 0</text>
          <text x="130" y="72" class="box-detail" fill="#94a3b8">Cannot modify</text>

          <rect x="0" y="86" width="220" height="24" rx="4" fill="#0f172a" />
          <text x="10" y="102" class="box-sub" font-size="11px" fill="#94a3b8">- (No Exec) = 0</text>
          <text x="130" y="102" class="box-detail" fill="#94a3b8">Cannot execute</text>

          <path d="M 0 120 L 220 120" stroke="#be123c" stroke-width="1" />
          <text x="0" y="136" class="box-title" font-size="12px" fill="#fca5a5">Total: 4 + 0 + 0 = 4 (r--)</text>
        </g>
      </g>
    </g>

    <!-- Bottom Reference: Common chmod values & special bits -->
    <g transform="translate(0, 295)">
      <rect width="780" height="135" rx="8" fill="#141824" stroke="#10b981" stroke-width="1" />
      <text x="18" y="22" class="box-title" fill="#34d399">&#128272; Quick Command Reference &amp; Common Octal Permissions:</text>

      <g transform="translate(18, 38)">
        <text x="0" y="14" class="box-sub" fill="#38bdf8">chmod 755 file</text>
        <text x="140" y="14" class="box-detail" fill="#e2e8f0">&#8594; <tspan font-family="monospace">rwxr-xr-x</tspan> : Owner has full rights; Group and Others can read and execute (Scripts, Web dirs)</text>

        <text x="0" y="32" class="box-sub" fill="#38bdf8">chmod 644 file</text>
        <text x="140" y="32" class="box-detail" fill="#e2e8f0">&#8594; <tspan font-family="monospace">rw-r--r--</tspan> : Owner reads &amp; writes; Group and Others read-only (Standard config files, web pages)</text>

        <text x="0" y="50" class="box-sub" fill="#38bdf8">chmod 600 key.pem</text>
        <text x="140" y="50" class="box-detail" fill="#e2e8f0">&#8594; <tspan font-family="monospace">rw-------</tspan> : Private access only. Mandatory for SSH private keys and TLS certificates</text>

        <text x="0" y="68" class="box-sub" fill="#38bdf8">chown user:group file</text>
        <text x="140" y="68" class="box-detail" fill="#e2e8f0">&#8594; Changes file owner user and group ownership simultaneously</text>

        <text x="0" y="86" class="box-sub" fill="#f59e0b">Special Bits:</text>
        <text x="140" y="86" class="box-detail" fill="#cbd5e1"><tspan fill="#f59e0b" font-weight="700">SUID (4xxx)</tspan>: Runs with owner UID (e.g. /usr/bin/passwd) | <tspan fill="#f59e0b" font-weight="700">SGID (2xxx)</tspan>: Inherits group | <tspan fill="#f59e0b" font-weight="700">Sticky Bit (1xxx)</tspan>: /tmp protection</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def build_all_linux_diagrams(output_dir: str) -> List[Tuple[str, str]]:
    """Build and write all 4 Linux SVG diagrams to disk."""
    os.makedirs(output_dir, exist_ok=True)
    diagrams = [
        ("linux_fs_hierarchy.svg", generate_linux_fs_hierarchy()),
        ("linux_boot_process.svg", generate_linux_boot_process()),
        ("linux_process_management.svg", generate_linux_process_management()),
        ("linux_permission_model.svg", generate_linux_permission_model()),
    ]
    results = []
    for filename, content in diagrams:
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        results.append((filename, filepath))
    return results
