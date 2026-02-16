import pygame as py
from ..character import Character

class Customer:
    SIT_DURATION = 3000  # мс
    SPAWN_POINT = (240, 0)
    SEAT_POINT = (420, 220)  # где сидит после заказа
    RETURN_PATH = [(420, 140), (530, 140), (240, 140), (240, 0)]

    def __init__(self, nps_data):
        self.data = nps_data
        self.character = Character(3, self.SPAWN_POINT, nps_data['sprite'],
                                    [(240, 140), (530, 140), (530, 120)])
        self.state = 'arriving'
        self.sit_start_time = None

    def update(self):
        self.character.update()
        print(f"Customer state: {self.state}, pos: {self.character.pos}, is_moving: {self.character.is_moving}")
        if self.state == 'arriving' and not self.character.is_moving:
            self._sit_down()
        elif self.state == 'sitting' and self.sit_start_time:
            if py.time.get_ticks() - self.sit_start_time >= self.SIT_DURATION:
                self._start_leaving()
        elif self.state == 'leaving' and not self.character.is_moving:
            if self.character.pos == self.SPAWN_POINT:
                return True
        return False

    def _sit_down(self):
        self.character.sit_down('sit_left')
        self.state = 'sitting'
        self.sit_start_time = py.time.get_ticks()

    def _start_leaving(self):
        self.character.set_path(self.RETURN_PATH)
        self.state = 'leaving'
        self.sit_start_time = None

    def go_for_drink(self):
        """Идёт пить напиток после успешного заказа."""
        self.character.set_path([(530, 120), (530, 140), (420, 140), (420, 220)])
        self.state = 'drinking'

    def draw(self, screen):
        self.character.draw(screen)

    def is_clicked(self, pos):
        return self.character.is_clicked(pos)

    @property
    def db_name(self):
        return self.data['db_name']

    @property
    def display_name(self):
        return self.data['display_name']