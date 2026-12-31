# SREN-LAB06 — Binary Audit & Hardening Report

**Analyst:** CSS002923 Jabulani Polokera

- **Date:** 29/12/2026
- **Analyst / VM:** Kali x86-64 (isolated, no shared folders/clipboard)
- **Scope:** Defensive root-cause & remediation only (no exploit/shellcode)

## 1. File Integrity (SHA-256)

| File | Expected SHA-256 | Actual SHA-256 | Match? |
| :--- | :--- | :--- | :--- |
| `import-audit` | `32ee0ab03e925cf03b3a169aaca2fe1a8a4e92dceaa936482447964c00c5cdf0` |`32ee0ab03e925cf03b3a169aaca2fe1a8a4e92dceaa936482447964c00c5cdf0  import-audit` | match|
| `supplied-benign.txt` | `a7e1d1e153da51bd02b427537bd76cc254ef1794c9faa1f690260a1f3c88754a` |`a7e1d1e153da51bd02b427537bd76cc254ef1794c9faa1f690260a1f3c88754a  supplied-benign.txt`| match |
| `supplied-oversized.txt` | `87d41cb8b289c5aac86ca56a07b45ec23bba5734244523565fff8edf9988de20` |`87d41cb8b289c5aac86ca56a07b45ec23bba5734244523565fff8edf9988de20  supplied-oversized.txt` |match |
| `import-audit.c` | `5d1ffb3834504f98c7b71e409df4a70c772a7fc71f17c880b64952784a5a8409` |`5d1ffb3834504f98c7b71e409df4a70c772a7fc71f17c880b64952784a5a8409  import-audit.c` | match|
| `import-audit-notes.txt` | `600b5f07d7452c1397d1291677e9886c5639968d57d1002534b4de20df1b7e9d` |`600b5f07d7452c1397d1291677e9886c5639968d57d1002534b4de20df1b7e9d  import-audit-notes.txt` | match |

## 2. Step 1 — Static & Hardening Inventory

- **Format / Arch (`file`):** ELF 64-bit LSB executable, x86_64, dynamically linked, not stripped
- **Hardening controls:**
- **Benign run result:** 
![benign result](./evidence/benign_run.png)
- **Oversized run signal:** `SIGSEGV` (Segmentation fault)
![oversized run](./evidence/oversized_run.png)
- **Faulting function & PC:** `fclose` at `0x7ffff7e28414` (`<fclose+4>`), called from `import_file()` (`0x401305`)
- **Backtrace (`bt`) summary:** Frame `#0` is `fclose`, `#1` is `import_file`, and frames `#2`–`#24 are overwritten with `0x4141414141414141` (ASCII `'A'`).
- **Registers & disassembly notes:** `RAX` and `RDI` both hold `0x4141414141414141`; `RIP` is at `mov ebp, DWORD PTR [rdi]`, dereferencing the corrupted `FILE *` argument. Missing stack canary meant the overwrite wasn't caught before cleanup.
- **Root cause (unsafe op / missing bound):** A stack-based buffer read/copy in `import_file()` lacked an upper-bound check against the destination buffer size, allowing `supplied-oversized.txt` to overwrite adjacent stack data (including the `FILE *` used by `fclose` and return addresses).
  - NX: `present`
  - PIE: ` absent`
  - Stack Canary: `absent`
  - RELRO: ` absent`
- **Imported / parsing functions (`readelf` / `objdump` / Ghidra or Cutter):** `fopen`,`fread`,`printf`,`checksec` also showed `FORTIFY: No`,0/3 fotifiable)
![checksec output](./evidence/checksec_before.png)
- **Indicators vs. vulnerability proof:** Indicaators of weak spots not proof of a bug.

## 3. Step 2 — Bounded Crash & Root Cause (GDB)

- **Benign run result:** 
- **Oversized run signal:** `SIGSEGV` (segmentaton fault)
- **Faulting function & PC:** `fclose` at `fclose+4`
- **Backtrace (`bt`) summary:** Frame `#0` is `fclose`. `#1` is `import_file`, and frames `#2-24` are overwritten by 0x41 hich is ASCII for `A`.
![gdb output oversized file](./evidence/fclose_gdb.png)
- **Registers & disassembly notes:** `RAX` and `RDI` both hold `0x4141414141414141`
- **Root cause (unsafe op / missing bound):** The contents of the file `supplied-oversized.txt` are too big for the program. The extra characters overwrote other memory addresses which let to a sigsev fault.
![registers](./evidence/registers_before.png)
## 4. Step 3 — Remediation & Hardened Build

- **Source-level bounds fix:** Added `length <= 0` and `(unsigned long) length > sizeof(record)` validation in `import_file()` before `fread()`, plus `ferror()` and `fclose()` error checks, so empty or oversized inputs fail cleanly instead of overflowing `record[32]` and clobbering `FILE *input`.
- **Build command & flags:** `gcc -Wall -Wextra -O2 -D_FORTIFY_SOURCE=2 -fstack-protector-strong -fPIE -pie import-audit-fixed.c -o import-audit-fixed`
- **Hardened binary `checksec` comparison:** RELRO `No RELRO` -> `Partial RELRO`, Stack Canary `No canary found` -> `Canary found`, NX `NX enabled` -> `NX enabled`, PIE `No PIE` -> `PIE enabled`, FORTIFY `No` (0/3) -> `Yes` (2/3).
- **Retest matrix:**
  - Benign input: Pass (`supplied-benign.txt`, `imported 15 bytes; record begins with 0x53`)
  - Oversized input: Controlled reject (`supplied-oversized.txt`, `error: input exceeds maximum record size (32 bytes)`)
 ![fixed file check](./evidence/program_verification_after.png)
![truncated file check](./evidence/truncated_test.png)
- **Fixed source & binary SHA-256 hashes:** `import-audit-fixed.c`: `ba68be89dc965d3c0ef1b3105d4fa9f3be1c261c96f802a9d14b5df1a59ae0e6` | `import-audit-fixed`: `bf9690e4d1b8b6d30d29631d5812c069289dc190ae944787eab917441360cc63`
