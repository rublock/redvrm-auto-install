from settings import constants, services
from settings.ovirt import create_run_and_get_ip
from settings.ovirt_config import VM_NAME, CLUSTER_NAME, TEMPLATE_NAME


def main():

    quetion = input("Тербуется ли создание машины в oVirt: [y/n] ")

    if quetion == "y":
        AGENT_IP = create_run_and_get_ip(VM_NAME, CLUSTER_NAME, TEMPLATE_NAME)
    else:
        AGENT_IP = int(input("Укажите IP адрес Брокера: "))
        
    AGENT_URL = input("Укажите адрес установочных файлов Агента: ")

    ssh_client = services.connection(AGENT_IP)

    """Обновление ОС"""
    services.send_cmd(ssh_client,"hostname -I")
    services.send_cmd(ssh_client,"pwd")
    services.send_cmd(ssh_client,"dnf makecache && dnf upgrade -y")

    """Установка Агента"""
    services.send_cmd(ssh_client,"hostname -I")
    services.send_cmd(ssh_client,"pwd")
    services.send_cmd(ssh_client,"dnf install wget -y")
    services.send_cmd(
        ssh_client,
        f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {AGENT_URL}"
    )
    services.send_cmd(ssh_client,f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
    services.send_cmd(ssh_client,"sed -i 's/no<\/allow_inactive>/yes<allow_inactive>/gi' \
    /usr/share/polkit-1/actions/org.freedesktop.color.policy")
    services.send_cmd(ssh_client,"rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client,"systemctl --failed")
    services.send_cmd(ssh_client,"hostname -I")

if __name__ == "__main__":
    main()
