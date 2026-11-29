import asyncio
import curses
from curses import wrapper
import os

class display:
    def __init__(self) -> None:
        self.initialized = False

        self.size = os.get_terminal_size()
        self.buffer = [[[0, " ", "background"] for _ in range(self.size[0])] for _ in range(self.size[1])] #cols/rows

        self.displays = [0,[1,2],[3,4,5]]
        #-1 = full row/column
        
        #lower = higher layer
        self.borderConstraints= [ #x, y, char
                                  [(0, self.size[0] - 1), [1, self.size[1] - 1], "│"],
                                  [[0, self.size[0] - 1], (0, self.size[1] - 1), "─"]
                                ]
        
        self.intersections = [["ld", "┌"], ["rd", "┐"], ["lu", "└"], ["ru", "┘"], ["l", "├"], ["r", "┤"], ["u", "┬"], ["d", "┴"], ["center", "┼"]]
        self.borderIntersections=[]#leave blank for now, will be filled in by updateBuffer
        pass
    
    async def updateBuffer(self):
        x=0
        y=0
        
        #TODO: create background render, might be abit complex for what i want
        
        # border check
        # verify given cell is border
        async def isBorder(x,y):
            async def matches(spec, value):

                if spec == -1: #whole line
                    return True
                if isinstance(spec, list): #range
                    return spec[0] <= value <= spec[1]
                if isinstance(spec, tuple): #selection
                    if value in spec:
                        return True               
                return spec == value #int #TODO: add error handling
              
            for _x, _y, _char in self.borderConstraints:
                if await matches(_x, x) and await matches(_y, y):
                    return [True, _char]
            return [False, " "]
        # applies character to cell that corosponds to a given character 
        for x in range(self.size[0]):
            for y in range(self.size[1]):
                _val = await isBorder(x, y)
        
                if _val[0]:
                    self.buffer[y][x][1]=_val[1]
                    self.buffer[y][x][2]="border"

    async def draw(self, stdscr):
        for y in range(self.size[1]):
            for x in range(self.size[0]):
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


