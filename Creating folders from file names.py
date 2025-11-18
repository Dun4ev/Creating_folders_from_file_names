## Создание папок из имени файлов взят из проетка "Creating folders from file names проекта.ipynb"

import os
import shutil
import re
import logging

# Пути к папкам
source_folder = r'D:\OneDrive - CT DOO\work CT\40_Тендера и перспектива\_Банат\_Банат. Части частей\Package Compressor Systema\03 Izrada P &ID dijagrama, revizija 0_06.10.2025\P&ID REV. 00'
target_folder = r'D:\OneDrive - CT DOO\work CT\40_Тендера и перспектива\_Банат\_Банат. Части частей\Package Compressor Systema\03 Izrada P &ID dijagrama, revizija 0_06.10.2025\1'

# Настройка логирования с перезаписью файла
log_file = 'file_copy_log.txt'

# Очищаем предыдущие хендлеры, если они есть
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

# Настройка логирования
logging.basicConfig(filename=log_file, level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s', filemode='w')

# Регулярное выражение для фильтрации
pattern = r'^([A-Z]{3}-\d{3}-[A-Z]{3}-[A-Z]{3}-[A-Z]{3}-\d{6})'
## pattern = r'^(CMT-\d{3}-[A-Z]{3}-[A-Z]{3}-[A-Z]{3}-\d{6})'

# Найдем файлы, соответствующие структуре
file_paths = [os.path.join(root, name) for root, dirs, files in os.walk(source_folder) for name in files]
filtered_files = [f for f in file_paths if re.match(pattern, os.path.basename(f))]

# Извлекаем уникальные имена файлов
unique_names = set(re.match(pattern, os.path.basename(f)).group(1) for f in filtered_files)

# Ограничиваем количество папок для теста (5 первых)
#test_names = list(unique_names)[:5]

# Без ограничения количество папок
test_names = list(unique_names)

# Логирование начальной информации
logging.info(f"Начинаем копирование файлов из {source_folder} в {target_folder}")
logging.info(f"Будет создано {len(test_names)} папок.")

# Подсчет общего количества файлов в исходной папке
total_files_in_source = sum(len(files) for _, _, files in os.walk(source_folder))
print(f"Общее количество файлов в папке {source_folder}: {total_files_in_source}")

# Создаем папки и копируем файлы
total_processed_files = 0   # Общее количество обработанных файлов
total_copied_files = 0      # Количество файлов, которые фактически скопированы

for name in test_names:
    # Создаем папку
    target_path = os.path.join(target_folder, name)
    os.makedirs(target_path, exist_ok=True)

    # Логируем создание папки
    logging.info(f"Создана папка: {target_path}")

    # Находим все файлы с данным именем
    matching_files = [f for f in filtered_files if name in os.path.basename(f)]
    total_processed_files += len(matching_files)

    # Копируем файлы в созданные папки
    for file in matching_files:
        target_file = os.path.join(target_path, os.path.basename(file))
        if not os.path.exists(target_file):
            shutil.copy(file, target_file)
            total_copied_files += 1  # Увеличиваем счетчик скопированных файлов
            # Логируем успешное копирование
            logging.info(f"Файл {os.path.relpath(file, source_folder)} скопирован в папку {os.path.basename(target_path)}")
        else:
            # Логируем, что файл уже существует
            logging.info(f"Файл {os.path.basename(target_file)} уже существует в папке {os.path.basename(target_path)}, пропускаем копирование.")

# Вывод количества обработанных и скопированных файлов
print(f"Обработано файлов: {total_processed_files}")
print(f"Скопировано файлов: {total_copied_files}")

# Подсчет количества файлов в целевой папке для проверки
total_files_in_target = sum(len(files) for _, _, files in os.walk(target_folder))
print(f"Фактическое количество файлов в целевой папке: {total_files_in_target}")

logging.info(f"Копирование завершено. Всего создано {len(test_names)} папок. Обработано файлов: {total_processed_files}, скопировано файлов: {total_copied_files}")