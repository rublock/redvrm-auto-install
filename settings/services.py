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
    for attempt in range(1, 4):
        try:
            ssh_client.connect(
                hostname=host_ip, port=constants.PORT, username=constants.USER_NAME, password=constants.PASSWORD
            )
            return ssh_client
        except Exception as e:
            if attempt == 3:
                print(f'Достигнуто масимальное количество попыток подключения {attempt}, {e}')
                raise
            time.sleep(20)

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

def send_cmd(ssh_client, cmd, inputs=None, check=False):
    """Выполнение команды на удаленной машине от root"""
    print(f'Запускается команда: {cmd}')
    stdin, stdout, stderr = ssh_client.exec_command(cmd, get_pty=True)

    output_thread = threading.Thread(target=read_output, args=(stdout,))
    output_thread.daemon = True
    output_thread.start()

    if inputs:
        read_inputs(inputs, stdin)

    output_thread.join()

    exit_status = stdout.channel.recv_exit_status()
    stdout_text = stdout.read().decode()
    stderr_text = stderr.read().decode()

    if check and exit_status != 0:
        raise RuntimeError(
            f"Команда '{cmd}' завершилась с кодом {exit_status}.\n"
            f"stdout: {stdout_text[-500:]}\n"
            f"stderr: {stderr_text[-500:]}"
        )

    return exit_status, stdout_text, stderr_text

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

def make_vm_url(user_input, install_urls):
    "Возвращает строку с url устнововчных файлов"
    return install_urls[user_input - 1]   

def make_vm_name(url):
    """Создает название ВМ в зависимости от ссылки на установочные файлы"""
    date = datetime.now().strftime("%d%m%y%H%M") + '-' + ''.join(__import__('random').choices('abcdefghijklmnopqrstuvwxyz', k=4))
    
    if "Term-1.1.0" in url and "Broker" in url:
        return f"Evlanov-Terminal-Broker-1.1.0-{date}"
    if "Release-1.1.0" in url and "Broker" in url:
        return f"Evlanov-Standart-Broker-1.1.0-{date}"
    if "VDI-1.1.3" in url and "Broker" in url:
        return f"Evlanov-VDI-Broker-1.1.3-{date}"
    
    if "Term-1.1.0" in url and "Agent" in url:
        return f"Evlanov-Terminal-Agent-1.1.0-{date}"
    if "Release-1.1.0" in url and "Agent" in url:
        return f"Evlanov-Standart-Agent-1.1.0-{date}"
    if "VDI-1.1.3" in url and "Agent" in url:
        return f"Evlanov-VDI-Agent-1.1.3-{date}"
    
    else:
        return input(f"Неизвестный URL: {url}\nВведите имя: ")

def spinner(stop_event, vm_name, template_name):
    """Асинхронный спиннер"""
    symbols = itertools.cycle(['⣀', '⣤', '⣴', '⣾', '⣿', '⣾', '⣴', '⣤', '⣀'])
    while not stop_event.is_set():
        sys.stdout.write(f'\r{next(symbols)} Создается ВМ {vm_name} на базе шаблона {template_name}')
        sys.stdout.flush()
        time.sleep(0.1)
