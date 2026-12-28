import sys

from settings import constants, services, config


def main():
    #TODO: добавить подсчет времени установки

    ssh_client = services.connection(config.BROKER_IP)

    """Обновление ОС"""
    services.send_cmd(ssh_client, "hostname -I", check=True)
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf makecache && dnf upgrade -y", check=True)

    """Установка Брокера"""
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client,"dnf install wget -y", check=True)
    services.send_cmd(
        ssh_client,
        f"wget -r -np -nH --cut-dirs=2 -P {constants.INSTALLATION_PATH} -R 'index.html*' {config.BROKER_URL}",
        check=True,
    )
    services.send_cmd(ssh_client, f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y", check=True)

    #import pdb; pdb.set_trace() # Остановка кода если нужно установить Брокер вручную

    if "vdi" in config.BROKER_URL.lower():
        script_name = "install_standart.sh"
        inputs = config.fdb_vdi
    else:
        script_name = "install.sh"
        inputs = config.fdb_terminal

    services.send_cmd(
        ssh_client,
        f"chmod +x {constants.INSTALLATION_PATH}/{script_name}",
        check=True,
    )
    services.send_cmd(
        ssh_client,
        f"{constants.INSTALLATION_PATH}/{script_name}",
        inputs,
    )

    services.send_cmd(ssh_client, "rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client, "systemctl --failed")
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(
        ssh_client,
        "sed -i.bak 's/\"access_expire_minutes\":[[:space:]]*[0-9]*,/"
        "\"access_expire_minutes\": 1440,/' /opt/redvrm/broker_token/config/settings.json",
        check=True,
    )

def remove_broker():

    """Удаление брокера"""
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
    