class OrderValidator:
    """Сравнивает заказ с готовым напитком и вычисляет результат."""

    THRESHOLD_EXCELLENT = 80
    THRESHOLD_GOOD = 60
    THRESHOLD_AVERAGE = 40

    @classmethod
    def compare(cls, order, drink):
        """
        Сравнивает заказ и напиток.
        Возвращает (успех, оценка, процент_совпадения, кол_совпадений, всего_проверок).
        """
        checks = [
            cls._check_size(order, drink),
            cls._check_total_portions(order, drink),
            cls._check_espresso(order, drink),
            cls._check_milk_quantity(order, drink),
        ]

        if drink.get('milk_type'):
            checks.append(cls._check_milk_type(order, drink))
        if drink.get('milk_temp'):
            checks.append(cls._check_milk_temperature(order, drink))

        checks.append(cls._check_syrup(order, drink))

        total = len(checks)
        successful = sum(1 for c in checks if c['success'])
        percentage = (successful / total * 100) if total else 0

        success = percentage >= cls.THRESHOLD_GOOD
        score = cls._calculate_score(percentage)

        return success, score, percentage, successful, total

    @staticmethod
    def _check_size(order, drink):
        return {'check': 'size', 'success': order['cup'] == drink.get('size')}

    @staticmethod
    def _check_total_portions(order, drink):
        return {'check': 'total', 'success': order['cup_capacity'] == drink.get('total_portions', 0)}

    @staticmethod
    def _check_espresso(order, drink):
        return {'check': 'espresso', 'success': order['espresso']['portions'] == drink.get('espresso_portions', 0)}

    @staticmethod
    def _check_milk_quantity(order, drink):
        return {'check': 'milk_qty', 'success': order['milk']['portions'] == drink.get('milk_portions', 0)}

    @staticmethod
    def _check_milk_type(order, drink):
        return {'check': 'milk_type', 'success': order['milk']['type'] == drink.get('milk_type')}

    @staticmethod
    def _check_milk_temperature(order, drink):
        return {'check': 'milk_temp', 'success': order['milk']['temperature'] == drink.get('milk_temp')}

    @staticmethod
    def _check_syrup(order, drink):
        order_has = order.get('syrup') is not None
        drink_has = drink.get('has_syrup', False)
        return {'check': 'syrup', 'success': order_has == drink_has}

    @classmethod
    def _calculate_score(cls, percentage):
        if percentage >= cls.THRESHOLD_EXCELLENT:
            return 3
        if percentage >= cls.THRESHOLD_GOOD:
            return 2
        if percentage >= cls.THRESHOLD_AVERAGE:
            return 1
        return 0