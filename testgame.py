import json
from enum import Enum

import arcade
import math

from pyglet.graphics import Batch

import additionalfunctions

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
SCREEN_TITLE = "TD"
DEFAULT_TILE_COLOR = arcade.color.WHITE

ENEMY_BASE_SPEED = 50

ENEMY_RADIUS = 25

COLORS = [arcade.color.GOLD, arcade.color.BLUE, arcade.color.BLUEBERRY]

BASIC_RADIUS = 250


class Enemy:
    def __init__(self, speed: float, path, health: float):
        self.path = path
        self.speed = speed
        self.coords = path[0]
        self.health = health
        self.maxhealth = health
        print(self.path)
        self.directions = []
        for x in range(0, len(self.path) - 1):
            point = self.path[x]
            nextpoint = self.path[x + 1]
            direction = [nextpoint[0] - point[0], nextpoint[1] - point[1]]
            for d in range(len(direction)):
                dr = direction[d]
                if dr > 0:
                    direction[d] = 1
                elif dr == 0:
                    direction[d] = 0
                else:
                    direction[d] = -1

            self.directions.append(direction)
        self.path = self.path[1:]


class Floor:
    def __init__(self, color):
        self.color = color

    def update(self, delta_time):
        pass

    def __repr__(self):
        return f'Floor(color={self.color})'

    def to_dict(self):
        return {"color": self.color}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(color=arcade.color.Color.from_iterable(data["color"]))


class StartTile(Floor):
    def __repr__(self):
        return f'StartTile(color={self.color})'


class EndTile(Floor):
    def __repr__(self):
        return f'EndTile(color={self.color})'


class Tower:
    def __init__(self, color, range, damage):
        self.color = color
        self.range = range
        self.damage = damage

    def update(self, delta_time):
        pass

    def __repr__(self):
        return f'Tower(color={self.color})'

    def to_dict(self):
        return {"color": self.color, "range": self.range, "damage": self.damage}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(color=arcade.color.Color.from_iterable(data["color"]), range=data['range'], damage=data['damage'])


class TileObject(Enum):
    FLOOR = 0
    TOWER = 1
    START = 2
    END = 3
    TYPES = [Floor, Tower, StartTile, EndTile]


class Tile:
    def __init__(self, x, y, size: tuple[int, int], tileobject: Floor | Tower = None):
        self.x = x
        self.y = y
        self.size = size
        self.left, self.bottom = x * size[0], y * size[1]
        self.right, self.top = (x + 1) * size[0], (y + 1) * size[1]
        self.center = (self.right - size[0] // 2, self.top - size[1] // 2)
        self.tileobject = tileobject

    def get_tile_bounds(self):
        return self.left, self.bottom, self.right, self.top

    def add_object(self, tileobject: Floor | Tower):
        self.tileobject = tileobject
        tileobject.tile = self

    def update(self, delta_time):
        pass

    def draw(self):
        left, bottom, _, _ = self.get_tile_bounds()
        tilesize = self.size
        tileobject = self.tileobject
        arcade.draw_lbwh_rectangle_filled(left, bottom, *tilesize, tileobject.color)
        if tileobject.__class__.__name__ == 'Tower':
            arcade.draw_ellipse_filled(self.center[0], self.center[1], self.tileobject.range, self.tileobject.range,
                                       (119, 118, 150, 100))

    def __repr__(self):
        return f'Tile({self.x},{self.y},obj:{self.tileobject})'

    def to_dict(self):
        if self.tileobject:
            return {'x': self.x, "y": self.y, 'object': self.tileobject.to_dict(),
                    'objecttype': str(self.tileobject.__class__.__name__)}
        return {'x': self.x, "y": self.y, 'object': None}

    @classmethod
    def from_dict(cls, data: dict, size: tuple[int, int]):
        if data['object']:
            match data['objecttype']:
                case 'Floor':
                    tileobject = Floor.from_dict(data['object'])
                case 'Tower':
                    tileobject = Tower.from_dict(data['object'])
                case 'StartTile':
                    tileobject = StartTile.from_dict(data['object'])
                case 'EndTile':
                    tileobject = EndTile.from_dict(data['object'])
                case _:
                    print(data)
            return cls(x=data["x"], y=data['y'], size=size, tileobject=tileobject)
        return cls(x=data["x"], y=data['y'], size=size, tileobject=None)


class Map:
    def __init__(self, x: int, y: int, tiles: list = None):
        self.size = (x, y)
        self.x = x
        self.y = y
        self.tile_size = (SCREEN_WIDTH // x, SCREEN_HEIGHT // y)
        self.tile_width, self.tile_height = self.tile_size
        self.enemies = []
        self.default_path = []
        if tiles:
            self.tiles = tiles
            self.default_path = additionalfunctions.find_path_corners(self)
        else:
            self.tiles = []
            for x1 in range(x):
                self.tiles.append([])
                for y1 in range(y):
                    self.tiles[x1].append([])
                    self.tiles[x1][y1] = Tile(x1, y1, self.tile_size)

    def get_tile(self, x, y) -> Tile | None:
        try:
            return self.tiles[math.floor(x / self.tile_width)][math.floor(y / self.tile_height)]
        except IndexError:
            return None

    def __repr__(self):
        try:
            return f'Map(size={self.size},map={self.tiles})'
        except AttributeError:
            return f'Map(size={self.size}'

    def draw(self):
        # kletki
        for x1 in range(self.x):
            for y1 in range(self.y):
                tile = self.tiles[x1][y1]
                if tile.tileobject:
                    tile.draw()
        # vragi
        for enemy in self.enemies:
            x, y = enemy.coords
            arcade.draw_circle_outline(x, y, ENEMY_RADIUS, arcade.color.RED_DEVIL)
            arcade.draw_text(f'{enemy.health}/{enemy.maxhealth}',x-ENEMY_RADIUS,y+ENEMY_RADIUS)

    def update(self, delta_time):
        for enemy in self.enemies:
            changedir = False
            x, y = enemy.coords
            next_point = enemy.path[0]
            next_dir = enemy.directions[0]
            match next_dir:
                case [1, 0]:
                    if x >= next_point[0]:
                        changedir = True
                case [-1, 0]:
                    if x <= next_point[0]:
                        changedir = True
                case [0, 1]:
                    if y >= next_point[1]:
                        changedir = True
                case [0, -1]:
                    if y <= next_point[1]:
                        changedir = True

            if changedir:
                if len(enemy.path) == 1:
                    self.enemies.remove(enemy)
                enemy.path = enemy.path[1:]
                enemy.directions = enemy.directions[1:]
                return


            x += delta_time * enemy.speed * next_dir[0]
            y += delta_time * enemy.speed * next_dir[1]
            enemy.coords = (x, y)


"""MAIN"""


class TDGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.WHITE)

    def setup(self):
        self.score = 0
        self.game_time = 0
        self.shapes = []
        self.keys_pressed = set()
        self.batch = Batch()
        self.map = Map(16, 16)
        self.chunk = Tile(0, 0, (0, 0))
        self.xy = [0, 0]
        self.current_object_type = 0  # path
        self.current_chunk = arcade.Text(
            f"Чанк: {self.chunk}",
            SCREEN_WIDTH - 800,
            SCREEN_HEIGHT - 60,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )
        self.coords = arcade.Text(
            f"Координаты: {self.xy}",
            SCREEN_WIDTH - 800,
            SCREEN_HEIGHT - 90,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )
        self.current_time = arcade.Text(
            f"Время: {self.game_time}",
            SCREEN_WIDTH - 800,
            SCREEN_HEIGHT - 30,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )
        self.curr_item = arcade.Text(
            f"Время: {self.game_time}",
            SCREEN_WIDTH - 800,
            SCREEN_HEIGHT - 120,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )

        self.game_timer = arcade.schedule(self.update_game_time, 0.1)

    """прочие методы"""

    def save(self):
        map = self.map
        tosave = dict()
        tosave['tiles_size'] = map.tile_size
        tosave['size'] = (map.x, map.y)
        maptosave = tosave['map'] = list()
        for x in range(map.x):
            for y in range(map.y):
                maptosave.append(map.tiles[x][y].to_dict())
        with open('map.json', 'w', encoding='utf-8') as file:
            json.dump(tosave, file, ensure_ascii=False, indent=4)

    def load(self):
        with open("map.json", "r", encoding="utf-8") as file:
            data = json.load(file)
        tiles_size = data['tiles_size']
        size = data['size']
        x = size[0]
        y = size[1]
        tiles = []
        for tile in data['map']:
            x1 = tile['x']
            y1 = tile['y']
            if y1 == 0:
                tiles.append([])
            tiles[x1].append([])
            tiles[x1][y1] = Tile.from_dict(tile, tiles_size)
        gamemap = Map(x, y, tiles)
        self.map = gamemap

    """osnovnie"""

    def on_mouse_motion(self, x, y, dx, dy):
        self.xy = [x, y]
        tile = self.map.get_tile(x, y)
        if tile:
            self.chunk = tile

    def update_game_time(self, delta_time):
        """ Обновляет игровое время """
        self.game_time = round(self.game_time + 0.1, 1)
        # self.current_score.text = f"Счёт: {self.score}"
        self.current_time.text = f"Время: {self.game_time}"
        self.curr_item.text = f"Предмет: {TileObject.TYPES.value[self.current_object_type].__name__}"
        self.current_chunk.text = f"Чанк: {self.chunk}"
        self.coords.text = f"Координаты: {self.xy}"

    def on_mouse_press(self, x, y, key, modifiers):
        if key == arcade.MOUSE_BUTTON_LEFT:
            if not self.chunk.tileobject:
                match self.current_object_type:
                    case TileObject.FLOOR.value:
                        self.chunk.add_object(Floor(arcade.color.BLUEBERRY))
                    case TileObject.START.value:
                        self.chunk.add_object(StartTile(arcade.color.GREEN))
                    case TileObject.END.value:
                        self.chunk.add_object(EndTile(arcade.color.RED))
                    case TileObject.TOWER.value:
                        self.chunk.add_object(Tower(arcade.color.GOLD, BASIC_RADIUS, 5))
        if key == arcade.MOUSE_BUTTON_RIGHT:
            if self.chunk.tileobject:
                self.chunk.tileobject = None
        if key == 16:
            print(self.chunk.center)
        if key == 8:
            pass
            # additionalfunctions.simplify_map(self.map)

    def on_key_press(self, symbol: int, modifiers: int):
        if symbol == arcade.key.S:
            self.save()
        if symbol == arcade.key.L:
            self.load()
        if symbol == arcade.key.R:
            self.map = Map(16, 16)
        if symbol == arcade.key.F:
            try:
                self.map.default_path = additionalfunctions.find_path_corners(self.map)
                self.map.enemies.append(Enemy(ENEMY_BASE_SPEED, self.map.default_path,5))
            except UnboundLocalError:
                print('ОШИБКА: Карта пуста, добавьте клеток')
        if symbol == arcade.key.G:
            self.current_object_type += 1
            if self.current_object_type >= len(TileObject.TYPES.value):
                self.current_object_type = 0
            print(TileObject.TYPES.value[self.current_object_type])

    def on_update(self, delta_time):
        self.map.update(delta_time)

    def on_draw(self):
        # first
        self.clear()
        self.map.draw()
        if self.chunk:
            left, bottom, _, _ = self.chunk.get_tile_bounds()
            arcade.draw_lbwh_rectangle_outline(left, bottom, *self.map.tile_size, arcade.color.BLACK)
        # last
        self.batch.draw()

    def on_close(self):
        arcade.unschedule(self.game_timer)

        super().on_close()


def main():
    game = TDGame()
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()
