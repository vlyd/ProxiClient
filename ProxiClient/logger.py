from datetime import datetime


class Logger:
    """Класс для логирования сообщений"""

    def __init__(self, log_widget=None):
        self.log_widget = log_widget
        self.error_count = 0

    def set_log_widget(self, widget):
        """Установить виджет для вывода логов"""
        self.log_widget = widget

    def log(self, error_type, error_message, details=None, level="ERROR"):
        """Запись сообщения в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        if level == "ERROR":
            self.error_count += 1

        log_entry = f"[{timestamp}] {level} {error_type}\n   {error_message}\n"
        if details:
            log_entry += f"   📎 {details}\n"
        log_entry += "-" * 50 + "\n"

        if self.log_widget:
            self.log_widget.insert('end', log_entry)
            self.log_widget.see('end')

        return log_entry

    def info(self, message, details=None):
        """Информационное сообщение"""
        return self.log("Информация", message, details, "INFO")

    def error(self, title, message, details=None):
        """Сообщение об ошибке"""
        return self.log(title, message, details, "ERROR")

    def success(self, message, details=None):
        """Сообщение об успехе"""
        return self.log("Успех", message, details, "SUCCESS")

    def get_error_count(self):
        return self.error_count

    def reset_error_count(self):
        self.error_count = 0

    def clear(self):
        """Очистить лог"""
        if self.log_widget:
            self.log_widget.delete(1.0, 'end')
        self.reset_error_count()