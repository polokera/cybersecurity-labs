import struct 
import sys


MAGIC=b"SENS"
VERSION=1
HEADER_SIZE=8
RECORD_SIZE=12
EXPECTED_RECORD_COUNT=2

def parse_file(filename):
	with open(filename,"rb") as file:
		data = file.read(33
)
		if len(data) < HEADER_SIZE:
			raise ValueError("File is too small to contain a header")

		magic = data[0:4]
		
		if magic != MAGIC:
			raise ValueError("Invalid file magic")

		version = data[4]

		if version != VERSION:
			raise ValueError(f"Unsupported file version: {version}")

		record_size = data[5]
		
		if record_size != RECORD_SIZE:
			raise ValueError(f"Unexpected record size: {record_size}")

		record_count = struct.unpack("<H",data[6:8])[0]
		
		if record_count != EXPECTED_RECORD_COUNT:
			raise ValueError(f"Unexpected record count: {record_count}")

		expected_length = HEADER_SIZE + (record_size * record_count)

		if len(data) != expected_length:
			raise ValueError(
					f"Invalid file length: expected {expected_length} bytes, "
					f"got {len(data)}"
			)
		records = []
		for i in range(record_count):
			offset = HEADER_SIZE + (i * record_size)

			timestamp, sensor_id, reading, sequence = struct.unpack("<IHHI",data[offset:offset + record_size])

			records.append({"timestamp":timestamp,"sensor_id":sensor_id,"reading":reading,"sequence":sequence})

		return records

def main():
	if len(sys.argv) != 2:
		print("Usage: python3 parse_sensor.py <sensor-file>")
		sys.exit(1)
	
	filename = sys.argv[1]
	
	try:
		records = parse_file(filename)

		for record in records:
			temperature = record["reading"] / 100
			
			print(f"Timestamp: {record['timestamp']}")
			print(f"Sensor ID: {record['sensor_id']}")
			print(f"Temperature: {temperature:.2f} C")
			print(f"Sequence: {record['sequence']}")
			print()

	except (ValueError, OSError) as error:
		print(f"Error: {error}")
		sys.exit(1)

if __name__ == "__main__":
	main()
