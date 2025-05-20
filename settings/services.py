import os
import paramiko
from dotenv import load_dotenv

load_dotenv()

PORT = os.environ.get("PORT")

USER_NAME = os.environ.get("USER_NAME")
PASSWORD = os.environ.get("PASSWORD")


def connection(host_ip):
    ssh_client = paramiko.SSHClient()
    ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh_client.connect(
        hostname=host_ip, port=PORT, username=USER_NAME, password=PASSWORD
    )
    return ssh_client
