import os
import subprocess
import json

# a = os.execv("/bin/screen", ["screen", "-ls"])

input = "screen -ls "
def testResult(input):
    result = subprocess.run(input.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print(result.stdout)





def fullTest(baseDir):
    _baseDir=baseDir
    with open(f"{_baseDir}/configs/screens.json", "r") as a:
        b= json.load(a)
        for a in b:
            if any(not char.isdigit() for char in b[a]):
                print(b[a])
            else:
                print("---->",b[a])
            
