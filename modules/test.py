import asyncio
from curses import wrapper
import os

class displays:
    def __init__(self) -> None:
        

        self.size = os.get_terminal_size()
        self.buffer = [[[0, " "] for _ in range(self.size[0])] for _ in range(self.size[1])] #cols/rows

        self.displays = [0,[1,2],[3,4,5]]
        #-1 = full row/column
        self.borderConstraints = [[0, [1, self.size[1] - 2]]] #lower = higher layer
        pass
    
    async def updateBuffer(self):
        # for disp in self.displays:
        async def isBorder(x,y):
            async def matches(spec, value):
                if spec == -1:
                    return True
                if isinstance(spec, list):
                    return spec[0] <= value <= spec[1]
                return spec == value
            
                
            for _x, _y in self.borderConstraints:
                if await matches(_x, x) and await matches(_y, y):
                    return True
            return False

        x=0
        y=0
        for x in range(self.size[0]):
            for y in range(self.size[1]):
                if await isBorder(x, y):
                    self.buffer[y][x][1]="|"
        print(self.buffer)

###NEXT: WORK THE NEW CLASS INTO USING CURSES 
def main(stdscr):
    # Clear screen
    d=displays()
    asyncio.run(d.updateBuffer())
    stdscr.clear()

    

wrapper(main)  


