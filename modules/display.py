import asyncio
import json
import curses
import subprocess
from curses import wrapper
import os

class display:
    def __init__(self, basedir) -> None:
        self._basedir = basedir
        self.initialized = False
        self.id=0
        ###Initialize the display buffer and size
        # get size of terminal
        self.size = os.get_terminal_size()
        # Buffer is a 2D array of cells, each cell is a list of [value, char, type]
        self.buffer = [[[0, " ", "background"] for _ in range(self.size[0])] for _ in range(self.size[1])] #cols/rows
        ###

        
        def DispConfig():
            with open(f"{self._basedir}/configs/screens.json", "r") as a:
                b= json.load(a)
            c=[]
            for a in b:
                if any(not char.isdigit() for char in b[a]):
                    _a=(b[a]["command"])
                    c.append(_a)
                else:
                    _a=[]
                    for n in b[a]: 
                        _a.append(b[a][n]["command"])
                    c.append(_a)  
            return c
        
        
        ###DISPLAY
        #["echo test", ["echo test2", "echo test3", "echo test4"],["echo test6", "echo test7"]]
        self.displayconfig = DispConfig()
        self.displayloc = []
        self.displaysize = []
        self.display = []
       
        #-1 = full row/column
        
        ###BORDER
        # x, y, char | ():selection []:Range
        self.borderConstraints= [
                                 [(0, self.size[0] - 1), [1, self.size[1] - 1]], #vertial outside border
                                 [[0, self.size[0] - 1], (0, self.size[1] - 1)], #horizontal outside border
                                ]
        
        
        # border intersection characters based on surrounding border cells
        self.intersections = {("ud"): "│", ("lr"): "─", ("dr"): "┌", ("dl"): "┐", ("ur"): "└", ("ul"): "┘", ("udr"): "├", ("udl"): "┤", ("dlr"): "┬", ("ulr"): "┴", ("udlr"): "┼"}
        ###
    
    class displayWindow:
            def __init__(self, pos: tuple = (0, 0), size: tuple = (5, 5), execute: str = "echo No command specified"):
                self.pos = pos
                self.size = size
                self.execute = execute
                self.buffer = [[[0, " ", "background"] for _ in range(size[0])] for _ in range(size[1])] #cols/rows

            def addStr(self, pos: tuple = (0, 0), string: str = "NONE"):
                x=pos[0]
                y=pos[1]
                offsetX=0
                offsetY=0
                itr=0    
                for char in string:
                    try:
                        if self.buffer[y+offsetY][x+offsetX]:
                            self.buffer[y+offsetY][x+offsetX][1] = char
                            offsetX+=1
                            pass
                    except:  
                        pass
                    itr+=1
                    
            def classTest(self):
                result = subprocess.run(self.execute.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout
                
                self.buffer[0][0][1] = "X"
                self.addStr((1, 1), result)
                self.buffer[-1][-1][1] = "X"
                
   
    def createDisplays(self):
        _x,_y=0,0 
        with open(f"{self._basedir}/configs/screens.json", "r") as a:
            b= json.load(a)
        c=[]
        for a in b:
            if any(not char.isdigit() for char in b[a]):
                _a=(b[a]["command"])
                c.append(_a)
            else:
                for n in b[a]: 
                    _a=(b[a][n]["command"])
                    c.append(_a)

                
            
        i=0
        #Loops through display configs
        for l in self.displayconfig:
            if isinstance(l, list):###LIST
                for o in l: 
                    if l != self.displayconfig[-1]:###sets position and size of windows
                        if o != l[-1]:
                            self.display+=[self.displayWindow(pos=(_x+1, _y+1), size=(self.size[0]//self.displayconfig.__len__()-1, self.size[1]//l.__len__()-1), execute=c[i])]
                            _y+=self.size[1]//l.__len__()
                        else:# handles the final window in a nested window config<==
                            self.display+=[self.displayWindow(pos=(_x+1, _y+1), size=(self.size[0]//self.displayconfig.__len__()-1, self.size[1]-_y-2), execute=c[i])]
                            _y=0
                    else:###handles the offset of the final column to fix issues with the window being too large or small <==
                        if o != l[-1]:
                            self.display+=[self.displayWindow(pos=(_x+1, _y+1), size=(self.size[0]-_x-2, self.size[1]//l.__len__()-1), execute=c[i])]
                            _y+=self.size[1]//l.__len__()
                        else:
                            self.display+=[self.displayWindow(pos=(_x+1, _y+1), size=(self.size[0]-_x-2, self.size[1]-_y-2), execute=c[i])]
                    i+=1
                    
                _x+=self.size[0]//self.displayconfig.__len__()
                pass  
            if isinstance(l, str):###STRING
                # x, y, w, h = l
                self.display+=[self.displayWindow(pos=(_x+1, _y+1), size=(self.size[0]//self.displayconfig.__len__()-1, self.size[1]-2), execute=c[i])]
                _x+=self.size[0]//self.displayconfig.__len__()
                _y=0
                i+=1
                
    
    def updateDisplays(self):
        act=0
        for w in self.display:
            if act < self.display.__len__():
                act+=1
                if isinstance(w, self.displayWindow):
                    w.classTest()
                    w.buffer
                    for _y in range(w.size[1]):
                        for _x in range(w.size[0]): 
                            self.buffer[_y+w.pos[1]][_x+w.pos[0]][1] = w.buffer[_y][_x][1]
                            self.buffer[_y+w.pos[1]][_x+w.pos[0]][2] = "window"
                            w.buffer
                            w.pos
                            w.size
            # return
                    
    async def updateBuffer(self):
        x=0
        y=0
        
        #TODO: create background render, might be abit complex for what i want
        # border check
        async def isBorder():# marks cells as border
            async def matches(spec, value):
                ###border spec types:
                if spec == -1: #whole line
                    return True
                if isinstance(spec, list): #range
                    return spec[0] <= value <= spec[1]
                if isinstance(spec, tuple): #selection
                    if value in spec:
                        return True      
                return spec == value #int #TODO: add error handling
            
            # border check for displays
            async def windowBorder(ref: list[str]|str, x: int|None = None, y: int|None = None, w: int|None = None, h: int|None = None):#
                w=self.size[0]//ref.__len__() if w is None else w #cell width
                h=self.size[1] if h is None else h #cell height
                _x=0 if x is None else x
                _y=0 if y is None else y
                debugval = {"x": _x, "y": _y, "w": w, "h": h}
                for wc in ref:
                    _x=x if x != None else _x
                    _y=y if y != None else _y
                    _w=w if w != None else _x
                    _h=h if h != None else _y
                    
                    #Horizontal Line
                    if isinstance(wc, list): 
                        a=h//wc.__len__()
                        for p in range(wc.__len__()):
                            _w=w//wc.__len__()
                            if p < wc.__len__()-1:
                                for l in range(w):
                                    if ref.index(wc) <= ref.__len__()-1:
                                        self.buffer[_y+a][_x+l][2]="border" #set border
                            _y+=a   
                        _y=0
                        _x+=w
                        x=_x
                        for l in range(h):
                            if ref.index(wc) < ref.__len__()-1:
                                self.buffer[_y+l][_x][2]="border"   
                            pass
                                         
                    #Vertical Line
                    if isinstance(wc, str) and len(wc) > 1:
                        _x+=w
                        x=_x
                        for l in range(h):
                            if ref.index(wc) < ref.__len__()-1:
                                self.buffer[_y+l][_x][2]="border"      
                                            
            async def border(x, y):
                for _x, _y in self.borderConstraints:
                    if await matches(_x, x) and await matches(_y, y):
                        return [True]
                return [False]
            
            
            # applies character to cell that corosponds to a given character 
            for x in range(self.size[0]):
                for y in range(self.size[1]):
                    _val = await border(x, y)
                    ##Just for astetics, this will be used to animate the border drawing on startup
                    if _val[0]:
                        self.buffer[y][x][2]="border"

            
            await windowBorder(self.displayconfig)
            
            

        async def getBorderChar(x, y):
            border = ""
            if self.buffer[y][x][2]=="border":
                try:
                    if self.buffer[y-1][x][2] == "border" and y >= 1 : border+="u" #up
                except IndexError:
                    pass
                try:
                    if self.buffer[y+1][x][2] == "border": border+="d" #down
                except IndexError:
                    pass
                try:
                    if self.buffer[y][x-1][2] == "border" and x >= 1: border+="l" #left
                except IndexError:
                    pass
                try:
                    if self.buffer[y][x+1][2] == "border": border+="r" #right
                except IndexError:
                    pass
                try:
                    return self.intersections[border]
                except KeyError:
                    if "u" in border or "d" in border:
                        return "│"
                    if "l" in border or "r" in border:
                        return "─"

                    return "#" 
            ###border character selection
            
            return " "

        await isBorder()
        
        x, y = 0, 0         
        for x in range(self.size[0]):
            for y in range(self.size[1]):            
                _char = await getBorderChar(x, y)
                self.buffer[y][x][1]=_char             

    async def draw(self, stdscr):
        for y in range(self.size[1]):
            for x in range(self.size[0]):
                
                try:
                    stdscr.addch(y, x, self.buffer[y][x][1])
                    if self.initialized: await asyncio.sleep(0.000)
                    stdscr.refresh()
                except curses.error:
                    h, w = stdscr.getmaxyx()

