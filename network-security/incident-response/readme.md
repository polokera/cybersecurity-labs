# NSEC-PT06: Simulated Network-Security Incident Response

## Incident Metadata
- **Network Security Engineer** `CSS002923` Jabulani Polokera
- **Lab Code:** NSEC-PT06 (150 min · Cisco Packet Tracer)
- **Date / Time:** 24 December 2026
- **Initial (Unchanged) Topology Filename:** `NSEC-pt03-filtered-dmz.pkt`
- **Working Copy Filename:** `NSEC-pt06-incident-response-initial.pkt`
- **Recovered Topology Filename:** `NSEC-PT06-incident-response-working.pkt`
- **Approved Policy:** Outside hosts may **only** access HTTP (port 80) on the DMZ web server. Outside-to-inside traffic to the internal staff host / admin service must be denied.
- **Safety Boundary:** Authorised local Packet Tracer copy only; no real targets, no exploitation, no credential exposure.

---

## Topology & Addressing Summary
| Zone / Host | Role | IP Address / Subnet | Connected Router Interface |
| :--- | :--- | :--- | :--- |
| Outside | External test host |203.0.113.10/24 |R1 G0/2|
| DMZ | DMZ web server |10.20.20.10/24 |R1 G0/1|
| Inside | Internal staff host / admin service |10.20.10.10 |R1 G0/0|


---

## Phase 1: Detect & Analyse (Before Changes)

### 1.1 File Preservation & Setup
- [x] Opened lecturer-prepared disposable copy of Lab 3 three-zone topology (did **not** overwrite original).
- [x] If no faulty file was supplied, reproduced the fault by placing a broad outside-to-inside permit above the intended deny and saved as the incident copy.
- [x] Saved a working copy under a new filename before running changes.

### 1.2 Symptom Reproduction
- **Source IP (Outside):** 203.0.113.10
- **Destination IP (Internal):** 10.20.10.10
- **Protocol / Port:** ICMP (ping)
- **Command / Test Used:** ping 10.20.10.10
- **Observed Result:** 10.20.10.10 replied (against the rules)

### 1.3 Initial Evidence Captured (Sanitized)

#### `show ip interface brief`
![screenshot showing interfaces](./evidence/original_if.png)


#### `show access-lists`
![original acl](./evidence/original_acl.png)


- **Phase 1 Checkpoint:** Original incident copy untouched; symptom reproducible; source, destination, protocol, and counters recorded.

---

## Phase 2: Contain & Eradicate

### 2.1 Root Cause Hypothesis (Before Editing)
- **Suspected Fault Category:** Rule order (broad permit above the intended deny)
- **Hypothesis:** Sequence 5 permits 203.0.113.0/24 to 10.20.10.0/24 before sequence 20 can deny it. Interestingly the rule that was added as 5 but it was renumbered to 10 and the rest were pushed.

![broken acl](./evidence/acl_before_fixing.png)
### 2.2 Smallest Justified Change
- **Logs / Counters / Unrelated Config Preserved:** Yes (did not `clear counters`, erase logs, or alter unrelated DMZ/inside config).
- **Commands Applied:**

![commands to remove bad rule](./evidence/fixing_acl.png)

### 2.3 Post-Fix ACL Verification
#### `show access-lists`

![access list after fix](./evidence/acl_after_fixing.png)


- **Root Cause Confirmed:** Broad permit placed at the top.
- **Unrelated Inside/DMZ Config Intact:** Yes

---

## Phase 3: Recover & Learn

### 3.1 Post-Incident Record
- **Detection:** Outside network could ping inside network
- **Root Cause:** Broad permit at the top of ACL.
- **Containment & Eradication:** Removed the unauthorised permit from OUTSIDE-IN without clearning counters or altering other configs.
- **Validation:** Tested outside-to-DMZ:80 (passed) and outside-to-inside by ping (failed).

### 3.2 Checkpoint Confirmation
- [x] Saved recovered topology as `NSEC-PT06-incident-response-working.pkt`.
- [x] Retained unchanged initial incident copy.
- [x] Retained this incident record separately/in repo.

---
