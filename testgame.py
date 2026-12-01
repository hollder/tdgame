from typing import Any

import arcade
import random
import math

from pyglet.graphics import Batch

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
SCREEN_TITLE = "TD"
DEFAULT_TILE_COLOR = arcade.color.WHITE


class Tile:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.left, self.bottom = x * size[0], y * size[1]
        self.right, self.top = (x + 1) * size[0], (y + 1) * size[1]
        self.center = (self.right - size[0] // 2, self.top - size[1] // 2)
        self.object = None

    def get_tile_bounds(self):
        return self.left, self.bottom, self.right, self.top

    def add_object(self, obj):
        self.object = obj
        obj.tile = self

    def update(self, delta_time):
        pass

    def draw(self):
        pass

    def __repr__(self):
        return f'Tile({self.x},{self.y},obj:{self.object})'


class Tower:
    def __init__(self, tile: Tile, color):
        self.tile = tile
        self.color = color

    def update(self, delta_time):
        pass

    def draw(self):
        left, bottom, _, _ = self.tile.get_tile_bounds()
        tilesize = self.tile.size
        arcade.draw_lbwh_rectangle_filled(left, bottom, *tilesize, self.color)

    def __repr__(self):
        return f'Tower(color={self.color})'

class Map:
    def __init__(self, x: int, y: int):
        self.size = (x, y)
        self.x = x
        self.y = y
        self.tile_size = (SCREEN_WIDTH // x, SCREEN_HEIGHT // y)
        self.tile_width, self.tile_height = self.tile_size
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

    def draw(self):
        for x in range(self.x):
            for y in range(self.y):
                tile = self.tiles[x][y]
                if tile.object:
                    tile.object.draw()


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
                self.chunk.add_object(Tower(self.chunk,arcade.color.GOLD))
        if key == arcade.MOUSE_BUTTON_RIGHT:
            if self.chunk.object:
                self.chunk.object = None


    def on_update(self, delta_time):
        pass

    def on_draw(self):
        self.clear()
        self.map.draw()
        # for x in self.shapes:
        #     x.draw()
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
