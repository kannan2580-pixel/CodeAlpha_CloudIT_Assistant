"""
DevOps Architecture SVG Diagrams Generator for AI Cloud & IT Support Assistant.
Produces 6 accurate, professional, dark-themed SVG diagrams for DevOps Automation:
1. devops_docker_architecture.svg - Docker Client, Daemon, Containers, Images & Registry
2. devops_container_lifecycle.svg - Container States: Created, Running, Paused, Stopped & Removed
3. devops_kubernetes_architecture.svg - K8s Control Plane & Worker Node Components
4. devops_jenkins_architecture.svg - Jenkins Controller & Distributed Build Agents
5. devops_cicd_pipeline.svg - Continuous Integration & Continuous Delivery Pipeline
6. devops_workflow.svg - DevOps Infinity Loop: Plan, Code, Build, Test, Deploy & Monitor
"""

import os
from typing import List, Tuple
from .generate_diagrams import svg_header, svg_footer


def generate_devops_docker_architecture() -> str:
    xml = svg_header(
        title="Docker Engine Architecture & Core Subsystems",
        category="DevOps Automation",
        subtitle="Docker Client CLI, Docker Host Daemon (dockerd, containerd), Images, Containers & Registry",
        height=520,
    )
    xml += '''
  <!-- Docker Architecture Three-Tier Canvas -->
  <g transform="translate(25, 75)">
    <!-- 1. Docker Client Box (Left) -->
    <g transform="translate(0, 30)">
      <rect width="180" height="300" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="180" height="30" rx="8" fill="#1d4ed8" />
      <text x="90" y="20" text-anchor="middle" class="box-title" fill="#ffffff">DOCKER CLIENT</text>

      <g transform="translate(15, 45)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">User CLI &amp; Docker Desktop</text>
        
        <rect x="0" y="26" width="150" height="32" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="75" y="46" text-anchor="middle" class="box-sub" font-size="11px" fill="#60a5fa">docker build</text>

        <rect x="0" y="66" width="150" height="32" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="75" y="86" text-anchor="middle" class="box-sub" font-size="11px" fill="#60a5fa">docker pull</text>

        <rect x="0" y="106" width="150" height="32" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="75" y="126" text-anchor="middle" class="box-sub" font-size="11px" fill="#60a5fa">docker run</text>

        <rect x="0" y="146" width="150" height="32" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="75" y="166" text-anchor="middle" class="box-sub" font-size="11px" fill="#60a5fa">docker compose</text>

        <text x="0" y="205" class="box-detail" fill="#cbd5e1">&#8226; Communicates via</text>
        <text x="0" y="222" class="box-detail" fill="#38bdf8">REST API over Unix</text>
        <text x="0" y="238" class="box-detail" fill="#94a3b8">socket or TCP port 2375</text>
      </g>
    </g>

    <!-- Arrow Client to Daemon -->
    <path d="M 180 180 L 226 180" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- 2. Docker Host Box (Center) -->
    <g transform="translate(230, 10)">
      <rect width="360" height="340" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="360" height="30" rx="8" fill="#0e7490" />
      <text x="180" y="20" text-anchor="middle" class="box-title" fill="#ffffff">DOCKER HOST (dockerd)</text>

      <!-- Docker Daemon Inner Banner -->
      <g transform="translate(15, 42)">
        <rect width="330" height="42" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="165" y="20" text-anchor="middle" class="box-title" font-size="12px" fill="#22d3ee">Docker Daemon (dockerd / containerd)</text>
        <text x="165" y="34" text-anchor="middle" class="box-detail" fill="#cbd5e1">Builds images, manages storage drivers (overlay2), configures veth bridges</text>
      </g>

      <!-- Sub-section: Local Images -->
      <g transform="translate(15, 96)">
        <rect width="155" height="150" rx="6" fill="#0f172a" stroke="#155e75" stroke-width="1" />
        <text x="77" y="18" text-anchor="middle" class="box-sub" fill="#67e8f9" font-weight="700">Images (Read-Only)</text>
        
        <rect x="8" y="28" width="139" height="26" rx="4" fill="#164e63" />
        <text x="77" y="45" text-anchor="middle" class="box-detail" fill="#e0f2fe">nginx:alpine</text>

        <rect x="8" y="58" width="139" height="26" rx="4" fill="#164e63" />
        <text x="77" y="75" text-anchor="middle" class="box-detail" fill="#e0f2fe">python:3.11-slim</text>

        <rect x="8" y="88" width="139" height="26" rx="4" fill="#164e63" />
        <text x="77" y="105" text-anchor="middle" class="box-detail" fill="#e0f2fe">redis:7-bullseye</text>

        <text x="8" y="132" class="box-detail" font-size="9px" fill="#94a3b8">Immutable union layers</text>
      </g>

      <!-- Sub-section: Running Containers -->
      <g transform="translate(190, 96)">
        <rect width="155" height="150" rx="6" fill="#0f172a" stroke="#10b981" stroke-width="1" />
        <text x="77" y="18" text-anchor="middle" class="box-sub" fill="#4ade80" font-weight="700">Containers (R/W)</text>

        <rect x="8" y="28" width="139" height="26" rx="4" fill="#064e3b" />
        <text x="77" y="45" text-anchor="middle" class="box-detail" fill="#d1fae5">web-proxy (80:80)</text>

        <rect x="8" y="58" width="139" height="26" rx="4" fill="#064e3b" />
        <text x="77" y="75" text-anchor="middle" class="box-detail" fill="#d1fae5">api-app (8000:80)</text>

        <rect x="8" y="88" width="139" height="26" rx="4" fill="#064e3b" />
        <text x="77" y="105" text-anchor="middle" class="box-detail" fill="#d1fae5">cache-db (6379)</text>

        <text x="8" y="132" class="box-detail" font-size="9px" fill="#94a3b8">Writable thin layer + namespaces</text>
      </g>

      <!-- Volumes & Networking Strip inside Host -->
      <g transform="translate(15, 260)">
        <rect width="330" height="65" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="12" y="18" class="box-sub" font-size="10.5px" fill="#a5f3fc">&#128190; Storage Volumes &amp; Virtual Bridge:</text>
        <text x="12" y="34" class="box-detail" fill="#cbd5e1">&#8226; Persistent Data: <tspan fill="#34d399">/var/lib/docker/volumes/</tspan> mounts</text>
        <text x="12" y="52" class="box-detail" fill="#cbd5e1">&#8226; Network: <tspan fill="#67e8f9">docker0</tspan> bridge default subnet 172.17.0.0/16</text>
      </g>
    </g>

    <!-- Arrow Host to Registry -->
    <path d="M 590 180 L 636 180" stroke="#a855f7" stroke-width="2" marker-end="url(#arrowPurple)" />

    <!-- 3. Registry Box (Right) -->
    <g transform="translate(640, 30)">
      <rect width="150" height="300" rx="8" fill="#1e1b2e" stroke="#8b5cf6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="150" height="30" rx="8" fill="#6d28d9" />
      <text x="75" y="20" text-anchor="middle" class="box-title" fill="#ffffff">REGISTRY</text>

      <g transform="translate(12, 45)">
        <text x="0" y="14" class="box-sub" fill="#e9d5ff">Image Store</text>

        <rect x="0" y="26" width="126" height="46" rx="4" fill="#2e1065" stroke="#7c3aed" stroke-width="1" />
        <text x="63" y="44" text-anchor="middle" class="box-sub" font-size="10px" fill="#ddd6fe">Docker Hub</text>
        <text x="63" y="58" text-anchor="middle" class="box-detail" font-size="9px" fill="#a78bfa">hub.docker.com</text>

        <rect x="0" y="80" width="126" height="46" rx="4" fill="#2e1065" stroke="#7c3aed" stroke-width="1" />
        <text x="63" y="98" text-anchor="middle" class="box-sub" font-size="10px" fill="#ddd6fe">AWS ECR</text>
        <text x="63" y="112" text-anchor="middle" class="box-detail" font-size="9px" fill="#a78bfa">Private Enterprise</text>

        <rect x="0" y="134" width="126" height="46" rx="4" fill="#2e1065" stroke="#7c3aed" stroke-width="1" />
        <text x="63" y="152" text-anchor="middle" class="box-sub" font-size="10px" fill="#ddd6fe">GitHub / Harbor</text>
        <text x="63" y="166" text-anchor="middle" class="box-detail" font-size="9px" fill="#a78bfa">ghcr.io</text>

        <text x="0" y="205" class="box-detail" fill="#cbd5e1">&#8226; Push custom images</text>
        <text x="0" y="222" class="box-detail" fill="#cbd5e1">&#8226; Pull base images</text>
        <text x="0" y="238" class="box-detail" fill="#c084fc">Semantic tags (v1.0)</text>
      </g>
    </g>

    <!-- Key Concept Banner at Bottom -->
    <g transform="translate(0, 365)">
      <rect width="790" height="65" rx="8" fill="#141824" stroke="#8b5cf6" stroke-width="1.2" />
      <text x="18" y="20" class="box-title" fill="#c084fc">&#128161; Containers vs Virtual Machines (VMs):</text>
      <text x="18" y="38" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Containers share Host OS Kernel:</tspan> Lightweight (megabytes), sub-second startup, isolated via Linux namespaces (PID, net, ipc, mnt, uts) &amp; cgroups (CPU, RAM limits).</text>
      <text x="18" y="54" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#38bdf8" font-weight="700">Virtual Machines require Hypervisor:</tspan> Each VM runs its own heavy guest OS kernel (gigabytes), slower boot, full hardware virtualization overhead.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_devops_container_lifecycle() -> str:
    xml = svg_header(
        title="Docker Container Lifecycle & State Transitions",
        category="DevOps Automation",
        subtitle="Created &#8594; Running &#8594; Paused &#8594; Stopped &#8594; Removed States and CLI Commands",
        height=520,
    )
    xml += '''
  <!-- Lifecycle State Machine Canvas -->
  <g transform="translate(30, 75)">
    <!-- State 1: CREATED -->
    <g transform="translate(20, 130)">
      <rect width="140" height="95" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="140" height="26" rx="8" fill="#1d4ed8" />
      <text x="70" y="18" text-anchor="middle" class="box-title" fill="#ffffff">CREATED</text>
      <g transform="translate(10, 36)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#93c5fd">docker create</text>
        <text x="0" y="30" class="box-detail" fill="#cbd5e1">&#8226; Writable layer ready</text>
        <text x="0" y="46" class="box-detail" fill="#cbd5e1">&#8226; Namespaces allocated</text>
      </g>
    </g>

    <!-- Transition: docker create -->
    <path d="M 0 175 L 18 175" stroke="#3b82f6" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- Transition: docker start (Created -> Running) -->
    <path d="M 160 160 L 268 160" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />
    <text x="214" y="150" text-anchor="middle" class="flow-label" fill="#34d399">docker start</text>

    <!-- State 2: RUNNING (Center) -->
    <g transform="translate(270, 115)">
      <rect width="180" height="125" rx="8" fill="#132a22" stroke="#10b981" stroke-width="2" filter="url(#boxShadow)" />
      <rect width="180" height="28" rx="8" fill="#047857" />
      <text x="90" y="19" text-anchor="middle" class="box-title" fill="#ffffff">RUNNING</text>
      <g transform="translate(12, 40)">
        <text x="0" y="14" class="box-sub" fill="#6ee7b7">docker run</text>
        <text x="0" y="30" class="box-detail" fill="#e2e8f0">&#8226; Main process active (PID 1)</text>
        <text x="0" y="46" class="box-detail" fill="#e2e8f0">&#8226; CPU &amp; RAM being consumed</text>
        <text x="0" y="62" class="box-detail" fill="#cbd5e1">&#8226; Serving network requests</text>
      </g>
    </g>

    <!-- State 3: PAUSED (Top) -->
    <g transform="translate(270, 0)">
      <rect width="180" height="80" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="180" height="24" rx="8" fill="#b45309" />
      <text x="90" y="17" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">PAUSED</text>
      <g transform="translate(12, 34)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#fde68a">docker pause</text>
        <text x="0" y="28" class="box-detail" fill="#cbd5e1">&#8226; Processes frozen via cgroups freezer</text>
      </g>
    </g>

    <!-- Transitions Running <-> Paused -->
    <path d="M 330 115 L 330 82" stroke="#fbbf24" stroke-width="1.8" marker-end="url(#arrowAmber)" />
    <text x="290" y="100" class="flow-label" font-size="9px" fill="#fbbf24">pause</text>

    <path d="M 390 80 L 390 113" stroke="#34d399" stroke-width="1.8" marker-end="url(#arrowGreen)" />
    <text x="400" y="100" class="flow-label" font-size="9px" fill="#34d399">unpause</text>

    <!-- State 4: STOPPED / EXITED (Right) -->
    <g transform="translate(530, 130)">
      <rect width="150" height="95" rx="8" fill="#2a1215" stroke="#ef4444" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="150" height="26" rx="8" fill="#991b1b" />
      <text x="75" y="18" text-anchor="middle" class="box-title" fill="#ffffff">STOPPED / EXITED</text>
      <g transform="translate(10, 36)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#fca5a5">docker stop / exit code</text>
        <text x="0" y="30" class="box-detail" fill="#cbd5e1">&#8226; Main process dead</text>
        <text x="0" y="46" class="box-detail" fill="#cbd5e1">&#8226; Writable layer intact</text>
      </g>
    </g>

    <!-- Transition Running -> Stopped -->
    <path d="M 450 160 L 528 160" stroke="#f87171" stroke-width="2" marker-end="url(#arrowAmber)" />
    <text x="490" y="152" text-anchor="middle" class="flow-label" font-size="10px" fill="#f87171">stop (15 &#8594; 9)</text>

    <!-- Transition Stopped -> Running (restart) -->
    <path d="M 530 185 Q 490 215 450 185" stroke="#34d399" stroke-width="1.8" fill="none" marker-end="url(#arrowGreen)" />
    <text x="490" y="222" text-anchor="middle" class="flow-label" font-size="9.5px" fill="#34d399">docker restart</text>

    <!-- State 5: REMOVED / DELETED -->
    <g transform="translate(530, 260)">
      <rect width="150" height="70" rx="8" fill="#141824" stroke="#64748b" stroke-width="1.5" />
      <rect width="150" height="24" rx="8" fill="#334155" />
      <text x="75" y="17" text-anchor="middle" class="box-title" font-size="12px" fill="#94a3b8">REMOVED</text>
      <g transform="translate(10, 34)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#94a3b8">docker rm</text>
        <text x="0" y="28" class="box-detail" fill="#64748b">Disk layers permanently deleted</text>
      </g>
    </g>

    <!-- Arrow Stopped to Removed -->
    <path d="M 605 225 L 605 258" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arrowCyan)" />
    <text x="635" y="244" class="flow-label" font-size="9px" fill="#94a3b8">rm</text>

    <!-- Summary Box at Bottom -->
    <g transform="translate(10, 345)">
      <rect width="760" height="85" rx="8" fill="#141824" stroke="#8b5cf6" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#c084fc">&#9889; Graceful Termination Sequence (SIGTERM &#8594; SIGKILL):</text>
      <text x="20" y="42" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">docker stop:</tspan> Sends SIGTERM (15) to PID 1, waits 10s default grace period for app to flush connections, then sends SIGKILL (9) if still running.</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#f87171" font-weight="700">docker kill:</tspan> Skips grace period, immediately sends SIGKILL (9) uncatchable signal.</text>
      <text x="20" y="76" class="box-detail" fill="#cbd5e1">&#8226; <tspan fill="#4ade80" font-weight="700">Ephemeral Persistence:</tspan> When a container is removed, all unmounted data in its writable layer is lost. Persist critical data using named volumes (<tspan font-family="monospace">-v my_data:/var/lib/mysql</tspan>).</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_devops_kubernetes_architecture() -> str:
    xml = svg_header(
        title="Kubernetes Cluster Architecture: Control Plane & Worker Nodes",
        category="DevOps Automation",
        subtitle="kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy, CRI & Pods",
        height=520,
    )
    xml += '''
  <!-- Kubernetes Architecture Canvas -->
  <g transform="translate(25, 75)">
    <!-- 1. Control Plane (Master Node - Left) -->
    <g transform="translate(0, 0)">
      <rect width="320" height="340" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="320" height="30" rx="8" fill="#1d4ed8" />
      <text x="160" y="20" text-anchor="middle" class="box-title" fill="#ffffff">CONTROL PLANE (Master)</text>

      <g transform="translate(15, 42)">
        <!-- kube-apiserver (Heart of K8s) -->
        <rect x="0" y="0" width="290" height="52" rx="6" fill="#1e3a8a" stroke="#38bdf8" stroke-width="1.5" />
        <text x="145" y="22" text-anchor="middle" class="box-title" font-size="12px" fill="#ffffff">kube-apiserver</text>
        <text x="145" y="38" text-anchor="middle" class="box-detail" fill="#bae6fd">Central REST gateway; validates &amp; configures all objects</text>

        <!-- etcd Key-Value Store -->
        <rect x="0" y="60" width="290" height="48" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="145" y="20" text-anchor="middle" class="box-sub" fill="#60a5fa" font-weight="700">etcd Cluster</text>
        <text x="145" y="36" text-anchor="middle" class="box-detail" fill="#cbd5e1">Consistent, distributed key-value store for cluster state</text>

        <!-- kube-scheduler -->
        <rect x="0" y="116" width="290" height="48" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="145" y="20" text-anchor="middle" class="box-sub" fill="#60a5fa" font-weight="700">kube-scheduler</text>
        <text x="145" y="36" text-anchor="middle" class="box-detail" fill="#cbd5e1">Assigns unassigned Pods to Nodes based on resource specs</text>

        <!-- kube-controller-manager -->
        <rect x="0" y="172" width="290" height="48" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="145" y="20" text-anchor="middle" class="box-sub" fill="#60a5fa" font-weight="700">kube-controller-manager</text>
        <text x="145" y="36" text-anchor="middle" class="box-detail" fill="#cbd5e1">Runs Node, Deployment, ReplicaSet, Endpoints controllers</text>

        <!-- cloud-controller-manager -->
        <rect x="0" y="228" width="290" height="48" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="145" y="20" text-anchor="middle" class="box-sub" fill="#60a5fa" font-weight="700">cloud-controller-manager</text>
        <text x="145" y="36" text-anchor="middle" class="box-detail" fill="#cbd5e1">Integrates AWS/GCP LoadBalancers, VPC routes &amp; EBS volumes</text>
      </g>
    </g>

    <!-- Communication Arrow between API Server and Worker Node -->
    <path d="M 320 68 L 388 68" stroke="#38bdf8" stroke-width="2" marker-start="url(#arrowBlue)" marker-end="url(#arrowBlue)" />
    <text x="354" y="60" text-anchor="middle" class="flow-label" font-size="9px">TLS (6443)</text>

    <!-- 2. Worker Node (Right) -->
    <g transform="translate(390, 0)">
      <rect width="400" height="340" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="400" height="30" rx="8" fill="#0e7490" />
      <text x="200" y="20" text-anchor="middle" class="box-title" fill="#ffffff">WORKER NODE (Compute Host)</text>

      <g transform="translate(15, 42)">
        <!-- Node Agent: kubelet -->
        <rect x="0" y="0" width="175" height="52" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="87" y="20" text-anchor="middle" class="box-sub" fill="#67e8f9" font-weight="700">kubelet</text>
        <text x="87" y="36" text-anchor="middle" class="box-detail" font-size="9.5px" fill="#cbd5e1">Node agent ensuring Pods run</text>

        <!-- Network Proxy: kube-proxy -->
        <rect x="190" y="0" width="180" height="52" rx="6" fill="#083344" stroke="#155e75" stroke-width="1" />
        <text x="90" y="20" text-anchor="middle" class="box-sub" fill="#67e8f9" font-weight="700">kube-proxy</text>
        <text x="90" y="36" text-anchor="middle" class="box-detail" font-size="9.5px" fill="#cbd5e1">Maintains iptables/IPVS rules</text>

        <!-- Container Runtime CRI -->
        <rect x="0" y="60" width="370" height="38" rx="6" fill="#0f172a" stroke="#0e7490" stroke-width="1" />
        <text x="185" y="24" text-anchor="middle" class="box-sub" font-size="11px" fill="#a5f3fc">Container Runtime (CRI): containerd / CRI-O</text>

        <!-- Pod 1 -->
        <g transform="translate(0, 106)">
          <rect width="180" height="170" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.5" />
          <rect width="180" height="24" rx="6" fill="#047857" />
          <text x="90" y="17" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">Pod: web-deployment-1</text>
          
          <g transform="translate(10, 32)">
            <text x="0" y="14" class="box-sub" font-size="10px" fill="#6ee7b7">IP: 10.244.1.45</text>
            <rect x="0" y="22" width="160" height="36" rx="4" fill="#064e3b" />
            <text x="80" y="38" text-anchor="middle" class="box-detail" fill="#ffffff">Container: nginx</text>
            <text x="80" y="50" text-anchor="middle" class="box-detail" font-size="9px" fill="#a7f3d0">Port 80</text>

            <rect x="0" y="64" width="160" height="36" rx="4" fill="#064e3b" />
            <text x="80" y="80" text-anchor="middle" class="box-detail" fill="#ffffff">Sidecar: log-shipper</text>
            <text x="80" y="92" text-anchor="middle" class="box-detail" font-size="9px" fill="#a7f3d0">FluentBit</text>

            <text x="0" y="120" class="box-detail" font-size="9px" fill="#cbd5e1">Shares IPC, UTS &amp; Net</text>
          </g>
        </g>

        <!-- Pod 2 -->
        <g transform="translate(190, 106)">
          <rect width="180" height="170" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.5" />
          <rect width="180" height="24" rx="6" fill="#047857" />
          <text x="90" y="17" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">Pod: api-service-2</text>

          <g transform="translate(10, 32)">
            <text x="0" y="14" class="box-sub" font-size="10px" fill="#6ee7b7">IP: 10.244.1.46</text>
            <rect x="0" y="22" width="160" height="36" rx="4" fill="#064e3b" />
            <text x="80" y="38" text-anchor="middle" class="box-detail" fill="#ffffff">Container: nodejs-api</text>
            <text x="80" y="50" text-anchor="middle" class="box-detail" font-size="9px" fill="#a7f3d0">Port 3000</text>

            <rect x="0" y="64" width="160" height="36" rx="4" fill="#064e3b" />
            <text x="80" y="80" text-anchor="middle" class="box-detail" fill="#ffffff">Volume: secret-token</text>
            <text x="80" y="92" text-anchor="middle" class="box-detail" font-size="9px" fill="#a7f3d0">tmpfs</text>

            <text x="0" y="120" class="box-detail" font-size="9px" fill="#cbd5e1">Isolated cgroup slice</text>
          </g>
        </g>
      </g>
    </g>

    <!-- Key Concept Banner at Bottom -->
    <g transform="translate(0, 350)">
      <rect width="790" height="75" rx="8" fill="#141824" stroke="#06b6d4" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#22d3ee">&#127919; Core Kubernetes Networking Principles:</text>
      <text x="20" y="42" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Every Pod gets its own IP:</tspan> Pods can communicate with all other Pods across all nodes without NAT (CNI plugins: Calico, Flannel, AWS VPC CNI).</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Services (ClusterIP, NodePort, LoadBalancer):</tspan> Provide stable virtual IP &amp; DNS name load balancing across ephemeral dynamic Pod IPs.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_devops_jenkins_architecture() -> str:
    xml = svg_header(
        title="Jenkins Master-Agent Distributed Build Architecture",
        category="DevOps Automation",
        subtitle="Jenkins Controller Scheduling, Pipeline Orchestration & Distributed Cross-Platform Agents",
        height=520,
    )
    xml += '''
  <!-- Jenkins Master-Agent Canvas -->
  <g transform="translate(25, 75)">
    <!-- Jenkins Controller / Master (Left) -->
    <g transform="translate(0, 10)">
      <rect width="270" height="325" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="270" height="30" rx="8" fill="#1d4ed8" />
      <text x="135" y="20" text-anchor="middle" class="box-title" fill="#ffffff">JENKINS CONTROLLER (Master)</text>

      <g transform="translate(15, 42)">
        <text x="0" y="14" class="box-sub" fill="#93c5fd">Central Automation Server</text>

        <rect x="0" y="26" width="240" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="46" class="box-sub" font-size="11px" fill="#60a5fa">Web UI &amp; REST API</text>
        <text x="12" y="60" class="box-detail" fill="#cbd5e1">Port 8080: User dashboard &amp; webhooks</text>

        <rect x="0" y="76" width="240" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="96" class="box-sub" font-size="11px" fill="#60a5fa">Pipeline Engine &amp; Schedulers</text>
        <text x="12" y="110" class="box-detail" fill="#cbd5e1">Parses Jenkinsfile (Declarative/Scripted)</text>

        <rect x="0" y="126" width="240" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="146" class="box-sub" font-size="11px" fill="#60a5fa">Plugin Architecture</text>
        <text x="12" y="160" class="box-detail" fill="#cbd5e1">Git, Docker, Kubernetes, Slack, Sonar</text>

        <rect x="0" y="176" width="240" height="42" rx="4" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="196" class="box-sub" font-size="11px" fill="#60a5fa">Build History &amp; Artifacts</text>
        <text x="12" y="210" class="box-detail" fill="#cbd5e1">$JENKINS_HOME workspace storage</text>

        <text x="0" y="240" class="box-title" font-size="11.5px" fill="#f59e0b">&#9888; Security Best Practice:</text>
        <text x="0" y="258" class="box-detail" fill="#cbd5e1">Set Controller executors = 0;</text>
        <text x="0" y="272" class="box-detail" fill="#4ade80">Delegate 100% of builds to agents.</text>
      </g>
    </g>

    <!-- Branching arrows from Controller to Agents -->
    <path d="M 270 95 L 348 95" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 270 175 L 348 175" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />
    <path d="M 270 255 L 348 255" stroke="#c084fc" stroke-width="2" marker-end="url(#arrowPurple)" />

    <!-- Distributed Build Agents Column (Right) -->
    <g transform="translate(350, 10)">
      <!-- Agent 1: Linux Build Agent (SSH) -->
      <g transform="translate(0, 0)">
        <rect width="440" height="100" rx="6" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="440" height="24" rx="6" fill="#047857" />
        <text x="15" y="17" class="box-title" font-size="11px" fill="#ffffff">Agent 1: Linux Ubuntu Worker (SSH Launcher)</text>
        <text x="350" y="17" class="box-sub" font-size="10px" fill="#a7f3d0">Label: [linux-heavy]</text>

        <g transform="translate(15, 36)">
          <text x="0" y="14" class="box-sub" fill="#6ee7b7">Host: 10.0.1.20 | 8 vCPU / 32 GB RAM</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Runs heavy C++/Go builds, kernel modules, unit testing suites</text>
          <text x="0" y="50" class="box-detail" fill="#94a3b8">&#8226; Connected via permanent bidirectional SSH key authentication</text>
        </g>
      </g>

      <!-- Agent 2: Docker Dynamic Agent (Socket/DinD) -->
      <g transform="translate(0, 110)">
        <rect width="440" height="100" rx="6" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="440" height="24" rx="6" fill="#0e7490" />
        <text x="15" y="17" class="box-title" font-size="11px" fill="#ffffff">Agent 2: Kubernetes Ephemeral Pod Agent (JNLP / Inbound)</text>
        <text x="350" y="17" class="box-sub" font-size="10px" fill="#a5f3fc">Label: [k8s-dynamic]</text>

        <g transform="translate(15, 36)">
          <text x="0" y="14" class="box-sub" fill="#67e8f9">Spawned on-demand inside Kubernetes cluster</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Spin up isolated Pod per build; destroyed automatically upon completion</text>
          <text x="0" y="50" class="box-detail" fill="#94a3b8">&#8226; Zero idle resource waste; auto-scales dynamically with build queue depth</text>
        </g>
      </g>

      <!-- Agent 3: Windows / Specialized Agent -->
      <g transform="translate(0, 220)">
        <rect width="440" height="105" rx="6" fill="#1e1b2e" stroke="#8b5cf6" stroke-width="1.5" filter="url(#boxShadow)" />
        <rect width="440" height="24" rx="6" fill="#6d28d9" />
        <text x="15" y="17" class="box-title" font-size="11px" fill="#ffffff">Agent 3: Windows Server / Security Scanner</text>
        <text x="350" y="17" class="box-sub" font-size="10px" fill="#e9d5ff">Label: [security-audit]</text>

        <g transform="translate(15, 36)">
          <text x="0" y="14" class="box-sub" fill="#c084fc">Dedicated Node: SonarQube, Trivy, Snyk, .NET builds</text>
          <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Runs SAST (Static Analysis Security Testing) and container vulnerability scanning</text>
          <text x="0" y="50" class="box-detail" fill="#94a3b8">&#8226; Reports automated pass/fail quality gates back to Controller</text>
        </g>
      </g>
    </g>

    <!-- Key Takeaway Banner at Bottom -->
    <g transform="translate(0, 345)">
      <rect width="790" height="75" rx="8" fill="#141824" stroke="#3b82f6" stroke-width="1.2" />
      <text x="20" y="22" class="box-title" fill="#60a5fa">&#128640; Distributed Build Benefits:</text>
      <text x="20" y="42" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Scalability:</tspan> Controller handles job orchestration; actual CPU/RAM intensive builds execute concurrently across hundreds of nodes.</text>
      <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Platform Isolation:</tspan> Targeted pipelines use label selectors (<tspan font-family="monospace">agent { label 'linux-heavy' }</tspan>) to run jobs in clean tailored environments.</text>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_devops_cicd_pipeline() -> str:
    xml = svg_header(
        title="Automated CI/CD End-to-End Pipeline Workflow",
        category="DevOps Automation",
        subtitle="Source Git Commit &#8594; Build &#8594; Automated Test &#8594; Package &#8594; Staging &#8594; Production Deploy",
        height=520,
    )
    xml += '''
  <!-- CI/CD Horizontal Stages Canvas -->
  <g transform="translate(25, 75)">
    <!-- Stage 1: Source Code -->
    <g transform="translate(0, 0)">
      <rect width="118" height="230" rx="8" fill="#141c2e" stroke="#3b82f6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#1d4ed8" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">1. SOURCE</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#93c5fd">Git / GitHub</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Developer PR</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">or main branch merge</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Webhook Trigger</text>
        <text x="0" y="84" class="box-detail" fill="#94a3b8">emits event payload</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; Branch rules</text>
        <text x="0" y="120" class="box-detail" fill="#94a3b8">protect production</text>
      </g>
    </g>

    <!-- Arrow 1 to 2 -->
    <path d="M 120 115 L 132 115" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />

    <!-- Stage 2: Build & Compile -->
    <g transform="translate(134, 0)">
      <rect width="118" height="230" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#047857" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">2. BUILD</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#6ee7b7">Compile &amp; Package</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Fetch dependencies</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(npm, pip, maven)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Compile source</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; Multi-stage</text>
        <text x="0" y="104" class="box-detail" fill="#6ee7b7">docker build -t</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Linting checks</text>
      </g>
    </g>

    <!-- Arrow 2 to 3 -->
    <path d="M 254 115 L 266 115" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />

    <!-- Stage 3: Automated Testing -->
    <g transform="translate(268, 0)">
      <rect width="118" height="230" rx="8" fill="#2d2218" stroke="#f59e0b" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#b45309" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">3. TEST</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#fde68a">Quality Gates</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Unit Testing</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(PyTest, Jest)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Integration Tests</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; SAST Scan</text>
        <text x="0" y="104" class="box-detail" fill="#fde68a">(SonarQube)</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; Fail pipeline on</text>
        <text x="0" y="140" class="box-detail" fill="#f87171">test regression</text>
      </g>
    </g>

    <!-- Arrow 3 to 4 -->
    <path d="M 388 115 L 400 115" stroke="#fbbf24" stroke-width="2" marker-end="url(#arrowAmber)" />

    <!-- Stage 4: Artifact Release -->
    <g transform="translate(402, 0)">
      <rect width="118" height="230" rx="8" fill="#271c36" stroke="#8b5cf6" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#6d28d9" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">4. RELEASE</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#ddd6fe">Artifact Registry</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Trivy Image Scan</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">(CVE vulnerabilities)</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Immutable Tag</text>
        <text x="0" y="84" class="box-detail" fill="#ddd6fe">:sha-9d8f3b</text>
        <text x="0" y="104" class="box-detail" fill="#cbd5e1">&#8226; Push to ECR /</text>
        <text x="0" y="120" class="box-detail" fill="#cbd5e1">Nexus / Artifactory</text>
      </g>
    </g>

    <!-- Arrow 4 to 5 -->
    <path d="M 522 115 L 534 115" stroke="#c084fc" stroke-width="2" marker-end="url(#arrowPurple)" />

    <!-- Stage 5: Deploy to Staging -->
    <g transform="translate(536, 0)">
      <rect width="118" height="230" rx="8" fill="#132431" stroke="#06b6d4" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#0e7490" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">5. STAGING</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#a5f3fc">Pre-Prod Test</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Deploy Helm chart</text>
        <text x="0" y="48" class="box-detail" fill="#94a3b8">to Staging K8s</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; E2E Smoke Tests</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; Load &amp; stress</text>
        <text x="0" y="104" class="box-detail" fill="#a5f3fc">performance test</text>
        <text x="0" y="124" class="box-detail" fill="#cbd5e1">&#8226; QA signoff</text>
      </g>
    </g>

    <!-- Arrow 5 to 6 -->
    <path d="M 656 115 L 668 115" stroke="#22d3ee" stroke-width="2" marker-end="url(#arrowCyan)" />

    <!-- Stage 6: Deploy to Production -->
    <g transform="translate(670, 0)">
      <rect width="118" height="230" rx="8" fill="#132a22" stroke="#10b981" stroke-width="1.5" filter="url(#boxShadow)" />
      <rect width="118" height="28" rx="8" fill="#047857" />
      <text x="59" y="18" text-anchor="middle" class="box-title" font-size="11px" fill="#ffffff">6. PROD DEPLOY</text>

      <g transform="translate(10, 40)">
        <text x="0" y="14" class="box-sub" font-size="10px" fill="#6ee7b7">Live Traffic</text>
        <text x="0" y="32" class="box-detail" fill="#cbd5e1">&#8226; Blue/Green or</text>
        <text x="0" y="48" class="box-detail" fill="#4ade80">Rolling Update</text>
        <text x="0" y="68" class="box-detail" fill="#cbd5e1">&#8226; Zero Downtime</text>
        <text x="0" y="88" class="box-detail" fill="#cbd5e1">&#8226; Instant Rollback</text>
        <text x="0" y="104" class="box-detail" fill="#94a3b8">on alert trigger</text>
        <text x="0" y="124" class="box-detail" fill="#6ee7b7">&#8226; Prometheus alert</text>
      </g>
    </g>
  </g>

  <!-- Difference between CI and CD Banner -->
  <g transform="translate(25, 325)">
    <rect width="788" height="95" rx="8" fill="#141824" stroke="#8b5cf6" stroke-width="1.2" />
    <text x="20" y="24" class="box-title" fill="#c084fc">&#9878; CI vs Continuous Delivery vs Continuous Deployment:</text>
    <text x="20" y="44" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#38bdf8" font-weight="700">Continuous Integration (CI - Stages 1 to 3):</tspan> Automatically builds and validates developer code commits multiple times a day.</text>
    <text x="20" y="60" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#34d399" font-weight="700">Continuous Delivery (CD):</tspan> Software is always in a releasable state and pushed to Staging automatically; production deploy requires <tspan fill="#fbbf24">manual approval</tspan>.</text>
    <text x="20" y="76" class="box-detail" fill="#e2e8f0">&#8226; <tspan fill="#4ade80" font-weight="700">Continuous Deployment:</tspan> Every change that passes all automated test stages is automatically pushed directly to live Production with zero human intervention.</text>
  </g>
'''
    xml += svg_footer()
    return xml


def generate_devops_workflow() -> str:
    xml = svg_header(
        title="The DevOps Lifecycle & Toolchain Infinity Loop",
        category="DevOps Automation",
        subtitle="Plan &#8594; Code &#8594; Build &#8594; Test &#8594; Release &#8594; Deploy &#8594; Operate &#8594; Monitor (Feedback Loop)",
        height=520,
    )
    xml += '''
  <!-- DevOps Infinity Loop Layout Canvas -->
  <g transform="translate(30, 75)">
    <!-- Left Loop: Development (Plan, Code, Build, Test) -->
    <g transform="translate(0, 0)">
      <rect width="370" height="260" rx="12" fill="#141c2e" stroke="#3b82f6" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="370" height="30" rx="12" fill="#1d4ed8" />
      <text x="185" y="20" text-anchor="middle" class="box-title" fill="#ffffff">DEVELOPMENT (DEV)</text>

      <!-- 1. Plan -->
      <g transform="translate(15, 42)">
        <rect width="165" height="95" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#60a5fa">1. PLAN</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Agile &amp; Requirements</text>
        <text x="12" y="56" class="box-detail" fill="#cbd5e1">&#8226; Jira, Confluence, Linear</text>
        <text x="12" y="74" class="box-detail" fill="#94a3b8">&#8226; Sprint backlog &amp; roadmaps</text>
      </g>

      <!-- 2. Code -->
      <g transform="translate(190, 42)">
        <rect width="165" height="95" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#60a5fa">2. CODE</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Version Control</text>
        <text x="12" y="56" class="box-detail" fill="#cbd5e1">&#8226; Git, GitHub, GitLab</text>
        <text x="12" y="74" class="box-detail" fill="#94a3b8">&#8226; VS Code, Pull Requests</text>
      </g>

      <!-- 3. Build -->
      <g transform="translate(15, 148)">
        <rect width="165" height="95" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#60a5fa">3. BUILD</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Compilation &amp; Containers</text>
        <text x="12" y="56" class="box-detail" fill="#cbd5e1">&#8226; Docker, Gradle, Webpack</text>
        <text x="12" y="74" class="box-detail" fill="#94a3b8">&#8226; Artifact generation</text>
      </g>

      <!-- 4. Test -->
      <g transform="translate(190, 148)">
        <rect width="165" height="95" rx="6" fill="#0f172a" stroke="#1e3a8a" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#60a5fa">4. TEST</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#93c5fd">Verification &amp; Quality</text>
        <text x="12" y="56" class="box-detail" fill="#cbd5e1">&#8226; PyTest, Selenium, Sonar</text>
        <text x="12" y="74" class="box-detail" fill="#94a3b8">&#8226; Quality gates &amp; security</text>
      </g>
    </g>

    <!-- Center Bridge: Feedback and Continuous Delivery Flow -->
    <g transform="translate(370, 70)">
      <path d="M 0 40 L 40 40" stroke="#34d399" stroke-width="3" marker-end="url(#arrowGreen)" />
      <text x="20" y="28" text-anchor="middle" class="flow-label" font-size="10px" fill="#34d399">Release</text>

      <path d="M 40 100 L 0 100" stroke="#fbbf24" stroke-width="3" marker-end="url(#arrowAmber)" />
      <text x="20" y="125" text-anchor="middle" class="flow-label" font-size="10px" fill="#fbbf24">Feedback</text>
    </g>

    <!-- Right Loop: Operations (Release, Deploy, Operate, Monitor) -->
    <g transform="translate(410, 0)">
      <rect width="370" height="260" rx="12" fill="#132a22" stroke="#10b981" stroke-width="1.8" filter="url(#boxShadow)" />
      <rect width="370" height="30" rx="12" fill="#047857" />
      <text x="185" y="20" text-anchor="middle" class="box-title" fill="#ffffff">OPERATIONS (OPS)</text>

      <!-- 5. Release -->
      <g transform="translate(15, 42)">
        <rect width="165" height="95" rx="6" fill="#064e3b" stroke="#059669" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#6ee7b7">5. RELEASE</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#a7f3d0">CI/CD Orchestration</text>
        <text x="12" y="56" class="box-detail" fill="#e2e8f0">&#8226; Jenkins, GitHub Actions</text>
        <text x="12" y="74" class="box-detail" fill="#cbd5e1">&#8226; Version tagging &amp; registry</text>
      </g>

      <!-- 6. Deploy -->
      <g transform="translate(190, 42)">
        <rect width="165" height="95" rx="6" fill="#064e3b" stroke="#059669" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#6ee7b7">6. DEPLOY</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#a7f3d0">Infrastructure as Code</text>
        <text x="12" y="56" class="box-detail" fill="#e2e8f0">&#8226; Terraform, Ansible, Helm</text>
        <text x="12" y="74" class="box-detail" fill="#cbd5e1">&#8226; Kubernetes, ArgoCD GitOps</text>
      </g>

      <!-- 7. Operate -->
      <g transform="translate(15, 148)">
        <rect width="165" height="95" rx="6" fill="#064e3b" stroke="#059669" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#6ee7b7">7. OPERATE</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#a7f3d0">Runtime Reliability</text>
        <text x="12" y="56" class="box-detail" fill="#e2e8f0">&#8226; Auto-scaling, Self-healing</text>
        <text x="12" y="74" class="box-detail" fill="#cbd5e1">&#8226; SRE disaster recovery</text>
      </g>

      <!-- 8. Monitor -->
      <g transform="translate(190, 148)">
        <rect width="165" height="95" rx="6" fill="#064e3b" stroke="#059669" stroke-width="1" />
        <text x="12" y="20" class="box-title" font-size="12px" fill="#6ee7b7">8. MONITOR</text>
        <text x="12" y="38" class="box-sub" font-size="10px" fill="#a7f3d0">Observability &amp; Logs</text>
        <text x="12" y="56" class="box-detail" fill="#e2e8f0">&#8226; Prometheus, Grafana, ELK</text>
        <text x="12" y="74" class="box-detail" fill="#cbd5e1">&#8226; Real-time alerts to Devs</text>
      </g>
    </g>

    <!-- Bottom Culture Banner -->
    <g transform="translate(0, 280)">
      <rect width="780" height="140" rx="8" fill="#141824" stroke="#8b5cf6" stroke-width="1.2" />
      <text x="20" y="24" class="box-title" fill="#c084fc">&#129309; The DevOps Cultural Shift: CALMS Framework:</text>
      
      <g transform="translate(20, 42)">
        <text x="0" y="14" class="box-sub" fill="#38bdf8">C - Culture:</text>
        <text x="120" y="14" class="box-detail" fill="#e2e8f0">Shared ownership, blameless postmortems, empathy between Development and Operations teams.</text>

        <text x="0" y="32" class="box-sub" fill="#34d399">A - Automation:</text>
        <text x="120" y="32" class="box-detail" fill="#e2e8f0">Automate repetitive toil: testing, provisioning (IaC), builds, vulnerability scans, and deployments.</text>

        <text x="0" y="50" class="box-sub" fill="#fbbf24">L - Lean:</text>
        <text x="120" y="50" class="box-detail" fill="#e2e8f0">Small incremental batch sizes, short cycle times, and minimal work in progress (WIP).</text>

        <text x="0" y="68" class="box-sub" fill="#c084fc">M - Measurement:</text>
        <text x="120" y="68" class="box-detail" fill="#e2e8f0">Track DORA metrics: Deployment Frequency, Lead Time for Changes, Change Failure Rate, Time to Restore.</text>

        <text x="0" y="86" class="box-sub" fill="#f43f5e">S - Sharing:</text>
        <text x="120" y="86" class="box-detail" fill="#e2e8f0">Open feedback loops, cross-functional documentation, shared incident channels.</text>
      </g>
    </g>
  </g>
'''
    xml += svg_footer()
    return xml


def build_all_devops_diagrams(output_dir: str) -> List[Tuple[str, str]]:
    """Build and write all 6 DevOps SVG diagrams to disk."""
    os.makedirs(output_dir, exist_ok=True)
    diagrams = [
        ("devops_docker_architecture.svg", generate_devops_docker_architecture()),
        ("devops_container_lifecycle.svg", generate_devops_container_lifecycle()),
        ("devops_kubernetes_architecture.svg", generate_devops_kubernetes_architecture()),
        ("devops_jenkins_architecture.svg", generate_devops_jenkins_architecture()),
        ("devops_cicd_pipeline.svg", generate_devops_cicd_pipeline()),
        ("devops_workflow.svg", generate_devops_workflow()),
    ]
    results = []
    for filename, content in diagrams:
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        results.append((filename, filepath))
    return results

