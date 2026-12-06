import argparse
import sys
import json
import logging
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "src"))

from shopcli import ShoppingCart, CheckoutPipeline
from shopcli.factories import create_discount_applier, create_category_filter, create_tax_calculator

LOG_FILE = Path("data/app.log")


def setup_logger():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8"
    )


def write_log(level, message):
    if level == "INFO":
        logging.info(message)
    elif level == "WARNING":
        logging.warning(message)
    elif level == "ERROR":
        logging.error(message)

def load_data(filepath: str):
    path = Path(filepath)

    # Если файла нет, предлагаем ввести данные вручную
    if not path.exists():
        print(f"\n[ПРЕДУПРЕЖДЕНИЕ] Файл не найден: {path}")
        choice = input("Хотите ввести данные для корзины вручную? (да/нет): ").strip().lower()

        if choice in ['да', 'yes', 'y', 'д']:
            print("\nРУЧНОЙ ВВОД ТОВАРОВ")
            print("Вводите товары в формате: Название, Категория, Цена")
            print("Пример: Ноутбук, Электроника, 1000")
            print("Для завершения ввода просто нажмите Enter на пустой строке.\n")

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
                print("[ПРЕДУПРЕЖДЕНИЕ] Вы не ввели ни одного товара. Создан пустой список.")
            else:
                save_data(str(path), items)
                print(f"\n[УСПЕХ] Ваши данные сохранены в {path} и будут использованы для работы.\n")
            return items
        else:
            print(f"[ОШИБКА] Файл не найден: {path}. Завершение работы.")
            write_log("ERROR", f"Файл не найден: {path}")
            sys.exit(1)

    if path.is_dir():
        print(f"[ОШИБКА] Указан путь к папке, а не к файлу: {path}")
        write_log("ERROR", f"Указан путь к папке: {path}")
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print("[ПРЕДУПРЕЖДЕНИЕ] Файл пуст. Работаем с пустым списком.")
                write_log("WARNING", "Файл пуст.")
                return []
            data = json.loads(content)
            write_log("INFO", f"Загружен файл: {path} ({len(content)} символов)")
            return data
    except json.JSONDecodeError:
        print(f"[ОШИБКА] Битый JSON в файле: {path}")
        write_log("ERROR", f"Битый JSON в файле: {path}")
        sys.exit(3)
    except PermissionError:
        print(f"[ОШИБКА] Нет прав на чтение файла: {path}")
        write_log("ERROR", f"Нет прав на чтение: {path}")
        sys.exit(1)


def save_data(filepath: str, data):
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        write_log("INFO", f"Данные сохранены: {path}")
        print(f"[УСПЕХ] Результат сохранен в {path}")
    except PermissionError:
        print(f"[ОШИБКА] Нет прав на запись в файл: {path}")
        write_log("ERROR", f"Нет прав на запись: {path}")
        sys.exit(2)

def mode_process(data, args):
    filters = []
    if args.discount is not None:
        filters.append(create_discount_applier(args.discount))
    if args.category is not None:
        filters.append(create_category_filter(args.category))
    if args.tax is not None:
        filters.append(create_tax_calculator(args.tax / 100))

    if not filters:
        print("[ВНИМАНИЕ] Фильтры не заданы. Возвращаю исходные данные.")
        write_log("WARNING", "Фильтры не заданы.")
        return data

    pipeline = CheckoutPipeline(filters)
    return pipeline.process(data)


def mode_analyze(data, args):
    cart = ShoppingCart(data)

    # Если скидка не передана через CLI, спрашиваем вручную
    discount = args.discount
    if discount is None:
        try:
            val = input("\nВведите скидку для анализа (например, 10, или 0): ")
            discount = float(val)
        except ValueError:
            print("Ошибка ввода. Скидка будет равна 0.")
            discount = 0.0

    if discount > 0:
        cart(create_discount_applier(discount))

    print(f"\nАнализ корзины:")
    print(cart)
    print(f"Количество товаров: {len(cart)}")
    print(f"История операций: {cart.history()}")
    return cart._items


def mode_stats(data, args):
    print(f"\nСтатистика по данным ({len(data)} записей):")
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
    parser.add_argument("-i", "--input", required=True, help="Путь к входному JSON файлу")
    parser.add_argument("-o", "--output", default="data/output.json", help="Путь к выходному JSON файлу")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="Режим работы")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод")

    parser.add_argument("--discount", type=float, help="Процент скидки")
    parser.add_argument("--category", type=str, help="Фильтр по категории")
    parser.add_argument("--tax", type=float, help="Процент налога")

    return parser.parse_args()


def main() -> int:
    setup_logger()
    args = parse_args()

    write_log("INFO", f"Аргументы: {vars(args)}")

    if args.verbose:
        print(f"Режим: {args.mode}")

    data = load_data(args.input)

    if args.mode == "process":
        result_data = mode_process(data, args)
    elif args.mode == "analyze":
        result_data = mode_analyze(data, args)
    elif args.mode == "stats":
        result_data = mode_stats(data, args)

    if args.mode != "stats":
        save_data(args.output, result_data)

    write_log("INFO", "Завершение работы")
    return 0


if __name__ == "__main__":
    sys.exit(main())