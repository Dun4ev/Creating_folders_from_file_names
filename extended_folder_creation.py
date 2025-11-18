"""Расширенный скрипт для создания папок по именам файлов."""

from __future__ import annotations

import logging
import os
import re
import shutil
from collections import defaultdict
from pathlib import Path
from typing import DefaultDict, Iterable, List, Tuple

# Пути совпадают с исходным скриптом, чтобы сохранялась структура работы.
SOURCE_FOLDER = r'D:\OneDrive - CT DOO\work CT\40_Тендера и перспектива\_Банат\_Банат. Части частей\Package Compressor Systema\06 Data sheets of equipment 10.10.2025\DATA SHEETS'
TARGET_FOLDER = r'D:\OneDrive - CT DOO\work CT\40_Тендера и перспектива\_Банат\_Банат. Части частей\Package Compressor Systema\06 Data sheets of equipment 10.10.2025\DATA SHEETS1'
LOG_FILE = 'file_copy_extended_log.txt'

STRICT_PATTERN = re.compile(r'^([A-Z]{3}-\d{3}-[A-Z]{3}-[A-Z]{3}-[A-Z]{3}-\d{6})')
RELAXED_PATTERN = re.compile(r'([A-Z]{3}-\d{3}-[A-Z]{3}-[A-Z]{3}-[A-Z]{3}-\d{6})')

INVALID_FOLDER_CHARS = '<>:"/\\|?*'
FALLBACK_PREFIX = 'UNMATCHED'


def configure_logging(log_path: str) -> None:
    """Сбрасывает обработчики и настраивает логирование в файл."""
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='w',
    )


def collect_files(root: str) -> List[str]:
    """Возвращает список путей ко всем файлам в каталоге-источнике."""
    return [os.path.join(path, file) for path, _, files in os.walk(root) for file in files]


def sanitize_fragment(value: str) -> str:
    """Приводит строку к виду, пригодному для имени папки."""
    stem = Path(value).stem.strip()
    stem = re.sub(r'\s+', ' ', stem)
    result = []
    for char in stem:
        if char in INVALID_FOLDER_CHARS:
            result.append('_')
        elif char.isspace():
            result.append('_')
        else:
            result.append(char)
    sanitized = ''.join(result).strip('_')
    if not sanitized:
        sanitized = 'FILE'
    return sanitized[:80]


def resolve_folder_name(file_name: str) -> Tuple[str, str]:
    """Определяет имя папки и возвращает пару (имя, стратегия)."""
    strict_match = STRICT_PATTERN.match(file_name)
    if strict_match:
        return strict_match.group(1), 'strict'

    relaxed_match = RELAXED_PATTERN.search(file_name)
    if relaxed_match:
        return relaxed_match.group(1), 'relaxed'

    sanitized = sanitize_fragment(file_name)
    return f'{FALLBACK_PREFIX}_{sanitized}', 'fallback'


def group_files_by_folder(files: Iterable[str]) -> Tuple[DefaultDict[str, List[str]], DefaultDict[str, int]]:
    """Группирует файлы по именам будущих папок и считает статистику стратегий."""
    folder_map: DefaultDict[str, List[str]] = defaultdict(list)
    strategy_stats: DefaultDict[str, int] = defaultdict(int)

    for file_path in files:
        file_name = os.path.basename(file_path)
        folder_name, strategy = resolve_folder_name(file_name)
        folder_map[folder_name].append(file_path)
        strategy_stats[strategy] += 1
        logging.info("Файл %s распределён по стратегии %s", file_name, strategy)

    return folder_map, strategy_stats


def copy_grouped_files(folder_map: DefaultDict[str, List[str]]) -> Tuple[int, int]:
    """Создаёт папки, копирует файлы и возвращает статистику (обработано, скопировано)."""
    total_processed = 0
    total_copied = 0

    for folder_name, files in folder_map.items():
        target_path = os.path.join(TARGET_FOLDER, folder_name)
        os.makedirs(target_path, exist_ok=True)
        logging.info('Создана/проверена папка: %s', target_path)

        for file_path in files:
            file_name = os.path.basename(file_path)
            destination = os.path.join(target_path, file_name)
            total_processed += 1

            if os.path.exists(destination):
                logging.info('Файл %s пропущен: уже существует в %s', file_name, target_path)
                continue

            shutil.copy2(file_path, destination)
            total_copied += 1
            logging.info('Файл %s скопирован в %s', file_name, target_path)

    return total_processed, total_copied


def main() -> None:
    """Точка входа для запуска скрипта."""
    configure_logging(LOG_FILE)
    logging.info('Старт обработки. Источник: %s. Приёмник: %s', SOURCE_FOLDER, TARGET_FOLDER)

    file_paths = collect_files(SOURCE_FOLDER)
    logging.info('Найдено %d файлов в источнике.', len(file_paths))

    folder_map, stats = group_files_by_folder(file_paths)
    processed, copied = copy_grouped_files(folder_map)

    total_target_files = sum(len(files) for _, _, files in os.walk(TARGET_FOLDER))

    print(f'Всего файлов в источнике: {len(file_paths)}')
    print(f'Всего обработано файлов: {processed}')
    print(f'Всего скопировано файлов: {copied}')
    print(f'Всего файлов в целевом каталоге: {total_target_files}')

    print('Статистика стратегий распределения:')
    for strategy in ('strict', 'relaxed', 'fallback'):
        print(f' - {strategy}: {stats.get(strategy, 0)}')

    logging.info(
        'Обработка завершена. Обработано %d файлов, скопировано %d, всего в приёмнике %d.',
        processed,
        copied,
        total_target_files,
    )


if __name__ == '__main__':
    main()
