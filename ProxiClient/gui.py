# gui.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import webbrowser


class ProxyClientGUI:
    """Графический интерфейс приложения"""

    def __init__(self, config, api_client, logger):
        self.config = config
        self.api_client = api_client
        self.logger = logger

        self.root = tk.Tk()
        self.root.title("Proxy Client")
        self.root.geometry("600x600")
        self.root.resizable(False, False)

        self.token_var = tk.StringVar(value=self.config.get_last_token())
        self.current_connection = None
        self.is_connected = False

        self.create_widgets()

        if self.config.get_last_token():
            self.check_token_status()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        """Создание всех элементов интерфейса"""
        # Заголовок
        title_label = tk.Label(self.root, text="🔌 PROXY CLIENT",
                               font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=15)

        # Описание
        desc_label = tk.Label(self.root, text="Введите токен, полученный в веб-интерфейсе",
                              font=("Arial", 10), fg="gray")
        desc_label.pack()

        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill='both', expand=True)

        # Фрейм токена
        self.create_token_frame(main_frame)

        # Кнопки подключения
        self.create_button_frame(main_frame)

        # Фрейм статуса
        self.create_status_frame(main_frame)

        # Фрейм информации
        self.create_info_frame(main_frame)

        # Фрейм лога
        self.create_log_frame(main_frame)

        # Статус-бар
        self.create_status_bar()

    def create_token_frame(self, parent):
        """Создание фрейма для ввода токена"""
        token_frame = ttk.LabelFrame(parent, text="🔑 Токен доступа", padding=10)
        token_frame.pack(fill='x', padx=10, pady=10)

        # Фрейм для поля и кнопок
        entry_frame = ttk.Frame(token_frame)
        entry_frame.pack(fill='x', padx=5, pady=5)

        self.token_entry = ttk.Entry(entry_frame, textvariable=self.token_var,
                                     font=("Courier", 11), width=45)
        self.token_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))

        # Кнопка вставки
        paste_btn = ttk.Button(entry_frame, text="📋 Вставить", command=self.paste_token, width=10)
        paste_btn.pack(side='right')

        # Кнопка очистки
        clear_btn = ttk.Button(entry_frame, text="🗑 Очистить", command=self.clear_token, width=10)
        clear_btn.pack(side='right', padx=2)

        # Кнопка получения токена в браузере
        get_token_btn = ttk.Button(token_frame, text="🌐 ПОЛУЧИТЬ ТОКЕН В БРАУЗЕРЕ",
                                   command=self.open_web_interface, width=45)
        get_token_btn.pack(pady=10)

    def create_button_frame(self, parent):
        """Создание фрейма с кнопками"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(pady=15)

        self.connect_btn = ttk.Button(button_frame, text="🔌 ПОДКЛЮЧИТЬСЯ",
                                      command=self.connect, width=22)
        self.connect_btn.pack(side='left', padx=5)

        self.disconnect_btn = ttk.Button(button_frame, text="❌ ОТКЛЮЧИТЬСЯ",
                                         command=self.disconnect, width=22,
                                         state='disabled')
        self.disconnect_btn.pack(side='left', padx=5)

    def create_status_frame(self, parent):
        """Создание фрейма статуса"""
        status_frame = ttk.LabelFrame(parent, text="📊 Статус", padding=10)
        status_frame.pack(fill='x', padx=10, pady=10)

        self.status_label = tk.Label(status_frame, text="⏳ Ожидание токена",
                                     font=("Arial", 10), fg="gray")
        self.status_label.pack()

    def create_info_frame(self, parent):
        """Создание фрейма информации о подключении"""
        info_frame = ttk.LabelFrame(parent, text="📡 Информация о подключении", padding=10)
        info_frame.pack(fill='x', padx=10, pady=10)

        self.info_text = tk.Text(info_frame, height=10, font=("Courier", 9),
                                 wrap=tk.WORD, bg="#f8f9fa", fg="#333333")
        scrollbar = ttk.Scrollbar(info_frame, orient='vertical', command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        self.info_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        self.info_text.insert('end', "Ожидание подключения...")
        self.info_text.config(state='disabled')

    def create_log_frame(self, parent):
        """Создание фрейма лога"""
        log_frame = ttk.LabelFrame(parent, text="📋 Лог", padding=10)
        log_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.log_text = tk.Text(log_frame, height=6, font=("Courier", 8),
                                wrap=tk.WORD, bg="#f5f5f5", fg="#333333")
        scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        self.log_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Устанавливаем виджет для логгера
        self.logger.set_log_widget(self.log_text)

        clear_btn = ttk.Button(log_frame, text="Очистить лог", command=self.clear_log, width=15)
        clear_btn.pack(pady=5)

    def create_status_bar(self):
        """Создание статус-бара"""
        self.status_bar = tk.Label(self.root, text="✅ Готов к работе",
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                   bg="#e8f5e9")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status(self, text, color="gray"):
        """Обновление статуса"""
        self.status_label.config(text=text, fg=color)
        self.status_bar.config(text=text)

    def update_info(self, text):
        """Обновление информационного поля"""
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, 'end')
        self.info_text.insert('end', text)
        self.info_text.config(state='disabled')

    def clear_log(self):
        """Очистка лога"""
        self.logger.clear()
        self.update_status("Лог очищен", "green")

    def paste_token(self):
        """Вставить токен из буфера обмена"""
        try:
            token = self.root.clipboard_get().strip()
            if token:
                self.token_var.set(token)
                self.logger.info(f"Токен вставлен: {token[:20]}...")
                self.update_status("Токен вставлен, проверяю...", "green")
                self.check_token_status()
            else:
                self.logger.error("Ошибка", "Буфер обмена пуст")
        except tk.TclError:
            self.logger.error("Ошибка", "Не удалось получить данные из буфера обмена")
        except Exception as e:
            self.logger.error("Ошибка", f"Не удалось вставить токен: {str(e)}")

    def clear_token(self):
        """Очистить поле токена"""
        self.token_var.set("")
        self.update_status("Токен очищен", "gray")
        self.logger.info("Поле токена очищено")

    def open_web_interface(self):
        """Открыть веб-интерфейс в браузере"""
        try:
            webbrowser.open(self.config.get_web_url())
            self.logger.info(f"Открыт веб-интерфейс: {self.config.get_web_url()}")
        except Exception as e:
            self.logger.error("Ошибка", "Не удалось открыть браузер", str(e))

    def check_token_status(self):
        """Проверить статус токена"""
        token = self.token_var.get().strip()
        if not token:
            return

        self.update_status("Проверка токена...", "orange")

        def check():
            try:
                status_code, data = self.api_client.check_token_status(token)

                # Отладка
                print(f"📡 Проверка токена: {self.api_client.api_url}/token/{token}/status/")
                print(f"📊 Статус: {status_code}")
                print(f"📄 Ответ: {data}")

                if status_code == 200 and data.get('is_valid'):
                    self.root.after(0, lambda: self.update_status(
                        f"✅ Токен действителен ({data['status']})", "green"))
                elif status_code == 200 and not data.get('is_valid'):
                    reason = data.get('status', 'недействителен')
                    self.root.after(0, lambda: self.update_status(
                        f"❌ {reason}", "red"))
                else:
                    error_msg = data.get('message', f'Ошибка {status_code}')
                    self.root.after(0, lambda: self.update_status(
                        f"❌ {error_msg}", "red"))

            except Exception as e:
                print(f"❌ Исключение: {e}")
                self.root.after(0, lambda: self.update_status(
                    f"❌ Ошибка: {str(e)}", "red"))

        threading.Thread(target=check, daemon=True).start()

    def connect(self):
        """Подключение к прокси"""
        token = self.token_var.get().strip()

        if not token:
            messagebox.showwarning("Ошибка", "Введите токен")
            return

        if self.is_connected:
            messagebox.showinfo("Информация", "Уже подключено")
            return

        self.connect_btn.config(state='disabled', text="ПОДКЛЮЧЕНИЕ...")
        self.update_status("Подключение...", "orange")
        self.logger.info(f"Попытка подключения по токену: {token[:20]}...")

        def do_connect():
            try:
                # Сначала проверяем статус токена
                status_code, status_data = self.api_client.check_token_status(token)

                print(f"📡 Проверка токена: статус {status_code}")
                print(f"📄 Данные: {status_data}")

                if status_code != 200 or not status_data.get('is_valid'):
                    self.root.after(0, lambda: self.on_connect_error(
                        "Ошибка", "Токен недействителен", "Проверьте правильность токена"))
                    return

                # Получаем список серверов
                servers_code, servers = self.api_client.get_servers()
                print(f"📡 Серверы: статус {servers_code}, найдено {len(servers) if servers else 0}")

                info_text = f"✅ Токен действителен\n   Статус: {status_data.get('status', 'Неизвестно')}\n\n"

                if servers_code == 200 and servers:
                    free_servers = [s for s in servers if s.get('status') == 'free']
                    if free_servers:
                        info_text += "📡 Доступные серверы:\n"
                        for s in free_servers:
                            info_text += f"   - {s.get('name')} ({s.get('ip_address')}:{s.get('proxy_port')})\n"
                    else:
                        info_text += "⚠️ Нет свободных серверов\n"
                else:
                    info_text += "⚠️ Не удалось получить список серверов\n"

                self.root.after(0, lambda: self.update_info(info_text + "\n🔌 Подключаюсь...\n"))

                # Подключаемся
                status_code, data = self.api_client.connect(token, "Desktop Client")
                print(f"📡 Подключение: статус {status_code}")
                print(f"📄 Ответ: {data}")

                if status_code == 200:
                    self.current_connection = data
                    self.is_connected = True
                    self.config.set_last_token(token)
                    self.root.after(0, self.on_connect_success)
                elif status_code == 401:
                    self.root.after(0, lambda: self.on_connect_error(
                        "Ошибка авторизации", data.get('error', 'Неверный токен'),
                        "Проверьте правильность токена"))
                elif status_code == 503:
                    self.root.after(0, lambda: self.on_connect_error(
                        "Серверы заняты", data.get('error', 'Нет свободных серверов'),
                        "Попробуйте позже"))
                else:
                    self.root.after(0, lambda: self.on_connect_error(
                        "Ошибка", data.get('error', f'Ошибка {status_code}'), str(data)))

            except Exception as e:
                print(f"❌ Исключение: {e}")
                self.root.after(0, lambda: self.on_connect_error(
                    "Ошибка", str(e), "Попробуйте перезапустить приложение"))

        threading.Thread(target=do_connect, daemon=True).start()

    def on_connect_success(self):
        """Успешное подключение"""
        self.connect_btn.config(state='disabled', text="ПОДКЛЮЧЕНО")
        self.disconnect_btn.config(state='normal')
        self.update_status("✅ ПОДКЛЮЧЕНО К ПРОКСИ", "green")

        proxy = self.current_connection.get('proxy', {})
        server = self.current_connection.get('server', {})

        info_text = f"""
╔══════════════════════════════════════════════════════════════╗
║                    ✅ ПОДКЛЮЧЕНИЕ УСТАНОВЛЕНО                 ║
╚══════════════════════════════════════════════════════════════╝

📡 СЕРВЕР: {server.get('name', 'N/A')}
🌐 IP АДРЕС: {proxy.get('host', 'N/A')}
🔌 ПОРТ: {proxy.get('port', 'N/A')}
👤 ЛОГИН: {proxy.get('username', 'N/A')}
🔑 ПАРОЛЬ: {proxy.get('password', 'N/A')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔗 СТРОКА ПОДКЛЮЧЕНИЯ:
{proxy.get('url', 'N/A')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 ИНСТРУКЦИЯ:
1. Скопируйте строку подключения выше
2. Используйте ее в браузере или приложении
"""

        self.update_info(info_text)

        # Копируем в буфер обмена
        self.root.clipboard_clear()
        self.root.clipboard_append(proxy.get('url', ''))

        self.logger.success(f"Подключено к {server.get('name', 'N/A')}")

        messagebox.showinfo(
            "✅ Успешное подключение",
            f"Подключение установлено!\n\n"
            f"📡 Сервер: {server.get('name', 'N/A')}\n"
            f"🌐 IP: {proxy.get('host', 'N/A')}:{proxy.get('port', 'N/A')}\n\n"
            f"Строка подключения скопирована в буфер обмена!"
        )

    def on_connect_error(self, error_type, error_msg, details=None):
        """Ошибка подключения"""
        self.connect_btn.config(state='normal', text="🔌 ПОДКЛЮЧИТЬСЯ")
        self.update_status(f"❌ {error_msg[:50]}", "red")

        error_text = f"""
╔══════════════════════════════════════════════════════════════╗
║                    ❌ ОШИБКА ПОДКЛЮЧЕНИЯ                      ║
╚══════════════════════════════════════════════════════════════╝

{error_type}: {error_msg}

{details if details else ''}

Рекомендации:
1. Проверьте что Django сервер запущен: python manage.py runserver
2. Проверьте что в БД есть прокси-сервер
3. Проверьте правильность токена
4. Попробуйте создать новый токен
"""
        self.update_info(error_text)
        self.logger.error(error_type, error_msg, details)
        messagebox.showerror(error_type, f"{error_msg}\n\n{details}" if details else error_msg)

    def disconnect(self):
        """Отключение от прокси"""
        if not self.is_connected:
            return

        self.disconnect_btn.config(state='disabled', text="ОТКЛЮЧЕНИЕ...")

        def do_disconnect():
            try:
                status_code, data = self.api_client.disconnect(
                    self.current_connection.get('connection_id'))
                print(f"📡 Отключение: статус {status_code}")
                self.root.after(0, self.on_disconnect_success)
            except Exception as e:
                print(f"❌ Ошибка отключения: {e}")
                self.root.after(0, lambda: self.on_disconnect_error(str(e)))

        threading.Thread(target=do_disconnect, daemon=True).start()

    def on_disconnect_success(self):
        """Успешное отключение"""
        self.connect_btn.config(state='normal', text="🔌 ПОДКЛЮЧИТЬСЯ")
        self.disconnect_btn.config(state='disabled')
        self.is_connected = False
        self.current_connection = None
        self.update_status("⏳ Отключено", "gray")
        self.update_info("🔌 Отключено от прокси\n\nВведите новый токен для подключения.")
        self.logger.success("Отключено от прокси")
        messagebox.showinfo("Успех", "Отключено от прокси")

    def on_disconnect_error(self, error_msg):
        """Ошибка отключения"""
        self.connect_btn.config(state='normal', text="🔌 ПОДКЛЮЧИТЬСЯ")
        self.disconnect_btn.config(state='normal')
        self.update_status("⚠️ Ошибка при отключении", "orange")
        self.logger.error("Ошибка", f"Не удалось отключиться: {error_msg}")

    def on_close(self):
        """Закрытие окна"""
        if self.is_connected:
            if messagebox.askyesno("Выход", "Есть активное подключение. Отключиться и выйти?"):
                try:
                    self.api_client.disconnect(self.current_connection.get('connection_id'))
                except:
                    pass
        self.config.set_last_token(self.token_var.get())
        self.root.destroy()

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()