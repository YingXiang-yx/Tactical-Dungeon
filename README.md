# 550497532_Final project

**This code is for COMP9001 Final project `Tactical Dungeon`**

This game was inspired by Mario + Rabbids Kingdom Battle, a turn-based tactical game on Nintendo Switch. However, the original game features complex mechanics with fixed maps which may spend player lots of time when solving problems. This project is a simplified and lightweight explanation. It features randomly generated grid maps, a streamlined action point system and reduced difficulty. While facilitating operation, it provides more fun for the game through randomly generated maps and weapons.

**Python version**: This code is in Python3

**Package Requirements**: No additional installation is required. All libraries used are part of Python's standard library.

**FILE DESCRIPTIONS-Structure & Documentation**
The whole project have 4 python files and 2 text files. While the text files, including records.txt and savegame.txt, do not need to appear at the beginning and will show when loading the code.

Besides,4 python files are main.py, action.py, creature.py and map.py

map.py:
    Responsible for generating the game map, placing random walls, and providing helper functions for checking walkabletiles and placing creatures.

creature.py
    Defines all game entities: the Player class, Monster subclasses (Goblin, Ogre, Dragon), and Weapon classes (Sword, Bomb). Handles movement, combat stats, and monster AI turn logic.

action.py
    Handles game actions including player attack logic, ray path calculation, and file I/O for saving/loading games and recording high scores.

main.py
    The main entry point of the program. Contains the tkinter GUI, including all windows (main menu, game screen, dialogs), keyboard input handling, and game flow control.

**HOW TO RUN**:Run the following command in the project folder:
 
    python3 main.py

**HOW TO PLAY**:
Run `main.py` to open the main menu, which has four options:
    - 'New Game' — start a fresh run
    - 'Load Game' — resume your last saved game
    - 'Records' — view past results
    - 'Quit' — exit

After click 'New Game', You'll see a quick instructions screen, then a name prompt (defaults to 'Hero' if left blank), then a randomly assigned weapon. Click through to enter the dungeon.

In side the game, you can press 'A/S/D/W' to move, press 'F' to attack, press 'M' to save, press 'E' to end the round early, press 'Q' to menu.

During operating, you can press 'M' at any time before close the game. Then you can press 'Load Game' on the menu and continue playing next time.

After operating, the game have 2 ending 'VICTORY!' and 'DEFEATED'.

**Advanced Concepts**:
This project use at least 2 advanced topic:
Firstly, the whole map is follow the topic in Lecture12: 'Multi-dimensional Lists and Numpy Arrays';
Then, in action.py when I savegame or records, I use 'File Input/Output' in Lecture 9;
Besides, I also use try/except in load_game() function which is mentioned in Lecture 10;
Finally, during use while, I add return/break as 'More Flow Control' in Lecture 8.

**AI USE DECLARATION**:
Artificial intelligence tool, Claude, is used in the following areas of this project:
 
1. Numerical balancing: AI was consulted to help tune game values such as monster, HP, attack power, movement range, and AP costs to achieve a balanced and playable experience.
 
2. Debugging: AI assisted in identifying and fixing logic errors during development, including issues with attack path checking and save/load functionality.
 
3. UI layout and design: AI helped design and generate the tkinter GUI layout, including window structure, colour schemes, and the arrangement of labels and buttons in the game screen.
 
4. Writing Assistant: AI also used when I meet troubles in coding.