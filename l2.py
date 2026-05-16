import os
import sys
import hashlib
import re
import random
import subprocess
from collections import Counter
from datetime import datetime, timedelta


def get_md5(file_path):
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        return None

def main():
    while True:
        print("\n" + "="*60)
        print("ЛАБОРАТОРНАЯ РАБОТА №2. ГЛАВНОЕ МЕНЮ:")
        print("1. Анализ частоты встречаемости букв (сравнение с Википедией)")
        print("2. Поиск файлов-дубликатов по контрольным суммам (MD5)")
        print("3. Корректировка имен музыкальных файлов по списку")
        print("4. Поиск времени в файле с помощью Regex (Вариант 2)")
        print("5. Поиск слов (Заглавная латинская буква + 2 или 4 цифры)")
        print("6. Реорганизация файлов (Имитация reorganize.py)")
        print("7. Создание трек-микса альбома (Имитация trackmix.py)")
        print("0. ВЫХОД")
        print("="*60)
        
        choice = input("Выберите номер задачи: ").strip()
        
        if choice == '0':
            print("Выход из программы. Удачи, Михаил!")
            break
            
        elif choice == '1':
            print("\n--- Задание 1. Частотный анализ букв ---")
            file_path = input("Введите путь к текстовому файлу для анализа: ").strip()
            if not os.path.exists(file_path):
                print("Ошибка: Файл не найден!")
                continue
                
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read().lower()
                
                # Фильтруем только буквы (русские и английские)
                letters = [char for char in text if char.isalpha()]
                total_letters = len(letters)
                
                if total_letters == 0:
                    print("В файле нет буквенных символов.")
                    continue
                    
                counter = Counter(letters)
                # Сортировка по убыванию частоты, а при равенстве — по алфавиту
                sorted_letters = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
                
                print(f"\nВсего букв найдено: {total_letters}")
                print(f"{'Буква':<10}{'Кол-во':<10}{'Доля (%)':<10}")
                print("-" * 30)
                for char, count in sorted_letters:
                    percentage = (count / total_letters) * 100
                    print(f"  {char:<8}{count:<10}{percentage:.2f}%")
                
                print("\n💡 Примечание для сравнения с Wikipedia (Letter frequencies):")
                print("Для английского языка топ лидеров обычно: E (12.7%), T (9.1%), A (8.2%), O (7.5%).")
                print("Для русского языка топ лидеров обычно: О (10.9%), Е (8.4%), А (8.0%), И (7.3%).")
                    
            except Exception as e:
                print(f"Ошибка при чтении файла: {e}")
                
        elif choice == '2':
            print("\n--- Задание 2. Поиск дубликатов по MD5 ---")
            dir_path = input("Введите путь к директории для сканирования: ").strip()
            if not os.path.exists(dir_path):
                print("Ошибка: Указанный путь не существует!")
                continue
                
            hashes = {} # Структура {md5_hash: [список_путей_к_файлам]}
            
            print("Сканирование директории и подсчет контрольных сумм...")
            for root, dirs, files in os.walk(dir_path):
                for file in files:
                    full_path = os.path.join(root, file)
                    file_hash = get_md5(full_path)
                    if file_hash:
                        hashes.setdefault(file_hash, []).append(full_path)
            
            # Вывод дубликатов
            duplicates_found = False
            for file_hash, file_list in hashes.items():
                if len(file_list) > 1:
                    duplicates_found = True
                    print(f"\nОбнаружены дубликаты (MD5: {file_hash}):")
                    for path in file_list:
                        print(f"  -> {path}")
                        
            if not duplicates_found:
                print("Дубликаты в заданной директории не найдены.")
                
        elif choice == '3':
            print("\n--- Задание 3. Корректировка имен аудиофайлов ---")
            music_dir = input("Введите путь к папке с музыкой: ").strip()
            list_file = input("Введите путь к файлу со списком песен (txt): ").strip()
            
            if not os.path.exists(music_dir) or not os.path.exists(list_file):
                print("Ошибка: Неверный путь к папке или файлу списка!")
                continue
                
            try:
                # Читаем список треков. Шаблон: "01. Freefall [6:12]" -> извлекаем "Freefall"
                # Регулярка вытаскивает название песни между точкой-пробелом и квадратной скобкой
                track_pattern = re.compile(r'^\d+\.\s+(.+?)\s*\[')
                
                tracks_info = {} # {Очищенное_название: Полная_строка_для_нового_имени}
                with open(list_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        match = track_pattern.search(line)
                        if match:
                            song_title = match.group(1).strip().lower()
                            # Оставляем имя в формате "01. Freefall" без длины трека
                            new_base_name = line.split('[')[0].strip()
                            tracks_info[song_title] = new_base_name

                # Читаем файлы в директории
                audio_files = [f for f in os.listdir(music_dir) if os.path.isfile(os.path.join(music_dir, f))]
                
                print("\nПроцесс переименования:")
                renamed_count = 0
                for filename in audio_files:
                    name_without_ext, ext = os.path.splitext(filename)
                    name_lower = name_without_ext.strip().lower()
                    
                    if name_lower in tracks_info:
                        new_name = f"{tracks_info[name_lower]}{ext}"
                        old_full = os.path.join(music_dir, filename)
                        new_full = os.path.join(music_dir, new_name)
                        
                        os.rename(old_full, new_full)
                        print(f"Переименован: '{filename}' -> '{new_name}'")
                        renamed_count += 1
                
                print(f"Успешно переименовано файлов: {renamed_count}")
            except Exception as e:
                print(f"Произошла ошибка: {e}")
                
        elif choice == '4':
            print("\n--- Задание 4. Поиск времени (Вариант 2) ---")
            file_path = input("Введите имя текстового файла: ").strip()
            if not os.path.exists(file_path):
                print("Ошибка: Файл не найден!")
                continue
                
            # Регулярное выражение для времени формата ЧЧ:ММ:СС (24-часовой формат)
            time_pattern = re.compile(r'\b(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d\b')
            
            try:
                found_any = False
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, 1):
                        for match in time_pattern.finditer(line):
                            found_any = True
                            print(f"Строка {line_num}, позиция {match.start() + 1} : найдено '{match.group()}'")
                if not found_any:
                    print("Подстроки с форматом времени (ЧЧ:ММ:СС) не обнаружены.")
            except Exception as e:
                print(f"Ошибка чтения файла: {e}")
                
        elif choice == '5':
            print("\n--- Задание 5. Поиск слов (Regex) ---")
            user_text = input("Введите текст исследования:\n")
            
            # Регулярка: заглавная A-Z, далее любые буквы, в конце 2 или 4 цифры
            # Используем границы слова \b
            pattern = re.compile(r'\b[A-Z][a-zA-Z]*(?:\d{2}|\d{4})\b')
            matches = pattern.findall(user_text)
            
            if matches:
                print(f"Найденные совпадения: {matches}")
            else:
                print("Совпадений не найдено. Пример валидного слова: Petr93, Service2002")
                
        elif choice == '6':
            print("\n--- Задание 6. Реорганизация файлов (reorganize) ---")
            # Так как мы работаем внутри единого меню, сымитируем параметры командной строки
            source_dir = input("Введите путь к директории --source: ").strip()
            try:
                days_limit = int(input("Введите параметр --days (кол-во дней): "))
                size_limit = int(input("Введите параметр --size (в байтах): "))
            except ValueError:
                print("Ошибка: Параметры дней и размера должны быть целыми числами!")
                continue
                
            if not os.path.exists(source_dir):
                print("Ошибка: Исходная директория не найдена!")
                continue
                
            archive_dir = os.path.join(source_dir, "Archive")
            small_dir = os.path.join(source_dir, "Small")
            
            archive_files = []
            small_files = []
            
            now = datetime.now()
            
            # Обходим только файлы непосредственно в source (без подпапок, чтобы не зациклиться)
            for item in os.listdir(source_dir):
                full_path = os.path.join(source_dir, item)
                if os.path.isfile(full_path):
                    # Проверка по времени изменения
                    mtime = datetime.fromtimestamp(os.path.getmtime(full_path))
                    if (now - mtime).days > days_limit:
                        archive_files.append(full_path)
                        
                    # Проверка по размеру
                    fsize = os.path.getsize(full_path)
                    if fsize < size_limit:
                        small_files.append(full_path)
            
            # Создаем папки и перемещаем только при наличии файлов
            if archive_files:
                os.makedirs(archive_dir, exist_ok=True)
                for f in archive_files:
                    try:
                        os.shadow_move = os.rename(f, os.path.join(archive_dir, os.path.basename(f)))
                    except Exception: pass
                print(f"Создана папка Archive. Перемещено файлов: {len(archive_files)}")
                
            if small_files:
                os.makedirs(small_dir, exist_ok=True)
                for f in small_files:
                    # Файл мог уже уйти в Archive, проверяем существование
                    if os.path.exists(f):
                        try:
                            os.rename(f, os.path.join(small_dir, os.path.basename(f)))
                        except Exception: pass
                print(f"Создана папка Small. Перемещено файлов: {len(small_files)}")
                
            if not archive_files and not small_files:
                print("Нет файлов, удовлетворяющих условиям для реорганизации.")
                
        elif choice == '7':
            print("\n--- Задание 7. Создание трек-микса (trackmix) ---")
            source_dir = input("Введите путь к рабочей директории с mp3 (-s): ").strip()
            if not os.path.exists(source_dir):
                print("Ошибка: Директория не найдена!")
                continue
                
            dest_file = input("Введите путь к выходному файлу (Нажмите Enter для mix.mp3 в source): ").strip()
            if not dest_file:
                dest_file = os.path.join(source_dir, "mix.mp3")
                
            count_input = input("Количество файлов в нарезке (Нажмите Enter, чтобы взять все): ").strip()
            count = int(count_input) if count_input.isdigit() else None
            
            frame_input = input("Секунд на каждый файл (Нажмите Enter для дефолтных 10 сек): ").strip()
            frame_duration = int(frame_input) if frame_input.isdigit() else 10
            
            log_flag = input("Включить лог процесса? (y/n): ").strip().lower() == 'y'
            fade_flag = input("Включить эффекты fade in/out? (y/n): ").strip().lower() == 'y'
            
            # Получаем все mp3 файлы
            mp3_files = [os.path.join(source_dir, f) for f in os.listdir(source_dir) if f.endswith('.mp3')]
            if not mp3_files:
                print("В папке отсутствуют mp3 файлы!")
                continue
                
            if count:
                mp3_files = mp3_files[:count]
                
            temp_fragments = []
            
            print("\nСтарт обработки аудио через FFmpeg...")
            for idx, file in enumerate(mp3_files, 1):
                if log_flag:
                    print(f"--- processing file {idx}: {os.path.basename(file)}")
                
                temp_out = os.path.join(source_dir, f"temp_frag_{idx}.mp3")
                
                # Базовая команда нарезки (вырезаем из центра или начала трека)
                # Извлечем с 10-й секунды, чтобы пропустить возможное тихое интро
                cmd = ['ffmpeg', '-y', '-ss', '00:00:10', '-i', file, '-t', str(frame_duration)]
                
                if fade_flag:
                    # Применяем фильтры аудио: afade (плавное начало и затухание на 1.5 секунды)
                    fade_filter = f"afade=t=in:ss=0:d=1.5,afade=t=out:st={frame_duration - 1.5}:d=1.5"
                    cmd.extend(['-af', fade_filter])
                    
                cmd.append(temp_out)
                
                # Выполняем команду FFmpeg скрыто
                res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if res.returncode == 0:
                    temp_fragments.append(temp_out)
            
            if temp_fragments:
                # Объединяем все полученные фрагменты в один микс
                # Создаем временный файл списка для concat-демультиплексора FFmpeg
                list_txt_path = os.path.join(source_dir, "fragments.txt")
                with open(list_txt_path, 'w', encoding='utf-8') as lf:
                    for frag in temp_fragments:
                        # Экранируем пути для FFmpeg
                        lf.write(f"file '{os.path.abspath(frag)}'\n")
                
                concat_cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', list_txt_path, '-c', 'copy', dest_file]
                res_concat = subprocess.run(concat_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                # Очищаем временные файлы
                os.remove(list_txt_path)
                for frag in temp_fragments:
                    os.remove(frag)
                    
                if res_concat.returncode == 0:
                    print(f"--- done! Микс сохранен: {dest_file}")
                else:
                    print("Ошибка на этапе склеивания фрагментов.")
            else:
                print("Не удалось обработать ни один аудиофрагмент.")
                
        else:
            print("Неверный ввод! Пожалуйста, введите число от 0 до 7.")

if __name__ == "__main__":
    main()
