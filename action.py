import os
from creature import Goblin, Ogre, Dragon

SAVE_FILE = "savegame.txt"
RECORDS_FILE = "records.txt"

# the path when attack (using err to check the direction)
def ray_path(x0, y0, x1, y1):
    cells = []
    dx = abs(x1-x0)
    dy = abs(y1-y0)
    sx = 1 if x1 > x0 else -1
    sy = 1 if y1 > y0 else -1
    err = dx-dy
    cx, cy = x0, y0
 
    while True:
        if cx != x0 or cy != y0:
            cells.append((cx, cy))
        if cx == x1 and cy == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            cx += sx
        if e2 < dx:
            err += dx
            cy += sy
    return cells

# find target and attack!!!
def player_attack_action(player, monsters, game_map):
    if not player.can_attack():
        return "Not enough AP to attack!"

    living = [m for m in monsters if m.alive()]
    if not living:
        return "No enemies left!"

    damage = player.weapon.attack_power

    # bomb
    if player.weapon.attack_range == 'area':
        player.ap -= player.weapon.ap_cost
        hit = []
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                nx, ny = player.x + dx, player.y + dy
                if 0 <= ny < len(game_map) and 0 <= nx < len(game_map[0]):
                    for m in monsters:
                        if m.alive() and m.x == nx and m.y == ny:
                            m.be_damaged(damage)
                            hit.append(m.symbol)
                            if not m.alive():
                                player.kills += 1
                    if game_map[ny][nx] == '#':
                        game_map[ny][nx] = '.'
                        hit.append('#')
        if not hit:
            return "Bomb explodes! Nothing in range."
        return f"Bomb explodes! Hit: {', '.join(hit)}"

    # sword
    living.sort(key=lambda m: abs(m.x - player.x) + abs(m.y - player.y))
    target = living[0]

    if abs(target.x - player.x) + abs(target.y - player.y) > player.weapon.attack_range:
        return f"No enemies in range! (Sword range: {player.weapon.attack_range})"

    path = ray_path(player.x, player.y, target.x, target.y)
    for (px, py) in path[:-1]:
        if game_map[py][px] == '#':
            game_map[py][px] = '.'
            player.ap -= player.weapon.ap_cost
            return f"You hit a wall at ({px},{py})! It crumbles."

    dmg = player.attack(target, damage)
    log = f"You hit {target.symbol} for {dmg} damage!"
    if not target.alive():
        log += f"\n{target.symbol} is defeated!"
        player.kills += 1
    return log


## Advance part: Lecture 9 File Input/Output
# save_game
def save_game(game_map, player, monsters, turn):
    safe_name = player.name.replace(',', ' ').replace('\n', ' ').strip() or "Hero"
    with open(SAVE_FILE, 'w') as f:
        # turn
        f.write(f"turn,{turn}\n")
        # player
        f.write(f"player,{player.x},{player.y},{player.hp},{player.ap},{player.kills},{player.weapon.name},{safe_name}\n")
        # monsters
        for m in monsters:
             f.write(f"monster,{type(m).__name__},{m.x},{m.y},{m.hp},{m.max_hp}\n")
        # map
        f.write("map\n")
        for row in game_map:
            f.write(','.join(row) + '\n')
    return "Game saved!"

# save for the next time
def load_game():
    if not os.path.exists(SAVE_FILE):
        return None

    # Advance topic Week 10 'try/except'
    try:
        with open(SAVE_FILE, 'r') as f:
            lines = f.readlines()

        game_map = []
        monsters = []
        turn = 1
        player_data = None
        reading_map = False

        type_map = {'Goblin': Goblin, 'Ogre': Ogre, 'Dragon': Dragon}

        # read and reload
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('turn'):
                turn = int(line.split(',')[1])

            elif line.startswith('player'):
                player_data = line.split(',', 7)

            elif line.startswith('monster'):
                parts = line.split(',')
                cls = type_map[parts[1]]
                m = cls(int(parts[2]), int(parts[3]))
                m.hp = int(parts[4])
                if len(parts) > 5:
                    m.max_hp = int(parts[5])
                monsters.append(m)

            elif line == 'map':
                reading_map = True

            elif reading_map:
                game_map.append(line.split(','))

        if player_data is None or not game_map:
            return None

        return game_map, player_data, monsters, turn

    except (ValueError, IndexError, KeyError, IOError):
        return None
    

# record
def save_record(player, turn):
    with open(RECORDS_FILE, 'a') as f:
        f.write(f"{player.name},{player.kills},{turn},{player.hp}\n")

def display_records():
    if not os.path.exists(RECORDS_FILE):
        return "No records yet!"
 
    with open(RECORDS_FILE, 'r') as f:
        lines = f.readlines()
 
    if not lines:
        return "No records yet!"
 
    records = []
    for line in lines:
        parts = line.strip().split(',')
        records.append({
            'name': parts[0],
            'kills': int(parts[1]),
            'turns': int(parts[2]),
            'hp': int(parts[3])
        })
 
    records.sort(key=lambda r: r['kills'], reverse=True)
 
    result = ["Records:"]
    for i, r in enumerate(records[:5], 1):
        result.append(f"#{i}  {r['name']}  Kills:{r['kills']}  Turns:{r['turns']}  HP left:{r['hp']}")
    return "\n".join(result)