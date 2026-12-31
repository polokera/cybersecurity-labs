
# SREN Lab 4 — Dynamic Analysis

**Analyst:** CSS002923 Jabulani Polokera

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

## 6. Final Conclusion

The original hypothesis was that the program validates a parcel code using its length, prefix, digit characters and a checksum calculated from the digits.

The investigation confirmed this hypothesis. Static analysis revealed the validation logic, while dynamic analysis confirmed how the program behaved when given accepted and rejected inputs.

The accepted input `PCL-123G` returned 1 from the validation function, resulting in the acceptance branch being followed. The rejected input `PCL-123A` returned 0, resulting in the rejection branch being followed.

The library and system call traces also confirmed the expected output messages and different exit statuses.

### Static vs Dynamic Evidence

| Static finding | Runtime evidence | Conclusion |
|---|---|---|
| Program requires an argument count of 2. | GDB showed `argc=2`. | The program received one parcel code argument. |
| `strlen()` checks for a length of 8. | Ltrace showed `strlen()` returning 8 for both inputs. | Both inputs passed the length check. |
| `strncmp()` checks the `PCL-` prefix. | Ltrace showed `strncmp()` returning 0 for both inputs. | Both inputs had the correct prefix. |
| A loop checks three digit characters. | Ltrace showed three calls to `__ctype_b_loc()` for each input. | Both inputs passed the digit checks. |
| The final character is compared against a calculated checksum. | GDB showed EAX=1 for the accepted input and EAX=0 for the rejected input. | The two inputs produced different validation results. |
| `main` uses a conditional jump to select the result. | GDB showed ZF=0 for the accepted input and ZF=1 for the rejected input after `test eax,eax`. | The program followed different branches. |
| The program prints an acceptance or rejection message. | Ltrace showed different `puts()` calls; strace showed corresponding `write()` calls. | The observed output matched the static control flow. |
| The program returns different exit statuses. | Strace showed exit status 0 for acceptance and 1 for rejection. | Runtime termination matched the validation result. |

The investigation confirmed that static analysis, debugging and tracing can be combined to understand a program's behaviour.

---

## 7. Troubleshooting Challenge

**Problem:**

A breakpoint set using a raw memory address may fail after restarting the program.

**Investigation:**

I inspected the program using GDB and compared the static addresses from disassembly with the addresses used during execution.

I observed that the program's runtime addresses were different from its static disassembly addresses.

**Cause:**

The binary uses Position Independent Executable (PIE). Address Space Layout Randomization (ASLR) can cause the program to be loaded at a different memory address each time it runs.

As a result, a hardcoded runtime address may no longer point to the intended instruction after restarting the program.

**Solution:**

Instead of relying on a hardcoded runtime address, I used a symbol-relative breakpoint:

```bash
break *(main+88)
```

This identifies the breakpoint using the function name and instruction offset, making it more reliable across different executions.

---

## 8. Lessons Learnt

- I learnt how to use GDB breakpoints to observe program execution and inspect registers, flags and stack memory.
- I learnt how CPU flags, particularly the Zero Flag, influence conditional branching.
- I learnt how to use strace and ltrace to observe system calls and library calls during program execution.
- I learnt how to compare static analysis findings with runtime evidence to understand program behaviour.
- I learnt why raw memory addresses can be unreliable when debugging PIE binaries and how symbol-relative breakpoints provide a more robust alternative.

---

## 9. Evidence

- [x] Verified sample hash
- [x] Breakpoint plan
- [x] Accepted input observations
- [x] Rejected input observations
- [x] strace output
- [x] ltrace output
- [x] Static/dynamic comparison
- [x] Troubleshooting explanation
