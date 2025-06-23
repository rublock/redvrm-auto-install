import os
import time

from dotenv import load_dotenv

import settings.services

load_dotenv()

BROKER_IP = os.environ.get("BROKER_IP")
BROKER_URL = os.environ.get("BROKER_URL")
INSTALLATION_PATH = os.environ.get("INSTALLATION_PATH")

ssh_client = settings.services.connection(BROKER_IP)

def send_cmd(cmd, inputs=None):
    stdin, stdout, stderr = ssh_client.exec_command(cmd)
    count = 0
    if inputs:
        for inp in inputs:
            stdin.write(str(inp) + '\n')
            if count == 15:
                time.sleep(20) # ожидание установки RedDataBase
                stdin.flush()
            count += 1
            stdin.flush()
    for line in stdout:
        print(line.strip())

"""Обновление ОС"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")

"""Установка Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {BROKER_URL}")
send_cmd(f"dnf install {INSTALLATION_PATH}/*.rpm -y")
send_cmd(f"chmod +x {INSTALLATION_PATH}/install.sh")
send_cmd(
    f"{INSTALLATION_PATH}/install.sh",
    [
        "2", # выбор языка
        "", "", "", "", "", "", "", "", "", "", # 10 enters
        "y", # лицензионное соглашение
        "1", # архитектура сервера
        "admin", "admin", # логин/пароль системного администратора
        "", # 1 enter + 20 сек. ожидание установки RedDataBase
        "admin", # продублировать пароль системного администратора
        "dbvdi", # имя БД
        "dbvdi", # пароль от Redis
        f"{BROKER_IP}", # IP адрес сервера
        "admin", "admin", # логин/пароль админа
    ],
)
send_cmd("systemctl status broker_admin")

"""Удаление Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf remove $(rpm -qp --nosignature *.rpm) -y")
send_cmd("rm -rf /opt/redvrm /var/lib/firebird/data/dbvdi")
send_cmd("rm -f /etc/redis/redis.conf.rpmsave /etc/selinux/config.rpmsave")
send_cmd("dnf autoremove -y")
