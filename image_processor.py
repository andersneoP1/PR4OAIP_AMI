import os
import time
import asyncio
import multiprocessing
from PIL import Image, ImageDraw

SOURCE_DIR = "source_images"
OUTPUT_DIR = "processed"
NUM_IMAGES = 20
TARGET_SIZE = (800, 600)


def generate_test_images():
    if not os.path.exists(SOURCE_DIR):
        os.makedirs(SOURCE_DIR)
        print(f"[Подготовка] Создана папка '{SOURCE_DIR}'")

    existing = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".jpg")]
    if len(existing) == NUM_IMAGES:
        print("[Подготовка] Тестовые картинки уже сгенерированы.")
        return

    print(f"[Подготовка] Генерируем {NUM_IMAGES} тестовых изображений (1600x1200)...")
    for i in range(NUM_IMAGES):
        img = Image.new("RGB", (1600, 1200), color=(50, 50, 60))
        draw = ImageDraw.Draw(img)

        for j in range(0, 1600, 100):
            color = ((j // 5) % 256, (i * 10 + j // 10) % 256, 150)
            draw.line([(j, 0), (1600 - j, 1200)], fill=color, width=5)
            draw.rectangle([(j + 20, j + 20), (j + 80, j + 80)], outline=color, width=3)

        draw.text((50, 50), f"Test Image #{i}", fill=(255, 255, 255))
        img.save(os.path.join(SOURCE_DIR, f"img_{i}.jpg"), "JPEG", quality=90)
    print("[Подготовка] Генерация завершена!\n")


def process_image(src_path, dest_path):
    img = Image.open(src_path)
    rotated = img.transpose(Image.ROTATE_270)
    resized = rotated.resize(TARGET_SIZE, resample=Image.LANCZOS)
    gray = resized.convert("L")
    gray.save(dest_path, "JPEG")


def clear_output_directory():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    else:
        for file in os.listdir(OUTPUT_DIR):
            if file.startswith("out_") and file.endswith(".jpg"):
                os.remove(os.path.join(OUTPUT_DIR, file))


def run_sequential(image_files):
    clear_output_directory()
    start_time = time.perf_counter()
    for file in image_files:
        src = os.path.join(SOURCE_DIR, file)
        dest = os.path.join(OUTPUT_DIR, f"out_{file}")
        process_image(src, dest)
    end_time = time.perf_counter()
    return end_time - start_time


def run_multiprocessing(image_files):
    clear_output_directory()
    tasks = []
    for file in image_files:
        src = os.path.join(SOURCE_DIR, file)
        dest = os.path.join(OUTPUT_DIR, f"out_{file}")
        tasks.append((src, dest))
    start_time = time.perf_counter()
    with multiprocessing.Pool(processes=multiprocessing.cpu_count()) as pool:
        pool.starmap(process_image, tasks)
    end_time = time.perf_counter()
    return end_time - start_time


async def async_worker(src, dest):
    await asyncio.to_thread(process_image, src, dest)


async def run_async_main(image_files):
    tasks = []
    for file in image_files:
        src = os.path.join(SOURCE_DIR, file)
        dest = os.path.join(OUTPUT_DIR, f"out_{file}")
        tasks.append(async_worker(src, dest))
    await asyncio.gather(*tasks)


def run_async(image_files):
    clear_output_directory()
    start_time = time.perf_counter()
    asyncio.run(run_async_main(image_files))
    end_time = time.perf_counter()
    return end_time - start_time


def main():
    generate_test_images()
    files = sorted([f for f in os.listdir(SOURCE_DIR) if f.startswith("img_") and f.endswith(".jpg")])
    if not files:
        print("Ошибка: Нет файлов для обработки в папке source_images!")
        return

    print("--- Запуск тестов производительности ---")
    
    print("Запуск последовательной обработки...")
    time_seq = run_sequential(files)
    print(f"Послеводательная обработка завершена за {time_seq:.4f} сек.")
    
    print("Запуск мультипроцессорной обработки (Pool)...")
    time_mp = run_multiprocessing(files)
    print(f"Мультипроцессорная обработка завершена за {time_mp:.4f} сек.")
    
    print("Запуск асинхронной обработки (asyncio)...")
    time_async = run_async(files)
    print(f"Асинхронная обработка завершена за {time_async:.4f} сек.\n")
if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
