import os

from dotenv import load_dotenv

load_dotenv()

PORT = os.environ.get("PORT")
INSTALLATION_PATH = os.environ.get("INSTALLATION_PATH")

USER_NAME = os.environ.get("USER_NAME")
PASSWORD = os.environ.get("PASSWORD")

BROKER_IP = input("Укажите адрес Брокера: ")
BROKER_URL = input("Укажите адрес установочных файлов Брокера: ")

AGENT_IP = input("Укажите адрес Агента: ")
AGENT_URL = input("Укажите адрес установочных файлов Агента: ")

AGENT_IP = input("Укажите адрес Клиента: ")
AGENT_URL = input("Укажите адрес установочных файлов Клиента: ")
