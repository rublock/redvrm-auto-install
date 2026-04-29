from base64 import b64encode
import json
import ssl
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from requests import request

from settings import constants


def auth_data():
    """Получить данные авторизации для Basic Auth.

    :return: Base64-строка с логином и паролем.
    """
    auth_str = f"{constants.OVIRT_USER_NAME}:{constants.OVIRT_PASSWORD}".encode()
    return b64encode(auth_str).decode("utf-8")

def default_headers():
    """Получить базовые заголовки HTTP-запросов.

    :return: Словарь с HTTP-заголовками.
    """
    return {
        "Authorization": f"Basic {auth_data()}",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Version": "4",
    }

def build_url(endpoint, params=None):
    """Собрать полный URL для запроса.

    :param endpoint: Endpoint API.
    :param params: Query-параметры запроса.
    :return: Полный URL запроса.
    """
    endpoint = endpoint.lstrip("/")
    url = f"{constants.BASE_URL}/{endpoint}"
    if params:
        url = f"{url}?{urlencode(params)}"
    return url

def get_ssl_context():
    """Получить SSL-контекст для HTTP-запросов.

    :return: SSL-контекст.
    """
    if constants.VERIFY_SSL:
        return ssl.create_default_context()
    return ssl._create_unverified_context()

def request(method, endpoint, data=None, params=None, headers=None, raw_data=None):
    """Выполнить HTTP-запрос к API oVirt.

    :param method: HTTP-метод запроса.
    :param endpoint: Endpoint API.
    :param data: Данные запроса в виде словаря.
    :param params: Query-параметры запроса.
    :param headers: Дополнительные HTTP-заголовки.
    :param raw_data: Сырые данные запроса.
    :return: HTTP-ответ.
    """
    url = build_url(endpoint, params=params)
    request_headers = default_headers().copy()

    if headers:
        request_headers.update(headers)

    payload = None
    if raw_data is not None:
        payload = raw_data
    elif data is not None:
        payload = json.dumps(data).encode("utf-8")

    req = Request(url=url, data=payload, method=method.upper())

    for key, value in request_headers.items():
        req.add_header(key, value)

    ssl_context = get_ssl_context()


    return urlopen(
        req,
        timeout=int(constants.TIMEOUT),
        context=ssl_context,
    )

def get(endpoint, params=None):
    """Выполнить GET-запрос.

    :param endpoint: Endpoint API.
    :param params: Query-параметры запроса.
    :return: HTTP-ответ.
    """
    return request("GET", endpoint, params=params)

def get_json(endpoint, params=None):
    """Выполнить GET-запрос и вернуть JSON-ответ.

    :param endpoint: Endpoint API.
    :param params: Query-параметры запроса.
    :return: Ответ API в виде словаря.
    """
    resp = get(endpoint, params=params)
    raw = resp.read().decode("utf-8")
    return json.loads(raw) if raw else {}

def post(endpoint, data=None):
    """Выполнить POST-запрос.

    :param endpoint: Endpoint API.
    :param data: Данные запроса.
    :return: HTTP-ответ.
    """
    return request("POST", endpoint, data=data)

def post_raw(endpoint, raw_data=None, headers=None):
    """Выполнить POST-запрос с сырыми данными.

    :param endpoint: Endpoint API.
    :param raw_data: Сырые данные запроса.
    :param headers: Дополнительные HTTP-заголовки.
    :return: HTTP-ответ.
    """
    return request(
        "POST",
        endpoint,
        headers=headers,
        raw_data=raw_data,
    )

def post_json(endpoint, data=None):
    """Выполнить POST-запрос и вернуть JSON-ответ.

    :param endpoint: Endpoint API.
    :param data: Данные запроса.
    :return: Ответ API в виде словаря.
    """
    resp = post(endpoint, data=data)
    raw = resp.read().decode("utf-8")
    return json.loads(raw) if raw else {}