import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import mysql.connector
from mysql.connector import Error
import datetime
from datetime import datetime
import random
import string
import hashlib

class ThemeManager:
    @staticmethod
    def apply_modern_theme(root):
        """Применение современной темной темы"""
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_color = '#2c3e50'
        fg_color = '#ffffff'  
        accent_color = '#3498db'
        secondary_color = '#2980b9'
        
        style.configure('TFrame', background=bg_color)
        style.configure('TLabel', background=bg_color, foreground=fg_color, font=('Times New Roman', 10))
        style.configure('TButton', font=('Times New Roman', 10), padding=8, background=accent_color, foreground='#ffffff')
        style.configure('Treeview', font=('Times New Roman', 9), background='#34495e', foreground='#ffffff', fieldbackground='#34495e')  
        style.configure('Treeview.Heading', font=('Times New Roman', 10, 'bold'), background=secondary_color, foreground='#ffffff')  
        style.configure('TNotebook', background=bg_color)
        
        style.configure('TNotebook.Tab', font=('Times New Roman', 10), background=secondary_color, foreground='#000000')  
        
        style.configure('TLabelframe', background=bg_color, foreground='#ffffff')  
        style.configure('TLabelframe.Label', background=bg_color, foreground='#ffffff')  
        style.configure('TEntry', font=('Times New Roman', 10), foreground='#000000')
        style.configure('TCombobox', font=('Times New Roman', 10), foreground='#000000')
        
        root.configure(bg=bg_color)

class CaptchaGenerator:
    @staticmethod
    def generate_captcha(length=6):
        """Генерация случайной капчи"""
        characters = string.ascii_letters + string.digits
        return ''.join(random.choice(characters) for _ in range(length))

class DatabaseManager:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host='localhost',      
                user='root',         
                password='root',        
                database='productionsystem',  
                port=3306,           
                charset='utf8mb4'
            )
            self.cursor = self.conn.cursor(dictionary=True)
            print("Успешное подключение к MySQL Workbench")
            return True
        except Error as e:
            print(f"Ошибка подключения к MySQL: {e}")
            messagebox.showerror("Ошибка подключения", 
                f"Не удалось подключиться к MySQL Workbench.\n\n"
                f"Проверьте:\n"
                f"1. Запущен ли сервер MySQL\n"
                f"2. Правильность параметров подключения\n"
                f"3. Существует ли база данных 'ProductionSystem'\n\n"
                f"Ошибка: {str(e)}")
            return False
    
    def execute_query(self, query, params=None, fetch=False):
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            if fetch:
                result = self.cursor.fetchall()
                return result
            else:
                self.conn.commit()
                return True
        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            print(f"Запрос: {query}")
            if params:
                print(f"Параметры: {params}")
            return False

    def hash_password(self, password):
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()

    def check_tables_exist(self):
        """Проверка существования таблиц"""
        try:
            self.cursor.execute("SHOW TABLES")
            tables = self.cursor.fetchall()
            print(f"Найдено таблиц: {len(tables)}")
            for table in tables:
                print(f"   - {list(table.values())[0]}")
            return len(tables) > 0
        except Error as e:
            print(f"Ошибка проверки таблиц: {e}")
            return False

class ModernButton(ttk.Button):
    """Стилизованная кнопка"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.style = ttk.Style()
        self.style.configure('Modern.TButton', 
                           font=('Times New Roman', 10, 'bold'),
                           padding=(20, 10),
                           foreground='#ffffff')

class DateValidator:
    """Класс для валидации дат"""
    
    @staticmethod
    def validate_dates(order_date_str, delivery_date_str, date_type="delivery"):
        """Валидация дат заказа и доставки/производства"""
        try:
            if not order_date_str:
                return False, "Дата заказа/производства обязательна"
            
            order_date = datetime.strptime(order_date_str, "%Y-%m-%d").date()
            
            if delivery_date_str:
                delivery_date = datetime.strptime(delivery_date_str, "%Y-%m-%d").date()
                
                if date_type == "delivery" and delivery_date < order_date:
                    return False, "Дата доставки не может быть раньше даты заказа"
                elif date_type == "completion" and delivery_date < order_date:
                    return False, "Дата завершения не может быть раньше даты производства"
            
            return True, "Даты корректны"
            
        except ValueError:
            return False, "Неверный формат даты. Используйте ГГГГ-ММ-ДД"

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Система управления производством - MySQL")
        self.root.geometry("900x800")
        self.root.resizable(False, False)
        
        ThemeManager.apply_modern_theme(self.root)
        
        self.db = DatabaseManager()
        self.captcha_text = CaptchaGenerator.generate_captcha()
        self.login_attempts = 0
        self.max_attempts = 3
    
        if not self.db.conn:
            self.root.destroy()
            return
            
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="40")
        main_frame.pack(fill='both', expand=True)
        
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(pady=(0, 30))
        
        title_label = tk.Label(header_frame, text="Система управления производством", 
                              font=("Times New Roman", 24, "bold"),
                              bg='#2c3e50', fg='#ffffff')  
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Управление закупками, производством и сбытом продукции", 
                                 font=("Times New Roman", 14),
                                 bg='#2c3e50', fg='#bdc3c7')
        subtitle_label.pack(pady=(5, 0))
        

        conn_info = tk.Label(header_frame, text="Подключено к MySQL Workbench", 
                           font=("Times New Roman", 10, "italic"),
                           bg='#2c3e50', fg='#2ecc71')
        conn_info.pack(pady=(10, 0))
        
        form_frame = ttk.LabelFrame(main_frame, text="Авторизация", padding="30")
        form_frame.pack(fill='both', pady=30, padx=50)
        
        ttk.Label(form_frame, text="Логин:", font=("Times New Roman", 11)).grid(row=0, column=0, sticky="w", pady=12)
        self.username_entry = ttk.Entry(form_frame, width=30, font=("Times New Roman", 11))
        self.username_entry.grid(row=0, column=1, pady=12, padx=15)
        
        ttk.Label(form_frame, text="Пароль:", font=("Times New Roman", 11)).grid(row=1, column=0, sticky="w", pady=12)
        self.password_entry = ttk.Entry(form_frame, width=30, show="•", font=("Times New Roman", 11))
        self.password_entry.grid(row=1, column=1, pady=12, padx=15)
        
        ttk.Label(form_frame, text="Капча:", font=("Times New Roman", 11)).grid(row=2, column=0, sticky="w", pady=12)
        
        captcha_frame = ttk.Frame(form_frame)
        captcha_frame.grid(row=2, column=1, pady=12, padx=15, sticky="w")
        
        self.captcha_label = tk.Label(captcha_frame, text=self.captcha_text, 
                                     font=("Times New Roman", 16, "bold"), 
                                     foreground="white", 
                                     background="#e74c3c",
                                     relief="solid",
                                     borderwidth=2,
                                     padx=20,
                                     pady=10)
        self.captcha_label.pack(side="left")
        
        refresh_btn = ttk.Button(captcha_frame, text="🔄", 
                               command=self.refresh_captcha,
                               width=3)
        refresh_btn.pack(side="left", padx=10)
        
        ttk.Label(form_frame, text="Введите капчу:", font=("Times New Roman", 11)).grid(row=3, column=0, sticky="w", pady=12)
        self.captcha_entry = ttk.Entry(form_frame, width=30, font=("Times New Roman", 11))
        self.captcha_entry.grid(row=3, column=1, pady=12, padx=15)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=30)
        
        login_btn = ModernButton(button_frame, text="Войти в систему", width=20, 
                               command=self.login)
        login_btn.pack(side="left", padx=12)
        
        register_btn = ttk.Button(button_frame, text="Регистрация", width=15,
                                command=self.show_register_window)
        register_btn.pack(side="left", padx=12)
        
        check_tables_btn = ttk.Button(button_frame, text="Проверить таблицы", width=20,
                                    command=self.check_tables)
        check_tables_btn.pack(side="left", padx=12)
        
        self.status_label = tk.Label(main_frame, text="", font=("Times New Roman", 10), 
                                   bg='#2c3e50', fg='#e74c3c')
        self.status_label.pack(pady=10)
        
        footer_label = tk.Label(main_frame, text="© 2025 Производственная система v3.0 (MySQL)", 
                               font=("Times New Roman", 9), bg='#2c3e50', fg="#ffffff") 
        footer_label.pack(side="bottom", pady=10)
        
        self.root.bind('<Return>', lambda event: self.login())
        self.username_entry.focus()
    
    def refresh_captcha(self):
        self.captcha_text = CaptchaGenerator.generate_captcha()
        self.captcha_label.config(text=self.captcha_text)
        self.captcha_entry.delete(0, tk.END)
    
    def validate_captcha(self, user_input):
        return user_input.upper() == self.captcha_text.upper()
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        captcha_input = self.captcha_entry.get()
        
        if not username or not password or not captcha_input:
            self.status_label.config(text="Заполните все поля")
            return
        
        if not self.validate_captcha(captcha_input):
            self.login_attempts += 1
            self.status_label.config(text=f"Неверная капча! Попытка {self.login_attempts}/{self.max_attempts}")
            self.refresh_captcha()
            
            if self.login_attempts >= self.max_attempts:
                messagebox.showerror("Ошибка", "Превышено количество попыток. Попробуйте позже.")
                self.root.quit()
            return
        
        hashed_password = self.db.hash_password(password)
        result = self.db.execute_query(
            "SELECT user_id, username, role, full_name FROM users WHERE username = %s AND password = %s",
            (username, hashed_password), fetch=True
        )
        
        if result:
            user_data = result[0]
            user = {
                'user_id': user_data['user_id'],
                'username': user_data['username'],
                'role': user_data['role'],
                'full_name': user_data['full_name']
            }
            
            self.root.destroy()
            MainWindow(user)
        else:
            self.login_attempts += 1
            self.status_label.config(text=f"Неверный логин или пароль! Попытка {self.login_attempts}/{self.max_attempts}")
            self.refresh_captcha()
            
            if self.login_attempts >= self.max_attempts:
                messagebox.showerror("Ошибка", "Превышено количество попыток. Попробуйте позже.")
                self.root.quit()
    
    def check_tables(self):
        """Проверка существования таблиц в базе данных"""
        if self.db.check_tables_exist():
            messagebox.showinfo("Проверка таблиц", "Таблицы существуют в базе данных.")
        else:
            messagebox.showwarning("Проверка таблиц", "Таблицы не найдены в базе данных.")
    
    def show_register_window(self):
        """Окно регистрации нового пользователя"""
        register_window = tk.Toplevel(self.root)
        register_window.title("Регистрация нового пользователя")
        register_window.geometry("600x700")
        register_window.resizable(False, False)
        register_window.transient(self.root)
        register_window.grab_set()
        
        ThemeManager.apply_modern_theme(register_window)
        
        main_frame = ttk.Frame(register_window, padding="25")
        main_frame.pack(fill='both', expand=True)
        
        title_label = tk.Label(main_frame, text="Регистрация", 
                              font=("Times New Roman", 20, "bold"), 
                              bg='#2c3e50', fg="#ffffff")  
        title_label.pack(pady=15)
        
        form_frame = ttk.LabelFrame(main_frame, text="Данные пользователя", padding="20")
        form_frame.pack(fill='both', expand=True, pady=15)

        fields = [
            ("Логин:", "username"),
            ("Пароль:", "password"),
            ("ФИО:", "full_name"),
            ("Email:", "email"),
            ("Телефон:", "phone")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(form_frame, text=label, font=("Times New Roman", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            if key == "password":
                entry = ttk.Entry(form_frame, width=30, font=("Times New Roman", 10), show="•")
            else:
                entry = ttk.Entry(form_frame, width=30, font=("Times New Roman", 10))
                
            entry.grid(row=i, column=1, pady=8, padx=10)
            entries[key] = entry
        
        ttk.Label(form_frame, text="Роль:", font=("Times New Roman", 10)).grid(
            row=len(fields), column=0, sticky="w", pady=8, padx=5
        )
        
        role_var = tk.StringVar(value="user")
        role_combo = ttk.Combobox(form_frame, textvariable=role_var, 
                                 values=["user", "manager", "admin"], 
                                 state="readonly", width=27)
        role_combo.grid(row=len(fields), column=1, pady=8, padx=10)
        
        captcha_text = CaptchaGenerator.generate_captcha()
        
        ttk.Label(form_frame, text="Капча:", font=("Times New Roman", 10)).grid(
            row=len(fields)+1, column=0, sticky="w", pady=12, padx=5
        )
        
        captcha_frame = ttk.Frame(form_frame)
        captcha_frame.grid(row=len(fields)+1, column=1, pady=12, padx=10, sticky="w")
        
        captcha_label = tk.Label(captcha_frame, text=captcha_text, 
                               font=("Times New Roman", 16, "bold"), 
                               foreground="white", 
                               background="#e74c3c",
                               relief="solid",
                               borderwidth=2,
                               padx=15,
                               pady=6)
        captcha_label.pack(side="left")
        
        def refresh_captcha():
            nonlocal captcha_text
            captcha_text = CaptchaGenerator.generate_captcha()
            captcha_label.config(text=captcha_text)
            captcha_entry.delete(0, tk.END)
        
        ttk.Button(captcha_frame, text="🔄", command=refresh_captcha, width=3).pack(side="left", padx=8)
        
        ttk.Label(form_frame, text="Введите капчу:", font=("Times New Roman", 10)).grid(
            row=len(fields)+2, column=0, sticky="w", pady=8, padx=5
        )
        
        captcha_entry = ttk.Entry(form_frame, width=30, font=("Times New Roman", 10))
        captcha_entry.grid(row=len(fields)+2, column=1, pady=8, padx=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        def register():
            """Регистрация нового пользователя"""
            username = entries['username'].get().strip()
            password = entries['password'].get().strip()
            full_name = entries['full_name'].get().strip()
            email = entries['email'].get().strip()
            phone = entries['phone'].get().strip()
            role = role_var.get()
            captcha_input = captcha_entry.get().strip()
            
            if not username or not password or not full_name or not captcha_input:
                messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
                return
            
            if captcha_input.upper() != captcha_text.upper():
                messagebox.showerror("Ошибка", "Неверная капча!")
                refresh_captcha()
                return
            
            if len(password) < 4:
                messagebox.showerror("Ошибка", "Пароль должен содержать минимум 4 символа!")
                return
            
            existing_user = self.db.execute_query(
                "SELECT username FROM users WHERE username = %s", 
                (username,), fetch=True
            )
            
            if existing_user:
                messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует!")
                return
            
            try:
                hashed_password = self.db.hash_password(password)
                success = self.db.execute_query(
                    "INSERT INTO users (username, password, role, full_name, email, phone) VALUES (%s, %s, %s, %s, %s, %s)",
                    (username, hashed_password, role, full_name, email, phone)
                )
                
                if success:
                    messagebox.showinfo("Успех", "Пользователь успешно зарегистрирован!\nТеперь вы можете войти в систему.")
                    register_window.destroy()
                else:
                    messagebox.showerror("Ошибка", "Ошибка при регистрации пользователя!")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка базы данных: {str(e)}")
        
        ttk.Button(button_frame, text="Зарегистрироваться", command=register).pack(side='left', padx=15)
        ttk.Button(button_frame, text="Отмена", command=register_window.destroy).pack(side='left', padx=15)
    
    def run(self):
        self.root.mainloop()

class MainWindow:
    def __init__(self, user):
        self.user = user
        self.db = DatabaseManager()
        
        self.root = tk.Tk()
        self.root.title(f"Производственная система - {user['full_name']} ({user['role']}) - MySQL")
        self.root.geometry("1400x900")
        self.root.state('zoomed')
        
        ThemeManager.apply_modern_theme(self.root)
        
        self.create_widgets()
        self.create_status_bar()
        self.load_dashboard_data()
    
    def create_widgets(self):
        menubar = tk.Menu(self.root)
        
        file_menu = tk.Menu(menubar, tearoff=0, bg='#34495e', fg="#ffffff")  
        file_menu.add_command(label="🔄 Обновить все", command=self.refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="💾 Экспорт данных", command=self.export_data)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 Выход", command=self.root.quit)
        menubar.add_cascade(label="📁 Файл", menu=file_menu)
        
        report_menu = tk.Menu(menubar, tearoff=0, bg='#34495e', fg="#ffffff") 
        report_menu.add_command(label="📊 Отчет по запасам", command=self.generate_stock_report)
        report_menu.add_command(label="📋 Отчет по заказам", command=self.generate_orders_report)
        report_menu.add_command(label="💰 Финансовый отчет", command=self.generate_financial_report)
        report_menu.add_command(label="📈 Аналитика продаж", command=self.generate_sales_analytics)
        menubar.add_cascade(label="📈 Отчеты", menu=report_menu)
        
        help_menu = tk.Menu(menubar, tearoff=0, bg='#34495e', fg="#ffffff") 
        help_menu.add_command(label="ℹ️ О программе", command=self.show_about)
        menubar.add_cascade(label="❓ Справка", menu=help_menu)
        
        self.root.config(menu=menubar)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=15, pady=15)
        
        self.create_dashboard_tab()
        
        if self.user['role'] in ['admin', 'manager']:
            self.create_suppliers_tab()
            self.create_materials_tab()
            self.create_products_tab()
            self.create_clients_tab()
            self.create_purchase_orders_tab()
            self.create_sales_orders_tab()
            self.create_production_tab()
        
        if self.user['role'] in ['admin']:
            self.create_users_tab()
    
    def create_status_bar(self):
        status_bar = ttk.Frame(self.root)
        status_bar.pack(fill='x', side='bottom')
        
        user_info = f"Пользователь: {self.user['full_name']} | Роль: {self.user['role']} | База: MySQL"
        
        user_label = tk.Label(status_bar, text=user_info, font=("Times New Roman", 9),
                            bg='#2c3e50', fg="#FFFFFF") 
        user_label.pack(side='left', padx=10)
        
        self.time_label = tk.Label(status_bar, text="", font=("Times New Roman", 9),
                                 bg='#2c3e50', fg="#FFFFFF") 
        self.time_label.pack(side='right', padx=10)
        
        self.update_time()
    
    def update_time(self):
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.config(text=f"🕒 {current_time}")
        self.root.after(1000, self.update_time)
    
    def create_dashboard_tab(self):
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Панель управления")
        
        cards_frame = ttk.Frame(self.dashboard_frame)
        cards_frame.pack(fill='x', padx=20, pady=20)
        
        cards_data = [
            ("Поставщики", "suppliers_count", "suppliers"),
            ("Сырье", "materials_count", "raw_materials"),
            ("Продукция", "products_count", "products"),
            ("Клиенты", "clients_count", "clients"),
            ("Заказы сырья", "purchase_orders_count", "purchase_orders"),
            ("Заказы клиентов", "sales_orders_count", "sales_orders")
        ]
        
        self.dashboard_cards = {}
        for i, (title, attr, table) in enumerate(cards_data):
            card = tk.LabelFrame(cards_frame, text=title, font=("Times New Roman", 10, "bold"),
                               bg='#34495e', fg='#000000', relief="solid", bd=2)
            card.grid(row=0, column=i, padx=5, pady=5, sticky='ew')
            cards_frame.columnconfigure(i, weight=1)
            
            count_label = tk.Label(card, text="0", font=("Times New Roman", 24, "bold"), 
                                 bg='#34495e', fg="#ffffff")
            count_label.pack()
            
            title_label = tk.Label(card, text=title, font=("Times New Roman", 11), 
                                 bg='#34495e', fg="#ffffff") 
            title_label.pack()
            
            self.dashboard_cards[attr] = count_label
        
        tables_frame = ttk.Frame(self.dashboard_frame)
        tables_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        orders_frame = tk.LabelFrame(tables_frame, text="Последние заказы", 
                                   font=("Times New Roman", 10, "bold"),
                                   bg='#34495e', fg='#000000',  
                                   relief="solid", bd=2)
        orders_frame.pack(side='left', fill='both', expand=True, padx=5)
        
        columns = ("Номер", "Клиент", "Продукт", "Кол-во", "Сумма", "Статус")
        self.recent_orders_tree = ttk.Treeview(orders_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.recent_orders_tree.heading(col, text=col)
            self.recent_orders_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(orders_frame, orient="vertical", command=self.recent_orders_tree.yview)
        self.recent_orders_tree.configure(yscrollcommand=scrollbar.set)
        
        self.recent_orders_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        stats_frame = tk.LabelFrame(tables_frame, text="Статистика",
                                  font=("Times New Roman", 10, "bold"),
                                  bg='#34495e', fg='#000000',
                                  relief="solid", bd=2)
        stats_frame.pack(side='left', fill='both', expand=True, padx=5)
        
        self.stats_text = scrolledtext.ScrolledText(stats_frame, height=15, font=("Times New Roman", 10),
                                                   bg='#34495e', fg="#ffffff", insertbackground='white') 
        self.stats_text.pack(fill='both', expand=True)
        self.stats_text.config(state='disabled')
    
    def create_suppliers_tab(self):
        self.suppliers_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.suppliers_frame, text="Поставщики")
        
        self.create_management_tab(self.suppliers_frame, "suppliers", 
                                 ["ID", "Название", "Контакт", "Телефон", "Email", "Специализация"],
                                 self.load_suppliers_data, self.add_supplier, self.edit_supplier, self.delete_supplier)
    
    def create_materials_tab(self):
        self.materials_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.materials_frame, text="Сырье")
        
        self.create_management_tab(self.materials_frame, "materials",
                                 ["ID", "Название", "Тип", "Ед.изм", "Запас", "Мин.запас", "Цена", "Поставщик"],
                                 self.load_materials_data, self.add_material, self.edit_material, self.delete_material)
    
    def create_products_tab(self):
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="Продукция")
        
        self.create_management_tab(self.products_frame, "products",
                                 ["ID", "Название", "Категория", "Ед.изм", "Запас", "Себестоимость", "Цена"],
                                 self.load_products_data, self.add_product, self.edit_product, self.delete_product)
    
    def create_clients_tab(self):
        self.clients_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.clients_frame, text="Клиенты")
        
        self.create_management_tab(self.clients_frame, "clients",
                                 ["ID", "Название", "Контакт", "Телефон", "Email", "Тип", "Скидка"],
                                 self.load_clients_data, self.add_client, self.edit_client, self.delete_client)
    
    def create_purchase_orders_tab(self):
        self.purchase_orders_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.purchase_orders_frame, text="Заказы сырья")
        
        self.create_management_tab(self.purchase_orders_frame, "purchase_orders",
                                 ["ID", "Номер", "Поставщик", "Сырье", "Кол-во", "Сумма", "Дата", "Статус"],
                                 self.load_purchase_orders_data, self.add_purchase_order, self.edit_purchase_order, self.delete_purchase_order)
    
    def create_sales_orders_tab(self):
        self.sales_orders_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sales_orders_frame, text="Заказы клиентов")
        
        self.create_management_tab(self.sales_orders_frame, "sales_orders",
                                 ["ID", "Номер", "Клиент", "Продукт", "Кол-во", "Сумма", "Дата", "Статус"],
                                 self.load_sales_orders_data, self.add_sales_order, self.edit_sales_order, self.delete_sales_order)
    
    def create_production_tab(self):
        self.production_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.production_frame, text="Производство")
        
        self.create_management_tab(self.production_frame, "production",
                                 ["ID", "Партия", "Продукт", "План", "Факт", "Дата", "Статус"],
                                 self.load_production_data, self.add_production, self.edit_production, self.delete_production)
    
    def create_users_tab(self):
        self.users_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.users_frame, text="Пользователи")
        
        self.create_management_tab(self.users_frame, "users",
                                 ["ID", "Логин", "ФИО", "Роль", "Email", "Телефон"],
                                 self.load_users_data, self.add_user, self.edit_user, self.delete_user)
    
    def create_management_tab(self, parent, title, columns, load_func, add_func, edit_func, delete_func):
        """Универсальный метод создания вкладки управления"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        control_frame = tk.LabelFrame(main_frame, text=f"Управление {title.replace('_', ' ')}", 
                                     font=("Times New Roman", 10, "bold"),
                                     bg='#2c3e50', fg='#000000', 
                                     relief="solid", bd=2)
        control_frame.pack(fill='x', pady=(0, 15))
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill='x', pady=10)
        
        ttk.Button(button_frame, text="Добавить", command=add_func).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Редактировать", command=edit_func).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Удалить", command=delete_func).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Обновить", command=load_func).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Экспорт", command=lambda: self.export_table_data(title)).pack(side='left', padx=5)
        
        search_frame = ttk.Frame(control_frame)
        search_frame.pack(fill='x', pady=5)
        
        ttk.Label(search_frame, text="Поиск:").pack(side='left', padx=5)
        search_entry = ttk.Entry(search_frame, width=30)
        search_entry.pack(side='left', padx=5)
        search_entry.bind('<KeyRelease>', lambda e: self.search_table_data(tree, search_entry.get()))
        
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill='both', expand=True)
        
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        setattr(self, f"{title}_tree", tree)
        
        load_func()

    def load_dashboard_data(self):
        cards_data = [
            ("suppliers_count", "SELECT COUNT(*) as count FROM suppliers"),
            ("materials_count", "SELECT COUNT(*) as count FROM raw_materials"),
            ("products_count", "SELECT COUNT(*) as count FROM products"),
            ("clients_count", "SELECT COUNT(*) as count FROM clients"),
            ("purchase_orders_count", "SELECT COUNT(*) as count FROM purchase_orders"),
            ("sales_orders_count", "SELECT COUNT(*) as count FROM sales_orders")
        ]
        
        for attr, query in cards_data:
            result = self.db.execute_query(query, fetch=True)
            if result:
                count = result[0]['count']
                self.dashboard_cards[attr].config(text=count)

        for item in self.recent_orders_tree.get_children():
            self.recent_orders_tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT so.order_number, c.client_name, p.product_name, so.quantity, so.total_amount, so.status
            FROM sales_orders so
            JOIN clients c ON so.client_id = c.client_id
            JOIN products p ON so.product_id = p.product_id
            ORDER BY so.order_date DESC
            LIMIT 15
        """, fetch=True)
        
        if result:
            for row in result:
                self.recent_orders_tree.insert('', 'end', values=(
                    row['order_number'], row['client_name'], row['product_name'],
                    row['quantity'], row['total_amount'], row['status']
                ))
        
        self.stats_text.config(state='normal')
        self.stats_text.delete(1.0, tk.END)
        
        stats_queries = [
            ("Общее количество позиций", """
                SELECT 'Поставщики' as type, COUNT(*) as count FROM suppliers
                UNION SELECT 'Сырье', COUNT(*) FROM raw_materials
                UNION SELECT 'Продукция', COUNT(*) FROM products
                UNION SELECT 'Клиенты', COUNT(*) FROM clients
            """),
            ("Финансовая статистика", """
                SELECT 'Общая сумма заказов' as type, SUM(total_amount) as value FROM sales_orders WHERE status='completed'
                UNION SELECT 'Общая сумма закупок', SUM(total_amount) FROM purchase_orders WHERE status='completed'
                UNION SELECT 'Количество активных заказов', COUNT(*) FROM sales_orders WHERE status IN ('pending', 'confirmed', 'in_progress')
            """)
        ]
        
        for title, query in stats_queries:
            self.stats_text.insert(tk.END, f"{title}\n")
            self.stats_text.insert(tk.END, "=" * 30 + "\n")
            
            result = self.db.execute_query(query, fetch=True)
            if result:
                for row in result:
                    self.stats_text.insert(tk.END, f"{row['type']}: {row['count'] if 'count' in row else row['value']}\n")
            self.stats_text.insert(tk.END, "\n")
        
        self.stats_text.config(state='disabled')
    
    def load_suppliers_data(self):
        tree = self.suppliers_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT supplier_id, name, contact_person, phone, email, specialization
            FROM suppliers ORDER BY name
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['supplier_id'], row['name'], row['contact_person'],
                    row['phone'], row['email'], row['specialization']
                ))
    
    def load_materials_data(self):
        tree = self.materials_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT rm.material_id, rm.material_name, rm.material_type, rm.unit, 
                   rm.current_stock, rm.min_stock_level, rm.price_per_unit, s.name
            FROM raw_materials rm
            LEFT JOIN suppliers s ON rm.supplier_id = s.supplier_id
            ORDER BY rm.material_name
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['material_id'], row['material_name'], row['material_type'],
                    row['unit'], row['current_stock'], row['min_stock_level'],
                    row['price_per_unit'], row['name']
                ))
    
    def load_products_data(self):
        tree = self.products_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT product_id, product_name, product_category, unit, 
                   current_stock, production_cost, selling_price
            FROM products ORDER BY product_name
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['product_id'], row['product_name'], row['product_category'],
                    row['unit'], row['current_stock'], row['production_cost'], 
                    row['selling_price']
                ))
    
    def load_clients_data(self):
        tree = self.clients_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT client_id, client_name, contact_person, phone, email, client_type, discount
            FROM clients ORDER BY client_name
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['client_id'], row['client_name'], row['contact_person'],
                    row['phone'], row['email'], row['client_type'], row['discount']
                ))
    
    def load_purchase_orders_data(self):
        tree = self.purchase_orders_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT po.purchase_id, po.order_number, s.name, rm.material_name, 
                   po.quantity, po.total_amount, po.order_date, po.status
            FROM purchase_orders po
            JOIN suppliers s ON po.supplier_id = s.supplier_id
            JOIN raw_materials rm ON po.material_id = rm.material_id
            ORDER BY po.order_date DESC
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['purchase_id'], row['order_number'], row['name'],
                    row['material_name'], row['quantity'], row['total_amount'],
                    row['order_date'], row['status']
                ))
    
    def load_sales_orders_data(self):
        tree = self.sales_orders_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT so.order_id, so.order_number, c.client_name, p.product_name, 
                   so.quantity, so.total_amount, so.order_date, so.status
            FROM sales_orders so
            JOIN clients c ON so.client_id = c.client_id
            JOIN products p ON so.product_id = p.product_id
            ORDER BY so.order_date DESC
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['order_id'], row['order_number'], row['client_name'],
                    row['product_name'], row['quantity'], row['total_amount'],
                    row['order_date'], row['status']
                ))
    
    def load_production_data(self):
        tree = self.production_tree
        for item in tree.get_children():
            tree.delete(item)
        
        result = self.db.execute_query("""
            SELECT pb.batch_id, pb.batch_number, p.product_name, 
                   pb.planned_quantity, pb.actual_quantity, pb.production_date, pb.status
            FROM production_batches pb
            JOIN products p ON pb.product_id = p.product_id
            ORDER BY pb.production_date DESC
        """, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['batch_id'], row['batch_number'], row['product_name'],
                    row['planned_quantity'], row['actual_quantity'], 
                    row['production_date'], row['status']
                ))
    
    def load_users_data(self):
        if hasattr(self, 'users_tree'):
            tree = self.users_tree
            for item in tree.get_children():
                tree.delete(item)
            
            result = self.db.execute_query("""
                SELECT user_id, username, full_name, role, email, phone
                FROM users ORDER BY username
            """, fetch=True)
            
            if result:
                for row in result:
                    tree.insert('', 'end', values=(
                        row['user_id'], row['username'], row['full_name'],
                        row['role'], row['email'], row['phone']
                    ))

    def search_table_data(self, tree, search_term):
        search_term = search_term.lower()
        for item in tree.get_children():
            values = tree.item(item)['values']
            if any(search_term in str(value).lower() for value in values):
                tree.selection_set(item)
            else:
                tree.selection_remove(item)
    
    def add_supplier(self):
        self.show_input_dialog("Добавление поставщика", 
                              ["Название", "Контактное лицо", "Телефон", "Email", "Адрес", "Специализация"],
                              lambda data: self.db.execute_query(
                                  "INSERT INTO suppliers (name, contact_person, phone, email, address, specialization) VALUES (%s, %s, %s, %s, %s, %s)",
                                  data
                              ), self.load_suppliers_data)
    
    def edit_supplier(self):
        selection = self.suppliers_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите поставщика для редактирования")
            return
        
        item = self.suppliers_tree.item(selection[0])
        supplier_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM suppliers WHERE supplier_id = %s", (supplier_id,), fetch=True)
        if result:
            supplier = result[0]
            self.show_input_dialog("Редактирование поставщика",
                                  ["Название", "Контактное лицо", "Телефон", "Email", "Адрес", "Специализация"],
                                  lambda data: self.db.execute_query(
                                      "UPDATE suppliers SET name=%s, contact_person=%s, phone=%s, email=%s, address=%s, specialization=%s WHERE supplier_id=%s",
                                      (*data, supplier_id)
                                  ), self.load_suppliers_data,
                                  initial_data=[
                                      supplier['name'], supplier['contact_person'], 
                                      supplier['phone'], supplier['email'], 
                                      supplier['address'], supplier['specialization']
                                  ])
    
    def delete_supplier(self):
        selection = self.suppliers_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите поставщика для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранного поставщика?"):
            item = self.suppliers_tree.item(selection[0])
            supplier_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM suppliers WHERE supplier_id = %s", (supplier_id,))
            if success:
                self.load_suppliers_data()
                messagebox.showinfo("Успех", "Поставщик удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления поставщика")
    
    def add_material(self):
        self.show_material_dialog()
    
    def edit_material(self):
        selection = self.materials_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите сырье для редактирования")
            return
        
        item = self.materials_tree.item(selection[0])
        material_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM raw_materials WHERE material_id = %s", (material_id,), fetch=True)
        if result:
            material = result[0]
            self.show_material_dialog(material)
    
    def delete_material(self):
        selection = self.materials_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите сырье для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранное сырье?"):
            item = self.materials_tree.item(selection[0])
            material_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM raw_materials WHERE material_id = %s", (material_id,))
            if success:
                self.load_materials_data()
                messagebox.showinfo("Успех", "Сырье удалено")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления сырья")
    
    def show_material_dialog(self, material_data=None):
        """Диалог для создания/редактирования сырья с выбором поставщика"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование сырья" if material_data else "Добавление сырья")
        dialog.geometry("500x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ThemeManager.apply_modern_theme(dialog)
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        suppliers = self.db.execute_query("SELECT supplier_id, name FROM suppliers ORDER BY name", fetch=True)
        supplier_options = [f"{s['supplier_id']}: {s['name']}" for s in suppliers]
        
        fields = [
            ("Название сырья", "entry", "material_name"),
            ("Тип сырья", "entry", "material_type"),
            ("Единица измерения", "entry", "unit"),
            ("Текущий запас", "entry", "current_stock"),
            ("Минимальный запас", "entry", "min_stock_level"),
            ("Цена за единицу", "entry", "price_per_unit"),
            ("Поставщик", "combobox", "supplier_id", supplier_options),
            ("Условия хранения", "entry", "storage_conditions")
        ]
        
        entries = {}
        for i, (label, field_type, key, *options) in enumerate(fields):
            ttk.Label(main_frame, text=label + ":", font=("Times New Roman", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            if field_type == "entry":
                entry = ttk.Entry(main_frame, width=30, font=("Times New Roman", 10))
                entry.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = entry
            elif field_type == "combobox":
                combo = ttk.Combobox(main_frame, values=options[0], state="readonly", width=27)
                combo.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = combo
            
            if material_data:
                if key == "material_name":
                    entries[key].insert(0, material_data['material_name'])
                elif key == "material_type":
                    entries[key].insert(0, material_data['material_type'])
                elif key == "unit":
                    entries[key].insert(0, material_data['unit'])
                elif key == "current_stock":
                    entries[key].insert(0, material_data['current_stock'])
                elif key == "min_stock_level":
                    entries[key].insert(0, material_data['min_stock_level'])
                elif key == "price_per_unit":
                    entries[key].insert(0, material_data['price_per_unit'])
                elif key == "supplier_id":
                    if material_data['supplier_id']:
                        supplier_name = self.get_supplier_name(material_data['supplier_id'])
                        combo.set(f"{material_data['supplier_id']}: {supplier_name}")
                elif key == "storage_conditions":
                    if material_data['storage_conditions']:
                        entries[key].insert(0, material_data['storage_conditions'])
        
        def save_material():
            try:
                data = {}
                for key, widget in entries.items():
                    if isinstance(widget, ttk.Combobox):
                        value = widget.get()
                        if key == "supplier_id":
                            if value:
                                data[key] = int(value.split(":")[0].strip())
                            else:
                                data[key] = None
                        else:
                            data[key] = value
                    else:
                        data[key] = widget.get()

                if not data['material_name'] or not data['material_type'] or not data['unit']:
                    messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
                    return
                
                try:
                    current_stock = float(data['current_stock']) if data['current_stock'] else 0
                    min_stock_level = float(data['min_stock_level']) if data['min_stock_level'] else 0
                    price_per_unit = float(data['price_per_unit']) if data['price_per_unit'] else 0
                except ValueError:
                    messagebox.showerror("Ошибка", "Числовые поля должны содержать корректные значения!")
                    return
                
                if material_data:
                    success = self.db.execute_query("""
                        UPDATE raw_materials SET 
                        material_name=%s, material_type=%s, unit=%s, current_stock=%s, 
                        min_stock_level=%s, price_per_unit=%s, supplier_id=%s, storage_conditions=%s 
                        WHERE material_id=%s
                    """, (
                        data['material_name'], data['material_type'], data['unit'],
                        current_stock, min_stock_level, price_per_unit,
                        data['supplier_id'], data['storage_conditions'], material_data['material_id']
                    ))
                else:
                    success = self.db.execute_query("""
                        INSERT INTO raw_materials 
                        (material_name, material_type, unit, current_stock, min_stock_level, 
                         price_per_unit, supplier_id, storage_conditions) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        data['material_name'], data['material_type'], data['unit'],
                        current_stock, min_stock_level, price_per_unit,
                        data['supplier_id'], data['storage_conditions']
                    ))
                
                if success:
                    self.load_materials_data()
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Сырье сохранено")
                else:
                    messagebox.showerror("Ошибка", "Ошибка сохранения сырья")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=save_material).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='left', padx=10)
    
    def add_product(self):
        self.show_input_dialog("Добавление продукции",
                              ["Название", "Категория", "Описание", "Единица измерения", "Текущий запас", "Минимальный запас", "Себестоимость", "Цена продажи"],
                              lambda data: self.db.execute_query(
                                  "INSERT INTO products (product_name, product_category, description, unit, current_stock, min_stock_level, production_cost, selling_price) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                                  data
                              ), self.load_products_data)
    
    def edit_product(self):
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите продукт для редактирования")
            return
        
        item = self.products_tree.item(selection[0])
        product_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM products WHERE product_id = %s", (product_id,), fetch=True)
        if result:
            product = result[0]
            self.show_input_dialog("Редактирование продукции",
                                  ["Название", "Категория", "Описание", "Единица измерения", "Текущий запас", "Минимальный запас", "Себестоимость", "Цена продажи"],
                                  lambda data: self.db.execute_query(
                                      "UPDATE products SET product_name=%s, product_category=%s, description=%s, unit=%s, current_stock=%s, min_stock_level=%s, production_cost=%s, selling_price=%s WHERE product_id=%s",
                                      (*data, product_id)
                                  ), self.load_products_data,
                                  initial_data=[
                                      product['product_name'], product['product_category'],
                                      product['description'], product['unit'],
                                      product['current_stock'], product['min_stock_level'],
                                      product['production_cost'], product['selling_price']
                                  ])
    
    def delete_product(self):
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите продукт для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранный продукт?"):
            item = self.products_tree.item(selection[0])
            product_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM products WHERE product_id = %s", (product_id,))
            if success:
                self.load_products_data()
                messagebox.showinfo("Успех", "Продукт удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления продукта")
    
    def add_client(self):
        self.show_input_dialog("Добавление клиента",
                              ["Название", "Контактное лицо", "Телефон", "Email", "Адрес", "Тип клиента", "Скидка (%)"],
                              lambda data: self.db.execute_query(
                                  "INSERT INTO clients (client_name, contact_person, phone, email, address, client_type, discount) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                                  data
                              ), self.load_clients_data)
    
    def edit_client(self):
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите клиента для редактирования")
            return
        
        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM clients WHERE client_id = %s", (client_id,), fetch=True)
        if result:
            client = result[0]
            self.show_input_dialog("Редактирование клиента",
                                  ["Название", "Контактное лицо", "Телефон", "Email", "Адрес", "Тип клиента", "Скидка (%)"],
                                  lambda data: self.db.execute_query(
                                      "UPDATE clients SET client_name=%s, contact_person=%s, phone=%s, email=%s, address=%s, client_type=%s, discount=%s WHERE client_id=%s",
                                      (*data, client_id)
                                  ), self.load_clients_data,
                                  initial_data=[
                                      client['client_name'], client['contact_person'],
                                      client['phone'], client['email'], client['address'],
                                      client['client_type'], client['discount']
                                  ])
    
    def delete_client(self):
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите клиента для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранного клиента?"):
            item = self.clients_tree.item(selection[0])
            client_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM clients WHERE client_id = %s", (client_id,))
            if success:
                self.load_clients_data()
                messagebox.showinfo("Успех", "Клиент удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления клиента")
    
    def add_purchase_order(self):
        self.show_order_dialog("purchase")
    
    def edit_purchase_order(self):
        selection = self.purchase_orders_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите заказ для редактирования")
            return
        
        item = self.purchase_orders_tree.item(selection[0])
        order_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM purchase_orders WHERE purchase_id = %s", (order_id,), fetch=True)
        if result:
            order = result[0]
            self.show_order_dialog("purchase", order)
    
    def delete_purchase_order(self):
        selection = self.purchase_orders_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите заказ для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранный заказ?"):
            item = self.purchase_orders_tree.item(selection[0])
            order_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM purchase_orders WHERE purchase_id = %s", (order_id,))
            if success:
                self.load_purchase_orders_data()
                messagebox.showinfo("Успех", "Заказ удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления заказа")
    
    def add_sales_order(self):
        self.show_order_dialog("sales")
    
    def edit_sales_order(self):
        selection = self.sales_orders_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите заказ для редактирования")
            return
        
        item = self.sales_orders_tree.item(selection[0])
        order_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM sales_orders WHERE order_id = %s", (order_id,), fetch=True)
        if result:
            order = result[0]
            self.show_order_dialog("sales", order)
    
    def delete_sales_order(self):
        selection = self.sales_orders_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите заказ для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранный заказ?"):
            item = self.sales_orders_tree.item(selection[0])
            order_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM sales_orders WHERE order_id = %s", (order_id,))
            if success:
                self.load_sales_orders_data()
                messagebox.showinfo("Успех", "Заказ удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления заказа")
    
    def add_production(self):
        self.show_production_dialog()
    
    def edit_production(self):
        selection = self.production_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите партию для редактирования")
            return
        
        item = self.production_tree.item(selection[0])
        batch_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM production_batches WHERE batch_id = %s", (batch_id,), fetch=True)
        if result:
            batch = result[0]
            self.show_production_dialog(batch)
    
    def delete_production(self):
        selection = self.production_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите партию для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранную партию?"):
            item = self.production_tree.item(selection[0])
            batch_id = item['values'][0]
            
            success = self.db.execute_query("DELETE FROM production_batches WHERE batch_id = %s", (batch_id,))
            if success:
                self.load_production_data()
                messagebox.showinfo("Успех", "Партия удалена")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления партии")
    
    def show_order_dialog(self, order_type, order_data=None):
        """Диалог для создания/редактирования заказов с выпадающими списками"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление заказа на закупку" if order_type == "purchase" else "Добавление заказа на продажу")
        dialog.geometry("500x600")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ThemeManager.apply_modern_theme(dialog)
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        fields = []
        
        if order_type == "purchase":
            suppliers = self.db.execute_query("SELECT supplier_id, name FROM suppliers ORDER BY name", fetch=True)
            supplier_options = [f"{s['supplier_id']}: {s['name']}" for s in suppliers]
            materials = self.db.execute_query("SELECT material_id, material_name FROM raw_materials ORDER BY material_name", fetch=True)
            material_options = [f"{m['material_id']}: {m['material_name']}" for m in materials]
            
            fields = [
                ("Номер заказа", "entry", "order_number"),
                ("Поставщик", "combobox", "supplier_id", supplier_options),
                ("Сырье", "combobox", "material_id", material_options),
                ("Количество", "entry", "quantity"),
                ("Цена за единицу", "entry", "unit_price"),
                ("Дата заказа", "entry", "order_date"),
                ("Дата доставки", "entry", "delivery_date"),
                ("Статус", "combobox", "status", ["pending", "confirmed", "in_progress", "completed", "cancelled"]),
                ("Примечания", "entry", "notes")
            ]
        else:
            clients = self.db.execute_query("SELECT client_id, client_name FROM clients ORDER BY client_name", fetch=True)
            client_options = [f"{c['client_id']}: {c['client_name']}" for c in clients]
            products = self.db.execute_query("SELECT product_id, product_name FROM products ORDER BY product_name", fetch=True)
            product_options = [f"{p['product_id']}: {p['product_name']}" for p in products]
            
            fields = [
                ("Номер заказа", "entry", "order_number"),
                ("Клиент", "combobox", "client_id", client_options),
                ("Продукт", "combobox", "product_id", product_options),
                ("Количество", "entry", "quantity"),
                ("Цена за единицу", "entry", "unit_price"),
                ("Дата заказа", "entry", "order_date"),
                ("Дата доставки", "entry", "delivery_date"),
                ("Статус", "combobox", "status", ["pending", "confirmed", "in_progress", "completed", "cancelled"]),
                ("Примечания", "entry", "notes")
            ]
        
        entries = {}
        for i, (label, field_type, key, *options) in enumerate(fields):
            ttk.Label(main_frame, text=label + ":", font=("Segoe UI", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            if field_type == "entry":
                entry = ttk.Entry(main_frame, width=30, font=("Segoe UI", 10))
                entry.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = entry
            elif field_type == "combobox":
                combo = ttk.Combobox(main_frame, values=options[0], state="readonly", width=27)
                combo.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = combo
            
            if order_data:
                if key == "order_number":
                    entries[key].insert(0, order_data['order_number'])
                elif key == "supplier_id":
                    combo.set(f"{order_data['supplier_id']}: {self.get_supplier_name(order_data['supplier_id'])}")
                elif key == "material_id":
                    combo.set(f"{order_data['material_id']}: {self.get_material_name(order_data['material_id'])}")
                elif key == "client_id":
                    combo.set(f"{order_data['client_id']}: {self.get_client_name(order_data['client_id'])}")
                elif key == "product_id":
                    combo.set(f"{order_data['product_id']}: {self.get_product_name(order_data['product_id'])}")
                elif key == "quantity":
                    entries[key].insert(0, order_data['quantity'])
                elif key == "unit_price":
                    entries[key].insert(0, order_data['unit_price'])
                elif key == "order_date":
                    entries[key].insert(0, order_data['order_date'])
                elif key == "delivery_date":
                    if order_data['delivery_date']:
                        entries[key].insert(0, order_data['delivery_date'])
                elif key == "status":
                    combo.set(order_data['status'])
                elif key == "notes":
                    if order_data['notes']:
                        entries[key].insert(0, order_data['notes'])
        
        if not order_data:
            order_prefix = "PUR" if order_type == "purchase" else "SALE"
            order_number = f"{order_prefix}-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            entries["order_number"].insert(0, order_number)
            entries["order_date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        def save_order():
            try:
                data = {}
                for key, widget in entries.items():
                    if isinstance(widget, ttk.Combobox):
                        value = widget.get()
                        if key in ["supplier_id", "material_id", "client_id", "product_id"]:
                            data[key] = int(value.split(":")[0].strip())
                        else:
                            data[key] = value
                    else:
                        data[key] = widget.get()
                
                if not data['order_number'] or not data['quantity'] or not data['unit_price']:
                    messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
                    return
                
                is_valid, date_message = DateValidator.validate_dates(
                    data['order_date'], 
                    data['delivery_date'],
                    "delivery"
                )
                if not is_valid:
                    messagebox.showerror("Ошибка", date_message)
                    return
                
                quantity = float(data['quantity'])
                unit_price = float(data['unit_price'])
                total_amount = quantity * unit_price
                
                if order_type == "purchase":
                    if order_data:
                        success = self.db.execute_query("""
                            UPDATE purchase_orders SET 
                            order_number=%s, supplier_id=%s, material_id=%s, quantity=%s, 
                            unit_price=%s, total_amount=%s, order_date=%s, delivery_date=%s, 
                            status=%s, notes=%s WHERE purchase_id=%s
                        """, (
                            data['order_number'], data['supplier_id'], data['material_id'],
                            quantity, unit_price, total_amount, data['order_date'],
                            data['delivery_date'], data['status'], data['notes'], order_data['purchase_id']
                        ))
                    else:
                        success = self.db.execute_query("""
                            INSERT INTO purchase_orders 
                            (order_number, supplier_id, material_id, quantity, unit_price, 
                             total_amount, order_date, delivery_date, status, notes, created_by) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """, (
                            data['order_number'], data['supplier_id'], data['material_id'],
                            quantity, unit_price, total_amount, data['order_date'],
                            data['delivery_date'], data['status'], data['notes'], self.user['user_id']
                        ))
                else:
                    if order_data:
                        success = self.db.execute_query("""
                            UPDATE sales_orders SET 
                            order_number=%s, client_id=%s, product_id=%s, quantity=%s, 
                            unit_price=%s, total_amount=%s, order_date=%s, delivery_date=%s, 
                            status=%s, notes=%s WHERE order_id=%s
                        """, (
                            data['order_number'], data['client_id'], data['product_id'],
                            quantity, unit_price, total_amount, data['order_date'],
                            data['delivery_date'], data['status'], data['notes'], order_data['order_id']
                        ))
                    else:
                        success = self.db.execute_query("""
                            INSERT INTO sales_orders 
                            (order_number, client_id, product_id, quantity, unit_price, 
                             total_amount, order_date, delivery_date, status, notes, created_by) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """, (
                            data['order_number'], data['client_id'], data['product_id'],
                            quantity, unit_price, total_amount, data['order_date'],
                            data['delivery_date'], data['status'], data['notes'], self.user['user_id']
                        ))
                
                if success:
                    if order_type == "purchase":
                        self.load_purchase_orders_data()
                    else:
                        self.load_sales_orders_data()
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Заказ сохранен")
                else:
                    messagebox.showerror("Ошибка", "Ошибка сохранения заказа")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=save_order).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='left', padx=10)
    
    def show_production_dialog(self, batch_data=None):
        """Диалог для создания/редактирования производственных партий"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование производственной партии" if batch_data else "Добавление производственной партии")
        dialog.geometry("500x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ThemeManager.apply_modern_theme(dialog)
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        products = self.db.execute_query("SELECT product_id, product_name FROM products ORDER BY product_name", fetch=True)
        product_options = [f"{p['product_id']}: {p['product_name']}" for p in products]
        
        fields = [
            ("Номер партии", "entry", "batch_number"),
            ("Продукт", "combobox", "product_id", product_options),
            ("Плановое количество", "entry", "planned_quantity"),
            ("Фактическое количество", "entry", "actual_quantity"),
            ("Дата производства", "entry", "production_date"),
            ("Дата завершения", "entry", "completion_date"),
            ("Статус", "combobox", "status", ["planned", "in_progress", "completed", "cancelled"]),
            ("Примечания", "entry", "notes")
        ]
        
        entries = {}
        for i, (label, field_type, key, *options) in enumerate(fields):
            ttk.Label(main_frame, text=label + ":", font=("Segoe UI", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            if field_type == "entry":
                entry = ttk.Entry(main_frame, width=30, font=("Segoe UI", 10))
                entry.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = entry
            elif field_type == "combobox":
                combo = ttk.Combobox(main_frame, values=options[0], state="readonly", width=27)
                combo.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = combo
            
            if batch_data:
                if key == "batch_number":
                    entries[key].insert(0, batch_data['batch_number'])
                elif key == "product_id":
                    combo.set(f"{batch_data['product_id']}: {self.get_product_name(batch_data['product_id'])}")
                elif key == "planned_quantity":
                    entries[key].insert(0, batch_data['planned_quantity'])
                elif key == "actual_quantity":
                    if batch_data['actual_quantity']:
                        entries[key].insert(0, batch_data['actual_quantity'])
                elif key == "production_date":
                    entries[key].insert(0, batch_data['production_date'])
                elif key == "completion_date":
                    if batch_data['completion_date']:
                        entries[key].insert(0, batch_data['completion_date'])
                elif key == "status":
                    combo.set(batch_data['status'])
                elif key == "notes":
                    if batch_data['notes']:
                        entries[key].insert(0, batch_data['notes'])
        
        if not batch_data:
            batch_number = f"BATCH-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            entries["batch_number"].insert(0, batch_number)
            entries["production_date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
            entries["status"].set("planned")
        
        def save_batch():
            try:
                data = {}
                for key, widget in entries.items():
                    if isinstance(widget, ttk.Combobox):
                        value = widget.get()
                        if key == "product_id":
                            data[key] = int(value.split(":")[0].strip())
                        else:
                            data[key] = value
                    else:
                        data[key] = widget.get()
                
                if not data['batch_number'] or not data['planned_quantity']:
                    messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
                    return
                is_valid, date_message = DateValidator.validate_dates(
                    data['production_date'], 
                    data['completion_date'],
                    "completion"
                )
                if not is_valid:
                    messagebox.showerror("Ошибка", date_message)
                    return
                
                if batch_data:
                    success = self.db.execute_query("""
                        UPDATE production_batches SET 
                        batch_number=%s, product_id=%s, planned_quantity=%s, actual_quantity=%s, 
                        production_date=%s, completion_date=%s, status=%s, notes=%s WHERE batch_id=%s
                    """, (
                        data['batch_number'], data['product_id'], data['planned_quantity'],
                        data['actual_quantity'] if data['actual_quantity'] else None,
                        data['production_date'], data['completion_date'] if data['completion_date'] else None,
                        data['status'], data['notes'], batch_data['batch_id']
                    ))
                else:
                    success = self.db.execute_query("""
                        INSERT INTO production_batches 
                        (batch_number, product_id, planned_quantity, actual_quantity, 
                         production_date, completion_date, status, notes, created_by) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        data['batch_number'], data['product_id'], data['planned_quantity'],
                        data['actual_quantity'] if data['actual_quantity'] else None,
                        data['production_date'], data['completion_date'] if data['completion_date'] else None,
                        data['status'], data['notes'], self.user['user_id']
                    ))
                
                if success:
                    self.load_production_data()
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Производственная партия сохранена")
                else:
                    messagebox.showerror("Ошибка", "Ошибка сохранения партии")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=save_batch).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='left', padx=10)
    
    def add_user(self):
        if self.user['role'] not in ['admin']:
            messagebox.showerror("Ошибка", "Недостаточно прав для добавления пользователей")
            return
        
        self.show_user_dialog()
    
    def edit_user(self):
        if self.user['role'] not in ['admin']:
            messagebox.showerror("Ошибка", "Недостаточно прав для редактирования пользователей")
            return
        
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите пользователя для редактирования")
            return
        
        item = self.users_tree.item(selection[0])
        user_id = item['values'][0]
        
        result = self.db.execute_query("SELECT * FROM users WHERE user_id = %s", (user_id,), fetch=True)
        if result:
            user = result[0]
            self.show_user_dialog(user)
    
    def delete_user(self):
        if self.user['role'] not in ['admin']:
            messagebox.showerror("Ошибка", "Недостаточно прав для удаления пользователей")
            return
        
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите пользователя для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранного пользователя?"):
            item = self.users_tree.item(selection[0])
            user_id = item['values'][0]
            
            if user_id == self.user['user_id']:
                messagebox.showerror("Ошибка", "Нельзя удалить самого себя!")
                return
            
            success = self.db.execute_query("DELETE FROM users WHERE user_id = %s", (user_id,))
            if success:
                self.load_users_data()
                messagebox.showinfo("Успех", "Пользователь удален")
            else:
                messagebox.showerror("Ошибка", "Ошибка удаления пользователя")
    
    def show_user_dialog(self, user_data=None):
        """Диалог для создания/редактирования пользователей с выбором роли"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование пользователя" if user_data else "Добавление пользователя")
        dialog.geometry("400x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ThemeManager.apply_modern_theme(dialog)
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        fields = [
            ("Логин", "entry", "username"),
            ("Пароль", "entry", "password"),
            ("ФИО", "entry", "full_name"),
            ("Email", "entry", "email"),
            ("Телефон", "entry", "phone"),
            ("Роль", "combobox", "role", ["user", "manager", "admin"])
        ]
        
        entries = {}
        for i, (label, field_type, key, *options) in enumerate(fields):
            ttk.Label(main_frame, text=label + ":", font=("Times New Roman", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            if field_type == "entry":
                if key == "password":
                    entry = ttk.Entry(main_frame, width=30, font=("Times New Roman", 10), show="•")
                else:
                    entry = ttk.Entry(main_frame, width=30, font=("Times New Roman", 10))
                entry.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = entry
            elif field_type == "combobox":
                combo = ttk.Combobox(main_frame, values=options[0], state="readonly", width=27)
                combo.grid(row=i, column=1, pady=8, padx=10)
                entries[key] = combo
            if user_data:
                if key == "username":
                    entries[key].insert(0, user_data['username'])
                elif key == "password":
                    pass
                elif key == "full_name":
                    entries[key].insert(0, user_data['full_name'])
                elif key == "email":
                    entries[key].insert(0, user_data['email'] if user_data['email'] else "")
                elif key == "phone":
                    entries[key].insert(0, user_data['phone'] if user_data['phone'] else "")
                elif key == "role":
                    combo.set(user_data['role'])
        
        def save_user():
            try:
                data = {}
                for key, widget in entries.items():
                    data[key] = widget.get()
                
                if not data['username'] or not data['full_name'] or not data['role']:
                    messagebox.showerror("Ошибка", "Заполните все обязательные поля!")
                    return
                
                if not user_data and not data['password']:
                    messagebox.showerror("Ошибка", "Для нового пользователя необходимо указать пароль!")
                    return
                
                if user_data:
                    if data['password']:
                        hashed_password = self.db.hash_password(data['password'])
                        success = self.db.execute_query("""
                            UPDATE users SET username=%s, password=%s, full_name=%s, email=%s, phone=%s, role=%s WHERE user_id=%s
                        """, (
                            data['username'], hashed_password, data['full_name'],
                            data['email'], data['phone'], data['role'], user_data['user_id']
                        ))
                    else:
                        success = self.db.execute_query("""
                            UPDATE users SET username=%s, full_name=%s, email=%s, phone=%s, role=%s WHERE user_id=%s
                        """, (
                            data['username'], data['full_name'], data['email'],
                            data['phone'], data['role'], user_data['user_id']
                        ))
                else:
                    hashed_password = self.db.hash_password(data['password'])
                    success = self.db.execute_query("""
                        INSERT INTO users (username, password, full_name, email, phone, role) 
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        data['username'], hashed_password, data['full_name'],
                        data['email'], data['phone'], data['role']
                    ))
                
                if success:
                    self.load_users_data()
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Пользователь сохранен")
                else:
                    messagebox.showerror("Ошибка", "Ошибка сохранения пользователя")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=save_user).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='left', padx=10)
    
    def get_supplier_name(self, supplier_id):
        result = self.db.execute_query("SELECT name FROM suppliers WHERE supplier_id = %s", (supplier_id,), fetch=True)
        return result[0]['name'] if result else "Неизвестно"
    
    def get_material_name(self, material_id):
        result = self.db.execute_query("SELECT material_name FROM raw_materials WHERE material_id = %s", (material_id,), fetch=True)
        return result[0]['material_name'] if result else "Неизвестно"
    
    def get_client_name(self, client_id):
        result = self.db.execute_query("SELECT client_name FROM clients WHERE client_id = %s", (client_id,), fetch=True)
        return result[0]['client_name'] if result else "Неизвестно"
    
    def get_product_name(self, product_id):
        result = self.db.execute_query("SELECT product_name FROM products WHERE product_id = %s", (product_id,), fetch=True)
        return result[0]['product_name'] if result else "Неизвестно"
    
    def show_input_dialog(self, title, fields, save_callback, refresh_callback, initial_data=None):
        """Универсальный диалог для ввода данных"""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ThemeManager.apply_modern_theme(dialog)
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        entries = []
        for i, field in enumerate(fields):
            ttk.Label(main_frame, text=field + ":", font=("Times New Roman", 10)).grid(
                row=i, column=0, sticky="w", pady=8, padx=5
            )
            
            entry = ttk.Entry(main_frame, width=30, font=("Times New Roman", 10))
            entry.grid(row=i, column=1, pady=8, padx=10)
            
            if initial_data and i < len(initial_data):
                entry.insert(0, str(initial_data[i]))
            
            entries.append(entry)
        
        def save():
            data = [entry.get() for entry in entries]
            if all(data[:3]):  
                try:
                    if save_callback(data):
                        refresh_callback()
                        dialog.destroy()
                        messagebox.showinfo("Успех", "Данные сохранены")
                    else:
                        messagebox.showerror("Ошибка", "Ошибка сохранения данных")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Ошибка базы данных: {str(e)}")
            else:
                messagebox.showwarning("Предупреждение", "Заполните обязательные поля")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=save).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='left', padx=10)
    
    def export_data(self):
        """Экспорт всех данных в текстовый файл"""
        try:
            filename = f"export_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 50 + "\n")
                f.write("ЭКСПОРТ ДАННЫХ ПРОИЗВОДСТВЕННОЙ СИСТЕМЫ\n")
                f.write(f"Дата экспорта: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                
                f.write("ПОСТАВЩИКИ:\n")
                f.write("-" * 30 + "\n")
                suppliers = self.db.execute_query("SELECT * FROM suppliers", fetch=True)
                for supplier in suppliers:
                    f.write(f"Название: {supplier['name']}\n")
                    f.write(f"Контакт: {supplier['contact_person']}\n")
                    f.write(f"Телефон: {supplier['phone']}\n")
                    f.write(f"Email: {supplier['email']}\n")
                    f.write(f"Адрес: {supplier['address']}\n")
                    f.write(f"Специализация: {supplier['specialization']}\n")
                    f.write("\n")
                
                f.write("\nПРОДУКЦИЯ:\n")
                f.write("-" * 30 + "\n")
                products = self.db.execute_query("SELECT * FROM products", fetch=True)
                for product in products:
                    f.write(f"Название: {product['product_name']}\n")
                    f.write(f"Категория: {product['product_category']}\n")
                    f.write(f"Описание: {product['description']}\n")
                    f.write(f"Запас: {product['current_stock']} {product['unit']}\n")
                    f.write(f"Себестоимость: {product['production_cost']} руб.\n")
                    f.write(f"Цена продажи: {product['selling_price']} руб.\n")
                    f.write("\n")
                
                f.write("\nЗАКАЗЫ НА ПРОДАЖУ:\n")
                f.write("-" * 30 + "\n")
                orders = self.db.execute_query("""
                    SELECT so.order_number, c.client_name, p.product_name, so.quantity, so.total_amount, so.status
                    FROM sales_orders so
                    JOIN clients c ON so.client_id = c.client_id
                    JOIN products p ON so.product_id = p.product_id
                    ORDER BY so.order_date DESC
                """, fetch=True)
                for order in orders:
                    f.write(f"Заказ: {order['order_number']}\n")
                    f.write(f"Клиент: {order['client_name']}\n")
                    f.write(f"Продукт: {order['product_name']}\n")
                    f.write(f"Количество: {order['quantity']}\n")
                    f.write(f"Сумма: {order['total_amount']} руб.\n")
                    f.write(f"Статус: {order['status']}\n")
                    f.write("\n")
            
            messagebox.showinfo("Экспорт", f"Данные экспортированы в файл: {filename}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта: {e}")
    
    def export_table_data(self, table_name):
        """Экспорт данных конкретной таблицы"""
        try:
            filename = f"export_{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            tree_attr = f"{table_name}_tree"
            if hasattr(self, tree_attr):
                tree = getattr(self, tree_attr)
                
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"ЭКСПОРТ ДАННЫХ: {table_name.upper()}\n")
                    f.write(f"Дата экспорта: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    
                    columns = tree['columns']
                    headers = [tree.heading(col)['text'] for col in columns]
                    f.write("\t".join(headers) + "\n")
                    
                    for item in tree.get_children():
                        values = tree.item(item)['values']
                        f.write("\t".join(str(v) for v in values) + "\n")
                
                messagebox.showinfo("Экспорт", f"Данные таблицы '{table_name}' экспортированы в файл: {filename}")
            else:
                messagebox.showerror("Ошибка", f"Таблица '{table_name}' не найдена")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта: {e}")
    
    def generate_stock_report(self):
        """Генерация отчета по запасам"""
        try:
            result = self.db.execute_query("""
                SELECT material_name, current_stock, min_stock_level, 
                       CASE WHEN current_stock < min_stock_level THEN 'НИЗКИЙ'
                            WHEN current_stock < min_stock_level * 1.5 THEN 'СРЕДНИЙ' 
                            ELSE 'ДОСТАТОЧНЫЙ' END as stock_status
                FROM raw_materials
                UNION ALL
                SELECT product_name, current_stock, min_stock_level,
                       CASE WHEN current_stock < min_stock_level THEN 'НИЗКИЙ'
                            WHEN current_stock < min_stock_level * 1.5 THEN 'СРЕДНИЙ'
                            ELSE 'ДОСТАТОЧНЫЙ' END as stock_status
                FROM products
                ORDER BY stock_status, material_name
            """, fetch=True)
            
            if result:
                report_text = "📊 ОТЧЕТ ПО ЗАПАСАМ\n\n"
                for row in result:
                    report_text += f"{row['material_name']}: {row['current_stock']} ({row['stock_status']})\n"
                
                self.show_report_window("Отчет по запасам", report_text)
            else:
                messagebox.showinfo("Информация", "Нет данных для отчета по запасам")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка генерации отчета: {e}")
    
    def generate_orders_report(self):
        """Генерация отчета по заказам"""
        try:
            result = self.db.execute_query("""
                SELECT 'ЗАКАЗЫ НА ПРОДАЖУ' as type, status, COUNT(*) as count,
                       ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM sales_orders)), 1) as percentage
                FROM sales_orders
                GROUP BY status
                UNION ALL
                SELECT 'ЗАКАЗЫ НА ЗАКУПКУ' as type, status, COUNT(*) as count,
                       ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM purchase_orders)), 1) as percentage
                FROM purchase_orders
                GROUP BY status
            """, fetch=True)
            
            if result:
                report_text = "📋 ОТЧЕТ ПО ЗАКАЗАМ\n\n"
                for row in result:
                    report_text += f"{row['type']} - {row['status']}: {row['count']} ({row['percentage']}%)\n"
                
                self.show_report_window("Отчет по заказам", report_text)
            else:
                messagebox.showinfo("Информация", "Нет данных для отчета по заказам")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка генерации отчета: {e}")
    
    def generate_financial_report(self):
        """Генерация финансового отчета"""
        try:
            sales_result = self.db.execute_query("""
                SELECT SUM(total_amount) as total_sales
                FROM sales_orders WHERE status = 'completed'
            """, fetch=True)
            
            purchase_result = self.db.execute_query("""
                SELECT SUM(total_amount) as total_purchases
                FROM purchase_orders WHERE status = 'completed'
            """, fetch=True)
            
            if sales_result and purchase_result:
                total_sales = sales_result[0]['total_sales'] or 0
                total_purchases = purchase_result[0]['total_purchases'] or 0
                profit = total_sales - total_purchases
                
                report_text = f"💰 ФИНАНСОВЫЙ ОТЧЕТ\n\n"
                report_text += f"📈 Общие продажи: {total_sales:,.2f} руб.\n"
                report_text += f"📉 Общие закупки: {total_purchases:,.2f} руб.\n"
                report_text += f"💵 Общая прибыль: {profit:,.2f} руб.\n"
                
                if total_purchases > 0:
                    margin = (profit / total_purchases) * 100
                    report_text += f"📊 Маржа: {margin:.1f}%\n"
                
                self.show_report_window("Финансовый отчет", report_text)
            else:
                messagebox.showinfo("Информация", "Нет данных для финансового отчета")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка генерации отчета: {e}")
    
    def generate_sales_analytics(self):
        """Аналитика продаж"""
        try:
            result = self.db.execute_query("""
                SELECT p.product_name, COUNT(*) as order_count, 
                       SUM(so.quantity) as total_quantity, SUM(so.total_amount) as total_sales
                FROM sales_orders so
                JOIN products p ON so.product_id = p.product_id
                WHERE so.status = 'completed'
                GROUP BY p.product_name
                ORDER BY total_sales DESC
            """, fetch=True)
            
            if result:
                report_text = "📈 АНАЛИТИКА ПРОДАЖ\n\n"
                for row in result:
                    report_text += f"   {row['product_name']}\n"
                    report_text += f"   Заказов: {row['order_count']}\n"
                    report_text += f"   Количество: {row['total_quantity']}\n"
                    report_text += f"   Объем продаж: {row['total_sales']:,.2f} руб.\n\n"
                
                self.show_report_window("Аналитика продаж", report_text)
            else:
                messagebox.showinfo("Информация", "Нет данных для аналитики продаж")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка генерации аналитики: {e}")
    
    def show_report_window(self, title, content):
        """Показ окна с отчетом"""
        report_window = tk.Toplevel(self.root)
        report_window.title(title)
        report_window.geometry("600x400")
        
        text_widget = scrolledtext.ScrolledText(report_window, wrap=tk.WORD, font=("Times New Roman", 10), fg="#000000")
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, content)
        text_widget.config(state='disabled')
    
    def refresh_all(self):
        """Обновление всех данных"""
        self.load_dashboard_data()
        if self.user['role'] in ['admin', 'manager']:
            self.load_suppliers_data()
            self.load_materials_data()
            self.load_products_data()
            self.load_clients_data()
            self.load_purchase_orders_data()
            self.load_sales_orders_data()
            self.load_production_data()
        if self.user['role'] in ['admin']:
            self.load_users_data()
        
        messagebox.showinfo("Обновление", "Все данные обновлены")
    
    def show_about(self):
        """О программе"""
        about_text = f"""
 Производственная система управления (MySQL)

Версия: 5.0
Разработчик: Производственная компания
База данных: MySQL Workbench

Текущий пользователь: {self.user['full_name']}
Роль: {self.user['role']}

Функциональность:
• Управление поставщиками
• Учет сырья и материалов  
• Управление продукцией
• Работа с клиентами
• Заказы на закупку сырья
• Заказы на продажу продукции
• Управление производством
• Аналитика и отчетность
• Экспорт данных

Система ролей:
• User - просмотр панели управления
• Manager - управление поставщиками и заказами  
• Admin - полный доступ ко всем функциям

Валидация данных:
• Проверка логики дат
• Валидация обязательных полей
• Контроль прав доступа
"""
        messagebox.showinfo("О программе", about_text)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = LoginWindow()
    app.run()