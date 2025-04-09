import os

import paramiko
from dotenv import load_dotenv
load_dotenv()

BROKER_HOST_IP = os.environ.get('BROKER_HOST_IP')
BROKER_USER_NAME = os.environ.get('BROKER_USER_NAME')
BROKER_PASSWORD = os.environ.get('BROKER_PASSWORD')
BROKER_PACKAGE_URL = os.environ.get('BROKER_PACKAGE_URL')
BROKER_PATH = os.environ.get('BROKER_PATH')
PORT = 22

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=BROKER_HOST_IP, port=PORT, username=BROKER_USER_NAME, password=BROKER_PASSWORD)

def send_cmd(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    for line in stdout:
        print(line.strip())

send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")
send_cmd("dnf install wget -y")
send_cmd(f"wget -r --no-parent {BROKER_PACKAGE_URL}")
send_cmd(f"dnf install /root/{BROKER_PATH}/*.rpm -y")
send_cmd(f"chmod +x /root/{BROKER_PATH}/install.sh")
send_cmd(f"cd /root/{BROKER_PATH}/ && ls -la")
