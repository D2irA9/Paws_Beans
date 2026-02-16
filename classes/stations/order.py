import pygame as py
import random
import globals

from colors import *
from .base import Station
from .customer import Customer
from .order_validator import OrderValidator
from .drink_renderer import DrinkRenderer
from ..db import db
from ..tiled import Map
from ..character import Character
from ..obj import t_order


class OrderStation(Station):
    """Станция заказов — приём готовых напитков и взаимодействие с клиентами."""

    # Данные NPC (можно вынести в отдельный файл, если разрастутся)
    NPC_DATA = [
        {
            'sprite': 'assets/sprites/characters/Alex_16x16.png',
            'db_name': 'Alex',
            'display_name': 'Alex'
        },
        {
            'sprite': 'assets/sprites/characters/Amelia_16x16.png',
            'db_name': 'Amelia',
            'display_name': 'Amelia'
        },
        {
            'sprite': 'assets/sprites/characters/Bob_16x16.png',
            'db_name': 'Bob',
            'display_name': 'Bob'
        }
    ]

    def __init__(self):
        super().__init__("Заказы", BLACK, GREEN)

        # Карта и игрок
        self.map = Map('assets/tiled/tmx/coffee_house.tmx', 48, 1)
        self.map_loaded = False
        self.player = Character(
            3, (530, 60),
            'assets/sprites/characters/Adam_16x16.png',
            [(530, 60)]
        )

        # Клиент
        self.customer = None
        self._spawn_customer()

        # Данные о заказе и готовом напитке
        self.completed_drink = None
        self.draw_drink = True
        self.current_order = t_order.current_order

        # Отрисовщик напитка
        self.drink_renderer = DrinkRenderer()
        self.drink_rect = py.Rect(0, 0, 0, 0)

    def _spawn_customer(self):
        """Создаёт нового случайного клиента."""
        data = random.choice(self.NPC_DATA)
        self.customer = Customer(data)
        print(f"Новый клиент: {data['display_name']}")

    def add_completed_drink(self, drink_data):
        """Принимает готовый напиток от BuildStation."""
        self.completed_drink = drink_data.copy()
        print(f"Получен напиток: размер {drink_data.get('size')}, "
              f"заполнение {drink_data.get('filled_percentage'):.1f}%")

    def update(self):
        self.player.update()
        if self.customer:
            if self.customer.update():
                self._spawn_customer()

    def draw(self, screen):
        """Отрисовывает станцию."""
        if not self.map_loaded:
            self.map.load_map()
            self.map_loaded = True

        self.map.draw(screen)
        self.player.draw(screen)

        if self.customer:
            self.customer.draw(screen)

        if self.draw_drink and self.completed_drink:
            self.drink_rect = self.drink_renderer.render(screen, self.completed_drink)

    def events(self, events):
        """Обрабатывает события."""
        for event in events:
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def _handle_click(self, pos):
        """Обрабатывает клик мыши."""
        # Клик по клиенту
        if self.customer and self.customer.is_clicked(pos):
            t_order.order_visible = True

        # Клик по готовому напитку
        elif self.completed_drink and self.drink_rect.collidepoint(pos):
            self._process_drink_submission()

    def _process_drink_submission(self):
        """Обрабатывает передачу напитка клиенту."""
        print("\n" + "=" * 50)
        print(f"ПРОВЕРКА ЗАКАЗА ОТ {self.customer.display_name}")
        print("=" * 50)

        # Сравниваем напиток с заказом
        success, score, percentage, matches, total = OrderValidator.compare(
            self.current_order, self.completed_drink
        )

        # Сохраняем результат в БД
        self._save_result(score, percentage, matches, total)

        if success:
            self._handle_success()
        else:
            self._handle_failure()

    def _save_result(self, score, percentage, matches, total):
        """Сохраняет результат заказа в базу данных."""
        if not db:
            print("База данных не подключена")
            return False

        if not self.customer:
            print("Нет активного клиента")
            return False

        try:
            if not globals.current_user_id:
                print("Пользователь не авторизован")
                return False

            # Формируем данные для сохранения
            order_data = {
                "percentage_matches": percentage,
                "original_order": self.current_order.copy(),
                "completed_drink": {
                    "cup": self.completed_drink.get("size"),
                    "milk": self.completed_drink.get("milk_type"),
                    "espresso": self.completed_drink.get("espresso_type"),
                    "syrup": self.completed_drink.get("syrup")
                }
            }

            stat_id = db.add_statistics(
                user_id=globals.current_user_id,
                nps_name=self.customer.db_name,
                order_data=order_data,
                result=score
            )

            if stat_id:
                print("Результат сохранён в БД")
                return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            import traceback
            traceback.print_exc()
        return False

    def _handle_success(self):
        """Действия при успешном выполнении заказа."""
        print("ЗАКАЗ ВЫПОЛНЕН УСПЕШНО!")

        # Клиент идёт пить напиток
        self.customer.go_for_drink()

        # Скрываем заказ и напиток
        t_order.order_visible = False
        self.draw_drink = True
        self.completed_drink = None

        # Генерируем новый заказ
        t_order.generate_new_order()

    def _handle_failure(self):
        """Действия при провале заказа."""
        print("ЗАКАЗ НЕ ВЫПОЛНЕН! Попробуйте ещё раз.")