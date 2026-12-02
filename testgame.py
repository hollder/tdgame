import json
import arcade
import math

from pyglet.graphics import Batch

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
SCREEN_TITLE = "TD"
DEFAULT_TILE_COLOR = arcade.color.WHITE


class Tower:
    def __init__(self, color):
        self.color = color

    def update(self, delta_time):
        pass

    def __repr__(self):
        return f'Tower(color={self.color})'

    def to_dict(self):
        return {"color": self.color}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(color=arcade.color.Color.from_iterable(data["color"]))


class Tile:
    def __init__(self, x, y, size: tuple[int, int], object: Tower = None):
        self.x = x
        self.y = y
        self.size = size
        self.left, self.bottom = x * size[0], y * size[1]
        self.right, self.top = (x + 1) * size[0], (y + 1) * size[1]
        self.center = (self.right - size[0] // 2, self.top - size[1] // 2)
        self.object = object

    def get_tile_bounds(self):
        return self.left, self.bottom, self.right, self.top

    def add_object(self, obj):
        self.object = obj
        obj.tile = self

    def update(self, delta_time):
        pass

    def draw(self):
        left, bottom, _, _ = self.get_tile_bounds()
        tilesize = self.size
        tower = self.object
        arcade.draw_lbwh_rectangle_filled(left, bottom, *tilesize, tower.color)

    def __repr__(self):
        return f'Tile({self.x},{self.y},obj:{self.object})'

    def to_dict(self):
        if self.object:
            return {'x': self.x, "y": self.y, 'object': self.object.to_dict()}
        return {'x': self.x, "y": self.y, 'object': None}

    @classmethod
    def from_dict(cls, data: dict, size: tuple[int, int]):
        if data['object']:
            tower = Tower.from_dict(data['object'])
            return cls(x=data["x"], y=data['y'], size=size, object=tower)
        return cls(x=data["x"], y=data['y'], size=size, object=None)


class Map:
    def __init__(self, x: int, y: int, tiles: list = None):
        self.size = (x, y)
        self.x = x
        self.y = y
        self.tile_size = (SCREEN_WIDTH // x, SCREEN_HEIGHT // y)
        self.tile_width, self.tile_height = self.tile_size
        if tiles:
            self.tiles = tiles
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
        return f'Map(size={self.size},map={self.tiles})'

    def draw(self):
        for x1 in range(self.x):
            for y1 in range(self.y):
                tile = self.tiles[x1][y1]
                if tile.object:
                    tile.draw()


"""MAIN"""


class TDGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.WHITE)
        self.score = 0
        self.game_time = 0
        self.shapes = []
        self.keys_pressed = set()
        self.batch = Batch()
        self.map = Map(16, 16)

    def setup(self):
        # self.current_score = arcade.Text(
        #     f"Счёт: {self.score}",
        #     10,
        #     SCREEN_HEIGHT - 30,
        #     arcade.color.BLACK,
        #     20,
        #     batch=self.batch
        # )
        self.chunk = Tile(0, 0, (0, 0))
        self.xy = [0, 0]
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
        self.current_chunk.text = f"Чанк: {self.chunk}"
        self.coords.text = f"Координаты: {self.xy}"


    def on_mouse_press(self, x, y, key, modifiers):
        if key == arcade.MOUSE_BUTTON_LEFT:
            print(self.chunk)
            # self.shapes.append(Tower(self.chunk, arcade.color.GOLD))
            # self.keys_pressed.add(key)
            if not self.chunk.object:
                self.chunk.add_object(Tower(arcade.color.GOLD))
        if key == arcade.MOUSE_BUTTON_RIGHT:
            if self.chunk.object:
                self.chunk.object = None


    def on_key_press(self, symbol: int, modifiers: int):
        if symbol == arcade.key.S:
            self.save()
        if symbol == arcade.key.L:
            self.load()
        if symbol == arcade.key.R:
            self.map = Map(16,16)


    def on_update(self, delta_time):
        pass


    def on_draw(self):
        self.clear()
        self.map.draw()
        if self.chunk:
            left, bottom, _, _ = self.chunk.get_tile_bounds()
            arcade.draw_lbwh_rectangle_outline(left, bottom, *self.map.tile_size, arcade.color.BLACK)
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
