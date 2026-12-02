import asyncio
import curses
from curses import wrapper
import os

class display:
    def __init__(self) -> None:
        self.initialized = False
        self.id=0
        ###Initialize the display buffer and size
        # get size of terminal
        self.size = os.get_terminal_size()
        # Buffer is a 2D array of cells, each cell is a list of [value, char, type]
        self.buffer = [[[0, " ", "background"] for _ in range(self.size[0])] for _ in range(self.size[1])] #cols/rows
        ###

        ###DISPLAY
        #
        self.displayconfig = ["echo test", ["echo test2", "echo test3", "echo test4"], ["echo test5", "echo test7"]]
        self.displaytransform = []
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
    
    def Display(self, pos: tuple = (0, 0), execute: str = "echo No command specified"):
        def getSize():
            return self.size
        
        _initialize = False
        _execute = execute
        buffer = self.buffer
        position = pos
        size = getSize()
        
        return self.display
    
    def InitDisplay(self, newDisplay):
        self.id+=1
        for i in self.displayconfig:
            self.display += [[self.id, self.Display()]]
                
        
    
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
            async def windowBorder(ref: list|str, x: int|None = None, y: int|None = None, w: int|None = None, h: int|None = None):#
                w=self.size[0]//ref.__len__() if w is None else w #cell width
                h=self.size[1] if h is None else h #cell height
                _x=0 if x is None else x
                _y=0 if y is None else y
                debugval = {"x": _x, "y": _y, "w": w, "h": h}
                for wc in ref:
                    _x=x if x != None else _x
                    _y=y if y != None else _y
                    
                    #Horizontal Line
                    if isinstance(wc, list): 
                        a=h//wc.__len__()
                        for p in range(wc.__len__()-1):
                            for l in range(w):
                                self.buffer[_y+a][_x+l][2]="border" 
                            _y+=a
                        _y=0
                        _x+=w
                        x=_x
                        for l in range(h):
                            self.buffer[_y+l][_x][2]="border"   
                            pass
                                   
                                
                    #Vertical Line
                    if isinstance(wc, str) and len(wc) > 1:
                        print(f"{ref.index(wc)}: {wc}")
                        _x+=w
                        x=_x
                        for l in range(h):
                            if ref.index(wc) < ref.__len__()-1:
                                self.buffer[_y+l][_x][2]="border"   
                        print(f"windowBorder: {ref}")      
                    
                                    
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
                        await asyncio.sleep(0.005)
            
            await windowBorder(self.displayconfig)
            
            

        async def getBorderChar(x, y):
            border = ""
            #print(self.buffer[y+1][x][2])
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
                
                ###print(f"border: {border}")
                ###print(f"char: {self.intersections}")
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
                await asyncio.sleep(0.001)
                #print(self.buffer[y][x][1])
                try:
                    stdscr.addch(y, x, self.buffer[y][x][1])
                    if self.initialized: await asyncio.sleep(0.003)
                    stdscr.refresh()
                except curses.error:
                    h, w = stdscr.getmaxyx()
                    #raise RuntimeError(f"failed at y={y}, x={x}, window={h}x{w}")
                
#UPDATE ORDER
###background
###borders
###text
###

###NEXT: WORK THE NEW CLASS INTO USING CURSES 
def main(stdscr):
    # Clear screen
    d=display()
    asyncio.run(d.updateBuffer())
    stdscr.clear()

    asyncio.run(d.draw(stdscr))
    stdscr.getch()  # Wait for user input before exiting

wrapper(main)  


