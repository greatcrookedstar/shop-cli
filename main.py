import argparse
import sys
import json
import logging
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "src"))

from shopcli import ShoppingCart, CheckoutPipeline, setup_logging
from shopcli.factories import create_discount_applier, \
    create_category_filter, \
    create_tax_calculator


def load_data(filepath: str):
    logger = logging.getLogger("shopcli")
    path = Path(filepath)

    if not path.exists():
        print(
            f"\n[ПРЕДУПРЕЖДЕНИЕ] Файл не найден: {path}"
        )
        choice = input(
            "Хотите ввести данные для корзины вручную? (да/нет): "
        ).strip().lower()

        if choice in ['да', 'yes', 'y', 'д']:
            print("\nРУЧНОЙ ВВОД ТОВАРОВ")
            print("Вводите товары в формате: Название, Категория, Цена")
            items = []
            while True:
                line = input("Товар: ").strip()
                if not line:
                    break
                parts = [x.strip() for x in line.split(",")]
                if len(parts) != 3:
                    print("Ошибка: нужно ввести ровно 3 значения через запятую.")
                    continue
                name, category, price_str = parts
                try:
                    price = float(price_str)
                    if price < 0:
                        print("Ошибка: цена не может быть отрицательной.")
                        continue
                    items.append({"name": name, "category": category, "price": price})
                    print(f"  [OK] Добавлено: {name} ({price} руб.)")
                except ValueError:
                    print("Ошибка: цена должна быть числом. Попробуйте снова.")

            if not items:
                logger.warning("Вы не ввели ни одного товара. Создан пустой список.")
            else:
                save_data(str(path), items)
                logger.info(f"Данные введены вручную и сохранены в {path}")
            return items
        else:
            logger.error(f"Файл не найден: {path}. Завершение работы.")
            sys.exit(1)

    if path.is_dir():
        logger.error(f"Указан путь к папке, а не к файлу: {path}")
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                logger.warning("Файл пуст. Работаем с пустым списком.")
                return []
            data = json.loads(content)
            logger.info(f"Загружен файл: {path} ({len(content)} символов)")
            return data
    except json.JSONDecodeError:
        logger.error(f"Битый JSON в файле: {path}")
        sys.exit(3)
    except PermissionError:
        logger.error(f"Нет прав на чтение файла: {path}")
        sys.exit(1)


def save_data(filepath: str, data):
    logger = logging.getLogger("shopcli")
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        logger.info(f"Данные сохранены: {path}")  # Заменили write_log на logger.info
    except PermissionError:
        logger.error(f"Нет прав на запись в файл: {path}")  # Заменили
        sys.exit(2)


def mode_process(data, args):
    logger = logging.getLogger("shopcli")
    filters = []
    if args.discount is not None:
        filters.append(create_discount_applier(args.discount))
    if args.category is not None:
        filters.append(create_category_filter(args.category))
    if args.tax is not None:
        filters.append(create_tax_calculator(args.tax / 100))

    if not filters:
        logger.warning("Фильтры не заданы. Возвращаю исходные данные.")
        return data

    pipeline = CheckoutPipeline(filters)
    return pipeline.process(data)


def mode_analyze(data, args):
    cart = ShoppingCart(data)

    discount = args.discount
    if discount is None:
        try:
            val = input("\nВведите скидку для анализа (например, 10, или 0): ")
            discount = float(val)
        except ValueError:
            print("Ошибка ввода. Скидка будет равна 0.")  # Оставляем print (это UI)
            discount = 0.0

    if discount > 0:
        cart(create_discount_applier(discount))

    print(f"\nАнализ корзины:")  # Оставляем print (это UI)
    print(cart)
    print(f"Количество товаров: {len(cart)}")
    print(f"История операций: {cart.history()}")
    return cart._items


def mode_stats(data, args):
    print(f"\nСтатистика по данным ({len(data)} записей):")  # Оставляем print (это UI)
    if not data:
        return data

    prices = [item['price'] for item in data]
    print(f"Мин. цена: {min(prices)}")
    print(f"Макс. цена: {max(prices)}")
    print(f"Средняя цена: {sum(prices) / len(prices):.2f}")

    categories = set(item['category'] for item in data)
    print(f"  - Уникальные категории: {', '.join(categories)}")
    return data


def parse_args():
    parser = argparse.ArgumentParser(description="Shop-CLI: Обработка корзины покупок")
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному JSON файлу"
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.json",
        help="Путь к выходному JSON файлу"
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод")

    parser.add_argument("--discount", type=float, help="Процент скидки")
    parser.add_argument("--category", type=str, help="Фильтр по категории")
    parser.add_argument("--tax", type=float, help="Процент налога")

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    log_file = Path("data/app.log")

    # Настраиваем логгер один раз при старте
    logger = setup_logging(log_file, verbose=args.verbose)

    logger.info(f"Запуск утилиты v1.0.0")  # Лучше добавить версию из __version__
    logger.debug(f"Аргументы: {vars(args)}")
    logger.debug(f"Выбранный режим: {args.mode}")

    try:
        data = load_data(args.input)

        if args.mode == "process":
            result_data = mode_process(data, args)
        elif args.mode == "analyze":
            result_data = mode_analyze(data, args)
        elif args.mode == "stats":
            result_data = mode_stats(data, args)

        if args.mode != "stats":
            save_data(args.output, result_data)

        logger.info("Работа успешно завершена")
        return 0

    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())