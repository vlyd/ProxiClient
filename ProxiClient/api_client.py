import json
import urllib.request
import urllib.error


class APIClient:
    """Клиент для работы с Django API"""

    def __init__(self, api_url):
        self.api_url = api_url

    def _make_request(self, url, data=None, method='GET'):
        """Выполнение HTTP запроса"""
        try:
            if method == 'POST' and data:
                json_data = json.dumps(data).encode('utf-8')
                headers = {
                    'Content-Type': 'application/json',
                    'Content-Length': str(len(json_data))
                }
                req = urllib.request.Request(url, data=json_data, headers=headers, method='POST')
            else:
                req = urllib.request.Request(url, method='GET')

            with urllib.request.urlopen(req, timeout=10) as response:
                response_data = response.read().decode('utf-8')
                return response.getcode(), json.loads(response_data)

        except urllib.error.HTTPError as e:
            try:
                error_data = json.loads(e.read().decode('utf-8'))
                return e.code, error_data
            except:
                return e.code, {'message': str(e)}
        except urllib.error.URLError as e:
            return None, {'message': f'Ошибка соединения: {str(e)}'}
        except Exception as e:
            return None, {'message': str(e)}

    def create_token(self):
        """Создать новый токен"""
        url = f"{self.api_url}/tokens/create/"
        return self._make_request(url, method='POST')

    def check_token_status(self, token):
        """Проверить статус токена"""
        url = f"{self.api_url}/token/{token}/status/"
        return self._make_request(url)

    def get_servers(self):
        """Получить список серверов"""
        url = f"{self.api_url}/servers/"
        return self._make_request(url)

    def connect(self, token, client_info="Desktop Client"):
        """Подключиться к прокси"""
        url = f"{self.api_url}/connect/"
        data = {"token": token, "client_info": client_info}
        return self._make_request(url, data, method='POST')

    def disconnect(self, connection_id):
        """Отключиться от прокси"""
        url = f"{self.api_url}/disconnect/"
        data = {"connection_id": connection_id}
        return self._make_request(url, data, method='POST')

    def get_my_connections(self):
        """Получить активные подключения"""
        url = f"{self.api_url}/my-connections/"
        return self._make_request(url)