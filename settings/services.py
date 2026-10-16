import itertools
import logging
import os
import re
import sys
from datetime import datetime
import time
import subprocess

import paramiko

from settings import constants


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = None
logger = logging.getLogger(__name__)
ANSI_ESCAPE = re.compile(r"\x1B\[[0-9;]*[mK]")

def strip_ansi(text):
    """Удаляет ANSI-escape-последовательности (цвета) из строки."""
    return ANSI_ESCAPE.sub("", text)

def setup_logging():
    """Настраивает логирование в файл и в терминал."""
    global LOG_FILE

    LOG_FILE = os.path.join(
        BASE_DIR,
        "tmp",
        f"redvrm_autoinstall_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
    )

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
        ],
    )

    logging.getLogger("paramiko").setLevel(logging.WARNING)
    logging.getLogger("paramiko.transport").setLevel(logging.WARNING)
    logging.getLogger("paramiko.transport.sftp").setLevel(logging.WARNING)

    logging.getLogger(__name__).info(f"Логирование запущено: {LOG_FILE}")

    return LOG_FILE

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
                print(f'Достигнуто максимальное количество попыток подключения {attempt}, {e}')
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
    """Выполнение команды на удалённой машине от root."""
    logger.info(f"CMD: {cmd}")

    stdin, stdout, stderr = ssh_client.exec_command(cmd, get_pty=True)

    if inputs:
        read_inputs(inputs, stdin)

    with open(LOG_FILE, "a", encoding="utf-8") as log_fp:
        for line in iter(stdout.readline, ""):
            line = strip_ansi(line.rstrip("\n"))
            print(line)
            log_fp.write(line + "\n")
            log_fp.flush()    

        for line in iter(stderr.readline, ""):
            line = strip_ansi(line.rstrip("\n"))
            print(line)
            log_fp.write(line + "\n")
            log_fp.flush()

    exit_status = stdout.channel.recv_exit_status()

    logger.info(f"CMD finished with code {exit_status}: {cmd}")

    if check and exit_status != 0:
        raise RuntimeError(
            f"Команда '{cmd}' завершилась с кодом {exit_status}.\n"
            f"Смотри лог: {LOG_FILE}"
        )

    return exit_status

def send_cmd_local(cmd):
    """Выполнение команды на локальной машине от root"""
    logger.info(f"LOCAL CMD: {cmd}")

    full_cmd = f"set -o pipefail; sudo -i bash -c '{cmd}' 2>&1 | tee -a {LOG_FILE}"

    process = subprocess.Popen(
        full_cmd,
        shell=True,
        executable='/bin/bash',
        text=True,
    )
    returncode = process.wait()
    return returncode

def make_vm_url(user_input, install_urls):
    "Возвращает строку с url установочных файлов"
    return install_urls[user_input - 1]   

def make_vm_name(url):
    """Создает название ВМ в зависимости от ссылки на установочные файлы"""
    date = datetime.now().strftime("%d%m%y%H%M") + '-' + ''.join(__import__('random').choices('abcdefghijklmnopqrstuvwxyz', k=4))
    
    if "Term-1.1.0" in url and "Broker" in url:
        return f"Evlanov-Terminal-Broker-1.1.0-{date}"
    if "Release-1.1.0" in url and "Broker" in url:
        return f"Evlanov-Standart-Broker-1.1.0-{date}"
    if "VDI-1.1.4" in url and "Broker" in url:
        return f"Evlanov-VDI-Broker-1.1.4-{date}"
    
    if "Term-1.1.0" in url and "Agent" in url:
        return f"Evlanov-Terminal-Agent-1.1.0-{date}"
    if "Release-1.1.0" in url and "Agent" in url:
        return f"Evlanov-Standart-Agent-1.1.0-{date}"
    if "VDI-1.1.4" in url and "Agent" in url:
        return f"Evlanov-VDI-Agent-1.1.4-{date}"
    
    else:
        return input(f"Неизвестный URL: {url}\nВведите имя: ")

def spinner(stop_event, vm_name, template_name):
    """Асинхронный спиннер"""
    symbols = itertools.cycle(['⣀', '⣤', '⣴', '⣾', '⣿', '⣾', '⣴', '⣤', '⣀'])
    while not stop_event.is_set():
        sys.stdout.write(f'\r{next(symbols)} Создается ВМ {vm_name} на базе шаблона {template_name}')
        sys.stdout.flush()
        time.sleep(0.1)
