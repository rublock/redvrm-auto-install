import os

import paramiko
from dotenv import load_dotenv
load_dotenv()

AGENT_HOST_IP = os.environ.get('AGENT_HOST_IP')
AGENT_USER_NAME = os.environ.get('AGENT_USER_NAME')
AGENT_PASSWORD = os.environ.get('AGENT_PASSWORD')
AGENT_PACKAGE_URL = os.environ.get('AGENT_PACKAGE_URL')
AGENT_PATH = os.environ.get('AGENT_PATH')
PORT = 22

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=AGENT_HOST_IP, port=PORT, username=AGENT_USER_NAME, password=AGENT_PASSWORD)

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
