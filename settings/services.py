import base64
import threading
import time
import requests

import paramiko

from settings import constants


def connection(host_ip):
    ssh_client = paramiko.SSHClient()
    ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh_client.connect(
        hostname=host_ip, port=constants.PORT, username=constants.USER_NAME, password=constants.PASSWORD
    )
    return ssh_client

def read_output(stdout):
    for line in stdout:
        print(line.strip())

def read_inputs(inputs, stdin):
    for inp in inputs:
        if isinstance(inp, int):
            time.sleep(inp)
            continue
        else:
            stdin.write(str(inp) + '\n')
    stdin.flush()


def send_cmd(ssh_client, cmd, inputs=None):
    print(f'Запускается команда: {cmd}')
    stdin, stdout, stderr = ssh_client.exec_command(cmd, get_pty=True)

    output_thread = threading.Thread(target=read_output, args=(stdout,))
    output_thread.daemon = True
    output_thread.start()

    if inputs:
        read_inputs(inputs, stdin)

    output_thread.join()
