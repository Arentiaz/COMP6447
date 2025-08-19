from PIL import Image, ImageOps
from PIL.ExifTags import TAGS
import subprocess
import io
import struct
from pwn import *

counter = 0
def runPayload(payload, executableFile):
    global counter
    process = subprocess.run([executableFile],input = payload, capture_output = True)
    if process.returncode != 0 and process.returncode != 1:
        print("=====================================")
        counter += 1
    print(process)

def malform_huffman_table(data):
    # Open the JPEG file in binary mode

    # JPEG files start with 0xFFD8 (Start of Image marker)
    if data[:2] != b'\xFF\xD8':
        raise ValueError("Not a valid JPEG file")

    # Initialize index
    index = 2
    indexes = []
    # Iterate through the segments
    while index < len(data):
        # Each segment starts with 0xFF followed by the marker byte
        if data[index] != 0xFF:
            break
        marker = data[index + 1]

        # Huffman Table marker is 0xC4 (Define Huffman Table, or DHT)
        if marker == 0xC4:
            indexes.append(index)
            
        index += 2 + struct.unpack(">H", data[index + 2:index + 4])[0]
    for i in indexes:
        size  = u8(data[index + 3:index + 4])
        for j in range(0,size):
            #add
            testData = data[:i + 4 + j] + p8(random.randint(0,255)) + data[i + 6 + j:]
            runPayload(testData, "./jpg1")
            #replace
            testData = data[:i + 4 + j] + p8(random.randint(0,255)) + data[i + 5 + j:]
            runPayload(testData, "./jpg1")
        #change size of huffman table
        for j in range(0,50):
            testData = data[:i + 3] + p8(random.randint(0,255)) + data[i + 4:]
            runPayload(testData, "./jpg1")

def malform_quantization_table(data):
    # Locate the DQT (Define Quantization Table) marker
    dqt_marker = b'\xFF\xDB'
    dqt_index = data.find(dqt_marker)

    if dqt_index == -1:
        print("No quantization table found.")
        return

    # Move to the quantization table data (2 bytes for the marker, 2 bytes for the length)
    dqt_data_index = dqt_index + 4

    # Quantization tables are typically 64 bytes each. Modify the values here.
    # Here, we are corrupting the first 64-byte table.

    for i in range(64):
        # Inject a high value to cause overflow or unusual compression behavior
        testdata = data
        for j in range(50):
            testdata[dqt_data_index + i] = random.randint(0,255)  # Set each byte to a random byte
            runPayload(testdata, "./jpg1")


f = open("jpg1.txt","rb")
payload = f.read()
size = len(payload)
print(payload[:4])

with Image.open("jpg1.txt") as img:
    # Get existing EXIF data
    exif_data = img.info.get("exif")
    
    # Example: Modifying metadata (e.g., changing description)
    new_exif_data = img.getexif()
    new_exif_data[270] = "2"*(10000)  # Tag 270 is ImageDescription

    # Save the new image with updated EXIF
    #img.save("not.jpg", exif=new_exif_data)
    
    #modify the size
    width, height = img.size
    img.resize((width + 500, height + 500))

    byte_stream = io.BytesIO()
    img.save(byte_stream, format='JPEG', exif=new_exif_data, dpi = (-50,50))


image_data = byte_stream.getvalue()
image_data = bytearray(image_data)

malform_huffman_table(image_data)
malform_quantization_table(image_data)

#maybe try setting to a png?
#image_data = image_data[4:]
#image_data = b'\x89\x50\x4e\x47' + image_data

runPayload(image_data, "./jpg1")
print(counter)