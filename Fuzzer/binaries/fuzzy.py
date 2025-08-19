#!/usr/bin/env python
# coding: utf-8

# In[263]:


import re
import json
import math
import subprocess
import copy


# In[264]:


def runPayload(payload, executableFile):
    process = subprocess.run([executableFile],input = payload, capture_output = True, text = True)
    print(process.stdout)
    if process.returncode != 0:
        return process,True
    return process, False


# In[265]:


def filterJson(data):
    filteredData = re.findall(",|\n",data)
    print(filteredData)
    return True


# In[266]:


def iterationFromSize(inputSize):
    if inputSize <= 0:
        return range(0,1000)
    else:
        return list(reversed(range(inputSize + 1)))


# In[267]:


def filterCsv(data):
    filteredData = data.split("\n")[:-1]
    rows = len(filteredData)
    columns = len(re.findall(",",filteredData[0]))
    dataArray = []
    for d in filteredData:
        dataArray.append(d.split(","))
    return rows, columns, dataArray
#"[[],[],[],[]]"


# In[268]:


def checkRun(testData, executableFile):
        process, found = runPayload(testData, executableFile)
        if found == True:
            print("Exploit was found")
            print(process)
            return True
        return False


# In[269]:


def assembleCsv(data):
    payload = ""
    for d in data:
        for j in d:
            payload += j +','
        payload = payload[:-1] + '\n'
    return payload[:-1]


# In[270]:


def fuzzArrayType(rowNumber, data, originalData, numOfColumns, inputSize, executableFile, rowSize):
    tempData = copy.deepcopy(data)
    for i in range(0,numOfColumns + 1):
        for j in inputSize:
            print("changing Row:\t" + str(rowNumber))
            print("changing Column:\t" + str(i))
            print("iteration: " + str(j))
            tempData[rowNumber][i] = "A"*j
            if checkRun(assembleCsv(tempData), executableFile):
                return True
        #print("changing Row:\t" + str(rowNumber))
        #print("changing Column:\t" + str(i))
        #print("iteration: " + str(j))
        #print(tempData)
        tempData[rowNumber][i] = originalData[rowNumber % rowSize][i]


# In[271]:


class Csv: #currently works for csv1 and csv2
    def __init__(self, data, executableFile, inputSize):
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
                    return True
                counter += 1

            tempData += self.dataArray
            rowCounter += self.rows


# In[272]:


class Json:
    def defineKeys(self,data):
        keyArray = []
        for d in data:
            keyArray.append(d)
        return keyArray
    
    def __init__(self, data, executableFile, inputSize):
        self.data = json.loads(data)
        self.size = len(self.data)
        self.keyArray = self.defineKeys(self.data)
        self.executableFile = executableFile
        self.inputSize = iterationFromSize(inputSize)

    def assembler(self, testData, index):
        key = self.keyArray[index]
        data =  self.data[key]

        #if int
        if isinstance(data, int):
            for iteration in range (0,1000):
                testData[key] = iteration
                if checkRun(json.dumps(testData), self.executableFile):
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
                print("Amazing")
                break

    


# In[273]:


def testCSV(data):
    filteredData = data.split("\n")[:-1]
    num = re.findall(",",filteredData[0])
    for d in filteredData:
        if num != re.findall(",",d):
            return False
    return True


# In[274]:


def typeDef(data):
    if data[0] == "{":
        return "json"
    elif data[0] == "<":
        return "xml"
    elif testCSV(data):
        return "csv"
    else:
        return "plaintext"


# In[275]:


def sanitiseAssembly(stdout):
    setSize = (stdout[:-1]).split(",")
    print(setSize)
    size = int(setSize[0][1:],16)
    #print("buffer input is size: " + str(size))
    return(size)


# In[276]:


def getInputSize(executableFile):
    #objdump -d ./binaries/executable | grep -B 2 "call.*get" | grep 0x   absolute gaming
    readCommands = ["get", "fread"]
    for c in readCommands:
        command = 'objdump -d ' + executableFile + ' | grep -B 2 "call.*' + c + '" | grep 0x | rev | cut -d " " -f 1 | rev'
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # Capture the output and errors
        stdout, stderr = process.communicate()

    # Decode and print the output
        if stderr:
            print(f"Error: {stderr.decode()}")
            return -1
        if stdout:
            return sanitiseAssembly(stdout.decode())


# In[277]:


def fuzzer(binary_path, input_path, output_path):
    executableFile = "./binaries/json2"
    file = open("example_inputs/json2.txt","r")
    try:
        data = file.read()
        fileType = typeDef(data)
    except:
        fileType = "binary"
    #print(fileType)
    inputSize = getInputSize("./binaries/csv1")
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


