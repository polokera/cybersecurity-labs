# NSEC-PT02: Segment a Campus Network with VLANs and ACLs

- **Platform:** Cisco Packet Tracer (authorized local installation)
- **Date Completed:** 2026-12-27
- **Network Security Engineer:** CSS002923 Jabulani Polokera

## Scenario
A flat departmental LAN places student workstations and an administration server in one broadcast domain. This lab separates them into VLAN trust zones, enables router-on-a-stick inter-VLAN routing, and applies a least-privilege extended ACL to permit only HTTP from the student segment.

## Objectives
- [x] Create separate VLAN trust zones (`STUDENTS` and `ADMIN-SERVERS`).
- [x] Configure router-on-a-stick inter-VLAN routing.
- [x] Apply and verify a least-privilege extended ACL (`STUDENT-TO-ADMIN`).

## Network Topology
`Student-PC (VLAN 10)` — `S1 (2960)` — `R1 G0/0 (.10 / .20)` & `Admin-Server (VLAN 20)`

| Device | Interface | IP Address | Subnet Mask | Default Gateway | VLAN / Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Student-PC** | FastEthernet0 | 10.10.10.10 | 255.255.255.0 | 10.10.10.1 | VLAN 10 (`STUDENTS`) |
| **Admin-Server** | FastEthernet0 | 10.10.20.10 | 255.255.255.0 | 10.10.20.1 | VLAN 20 (`ADMIN-SERVERS`) |
| **S1** | FastEthernet0/1 | N/A | N/A | N/A | Access — VLAN 10 |
| **S1** | FastEthernet0/2 | N/A | N/A | N/A | Access — VLAN 20 |
| **S1** | FastEthernet0/3 | N/A | N/A | N/A | 802.1Q Trunk to R1 |
| **R1** | GigabitEthernet0/0.10 | 10.10.10.1 | 255.255.255.0 | N/A | Subinterface — VLAN 10 |
| **R1** | GigabitEthernet0/0.20 | 10.10.20.1 | 255.255.255.0 | N/A | Subinterface — VLAN 20 |

![screenshot of network topology](./evidence/topology.png)
*Fig 1: Network Topology*

## Task 1: Create VLANs and Access Ports (S1)
**Actions Taken:**
- [x] Created VLAN 10 (`STUDENTS`) and VLAN 20 (`ADMIN-SERVERS`).
- [x] Assigned `F0/1` as an access port in VLAN 10.
- [x] Assigned `F0/2` as an access port in VLAN 20.

**Verification (`show vlan brief` on S1):**
![output of show vlan brief](./evidence/show_vlan_brief.png)
*Output of show vlan brief*

**Observations:**
- [x] VLANs 10 and 20 exist with the intended names.
- [x] Each endpoint port appears under the correct VLAN.

---

## Task 2: Configure Trunk and Routed Gateways (S1 & R1)
**Actions Taken:**
- [x] Configured `S1` `F0/3` as an 802.1Q trunk.
- [x] Enabled `R1` `G0/0` and configured subinterfaces `G0/0.10` and `G0/0.20` with `dot1Q` encapsulation.
- [x] Assigned IP addresses/gateways to `Student-PC` and `Admin-Server` and verified baseline cross-VLAN ping before ACL enforcement.

**Verification (`show interfaces trunk` on S1):**
![output of show interfaces trunk](./evidence/show_trunk.png)
*Output of show interfaces trunk*

**Verification (`show ip interface brief` on R1):**
![output of show ip interface brief](./evidence/show_ip_interface_brief.png)
*Output of show ip interface brief*

**Baseline Ping Test (Before ACL):**
![output of baseline ping](./evidence/ping_before_acl.png)
*Ping from Student-PC to Admin-Server before policy*

**Observations:**
- [x] Switch trunk carries VLANs 10 and 20.
- [x] Both router subinterfaces are `up/up`.
- [x] `Student-PC` reaches `Admin-Server` prior to applying the ACL.

---

## Task 3: Permit HTTP and Deny Other Access (R1)
**Actions Taken:**
- [x] Created extended ACL `STUDENT-TO-ADMIN` permitting TCP port 80 to `10.10.20.10`, denying other VLAN 10-to-VLAN 20 traffic, and permitting remaining traffic.
- [x] Applied `STUDENT-TO-ADMIN` inbound on `G0/0.10`.
- [x] Tested HTTP access and ICMP ping from `Student-PC` to `10.10.20.10`.

**Verification (`show access-lists STUDENT-TO-ADMIN` on R1):**
![output of show access-lists](./evidence/show_acl.png)
*ACL counters after HTTP and ping tests*

**HTTP Access Test (Allowed):**
![successful http](./evidence/broswer_after_acl.png)
*Student-PC loading http://10.10.20.10*

**ICMP Ping Test (Denied):**
![ping blocked](./evidence/ping_after_acl.png)
*Ping from Student-PC to Admin-Server rejected*

**Observations:**
- [x] `Student-PC` can open the server HTTP page.
- [x] `Student-PC` cannot ping `10.10.20.10`.
- [x] Permit and deny match counters increased after testing.

---

## Reflection: Segmentation & Least Privilege
- **VLAN Trust Zones:** VLANs create separate broadcast domains. inter-vlan communication requires a router and at the router, different restrictions can be placed( such as ACLs) which prevent lateral movement during a breach.
- **Router-on-a-Stick Tradeoff:** Subinterfaces save physical ports, but G0/0 is a single point of failure. All the vlans also share the bandwidth of the trunk port
- **ACL Placement & Order:** ACL is placed at G0/0.10 because this is the interface closest to Student VLAN. THis follows the rule that the ACL should be placed as close to the source as possible. This catches and drops unwanted packets before they enter the router and use up resources. Permit ip any any is placed at the end because ACLs have a default deny ip any any at the bottom so If it was ommitted all traffic not matching the permit rules above would be dropped. (This depends on the context but in this case this is undesirable behaviour).



## Checkpoint Saved
- **Filename:** `NSEC-PT02-segmentation-policy.pkt`