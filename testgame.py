import arcade
import random
import math

from pyglet.graphics import Batch

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Ловим шарики"
X_CHUNKS = 16
Y_CHUNKS = 16
x_size = int(SCREEN_WIDTH / X_CHUNKS)
y_size = int(SCREEN_HEIGHT / Y_CHUNKS)


class Floor:
    def __init__(self):
        pass

    def update(self, delta_time):
        pass

    def draw(self):
        pass

class Tower:
    def __init__(self,tile,color):
        self.x, self.y = tile
        self.color = color

    def update(self, delta_time):
        pass

    def draw(self):
        arcade.draw_lbwh_rectangle_filled(self.x,self.y,x_size,y_size,self.color)

"""MAIN"""
class CatchTheBalls(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.WHITE)
        self.score = 0
        self.game_time = 0
        self.shapes = []
        self.keys_pressed = set()
        self.batch = Batch()

    def setup(self):
        # Текстовые объекты создаём один раз, дальше меняем только атрибуты
        # self.current_score = arcade.Text(
        #     f"Счёт: {self.score}",
        #     10,
        #     SCREEN_HEIGHT - 30,
        #     arcade.color.BLACK,
        #     20,
        #     batch=self.batch
        # )
        self.chunk = []
        self.current_chunk = arcade.Text(
            f"Чанк: {self.chunk}",
            SCREEN_WIDTH - 180,
            SCREEN_HEIGHT - 60,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )
        self.current_time = arcade.Text(
            f"Время: {self.game_time}",
            SCREEN_WIDTH - 150,
            SCREEN_HEIGHT - 30,
            arcade.color.BLACK,
            20,
            batch=self.batch
        )

        self.game_timer = arcade.schedule(self.update_game_time, 0.1)

    def on_mouse_motion(self, x, y, dx, dy):
        chunk = [math.floor(x / x_size), math.floor(y / y_size)]
        self.chunk = [x * x_size for x in chunk]

    def update_game_time(self, delta_time):
        """ Обновляет игровое время """
        self.game_time = round(self.game_time + 0.1,1)
        # self.current_score.text = f"Счёт: {self.score}"
        self.current_time.text = f"Время: {self.game_time}"
        self.current_chunk.text = f"Чанк: {self.chunk}"

    def on_mouse_press(self, x, y, key, modifiers):
        if key == arcade.MOUSE_BUTTON_LEFT:
            print(self.chunk,arcade.color.GOLD)
            self.shapes.append(Tower(self.chunk,arcade.color.GOLD))
            self.keys_pressed.add(key)

    # def on_mouse_press(self, x, y, key, modifiers):
    #     if key in self.keys_pressed:
    #         self.keys_pressed.remove(key)

    def on_update(self, delta_time):
        pass

    def on_draw(self):
        self.clear()
        for x in self.shapes:
            x.draw()
        if len(self.chunk) == 2:
            arcade.draw_lbwh_rectangle_outline(self.chunk[0], self.chunk[1], x_size, y_size, arcade.color.BLACK)
        self.batch.draw()

    def on_close(self):
        arcade.unschedule(self.game_timer)
        super().on_close()


def main():
    game = CatchTheBalls()
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()
