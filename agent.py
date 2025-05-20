import os

import paramiko
from dotenv import load_dotenv
load_dotenv()

PORT = os.environ.get('PORT')

USER_NAME = os.environ.get('USER_NAME')
PASSWORD = os.environ.get('PASSWORD')

AGENT_IP = os.environ.get('AGENT_IP')
AGENT_PACKAGE_URL = os.environ.get('AGENT_PACKAGE_URL')
AGENT_PATH = os.environ.get('AGENT_PATH')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=AGENT_IP, port=PORT, username=USER_NAME, password=PASSWORD)

def send_cmd(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    for line in stdout:
        print(line.strip())

send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")
send_cmd("dnf install wget -y")
send_cmd(f"wget -r --no-parent {AGENT_PACKAGE_URL}")
send_cmd(f"dnf install /root/{AGENT_PATH}/*.rpm -y")
send_cmd("sed -i 's/no<\/allow_inactive>/yes<allow_inactive>/gi' \
/usr/share/polkit-1/actions/org.freedesktop.color.policy")
send_cmd(f"cd /root/{AGENT_PATH}/ && ls -la")
