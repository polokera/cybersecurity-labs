# Network Security Lab: Protect Inter-Site Traffic with IPsec

**Network Security Engineer:** CSS002923 Jabulani Polokera

**Tool:** Cisco Packet Tracer  
**Checkpoint File:** `NSEC-PT04-site-to-site-ipsec.pkt`  
**Date:** 23 November 2026.

## 1. Lab Objective & Topology
Protect administrative traffic between two private campus LANs (`10.30.10.0/24` and `10.30.20.0/24`) crossing an untrusted transit link (`198.51.100.0/30`) using a Site-to-Site IPsec VPN.

| Device | Interface | IP Address | Subnet Mask | Default Gateway |
| :--- | :--- | :--- | :--- | :--- |
| **SiteA-PC** | `f0/0` | `10.30.10.10`| `255.255.255.0` | `10.30.10.1`|
| **R1** | `G0/0` (LAN) |`10.30.10.1` | `255.255.255.0` | N/A |
| **R1** | `G0/1` (Transit) | `198.51.100.1` | `255.255.255.252` | N/A |
| **R2** | `G0/1` (Transit) | `198.51.100.2` | `255.255.255.252` | N/A |
| **R2** | `G0/0` (LAN) |`10.30.20.1` | `255.255.255.0` | N/A |
| **SiteB-PC** | `f0/0` | `10.30.20.10`| `255.255.255.0` |`10.30.20.1` |

![topology](./evidence/topology.png)
---

## 2. Phase 1: Routed Baseline (Unencrypted)
- [x] Interfaces addressed and brought up (`no shutdown`)
- [x] PC default gateways configured
- [x] Static routes added on R1 and R2
![R1](./evidence/r1_interfaces_routes.png)

**R1 interfaces up and routes configured**

![R2](./evidence/r2_interfaces_routes.png)

**R2 interfaces up and routes configured**
- [x] Ping verified from `SiteA-PC` to `SiteB-PC`

### Verification Output (`show ip route` / Ping)

![ping output](./evidence/ping%20_output_step1.png)

## 3. Phase 2: IPsec & IKE Configuration
- [x] Mirrored interesting-traffic ACLs (`access-list 110`) configured on R1 and R2
- [x] Matching IKE Phase 1 policy (`crypto isakmp policy 10`) configured
- [x] Lab-only pre-shared key set (`LabOnly-VpnKey`) pointing to peer transit IP
- [x] Matching transform set (`NSEC-SET`) created
- [x] Crypto map (`NSEC-MAP`) bound to `G0/1` on both routers

### Key Status (`show crypto isakmp sa`)
![crypto](./evidence/crypto_ipsec.png)

## 4. Phase 3: Verification & Counter Evidence
| Metric | Before Traffic (R1) | After Traffic (R1) | Before Traffic (R2) | After Traffic (R2) |
| :--- | :--- | :--- | :--- | :--- |
| **#pkts encaps** |7 | 11|6| 10|
| **#pkts encrypt** |7|11|6| 10|
| **#pkts decaps** | 6| 10| 7| 11|
| **#pkts decrypt** |6 | 10|7| 11| 

### Security Interpretation & Production Limitations
- **Why ping alone doesn't prove encryption:** ping only shows layer 3 routing not enryption.
- **Why this lab setup is not production-ready (keys, algorithms, simulator):** Uses IKEv1 and diffie-Hellman group 2 which is weak by modern standards.
- **Production improvements I would make:** Use IKEv1. Better key storage

---
