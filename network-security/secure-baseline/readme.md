# NSEC-PT01: Build a Secure Device-Management Baseline

- **Platform:** Cisco Packet Tracer (authorized local installation)
- **Date Completed:** 2026-12-27

## Scenario
A small campus access network still accepts unencrypted remote administration. This lab establishes a defensible management baseline before other security controls are added.

## Objectives
- [ ] Relate confidentiality, integrity, and availability (CIA triad) to network-device administration.
- [ ] Configure encrypted SSH management with local authentication.
- [ ] Verify that insecure Telnet access is rejected.

## Network Topology
`Admin-PC (192.168.10.10/24)` — `S1` — `R1 G0/0 (192.168.10.1/24)`

| Device | Interface | IP Address | Subnet Mask | Default Gateway |
| :--- | :--- | :--- | :--- | :--- |
| **Admin-PC** | FastEthernet0 | 192.168.10.10 | 255.255.255.0 | 192.168.10.1 |
| **S1** | Access Switch | N/A | N/A | N/A |
| **R1** | GigabitEthernet0/0 | 192.168.10.1 | 255.255.255.0 | N/A |

![screenshot of network topology](./evidence/topology.png)
*Fig 1: Network Topology*

## Task 1: Address and Verify the Management Path
**Actions Taken:**
- [x] Built the topology using copper straight-through cables.
- [x] Configured `Admin-PC` with IP `192.168.10.10/24` and default gateway `192.168.10.1`.
- [x] Configured `R1` hostname and `G0/0` with `192.168.10.1/24` and enabled it (`no shutdown`).
- [x] Verified connectivity via ping from `Admin-PC` to `R1`.

**Verification (`show ip interface brief` on R1):**

![output of show ip interface brief](./evidence/show_ip_initial.png)
*Output of show interface brief*

![output of ping from pc to R1](./evidence/ping_initial.png)
*output of ping from PC to R1*
---

## Task 2: Create the SSH Identity and Local Administrator
**Actions Taken:**
- [x] Set domain name to `lab.muyezo.local`.
- [x] Created local privilege 15 account `netadmin` with a secret password (lab-only).
- [x] Generated 1024-bit RSA keys.
- [x] Enforced SSH version 2.

**Verification (`show ip ssh` on R1):**
[output of show ip ssh](./evidence/show_ip_ssh_initial.png)


**Observations:**
- [x] SSH is enabled and reports version 2.
- [x] Local username exists without displaying the clear-text secret.
![hashed secret](./evidence/hashed_secret.png)

---

## Task 3: Restrict VTY Access to SSH with Local AAA
**Actions Taken:**
- [x] Configured `login local`, `transport input ssh`, and `exec-timeout 5 0` on `line vty 0 4`.
- [x] Tested SSH connection from `Admin-PC` as `netadmin`.
- [x] Attempted Telnet connection from `Admin-PC` and confirmed rejection.

**Verification (`show running-config | section line vty` on R1):**
[Paste your output here]

**SSH Login Test (Allowed):**
![successful ssh](./evidence/ssh_successful.png)

**Telnet Login Test (Rejected):**
![Telnet rejection](./evidence/telnet_failed.png)

**Observations:**
- [x] SSH login succeeds with the local account.
- [x] Telnet does not open a management session.
- [x] VTY configuration shows `login local` and `transport input ssh`.

---

## Reflection: CIA Triad & Security Baseline
- **Confidentiality:** SSH traffic is encrypted. Telnt traffic is plaintext.
- **Integrity:** SSHv2 
- **Availability:** exec-timeout frees idle sesions for other people to use.

## Checkpoint Saved
- **Filename:**  NSEC-PT01_baseline_verified.pkt