import os

from dotenv import load_dotenv

import settings.services

load_dotenv()

INSTALLATION_PATH = os.environ.get('INSTALLATION_PATH')

CLIENT_IP = os.environ.get('CLIENT_IP')
CLIENT_URL = os.environ.get('CLIENT_URL')
GECKODRIVER_URL = os.environ.get('GECKODRIVER_URL')
GECKODRIVER_PATH = os.environ.get('GECKODRIVER_PATH')
SELENIUM_SERVER_URL = os.environ.get('SELENIUM_SERVER_URL')
SELENIUM_SERVER_PATH = os.environ.get('SELENIUM_SERVER_PATH')

ssh_client = settings.services.connection(CLIENT_IP)

def send_cmd(cmd, inputs=None):
    stdin, stdout, stderr = ssh_client.exec_command(cmd)
    if inputs:
        for inp in inputs:
            stdin.write(str(inp) + '\n')
            stdin.flush()
    for line in stdout:
        print(line.strip())

"""Обновление ОС"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")

"""Установка Клиента"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {CLIENT_URL}")
send_cmd(f"dnf install {INSTALLATION_PATH}/*.rpm -y")

"""Подготовка файлов для Selenium Server и Geckodriver"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install java -y")
send_cmd("dnf install firefox -y")
send_cmd(f"mkdir -p {GECKODRIVER_PATH}")
send_cmd(f"wget -P {GECKODRIVER_PATH} {GECKODRIVER_URL}")
send_cmd(f"cd {GECKODRIVER_PATH} && tar -xzvf {os.path.basename(GECKODRIVER_URL)}")
send_cmd(f"chmod +x {GECKODRIVER_PATH}")
send_cmd(f"mkdir -p {SELENIUM_SERVER_PATH}")
send_cmd(f"wget -P {SELENIUM_SERVER_PATH} {SELENIUM_SERVER_URL}")
send_cmd("systemctl stop firewalld")
