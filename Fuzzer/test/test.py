
import subprocess
from pwn import *
executableFile = "json2"
framePointer = ""
jumpPointer = []

command = 'objdump -d ' + executableFile + '| grep "<frame_dummy>:"| cut -d " " -f 1 | cut -b 13-'
process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
stdout, stderr = process.communicate()

framePointer = stdout.decode()

command = 'objdump -d ' + executableFile + '| grep "\sj.*"| cut -d ":" -f 1 | cut -b 5-'
process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
stdout, stderr = process.communicate()
jumpPointer = stdout.decode().split("\n")

index = 0
for p in jumpPointer:
    if p >= framePointer:
        break
    index += 1
print(jumpPointer[index:-1])
