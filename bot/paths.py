#!/usr/bin/env python3
"""
Настройки путей для импорта модулей из разных компонентов
"""

import os
import sys

def setup_paths():
    """
    Настраивает пути для импорта модулей из родительской директории
    """
    # Получаем путь к текущей директории (bot/)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Получаем путь к родительской директории (корень проекта)
    parent_dir = os.path.dirname(current_dir)
    
    # Добавляем родительскую директорию в sys.path
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
        print(f"Добавлен путь для импорта: {parent_dir}")
    
    return parent_dir

def get_project_root():
    """
    Возвращает путь к корню проекта
    """
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_data_file_path(filename):
    """
    Возвращает полный путь к файлу данных в корне проекта
    """
    project_root = get_project_root()
    return os.path.join(project_root, filename) 