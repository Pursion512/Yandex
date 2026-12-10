import sys
import os

def resource_path(relative_path):
    """Возвращает правильный путь к файлу, работает и в обычном режиме, и в EXE"""
    try:
        # PyInstaller создает временную папку и сохраняет путь в _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)