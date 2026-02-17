# # # Глобальные переменные
import pygame as py
from classes.node import Label

# # # Переменные
font = Label('assets/font/PixelizerBold.ttf')

py.init()
screen = py.display.set_mode((1200, 720))

# # # Игрок
current_user_id = None
current_username = None