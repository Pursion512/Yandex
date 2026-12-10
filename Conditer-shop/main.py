import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt

# Импортируем наши будущие окна
from UI_buyer import BuyerWindow
from UI_seller import SellerWindow
from database import init_db  # Импортируем функцию создания БД


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Симуляция кондитерской")
        self.resize(400, 300)

        # Создаем центральный виджет и вертикальный слой (Layout)
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Заголовок
        title = QLabel("Добро пожаловать в кондитерскую!")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        # Кнопка "Покупатель"
        self.btn_buyer = QPushButton("Войти как Покупатель 🛒")
        self.btn_buyer.setStyleSheet("padding: 10px; font-size: 14px;")
        self.btn_buyer.clicked.connect(self.open_buyer_window)
        layout.addWidget(self.btn_buyer)

        # Кнопка "Продавец"
        self.btn_seller = QPushButton("Войти как Продавец 💼")
        self.btn_seller.setStyleSheet("padding: 10px; font-size: 14px;")
        self.btn_seller.clicked.connect(self.open_seller_window)
        layout.addWidget(self.btn_seller)

        # Переменные для хранения ссылок на окна
        # Это ВАЖНО для мультиоконности!
        self.buyer_window = None
        self.seller_window = None

    def open_buyer_window(self):
        # Если окно еще не создано или было закрыто, создаем новое
        if self.buyer_window is None or not self.buyer_window.isVisible():
            self.buyer_window = BuyerWindow()
            self.buyer_window.show()
        else:
            # Если уже открыто, просто выводим его на передний план
            self.buyer_window.activateWindow()

    def open_seller_window(self):
        if self.seller_window is None or not self.seller_window.isVisible():
            self.seller_window = SellerWindow()
            self.seller_window.show()
        else:
            self.seller_window.activateWindow()


if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)

    # Явно задаем стили для всего приложения, чтобы игнорировать темную тему ОС
    app.setStyleSheet("""
        QMainWindow { 
            background-color: #fafafa; 
        }
        QLabel { 
            color: black; 
        }
        QPushButton { 
            color: black; 
            background-color: #e0e0e0; 
            border: 1px solid #ccc; 
            border-radius: 4px; 
            padding: 5px;
        }
        QPushButton:hover { 
            background-color: #d0d0d0; 
        }
    """)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
