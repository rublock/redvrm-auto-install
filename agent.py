import os

from dotenv import load_dotenv

import settings.services

load_dotenv()

AGENT_IP = os.environ.get('AGENT_IP')
AGENT_URL = os.environ.get('AGENT_URL')
INSTALLATION_PATH = os.environ.get('INSTALLATION_PATH')

ssh_client = settings.services.connection(AGENT_IP)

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

"""Установка Агента"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {AGENT_URL}")
send_cmd(f"dnf install {INSTALLATION_PATH}/*.rpm -y")
send_cmd("sed -i 's/no<\/allow_inactive>/yes<allow_inactive>/gi' \
/usr/share/polkit-1/actions/org.freedesktop.color.policy")
