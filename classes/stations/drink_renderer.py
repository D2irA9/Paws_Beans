import pygame as py
from typing import Dict


class DrinkRenderer:
    """Отрисовывает готовый напиток в левом нижнем углу."""

    # Константы
    DRINK_POS = (20, 500)
    DRINK_SIZE = (120, 150)
    BG_COLOR = (50, 50, 80)
    BG_BORDER = (70, 70, 100)
    GLASS_COLOR = (240, 240, 240)
    GLASS_BORDER = (200, 200, 200)
    STEM_COLOR = (210, 210, 210)
    INFO_COLOR = (200, 200, 255)
    PORTIONS_COLOR = (255, 200, 200)

    def __init__(self):
        self.rect = py.Rect(0, 0, 0, 0)
        self.info_font = py.font.Font(None, 18)

    def render(self, screen: py.Surface, drink_data: Dict) -> py.Rect:
        """Отрисовывает напиток и возвращает прямоугольник для клика."""
        if not drink_data:
            return py.Rect(0, 0, 0, 0)

        x, y = self.DRINK_POS
        w, h = self.DRINK_SIZE

        # Область для клика (немного больше самого стакана)
        self.rect = py.Rect(x - 10, y - 35, w + 20, h + 70)

        # Фон
        py.draw.rect(screen, self.BG_COLOR, (x - 10, y - 10, w + 20, h + 40))
        py.draw.rect(screen, self.BG_BORDER, (x - 10, y - 10, w + 20, h + 40), 3)

        # Стакан
        py.draw.rect(screen, self.GLASS_COLOR, (x, y, w, h))
        py.draw.rect(screen, self.GLASS_BORDER, (x, y, w, h), 2)

        # Заполнение
        self._draw_fill(screen, drink_data, x, y, w, h)

        # Ножка
        self._draw_stem(screen, x, y, w, h)

        # Информация
        self._draw_info(screen, drink_data, x, y, w, h)

        return self.rect

    def _draw_fill(self, screen, drink, x, y, w, h):
        filled = drink.get("filled_percentage", 0)
        if filled <= 0:
            return

        # Определяем цвет
        base = drink.get("base_color")
        syrup = drink.get("syrup_color")
        has_syrup = drink.get("has_syrup", False)

        color = base
        if has_syrup and syrup:
            if color:
                color = (
                    (color[0] + syrup[0]) // 2,
                    (color[1] + syrup[1]) // 2,
                    (color[2] + syrup[2]) // 2
                )
            else:
                color = syrup

        if not color:
            return

        fill_h = int(h * (filled / 100))
        fill_y = y + h - fill_h
        py.draw.rect(screen, color, (x + 2, fill_y, w - 4, fill_h))
        py.draw.rect(screen, (220, 220, 220), (x + 2, fill_y, w - 4, fill_h), 1)

    def _draw_stem(self, screen, x, y, w, h):
        stem_w = w // 3
        stem_h = 15
        stem_x = x + (w - stem_w) // 2
        stem_y = y + h
        py.draw.rect(screen, self.STEM_COLOR, (stem_x, stem_y, stem_w, stem_h))

    def _draw_info(self, screen, drink, x, y, w, h):
        stem_y = y + h
        stem_h = 15

        # Размер
        size = drink.get("size", "M")
        size_surf = self.info_font.render(f"Размер: {size}", True, self.INFO_COLOR)
        screen.blit(size_surf, (x, stem_y + stem_h + 5))

        # Порции
        milk = drink.get("milk_portions", 0)
        espresso = drink.get("espresso_portions", 0)
        if milk > 0 or espresso > 0:
            portions = f"М: {milk} Э: {espresso}"
            portions_surf = self.info_font.render(portions, True, self.PORTIONS_COLOR)
            screen.blit(portions_surf, (x, stem_y + stem_h + 25))