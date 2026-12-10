from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTabWidget, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox, QDialog,
                             QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QFileDialog, QFileDialog, QDialog, QVBoxLayout, QTextEdit, QDialogButtonBox)
from PyQt6.QtCore import Qt
import csv
from database import get_all_products, add_product, update_product, delete_product, get_all_orders, get_order_items


class ProductDialog(QDialog):
    """Диалоговое окно (форма) для добавления или редактирования товара"""

    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить товар" if not product_data else "Редактировать товар")
        self.resize(400, 300)
        self.setStyleSheet("background-color: #fafafa; color: black;")

        self.product_data = product_data
        self.image_path = ""  # Сюда будем сохранять путь к картинке

        layout = QFormLayout(self)

        # Поля ввода
        self.name_input = QLineEdit()
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(1000000)
        self.price_input.setSuffix(" руб.")

        self.qty_input = QSpinBox()
        self.qty_input.setMaximum(10000)

        # Кнопка выбора картинки
        self.btn_image = QPushButton("Выбрать картинку...")
        self.btn_image.clicked.connect(self.select_image)
        self.image_label = QLabel("Файл не выбран")

        layout.addRow("Название:", self.name_input)
        layout.addRow("Цена:", self.price_input)
        layout.addRow("Количество:", self.qty_input)
        layout.addRow("Картинка:", self.btn_image)
        layout.addRow("", self.image_label)

        # Кнопки Сохранить / Отмена
        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_save.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        self.btn_save.clicked.connect(self.save_data)

        self.btn_cancel = QPushButton("Отмена")
        self.btn_cancel.setStyleSheet("background-color: #f44336; color: white; padding: 8px;")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addRow(btn_layout)

        # Если передали данные (редактирование), заполняем поля
        if product_data:
            self.name_input.setText(product_data[1])
            self.price_input.setValue(product_data[2])
            self.qty_input.setValue(product_data[3])
            self.image_path = product_data[4] if product_data[4] else ""
            if self.image_path:
                self.image_label.setText(self.image_path.split('/')[-1])

    def select_image(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Выберите картинку", "images",
                                                   "Image Files (*.png *.jpg *.jpeg *.webp)")
        if file_name:
            # Сохраняем относительный путь для БД
            self.image_path = file_name
            self.image_label.setText(file_name.split('/')[-1])

    def save_data(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название товара!")
            return

        price = self.price_input.value()
        qty = self.qty_input.value()

        # Если картинка не выбрана, даем заглушку
        img = self.image_path if self.image_path else "images/no_image.png"

        if self.product_data:
            # Редактирование
            update_product(self.product_data[0], name, price, qty, img)
        else:
            # Добавление
            add_product(name, price, qty, img)

        self.accept()  # Закрываем диалог с успехом


class SellerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кондитерская - Панель Продавца")
        self.resize(900, 650)
        self.setStyleSheet("background-color: #f5f5f5; color: black;")

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #ccc; background: #f5f5f5; }
            QTabBar::tab { background: #e0e0e0; color: black; padding: 8px 20px; border: 1px solid #ccc; border-bottom: none; }
            QTabBar::tab:selected { background: #f5f5f5; font-weight: bold; }
        """)
        self.setCentralWidget(self.tabs)

        # Вкладка 1: Товары
        self.products_tab = QWidget()
        self.setup_products_ui()
        self.tabs.addTab(self.products_tab, "Управление товарами 📦")

        # Вкладка 2: Заказы
        self.orders_tab = QWidget()
        self.setup_orders_ui()
        self.tabs.addTab(self.orders_tab, "Заказы покупателей 📋")

    def setup_products_ui(self):
        layout = QVBoxLayout(self.products_tab)

        # Верхняя панель с кнопками
        top_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить товар ➕")
        self.btn_add.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px; font-weight: bold;")
        self.btn_add.clicked.connect(self.add_new_product)

        self.btn_edit = QPushButton("Редактировать ✏️")
        self.btn_edit.setStyleSheet("background-color: #2196F3; color: white; padding: 8px; font-weight: bold;")
        self.btn_edit.clicked.connect(self.edit_product)

        self.btn_delete = QPushButton("Удалить 🗑️")
        self.btn_delete.setStyleSheet("background-color: #f44336; color: white; padding: 8px; font-weight: bold;")
        self.btn_delete.clicked.connect(self.delete_selected_product)

        self.btn_refresh = QPushButton("Обновить 🔄")
        self.btn_refresh.clicked.connect(self.load_products)

        top_layout.addWidget(self.btn_add)
        top_layout.addWidget(self.btn_edit)
        top_layout.addWidget(self.btn_delete)
        top_layout.addStretch()
        top_layout.addWidget(self.btn_refresh)
        layout.addLayout(top_layout)

        # Таблица товаров
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels(["ID", "Название", "Цена", "Кол-во", "Картинка"])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.products_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.products_table.setStyleSheet(
            "QTableWidget { background-color: white; color: black; } QHeaderView::section { background-color: #e0e0e0; color: black; }")
        layout.addWidget(self.products_table)

        self.load_products()

    def setup_orders_ui(self):
        layout = QVBoxLayout(self.orders_tab)

        # Верхняя панель с кнопками
        top_layout = QHBoxLayout()

        self.btn_refresh_orders = QPushButton("Обновить заказы 🔄")
        self.btn_refresh_orders.clicked.connect(self.load_orders)

        self.btn_export_csv = QPushButton("Экспорт в CSV 📄")
        self.btn_export_csv.setStyleSheet("background-color: #FF9800; color: white; padding: 8px; font-weight: bold;")
        self.btn_export_csv.clicked.connect(self.export_orders_to_csv)

        top_layout.addWidget(self.btn_refresh_orders)
        top_layout.addWidget(self.btn_export_csv)
        top_layout.addStretch()
        layout.addLayout(top_layout)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels(["ID Заказа", "Покупатель", "Сумма", "Статус", "Дата"])
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.orders_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.orders_table.setStyleSheet(
            "QTableWidget { background-color: white; color: black; } QHeaderView::section { background-color: #e0e0e0; color: black; }")

        # Добавляем обработчик двойного клика по таблице!
        self.orders_table.cellDoubleClicked.connect(self.show_order_details)

        layout.addWidget(self.orders_table)
        self.load_orders()

    def load_products(self):
        self.products_table.setRowCount(0)
        products = get_all_products()
        for row, prod in enumerate(products):
            self.products_table.insertRow(row)
            for col, value in enumerate(prod):
                self.products_table.setItem(row, col, QTableWidgetItem(str(value)))

    def load_orders(self):
        self.orders_table.setRowCount(0)
        orders = get_all_orders()
        for row, order in enumerate(orders):
            self.orders_table.insertRow(row)
            for col, value in enumerate(order):
                self.orders_table.setItem(row, col, QTableWidgetItem(str(value)))

    def add_new_product(self):
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_products()
            QMessageBox.information(self, "Успех", "Товар добавлен!")

    def edit_product(self):
        selected = self.products_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для редактирования!")
            return

        # Достаем данные выбранной строки
        prod_id = int(self.products_table.item(selected, 0).text())
        name = self.products_table.item(selected, 1).text()
        price = float(self.products_table.item(selected, 2).text())
        qty = int(self.products_table.item(selected, 3).text())
        img = self.products_table.item(selected, 4).text()

        product_data = (prod_id, name, price, qty, img)
        dialog = ProductDialog(self, product_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_products()
            QMessageBox.information(self, "Успех", "Товар обновлен!")

    def delete_selected_product(self):
        selected = self.products_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для удаления!")
            return

        prod_id = int(self.products_table.item(selected, 0).text())
        name = self.products_table.item(selected, 1).text()

        reply = QMessageBox.question(self, "Подтверждение",
                                     f"Вы уверены, что хотите удалить '{name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            delete_product(prod_id)
            self.load_products()
            QMessageBox.information(self, "Успех", "Товар удален!")

    def export_orders_to_csv(self):
        """Выгружает таблицу заказов в CSV файл"""
        file_name, _ = QFileDialog.getSaveFileName(self, "Сохранить отчет", "orders_report.csv", "CSV Files (*.csv)")
        if not file_name:
            return

        try:
            # Используем кодировку utf-8-sig, чтобы Excel правильно открыл русские буквы
            with open(file_name, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')  # Точка с запятой для Excel

                # Записываем заголовки
                headers = [self.orders_table.horizontalHeaderItem(i).text() for i in
                           range(self.orders_table.columnCount())]
                writer.writerow(headers)

                # Записываем данные
                for row in range(self.orders_table.rowCount()):
                    row_data = [self.orders_table.item(row, col).text() for col in
                                range(self.orders_table.columnCount())]
                    writer.writerow(row_data)

            QMessageBox.information(self, "Успех", f"Отчет успешно сохранен в файл:\n{file_name}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{e}")

    def show_order_details(self, row, column):
        """Показывает детали заказа при двойном клике на строку"""
        order_id = self.orders_table.item(row, 0).text()
        buyer_name = self.orders_table.item(row, 1).text()

        items = get_order_items(int(order_id))

        if not items:
            QMessageBox.information(self, "Детали заказа", "В этом заказе нет товаров.")
            return

        # Формируем текст чека
        receipt_text = f"Покупатель: {buyer_name}\nЗаказ №{order_id}\n"
        receipt_text += "-" * 30 + "\n"

        for item in items:
            name, qty, price, total = item
            receipt_text += f"{name} | {qty} шт. x {price} руб. = {total} руб.\n"

        receipt_text += "-" * 30 + "\n"
        receipt_text += f"ИТОГО: {self.orders_table.item(row, 2).text()} руб."

        # Создаем всплывающее окно с чеком
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Детали заказа №{order_id}")
        dialog.resize(400, 300)
        dialog.setStyleSheet("background-color: #fafafa; color: black;")

        layout = QVBoxLayout(dialog)
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setText(receipt_text)
        text_edit.setStyleSheet("background-color: white; color: black; font-family: monospace; font-size: 12px;")
        layout.addWidget(text_edit)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        btn_ok = btn_box.button(QDialogButtonBox.StandardButton.Ok)
        btn_ok.setText("Закрыть")
        btn_ok.setStyleSheet("background-color: #2196F3; color: white; padding: 5px 15px;")
        btn_box.accepted.connect(dialog.accept)
        layout.addWidget(btn_box)

        dialog.exec()
