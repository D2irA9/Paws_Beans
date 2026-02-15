import pygame as py
from colors import *
from .base import Station
from ..node import CircleButton, Button

class BuildStation(Station):
    """ Станция сборки """
    def __init__(self):
        super().__init__("Сборка", BLUE1, BLUE)
        self.ready_drinks = []
        self.dragging_drink = None
        self.dragging_offset = (0, 0)

        # Выбранный размер и финальный стакан
        self.selected_size = None
        self.show_final_stage = False
        self.order_station = None

        # Параметры для финального стакана
        self.final_glass = {
            "x": 0,
            "y": 0,
            "width": 120,
            "height": 0,
            "max_percentage": 100,
            "filled_percentage": 0,
            "pouring": False,
            "pour_progress": 0,
            "pour_start_time": 0,
            "base_color": None,
            "syrup_color": None,
            "has_syrup": False,
            "milk_portions": 0,
            "espresso_portions": 0,
            "total_portions": 0,
            "max_portions": 0,
            "milk_type": None,
            "milk_temp": None,
            "espresso_type": None,
            "espresso_quality": None,
            "syrup_name": None
        }

        # Горизонтальная полоса с элементами над стаканом
        self.top_bar_items = []
        self.current_bar_index = 0
        self.max_visible_items = 6
        self.init_top_bar_items()

        # Кнопки перелистывания для полосы
        self.bar_prev_button = Button(40, 60, (100, 100, 150), (50, 180))
        self.bar_next_button = Button(40, 60, (100, 100, 150), (1200 - 90, 180))

        # Параметры отрисовки
        self.start_x = 50
        self.start_y = 10
        self.cell_width = 200
        self.cell_height = 200
        self.cell_spacing = 20

        # Параметры для перелистывания напитков
        self.current_start_index = 0
        self.max_visible_drinks = 5

        # Кнопки перелистывания напитков
        self.prev_button = Button(80, 40, (100, 100, 150), (10, 200))
        self.next_button = Button(80, 40, (100, 100, 150), (1200 - 90, 200))

        # Кнопки L, S, M
        self.size_buttons = []
        self.create_size_buttons()

        # Кнопка сброса
        self.reset_button = Button(150, 40, (150, 100, 100), (525, 650))
        self.reset_button.visible = False

        # Прямоугольники внизу для сборки
        self.assembly_boxes = [
            {
                "id": 0,
                "x": 150,
                "y": 450,
                "width": 300,
                "height": 200,
                "bg_color": (80, 80, 120),
                "drink": None,
            },
            {
                "id": 1,
                "x": 750,
                "y": 450,
                "width": 300,
                "height": 200,
                "bg_color": (80, 80, 120),
                "drink": None,
            }
        ]

        self.complete_button = Button(150, 40, GREEN, (525, 600))
        self.complete_button.visible = False
        self.complete_button.text = "ГОТОВО"

    def complete_drink(self):
        if not self.order_station:
            print("ОШИБКА: OrderStation не подключена к BuildStation!")
            return

        drink_data = {
            "size": self.selected_size,
            "filled_percentage": self.final_glass["filled_percentage"],
            "milk": {
                "type": self.final_glass["milk_type"],
                "portions": self.final_glass["milk_portions"],
                "temperature": self.final_glass["milk_temp"]
            } if self.final_glass["milk_portions"] > 0 else None,
            "espresso": {
                "type": self.final_glass["espresso_type"],
                "portions": self.final_glass["espresso_portions"],
                "quality": self.final_glass["espresso_quality"]
            } if self.final_glass["espresso_portions"] > 0 else None,
            "syrup": self.final_glass["syrup_name"],
            "total_portions": self.final_glass["total_portions"]
        }

        self.order_station.add_completed_drink(drink_data)
        self.reset_all()
        print("=" * 50)
        print("Напиток завершен и передан в OrderStation!")
        print(f"Размер: {drink_data['size']}")
        print(f"Заполнение: {drink_data['filled_percentage']}%")
        print(f"Молоко: {drink_data['milk']}")
        print(f"Эспрессо: {drink_data['espresso']}")
        print(f"Сироп: {drink_data['syrup']}")
        print("=" * 50)

    def init_top_bar_items(self):
        """ Инициализация горизонтальной полосы над стаканом """
        # Сиропы
        syrups = [
            {"type": "syrup", "name": "CHOCOLATE", "color": CHOCOLATE},
            {"type": "syrup", "name": "RED_VELVET", "color": RED_VELVET},
            {"type": "syrup", "name": "SALTED_CARAMEL", "color": SALTED_CARAMEL},
            {"type": "syrup", "name": "SUGARPLUM", "color": SUGARPLUM}
        ]

        # Промежуток
        gap = {"type": "empty", "name": "промежуток", "color": (50, 50, 50), "is_gap": True}

        # Начальная полоса: сиропы + промежуток
        self.top_bar_items = syrups + [gap]

    def create_size_buttons(self):
        """ Создание кнопок L, S, M """
        center_x = 600
        button_y = 350
        button_spacing = 10

        sizes = ["S", "M", "L"]
        colors = [(150, 200, 150), (200, 200, 150), (200, 150, 150)]
        total_width = 3 * 80 + 2 * button_spacing
        start_x = center_x - total_width // 2

        for i, (size, color) in enumerate(zip(sizes, colors)):
            x = start_x + i * (80 + button_spacing)
            button = CircleButton(35, color, (x + 40, button_y), text=size, text_color=(0, 0, 0), font_size=30)
            button.size = size
            button.visible = False
            self.size_buttons.append(button)

    def add_ready_drink(self, drink_type, milk_type=None, milk_temp=None, espresso_type=None, espresso_quality=None, portions=1):
        """ Добавить готовый напиток на станцию сборки """
        drink = {
            "type": drink_type,
            "milk_type": milk_type,
            "milk_temp": milk_temp,
            "espresso_type": espresso_type,
            "espresso_quality": espresso_quality,
            "portions": portions,
            "id": len(self.ready_drinks),
            "dragging": False,
            "pos": None,
        }
        self.ready_drinks.append(drink)

        print("=" * 50)
        print(f"Добавлен напиток В BuildStation:")
        print(f"   Тип: {drink_type}")
        print(f"    Порции: {portions}")
        if milk_type:
            print(f"   Молоко: {milk_type}, Температура: {milk_temp}")
        if espresso_type:
            print(f"   Эспрессо: {espresso_type}, Качество: {espresso_quality}")
        print(f"   Всего напитков: {len(self.ready_drinks)}")
        print("=" * 50)

        drink_color = self.get_drink_color(drink)

        if drink_type == "milk":
            total_percentage = (100 / 6) * portions
            item = {
                "type": "milk",
                "name": f"Молоко {milk_type}" if milk_type else "Молоко",
                "color": drink_color,
                "percentage": total_percentage,
                "portions": portions,
                "drink_data": drink.copy(),
                "pouring": False,
                "pour_progress": 0,
                "milk_type": milk_type,
                "milk_temp": milk_temp
            }
        elif drink_type == "espresso":
            total_percentage = (100 / 6) * portions
            item = {
                "type": "espresso",
                "name": f"Эспрессо {espresso_type}" if espresso_type else "Эспрессо",
                "color": drink_color,
                "percentage": total_percentage,
                "portions": portions,
                "drink_data": drink.copy(),
                "pouring": False,
                "pour_progress": 0,
                "espresso_type": espresso_type,
                "espresso_quality": espresso_quality
            }

        # Добавляем после промежутка, если он есть
        gap_index = next((i for i, item in enumerate(self.top_bar_items) if item.get("is_gap", False)), -1)
        if gap_index != -1:
            self.top_bar_items.insert(gap_index + 1, item)
        else:
            self.top_bar_items.append(item)

        print(f"Добавлен в полосу: {item['name']}, {portions} порций, {total_percentage:.1f}%")

    def show_size_buttons(self):
        """ Показать кнопки размеров """
        for button in self.size_buttons:
            button.visible = True

    def hide_size_buttons(self):
        """ Скрыть кнопки размеров """
        for button in self.size_buttons:
            button.visible = False

    def draw_assembly_boxes(self, screen):
        """ Отрисовка прямоугольников для сборки """
        for box in self.assembly_boxes:
            x, y, width, height = box["x"], box["y"], box["width"], box["height"]

            py.draw.rect(screen, box["bg_color"], (x, y, width, height))
            py.draw.rect(screen, (40, 40, 60), (x, y, width, height), 3)

    def draw_drinks_in_boxes(self, screen):
        """ Отрисовка напитков внутри прямоугольников """
        for box in self.assembly_boxes:
            if box["drink"]:
                x = box["x"] + (box["width"] - self.cell_width) // 2
                y = box["y"] + (box["height"] - self.cell_height) // 2
                self.draw_drink_cell(screen, box["drink"], x, y, self.cell_width, self.cell_height)

    def get_visible_drinks(self):
        """ Получить список напитков для отображения на текущей странице """
        if not self.ready_drinks:
            return []
        end_index = min(self.current_start_index + self.max_visible_drinks, len(self.ready_drinks))
        return self.ready_drinks[self.current_start_index:end_index]

    def get_visible_bar_items(self):
        """ Получить видимые элементы из полосы """
        if not self.top_bar_items:
            return []

        visible_items = []
        for i in range(self.max_visible_items):
            index = (self.current_bar_index + i) % len(self.top_bar_items)
            visible_items.append(self.top_bar_items[index])

        return visible_items

    def draw(self, screen):
        """ Отрисовка станции сборки """
        screen.fill(self.bg_color)

        # Если на этапе финальной сборки
        if self.show_final_stage:
            self.draw_final_stage(screen)
            return

        # Рисуем кнопки перелистывания напитков
        if len(self.ready_drinks) > self.max_visible_drinks:
            self.prev_button.draw(screen)
            self.next_button.draw(screen)

            if self.current_start_index == 0:
                self.prev_button.change_color((70, 70, 100))
            else:
                self.prev_button.change_color((100, 100, 150))

            if self.current_start_index + self.max_visible_drinks >= len(self.ready_drinks):
                self.next_button.change_color((70, 70, 100))
            else:
                self.next_button.change_color((100, 100, 150))

        # Рисуем напитки
        visible_drinks = self.get_visible_drinks()
        if visible_drinks:
            for i, drink in enumerate(visible_drinks):
                if drink.get("dragging") and drink.get("pos"):
                    x, y = drink["pos"]
                    self.draw_drink_cell(screen, drink, x, y, self.cell_width, self.cell_height)
                else:
                    x = self.start_x + i * (self.cell_width + self.cell_spacing)
                    y = self.start_y + 40
                    drink["cell_pos"] = (x, y)
                    self.draw_drink_cell(screen, drink, x, y, self.cell_width, self.cell_height)

        # Рисуем прямоугольники для сборки
        self.draw_assembly_boxes(screen)

        # Рисуем напитки внутри прямоугольников
        self.draw_drinks_in_boxes(screen)

        # Проверяем, заполнены ли оба прямоугольника
        both_filled = (self.assembly_boxes[0]["drink"] is not None and
                       self.assembly_boxes[1]["drink"] is not None)

        # Показываем кнопки размеров если оба прямоугольника заполнены
        if both_filled:
            self.show_size_buttons()
            for button in self.size_buttons:
                button.draw(screen)
        else:
            self.hide_size_buttons()

    def draw_final_stage(self, screen):
        """ Отрисовка финальной стадии сборки """
        # Рисуем стакан
        self.draw_empty_glass(screen)

        # Рисуем серую полосу над стаканом
        self.draw_top_bar(screen)

        # Рисуем кнопки
        self.reset_button.visible = True
        self.reset_button.draw(screen)

        # Показываем кнопку
        if self.final_glass["filled_percentage"] >= 20:
            self.complete_button.visible = True
            self.complete_button.draw(screen)
        else:
            self.complete_button.visible = False

    def draw_top_bar(self, screen):
        """ Отрисовка горизонтальной полосы над стаканом """
        # Серая полоса (фон)
        bar_y = 180
        bar_height = 100
        bar_width = 1100
        bar_x = (screen.get_width() - bar_width) // 2

        # Фон полосы
        py.draw.rect(screen, (70, 70, 90), (bar_x, bar_y, bar_width, bar_height))
        py.draw.rect(screen, (40, 40, 60), (bar_x, bar_y, bar_width, bar_height), 3)

        # Всегда показываем кнопки листания
        self.bar_prev_button.draw(screen)
        self.bar_next_button.draw(screen)

        # Кнопки всегда активные
        self.bar_prev_button.change_color((100, 100, 150))
        self.bar_next_button.change_color((100, 100, 150))

        # Рисуем видимые элементы полосы
        visible_items = self.get_visible_bar_items()
        item_width = 120
        item_height = 70
        item_spacing = 20
        start_x = bar_x + 70

        for i, item in enumerate(visible_items):
            x = start_x + i * (item_width + item_spacing)
            y = bar_y + (bar_height - item_height) // 2

            # Если это промежуток - рисуем пустой прямоугольник
            if item.get("is_gap", False):
                py.draw.rect(screen, (50, 50, 50), (x, y, item_width, item_height))
                py.draw.rect(screen, (30, 30, 40), (x, y, item_width, item_height), 2)
                # Текст "промежуток"
                font = py.font.Font(None, 18)
                text = font.render("промежуток", True, (150, 150, 150))
                screen.blit(text, (x + (item_width - text.get_width()) // 2, y + 25))
            else:
                # Рисуем элемент полосы
                self.draw_bar_item(screen, item, x, y, item_width, item_height)

    def draw_bar_item(self, screen, item, x, y, width, height):
        """ Отрисовка элемента в полосе """
        # Фон элемента
        item_color = item["color"]
        py.draw.rect(screen, item_color, (x, y, width, height))

        # Обводка
        border_color = (255, 255, 100) if item.get("pouring", False) else (40, 40, 60)
        border_width = 4 if item.get("pouring", False) else 2
        py.draw.rect(screen, border_color, (x, y, width, height), border_width)

        # Название
        font = py.font.Font(None, 20)
        name = item["name"]
        # Обрезаем слишком длинные названия
        if len(name) > 12:
            name = name[:10] + ".."
        text = font.render(name, True, (255, 255, 255))
        screen.blit(text, (x + (width - text.get_width()) // 2, y + 10))

        # Тип элемента
        type_font = py.font.Font(None, 16)
        type_text = type_font.render(item["type"], True, (200, 200, 200))
        screen.blit(type_text, (x + (width - type_text.get_width()) // 2, y + 30))

        # Индикатор наливания
        if item.get("pouring", False):
            progress = item.get("pour_progress", 0)
            progress_width = int(width * progress / 100)
            progress_x = x + (width - progress_width) // 2

            # Полупрозрачный индикатор сверху
            progress_surface = py.Surface((progress_width, 10), py.SRCALPHA)
            progress_surface.fill((255, 255, 255, 150))
            screen.blit(progress_surface, (progress_x, y))

    def draw_empty_glass(self, screen):
        """ Отрисовка пустого стакана """
        center_x = screen.get_width() // 2
        center_y = 350

        size_params = {
            'S': {'height': 180, 'max_portions': 6},
            'M': {'height': 150, 'max_portions': 5},
            'L': {'height': 120, 'max_portions': 4}
        }
        params = size_params.get(self.selected_size, {'height': 150, 'max_portions': 5})
        glass_height = params['height']
        max_portions = params['max_portions']

        # Сохраняем максимальное количество порций
        self.final_glass["max_portions"] = max_portions

        glass_width = 120

        # Сохраняем параметры
        self.final_glass["x"] = center_x - glass_width // 2
        self.final_glass["y"] = center_y
        self.final_glass["width"] = glass_width
        self.final_glass["height"] = glass_height

        x, y = self.final_glass["x"], self.final_glass["y"]

        # Фон для стакана
        bg_color = (50, 50, 80)
        py.draw.rect(screen, bg_color, (x - 10, y - 10, glass_width + 20, glass_height + 40))
        py.draw.rect(screen, (70, 70, 100), (x - 10, y - 10, glass_width + 20, glass_height + 40), 3)

        # Стакан
        glass_color = (240, 240, 240)
        py.draw.rect(screen, glass_color, (x, y, glass_width, glass_height))
        py.draw.rect(screen, (200, 200, 200), (x, y, glass_width, glass_height), 2)

        # Определяем цвет для отрисовки
        draw_color = self.final_glass["base_color"]
        if self.final_glass["has_syrup"] and self.final_glass["syrup_color"]:
            # Смешиваем цвета если есть сироп (50% основной + 50% сироп)
            if draw_color:
                draw_color = (
                    (draw_color[0] + self.final_glass["syrup_color"][0]) // 2,
                    (draw_color[1] + self.final_glass["syrup_color"][1]) // 2,
                    (draw_color[2] + self.final_glass["syrup_color"][2]) // 2
                )
            else:
                draw_color = self.final_glass["syrup_color"]

        # Заполненная часть
        filled_percentage = self.final_glass["filled_percentage"]
        if filled_percentage > 0 and draw_color:
            fill_height = int(glass_height * (filled_percentage / 100))
            fill_y = y + glass_height - fill_height

            py.draw.rect(screen, draw_color, (x + 2, fill_y, glass_width - 4, fill_height))
            py.draw.rect(screen, (220, 220, 220), (x + 2, fill_y, glass_width - 4, fill_height), 1)

        # Ножка стакана
        stem_width = glass_width // 3
        stem_height = 15
        stem_x = x + (glass_width - stem_width) // 2
        stem_y = y + glass_height
        py.draw.rect(screen, (210, 210, 210), (stem_x, stem_y, stem_width, stem_height))

        # Информация о порциях
        info_font = py.font.Font(None, 20)

        # Общее количество порций
        total_text = f"Порций: {self.final_glass['total_portions']}/{max_portions}"
        total_surface = info_font.render(total_text, True, (255, 255, 255))
        screen.blit(total_surface, (x, stem_y + stem_height + 5))

        # Детализация по типам
        if self.final_glass['milk_portions'] > 0:
            milk_text = f"Молоко: {self.final_glass['milk_portions']}"
            milk_surface = info_font.render(milk_text, True, (200, 200, 255))
            screen.blit(milk_surface, (x, stem_y + stem_height + 25))

        if self.final_glass['espresso_portions'] > 0:
            espresso_text = f"Эспрессо: {self.final_glass['espresso_portions']}"
            espresso_surface = info_font.render(espresso_text, True, (255, 200, 200))
            screen.blit(espresso_surface, (x, stem_y + stem_height + 45))

    def update_pouring(self):
        """ Обновление процесса наливания """
        current_time = py.time.get_ticks()

        # Обновляем наливание для всех элементов
        for item in self.top_bar_items:
            if item.get("pouring", False):
                if "pour_start_time" not in item:
                    item["pour_start_time"] = current_time

                elapsed_time = (current_time - item["pour_start_time"]) / 1000.0
                total_pour_time = 1.5
                progress = min(100, (elapsed_time / total_pour_time) * 100)
                item["pour_progress"] = progress

                if progress >= 100:
                    # Завершаем наливание
                    self.complete_pouring(item)

    def _mix_colors(self, color1, color2, weight=0.5):
        """ Смешать два цвета с заданным весом """
        if color1 is None:
            return color2
        if color2 is None:
            return color1

        r1, g1, b1 = color1
        r2, g2, b2 = color2

        # Смешивание с учетом веса
        r = int(r1 * (1 - weight) + r2 * weight)
        g = int(g1 * (1 - weight) + g2 * weight)
        b = int(b1 * (1 - weight) + b2 * weight)

        return (r, g, b)

    def complete_pouring(self, item):
        """ Завершение наливания элемента в стакан """
        item["pouring"] = False
        item["pour_progress"] = 0
        if "pour_start_time" in item:
            del item["pour_start_time"]

        if item["type"] == "syrup":
            self.final_glass["syrup_color"] = item["color"]
            self.final_glass["has_syrup"] = True
            self.final_glass["syrup_name"] = item["name"]
            print(f"Добавлен сироп: {item['name']}")
            print(f"Цвет стакана изменен")

        elif item["type"] in ["milk", "espresso"]:
            # Проверяем можно ли добавить
            if self.can_add_to_glass(item):
                # Обновляем проценты и количество порций
                self.final_glass["filled_percentage"] += item["percentage"]

                # Обновляем счетчики порций
                if item["type"] == "milk":
                    self.final_glass["milk_portions"] += item.get("portions", 1)
                    self.final_glass["milk_type"] = item.get("milk_type")
                    self.final_glass["milk_temp"] = item.get("milk_temp")
                else:
                    self.final_glass["espresso_portions"] += item.get("portions", 1)
                    self.final_glass["espresso_type"] = item.get("espresso_type")
                    self.final_glass["espresso_quality"] = item.get("espresso_quality")

                self.final_glass["total_portions"] += item.get("portions", 1)

                # Упрощенное смешивание цветов
                if self.final_glass["base_color"] is None:
                    self.final_glass["base_color"] = item["color"]
                else:
                    # Простое усреднение цветов
                    base_r, base_g, base_b = self.final_glass["base_color"]
                    item_r, item_g, item_b = item["color"]

                    # Средний цвет
                    self.final_glass["base_color"] = (
                        (base_r + item_r) // 2,
                        (base_g + item_g) // 2,
                        (base_b + item_b) // 2
                    )

                print(f"Добавлено: {item['name']}")
                print(f"  Порций: {item.get('portions', 1)}")
                print(f"  Заполнение: +{item['percentage']}%")
                print(f"  Всего заполнено: {self.final_glass['filled_percentage']}%")
                print(f"  Всего порций: {self.final_glass['total_portions']}/{self.final_glass['max_portions']}")
                print(f"  Молоко: {self.final_glass['milk_portions']} порций")
                print(f"  Эспрессо: {self.final_glass['espresso_portions']} порций")
            else:
                print("Стакан переполнен!")

    def can_add_to_glass(self, item):
        """ Проверить, можно ли добавить элемент в стакан """
        if item["type"] == "syrup":
            return True  # Сироп всегда можно добавить

        # Проверяем по количеству порций
        current_portions = self.final_glass["total_portions"]
        item_portions = item.get("portions", 1)
        max_portions = self.final_glass["max_portions"]

        if current_portions + item_portions > max_portions:
            print(f"Нельзя добавить: будет {current_portions + item_portions} порций, максимум {max_portions}")
            return False

        # Также проверяем по проценту (на всякий случай)
        current_fill = self.final_glass["filled_percentage"]
        item_fill = item["percentage"]

        return current_fill + item_fill <= 100

    def handle_final_stage_events(self, event, pos):
        """ Обработка событий на финальной стадии """
        if event.type == py.MOUSEBUTTONDOWN:
            # Обработка кнопки сброса
            if self.reset_button.signal(pos):
                self.reset_all()
                return

            # Обработка кнопки "ГОТОВО"
            if self.complete_button.visible and self.complete_button.signal(pos):
                self.complete_drink()
                return

            # Листание полосы по кругу
            if self.bar_prev_button.signal(pos):
                self.current_bar_index = (self.current_bar_index - 1) % len(self.top_bar_items)
                print(f"Листание назад. Текущий индекс: {self.current_bar_index}")

            elif self.bar_next_button.signal(pos):
                self.current_bar_index = (self.current_bar_index + 1) % len(self.top_bar_items)
                print(f"Листание вперед. Текущий индекс: {self.current_bar_index}")

            # Проверяем клик по элементам полосы
            bar_y = 180
            bar_height = 100
            bar_width = 1100
            bar_x = (1200 - bar_width) // 2

            visible_items = self.get_visible_bar_items()
            item_width = 120
            item_height = 70
            item_spacing = 20
            start_x = bar_x + 70

            for i, item in enumerate(visible_items):
                x = start_x + i * (item_width + item_spacing)
                y = bar_y + (bar_height - item_height) // 2

                # Проверяем клик по элементу
                if (not item.get("is_gap", False) and
                        x <= pos[0] <= x + item_width and
                        y <= pos[1] <= y + item_height):

                    # Проверяем можно ли добавить
                    if not item.get("pouring", False):
                        # Для напитков проверяем заполнение
                        if item["type"] in ["milk", "espresso"]:
                            if self.final_glass["filled_percentage"] + item["percentage"] <= 100:
                                item["pouring"] = True
                                item["pour_start_time"] = py.time.get_ticks()
                                print(f"Начато наливание: {item['name']}")
                            else:
                                print("Стакан переполнен!")
                        # Для сиропов всегда можно добавить
                        elif item["type"] == "syrup":
                            item["pouring"] = True
                            item["pour_start_time"] = py.time.get_ticks()
                            print(f"Начато добавление сиропа: {item['name']}")

                    break

    def reset_all(self):
        """ Сбросить все и начать заново """
        for box in self.assembly_boxes:
            box["drink"] = None

        self.selected_size = None
        self.show_final_stage = False
        self.reset_button.visible = False

        self.final_glass["filled_percentage"] = 0
        self.final_glass["pouring"] = False
        self.final_glass["pour_progress"] = 0
        self.final_glass["base_color"] = None
        self.final_glass["syrup_color"] = None
        self.final_glass["has_syrup"] = False
        self.final_glass["milk_portions"] = 0
        self.final_glass["espresso_portions"] = 0
        self.final_glass["total_portions"] = 0
        self.final_glass["max_portions"] = 0
        self.final_glass["milk_type"] = None
        self.final_glass["milk_temp"] = None
        self.final_glass["espresso_type"] = None
        self.final_glass["espresso_quality"] = None
        self.final_glass["syrup_name"] = None

        # Останавливаем все наливания в полосе
        for item in self.top_bar_items:
            item["pouring"] = False
            item["pour_progress"] = 0
            if "pour_start_time" in item:
                del item["pour_start_time"]

        print("Сброшено. Можно собирать новый напиток.")

    def get_drink_at_position(self, pos):
        """ Получить напиток по позиции мыши """
        visible_drinks = self.get_visible_drinks()
        for i, drink in enumerate(visible_drinks):
            x = self.start_x + i * (self.cell_width + self.cell_spacing)
            y = self.start_y + 40

            if (x <= pos[0] <= x + self.cell_width and
                    y <= pos[1] <= y + self.cell_height):
                return drink, i
        return None, -1

    def get_box_at_position(self, pos):
        """ Получить прямоугольник по позиции мыши """
        for box in self.assembly_boxes:
            x, y, width, height = box["x"], box["y"], box["width"], box["height"]
            if (x <= pos[0] <= x + width and
                    y <= pos[1] <= y + height):
                return box
        return None

    def prev_page(self):
        """ Перейти к предыдущей странице напитков """
        if len(self.ready_drinks) > 0:
            self.current_start_index = (self.current_start_index - 1) % len(self.ready_drinks)

    def next_page(self):
        """ Перейти к следующей странице напитков """
        if len(self.ready_drinks) > 0:
            self.current_start_index = (self.current_start_index + 1) % len(self.ready_drinks)

    def draw_drink_cell(self, screen, drink, x, y, width, height):
        """ Отрисовка ячейки с напитком """
        cell_color = (70, 70, 100)
        py.draw.rect(screen, cell_color, (x, y, width, height))
        py.draw.rect(screen, (100, 100, 140), (x, y, width, height), 3)

        glass_width = 100
        glass_height = 120
        glass_x = x + (width - glass_width) // 2
        glass_y = y + 50

        if drink["type"] == "milk":
            self.draw_milk_glass(screen, drink, glass_x, glass_y, glass_width, glass_height)
        elif drink["type"] == "espresso":
            self.draw_espresso_glass(screen, drink, glass_x, glass_y, glass_width, glass_height)

    def draw_milk_glass(self, screen, drink, x, y, width, height):
        """ Отрисовка стакана с молоком """
        glass_color = (240, 240, 240)
        py.draw.rect(screen, glass_color, (x, y, width, height))
        py.draw.rect(screen, (200, 200, 200), (x, y, width, height), 2)

        milk_color = WHITE
        if drink["milk_type"] == "STRAWBERRY_MILK":
            milk_color = (255, 200, 220)
        if drink["milk_temp"] == "hot":
            milk_color = tuple(min(255, c + 20) for c in milk_color)

        fill_height = height - 15
        fill_y = y + 5
        py.draw.rect(screen, milk_color, (x + 2, fill_y, width - 4, fill_height))

        foam_color = tuple(min(255, c + 30) for c in milk_color)
        foam_height = 20
        py.draw.rect(screen, foam_color, (x + 2, fill_y, width - 4, foam_height))

        stem_width = width // 3
        stem_height = 10
        stem_x = x + (width - stem_width) // 2
        stem_y = y + height
        py.draw.rect(screen, (210, 210, 210), (stem_x, stem_y, stem_width, stem_height))

    def draw_espresso_glass(self, screen, drink, x, y, width, height):
        """ Отрисовка стакана с эспрессо """
        glass_color = (240, 240, 240)
        py.draw.rect(screen, glass_color, (x, y, width, height))
        py.draw.rect(screen, (200, 200, 200), (x, y, width, height), 2)

        espresso_color = CITY_ROAST
        if drink["espresso_type"] == "DECAF_ROAST":
            espresso_color = DECAF_ROAST

        if drink["espresso_quality"] == "отличное":
            espresso_color = tuple(min(255, c + 20) for c in espresso_color)
        elif drink["espresso_quality"] == "среднее":
            espresso_color = tuple(min(255, c + 40) for c in espresso_color)

        fill_height = (height - 15) * 0.6
        fill_y = y + height - fill_height - 5
        py.draw.rect(screen, espresso_color, (x + 2, fill_y, width - 4, fill_height))

        cream_color = tuple(min(255, c + 50) for c in espresso_color)
        cream_height = 10
        py.draw.rect(screen, cream_color, (x + 2, fill_y, width - 4, cream_height))

        stem_width = width // 3
        stem_height = 10
        stem_x = x + (width - stem_width) // 2
        stem_y = y + height
        py.draw.rect(screen, (210, 210, 210), (stem_x, stem_y, stem_width, stem_height))

    def get_drink_color(self, drink):
        """ Получить цвет напитка """
        if drink["type"] == "milk":
            milk_color = WHITE
            if drink["milk_type"] == "STRAWBERRY_MILK":
                milk_color = (255, 200, 220)
            if drink["milk_temp"] == "hot":
                milk_color = tuple(min(255, c + 20) for c in milk_color)
            return milk_color
        else:
            espresso_color = CITY_ROAST if drink["espresso_type"] == "CITY_ROAST" else DECAF_ROAST
            if drink["espresso_quality"] == "отличное":
                espresso_color = tuple(min(255, c + 20) for c in espresso_color)
            elif drink["espresso_quality"] == "среднее":
                espresso_color = tuple(min(255, c + 40) for c in espresso_color)
            return espresso_color

    def events(self, events):
        """ Обработка событий на станции сборки """
        # Обновляем процессы наливания
        if self.show_final_stage:
            self.update_pouring()

        for event in events:
            if event.type == py.MOUSEBUTTONDOWN:
                pos = event.pos

                # Если на этапе финальной сборки
                if self.show_final_stage:
                    self.handle_final_stage_events(event, pos)
                    return

                # Обработка кнопок перелистывания напитков
                if len(self.ready_drinks) > 0:
                    if self.prev_button.signal(pos):
                        self.prev_page()
                    elif self.next_button.signal(pos):
                        self.next_page()

                # Обработка кнопок размеров
                if (self.assembly_boxes[0]["drink"] is not None and
                        self.assembly_boxes[1]["drink"] is not None and
                        not self.selected_size):

                    for button in self.size_buttons:
                        if button.visible and button.signal(pos):
                            self.selected_size = button.size
                            self.show_final_stage = True
                            print(f"Выбран размер: {button.size}")
                            self.hide_size_buttons()
                            break

                # Начало перетаскивания напитка
                if not self.selected_size:
                    drink, index = self.get_drink_at_position(pos)
                    if drink:
                        self.dragging_drink = drink
                        drink["dragging"] = True
                        cell_x = self.start_x + index * (self.cell_width + self.cell_spacing)
                        cell_y = self.start_y + 40
                        self.dragging_offset = (pos[0] - cell_x, pos[1] - cell_y)

            elif event.type == py.MOUSEMOTION:
                if self.dragging_drink:
                    self.dragging_drink["pos"] = (
                        event.pos[0] - self.dragging_offset[0],
                        event.pos[1] - self.dragging_offset[1]
                    )

            elif event.type == py.MOUSEBUTTONUP:
                if self.dragging_drink:
                    pos = event.pos
                    box = self.get_box_at_position(pos)

                    if box and box["drink"] is None:
                        box["drink"] = self.dragging_drink.copy()

                        visible_drinks = self.get_visible_drinks()
                        if self.dragging_drink in visible_drinks:
                            index_in_visible = visible_drinks.index(self.dragging_drink)
                            global_index = (self.current_start_index + index_in_visible) % len(self.ready_drinks)
                            self.ready_drinks.pop(global_index)

                            # Обновляем индекс если нужно
                            if self.current_start_index >= len(self.ready_drinks) > 0:
                                self.current_start_index %= len(self.ready_drinks)

                    self.dragging_drink["dragging"] = False
                    self.dragging_drink["pos"] = None
                    self.dragging_drink = None
                    self.dragging_offset = (0, 0)