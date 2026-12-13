# 🏠 Homelab Infrastructure

This repository contains the GitOps-managed configuration for all the self-hosted services on my homelab Kubernetes cluster using K3s

## Overview

This repository follows a GitOps approach to manage and automate the infrastructure and services running in my homelab. All Kubernetes manifests and Helm releases are stored and version-controlled here, making it easy to replicate, recover, and scale the setup.

Originally, I ran everything with Docker and Docker Compose. But as my setup grew in complexity, I decided to migrate to Kubernetes.

Admittedly, this is overkill for a homelab - but that's kind of the point. This project is my playground for learning Kubernetes through hands-on experience, while also powering the self-hosted services I use every day.

## Cluster Architecture

```mermaid
flowchart TB
  subgraph Access["Remote Access"]
    Public["Public Users / TVs"] --> CF["Cloudflare Tunnel (cloudflared)"]
    Private["Phone & Laptop"] --> TS["Tailscale Mesh (Split DNS + /32 Grants)"]
  end

  subgraph Cluster["Kubernetes Cluster (K3s + Cilium + Traefik + Flux)"]
    subgraph Laptop["Dell Laptop"]
      CP["K3s Control Plane\nMonitoring & Tailscale Operator"]
    end

    subgraph Proxmox["Proxmox VE Host (2.5GbE)"]
      Worker["K3s Worker VM\nApps + Local NVMe SSD + Intel iGPU\nTailscale /32 Subnet Router"]
      PiHole["Pi-hole LXC\nLocal DNS (*.homelab)"]
    end
  end

  subgraph NAS["TrueNAS SCALE NAS (UGREEN DXP4800 Plus, 2.5GbE)"]
    ZFS["2x12 TB ZFS Mirror (tank)\nMedia + Backups + Snapshots"]
    TSNAS["Tailscale App\nHA Break-Glass /32 Router"]
  end

  CF --> Worker
  TS -->|"kubectl API Proxy"| CP
  TS -->|"Primary /32 Routes"| Worker
  TS -.->|"HA Failover (~15s)"| TSNAS
  TSNAS -.-> Proxmox
  Worker -->|"NFSv4.2 (Media)"| ZFS
  Proxmox -->|"Nightly vzdump"| ZFS
  CP <--> Worker
```


## Core Apps & Tools

### Apps

Services i use everyday
<table>
    <tr>
        <th>Logo</th>
        <th>Name</th>
        <th>Description</th>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/jellyfin.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://jellyfin.org/">Jellyfin</a>
    </td>
    <td>The Open-Source Media System</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/jellyseerr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://docs.jellyseerr.dev/">Jellyseerr</a>
    </td>
    <td>Requests manager for media library</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/immich.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://immich.app/">Immich</a>
    </td>
    <td>Self-hosted photo and video backup</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/n8n.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://n8n.io/">n8n</a>
    </td>
    <td>Secure, AI-native workflow automation</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/vaultwarden.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://github.com/dani-garcia/vaultwarden">Vaultwarden</a>
    </td>
    <td>Password Manager</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/authentik.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://goauthentik.io/">Authentik</a>
    </td>
    <td>Identity provider</td>
    </tr>
</table>

### Media Automation

The *arr stack that keeps the media library running
<table>
    <tr>
        <th>Logo</th>
        <th>Name</th>
        <th>Description</th>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/sonarr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://sonarr.tv/">Sonarr</a>
    </td>
    <td>TV series collection manager</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/radarr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://radarr.video/">Radarr</a>
    </td>
    <td>Movie collection manager</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/prowlarr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://prowlarr.com/">Prowlarr</a>
    </td>
    <td>Indexer manager for the *arr apps</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/bazarr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://www.bazarr.media/">Bazarr</a>
    </td>
    <td>Subtitle management for movies and TV</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/qbittorrent.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://www.qbittorrent.org/">qBittorrent</a>
    </td>
    <td>BitTorrent download client</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/sabnzbd.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://sabnzbd.org/">SABnzbd</a>
    </td>
    <td>Usenet download client</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/notifiarr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://notifiarr.com/">Notifiarr</a>
    </td>
    <td>Notifications hub for the media stack</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/tracearr.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://github.com/connorgallopo/tracearr">Tracearr</a>
    </td>
    <td>Analytics and tracking for the *arr stack</td>
    </tr>
</table>

### Infrastructure

Everything needed to run my cluster & deploy my applications
<table>
    <tr>
        <th>Logo</th>
        <th>Name</th>
        <th>Description</th>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/flux-cd.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://fluxcd.io/">Flux-CD</a>
    </td>
    <td>My GitOps solution of choice</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/renovate.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://docs.renovatebot.com/">Renovate</a>
    </td>
    <td>Automated dependency updates.</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/cilium.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://cilium.io/">Cilium</a>
    </td>
    <td>eBPF-based networking, security, and observability (CNI)</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/traefik-proxy.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://traefik.io/">Traefik</a>
    </td>
    <td>Ingress controller / reverse proxy</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/cert-manager.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://cert-manager.io/">cert-manager</a>
    </td>
    <td>Automated TLS certificate management</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://github.com/kubernetes-sigs/external-dns/blob/master/docs/img/external-dns.png?raw=true" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://github.com/kubernetes-sigs/external-dns">External DNS</a>
    </td>
    <td>External DNS manager for Kubernetes</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://avatars.githubusercontent.com/u/68335991?v=4" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://external-secrets.io/">External Secrets Operator</a>
    </td>
    <td>Syncs secrets from AWS Parameter Store into Kubernetes</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQSObhWW7gEGNs1r3kbEXIeWuIDC74C6p5RVQ&s" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://aws.amazon.com/systems-manager/features/#Parameter_Store">AWS Parameter Store</a>
    </td>
    <td>Centralized secret storage for the cluster</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://avatars.githubusercontent.com/u/129185620?s=200&v=4" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://github.com/getsops/sops">SOPS</a>
    </td>
    <td>Simple And Flexible Tool For Managing Secrets</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/cloudflare.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://developers.cloudflare.com/cloudflare-one">Cloudflare Zero Trust</a>
    </td>
    <td>Used for private tunnels to expose public services</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/tailscale.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://tailscale.com/">Tailscale</a>
    </td>
    <td>Private remote-access VPN</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/prometheus.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://prometheus.io/">Prometheus</a>
    </td>
    <td>Metrics and monitoring for your systems and services</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/grafana.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://grafana.com/">Grafana</a>
    </td>
    <td>Platform for visualizing metrics</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/proxmox.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://www.proxmox.com/en/">Proxmox</a>
    </td>
    <td>Open-source Hypervisor</td>
    </tr>
    <tr>
    <td>
        <img width="34" src="https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/truenas-scale.svg" style="padding-top:6px;">
        </td>
        <td>
        <a href="https://www.truenas.com/truenas-scale/">TrueNAS SCALE</a>
    </td>
    <td>Dedicated ZFS storage server</td>
    </tr>
</table>

## Infrastructure Specs

### Control Plane

**Dell Vostro Laptop**

- **CPU:** Intel Core i5-8265U
- **Memory:** 8 GB DDR4 RAM
- **Storage:** 256GB SSD
- **OS:** Ubuntu Server

### Worker Node

- **CPU:** Intel Core i7-8700
- **Memory:** 16 GB DDR4 RAM
- **Storage:** Local NVMe SSD (app configs & databases)
- **Network:** 2.5GbE
- **Hypervisor:** Proxmox VE
- **OS:** Ubuntu Server (running in VM)

### NAS

**UGREEN DXP4800 Plus**

- **CPU:** Intel Pentium Gold 8505
- **Memory:** 8 GB DDR5 RAM
- **Storage:** 2x12 TB HDD ZFS mirror
- **OS:** TrueNAS SCALE

## My Goals in this Project

- Automate and version all infrastructure and services  
- Ensure reproducibility and recoverability  
- Improve DevOps skills using real-world tools and patterns  
- Provide secure, performant, and resilient home services
