from map import walkable

# storage same attribute
class Creature:
    def __init__(self, x, y, hp, attack_power, symbol):
        self.x = x
        self.y = y
        self.hp = hp
        self.max_hp = hp
        self.attack_power = attack_power
        self.symbol = symbol

    # check alive
    def alive(self):
        return self.hp > 0
    
    # be damaged
    def be_damaged(self,attack_power):
        self.hp = max(0, self.hp - attack_power)

# player
class Player(Creature):
    MOVE_COST = 1
    ATTACK_COST = 2
    MAX_AP = 5

    def __init__(self, x, y, name, weapon):
        super().__init__(x, y, hp=15, attack_power=0, symbol="Y")
        self.ap = self.MAX_AP
        self.name = name
        self.weapon = weapon
        self.kills = 0
    
    # at the beginning of each turn
    def reset_ap(self):
        self.ap = self.MAX_AP
    
    # move check and action
    def can_move(self):
        return self.ap >= self.MOVE_COST
    
    def move(self, dx, dy, game_map):
        new_x = self.x + dx
        new_y = self.y + dy
        if walkable(game_map, new_x, new_y):
            self.x = new_x
            self.y = new_y
            self.ap -= self.MOVE_COST
            return True
        return False
    
    # attack check and action
    def can_attack(self):
        return self.ap >= self.weapon.ap_cost
    
    def attack(self, target, damage):
        target.be_damaged(damage)
        self.ap -= self.ATTACK_COST
        return damage

# create weapon
class Weapon:
    def __init__(self, name, attack_power, ap_cost, attack_range):
        self.name = name
        self.attack_power = attack_power
        self.ap_cost = ap_cost
        self.attack_range = attack_range

class Sword(Weapon):
    def __init__(self):
        super().__init__(name='Sword', attack_power=10, ap_cost=2, attack_range=3)

class Bomb(Weapon):
    def __init__(self):
        super().__init__(name='Bomb', attack_power=8, ap_cost=3, attack_range='area')


# monster
class Monster(Creature):
    def __init__(self, x, y, hp, attack_power, symbol, move_range, attack_range):
        super().__init__(x, y, hp, attack_power, symbol)
        self.move_range = move_range
        self.attack_range = attack_range
    
    # calculate distance
    def distance_to(self, player):
        return abs(self.x - player.x) + abs(self.y - player.y)
    
    def wall_in_path(self, player, game_map):
        x0, y0, x1, y1 = self.x, self.y, player.x, player.y
        dx, dy = abs(x1-x0), abs(y1-y0)
        sx, sy = (1 if x1>x0 else -1), (1 if y1>y0 else -1)
        err = dx - dy
        cx, cy = x0, y0
        while not (cx == x1 and cy == y1):
            e2 = 2 * err
            if e2 > -dy: err -= dy; cx += sx
            if e2 < dx: err += dx; cy += sy
            if cx == x1 and cy == y1:
                break
            if game_map[cy][cx] == '#':
                return True
        return False
    
    def step_toward(self,player, game_map, monsters):
        # calculate direction
        dx = 0
        dy = 0
        if player.x > self.x:
            dx = 1
        elif player.x < self.x:
            dx = -1
        
        if player.y > self.y:
            dy = 1
        elif player.y < self.y:
            dy = -1

        # close to (priority to greater distance(x or y))
        def occupied(nx, ny):
            if nx == player.x and ny == player.y:
                return True
            return any(m is not self and m.alive() and m.x == nx and m.y == ny for m in monsters)
        if abs(player.x - self.x) >= abs(player.y - self.y):
            if dx != 0 and walkable(game_map, self.x + dx, self.y) and not occupied(self.x + dx, self.y):
                self.x += dx
                return True
            if dy != 0 and walkable(game_map, self.x, self.y + dy) and not occupied(self.x, self.y + dy):
                self.y += dy
                return True
        else:
            if dy != 0 and walkable(game_map, self.x, self.y + dy) and not occupied(self.x, self.y + dy):
                self.y += dy
                return True
            if dx != 0 and walkable(game_map, self.x + dx, self.y) and not occupied(self.x + dx, self.y):
                self.x += dx
                return True
        return False
    
    # attack or move
    def take_turn(self, player, game_map, monsters):
        moved_steps = 0
        for i in range(self.move_range):
            if self.distance_to(player) > self.attack_range:
                moved = self.step_toward(player, game_map, monsters)
                if not moved:
                    break
                moved_steps += 1

        in_range = self.distance_to(player) <= self.attack_range
        blocked = in_range and self.wall_in_path(player, game_map)

        if in_range and not blocked:
            player.be_damaged(self.attack_power)
            return f"{self.symbol} attacks you for {self.attack_power}!"
        if blocked:
            return f"{self.symbol} has no clear line of sight: a wall blocks it."
        if moved_steps > 0:
            return f"{self.symbol} moves closer..."
        return f"{self.symbol} holds position."
        
# create monster(after testing by myself, this number is more fittable to win)
class Goblin(Monster):
    def __init__(self, x, y):
        super().__init__(x, y, hp=10, attack_power=3, symbol='G', move_range=2, attack_range=1)

class Ogre(Monster):
    def __init__(self, x, y):
        super().__init__(x, y, hp=20, attack_power=5, symbol='O', move_range=1, attack_range=1)

class Dragon(Monster):
    def __init__(self, x, y):
        super().__init__(x, y, hp=25, attack_power=5, symbol='D', move_range=1, attack_range=2)


if __name__ == '__main__':
    pass