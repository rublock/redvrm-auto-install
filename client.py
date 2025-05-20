import os

import paramiko
from dotenv import load_dotenv
load_dotenv()

PORT = os.environ.get('PORT')

USER_NAME = os.environ.get('USER_NAME')
PASSWORD = os.environ.get('PASSWORD')

CLIENT_IP = os.environ.get('CLIENT_IP')
CLIENT_PACKAGE_URL = os.environ.get('CLIENT_PACKAGE_URL')
CLIENT_PATH = os.environ.get('CLIENT_PATH')


client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=CLIENT_IP, port=PORT, username=USER_NAME, password=PASSWORD)

def send_cmd(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    for line in stdout:
        print(line.strip())

send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")
send_cmd("dnf install wget -y")
send_cmd(f"wget -r --no-parent {CLIENT_PACKAGE_URL}")
send_cmd(f"dnf install /root/{CLIENT_PATH}/*.rpm -y")
send_cmd(f"chmod +x /root/{CLIENT_PATH}/install.sh")
send_cmd(f"cd /root/{CLIENT_PATH}/ && ls -la")
