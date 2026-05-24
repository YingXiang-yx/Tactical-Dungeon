import tkinter as tk
from tkinter import messagebox, simpledialog, font
import random
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from map import base_map, place_creature, MAP_SIZE
from creature import Player, Goblin, Ogre, Dragon, Sword, Bomb
from action import player_attack_action, save_game, load_game, save_record, display_records

# Color correspondence table
BG = "#f5f0e8"
PANEL = "#ede8df"
BORDER = "#c8bfb0"
FG = "#2c2416"
FG2 = "#7a6e60"
GREEN = "#2e7d32"
RED = "#c0392b"
AMBER = "#b45309"
BLUE = "#1565c0"
PURPLE = "#6a1b9a"
TEAL  = "#00695c"

CELL_SIZE = 34
MAP_OFFSET = 2

SYMBOL_COLOR = {
    "Y": BLUE,
    "G": GREEN,
    "O": RED,
    "D": PURPLE,
    "#": AMBER,
    "-": BORDER,
    "|": BORDER,
    ".": "#ddd8ce",
}

# window 1 input name
class NameDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("New Game")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.grab_set()
        self.result = None

        f = tk.Frame(self, bg=BG, padx=40, pady=30)
        f.pack()

        tk.Label(f, text="Enter your name", bg=BG, fg=FG,
                 font=("Courier New", 13)).pack(pady=(0, 8))
        self._name = tk.Entry(f, bg=PANEL, fg=FG, insertbackground=FG,
                              relief="flat", font=("Courier New", 12), width=20)
        self._name.insert(0, "Hero")
        self._name.pack(pady=(0, 20))

        tk.Label(f, text="Your weapon will be assigned randomly.", bg=BG, fg=FG2,
                 font=("Courier New", 10)).pack(pady=(0, 16))

        tk.Button(f, text="Start Adventure", bg=GREEN, fg="#000",
                  activebackground=TEAL, relief="flat", font=("Courier New", 12, "bold"),
                  padx=20, pady=8, cursor="hand2", command=self._confirm).pack()

    def _confirm(self):
        self.result = self._name.get().strip() or "Hero"
        self.destroy()

# window 2 information
class InfoDialog(tk.Toplevel):
    def __init__(self, parent, title, text):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.grab_set()
        f = tk.Frame(self, bg=BG, padx=30, pady=24)
        f.pack()
        tk.Label(f, text=text, bg=BG, fg=FG, font=("Courier New", 11),
                 justify="left").pack(pady=(0, 16))
        tk.Button(f, text="Close", bg=PANEL, fg=FG, relief="flat",
                  font=("Courier New", 11), padx=20, pady=6,
                  cursor="hand2", command=self.destroy).pack()

# window 3 main screen
class GameScreen(tk.Frame):
    def __init__(self, master, game_map, player, monsters, turn, on_exit):
        super().__init__(master, bg=BG)
        self.pack(fill="both", expand=True)
        self.game_map = game_map
        self.player = player
        self.monsters = monsters
        self.turn = turn
        self.on_exit = on_exit
        self.log_lines = []
        self.player_phase = True

        self.build_ui()
        self.refresh()
        self.focus_set()
        self.bind("<Key>", self.on_key)

    # ui
    def build_ui(self):
        rows = len(self.game_map)
        cols = len(self.game_map[0])
        canvas_w = cols * CELL_SIZE
        canvas_h = rows * CELL_SIZE

        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=16, pady=(12, 0))
        self._turn_lbl = tk.Label(top, bg=BG, fg=FG2, font=("Courier New", 11))
        self._turn_lbl.pack(side="left")
        self._name_lbl = tk.Label(top, bg=BG, fg=FG, font=("Courier New", 11, "bold"))
        self._name_lbl.pack(side="right")

        # map canvas
        self._canvas = tk.Canvas(self, width=canvas_w, height=canvas_h,
                                 bg=BG, highlightthickness=0)
        self._canvas.pack(padx=16, pady=10)

        # status bar
        sb = tk.Frame(self, bg=PANEL, padx=16, pady=8)
        sb.pack(fill="x", padx=16)
        self._hp_lbl = tk.Label(sb, bg=PANEL, fg=RED,    font=("Courier New", 13))
        self._ap_lbl = tk.Label(sb, bg=PANEL, fg=BLUE,   font=("Courier New", 13))
        self._kills_lbl = tk.Label(sb, bg=PANEL, fg=AMBER,  font=("Courier New", 13))
        self._weapon_lbl = tk.Label(sb, bg=PANEL, fg=PURPLE, font=("Courier New", 13))
        for w in (self._hp_lbl, self._ap_lbl, self._kills_lbl, self._weapon_lbl):
            w.pack(side="left", padx=10)

        # enemy list
        self._enemy_lbl = tk.Label(self, bg=BG, fg=FG2,
                                   font=("Courier New", 13), anchor="w")
        self._enemy_lbl.pack(fill="x", padx=26, pady=(4, 0))

        # log
        self._log_lbl = tk.Label(self, bg=BG, fg=TEAL,
                                 font=("Courier New", 13), anchor="w",
                                 justify="left")
        self._log_lbl.pack(fill="x", padx=26, pady=(2, 0))

        # controls hint and action buttons row
        bottom = tk.Frame(self, bg=BG)
        bottom.pack(pady=(4, 8))
        for txt, cmd, color in [
            ("End Turn", self.end_turn, BLUE),
            ("Save", self.save,     AMBER),
            ("Menu", self.quit_to_menu, FG2),
        ]:
            tk.Button(bottom, text=txt, width=10, pady=5,
                      bg=PANEL, fg=color, relief="flat",
                      font=("Courier New", 11), cursor="hand2",
                      command=cmd).pack(side="left", padx=6)

        tk.Label(self, text="W/A/S/D  Move    F  Attack    E  End Turn    M  Save    Q  Menu",
                 bg=BG, fg=FG2, font=("Courier New", 11)).pack(pady=(0, 6))

    # render
    def refresh(self):
        c = self._canvas
        c.delete("all")
        rows = len(self.game_map)
        cols = len(self.game_map[0])

        # build display grid
        display = [row[:] for row in self.game_map]
        for m in self.monsters:
            if m.alive():
                display[m.y][m.x] = m.symbol
        display[self.player.y][self.player.x] = "Y"

        for y in range(rows):
            for x in range(cols):
                sym = display[y][x]
                cx = x * CELL_SIZE
                cy = y * CELL_SIZE
                fill = SYMBOL_COLOR.get(sym, "#ddd8ce")
                bg_fill = "#ddd8ce" if sym == "." else fill if sym in ("-","|","#") else "#ede8df"
                c.create_rectangle(cx, cy, cx+CELL_SIZE, cy+CELL_SIZE,
                                   fill=bg_fill, outline=BG, width=1)
                if sym == "#":
                    c.create_text(cx + CELL_SIZE//2, cy + CELL_SIZE//2,
                                  text="#", fill=AMBER,
                                  font=("Courier New", 14, "bold"))
                elif sym not in (".", "-", "|"):
                    txt_color = SYMBOL_COLOR.get(sym, FG)
                    c.create_text(cx + CELL_SIZE//2, cy + CELL_SIZE//2,
                                  text=sym, fill=txt_color,
                                  font=("Courier New", 16, "bold"))

        # status
        p = self.player
        self._turn_lbl.config(text=f"Turn {self.turn}")
        self._name_lbl.config(text=f"{p.name}")
        self._hp_lbl.config(text=f"HP {p.hp}/{p.max_hp}")
        self._ap_lbl.config(text=f"AP {p.ap}/{p.MAX_AP}")
        self._kills_lbl.config(text=f"Kills {p.kills}")
        self._weapon_lbl.config(text=f"{p.weapon.name} ATK{p.weapon.attack_power}")

        living = [m for m in self.monsters if m.alive()]
        if living:
            self._enemy_lbl.config(
                text="  ".join(f"{m.symbol} {m.hp}/{m.max_hp}" for m in living))
        else:
            self._enemy_lbl.config(text="No enemies remaining.")

        # log (last 3 lines)
        self._log_lbl.config(text="\n".join(self.log_lines[-3:]))

    def _log(self, msg):
        for line in msg.split("\n"):
            self.log_lines.append(f"» {line}")
        self.refresh()

    # do action
    def on_key(self, event):
        if not self.player_phase:
            return
        k = event.keysym.upper()
        if k in ("W", "UP"):    
            self.move(0, -1)
        elif k in ("S", "DOWN"):  
            self.move(0,  1)
        elif k in ("A", "LEFT"):  
            self.move(-1, 0)
        elif k in ("D", "RIGHT"): 
            self.move(1,  0)
        elif k == "F":            
            self.attack()
        elif k == "E":            
            self.end_turn()
        elif k == "M":            
            self.save()
        elif k == "Q":            
            self.quit_to_menu()

    def move(self, dx, dy):
        if not self.player_phase:
            return
        if not self.player.can_move():
            self._log("Not enough AP to move!")
            return
        moved = self.player.move(dx, dy, self.game_map)
        self._log("Moved." if moved else "Blocked!")
        self.check_ap()

    def attack(self):
        if not self.player_phase:
            return
        msg = player_attack_action(self.player, self.monsters, self.game_map)
        self._log(msg)
        if all(not m.alive() for m in self.monsters):
            self.victory()
            return
        self.check_ap()

    def check_ap(self):
        if self.player.ap <= 0:
            self._log("Out of AP — enemy turn!")
            self.after(600, self.monster_turn)

    def end_turn(self):
        if not self.player_phase:
            return
        self.player_phase = False
        self.after(300, self.monster_turn)

    def save(self):
        msg = save_game(self.game_map, self.player, self.monsters, self.turn)
        self._log(msg)

    def quit_to_menu(self):
        if messagebox.askyesno("Quit", "Return to main menu?", parent=self):
            self.on_exit()

    # monster run
    def monster_turn(self):
        self.player_phase = False
        logs = []
        for m in self.monsters:
            if m.alive():
                msg = m.take_turn(self.player, self.game_map, self.monsters)
                if msg:
                    logs.append(msg)
        if logs:
            self._log("\n".join(logs))

        if not self.player.alive():
            self.defeat()
            return

        self.turn += 1
        self.player.reset_ap()
        self.player_phase = True
        self.refresh()

    # when end(2 condition)
    def victory(self):
        save_record(self.player, self.turn)
        EndDialog(self.master, "VICTORY!",
                   f"All enemies defeated!\n\nTurns: {self.turn}   Kills: {self.player.kills}",
                   GREEN, self.on_exit)

    def defeat(self):
        save_record(self.player, self.turn)
        EndDialog(self.master, "DEFEATED",
                   f"You have been slain…\n\nTurns survived: {self.turn}   Kills: {self.player.kills}",
                   RED, self.on_exit)

# end-game popup
class EndDialog(tk.Toplevel):
    def __init__(self, parent, title, text, color, on_close):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", lambda: None)

        f = tk.Frame(self, bg=BG, padx=50, pady=36)
        f.pack()
        tk.Label(f, text=title, bg=BG, fg=color,
                 font=("Courier New", 22, "bold")).pack(pady=(0, 12))
        tk.Label(f, text=text, bg=BG, fg=FG,
                 font=("Courier New", 12), justify="center").pack(pady=(0, 24))
        tk.Label(f, text="Record saved.", bg=BG, fg=FG2,
                 font=("Courier New", 10)).pack(pady=(0, 16))
        tk.Button(f, text="Return to Menu", bg=PANEL, fg=FG,
                  relief="flat", font=("Courier New", 12),
                  padx=20, pady=8, cursor="hand2",
                  command=lambda: (self.destroy(), on_close())).pack()

# main window
class DungeonApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tactical Dungeon")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.show_menu()

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    # main menu
    def show_menu(self):
        self.clear()
        f = tk.Frame(self, bg=BG, padx=60, pady=50)
        f.pack()

        tk.Label(f, text="TACTICAL\nDUNGEON", bg=BG, fg=FG,
                 font=("Courier New", 28, "bold"), justify="center").pack(pady=(0, 6))
        tk.Label(f, text="Turn-Based Strategy", bg=BG, fg=FG2,
                 font=("Courier New", 11)).pack(pady=(0, 36))

        for txt, cmd in [
            ("New Game", self.new_game),
            ("Load Game", self.load_game),
            ("Records", self.show_records),
            ("Quit", self.quit),
        ]:
            btn = tk.Button(f, text=txt, width=22, pady=10,
                            bg=PANEL, fg=FG, activebackground=BORDER,
                            activeforeground=FG, relief="flat",
                            font=("Courier New", 12), cursor="hand2",
                            command=cmd)
            btn.pack(pady=5)

    # when add new game(3 window)
    def new_game(self):
        inst = InstructionsDialog(self)
        self.wait_window(inst)
        # window 1: name
        dlg = NameDialog(self)
        self.wait_window(dlg)
        if not dlg.result:
            return
        name = dlg.result
        weapon = random.choice([Sword(), Bomb()])
        # window 2: show information
        info = InfoDialog(self, "Weapon Assigned",
                    f"You got a {weapon.name}!\n\nATK: {weapon.attack_power}  AP cost: {weapon.ap_cost}\n"
                    + ("Area attack (3×3 range)" if weapon.attack_range == 'area' else f"Single target  Range: {weapon.attack_range}"))
        self.wait_window(info)
        game_map = base_map()
        occupied = []
        px, py = place_creature(game_map, occupied)
        occupied.append((px, py))
        player = Player(px, py, name, weapon)
        monsters = spawn_monsters(game_map, occupied)
        self.start_game(game_map, player, monsters, 1)

    # when load game
    def load_game(self):
        state = load_game()
        if state is None:
            messagebox.showinfo("Load Game", "No save file found or save file is corrupted.", parent=self)
            return
        game_map, player, monsters, turn = reconstruct_from_save(state)
        messagebox.showinfo("Load Game", f"Save loaded! Resuming from Turn {turn}.", parent=self)
        self.start_game(game_map, player, monsters, turn)

    # when query record
    def show_records(self):
        txt = display_records()
        InfoDialog(self, "Records", txt)

    # window 3 when start game
    def start_game(self, game_map, player, monsters, turn):
        self.clear()
        GameScreen(self, game_map, player, monsters, turn,
                   on_exit=self.show_menu)

# help
def reconstruct_from_save(state):
    game_map, player_data, monsters, turn = state
    weapon_name = player_data[6]
    player_name = player_data[7] if len(player_data) > 7 else "Hero"
    weapon = Sword() if weapon_name == "Sword" else Bomb()
    player = Player(int(player_data[1]), int(player_data[2]), player_name, weapon)
    player.hp = int(player_data[3])
    player.ap = int(player_data[4])
    player.kills = int(player_data[5])
    return game_map, player, monsters, turn

class InstructionsDialog(tk.Toplevel):
    SYMBOLS  = ("Y = You", "G = Goblin  (fast, weak)", "O = Ogre    (slow, tanky)",
                "D = Dragon  (ranged attack)", "# = Wall    (can be destroyed)",
                "- | = Border (indestructible)")
    CONTROLS = ("W/A/S/D = Move    (costs 1 AP)", "F       = Attack  (costs 2 AP)",
                "E       = End Turn", "M       = Save Game", "Q       = Quit to Menu")
    TIPS = ("- Attack auto-targets nearest enemy",
            "- Walls block attacks but can be destroyed",
            "- You have 5 AP per turn",
            "- Eliminate all enemies to win!")

    # window: introduction
    def __init__(self, parent):
        super().__init__(parent)
        self.title("How to Play")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.grab_set()
        f = tk.Frame(self, bg=BG, padx=36, pady=24)
        f.pack()
        tk.Label(f, text="HOW TO PLAY", bg=BG, fg=FG,
                 font=("Courier New", 14, "bold")).pack(pady=(0, 12))
        for heading, lines in [("SYMBOLS", self.SYMBOLS),
                                ("CONTROLS", self.CONTROLS),
                                ("TIPS", self.TIPS)]:
            tk.Label(f, text=heading, bg=BG, fg=FG2,
                     font=("Courier New", 10, "bold")).pack(anchor="w", pady=(8, 2))
            tk.Label(f, text="\n".join(lines), bg=BG, fg=FG,
                     font=("Courier New", 10), justify="left").pack(anchor="w")
        tk.Button(f, text="Got it!", bg=GREEN, fg="#000", relief="flat",
                  font=("Courier New", 11, "bold"), padx=20, pady=6,
                  cursor="hand2", command=self.destroy).pack(pady=(20, 0))

def spawn_monsters(game_map, occupied):
    monsters = []
    types = [Goblin, Goblin, Ogre, Dragon]
    random.shuffle(types)
    for cls in types:
        x, y = place_creature(game_map, occupied)
        occupied.append((x, y))
        monsters.append(cls(x, y))
    return monsters


if __name__ == "__main__":
    app = DungeonApp()
    app.mainloop()