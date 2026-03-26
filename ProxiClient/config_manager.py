import json
import os


class ConfigManager:
    """Управление конфигурацией приложения"""

    DEFAULT_CONFIG = {
        'api_url': 'http://127.0.0.1:8000/api',
        'web_url': 'http://127.0.0.1:8000',
        'last_token': ''
    }

    def __init__(self, config_path='config.json'):
        self.config_path = config_path
        self.config = self.load_config()

    def load_config(self):
        """Загрузка конфигурации из файла"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()

    def save_config(self):
        """Сохранение конфигурации в файл"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except:
            pass

    def get(self, key, default=None):
        """Получить значение по ключу"""
        return self.config.get(key, default)

    def set(self, key, value):
        """Установить значение"""
        self.config[key] = value
        self.save_config()

    def get_api_url(self):
        return self.config.get('api_url', self.DEFAULT_CONFIG['api_url'])

    def get_web_url(self):
        return self.config.get('web_url', self.DEFAULT_CONFIG['web_url'])

    def get_last_token(self):
        return self.config.get('last_token', '')

    def set_last_token(self, token):
        self.config['last_token'] = token
        self.save_config()