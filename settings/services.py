import itertools
import sys
from datetime import datetime
import threading
import time
import subprocess

import paramiko

from settings import constants


def connection(host_ip):
    """Создание подключения для доступа к удаленной машине"""
    ssh_client = paramiko.SSHClient()
    ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh_client.connect(
        hostname=host_ip, port=constants.PORT, username=constants.USER_NAME, password=constants.PASSWORD
    )
    return ssh_client

def read_output(stdout):
    """Чтение вывода"""
    for line in stdout:
        print(line.strip())

def read_inputs(inputs, stdin):
    """Чтение ввода"""
    for inp in inputs:
        if isinstance(inp, int):
            time.sleep(inp)
            continue
        else:
            stdin.write(str(inp) + '\n')
    stdin.flush()

def send_cmd(ssh_client, cmd, inputs=None):
    """Выполнение команды на удаленной машине от root"""
    print(f'Запускается команда: {cmd}')
    stdin, stdout, stderr = ssh_client.exec_command(cmd, get_pty=True)

    output_thread = threading.Thread(target=read_output, args=(stdout,))
    output_thread.daemon = True
    output_thread.start()

    if inputs:
        read_inputs(inputs, stdin)

    output_thread.join()

def send_cmd_local(cmd, timeout=300):
    """Выполнение команды на локальной машине от root"""
    cmd_escaped = cmd.replace("'", "'\\''")
    
    full_cmd = f"sudo -i bash -c '{cmd_escaped}'"
    
    print(f'Запускается команда: {cmd}')
    
    process = subprocess.Popen(
        full_cmd,
        shell=True,
        executable='/bin/bash',
        stdout=None,
        stderr=None,
        text=True
    )

    returncode = process.wait(timeout=timeout)

    result = subprocess.CompletedProcess(
        args=full_cmd,
        returncode=returncode,
        stdout='',
        stderr=''
    )
    return result

def make_vm_name(url):
    """Создает название ВМ в зависимости от ссылки на установочные файлы"""
    parts = url.rstrip('/').split('/')
    
    second_last_part = parts[-2]
    last_part = parts[-1]
    
    current_date = datetime.now().strftime("%d%m%y")
    
    if last_part == "Broker":
        name, version = second_last_part.split('-')
        result = f"Evlanov-{name}-Broker-{version}-{current_date}"
    
    elif last_part == "RedOS8":
        version_part = parts[-3]
        version = version_part.split('-')[1]
        name = "Standart"
        result = f"Evlanov-{name}-Agent-{version}-{current_date}"
    
    else:
        result = "Unknown format"
    
    return result

def spinner(stop_event, vm_name, template_name):
    """Асинхронный спиннер"""
    symbols = itertools.cycle(['⣀', '⣤', '⣴', '⣾', '⣿', '⣾', '⣴', '⣤', '⣀'])
    while not stop_event.is_set():
        sys.stdout.write(f'\r{next(symbols)} Создается ВМ {vm_name} на базе шаблона {template_name}')
        sys.stdout.flush()
        time.sleep(0.1)
