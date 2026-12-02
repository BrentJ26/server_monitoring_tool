import os
import subprocess

#a = os.execv("/bin/screen", ["screen", "-ls"])
input = "screen -ls "
def testResult(input):
    result = subprocess.run(input.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print(result.stdout)

testResult(input)


print(type({"a"}))