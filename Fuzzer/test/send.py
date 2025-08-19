import subprocess
def runPayload(payload, executableFile):
    process = subprocess.run([executableFile],input = payload, capture_output = True)
    print(process)


f = open("not.jpg","rb")
payload = f.read()
runPayload(payload, "./jpg1")