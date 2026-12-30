# IPsec Site-to-Site VPN

**Platform:** Cisco Packet Tracer (Authorized Local Installation)  
**Checkpoint File:** `NSEC-PT04-site-to-site-ipsec.pkt`  
**Status:** [ ] In Progress | [ ] Complete  
**Date Completed:** [YYYY-MM-DD]

---

## Lab Overview

**Scenario:** Two campus sites (**Site A** and **Site B**) exchange administrative data across an untrusted routed link (`198.51.100.0/30`). This lab configures a Site-to-Site IPsec VPN to provide confidentiality and integrity between the two private LANs while keeping private addressing reachable.

### Objectives
- [ ] Build the two-site baseline and confirm static routing before enabling IPsec.
- [ ] Define interesting traffic using mirrored ACLs.
- [ ] Configure matching IKE and IPsec policies on both peers (`R1` and `R2`).
- [ ] Verify the tunnel using Security Association (SA) counters rather than ping alone.
- [ ] Document limitations of the lab-only PSK, cryptographic choices, and Packet Tracer simulation.

---

## Topology & Addressing Plan

`SiteA-PC` — `R1 (G0/0)` | `R1 (G0/1)` `198.51.100.1/30` — `R2 (G0/1)` `198.51.100.2/30` | `R2 (G0/0)` — `SiteB-PC`

- **R1:** Local VPN endpoint (`LAN 1`: `10.30.10.0/24`)
- **R2:** Remote VPN endpoint (`LAN 2`: `10.30.20.0/24`)

| Device | Interface | IP Address | Subnet Mask | Default Gateway | Role / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SiteA-PC** | NIC | `10.30.10.10` | `255.255.255.0` | `10.30.10.1` | Site A host (adjust if needed) |
| **R1** | `G0/0` | `10.30.10.1` | `255.255.255.0` | N/A | Site A LAN gateway |
| **R1** | `G0/1` | `198.51.100.1` | `255.255.255.252` | N/A | Transit-facing interface |
| **R2** | `G0/1` | `198.51.100.2` | `255.255.255.252` | N/A | Transit-facing interface |
| **R2** | `G0/0` | `10.30.20.1` | `255.255.255.0` | N/A | Site B LAN gateway |
| **SiteB-PC** | NIC | `10.30.20.10` | `255.255.255.0` | `10.30.20.1` | Site B host (adjust if needed) |

---

## Prerequisites & Security License

On ISR G2 routers (such as Cisco 2900 series) that require a security package before crypto commands are accepted:

```cisco
configure terminal
license boot module c2900 technology-package securityk9
end
copy running-config startup-config
reload
```

> **Note:** Check your Packet Tracer router model and IOS release first. If the simulator lacks a command, document the policy design and verification interpretation for your lecturer.

---

## Task 01: Baseline Addressing & Static Routing

Configure interfaces, host gateways, and reciprocal static routes before applying IPsec.

```cisco
! R1
configure terminal
interface g0/0
 ip address 10.30.10.1 255.255.255.0
 no shutdown
exit
interface g0/1
 ip address 198.51.100.1 255.255.255.252
 no shutdown
exit
ip route 10.30.20.0 255.255.255.0 198.51.100.2
end

! R2
configure terminal
interface g0/0
 ip address 10.30.20.1 255.255.255.0
 no shutdown
exit
interface g0/1
 ip address 198.51.100.2 255.255.255.252
 no shutdown
exit
ip route 10.30.10.0 255.255.255.0 198.51.100.1
end
```

- [ ] `show ip interface brief` shows all required interfaces `up/up`.
- [ ] `show ip route` shows static routes to the remote LAN on both routers.
- [ ] `SiteA-PC` can ping `SiteB-PC` prior to IPsec configuration.

```text
[Paste baseline show ip route, show ip interface brief, and ping output here]
```

---

## Task 02: IPsec Configuration & Command Breakdown

### R1 Reference Configuration
```cisco
configure terminal
access-list 110 permit ip 10.30.10.0 0.0.0.255 10.30.20.0 0.0.0.255
crypto isakmp policy 10
 encr aes
 authentication pre-share
 group 2
exit
crypto isakmp key LabOnly-VpnKey address 198.51.100.2
crypto ipsec transform-set NSEC-SET esp-aes esp-sha-hmac
crypto map NSEC-MAP 10 ipsec-isakmp
 set peer 198.51.100.2
 set transform-set NSEC-SET
 match address 110
interface g0/1
 crypto map NSEC-MAP
end
```

### R2 Mirrored Configuration
Mirror the ACL source/destination networks, peer address, and PSK target IP on `R2`:

```cisco
configure terminal
access-list 110 permit ip 10.30.20.0 0.0.0.255 10.30.10.0 0.0.0.255
crypto isakmp policy 10
 encr aes
 authentication pre-share
 group 2
exit
crypto isakmp key LabOnly-VpnKey address 198.51.100.1
crypto ipsec transform-set NSEC-SET esp-aes esp-sha-hmac
crypto map NSEC-MAP 10 ipsec-isakmp
 set peer 198.51.100.1
 set transform-set NSEC-SET
 match address 110
interface g0/1
 crypto map NSEC-MAP
end
```

### Command Breakdown

- `access-list 110 permit ip 10.30.10.0 0.0.0.255 10.30.20.0 0.0.0.255`: Defines "interesting traffic" between Site A (`10.30.10.0/24`) and Site B (`10.30.20.0/24`). Must be mirrored on `R2`.
- `crypto isakmp policy 10`: Creates IKE Phase 1 policy priority `10` (lower numbers have higher priority) to negotiate management-plane parameters before IPsec SAs are built.
- `encr aes`: Selects AES encryption for IKE Phase 1 negotiation.
- `authentication pre-share`: Uses a pre-shared key (PSK) for peer authentication (`LabOnly-VpnKey` in this lab).
- `group 2`: Selects Diffie-Hellman Group 2 for key exchange. **Weak for production**; prefer modern groups where supported.
- `crypto isakmp key LabOnly-VpnKey address 198.51.100.2`: Binds the lab-only PSK to peer `R2` (`198.51.100.2`).
- `crypto ipsec transform-set NSEC-SET esp-aes esp-sha-hmac`: Creates IPsec Phase 2 transform set `NSEC-SET` (arbitrary name) using ESP with AES encryption and SHA-HMAC integrity checking.
- `crypto map NSEC-MAP 10 ipsec-isakmp`: Creates crypto map `NSEC-MAP` sequence `10` for IKE-negotiated IPsec.
- `set peer 198.51.100.2`: Sets the remote VPN endpoint IP address.
- `set transform-set NSEC-SET`: Attaches the Phase 2 transform set to the crypto map entry.
- `match address 110`: Binds ACL `110` so only matching traffic triggers the tunnel.
- `interface g0/1` + `crypto map NSEC-MAP`: Applies the policy to the transit-facing interface.

---

## Task 03: Verification & SA Counter Evidence

Run verification commands before and after sending repeated pings between `SiteA-PC` and `SiteB-PC`:

```cisco
show crypto isakmp sa
show crypto ipsec sa
show crypto map
```

| Router | Counter | Before Traffic | After Traffic | Increased? |
| :--- | :--- | :--- | :--- | :--- |
| **R1** | `#pkts encaps` | `[0]` | `[ ]` | [ ] Yes / [ ] No |
| **R1** | `#pkts decrypt` | `[0]` | `[ ]` | [ ] Yes / [ ] No |
| **R2** | `#pkts encaps` | `[0]` | `[ ]` | [ ] Yes / [ ] No |
| **R2** | `#pkts decrypt` | `[0]` | `[ ]` | [ ] Yes / [ ] No |

```text
[Paste show crypto isakmp sa output here]
```

```text
[Paste show crypto ipsec sa output here]
```

```text
[Paste show crypto map output here]
```

---

## Security Interpretation & Limitations

- **Why ping alone is insufficient:** Reachability only confirms Layer 3 routing; SA encapsulation/decapsulation counters are required to show traffic entered and exited the IPsec tunnel.
- **Lab-only key & production upgrades:** `LabOnly-VpnKey` and DH Group 2 are unsuitable for production. Production designs favor stronger algorithms/DH groups, IKEv2 where supported, certificate/PKI authentication or rotated high-entropy PSKs, and strict replay/integrity controls.
- **Simulator limitations:** Packet Tracer validates policy logic and control-plane state transitions, not real-world cryptographic assurance, hardware offload, or full packet-capture inspection.

---

## Troubleshooting Notes

**Symptom:** Hosts still ping each other, but IPsec encapsulation counters stay at `0`.

- **Checks:** `show access-lists 110` (mirrored subnets), `show crypto map` (peer IP, transform set, ACL match, `G0/1` attachment), `show running-config | include crypto isakmp` (PSK and peer IP).
- **Root Cause:** [Document mismatch]
- **Resolution:** [Document fix without altering the addressing plan]