"""Скрипт создаёт 7z-архивы для элементов верхнего уровня выбранного каталога."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import py7zr

LOG_FILE = 'archive_top_level.log'
DEFAULT_ROOT = Path(
    r'D:\OneDrive - CT DOO\work CT\_Помойка\CT-RUM-TRA-251118_a'
)
DEFAULT_OUTPUT = DEFAULT_ROOT  # можно заменить на иной путь или None (тогда используется root)


def configure_logging() -> None:
    """Настраивает логирование в файл и консоль."""
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8'),
            logging.StreamHandler(),
        ],
    )


def generate_archive_path(target: Path, output_dir: Path, taken_names: set[str]) -> Path:
    """Подбирает имя архива с учётом коллизий и уже занятых названий."""
    stem = target.name
    counter = 0

    while True:
        suffix = '' if counter == 0 else f' ({counter})'
        candidate_name = f'{stem}{suffix}.7z'
        candidate_path = output_dir / candidate_name
        if candidate_name not in taken_names and not candidate_path.exists():
            taken_names.add(candidate_name)
            return candidate_path
        counter += 1


def archive_item(target: Path, archive_path: Path) -> None:
    """Создаёт архив для файла или каталога при помощи py7zr."""
    logging.info('Архивируем %s -> %s', target, archive_path)
    with py7zr.SevenZipFile(archive_path, 'w') as archive:
        if target.is_dir():
            archive.writeall(target, arcname=target.name)
        else:
            archive.write(target, arcname=target.name)


def process_directory(root: Path, output_dir: Path) -> None:
    """Проходит первый уровень каталога и архивирует каждый элемент."""
    output_dir.mkdir(parents=True, exist_ok=True)
    taken_names: set[str] = set()
    output_dir_resolved = output_dir.resolve()
    items = sorted(p for p in root.iterdir() if p.resolve() != output_dir_resolved)

    for item in items:
        if item.suffix.lower() == '.7z' and item.is_file():
            logging.info('Пропуск существующего архива %s', item)
            continue
        archive_path = generate_archive_path(item, output_dir, taken_names)
        archive_item(item, archive_path)


def parse_args() -> argparse.Namespace:
    """Парсит аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description='Создать 7z-архивы для всех файлов и папок верхнего уровня указанного каталога.'
    )
    parser.add_argument(
        'root',
        nargs='?',
        type=Path,
        default=DEFAULT_ROOT,
        help=(
            'Каталог, элементы которого требуется архивировать. '
            'Если не указан, используется DEFAULT_ROOT из кода.'
        ),
    )
    parser.add_argument(
        '--output',
        type=Path,
        default=DEFAULT_OUTPUT,
        help=(
            'Каталог для сохранения архивов. По умолчанию DEFAULT_OUTPUT '
            '(если значение None, берётся тот же каталог, что и root).'
        ),
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа приложения."""
    configure_logging()
    args = parse_args()
    root_dir = args.root.expanduser().resolve()
    effective_output = args.output if args.output is not None else root_dir
    output_dir = effective_output.expanduser().resolve()

    if not root_dir.exists() or not root_dir.is_dir():
        raise ValueError(f'Каталог {root_dir} не существует или не является директорией.')

    logging.info('Старт архивации: root=%s, output=%s', root_dir, output_dir)
    process_directory(root_dir, output_dir)
    logging.info('Архивация завершена.')


if __name__ == '__main__':
    main()
