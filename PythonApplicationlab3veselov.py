from PIL import Image
import os
import re


def read_keys(file_path):
    """
    Чтение координат :

    """
    keys = []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                # ищем числа внутри скобок
                match = re.findall(r"\d+", line)

                if len(match) >= 2:
                    x = int(match[0])
                    y = int(match[1])
                    keys.append((x, y))

    except Exception as e:
        print(f"[ОШИБКА] keys файл: {e}")

    return keys

def safe_open_image(path):
    """открытие изображения"""
    try:
        return Image.open(path).convert("RGB")
    except Exception as e:
        print(f"ОШИБКА Не удалось открыть изображение: {e}")
        return None



# 1. ДЕКОДИРОВАНИЕ (BLUE)


def decode_from_image(image_path, keys_path):
    """
    Декодирование текста из синего канала пикселей
    """
    img = safe_open_image(image_path)
    if img is None:
        return ""

    keys = read_keys(keys_path)
    if not keys:
        print("ОШИБКА Нет координат для декодирования.")
        return ""

    pixels = img.load()
    message_bytes = []

    print("\n ДЕКОДИРОВАНИЕ ")

    for i, (x, y) in enumerate(keys):
        try:
            r, g, b = pixels[x, y]
            message_bytes.append(b)
            print(f"Пиксель {i}: ({x},{y}) -> B={b}")
        except Exception as e:
            print(f"ОШИБКА Пиксель ({x},{y}) вне изображения: {e}")

    try:
        message = bytes(message_bytes).decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"ОШИБКА Декодирование текста: {e}")
        message = ""

    print("\nРЕЗУЛЬТАТ:")
    print(message)

    return message



# 2. КОДИРОВАНИЕ 


def encode_text_to_image(image_path, output_path, text):
    """
    Кодирование текста в красный канал изображения.
    2 бита на пиксель:
        b1 -> старший бит
        b0 -> младший бит
    """
    img = safe_open_image(image_path)
    if img is None:
        return

    pixels = img.load()

    bit_stream = []
    for char in text:
        bits = format(ord(char), "08b")
        bit_stream.extend(bits)

    # группируем по 2 бита
    pairs = [bit_stream[i:i + 2] for i in range(0, len(bit_stream), 2)]

    print("\n КОДИРОВАНИЕ ")
    print(f"Текст: {text}")
    print(f"Всего бит: {len(bit_stream)}")
    print(f"Первый символ '{text[0] if text else ''}' -> {format(ord(text[0]), '08b') if text else ''}")

    idx = 0

    for y in range(img.height):
        for x in range(img.width):
            if idx >= len(pairs):
                break

            r, g, b = pixels[x, y]
            original_r = r

            b1 = int(pairs[idx][0])
            b0 = int(pairs[idx][1]) if len(pairs[idx]) > 1 else 0

            new_r = (r & 0b11111100) | (b1 << 1) | b0

            pixels[x, y] = (new_r, g, b)

            print(f"\nПиксель ({x},{y})")
            print(f"Исходный R: {original_r}")
            print(f"Биты: {b1}{b0}")
            print(f"Новый R: {new_r}")

            idx += 1

        if idx >= len(pairs):
            break

    try:
        img.save(output_path)
        print(f"\nOK Изображение сохранено: {output_path}")
    except Exception as e:
        print(f"ОШИБКА Сохранение изображения: {e}")



# 3. ДЕКОДИРОВАНИЕ 


def decode_from_red_channel(image_path, text_length):
    img = safe_open_image(image_path)
    if img is None:
        return ""

    pixels = img.load()

    bits = []

    print("\n ДЕКОДИРОВАНИЕ RED")

    needed_bits = text_length * 8  # ВАЖНО

    for y in range(img.height):
        for x in range(img.width):

            if len(bits) >= needed_bits:
                break

            r, g, b = pixels[x, y]

            bits.append((r >> 1) & 1)
            bits.append(r & 1)

            print(f"Пиксель ({x},{y}) R={r} -> bits {(r >> 1) & 1}{r & 1}")

        if len(bits) >= needed_bits:
            break

    chars = []

    for i in range(0, needed_bits, 8):
        byte = bits[i:i + 8]
        value = int("".join(map(str, byte)), 2)
        chars.append(chr(value))

    result = "".join(chars)

    print("\nРЕЗУЛЬТАТ:")
    print(result)

    return result



# MAIN


if __name__ == "__main__":

    image_in = "new24.png"
    image_out = "new24output.png"
    keys_file = "keys24.txt"

    if os.path.exists(image_in):
        decode_from_image(image_in, keys_file)

        text = "Hello world"
        encode_text_to_image(image_in, image_out, text)

        decode_from_red_channel(image_out, len(text))
    else:
        print("ОШИБКА Файл input.png не найден.")
