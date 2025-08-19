#!/usr/bin/env python3


import os
import re
import json
import math
import subprocess
import copy

#actually uses the payload to run the executable
def runPayload(payload, executableFile):
    process = subprocess.run([executableFile],input = payload, capture_output = True, text = True)
    #print(process.stdout)
    if process.returncode != 0:
        return process,True
    return process, False

#creates the array storing iteration numbers to go through
def iterationFromSize(inputSize):
    if inputSize <= 0:
        return range(0,1000)
    else:
        return list(reversed(range(inputSize + 1)))

#creates a 2D array from the CSV text file
def filterCsv(data):
    filteredData = data.split("\n")[:-1]
    rows = len(filteredData)
    columns = len(re.findall(",",filteredData[0]))
    dataArray = []
    for d in filteredData:
        dataArray.append(d.split(","))
    return rows, columns, dataArray

#call the runpayload function (lol can probably remove this funtion)
def checkRun(testData, executableFile):
        process, found = runPayload(testData, executableFile)
        if found == True:
            print(process)
            return True
        return False

#reassembles the csv from the 2D array
def assembleCsv(data):
    payload = ""
    for d in data:
        for j in d:
            payload += j +','
        payload = payload[:-1] + '\n'
    return payload[:-1]

#creates a new array, and iterativley changes the internal data, according to the array of iterations
def fuzzArrayType(rowNumber, data, originalData, numOfColumns, inputSize, executableFile, rowSize):
    tempData = copy.deepcopy(data)
    for i in range(0,numOfColumns + 1):
        for j in inputSize:
            tempData[rowNumber][i] = "A"*j
            if checkRun(assembleCsv(tempData), executableFile):
                print("Successful Payload was Found:\n")
                print(assembleCsv(tempData))
                return True
        tempData[rowNumber][i] = originalData[rowNumber % rowSize][i]

#CSV calss
class Csv: #currently works for csv1 and csv2
    def __init__(self, data, executableFile, inputSize: int):
        self.rows, self.columns ,self.dataArray = filterCsv(data)
        self.numCells = self.rows * self.columns
        self.data = data
        self.executableFile = executableFile
        if inputSize > 0:
            self.inputSize = iterationFromSize(inputSize)[:50]
        else:
            self.inputSize = iterationFromSize(inputSize)
        #print(self.dataArray); print(self.rows); print(self.columns); print(self.numCells); print(self.data)

    def fuzzData(self):
        tempData = copy.deepcopy(self.dataArray)
        counter = 0
        rowCounter = self.rows

        for i in range(0,20):
            while counter < rowCounter:
                if fuzzArrayType(counter, tempData, self.dataArray, self.columns, self.inputSize, self.executableFile, self.rows):
                    print("Error was found for file of CSV type: " + self.executableFile + "\n")
                    return True
                counter += 1

            tempData += self.dataArray
            rowCounter += self.rows

#JSON Class
class Json:
    def defineKeys(self,data):
        keyArray = []
        for d in data:
            keyArray.append(d)
        return keyArray
    
    def __init__(self, data, executableFile, inputSize: int):
        self.data = json.loads(data)
        self.size = len(self.data)
        self.keyArray = self.defineKeys(self.data)
        self.executableFile = executableFile
        self.inputSize = iterationFromSize(inputSize)

    #simialr to fuzzArrayType for iterativley chaning and testing data according to iteration.
    def assembler(self, testData, index):
        key = self.keyArray[index]
        data =  self.data[key]

        #if int
        if isinstance(data, int):
            for iteration in range (0,1000):
                testData[key] = iteration
                if checkRun(json.dumps(testData), self.executableFile):
                    print("Successful Payload was found: ")
                    print(json.dumps(testData))
                    return True
            #if self.assembler(self.Data, index + 1):
                #return True
        #if list
        elif isinstance(data, list):
            pass

        #if string
        else:
            for iteration in self.inputSize:
                testData[key] = "A"*iteration
                if checkRun(json.dumps(testData), self.executableFile):
                    return True

    def fuzzData(self):
        for index in range(0,self.size):
            if self.assembler(self.data, index):
                print("Error was found for file of JSON Type: " + self.executableFile + "\n")
                return True

#check if a file is a csv file.
def testCSV(data):
    filteredData = data.split("\n")[:-1]
    num = re.findall(",",filteredData[0])
    for d in filteredData:
        if num != re.findall(",",d):
            return False
    return True

#define the file type
def typeDef(data):
    if data[0] == "{":
        return "json"
    elif data[0] == "<":
        return "xml"
    elif testCSV(data):
        return "csv"
    else:
        return "plaintext"

#remove useless characters from the assembly part of the code to get the size
def sanitiseAssembly(stdout):
    setSize = (stdout[:-1]).split(",")
    size = int(setSize[0][1:],16)
    return(size)

def getInputSize(executableFile):
    #objdump -d ./binaries/executable | grep -B 2 "call.*get" | grep 0x   absolute gaming
    #for some reason get becomes <_init+0x170> and fread becomes <_init+0x100> when using a dockerfile
    readCommands = ["<_init+0x170>", "<_init+0x100>", "get", "fread"]
    for c in readCommands:
        #'objdump -d .' + executableFile + '|grep -B 2 "call.*' + c +'"| grep "esi" | rev | cut -d " " -f 1 | rev'
        command = 'objdump -d .' + executableFile + '|grep -B 2 "call.*' + c +'"| grep "esi" | rev | cut -d " " -f 1 | rev'
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # Capture the output and errors
        stdout, stderr = process.communicate()
    # Decode and print the output
        if stderr:
            print(f"Error: {stderr.decode()}")
            return -1
        if stdout:
            return sanitiseAssembly(stdout.decode())
        else:
            return 0

#starting fuzzy function for the actual fuzzing.
def fuzzyer(binary_path, input_path, output_path):
    executableFile = binary_path
    file = open(input_path,"r")
    try:
        data = file.read()
        fileType = typeDef(data)
    except:
        fileType = "binary"
    #print(fileType)
    inputSize = getInputSize(executableFile)
    match fileType:
        case "json":
            dataClass = Json(data, executableFile, inputSize)
        case "csv":
            dataClass = Csv(data, executableFile, inputSize)
        case "xml":
            pass
        case "plaintext":
            pass
        case "binary":
            pass
    dataClass.fuzzData()

def run_fuzzer():
    binary_dir = "/binaries"
    binaries = [
        f for f in os.listdir(binary_dir) if os.path.isfile(os.path.join(binary_dir, f))
    ]

    for binary_name in binaries:
        # Paths for binary, input, and output
        binary_path = os.path.join(binary_dir, binary_name)
        input_path = os.path.join("/example_inputs", f"{binary_name}.txt")
        output_path = os.path.join("/fuzzer_output", f"bad_{binary_name}.txt")
        # Create empty file for the output
        with open(output_path, "wb") as f:
            #put here function call to output data to output files
            pass
        
        try:
            if (
                os.path.exists(binary_path)
                and os.path.exists(input_path)
                and os.path.exists(output_path)
            ):
                # Fuzzer logic
                fuzzer(binary_path, input_path, output_path)

        except Exception as e:
            print(f"Error fuzzing {binary_name}: {e}") 

def printFileDirs(binary_path, input_path, output_path):
    print("binary paths:")
    print(binary_path)
    print("input paths:")
    print(input_path)
    print("output paths")
    print(output_path)

def fuzzer(binary_path, input_path, output_path):
    fuzzyer(binary_path, input_path, output_path)
    #printFileDirs(binary_path, input_path, output_path)

if __name__ == "__main__":
    run_fuzzer()

