from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QScrollArea, QGridLayout, QFrame,
                             QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QLineEdit,
                             QProgressBar, QDialog)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from database import get_all_products
from utils import resource_path

from PyQt6.QtCore import QTimer  # Добавь это в импорты сверху, если его нет
from database import create_order  # Добавь в импорт из database


# ... (ProductCard остается без изменений) ...

class PaymentDialog(QDialog):
    """Окно имитации оплаты"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Оплата заказа")
        self.setFixedSize(350, 200)
        self.setStyleSheet("background-color: #fafafa; color: black;")

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Введите ваше имя (для связи):"))
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input)

        self.status_label = QLabel("Нажмите 'Оплатить' для завершения.")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.btn_pay = QPushButton("Оплатить 💳")
        self.btn_pay.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
        self.btn_pay.clicked.connect(self.start_payment)
        layout.addWidget(self.btn_pay)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_progress)
        self.progress_value = 0

    def start_payment(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, введите имя!")
            return

        self.btn_pay.setEnabled(False)
        self.name_input.setEnabled(False)
        self.status_label.setText("Соединение с банком...")
        self.timer.start(50)  # Запускаем таймер (каждые 50 мс)

    def update_progress(self):
        self.progress_value += 5
        self.progress.setValue(self.progress_value)

        if self.progress_value >= 50:
            self.status_label.setText("Обработка платежа...")
        if self.progress_value >= 100:
            self.timer.stop()
            self.status_label.setText("Успешно!")
            self.accept()  # Закрываем окно с успехом


class ProductCard(QFrame):
    def __init__(self, product_id, name, price, quantity, image_path, add_to_cart_callback):
        super().__init__()
        self.product_id = product_id
        self.name = name
        self.price = price
        self.max_quantity = quantity
        self.add_to_cart_callback = add_to_cart_callback

        self.setFrameShape(QFrame.Shape.StyledPanel)
        # Добавили color: black; для QFrame и QLabel
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 10px;
                color: black; 
            }
            QFrame:hover { border: 1px solid #999; }
            QLabel { color: black; background-color: transparent; }
        """)
        self.setFixedSize(220, 300)

        layout = QVBoxLayout(self)

        image_label = QLabel()
        pixmap = QPixmap(resource_path(image_path))
        if not pixmap.isNull():
            image_label.setPixmap(pixmap.scaled(200, 150,
                                                Qt.AspectRatioMode.KeepAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation))
        else:
            image_label.setText("Нет фото")
            image_label.setFixedHeight(150)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(image_label)

        name_label = QLabel(name)
        name_label.setStyleSheet("font-weight: bold; font-size: 14px; color: black;")
        name_label.setWordWrap(True)
        layout.addWidget(name_label)

        layout.addWidget(QLabel(f"Цена: {price} руб.", styleSheet="color: #d32f2f; font-size: 14px;"))
        layout.addWidget(QLabel(f"В наличии: {quantity} шт.", styleSheet="color: #666; font-size: 12px;"))
        layout.addStretch()

        # У кнопки задаем белый текст, так как фон зеленый (так и должно быть)
        btn_add = QPushButton("В корзину 🛒")
        btn_add.setStyleSheet(
            "background-color: #4CAF50; color: white; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_add.clicked.connect(self.on_add_clicked)
        layout.addWidget(btn_add)

    def on_add_clicked(self):
        self.add_to_cart_callback(self.product_id, self.name, self.price, self.max_quantity)


class BuyerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кондитерская - Покупатель")
        self.resize(850, 650)
        # Задаем цвет текста для всего окна
        self.setStyleSheet("background-color: #f5f5f5; color: black;")

        self.cart = {}

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #ccc; background: #f5f5f5; }
            QTabBar::tab { background: #e0e0e0; color: black; padding: 8px 20px; border: 1px solid #ccc; border-bottom: none; }
            QTabBar::tab:selected { background: #f5f5f5; font-weight: bold; }
        """)
        self.setCentralWidget(self.tabs)

        self.catalog_tab = QWidget()
        self.setup_catalog_ui()
        self.tabs.addTab(self.catalog_tab, "Каталог десертов 🍰")

        self.cart_tab = QWidget()
        self.setup_cart_ui()
        self.tabs.addTab(self.cart_tab, "Корзина 🛒")

    def setup_catalog_ui(self):
        layout = QVBoxLayout(self.catalog_tab)

        title = QLabel("Наши десерты")
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin: 10px; color: black;")
        layout.addWidget(title)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("border: none; background-color: #f5f5f5;")

        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background-color: #f5f5f5;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(20)

        scroll_area.setWidget(self.grid_widget)
        layout.addWidget(scroll_area)

        self.load_products()

    def setup_cart_ui(self):
        layout = QVBoxLayout(self.cart_tab)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Товар", "Цена", "Кол-во", "Сумма"])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Явные стили для таблицы, чтобы фон был белым, а текст черным
        self.cart_table.setStyleSheet("""
            QTableWidget { 
                background-color: white; 
                color: black; 
                gridline-color: #ccc;
            }
            QHeaderView::section { 
                background-color: #e0e0e0; 
                color: black; 
                font-weight: bold; 
                padding: 4px;
                border: 1px solid #ccc;
            }
        """)
        layout.addWidget(self.cart_table)

        bottom_layout = QHBoxLayout()
        self.total_label = QLabel("Итого: 0.00 руб.")
        self.total_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #d32f2f; background: transparent;")

        self.btn_checkout = QPushButton("Оплатить 💳")
        self.btn_checkout.setStyleSheet(
            "background-color: #2196F3; color: white; padding: 10px 20px; font-size: 16px; border-radius: 5px; font-weight: bold;")
        self.btn_checkout.clicked.connect(self.checkout)

        bottom_layout.addWidget(self.total_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.btn_checkout)

        layout.addLayout(bottom_layout)

    def load_products(self):
        products = get_all_products()

        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)

        if not products:
            self.grid_layout.addWidget(QLabel("Каталог пуст.", styleSheet="color: black;"), 0, 0)
            return

        row, col = 0, 0
        for prod in products:
            prod_id, name, price, qty, img_path = prod
            card = ProductCard(prod_id, name, price, qty, img_path, self.add_to_cart)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

    def add_to_cart(self, product_id, name, price, max_qty):
        if product_id in self.cart:
            if self.cart[product_id]['qty'] < max_qty:
                self.cart[product_id]['qty'] += 1
            else:
                QMessageBox.warning(self, "Ошибка", f"На складе больше нет товара '{name}'!")
                return
        else:
            self.cart[product_id] = {'name': name, 'price': price, 'qty': 1}

        self.update_cart_ui()
        QMessageBox.information(self, "Успех", f"'{name}' добавлен в корзину!")

    def update_cart_ui(self):
        self.cart_table.setRowCount(0)
        total_sum = 0.0

        for row, (prod_id, data) in enumerate(self.cart.items()):
            self.cart_table.insertRow(row)
            item_sum = data['price'] * data['qty']
            total_sum += item_sum

            self.cart_table.setItem(row, 0, QTableWidgetItem(data['name']))
            self.cart_table.setItem(row, 1, QTableWidgetItem(f"{data['price']} руб."))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(data['qty'])))
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"{item_sum} руб."))

        self.total_label.setText(f"Итого: {total_sum:.2f} руб.")

    def checkout(self):
        if not self.cart:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста!")
            return

        # Открываем окно оплаты
        dialog = PaymentDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            buyer_name = dialog.name_input.text().strip()

            # Записываем заказ в БД
            success, result = create_order(buyer_name, self.cart)

            if success:
                # Очищаем корзину
                self.cart.clear()
                self.update_cart_ui()

                # Обновляем каталог (чтобы кол-во товаров на складе уменьшилось на экране)
                self.load_products()

                # Показываем сообщение с контактами продавца
                QMessageBox.information(
                    self, "Заказ оформлен!",
                    f"Заказ №{result} успешно оплачен!\n\n"
                    "Для уточнения деталей доставки свяжитесь с продавцом:\n"
                    "📧 Email: seller@sweetshop.ru\n"
                    "✈️ Telegram: @sweet_shop_manager"
                )
            else:
                QMessageBox.critical(self, "Ошибка", f"Не удалось создать заказ:\n{result}")
