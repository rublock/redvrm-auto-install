import os
import time
import paramiko
from dotenv import load_dotenv

load_dotenv()

PORT = os.environ.get("PORT")

USER_NAME = os.environ.get("USER_NAME")
PASSWORD = os.environ.get("PASSWORD")

BROKER_IP = os.environ.get("BROKER_IP")
BROKER_PACKAGE_URL = os.environ.get("BROKER_PACKAGE_URL")
BROKER_PATH = os.environ.get("BROKER_PATH")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname=BROKER_IP, port=PORT, username=USER_NAME, password=PASSWORD)


def send_cmd(cmd, inputs=None):
    stdin, stdout, stderr = client.exec_command(cmd)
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


send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {BROKER_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {BROKER_PACKAGE_URL}")
send_cmd(f"dnf install {BROKER_PATH}/*.rpm -y")
send_cmd(f"chmod +x {BROKER_PATH}/install.sh")
send_cmd(
    f"{BROKER_PATH}/install.sh",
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
