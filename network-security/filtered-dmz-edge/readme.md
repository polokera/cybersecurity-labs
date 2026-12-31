# NSEC-PT03: Implement a Filtered DMZ Edge

- **Platform:** Cisco Packet Tracer
- **Saved Topology:** `NSEC-PT03-filtered-dmz.pkt`
- **Network Security Engineer:** CSS002923 Jabulani Polokera 
## Scenario & Objective
Expose `Web-Server` (HTTP/TCP 80) to `External-PC` while blocking direct access from `External-PC` to `Staff-PC`, then document egress and stateful improvements.

## Addressing & Topology
| Zone | Subnet | Router Interface | Gateway | Endpoint | Endpoint IP |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Inside | `10.20.10.0/24` | `G0/0` | `10.20.10.1` | `Staff-PC` | `10.20.10.10` |
| DMZ | `10.20.20.0/24` | `G0/1` | `10.20.20.1` | `Web-Server` | `10.20.20.10` |
| Outside | `203.0.113.0/24` | `G0/2` | `203.0.113.1` | `External-PC` | `203.0.113.10` |

## Group 1 — Zone Addressing & Baseline Reachability
- [X ] R1 interfaces configured & `no shutdown`
- [X ] Endpoints configured with IP & default gateway
- [X ] `show ip interface brief` shows all interfaces `up/up`
- [x ] Baseline pings verified

![Screenshot shoing ip interfaces](./evidence/show_ip_interface_brief.png)

## Group 2 — Ingress Policy (`OUTSIDE-IN`) & Verification
- [X ] HTTP enabled on `Web-Server`
- [X ] Extended ACL `OUTSIDE-IN` applied inbound on `G0/2`
- [X ] HTTP works from `External-PC` to `Web-Server`
- [X ] Ping from `External-PC` to `Staff-PC` and `Web-Server` blocked
- [X ] ACL hit counters captured (`show access-lists OUTSIDE-IN`)

![Screenshot showing acl hit counters](./evidence/acl_hit_counters.png)

## Group 3 — Egress Policy Matrix & Stateful Comparison
### Required Flows
- **Inside → Outside:** 
DNS(UDP/TCP) port 53 -> For domain name resolution.
NTP(UDP) port 123 -> for clock sync
- **DMZ → Inside:** 
Default none
- **DMZ → Outside:** 
DNS(udp/tcp) port 53
HTTPS (tcp) port 443


### Stateless ACL vs. Stateful Firewall
- Limitations observed in this lab: 
Packets are judged in isolation. No context ptentially blocking important stuff.

- Where stateful inspection improves the design:
Provides context and awareness. Allows return traffic to pass without needing new rules
