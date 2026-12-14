import os
import sys

from settings import constants, services
from settings.services import make_vm_url


def main():
    #TODO: добавить подсчет времени установки

    services.setup_logging()

    install_urls = [
            "http://10.81.15.62/Terminal-1.1.4/Client/RedOS8/",
            "http://10.81.15.62/VDI-1.1.6/Client/RedOS8/",
            #TODO: перенести в .env
            ]
    
    numbered_install_urls = "\n".join(f"{i + 1}) {url}" for i, url in enumerate(install_urls))

    print(f"Возможные варианты установки:\n{numbered_install_urls}")

    CLIENT_URL = make_vm_url(int(input("Выбирите вариант: ")), install_urls)
    
    CLIENT_IP = input("Укажите IP адрес Клиента или оставьте пустым для локальной установки: ")

    #TODO: Добавить установку на машину Виртуализации
    if CLIENT_IP in [None, 'localhost', '127.0.0.1', '']:
        print("Работа в локальном режиме")
        remove_client_local(CLIENT_URL)
        install_client_local(CLIENT_URL)
        return None
    else:
        ssh_client = services.connection(CLIENT_IP)

    """Обновление удаленной ОС"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf makecache && dnf upgrade -y")

    """Удаленная установка Клиента"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf install wget -y", check=True)
    services.send_cmd(
        ssh_client, 
        f"wget -P {constants.INSTALLATION_PATH} -r --level=1 -nd -nH -A '*.rpm' {CLIENT_URL}", 
        check=True,
        )
    services.send_cmd(ssh_client, f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y", check=True)
    services.send_cmd(ssh_client,"rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client,"systemctl --failed")
    services.send_cmd(ssh_client,"hostname -I")

def remove_client_local(CLIENT_URL):
    """Локальное удаление Клиента со всеми конфигами и кэшем"""
    services.send_cmd_local("dnf remove redvrm-client reddirect-client redvrm-client-term -y")
    services.send_cmd_local("dnf autoremove -y")
    services.send_cmd_local(
        "rm -rf /home/*/.cache/redvrm /home/*/.local/share/redvrm /home/*/.config/redvrm/* /home/*/.config/redvdi/*"
        )
    services.send_cmd_local(
        "rm -rf /root/.cache/redvrm /root/.local/share/redvrm /root/.config/redvrm/* /root/.config/redvdi/*"
        )
    services.send_cmd_local("rm -f /root/*.rpm")
    services.send_cmd_local("rm -f /root/index.html* /root/wget-log*")
    
def install_client_local(CLIENT_URL):
    """Локальная установка Клиента"""
    services.send_cmd_local(f"wget -P {constants.INSTALLATION_PATH} -r --level=1 -nd -nH -A '*.rpm' {CLIENT_URL}")
    services.send_cmd_local("/bin/rm -f /root/*debuginfo*")
    services.send_cmd_local(f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y --best --allowerasing")
    services.send_cmd_local("rpm -qa | grep client")
    services.send_cmd_local("systemctl --failed")

def install_selenium():
    """Удаленная установка Selenium Server"""
    CLIENT_IP = input("Укажите адрес Клиента: ")

    """Подготовка файлов для Selenium Server и Geckodriver"""
    ssh_client = services.connection(CLIENT_IP)

    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf install java -y")
    services.send_cmd(ssh_client, "dnf install firefox -y")
    services.send_cmd(ssh_client, f"mkdir -p {constants.GECKODRIVER_PATH}")
    services.send_cmd(ssh_client, f"wget -P {constants.GECKODRIVER_PATH} {constants.GECKODRIVER_URL}")
    services.send_cmd(ssh_client, f"cd {constants.GECKODRIVER_PATH} && tar -xzvf {os.path.basename(constants.GECKODRIVER_URL)}")
    services.send_cmd(ssh_client, f"chmod +x {constants.GECKODRIVER_PATH}")
    services.send_cmd(ssh_client, f"mkdir -p {constants.SELENIUM_SERVER_PATH}")
    services.send_cmd(ssh_client, f"wget -P {constants.SELENIUM_SERVER_PATH} {constants.SELENIUM_SERVER_URL}")
    services.send_cmd(ssh_client, "systemctl stop firewalld")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selenium":
        install_selenium()
    else:
        main()
