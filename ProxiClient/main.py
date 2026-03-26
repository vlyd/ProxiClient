from config_manager import ConfigManager
from api_client import APIClient
from logger import Logger
from gui import ProxyClientGUI


def main():
    """Точка входа в приложение"""
    # Инициализация компонентов
    config = ConfigManager()
    api_client = APIClient(config.get_api_url())
    logger = Logger()

    # Создание и запуск GUI
    app = ProxyClientGUI(config, api_client, logger)
    app.run()


if __name__ == "__main__":
    main()