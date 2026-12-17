import modules.test as test
import modules.display as display
import os
import curses
from curses import wrapper
import asyncio
running=True
baseDir = os.path.dirname(os.path.abspath(__file__))


test.fullTest(baseDir)

def main(stdscr):
    # Clear screen
    curses.curs_set(0)  # Hide the cursor
    d=display.display(baseDir)
    asyncio.run(d.updateBuffer())
    d.createDisplays()
    d.updateDisplays()
    stdscr.clear()
    asyncio.run(d.draw(stdscr))# First pass, draws borders to screen
    stdscr.getch()  # Wait for user input before exiting
    
    while running and __name__ == "__main__":
        d.updateDisplays()
        stdscr.clear()
        asyncio.run(d.draw(stdscr))# First pass, draws borders to screen
        stdscr.getch()  # Wait for user input before exiting
        

wrapper(main)  




