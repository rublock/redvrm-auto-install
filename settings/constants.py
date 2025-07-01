import os

from dotenv import load_dotenv

load_dotenv()

PORT = os.environ.get("PORT")
INSTALLATION_PATH = os.environ.get("INSTALLATION_PATH")

USER_NAME = os.environ.get("USER_NAME")
PASSWORD = os.environ.get("PASSWORD")

BROKER_IP = os.environ.get("BROKER_IP")
BROKER_URL = os.environ.get("BROKER_URL")

AGENT_IP = os.environ.get('AGENT_IP')
AGENT_URL = os.environ.get('AGENT_URL')
