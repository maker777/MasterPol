import sys
import sqlite3
import math
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class Database:
    def __init__(self):
        try:
            self.conn = sqlite3.connect('company.db')
            self.create_tables()
            self.import_initial_data()
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", 
                               f"Не удалось подключиться к базе данных:\n{str(e)}")
            raise
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Таблица партнеров
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS partners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                name TEXT NOT NULL UNIQUE,
                director TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                inn TEXT NOT NULL UNIQUE,
                rating INTEGER NOT NULL CHECK(rating >= 0)
            )
        ''')
        
        # Таблица типов продукции
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS product_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_type TEXT NOT NULL UNIQUE,
                coefficient REAL NOT NULL
            )
        ''')
        
        # Таблица материалов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_type TEXT NOT NULL UNIQUE,
                defect_percent REAL NOT NULL
            )
        ''')
        
        # Таблица продукции
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_type TEXT NOT NULL,
                name TEXT NOT NULL UNIQUE,
                article TEXT NOT NULL UNIQUE,
                min_price REAL NOT NULL
            )
        ''')
        
        # Таблица продаж
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                partner_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                sale_date TEXT NOT NULL,
                FOREIGN KEY (partner_name) REFERENCES partners (name),
                FOREIGN KEY (product_name) REFERENCES products (name)
            )
        ''')
        
        self.conn.commit()
    
    def import_initial_data(self):
        try:
            cursor = self.conn.cursor()
            
            # Проверяем, есть ли уже данные
            cursor.execute("SELECT COUNT(*) FROM partners")
            if cursor.fetchone()[0] > 0:
                return
            
            # Партнеры
            partners_data = [
                ('ЗАО', 'База Строитель', 'Иванова Александра Ивановна', 
                 'aleksandraivanova@ml.ru', '493 123 45 67', 
                 '652050, Кемеровская область, город Юрга, ул. Лесная, 15', 
                 '2222455179', 7),
                ('ООО', 'Паркет 29', 'Петров Василий Петрович', 
                 'vppetrov@vl.ru', '987 123 56 78', 
                 '164500, Архангельская область, город Северодвинск, ул. Строителей, 18', 
                 '3333888520', 7),
                ('ПАО', 'Стройсервис', 'Соловьев Андрей Николаевич', 
                 'ansolovev@st.ru', '812 223 32 00', 
                 '188910, Ленинградская область, город Приморск, ул. Парковая, 21', 
                 '4440391035', 7),
                ('ОАО', 'Ремонт и отделка', 'Воробьева Екатерина Валерьевна', 
                 'ekaterina.vorobeva@ml.ru', '444 222 33 11', 
                 '143960, Московская область, город Реутов, ул. Свободы, 51', 
                 '1111520857', 5),
                ('ЗАО', 'МонтажПро', 'Степанов Степан Сергеевич', 
                 'stepanov@stepan.ru', '912 888 33 33', 
                 '309500, Белгородская область, город Старый Оскол, ул. Рабочая, 122', 
                 '5552431140', 10)
            ]
            
            for partner in partners_data:
                cursor.execute('''
                    INSERT OR IGNORE INTO partners 
                    (type, name, director, email, phone, address, inn, rating)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', partner)
            
            # Типы продукции
            product_types = [
                ('Ламинат', 2.35),
                ('Массивная доска', 5.15),
                ('Паркетная доска', 4.34),
                ('Пробковое покрытие', 1.5)
            ]
            
            for pt in product_types:
                cursor.execute('''
                    INSERT OR IGNORE INTO product_types (product_type, coefficient)
                    VALUES (?, ?)
                ''', pt)
            
            # Типы материалов
            material_types = [
                ('Тип материала 1', 0.001),
                ('Тип материала 2', 0.0095),
                ('Тип материала 3', 0.0028),
                ('Тип материала 4', 0.0055),
                ('Тип материала 5', 0.0034)
            ]
            
            for mt in material_types:
                cursor.execute('''
                    INSERT OR IGNORE INTO materials (material_type, defect_percent)
                    VALUES (?, ?)
                ''', mt)
            
            # Продукция
            products_data = [
                ('Паркетная доска', 'Паркетная доска Ясень темный однополосная 14 мм', 
                 '8758385', 4456.9),
                ('Паркетная доска', 'Инженерная доска Дуб Французская елка однополосная 12 мм', 
                 '8858958', 7330.99),
                ('Ламинат', 'Ламинат Дуб дымчато-белый 33 класс 12 мм', 
                 '7750282', 1799.33),
                ('Ламинат', 'Ламинат Дуб серый 32 класс 8 мм с фаской', 
                 '7028748', 3890.41),
                ('Пробковое покрытие', 'Пробковое напольное клеевое покрытие 32 класс 4 мм', 
                 '5012543', 5450.59)
            ]
            
            for product in products_data:
                cursor.execute('''
                    INSERT OR IGNORE INTO products (product_type, name, article, min_price)
                    VALUES (?, ?, ?, ?)
                ''', product)
            
            # Продажи
            sales_data = [
                ('Паркетная доска Ясень темный однополосная 14 мм', 'База Строитель', 15500, '2023-03-23 00:00:00'),
                ('Ламинат Дуб дымчато-белый 33 класс 12 мм', 'База Строитель', 12350, '2023-12-18 00:00:00'),
                ('Ламинат Дуб серый 32 класс 8 мм с фаской', 'База Строитель', 37400, '2024-06-07 00:00:00'),
                ('Инженерная доска Дуб Французская елка однополосная 12 мм', 'Паркет 29', 35000, '2022-12-02 00:00:00'),
                ('Пробковое напольное клеевое покрытие 32 класс 4 мм', 'Паркет 29', 1250, '2023-05-17 00:00:00'),
                ('Ламинат Дуб дымчато-белый 33 класс 12 мм', 'Паркет 29', 1000, '2024-06-07 00:00:00'),
                ('Паркетная доска Ясень темный однополосная 14 мм', 'Паркет 29', 7550, '2024-07-01 00:00:00'),
                ('Паркетная доска Ясень темный однополосная 14 мм', 'Стройсервис', 7250, '2023-01-22 00:00:00'),
                ('Инженерная доска Дуб Французская елка однополосная 12 мм', 'Стройсервис', 2500, '2024-07-05 00:00:00'),
                ('Ламинат Дуб серый 32 класс 8 мм с фаской', 'Ремонт и отделка', 59050, '2023-03-20 00:00:00'),
                ('Ламинат Дуб дымчато-белый 33 класс 12 мм', 'Ремонт и отделка', 37200, '2024-03-12 00:00:00'),
                ('Пробковое напольное клеевое покрытие 32 класс 4 мм', 'Ремонт и отделка', 4500, '2024-05-14 00:00:00'),
                ('Ламинат Дуб дымчато-белый 33 класс 12 мм', 'МонтажПро', 50000, '2023-09-19 00:00:00'),
                ('Ламинат Дуб серый 32 класс 8 мм с фаской', 'МонтажПро', 670000, '2023-11-10 00:00:00'),
                ('Паркетная доска Ясень темный однополосная 14 мм', 'МонтажПро', 35000, '2024-04-15 00:00:00'),
                ('Инженерная доска Дуб Французская елка однополосная 12 мм', 'МонтажПро', 25000, '2024-06-12 00:00:00')
            ]
            
            for sale in sales_data:
                cursor.execute('''
                    INSERT OR IGNORE INTO sales (product_name, partner_name, quantity, sale_date)
                    VALUES (?, ?, ?, ?)
                ''', sale)
            
            self.conn.commit()
            
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка импорта данных", 
                               f"Не удалось импортировать начальные данные:\n{str(e)}")
    
    def get_all_partners(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM partners ORDER BY name")
            return cursor.fetchall()
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", 
                               f"Не удалось получить данные партнеров:\n{str(e)}")
            return []
    
    def get_partner_by_name(self, name):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM partners WHERE name = ?", (name,))
            return cursor.fetchone()
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", 
                               f"Не удалось получить данные партнера:\n{str(e)}")
            return None
    
    def add_partner(self, partner_data):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO partners 
                (type, name, director, email, phone, address, inn, rating)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', partner_data)
            self.conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                if "partners.name" in str(e):
                    raise ValueError("Партнер с таким наименованием уже существует")
                elif "partners.inn" in str(e):
                    raise ValueError("Партнер с таким ИНН уже существует")
            raise ValueError(f"Ошибка базы данных: {str(e)}")
        except Exception as e:
            raise ValueError(f"Ошибка при добавлении: {str(e)}")
    
    def update_partner(self, old_name, partner_data):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE partners SET 
                type = ?, name = ?, director = ?, email = ?, 
                phone = ?, address = ?, inn = ?, rating = ?
                WHERE name = ?
            ''', (*partner_data, old_name))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                if "partners.name" in str(e):
                    raise ValueError("Партнер с таким наименованием уже существует")
                elif "partners.inn" in str(e):
                    raise ValueError("Партнер с таким ИНН уже существует")
            raise ValueError(f"Ошибка базы данных: {str(e)}")
        except Exception as e:
            raise ValueError(f"Ошибка при обновлении: {str(e)}")
    
    def delete_partner(self, name):
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM partners WHERE name = ?", (name,))
            self.conn.commit()
        except sqlite3.Error as e:
            raise ValueError(f"Не удалось удалить партнера: {str(e)}")
    
    def get_partner_sales(self, partner_name):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT product_name, quantity, sale_date 
                FROM sales 
                WHERE partner_name = ? 
                ORDER BY sale_date DESC
            ''', (partner_name,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", 
                               f"Не удалось получить историю продаж:\n{str(e)}")
            return []
    
    def calculate_total_sales(self, partner_name):
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT SUM(quantity) 
                FROM sales 
                WHERE partner_name = ?
            ''', (partner_name,))
            result = cursor.fetchone()[0]
            return result if result else 0
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", 
                               f"Не удалось рассчитать общие продажи:\n{str(e)}")
            return 0
    
    def get_discount_percentage(self, total_sales):
        if total_sales < 10000:
            return 0
        elif total_sales < 50000:
            return 5
        elif total_sales < 300000:
            return 10
        else:
            return 15
    
    def calculate_material_required(self, product_type_id, material_type_id, 
                                   quantity, param1, param2):
        """
        Расчет количества материала с учетом брака.
        
        Args:
            product_type_id: ID типа продукции (целое)
            material_type_id: ID типа материала (целое)
            quantity: количество продукции (целое)
            param1: первый параметр продукции (вещественное положительное)
            param2: второй параметр продукции (вещественное положительное)
        
        Returns:
            dict: словарь с результатами расчета или None при ошибке
        """
        try:
            cursor = self.conn.cursor()
            
            # Получаем коэффициент типа продукции
            cursor.execute(
                "SELECT coefficient, product_type FROM product_types WHERE id = ?", 
                (product_type_id,)
            )
            product_result = cursor.fetchone()
            if not product_result:
                return None
            
            product_coeff, product_type_name = product_result
            
            # Получаем процент брака материала
            cursor.execute(
                "SELECT defect_percent, material_type FROM materials WHERE id = ?", 
                (material_type_id,)
            )
            material_result = cursor.fetchone()
            if not material_result:
                return None
            
            material_defect, material_type_name = material_result
            
            # Проверяем входные параметры
            if (quantity <= 0 or param1 <= 0 or param2 <= 0 or 
                product_coeff <= 0 or material_defect < 0):
                return None
            
            # Расчет материала на одну единицу продукции
            material_per_unit = param1 * param2 * product_coeff
            
            # Общее количество материала без учета брака
            total_material = material_per_unit * quantity
            
            # Учет брака материала
            if material_defect >= 1:
                return None
            
            # Увеличиваем количество материала с учетом брака
            total_with_defect = total_material / (1 - material_defect)
            
            # Округляем вверх до целого числа
            required_material = math.ceil(total_with_defect)
            
            # Возвращаем полную информацию для отчета
            return {
                'product_type': product_type_name,
                'material_type': material_type_name,
                'product_coefficient': product_coeff,
                'defect_percent': material_defect,
                'quantity': quantity,
                'param1': param1,
                'param2': param2,
                'material_per_unit': material_per_unit,
                'material_without_defect': total_material,
                'material_with_defect': total_with_defect,
                'required_material': required_material,
                'defect_amount': total_with_defect - total_material
            }
            
        except Exception as e:
            print(f"Ошибка при расчете материала: {e}")
            return None
    
    def get_partner_types(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT DISTINCT type FROM partners ORDER BY type")
            return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error:
            return []


class PartnersWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        try:
            self.db = Database()
            self.init_ui()
            self.load_partners()
        except Exception as e:
            QMessageBox.critical(None, "Ошибка инициализации", 
                               f"Не удалось запустить приложение:\n{str(e)}")
            sys.exit(1)
    
    def init_ui(self):
        self.setWindowTitle("Управление партнерами")
        self.setGeometry(100, 100, 1200, 700)
        
        # Устанавливаем иконку окна
        if os.path.exists("logo.png"):
            self.setWindowIcon(QIcon("logo.png"))
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }
            QWidget {
                font-family: 'Segoe UI';
                font-size: 11pt;
            }
            QPushButton {
                background-color: #67BA80;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5AA870;
            }
            QPushButton:pressed {
                background-color: #4D9760;
            }
            QTableWidget {
                gridline-color: #E0E0E0;
                border: 1px solid #E0E0E0;
            }
            QHeaderView::section {
                background-color: #F4E8D3;
                padding: 8px;
                border: 1px solid #E0E0E0;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                padding: 6px;
                border: 1px solid #CCCCCC;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {
                border-color: #67BA80;
            }
        """)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок с логотипом
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Логотип
        logo_label = QLabel()
        if os.path.exists("logo.png"):
            pixmap = QPixmap("logo.png")
            logo_label.setPixmap(pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        header_layout.addWidget(logo_label)
        
        # Заголовок
        title_label = QLabel("Управление партнерами")
        title_label.setStyleSheet("""
            font-size: 24pt;
            font-weight: bold;
            color: #333333;
        """)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        main_layout.addWidget(header_widget)
        
        # Панель кнопок
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.add_button = QPushButton("+ Добавить партнера")
        self.add_button.clicked.connect(self.add_partner)
        button_layout.addWidget(self.add_button)
        
        self.refresh_button = QPushButton("Обновить")
        self.refresh_button.clicked.connect(self.load_partners)
        button_layout.addWidget(self.refresh_button)
        
        self.calc_button = QPushButton("Калькулятор материала")
        self.calc_button.clicked.connect(self.open_calculator)
        button_layout.addWidget(self.calc_button)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        # Таблица партнеров
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Тип", "Наименование", "Директор", "Email", 
            "Телефон", "Адрес", "ИНН", "Рейтинг", "Скидка"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_partner)
        
        main_layout.addWidget(self.table)
        
        # Статус бар
        self.statusBar().showMessage("Готово")
    
    def load_partners(self):
        try:
            partners = self.db.get_all_partners()
            self.table.setRowCount(len(partners))
            
            for row, partner in enumerate(partners):
                # Рассчитываем скидку
                total_sales = self.db.calculate_total_sales(partner[2])
                discount = self.db.get_discount_percentage(total_sales)
                
                # Заполняем таблицу
                for col in range(8):
                    item = QTableWidgetItem(str(partner[col + 1]))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.table.setItem(row, col, item)
                
                # Скидка
                discount_item = QTableWidgetItem(f"{discount}%")
                discount_item.setTextAlignment(Qt.AlignCenter)
                if discount > 0:
                    discount_item.setForeground(QColor("#67BA80"))
                    discount_item.setFont(QFont("Segoe UI", 11, QFont.Bold))
                self.table.setItem(row, 8, discount_item)
            
            self.table.resizeColumnsToContents()
            self.statusBar().showMessage(f"Загружено {len(partners)} партнеров")
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить партнеров:\n{str(e)}")
    
    def add_partner(self):
        try:
            dialog = PartnerEditDialog(self.db, self)
            if dialog.exec_() == QDialog.Accepted:
                self.load_partners()
                self.statusBar().showMessage("Партнер успешно добавлен")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить партнера:\n{str(e)}")
    
    def edit_partner(self, index):
        try:
            row = index.row()
            partner_name = self.table.item(row, 1).text()
            
            dialog = PartnerEditDialog(self.db, self, partner_name)
            if dialog.exec_() == QDialog.Accepted:
                self.load_partners()
                self.statusBar().showMessage("Данные партнера обновлены")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось редактировать партнера:\n{str(e)}")
    
    def open_calculator(self):
        try:
            dialog = MaterialCalculatorDialog(self.db, self)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть калькулятор:\n{str(e)}")


class PartnerEditDialog(QDialog):
    def __init__(self, db, parent=None, partner_name=None):
        super().__init__(parent)
        self.db = db
        self.partner_name = partner_name
        self.is_edit_mode = partner_name is not None
        self.init_ui()
        self.setWindowModality(Qt.ApplicationModal)
        
        if os.path.exists("logo.png"):
            self.setWindowIcon(QIcon("logo.png"))
    
    def init_ui(self):
        self.setWindowTitle("Редактирование партнера" if self.is_edit_mode else "Добавление партнера")
        self.setGeometry(150, 150, 600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок с логотипом
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        if os.path.exists("logo.png"):
            logo_label = QLabel()
            pixmap = QPixmap("logo.png")
            logo_label.setPixmap(pixmap.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            header_layout.addWidget(logo_label)
        
        title_label = QLabel(self.windowTitle())
        title_label.setStyleSheet("font-size: 16pt; font-weight: bold;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        layout.addWidget(header_widget)
        
        # Форма
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(10)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["ЗАО", "ООО", "ПАО", "ОАО"])
        form_layout.addRow("Тип партнера:", self.type_combo)
        
        self.name_edit = QLineEdit()
        self.name_edit.setMaxLength(100)
        form_layout.addRow("Наименование*:", self.name_edit)
        
        self.director_edit = QLineEdit()
        form_layout.addRow("ФИО директора*:", self.director_edit)
        
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("example@domain.com")
        form_layout.addRow("Email*:", self.email_edit)
        
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("123 456 78 90")
        form_layout.addRow("Телефон*:", self.phone_edit)
        
        self.address_edit = QTextEdit()
        self.address_edit.setMaximumHeight(80)
        form_layout.addRow("Адрес*:", self.address_edit)
        
        self.inn_edit = QLineEdit()
        self.inn_edit.setMaxLength(10)
        self.inn_edit.setPlaceholderText("10 цифр")
        form_layout.addRow("ИНН*:", self.inn_edit)
        
        self.rating_spin = QSpinBox()
        self.rating_spin.setRange(0, 10)
        self.rating_spin.setValue(5)
        form_layout.addRow("Рейтинг:", self.rating_spin)
        
        layout.addWidget(form_widget)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_partner)
        button_layout.addWidget(self.save_button)
        
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        if self.is_edit_mode:
            self.sales_button = QPushButton("История продаж")
            self.sales_button.clicked.connect(self.show_sales_history)
            button_layout.addWidget(self.sales_button)
            
            self.delete_button = QPushButton("Удалить")
            self.delete_button.setStyleSheet("background-color: #E74C3C;")
            self.delete_button.clicked.connect(self.delete_partner)
            button_layout.addWidget(self.delete_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        if self.is_edit_mode:
            self.load_partner_data()
    
    def load_partner_data(self):
        try:
            partner = self.db.get_partner_by_name(self.partner_name)
            if partner:
                self.type_combo.setCurrentText(partner[1])
                self.name_edit.setText(partner[2])
                self.director_edit.setText(partner[3])
                self.email_edit.setText(partner[4])
                self.phone_edit.setText(partner[5])
                self.address_edit.setText(partner[6])
                self.inn_edit.setText(partner[7])
                self.rating_spin.setValue(partner[8])
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные партнера:\n{str(e)}")
    
    def validate_input(self):
        errors = []
        
        if not self.name_edit.text().strip():
            errors.append("Необходимо указать наименование партнера")
        
        if not self.director_edit.text().strip():
            errors.append("Необходимо указать ФИО директора")
        
        email = self.email_edit.text().strip()
        if not email or '@' not in email or '.' not in email:
            errors.append("Необходимо указать корректный email")
        
        if not self.phone_edit.text().strip():
            errors.append("Необходимо указать телефон")
        
        if not self.address_edit.toPlainText().strip():
            errors.append("Необходимо указать адрес")
        
        inn = self.inn_edit.text().strip()
        if not inn.isdigit() or len(inn) != 10:
            errors.append("ИНН должен состоять из 10 цифр")
        
        return errors
    
    def save_partner(self):
        errors = self.validate_input()
        if errors:
            QMessageBox.warning(self, "Ошибка валидации", "\n".join(errors))
            return
        
        partner_data = (
            self.type_combo.currentText(),
            self.name_edit.text().strip(),
            self.director_edit.text().strip(),
            self.email_edit.text().strip(),
            self.phone_edit.text().strip(),
            self.address_edit.toPlainText().strip(),
            self.inn_edit.text().strip(),
            self.rating_spin.value()
        )
        
        try:
            if self.is_edit_mode:
                self.db.update_partner(self.partner_name, partner_data)
                QMessageBox.information(self, "Успех", "Данные партнера обновлены")
            else:
                self.db.add_partner(partner_data)
                QMessageBox.information(self, "Успех", "Партнер успешно добавлен")
            
            self.accept()
            
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Неизвестная ошибка: {str(e)}")
    
    def delete_partner(self):
        reply = QMessageBox.question(
            self, "Подтверждение удаления",
            f"Вы уверены, что хотите удалить партнера '{self.partner_name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_partner(self.partner_name)
                QMessageBox.information(self, "Успех", "Партнер удален")
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить партнера:\n{str(e)}")
    
    def show_sales_history(self):
        try:
            dialog = SalesHistoryDialog(self.db, self.partner_name, self)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть историю продаж:\n{str(e)}")


class SalesHistoryDialog(QDialog):
    def __init__(self, db, partner_name, parent=None):
        super().__init__(parent)
        self.db = db
        self.partner_name = partner_name
        self.init_ui()
        self.load_sales_data()
        
        if os.path.exists("logo.png"):
            self.setWindowIcon(QIcon("logo.png"))
    
    def init_ui(self):
        self.setWindowTitle(f"История продаж: {self.partner_name}")
        self.setGeometry(200, 200, 800, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок с логотипом
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        if os.path.exists("logo.png"):
            logo_label = QLabel()
            pixmap = QPixmap("logo.png")
            logo_label.setPixmap(pixmap.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            header_layout.addWidget(logo_label)
        
        info_label = QLabel(f"Партнер: {self.partner_name}")
        info_label.setStyleSheet("font-size: 14pt; font-weight: bold;")
        header_layout.addWidget(info_label)
        header_layout.addStretch()
        
        layout.addWidget(header_widget)
        
        # Статистика
        try:
            total_sales = self.db.calculate_total_sales(self.partner_name)
            discount = self.db.get_discount_percentage(total_sales)
            
            stats_text = f"Общее количество продаж: {total_sales:,} ед. | Скидка: {discount}%"
            stats_label = QLabel(stats_text)
            stats_label.setStyleSheet("font-size: 12pt; color: #67BA80; padding: 5px;")
            stats_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(stats_label)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить статистику:\n{str(e)}")
        
        # Таблица продаж
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Продукция", "Количество", "Дата продажи", "Сумма"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        layout.addWidget(self.table)
        
        # Кнопка закрытия
        close_button = QPushButton("Закрыть")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)
    
    def load_sales_data(self):
        try:
            sales = self.db.get_partner_sales(self.partner_name)
            self.table.setRowCount(len(sales))
            
            total_amount = 0
            
            for row, sale in enumerate(sales):
                product_name, quantity, sale_date = sale
                
                # Получаем информацию о продукте для расчета суммы
                cursor = self.db.conn.cursor()
                cursor.execute(
                    "SELECT min_price FROM products WHERE name = ?", 
                    (product_name,)
                )
                result = cursor.fetchone()
                min_price = result[0] if result else 0
                amount = quantity * min_price
                total_amount += amount
                
                # Заполняем таблицу
                product_item = QTableWidgetItem(product_name)
                product_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.table.setItem(row, 0, product_item)
                
                quantity_item = QTableWidgetItem(f"{quantity:,}")
                quantity_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(row, 1, quantity_item)
                
                # Форматируем дату
                try:
                    date_obj = datetime.strptime(sale_date, "%Y-%m-%d %H:%M:%S")
                    formatted_date = date_obj.strftime("%d.%m.%Y")
                except:
                    formatted_date = sale_date
                
                date_item = QTableWidgetItem(formatted_date)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, 2, date_item)
                
                amount_item = QTableWidgetItem(f"{amount:,.2f} ₽")
                amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(row, 3, amount_item)
            
            # Добавляем итоговую строку
            self.table.setRowCount(len(sales) + 1)
            total_row = len(sales)
            
            total_label = QTableWidgetItem("ИТОГО:")
            total_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
            self.table.setItem(total_row, 0, total_label)
            
            total_quantity = sum(sale[1] for sale in sales)
            total_quantity_item = QTableWidgetItem(f"{total_quantity:,}")
            total_quantity_item.setFont(QFont("Segoe UI", 11, QFont.Bold))
            total_quantity_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(total_row, 1, total_quantity_item)
            
            total_amount_item = QTableWidgetItem(f"{total_amount:,.2f} ₽")
            total_amount_item.setFont(QFont("Segoe UI", 11, QFont.Bold))
            total_amount_item.setForeground(QColor("#67BA80"))
            total_amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(total_row, 3, total_amount_item)
            
            self.table.resizeColumnsToContents()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю продаж:\n{str(e)}")


class MaterialCalculatorDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.calculation_result = None
        self.init_ui()
        
        if os.path.exists("logo.png"):
            self.setWindowIcon(QIcon("logo.png"))
    
    def init_ui(self):
        self.setWindowTitle("Калькулятор материала")
        self.setGeometry(200, 200, 500, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок с логотипом
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        if os.path.exists("logo.png"):
            logo_label = QLabel()
            pixmap = QPixmap("logo.png")
            logo_label.setPixmap(pixmap.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            header_layout.addWidget(logo_label)
        
        title_label = QLabel("Расчет необходимого материала")
        title_label.setStyleSheet("font-size: 16pt; font-weight: bold;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        layout.addWidget(header_widget)
        
        # Форма
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(10)
        
        self.product_type_combo = QComboBox()
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT id, product_type FROM product_types ORDER BY id")
            for row in cursor.fetchall():
                self.product_type_combo.addItem(row[1], row[0])
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить типы продукции:\n{str(e)}")
        form_layout.addRow("Тип продукции*:", self.product_type_combo)
        
        self.material_type_combo = QComboBox()
        try:
            cursor.execute("SELECT id, material_type FROM materials ORDER BY id")
            for row in cursor.fetchall():
                self.material_type_combo.addItem(row[1], row[0])
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить типы материалов:\n{str(e)}")
        form_layout.addRow("Тип материала*:", self.material_type_combo)
        
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 1000000)
        self.quantity_spin.setValue(100)
        form_layout.addRow("Количество продукции*:", self.quantity_spin)
        
        self.param1_spin = QDoubleSpinBox()
        self.param1_spin.setRange(0.1, 1000)
        self.param1_spin.setValue(1.0)
        self.param1_spin.setDecimals(2)
        form_layout.addRow("Параметр 1 (м)*:", self.param1_spin)
        
        self.param2_spin = QDoubleSpinBox()
        self.param2_spin.setRange(0.1, 1000)
        self.param2_spin.setValue(1.0)
        self.param2_spin.setDecimals(2)
        form_layout.addRow("Параметр 2 (м)*:", self.param2_spin)
        
        layout.addWidget(form_widget)
        
        # Кнопки расчета
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.calc_button = QPushButton("Рассчитать")
        self.calc_button.clicked.connect(self.calculate_material)
        button_layout.addWidget(self.calc_button)
        
        self.pdf_button = QPushButton("Сохранить в PDF")
        self.pdf_button.clicked.connect(self.save_to_pdf)
        self.pdf_button.setEnabled(False)
        button_layout.addWidget(self.pdf_button)
        
        layout.addLayout(button_layout)
        
        # Результат
        self.result_label = QLabel("")
        self.result_label.setStyleSheet("""
            font-size: 12pt;
            padding: 15px;
            background-color: #F4E8D3;
            border-radius: 5px;
            min-height: 100px;
        """)
        self.result_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)
        
        # Кнопка закрытия
        close_button = QPushButton("Закрыть")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)
    
    def calculate_material(self):
        try:
            product_type_id = self.product_type_combo.currentData()
            material_type_id = self.material_type_combo.currentData()
            quantity = self.quantity_spin.value()
            param1 = self.param1_spin.value()
            param2 = self.param2_spin.value()
            
            if not product_type_id or not material_type_id:
                QMessageBox.warning(self, "Ошибка", "Выберите тип продукции и тип материала")
                return
            
            result = self.db.calculate_material_required(
                product_type_id, material_type_id, quantity, param1, param2
            )
            
            if not result:
                self.result_label.setText("Ошибка в расчетах. Проверьте введенные данные.")
                self.result_label.setStyleSheet("color: #E74C3C; background-color: #F4E8D3;")
                self.pdf_button.setEnabled(False)
                return
            
            self.calculation_result = result
            
            result_text = (
                f"<b>Результаты расчета:</b><br><br>"
                f"<b>Тип продукции:</b> {result['product_type']}<br>"
                f"<b>Тип материала:</b> {result['material_type']}<br>"
                f"<b>Количество продукции:</b> {result['quantity']:,} ед.<br>"
                f"<b>Параметры:</b> {result['param1']} м × {result['param2']} м<br>"
                f"<b>Коэффициент типа продукции:</b> {result['product_coefficient']}<br>"
                f"<b>Процент брака материала:</b> {result['defect_percent']*100:.2f}%<br><br>"
                f"<b>Расчет:</b><br>"
                f"Материал на единицу: {result['material_per_unit']:.2f} м²<br>"
                f"Общий материал без брака: {result['material_without_defect']:.2f} м²<br>"
                f"Бракованный материал: {result['defect_amount']:.2f} м²<br>"
                f"<b>Общий требуемый материал: {result['required_material']:,} ед.</b>"
            )
            
            self.result_label.setText(result_text)
            self.result_label.setStyleSheet("color: #67BA80; background-color: #F4E8D3;")
            self.pdf_button.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось выполнить расчет:\n{str(e)}")
            self.pdf_button.setEnabled(False)
    
    def save_to_pdf(self):
        if not self.calculation_result:
            QMessageBox.warning(self, "Ошибка", "Сначала выполните расчет")
            return
        
        try:
            filename = f"material_calculation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            pdf_path = os.path.join(os.path.expanduser("~"), "Desktop", filename)
            
            self.create_pdf_report(pdf_path, self.calculation_result)
            
            QMessageBox.information(self, "Успех", 
                                  f"Отчет сохранен как:\n{pdf_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", 
                               f"Не удалось создать PDF файл:\n{str(e)}")
    
    def create_pdf_report(self, filename, data):
        """Создание PDF отчета с расчетами"""
        try:
            # Создаем canvas
            c = canvas.Canvas(filename, pagesize=A4)
            width, height = A4
            
            # Заголовок
            c.setFont("Helvetica-Bold", 16)
            c.drawString(2*cm, height - 2*cm, "Расчет количества материала для производства продукции")
            
            # Информация о расчете
            c.setFont("Helvetica", 10)
            c.drawString(2*cm, height - 3*cm, f"Дата расчета: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
            
            # Таблица с параметрами
            y = height - 4*cm
            c.setFont("Helvetica-Bold", 12)
            c.drawString(2*cm, y, "Исходные параметры:")
            
            y -= 0.5*cm
            c.setFont("Helvetica", 10)
            
            params = [
                ["Тип продукции:", data['product_type']],
                ["Тип материала:", data['material_type']],
                ["Количество продукции:", f"{data['quantity']:,} ед."],
                ["Параметр 1:", f"{data['param1']} м"],
                ["Параметр 2:", f"{data['param2']} м"],
                ["Коэффициент типа продукции:", f"{data['product_coefficient']}"],
                ["Процент брака материала:", f"{data['defect_percent']*100:.2f}%"]
            ]
            
            for param in params:
                c.drawString(2*cm, y, param[0])
                c.drawString(8*cm, y, param[1])
                y -= 0.5*cm
            
            # Расчеты
            y -= 0.5*cm
            c.setFont("Helvetica-Bold", 12)
            c.drawString(2*cm, y, "Детальный расчет:")
            
            y -= 0.5*cm
            c.setFont("Helvetica", 10)
            
            # Расчет материала на единицу
            material_per_unit = f"{data['param1']} × {data['param2']} × {data['product_coefficient']} = {data['material_per_unit']:.2f} м²"
            c.drawString(2*cm, y, "1. Материал на единицу продукции:")
            y -= 0.3*cm
            c.drawString(3*cm, y, material_per_unit)
            
            y -= 0.5*cm
            # Общий материал без учета брака
            total_without_defect = f"{data['quantity']} × {data['material_per_unit']:.2f} = {data['material_without_defect']:.2f} м²"
            c.drawString(2*cm, y, "2. Общий материал без учета брака:")
            y -= 0.3*cm
            c.drawString(3*cm, y, total_without_defect)
            
            y -= 0.5*cm
            # Материал с учетом брака
            defect_amount = f"{data['material_without_defect']:.2f} × {data['defect_percent']} = {data['defect_amount']:.2f} м²"
            c.drawString(2*cm, y, "3. Ожидаемый брак материала:")
            y -= 0.3*cm
            c.drawString(3*cm, y, defect_amount)
            
            y -= 0.5*cm
            # Общий требуемый материал
            total_with_defect = f"{data['material_without_defect']:.2f} + {data['defect_amount']:.2f} = {data['material_with_defect']:.2f} м²"
            c.drawString(2*cm, y, "4. Общий материал с учетом брака:")
            y -= 0.3*cm
            c.drawString(3*cm, y, total_with_defect)
            
            # Итоговый результат
            y -= 1*cm
            c.setFont("Helvetica-Bold", 14)
            c.drawString(2*cm, y, "ИТОГ:")
            y -= 0.5*cm
            c.setFont("Helvetica-Bold", 16)
            c.drawString(3*cm, y, f"Требуемое количество материала: {data['required_material']:,} ед.")
            
            # Добавляем логотип, если он есть
            if os.path.exists("logo.png"):
                try:
                    c.drawImage("logo.png", width - 5*cm, height - 2*cm, 
                               width=3*cm, height=3*cm, preserveAspectRatio=True)
                except:
                    pass
            
            # Сохраняем PDF
            c.save()
            
        except Exception as e:
            raise Exception(f"Ошибка при создании PDF: {str(e)}")


def main():
    app = QApplication(sys.argv)
    
    try:
        # Устанавливаем стиль для всего приложения
        app.setStyle("Fusion")
        
        # Настройка шрифта
        font = QFont("Segoe UI", 11)
        app.setFont(font)
        
        # Устанавливаем иконку приложения
        if os.path.exists("logo.png"):
            app.setWindowIcon(QIcon("logo.png"))
        
        window = PartnersWindow()
        window.show()
        
        sys.exit(app.exec_())
        
    except Exception as e:
        QMessageBox.critical(None, "Критическая ошибка", 
                           f"Не удалось запустить приложение:\n{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()