import asyncio
from curses import wrapper
import os

class display:
    def __init__(self) -> None:
        

        self.size = os.get_terminal_size()
        self.buffer = [[[0, " "] for _ in range(self.size[0])] for _ in range(self.size[1])] #cols/rows

        self.displays = [0,[1,2],[3,4,5]]
        #-1 = full row/column
        
        self.borderConstraints = [[0, [1, self.size[1] - 2], ["─"]], [[1, self.size[0] - 2], 0, ["│"]]] #lower = higher layer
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
            
                
            for _x, _y, _char in self.borderConstraints:
                if await matches(_x, x) and await matches(_y, y):
                    return [True, _char]
            return [False, " "]

        x=0
        y=0
        for x in range(self.size[0]):
            for y in range(self.size[1]):
                _val = await isBorder(x, y)
        
                if _val[0]:
                    print(_val)
                    self.buffer[y][x][1]=_val[1]
        print(self.buffer)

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

    

wrapper(main)  


