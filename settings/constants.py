import os

from dotenv import load_dotenv

load_dotenv()

# ===== Main config =====
PORT = os.environ.get("PORT")
INSTALLATION_PATH = os.environ.get("INSTALLATION_PATH")
USER_NAME = os.environ.get("USER_NAME")
PASSWORD = os.environ.get("PASSWORD")

# ===== Selenium config =====
GECKODRIVER_URL = os.environ.get("GECKODRIVER_URL")
GECKODRIVER_PATH = os.environ.get("GECKODRIVER_PATH")
SELENIUM_SERVER_URL = os.environ.get("SELENIUM_SERVER_URL")
SELENIUM_SERVER_PATH= os.environ.get("SELENIUM_SERVER_PATH")

# ===== Ovirt config =====
BASE_URL = os.environ.get("BASE_URL")
OVIRT_USER_NAME = os.environ.get("OVIRT_USER_NAME")
OVIRT_PASSWORD = os.environ.get("OVIRT_PASSWORD")
CLUSTER_NAME = os.environ.get("CLUSTER_NAME")
VERIFY_SSL = False
TIMEOUT = 120
VM_ID = None

# ===== Ovirt templates =====
TEMPLATES = [
        "RedOS_8_Server_Minimal_updated_at_22.01.2026_30GiB",
        "RedOS_8_updated_at_16.06.2026_40GiB",
        "RedOS_8_updated_at_31.07.2026_30GiB",
        #TODO: добавить собстенный ввод шаблона
        ]
