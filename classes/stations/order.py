import pygame as py, globals,random
from colors import *
from .base import Station
from ..db import db
from ..tiled import Map
from ..character import Character
from ..obj import t_order
from globals import *

class OrderStation(Station):
    """ Станция заказов """
    def __init__(self):
        super().__init__("Заказы", BLACK, GREEN)
        self.map = Map('assets/tiled/tmx/coffee_house.tmx', 48, 1)
        self.map_loaded = False

        # Персонажи
        self.player = Character(3, (530, 60), 'assets/sprites/characters/Adam_16x16.png', [(530, 60)])

        # Список доступных nps
        self.nps_data = [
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

        # NPS
        self.nps = None
        self.current_nps_info = None
        self.spawn_nps()

        self.completed_drink = None
        self.draw_drink = True
        self.current_order = t_order.current_order
        self.drink_rect = py.Rect(0, 0, 0, 0)

        self.nps_sit_timer = None
        self.nps_return_path = [(420, 140), (530, 140), (240, 140), (240, 0)]
        self.nps_is_leaving = False

    def _check_nps_arrival(self):
        """Проверяет, достиг ли NPC конечной точки и сажает его."""
        if not self.nps or self.nps.is_moving:
            return

        # Если NPC должен сесть после прибытия (например, после пути для питья)
        if self.nps.pos == (420, 220) and self.nps.current_animation != 'sit_left':
            self.nps.sit_down('sit_left')
            # После того как сел, запускаем таймер ухода (как в update_nps_state)
            self.nps_sit_timer = py.time.get_ticks()
            self.nps_is_leaving = False
            print("NPC сел пить напиток")

    def spawn_nps(self):
        """ Случайного nps """
        self.current_nps_info = random.choice(self.nps_data)

        # Создаем персонажа
        self.nps = Character(
            3,
            (240, 0),
            self.current_nps_info['sprite'],
            [(240, 140), (530, 140), (530, 120)]
        )
        self.nps_is_leaving = False
        self.nps_sit_timer = None

    def add_completed_drink(self, drink_data):
        """ Добавление готового напитка """
        self.completed_drink = drink_data.copy()
        print(f"Получен напиток:")
        print(f"    Размер: {drink_data.get('size')}")
        print(f"    Заполнение: {drink_data.get('filled_percentage')}%")

    def compare_with_order(self, drink_data):
        """ Сравнить приготовленный напиток с текущим заказом """
        if not self.current_order:
            print("Нет активного заказа для сравнения")
            return 0, None
        # 1. Сравнение размера стакана
        order_size = self.current_order['cup']
        drink_size = drink_data.get('size', 'M')
        size_match = (order_size == drink_size)

        print(f"Размер: Заказ - {order_size}, Напиток - {drink_size} {'✓' if size_match else '✗'}")

        # 2. Сравнение общего заполнения
        order_capacity = self.current_order['cup_capacity']
        drink_total = drink_data.get('total_portions', 0)
        capacity_match = (order_capacity == drink_total)

        print(f"Общее заполнение: Заказ - {order_capacity}, Напиток - {drink_total} {'✓' if capacity_match else '✗'}")

        # 3. Сравнение эспрессо
        order_espresso = self.current_order['espresso']
        drink_espresso = drink_data.get('espresso_portions', 0)
        espresso_match = (order_espresso['portions'] == drink_espresso)

        print(f"Эспрессо: Заказ - {order_espresso['portions']} порций, Напиток - {drink_espresso} порций {'✓' if espresso_match else '✗'}")

        # 4. Сравнение молока
        order_milk = self.current_order['milk']
        drink_milk = drink_data.get('milk_portions', 0)
        milk_match = (order_milk['portions'] == drink_milk)

        print(f"Молоко: Заказ - {order_milk['portions']} порций, Напиток - {drink_milk} порций {'✓' if milk_match else '✗'}")

        # 5. Проверка типа молока
        if drink_data.get('milk_type'):
            milk_type_match = (order_milk['type'].lower() == drink_data.get('milk_type', '').lower())
            print(f"Тип молока: Заказ - {order_milk['type']}, Напиток - {drink_data.get('milk_type', 'Нет')} {'✓' if milk_type_match else '✗'}")

        # 6. Проверка температуры молока
        if drink_data.get('milk_temp'):
            milk_temp_match = (order_milk['temperature'].lower() == drink_data.get('milk_temp', '').lower())
            print(f"Температура молока: Заказ - {order_milk['temperature']}, Напиток - {drink_data.get('milk_temp', 'Нет')} {'✓' if milk_temp_match else '✗'}")

        # 7. Проверка наличия сиропа
        order_syrup = self.current_order.get('syrup')
        drink_has_syrup = drink_data.get('has_syrup', False)
        syrup_match = (order_syrup is not None and drink_has_syrup)

        if order_syrup:
            print(f"Сироп: Заказ - {order_syrup}, Напиток - {'Есть' if drink_has_syrup else 'Нет'} {'✓' if syrup_match else '✗'}")

        # Подсчет общего совпадения
        matches = [size_match, capacity_match, espresso_match, milk_match]
        if drink_data.get('milk_type'):
            matches.append(milk_type_match)
        if drink_data.get('milk_temp'):
            matches.append(milk_temp_match)
        if order_syrup:
            matches.append(syrup_match)

        total_matches = sum(matches)
        total_checks = len(matches)
        match_percentage = (total_matches / total_checks) * 100 if total_checks > 0 else 0

        print("=" * 50)
        print(f"РЕЗУЛЬТАТ: {total_matches}/{total_checks} ({match_percentage:.0f}%)")

        # Оценка результата
        if match_percentage >= 80:
            print("ОТЛИЧНО! Напиток идеален!")
            result_score = 3
        elif match_percentage >= 60:
            print("ХОРОШО! Напиток соответствует заказу")
            result_score = 2
        elif match_percentage >= 40:
            print("НЕПЛОХО! Но есть расхождения")
            result_score = 1
        else:
            print("НУЖНО ПЕРЕДЕЛАТЬ!")
            result_score = 0
        print("=" * 50)

        # Возвращаем данные для сохранения
        return match_percentage >= 60, result_score, match_percentage, total_matches, total_checks

    def save_order_result(self, drink_data, result_score, match_percentage, total_matches, total_checks):
        if not db:
            print("База данных не подключена")
            return False

        if not self.current_nps_info:
            print("Информация о nps отсутствует")
            return False

        try:
            if not globals.current_user_id:
                print("Пользователь не авторизован")
                return False

            completed_drink = {
                "cup": drink_data.get("size"),
                "milk": {
                    "type": drink_data.get("milk_type"),
                    "portions": drink_data.get("milk_portions"),
                    "temperature": drink_data.get("milk_temp")
                } if drink_data.get("milk_portions", 0) > 0 else None,
                "espresso": {
                    "type": drink_data.get("espresso_type"),
                    "portions": drink_data.get("espresso_portions"),
                } if drink_data.get("espresso_portions", 0) > 0 else None,
                "syrup": drink_data.get("syrup")
            }

            order_data = {
                "percentage_matches": match_percentage,
                "original_order": self.current_order.copy(),
                "completed_drink": completed_drink
            }

            stat_id = db.add_statistics(
                user_id=globals.current_user_id,
                nps_name=self.current_nps_info['db_name'],
                order_data=order_data,
                result=result_score
            )

            return stat_id is not None

        except Exception as e:
            print(f"Ошибка сохранения заказа: {e}")
            import traceback
            traceback.print_exc()
            return False

    def draw_completed_drink(self, screen):
        """ Отрисовка готового напитка в левом нижнем углу """
        if not self.completed_drink:
            return

        # Координаты для отображения напитка
        drink_x = 20
        drink_y = 500
        drink_width = 120
        drink_height = 150

        # Сохраняем координаты для клика
        self.drink_rect = py.Rect(drink_x - 10, drink_y - 35, drink_width + 20, drink_height + 40 + 30)
        # Фон для напитка
        bg_rect = (drink_x - 10, drink_y - 10, drink_width + 20, drink_height + 40)
        py.draw.rect(screen, (50, 50, 80), bg_rect)
        py.draw.rect(screen, (70, 70, 100), bg_rect, 3)

        # Стакан
        glass_color = (240, 240, 240)
        py.draw.rect(screen, glass_color, (drink_x, drink_y, drink_width, drink_height))
        py.draw.rect(screen, (200, 200, 200), (drink_x, drink_y, drink_width, drink_height), 2)

        # Заполнение стакана
        filled_percentage = self.completed_drink.get("filled_percentage", 0)
        if filled_percentage > 0:
            # Определяем цвет заполнения
            base_color = self.completed_drink.get("base_color")
            syrup_color = self.completed_drink.get("syrup_color")
            has_syrup = self.completed_drink.get("has_syrup", False)

            draw_color = base_color
            if has_syrup and syrup_color:
                if draw_color:
                    draw_color = (
                        (draw_color[0] + syrup_color[0]) // 2,
                        (draw_color[1] + syrup_color[1]) // 2,
                        (draw_color[2] + syrup_color[2]) // 2
                    )
                else:
                    draw_color = syrup_color

            if draw_color:
                fill_height = int(drink_height * (filled_percentage / 100))
                fill_y = drink_y + drink_height - fill_height

                py.draw.rect(screen, draw_color, (drink_x + 2, fill_y, drink_width - 4, fill_height))
                py.draw.rect(screen, (220, 220, 220), (drink_x + 2, fill_y, drink_width - 4, fill_height), 1)

        # Ножка стакана
        stem_width = drink_width // 3
        stem_height = 15
        stem_x = drink_x + (drink_width - stem_width) // 2
        stem_y = drink_y + drink_height
        py.draw.rect(screen, (210, 210, 210), (stem_x, stem_y, stem_width, stem_height))

        # Информация о напитке
        info_font = py.font.Font(None, 18)

        # Размер
        size = self.completed_drink.get("size", "M")
        size_text = f"Размер: {size}"
        size_surface = info_font.render(size_text, True, (200, 200, 255))
        screen.blit(size_surface, (drink_x, stem_y + stem_height + 5))

        # Портции
        milk_portions = self.completed_drink.get("milk_portions", 0)
        espresso_portions = self.completed_drink.get("espresso_portions", 0)
        if milk_portions > 0 or espresso_portions > 0:
            portions_text = f"М: {milk_portions} Э: {espresso_portions}"
            portions_surface = info_font.render(portions_text, True, (255, 200, 200))
            screen.blit(portions_surface, (drink_x, stem_y + stem_height + 25))

    def update_nps_state(self):
        """Обновление состояния NPC (движение, таймеры)."""
        if not self.nps:
            return

        # Проверка прибытия в точку для сидения
        self._check_nps_arrival()

        # Логика ухода после 3 секунд сидения
        if (self.nps.current_animation == 'sit_left' and
                not self.nps.is_moving and
                not self.nps_is_leaving):

            if self.nps_sit_timer is None:
                self.nps_sit_timer = py.time.get_ticks()
            else:
                elapsed = py.time.get_ticks() - self.nps_sit_timer
                if elapsed >= 3000:
                    # NPC уходит
                    self.nps.is_moving = True
                    self.nps.set_path(self.nps_return_path)
                    self.nps_is_leaving = True
                    self.nps_sit_timer = None
                    print("NPC уходит...")

        # Проверка, вернулся ли на стартовую позицию для спавна нового
        elif (self.nps_is_leaving and
              not self.nps.is_moving and
              self.nps.pos == (240, 0)):

            print("NPC ушёл. Появляется новый...")
            self.spawn_nps()

    def draw(self, screen):
        """ Отрисовка станции заказов """
        if not self.map_loaded:
            self.map.load_map()
            self.map_loaded = True

        self.map.draw(screen)
        self.player.update()
        self.player.draw(screen)

        # Обновляем nps
        self.nps.update()
        self.nps.draw(screen)

        # Обновляем состояние nps
        self.update_nps_state()

        if self.draw_drink:
            self.draw_completed_drink(screen)

    def events(self, events):
        """ Обработка событий на станции """
        for event in events:
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                # Проверка клика на nps
                if self.nps and self.nps.is_clicked(event.pos):
                    t_order.order_visible = True

                # Проверка клика на готовый напиток
                elif (self.completed_drink is not None and hasattr(self, 'drink_rect') and
                      self.drink_rect is not None and self.drink_rect.collidepoint(event.pos)):

                    print("=" * 50)
                    print(f"ПРОВЕРКА ЗАКАЗА ОТ {self.current_nps_info['display_name']}")
                    print("=" * 50)

                    # Проверяем соответствие заказа
                    order_success, result_score, match_percentage, total_matches, total_checks = self.compare_with_order(self.completed_drink)

                    if order_success:
                        print("ЗАКАЗ ВЫПОЛНЕН УСПЕШНО!")

                        # Сохраняем в базу данных
                        if self.save_order_result(self.completed_drink, result_score, match_percentage, total_matches, total_checks):
                            print("Результат сохранен в базу данных")
                        else:
                            print("Результат НЕ сохранен в базу")

                        # nps идет пить напиток
                        self.nps.set_path([(530, 120), (530, 140), (420, 140), (420, 220)])
                        self.nps_is_leaving = False
                        self.nps_sit_timer = None
                        t_order.order_visible = False
                        self.draw_drink = True
                        self.completed_drink = None

                        # Генерируем новый заказ
                        t_order.generate_new_order()

                    else:
                        print("ЗАКАЗ НЕ ВЫПОЛНЕН! Попробуйте еще раз.")

                        # Сохраняем в базу данных
                        if self.save_order_result(self.completed_drink, result_score, match_percentage, total_matches, total_checks):
                            print("Результат сохранен в базу данных")
                        else:
                            print("Результат НЕ сохранен в базу")
