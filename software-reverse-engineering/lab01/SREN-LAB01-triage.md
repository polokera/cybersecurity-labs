# SREN-LAB01 — Safe Workspace & Static Triage Report

- **Date:** 31-12-2026
- **Analyst:** CSS002923 Jabulani Polokera
- **Course / Lab:** SREN-LAB01 (90 min target)
- **Sample:** `sren-hello.bin` (renamed to `sample.bin` in lab workspace)
- **Expected SHA-256:** `b16a42f85fc5cfb27737e55e51e5d01db4e90d1e7f2c1fb04009d004d3e8acbb`
- **Execution Policy:** **DO NOT EXECUTE** (static triage only)

---

## 1. Authority, Scope & Environment Boundaries

- **Authorised Source / Owner:** Lab files via Muyezo.
- **Permitted Objective:** Static triage.
- **Out of Scope / Stop Conditions:** Third-party DRM, production software, real malware, mismatched SHA-256, or unauthorised artefacts.
- **VM & Host Topology:** Windows 11 host -> Kali Linux VM.
- **Shared Folders:** Disabled 
- **Clipboard Sharing:** Disabled
- **Workspace Path:** `/home/secmxn/cybersecurity-labs/software-reverse-engineering/lab01`


## 2. Integrity & Format Triage 

- **Observed SHA-256:** `b16a42f85fc5cfb27737e55e51e5d01db4e90d1e7f2c1fb04009d004d3e8acbb`
- **Hash Match:** PASS
- **`file` Output:** `sample.bin: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, not stripped`
- **ELF Magic & Header Summary:**
  - Class: ELF64
  - Byte order (endianness): Little Endian
  - Machine / Architecture: Advanced Micrservices x86-64
  - Entry point address: 0x1080
- **Section Headers Notes (`readelf -S`):** 

### Command Log 

![xxd output](./evidence/xxd_output.png)

**Output of xxd -l sample.bin** 

![file output](./evidence/file_output.png)

**Output of file sample.bin**

![readelf output](./evidence/readelf_output.png)

**output of readlelf -h sample.bin**


---

## 3. Evidence Table: Strings, Symbols & Dependencies

| Artefact / Check | Command Used | Key Observations (Facts Only) | Notes |
| :--- | :--- | :--- | :--- |
| Printable strings | `strings -a -n 5 sample.bin \| head -n 80` |/lib64/ld-linux-x86-64.so.2, libc.so.6, puts@GLIBC_2.2.5, sren-hello.c, "Muyezo SREN training sample: hello from a harmless ELF program.", GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, ELF section names |Unstripped sections present(.symtab/ .strtab |
| Symbol table | `readelf -s sample.bin \| head -n 60` |.dynsym (7 entries) and .symtab (36 entries); main at 0x1060 (size 27), _start at 0x1080 (size 38), puts@GLIBC_2.2.5 UND |Long/wrapped names truncated in terminal capture |
| Needed libraries | `objdump -p sample.bin \| grep NEEDED` |`NEEDED libc.so.6` |Single shared C library dependency |

![strings output](./evidence/strings_output.png)

**output of strings -a -n sample.bin**

![readelf and objdump output](./evidence/readlef_objdump_output.png)

**output of**

```bash
  readelf -s sample.bin | head -n 60 
  objdump -p sample.bin | grep NEEDED 
```
### Provisional Hypothesis (Unverified)
- sample.bin is a minimal x86-64 C program compiled from sren-hello.c. Main function likely calls puts to print training message.

### Key Uncertainty / Unresolved Question
- Static headers and symbol names alone cannot confirm whether main contains hidden conditionals, indirect calls, or unexpected arguments/environment checks

---

## 4. Reproducibility & Sign-Off

- **Executed Binary?** No
- **Follow-up Needed (e.g., Ghidra / GDB in later labs):** disassemble main in Ghidra/GDB in a later authorised lab
