import sys

from settings import constants, services


def main():

    CLIENT_IP = input("Укажите адрес Клиента: ")
    CLIENT_URL = input("Укажите адрес установочных файлов Клиента: ")

    ssh_client = services.connection(CLIENT_IP)

    """Обновление ОС"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf makecache && dnf upgrade -y")

    """Установка Клиента"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf install wget -y")
    services.send_cmd(ssh_client, f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {CLIENT_URL}")
    services.send_cmd(ssh_client, f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
    services.send_cmd(ssh_client,"rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client,"systemctl --failed")
    services.send_cmd(ssh_client,"hostname -I")

def install_selenium():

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
