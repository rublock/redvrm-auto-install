import sys
from settings import constants, services, config

def main():
    ssh_client = services.connection(constants.BROKER_IP)

    """Обновление ОС"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf makecache && dnf upgrade -y")

    """Установка Брокера"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf install wget -y")
    services.send_cmd(
        ssh_client,
        f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {constants.BROKER_URL}"
    )
    services.send_cmd(ssh_client, f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
    services.send_cmd(ssh_client, f"chmod +x {constants.INSTALLATION_PATH}/install.sh")
    services.send_cmd(ssh_client, f"{constants.INSTALLATION_PATH}/install.sh", config.fdb)
    services.send_cmd(ssh_client, "rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client, "systemctl --failed")
    services.send_cmd(ssh_client, "hostname -I")

def remove_broker():
    """Функция для удаления брокера (вызывается явно)"""
    ssh_client = services.connection(constants.BROKER_IP)
    
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf remove $(rpm -qp --nosignature *.rpm) -y")
    services.send_cmd(ssh_client, "rm -rf /opt/redvrm /var/lib/firebird/data/dbvdi")
    services.send_cmd(ssh_client, "rm -f /etc/redis/redis.conf.rpmsave /etc/selinux/config.rpmsave")
    services.send_cmd(ssh_client, "dnf autoremove -y")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--remove":
        remove_broker()
    else:
        main()
    