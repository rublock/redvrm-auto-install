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
stdin, stdout, stderr = client.exec_command("ls -la")
print(stdout.read().decode('utf-8').strip())
