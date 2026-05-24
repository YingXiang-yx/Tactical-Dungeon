import random

MAP_SIZE = 10

## Advance part: Lecture 12 Multi-dimensional Lists
# creat map with the expand boundaries
def create_map():
    origin_map = []
    for y in range(1, MAP_SIZE+3):
        row = []
        for x in range(1, MAP_SIZE+3):
            if y == 1 or y == MAP_SIZE+2:
                row.append('-')
            elif x == 1 or x == MAP_SIZE+2:
                row.append('|')
            else:
                row.append('.')
        origin_map.append(row)
    return origin_map

# add random walls
def add_wall(origin_map):
    for y in range(1, MAP_SIZE + 1):
        for x in range(1, MAP_SIZE + 1):
            if random.random() < 0.25:   # can be changed. After testing, i think 0.25 is more appropriate
                origin_map[y][x] = '#'
    return origin_map

# gengerate base map
def base_map():
    game_map = create_map()
    game_map = add_wall(game_map)
    return game_map

# remove check
def walkable(game_map, x, y):
    if y < 0 or y >= len(game_map):
        return False
    if x < 0 or x >= len(game_map[0]):
        return False
    return game_map[y][x] not in ('-', '|', '#')

# place monster
def place_creature(game_map, occupied):
    while True:
        x = random.randint(1,MAP_SIZE)
        y = random.randint(1,MAP_SIZE)
        if walkable(game_map,x,y) and (x,y) not in occupied:
            return x,y


if __name__ == '__main__':
    m = base_map()
    for row in m:
        print(' '.join(row))