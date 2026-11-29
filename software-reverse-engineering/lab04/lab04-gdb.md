
# SREN Lab 4 — Dynamic Analysis

## 1. Lab Overview

**Objective:**  
Investigate the runtime behaviour of the debug sample using GDB, strace and ltrace.

**Sample:**  
parcel-check-debug-v1.bin

**Environment:**  
Kali Linux VM

**Sample SHA-256:**  
9fdd5061ae86b7e02da69f13bc6008e08922f8b5c6ee2a26792cac758d1cd545

---

## 2. Static Analysis Hypothesis

### Previous findings

- Lab03 was a parcel check program. It checked in steps if a code was in the format PCL-NNNX where N is a digit and X is a letter calculated from the 3 digits.
- It was analysed without running the program (static analysis).

### Hypothesis
- Validates a parcel code.

### Questions to Investigate
- How does the validation work?
- Is there a way I can skip entering the right code and go to the passing condition.

---

## 3. Part 01 — Breakpoint Plan

| Breakpoint | Location | Question |
|---|---|---|
| 1 | main | What is the argument count? |
| 2 | valid_parcel_code | What input is passed to the function? |
| 3 | *main+88 | what result does the validation function return? |

### Observations
[Record relevant findings.]

---

## 4. Part 02 — Runtime Observations

### Accepted Input

**Input:**  
PCL-123G

**Breakpoint reached:**  
- Breakpoint 3, after calling valid_parcel_code
-  *main+88 before running ```test eax, eax```


**Relevant register values:**  
- eax = 0x1
- The vaidation function returned 1, indicating success.

**Flags:**  
- Before test eax, eax : ZF = 1
- after test eax, eax : ZF = 0

**Branch taken:**  
- The test eax,eax produced a non-zero result.
- Therefore, the Zero flag was cleared and subsequent `je` instruction was not taken.
- The program follows the acceptance path.

### Rejected Input

**Input:**  
- PCL-123A
**Breakpoint reached:**  
- breakpoint 3 @ *main+88.
- before executing test eax,eax after the valid_parcel_code

**Relevant register values:**  
- eax = 0
- function returned 0, indicating failure.

**Flags:**  
- before test: ZF = 0
- after test: ZF = 1

**Branch taken:**  
- The `test eax, eax` instruction produced zero.
- The zero flag was set and subsequent `je` instruction was as taken.
- The program follos the rejection path.

### Comparison

- When the parcel code is wrong, the validation function returns 0.
- When the parcel code is right, the validation function returns 1.

---

## 5. Part 03 — Trace Reconciliation

### ltrace for accepted.
- strlen("PCL-123G")
- strncmp("PCL-123G","PCL-",4) returned 0 the prefix matched.
- __ctype_b_loc() called 3 times. Three digit chaacter checks.
- puts("parcel accepted")
- program exited with status of 0.

### strace 
- execve()- started the program.
- write() - displayed the accepted or denied message on standard output.
- exit_group() - terminated the process

### Comparison with Static Analysis

Results were consistent with the static analysis findings.

### Unexpected Behaviour

- no unexpected behaviour was noted.

##  6. Final Conclusion

[Answer the original hypothesis using observed evidence.]

### Static vs Dynamic Evidence

| Static finding | Runtime evidence | Conclusion |
|---|---|---|
| [Finding] | [Observation] | [Conclusion] |

---

## 7. Troubleshooting Challenge

**Problem:**  
A raw-address breakpoint fails after restarting.

**Investigation:**  
[What did I check?]

**Cause:**  
[Explain the likely reason.]

**Solution:**  
[How did I make the breakpoint robust?]

---

## 8. Lessons Learnt

- [Lesson 1]
- [Lesson 2]
- [Lesson 3]

---

## 9. Evidence

- [ ] Verified sample hash
- [ ] Breakpoint plan
- [ ] Accepted input observations
- [ ] Rejected input observations
- [ ] strace output
- [ ] ltrace output
- [ ] Static/dynamic comparison
- [ ] Troubleshooting explanation
