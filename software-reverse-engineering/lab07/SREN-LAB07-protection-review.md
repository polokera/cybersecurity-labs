# SREN-LAB07 — Protection Review & Licence Check Evaluation

- **Analyst:**  Jabulani Polokera CSS002923
- **Scope & Authorisation:** Lecturer-owned `licence-lab` toy binary only (offline VM; no third-party or commercial targets).
- **Date:** 2026-12-29


## 1. Artefact Integrity & Baseline
| Artefact | Expected SHA-256 | Observed SHA-256 | Match (Yes/No) |
| --- | --- | --- | --- |
| `licence-lab.bin` (original) | `2d41a32892458880080e3e2dfea46af056fbf89f1e719753c15d21657d8fc92a` | `2d41a32892458880080e3e2dfea46af056fbf89f1e719753c15d21657d8fc92a  license-lab.bin` | yes |
| `licence-lab-worksheet.txt` | `ed2f69a932516d5fdcad9c78b51151c440a16a4f6174d7bf988efde3cb516276` | `ed2f69a932516d5fdcad9c78b51151c440a16a4f6174d7bf988efde3cb516276  licence-lab-worksheet.txt` | yes |
| `licence-lab-working` (post-patch) | Different from original (original: `2d41a32892458880080e3e2dfea46af056fbf89f1e719753c15d21657d8fc92a`) | `<paste sha256sum licence-lab-working after patch>` | `<yes/no>` |

- **Baseline token runs (original binary):**
  - Valid toy token output: `'MUYEZO-RE*:h0bY'` -> `training licence accepted` (exit `0`)
  - Invalid toy token output: `'INVALID-TOY-000'` -> `training licence denied` (exit `1`)

## 2. Task 01 — Static Decision Mapping
- **Relevant strings / indicators:** `training license accepted` , `training license denied`
- **Decisive comparison instruction & address:** 
	- Compares computed 32-bit hash against hardcoded constant `0xc804ea09`.
```asm
0x001010f5 cmp EDX, 0xc804ea09
```
![screenshot of the part that has the cmp command](./evidence/acceptance_path_ghidra.png)

- **Branching instruction & target addresses (valid vs. invalid paths):**
	- Valid path `puts("training license accepted")`: `0x00101104`
	- Invalid path `puts("training license denied")`: `0x001010c3` (file offset / short `jne` target `10bc` at `0x10fb`)

## 3. Task 02 — Controlled Bypass (`licence-lab-working`)
- **Method used:** GDB runtime override (plus guarded copy-only disk patch at file offset `0x10fb`, retaining the separate input-length check)
- **Byte / instruction diff:**
  - Offset: `0x10fb`
  - Original bytes/instruction: `75 bf` - `jne 10bc`
  - modified instructions: `90 90` on disk (`licence-lab-working`); overriden at runtime via `jump *0x5555555550fd` redirected `RIP` directly to the accepted path.
![runtime override in gdb](./evidence/runtime_override.png)
- **Verification results:**
  - Invalid token on original binary: Denied (exit 1) - `training licence denied`.
  - Invalid token on `licence-lab-working`: Accepted during GDB session - `training licence accepted` (and after disk patch: `training licence accepted`, exit `0`; valid token `'MUYEZO-RE*:h0bY'` accepted, exit `0`).

## 4. Task 03 — Proportionate Defensive Redesign
- **Failed trust assumption:** Assuming a single local client-side branch (`cmp edx, 0xc804ea09` / `jne` at `0x10fb`) on an untrusted host can enforce entitlement on its own.
- **Architecture / redesign diagram:**
```text
[User / Client App]
       |
       |  1. Sends licence key + device/account context (TLS)
       v
[Entitlement / Auth Service] --(verifies account, seats, revocation)--> [Signed Token / Lease]
       |                                                                        |
       +---(optional periodic check / grace window)                             |
                                                                                v
                                                                   [Local Cache + Signature Check]
                                                                                |
                                                                   [Feature Gate (graceful fallback)]
```
- **Layered controls, limitations & operational cost:**
  1. **Control 1 (e.g., server-side / signed entitlement):**
     - Limitations: Might lock out legitimate offline users if not properly setup.
     - Operational cost: Requires backend hosting.
  2. **Control 2 (e.g., updates / revocation / telemetry):**
     - Limitations: Can lead to breaking privacy rules.
     - Operational cost: Maintaining blocklists.
  3. **Control 3 (e.g., watermarking & delay mechanisms):**
     - Limitations: It nly slos down attackers. Can also break crash reports.
     - Operational cost: Troubleshooting is harder when things break.

## 5. Ethics & Distribution Check
- Patched binary NOT distributed; evidence scoped strictly to authorised lab artefacts.
