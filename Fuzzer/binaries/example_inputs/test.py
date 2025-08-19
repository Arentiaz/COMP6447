import os

textchars = bytearray({7,8,9,10,12,13,27} | set(range(0x20, 0x100)) - {0x7f})
is_binary_string = lambda bytes: bool(bytes.translate(None, textchars))
print(is_binary_string(open('plaintext3.txt', 'rb').read(1024)))
print(is_binary_string(open('plaintext2.txt', 'rb').read(1024)))
