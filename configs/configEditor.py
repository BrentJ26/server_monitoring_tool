import json
import os
import subprocess

class Editor:
    def __init__(self) -> None:
        self.baseDir = os.path.dirname(os.path.abspath(__file__))
        self.active=True
        self.state=["main","main"]
        self.key=next(iter(self.state))
        self.states={"main":{"main"}, "window":{"main", "create", "edit", "remove"}, }
        self.configs=[]
        files = os.listdir(os.path.dirname(os.path.abspath(__file__)))
        for file in files:
            if file.endswith(".json"):
                self.configs.append(file)
    
    def stateMachine(self):
        exec(f"")
    def updateState(self, newState: str="main.main"):
        _newState = newState.lower().split(".")
        if _newState[1] in self.states[_newState[0]]:
            self.state=[_newState[0],_newState[1]]
            print(self.state)


    def update(self):
        self.stateMachine()
        
        match self.state[0]:
            case "main":
                self.mainMenu()
            case "window":
                self.screensMenu()

    
    def mainMenu(self):
        print("Which File Do Would You like To Open?")
        i=0
        files=["screens"]
        for file in self.configs:
            i+=1
            print(f"{i}: {files[i-1]}")
        print("\nInput: {1, 2, 3}")
        _tmp = input(">")
        subprocess.run('cls' if os.name == 'nt' else 'clear')
        match _tmp:
            case "1":
                self.updateState("window.main")
                pass
            case _:
                print(f"Not Valid: {_tmp}")
                input("<<Press Any Key>>")
        
        subprocess.run('cls' if os.name == 'nt' else 'clear')
        
    def screensMenu(self):
        with open(f"{self.baseDir}/screens.json", "r") as file:
            file = json.load(file)
        
        def main():
            print("Options:\n 1: Create\n 2: Edit\n 3: Remove\n 4:Return To Menu")
            _tmp = input() 
            input(">")
            pass
        def create():
            pass
        def edit():
            print("Which File To Edit")
            for items in file:
                print(f"[{items}]: \nName: {file[items]["name"]} \nCommand: {file[items]["command"]}")
            input()
        def remove():
            pass
        
        
        match self.state[1]:
            case "main":
                main()
            case "create":
                create()
            case "edit":
                edit()
            case "remove":
                remove()
            case _:
                self.stat="main"
                main() 
        

            
        
            


E=Editor()

while E.active:
    E.update()
