# SREN Lab 05 — Recover a Synthetic File and Protocol Format

**Analyst:** CSS002923 Jabulani Polokera


## 1. Lab Information

| Field | Details |
|---|---|
| Lab | Software Reverse Engineering — Lab 05 |
| Title | Recover a Synthetic File and Protocol Format |
| Environment | Kali Linux |
| Tools | xxd, cmp, file, Python 3, Wireshark |
| Date | 22 December 2026 |

## 2. Objective

The objective of this lab is to reverse-engineer an undocumented synthetic binary file format and its associated network protocol.

The investigation involves:

- Identifying binary file structure and field boundaries.
- Determining record length and byte order.
- Comparing controlled samples to identify changing fields.
- Implementing a bounded Python parser.
- Correlating file records with a supplied synthetic network capture.
- Producing a provisional format specification based on observed evidence.

## 3. Lab Environment

### Environment
- Operating system: Kali Linux
- Python version: 3.14.11
- Tools installed: xxd, cmp, file, Python 3, Wireshark

### Safety precautions
- Analysis was performed in an offline disposable virtual machine.
- Original sample files were preserved.
- Malformed test files were created as separate copies.
- The supplied PCAP was inspected in Wireshark without replaying packets.

## 4. Artefact Verification

| File | Expected SHA-256 | Actual SHA-256 | Status |
|---|---|---|---|
| sensor-a.dat | `320d9900f4e384321dac7fdb9c61c9b515e263dfe0be59b596850907d2c0b961` | `320d9900f4e384321dac7fdb9c61c9b515e263dfe0be59b596850907d2c0b961` | Valid |
| sensor-b.dat | `384715e8304b6d88ec3b4d3e7f37887f72b71ae459a02c6e39a7ee67c3c765fd` | `384715e8304b6d88ec3b4d3e7f37887f72b71ae459a02c6e39a7ee67c3c765fd` | Valid |
| sensor-truncated.dat | `de44fc07592739fac70a72f16c02d7388e7419b3f7a10fdd38edb304dbfd2c66` | `de44fc07592739fac70a72f16c02d7388e7419b3f7a10fdd38edb304dbfd2c66` | Valid |
| sensor-session.pcapng | `3f899e1b37d08e4c7ceb9eaaa9848a5bcb0f2e78c53a90904c51e3d4922832cf` | `3f899e1b37d08e4c7ceb9eaaa9848a5bcb0f2e78c53a90904c51e3d4922832cf` | Valid |
| sensor-case-sheet.txt | `55f08ca332768d3ed92e69d99e2dc4f61a50ee3442d047822f92c7b4440d16d8` | `55f08ca332768d3ed92e69d99e2dc4f61a50ee3442d047822f92c7b4440d16d8` | Valid |

## 5. Stage 1 — Observe: Binary File Analysis

### 5.1 Initial inspection

Commands used:

```bash
file sensor-a.dat sensor-b.dat
```

Observations:

- File type: both data.
- File size: both 32 bytes.
- Other observations: suggests the files have the same number of records and structure.

### 5.2 Hexadecimal inspection

Commands used:

```bash
xxd -g 1 sensor-a.dat
xxd -g 1 sensor-b.dat
```

Observations:

- Repeated byte sequences: `53 45 4E 53 01 0C 02 00`.
- Candidate header: bytes 0–7.
- Possible record boundaries: bytes 8–19.
- Other observations: bytes 20–31 appear to contain the second record.

### 5.3 Differential comparison

Command used:

```bash
cmp -l sensor-a.dat sensor-b.dat
```

| Offset (decimal) | sensor-a.dat | sensor-b.dat | Hypothesised meaning |
|---|---|---|---|
| 14 | `66` | `CA` | First reading |
| 24 | `07` | `09` | Second sensor ID |

Observations:

- The files differ in only two byte positions.
- The first difference occurs at offset 14, within the first record.
- The second difference occurs at offset 24, within the second record.
- The differences correspond to the controlled changes described in the case sheet.

### 5.4 Header and record structure

| Field | Start offset | Length (bytes) | Hypothesised meaning | Evidence |
|---|---:|---:|---|---|
| Magic identifier | 0 | 4 | File identifier (`SENS`) | Bytes `53 45 4E 53` translate to ASCII SENS |
| Version | 4 | 1 | Format version | Both contain `01` |
| Record size | 5 | 1 | Record length | `0C` is 12 in hexadecimal |
| Record count | 6 | 2 | Number of records (2) | `02 00` is 2 in little-endian |
| Record 1 | 8 | 12 | First sensor record | Begins after the 8-byte header |
| Record 2 | 20 | 12 | Second sensor record | Follows the first 12-byte record |

### 5.5 Endianness investigation

| Candidate field | Bytes | Little-endian interpretation | Big-endian interpretation | Conclusion |
|---|---|---|---|---|
| Record 1 sensor ID | `07 00` | 7 | 1792 | Little-endian matches case sheet |
| Record 1 reading | `66 08` | 2150 | 26120 | Little-endian matches case sheet (divided by 100) |
| Record 1 timestamp | `A0 31 96 6A` | 1788228000 → 2026-09-01 02:00:00 UTC | Different timestamp | Little-endian matches case sheet |

Reason for selected byte order: Readings, sensor IDs and timestamps match the values in the sensor case sheet when interpreted as little-endian values.

### 5.6 Stage 1 conclusion

Initial investigation shows that the sensor files use a binary format with an 8-byte header followed by two 12-byte records. The header appears to contain a magic identifier (`SENS`), a version number, a record size and a record count.

The records appear to contain a timestamp, sensor ID, temperature reading and sequence number. Little-endian byte order is supported by the values matching the case sheet.

Both complete files have a total size of 32 bytes.

## 6. Stage 2 — Test: Python Parser

### 6.1 Parser design

File created: `parse_sensor.py`

Expected validation:

- [x] Validate magic bytes.
- [x] Validate format version.
- [x] Validate record size.
- [x] Validate record count.
- [x] Validate declared and actual length.
- [x] Check record boundaries.
- [x] Reject truncated records.
- [x] Decode timestamp and measurement fields.
- [x] Produce readable error messages.

### 6.2 Parser implementation

The parser uses Python's `struct` module to decode the binary records.

Important implementation details:

- `open(filename, "rb")` opens the file in binary mode.
- `data[0:4]` extracts the magic identifier.
- `data[4]` extracts the version.
- `data[5]` extracts the record size.
- `struct.unpack("<H", data[6:8])` interprets the record count as a little-endian unsigned 16-bit integer.
- `struct.unpack("<IHHI", ...)` decodes each 12-byte record.

The format string `<IHHI` represents:

| Symbol | Meaning | Size |
|---|---|---:|
| `<` | Little-endian byte order | — |
| `I` | Unsigned 32-bit integer | 4 bytes |
| `H` | Unsigned 16-bit integer | 2 bytes |
| `H` | Unsigned 16-bit integer | 2 bytes |
| `I` | Unsigned 32-bit integer | 4 bytes |

The parser calculates the expected file length using:

`HEADER_SIZE + (record_size * record_count)`

It compares this against the actual file length before unpacking any records.

The parser also uses exception handling to display readable errors instead of exposing an uncontrolled traceback.

The file is read using `file.read(33)`. Since the expected file size is 32 bytes, reading 33 bytes allows the parser to detect an oversized file without reading the entire input.

### 6.3 Test results

| Input | Expected behaviour | Actual behaviour |
|---|---|---|
| sensor-a.dat | Decode successfully | Successfully decoded two records |
| sensor-b.dat | Decode successfully | Successfully decoded two records |
| sensor-truncated.dat | Reject malformed input | Rejected due to invalid file length |
| bad-version.bin | Reject unsupported version | Rejected: Unsupported file version: 99 |
| bad-magic.bin | Reject invalid magic | Rejected: Invalid file magic |

The parser successfully decoded both complete samples and rejected the deliberately truncated sample before attempting to unpack its incomplete record.

The malformed magic and version tests also produced the expected error messages.

### 6.4 Parser security considerations

- Input boundaries are checked before record unpacking.
- The magic identifier is validated to reject files with an unexpected format.
- Unsupported versions are rejected.
- Unexpected record sizes and record counts are rejected.
- The parser calculates the expected file length and requires an exact match.
- Truncated and oversized files are rejected before record decoding.
- The parser uses bounded reads to avoid unnecessarily reading arbitrarily large input files.
- Errors are caught and displayed as readable messages.

These checks reduce the risk of invalid offsets, incomplete record unpacking and unexpected input causing parsing failures.

### 6.5 Stage 2 conclusion

Before it does any parsing, the program checks the structure of the file to make sure it is the correct format. It checks the magic bytes, version, record size, record count and file length.

It then parses the file using the offsets identified during the initial investigation in Section 5.4.

The Python parser successfully decoded both valid sensor files and rejected the truncated, wrong-magic and unsupported-version samples.

This demonstrates how the identified file structure can be translated into a working parser with basic input validation.

## 7. Stage 3 — Correlate: Network Protocol Analysis

### 7.1 PCAP inspection

File: `sensor-session.pcapng`

Tool: Wireshark

Display filter:

```text
udp.port == 47005
```

Observations:

- Number of relevant packets: 4.
- Protocol: UDP.
- Source IP: `127.0.0.1`.
- Destination IP: `127.0.0.2`.
- Source port: `43000`.
- Destination port: `47005`.
- UDP payload length: 20 bytes.
- Each packet contains an 8-byte envelope followed by a 12-byte sensor record.
- Frames 1 and 2 contain records from File A.
- Frames 3 and 4 contain records from File B.

The capture uses synthetic localhost addresses and was inspected without replaying packets.

### 7.2 Packet structure

The UDP payload is 20 bytes long and consists of an 8-byte envelope followed by a 12-byte sensor record.

The UDP payload begins at absolute packet offset 42 (`0x2A`). The sensor record begins at payload offset 8, corresponding to absolute packet offset 50 (`0x32`).

| Packet/frame | Payload offset | Bytes | Hypothesised meaning | Confidence |
|---|---:|---|---|---|
| Frames 1–4 | 0–1 | `53 52` | Protocol identifier (`SR`) | Strong |
| Frames 1–4 | 2–3 | `00 0C` | Record length (12 bytes) | Strong |
| Frame 1 | 4–7 | `00 00 00 01` | Sequential counter | Provisional |
| Frame 2 | 4–7 | `00 00 00 02` | Sequential counter | Provisional |
| Frame 3 | 4–7 | `00 00 00 03` | Sequential counter | Provisional |
| Frame 4 | 4–7 | `00 00 00 04` | Sequential counter | Provisional |
| Frames 1–4 | 8–11 | Varies | Sensor timestamp | Strong |
| Frames 1–4 | 12–13 | Varies | Sensor ID | Strong |
| Frames 1–4 | 14–15 | Varies | Temperature reading | Strong |
| Frames 1–4 | 16–19 | Varies | Record sequence number | Strong |

### 7.3 File-to-protocol correlation

| File field | File offset | Packet/frame | Payload offset | Shared evidence |
|---|---|---|---:|---|
| Timestamp | 8–11 | Frame 1 | 8–11 | Both contain `A0 31 96 6A` |
| Sensor ID | 12–13 | Frame 1 | 12–13 | Both contain `07 00` |
| Temperature | 14–15 | Frame 1 | 14–15 | Both contain `66 08` |
| Sequence number | 16–19 | Frame 1 | 16–19 | Both contain `01 00 00 00` |
| Timestamp | 20–23 | Frame 2 | 8–11 | Both contain `DC 31 96 6A` |
| Sensor ID | 24–25 | Frame 2 | 12–13 | Both contain `07 00` |
| Temperature | 26–27 | Frame 2 | 14–15 | Both contain `7F 08` |
| Sequence number | 28–31 | Frame 2 | 16–19 | Both contain `02 00 00 00` |
| Timestamp | 8–11 | Frame 3 | 8–11 | Both contain `A0 31 96 6A` |
| Sensor ID | 12–13 | Frame 3 | 12–13 | Both contain `07 00` |
| Temperature | 14–15 | Frame 3 | 14–15 | Both contain `CA 08` |
| Sequence number | 16–19 | Frame 3 | 16–19 | Both contain `01 00 00 00` |
| Timestamp | 20–23 | Frame 4 | 8–11 | Both contain `DC 31 96 6A` |
| Sensor ID | 24–25 | Frame 4 | 12–13 | Both contain `09 00` |
| Temperature | 26–27 | Frame 4 | 14–15 | Both contain `7F 08` |
| Sequence number | 28–31 | Frame 4 | 16–19 | Both contain `02 00 00 00` |

The records in the network payload match the corresponding records in the binary files.

### 7.4 Unknown fields

| Offset | Observed bytes | Possible explanation | Status |
|---|---|---|---|
| Payload 0–1 | `53 52` | Protocol identifier or magic value | Hypothesis |
| Payload 2–3 | `00 0C` | Sensor record length | Strongly supported |
| Payload 4–7 | Sequential values from 1 to 4 | Packet counter or message identifier | Provisional |

The available capture supports these interpretations, but does not establish the complete meaning of every envelope field.

### 7.5 Stage 3 conclusion

The PCAP investigation identified a UDP-based protocol carrying a 20-byte payload.

The payload consists of an 8-byte envelope followed by a 12-byte sensor record.

The sensor record uses the same field layout and byte order identified in the binary files. This is supported by matching timestamps, sensor IDs, temperature readings and sequence numbers.

The envelope contains a repeated identifier, a value that appears to represent the 12-byte record length, and a changing 4-byte value that appears to be a sequential counter.

The exact meaning of the envelope fields remains provisional because the available evidence does not establish their semantics conclusively.

The capture timestamps should also be distinguished from the measurement timestamps stored inside the sensor records. The former describe when packets were captured, while the latter describe when the sensor measurements were taken.

## 8. Final Provisional Format Specification

### 8.1 File overview

- Magic: `SENS`
- Version: 1
- Header length: 8 bytes
- Record length: 12 bytes
- Byte order: Little-endian
- Number of records: 2 in the supplied samples
- Total file length: 32 bytes

### 8.2 Header layout

| Offset | Length | Field | Data type | Description |
|---|---:|---|---|---|
| 0 | 4 | Magic | 4-byte sequence | ASCII identifier `SENS` |
| 4 | 1 | Version | uint8 | Format version, currently 1 |
| 5 | 1 | Record size | uint8 | Size of each record in bytes (12) |
| 6 | 2 | Record count | uint16 | Number of records, little-endian |

### 8.3 Record layout

| Offset | Length | Field | Data type | Description |
|---|---:|---|---|---|
| 0 | 4 | Timestamp | uint32 | Unix timestamp, little-endian |
| 4 | 2 | Sensor ID | uint16 | Sensor identifier, little-endian |
| 6 | 2 | Temperature | uint16 | Temperature in hundredths of a degree Celsius |
| 8 | 4 | Sequence number | uint32 | Record sequence number, little-endian |

### 8.4 Protocol layout

Transport: UDP

Source: `127.0.0.1:43000`

Destination: `127.0.0.2:47005`

UDP payload length: 20 bytes

| Offset | Length | Field | Description |
|---|---:|---|---|
| 0 | 2 | Identifier | Constant bytes `53 52`, possible protocol identifier |
| 2 | 2 | Record length | `00 0C`, likely 12 bytes, interpreted as big-endian |
| 4 | 4 | Counter | Sequential value, provisionally interpreted as a big-endian 32-bit integer |
| 8 | 12 | Sensor record | Same structure as the binary file record |

The protocol record uses the same little-endian field layout as the file record.

### 8.5 Confidence and limitations

Confirmed observations:

- The supplied complete files have an 8-byte header and two 12-byte records.
- The file magic is `SENS`.
- The supplied version is 1.
- The record size is 12 bytes.
- The record count is 2.
- The record fields match the case sheet when interpreted as little-endian values.
- The UDP payload is 20 bytes long.
- The network sensor records match the corresponding file records.

Strongly supported hypotheses:

- The timestamp is a Unix timestamp.
- Temperature readings are stored in hundredths of a degree Celsius.
- The UDP payload contains an 8-byte envelope followed by a sensor record.
- The envelope's `00 0C` field represents the record length.
- The changing four-byte envelope field is a sequential counter.

Unknown or ambiguous fields:

- The exact semantic meaning of the `53 52` identifier.
- Whether the changing envelope value is definitively a packet counter.
- Whether the format supports other versions, record counts or record sizes.

Limitations:

- Only the supplied synthetic samples were analysed.
- The specification describes observed behaviour and should not be treated as a universal sensor protocol specification.
- The meaning of some network envelope fields cannot be confirmed from the available samples alone.

## 9. Final Acceptance Checklist

- [x] Differential evidence documented.
- [x] Field boundaries identified.
- [x] Byte order justified.
- [x] Record length identified.
- [x] Valid samples decoded successfully.
- [x] Truncated sample rejected safely.
- [x] Invalid magic rejected.
- [x] Invalid version rejected.
- [x] Protocol payload investigated.
- [x] At least two shared fields identified.
- [x] Unknown fields documented.
- [x] Final specification completed.

## 10. Lessons Learned

This lab demonstrated how undocumented binary formats can be investigated using hexadecimal inspection, differential comparison and controlled sample files.

It showed the importance of identifying field boundaries and testing byte order rather than assuming how values are stored.

Implementing the Python parser demonstrated how an inferred format can be translated into working code using fixed offsets and the `struct` module.

The validation checks also demonstrated why parsers must verify file sizes, record counts and field boundaries before decoding data.

Finally, comparing the binary files with the supplied PCAP showed how file structures can be correlated with network protocol payloads. It also demonstrated the importance of separating observed facts from hypotheses when documenting an undocumented format.

