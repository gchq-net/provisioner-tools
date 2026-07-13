import utils


FS_OFFSET = 64
FS_PAGE_SZE = 64
FS_TOTAL = 1024*32
VID = 0xF055
PID = 0x4249

LITTLEFS_BLOCK_SIZE = 512
LITTLEFS_BLOCK_COUNT = int((FS_TOTAL-32)/LITTLEFS_BLOCK_SIZE)


def generate_header_data(serial: int):
    """Generates the eeprom data header"""
    header = list()
    header += list(b'THEX')  # magic bytes
    header += list(b'2024')  # header version
    header += FS_OFFSET.to_bytes(2, 'little')
    header += FS_PAGE_SZE.to_bytes(2, 'little')
    header += FS_TOTAL.to_bytes(4, 'little')
    header += VID.to_bytes(2, 'little')
    header += PID.to_bytes(2, 'little')
    header += serial.to_bytes(2, 'little')  # padding
    header += list(b'GCHQ.NET') + [0x00]

    checksum = 0x55
    for byte in header[1:]:
        checksum ^= byte

    header += [checksum]

    return header


def get_littlefs_payload_length(header_data):
    """Returns the number of bytes that make up the LittleFS image from an EEPROM header."""
    header_bytes = bytes(header_data)
    if len(header_bytes) < 16:
        raise ValueError("EEPROM header is too short")

    fs_offset = int.from_bytes(header_bytes[8:10], 'little')
    fs_total = int.from_bytes(header_bytes[12:16], 'little')

    if fs_total < fs_offset:
        raise ValueError("EEPROM header reports an invalid filesystem size")

    return fs_total - fs_offset


def write_littlefs_dump_to_file(data, output_path):
    """Writes a LittleFS dump as hex text to a file."""
    with open(output_path, "w") as output:
        output.write(''.join('{:02x}'.format(byte) for byte in data))


def check_littlefs_dump_against_file(data):

    with open("littlefs_blob_uploader", "r") as output:
        fs_dump = bytearray.fromhex(output.read())
        if list(fs_dump) == list(data):
            return True
        else:
            return False


def get_littlefs_image():
    with open("littlefs_blob_uploader", "r") as output:
        fs_dump = bytearray.fromhex(output.read())

    return fs_dump


if __name__ == "__main__":
    print(utils.hexString(generate_header_data(0x0000)))
