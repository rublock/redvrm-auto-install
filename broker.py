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
# send_cmd("hostname -I")
# send_cmd("pwd")
# send_cmd("dnf makecache && dnf upgrade -y")

"""Удаление Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf remove $(rpm -qp --nosignature *.rpm) -y")
send_cmd(
    "/opt/RedDatabase/uninstall",
    [
        "y",
        "", # enter
    ],
)
send_cmd("rm -rf /opt/redvrm /opt/RedDatabase")
send_cmd("rm -rf /etc/redis")
send_cmd("dnf autoremove -y")
send_cmd("rm -f /root/*.rpm /root/*.sh /root/*.bin")

"""Установка Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {BROKER_URL}")
send_cmd(f"dnf install {INSTALLATION_PATH}/*.rpm -y")
send_cmd(f"chmod +x {INSTALLATION_PATH}/install.sh")
send_cmd(f"chmod +x {INSTALLATION_PATH}/*.bin")
send_cmd(
    f"{INSTALLATION_PATH}/install.sh",
    [
        "2",
        "", "", "", "", "", "", "", "", "", "", # 10 enters
        "y",
        "",
        "admin", "admin",
        "", # time.sleep(20)
        "admin",
        "", "",
        f"{BROKER_IP}",
        "admin", "admin",
    ],
)
send_cmd("systemctl status broker_admin")

"""Добавление файла expfile.exp"""
# send_cmd("hostname -I")
# send_cmd("pwd")
# send_cmd("dnf install expect -y")
# send_cmd("mkdir /tooster && chmod 1777 /tooster")
# send_cmd("touch /tooster/expfile.exp && chmod 1777 /tooster/expfile.exp")
# send_cmd("expect -f /tooster/expfile.exp") # запуск
