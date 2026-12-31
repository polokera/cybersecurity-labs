# SREN-LAB02: Map C Source to Compiler-Generated Assembly

## 1. Environment & Setup
- **OS / VM:**  Kali linux
- **GCC Version:** 16.2.0
- **Analyst:** CSS002923 Jabulani Polokera.
- **Source File:** `compare.c`
- **Expected SHA-256:** `b0c40816aaf3ef22c890a3088ce4ee9bff625e2831fb74cf1a47e1f891fc41aa`
- **Verified SHA-256:**  `b0c40816aaf3ef22c890a3088ce4ee9bff625e2831fb74cf1a47e1f891fc41aa`

## 2. Controlled Builds (`-O0` vs `-O2`)
| Binary | Flags | Size (`size` output) | SHA-256 |
| :--- | :--- | :--- | :--- | :--- |
| `compare-O0` | `-Wall -Wextra -g -O0` |`0xb22` |`6c1b2dd247c3b3205938ba814ba920521c61d969f195f4f1c35ade7a7797680` |
| `compare-O2` | `-Wall -Wextra -g -O2` |`0xa4a` |`9521723d288b9708ff2e1c6212a22263c67494f5154c9d7e07de85a3da944d6a` |

### Test Inputs & Outputs
| Input | `compare-O0` Output | `compare-O2` Output | Match? |
| :--- | :--- | :--- | :--- |
| 5 |`threshold=5 above=3 equal=0 below=3` |`threshold=5 above=3 equal=0 below=3` |YES |
| 0 | `threshold=0 above=4 equal=0 below=2` | `threshold=0 above=4 equal=0 below=2` | YES|
| NO INPUT | `Usage: ./compare-O0 <integer-threshold>` | `Usage: ./compare-O0 <integer-threshold>` | YES |

## 3. Assembly Interpretation (`main`)
### Key Observations (`compare-O0`)
- **Prologue / Stack Frame:** `compare-O0` uses frame pointer setup. `compare-O2` omits it and uses a different ay.

![O0 prologue](./evidence/prologue_compare-O0.png)

**Prologue for compare-O0**

![O2 prologue](./evidence/prologue_compare-O2.png)

**Prologe for compare-O2**

- **Comparison / Flags / Branch:** `argc` check is different. In `compare-O0` edi is placed into a memory address `DWORD PTR [rbp-0x54]`. That memory address is then compared to 0x2. In `compare-02`, edi is directly compared with 2 without putting it in an address.
![compare-O0 argc check](./evidence/O0_argc_cmp-52.png)

**argc comparison in compare-O0**

![compare-O0 argc check](./evidence/O2_argc_cmp.png)

**argc comparison in compare-O2**

- **Loop Structure:** compare-O0: Uses an explicit index counter ([rbp-0x18], add QWORD PTR [rbp-0x18], 0x1) and calls compare_value (1169) every iteration. compare-O2: Converts array indexing into pointer arithmetic (add rdx, 0x4 until rax) and inlines both parse_threshold (now strtol + bounds checks in main) and compare_value.
- **ABI Return Value (eax)**: 
  - compare-O0: Error path sets mov eax, 0x2 (12c4); normal path sets mov eax, 0x0 (1339), then leave + ret. 
  - compare-O2: Error path stages mov ebp, 0x2 (1166); exit path executes mov eax, ebp (1177) right before restoring registers and ret.


## 4. Optimisation Analysis
1. **Eliminated load/store or stack operation:** `-O0` stores/reloads locals and loop index on the stack (`[rbp-...]`); `-O2` omits frame-pointer setup, shrinks stack allocation (`0x48` vs `0x60`), and advances a pointer (`add rdx, 0x4`).
2. **Inlined, rearranged, or removed construct:** `compare_value` and `parse_threshold` calls are inlined/folded in `-O2`, constants are loaded with packed moves (`movabs` / `xmm0`), and loop termination uses pointer equality (`cmp rax, rdx`).
3. **Behavioural equivalence & limits:**
   - What the tests prove: Both builds match on the observed CLI inputs and exit codes.
   - What the tests do *not* prove: Full semantic equivalence across untested inputs (e.g., extreme integers, malformed strings, overflow), nor that decompiled C equals the original source.
