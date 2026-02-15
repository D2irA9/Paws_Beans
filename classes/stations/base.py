from abc import ABC, abstractmethod

class Station(ABC):
    """Абстрактная станция: заказы, приготовление, сборка."""
    def __init__(self, name, bg_color, button_color):
        self.name = name
        self.bg_color = bg_color
        self.button_color = button_color
        self.is_active = False
        self.buttons = []

    @abstractmethod
    def draw(self, screen):
        pass

    @abstractmethod
    def events(self, events):
        pass

    def add_button(self, button):
        self.buttons.append(button)

    def activate(self):
        self.is_active = True

    def deactivate(self):
        self.is_active = False