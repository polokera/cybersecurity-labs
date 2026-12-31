# SREN-LAB08 — Triage an Inert Suspicious-Program Case

**Analyst:**  Jabulani Polokera CSS002923

## Case Metadata
- **Environment:** Kali linux
- **Case ID** SREN-INERT-CASE-01   
- **Analysis Type:** Non-executing static triage & offline log correlation
- **Safety Note:** All artefacts are lecturer-provided, inert, and synthetic. Sample was never executed or uploaded publicly.

---

## 0. Evidence Verification (SHA-256)
| File | Expected SHA-256 | Observed SHA-256 | Match? |
| :--- | :--- | :--- | :---: |
| `suspicious-inert.bin` | `fc62a9e0658842524861af3c1291751996d87929bfc678e57d34e306761f7f2d` |`fc62a9e0658842524861af3c1291751996d87929bfc678e57d34e306761f7f2d` |match |
| `process-tree.txt` | `6c5165ac0c1bf0b2b20eb70a6ec235c2562f93122b5949b8e56d5016ba64227c` |`6c5165ac0c1bf0b2b20eb70a6ec235c2562f93122b5949b8e56d5016ba64227c` |match |
| `file-events.csv` | `1e4f36126c8936513864be5e69b2e82c0f3ebfbed10942909c5be69b21a6ab2` |`1e4f36126c8936513864be5e69b62e82c0f3ebfbed10942909c5be69b21a6ab2 ` |match |
| `triage-session.pcapng` | `bb265d7a33b1505bdd0532c37a40077699e9e8a03a8cd6677c105b89153822b6` |`bb265d7a33b1505bdd0532c37a40077699e9e8a03a8cd6677c105b89153822b6` |match |
| `triage-case-sheet.txt` | `84cbc5bd8faefcc5db366bd7dd27b623a0ba828ac41fbf48491310dfa46d0fa5` |`84cbc5bd8faefcc5db366bd7dd27b623a0ba828ac41fbf48491310dfa46d0fa5` |match |

---

## 1. Static Triage (`suspicious-inert.bin`)
- **File format / architecture:** Raw `data`. It is not executable.
- **Notable strings / offsets:** `SREN-INERT-CASE`, `training-update.example.invalid`, `/tmp/.sren-training`, `CreateFileW`, `connect`, `this-file-is-inert-and-cannot-execute`
- **Packing indicators:** none verified.

### Fact vs. Hypothesis vs. Unresolved
- **Fact:** `suspcious-inert.bin` is inert `data` containing decoy text.
- **Hypothesis:** An analyst seeing `CreateFileW`, `connect` in isolation might suggest a windows binary file/network capabilities.
- **Unresolved:** Whether a real executable exists outside this training artefact set.

---
## 2. Normalised Behaviour Timeline
| Timestamp (UTC) | Source Artefact | Event / Observation | Attempted vs. Succeeded | Notes (Fact / Inferred) |
| :--- | :--- | :--- | :--- | :--- |
| `2026-09-01T02:00:00Z` | `process-tree.txt` | `training-harness` (PID 400, PPID 1) starts | Succeeded (simulated) | Fabricated parent process; no privilege change |
| `2026-09-01T02:00:00Z` | `file-events.csv` | PID 400 reads `suspicious-inert.bin` | Succeeded (`simulated-success`) | Does not prove real execution of the inert sample |
| `2026-09-01T02:00:01Z` | `process-tree.txt` | `toy-observer` (PID 410, PPID 400) starts | Succeeded (simulated) | Child spawned by harness |
| `2026-09-01T02:00:01Z` | `file-events.csv` | PID 410 creates `/tmp/.sren-training` | Succeeded (`simulated-success`) | Synthetic path matching fixture string |
| `2026-09-01T02:00:01Z`–`02:00:02Z` | `triage-session.pcapng` | Synthetic UDP `127.0.0.1:43000` -> `127.0.0.2:47008` (`status=idle`, case ID, domain, `/tmp/.sren-training`) | Observed (synthetic capture) | Localhost-only; no DNS/Internet traffic; no PID mapping |
| `2026-09-01T02:00:02Z` | `file-events.csv` | PID 410 writes to `/tmp/.sren-training` | Succeeded (`simulated-12-bytes`) | Simulated write only |
| `2026-09-01T02:00:02Z` | `process-tree.txt` | PID 410 exits with code `0` | Succeeded (simulated) | Clean exit; PID 400 stays idle |
| `2026-09-01T02:00:03Z` | `file-events.csv` | PID 400 deletes `/tmp/.sren-training` | Succeeded (`simulated-success`) | Window ends; no persistence or exfiltration established |

- **Correlation limit:** No evidence ties the UDP frames to PID 400 or PID 410, and co-occurrence in synthetic logs does not prove `suspicious-inert.bin` caused real execution.

---

## 3. Indicator Table (All Synthetic / Training)
| Type | Indicator Value | Source Artefact | Confidence |
| :--- | :--- | :--- | :--- |
| SHA-256 |`fc62a9e0658842524861af3c1291751996d87929bfc678e57d34e306761f7f2d  suspicious-inert.bin` |suspicious-inert.bin |High(verified fixture hash) |
| Process |training-harness (PID 400,PPID 1)->toy-observer(PID 410, PPID 400) |process-tree.txt (fabricated trace) |low for real host |
| File Path |/tmp/.sren-training |suspicious-inert.bin, file-events.csv, traige-session.pcapng (synthetic) |low for real host |
| Domain / IP |training-update.example.invalid(.invalid reserved); 127.0.0.1:43000 -> 127.0.0.2:47008 |suspicious-inert.bin, triage-case-sheet.txt, triage-session.pcapng |high (low for real host)  |

---

## 4. Containment & Evidence-Safe Recovery Recommendations
- **Containment / Isolation:** VM isolated. ( no network, shared folders, clipboard)
- **Credential Review:** Not warranted for this synthetic case.
- **Blocking:** Do not submit the sample publicly.
- **Evidence Preservation:** Export SREN-LAB08-triage-report.md and verified notes through the approved route.

## 5. Evidence Gaps & Next Steps
- **Missing host telemetry:** No real EDR/Sysmon/auditd logs
- **Scope limits::** 4 Second window mightprobabbly hide persistence, priviledge escalation and more long term issues.
