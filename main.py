import os

import paramiko
from dotenv import load_dotenv
load_dotenv()

BROKER_HOST_NAME = os.environ.get('BROKER_HOST_NAME')
BROKER_USER_NAME = os.environ.get('BROKER_USER_NAME')
BROKER_PASSWORD = os.environ.get('BROKER_PASSWORD')
PORT = 22

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=BROKER_HOST_NAME, port=PORT, username=BROKER_USER_NAME, password=BROKER_PASSWORD)

def send_cmd(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    for line in stdout:
        print(line.strip())

send_cmd("dnf makecache && dnf upgrade -y")
send_cmd("wget -r --no-parent http://10.81.15.62/Release-1.0.0/Broker/")
send_cmd("dnf install /root/10.81.15.62/Release-1.0.0/Broker/*.rpm -y")
send_cmd("chmod +x /root/10.81.15.62/Release-1.0.0/Broker/install.sh")
