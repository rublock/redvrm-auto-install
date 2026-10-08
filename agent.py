from settings import constants, services
from settings.ovirt import make_vm
from settings.services import make_vm_name, make_vm_url


def main():

    install_urls = [
        "http://10.81.15.62/Release-Term-1.1.0/Agent/RedOS8/",
        "http://10.81.15.62/Release-1.1.0/Agent/RedOS8/",
        "http://10.81.15.62/VDI-1.1.3/Agent/RedOS8/",
        #TODO: добавить собстенный ввод url
        ]

    numbered_install_urls = "\n".join(f"{i + 1}) {url}" for i, url in enumerate(install_urls))

    print(f"Возможные варианты установки:\n{numbered_install_urls}")

    AGENT_URL = make_vm_url(int(input("Выбирите вариант: ")), install_urls)

    quetion = input("Тербуется ли создание машины в oVirt: [y/n] ")

    if quetion == "y":
        vm_name = make_vm_name(AGENT_URL)
        AGENT_IP = make_vm(vm_name, constants.CLUSTER_NAME, constants.TEMPLATE_NAME)
    else:
        AGENT_IP = input("Укажите IP адрес Агента: ")
        remove_agent(AGENT_IP)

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
    services.send_cmd(ssh_client,f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y --allowerasing")
    services.send_cmd(ssh_client,"sed -i 's/no<\/allow_inactive>/yes<allow_inactive>/gi' \
    /usr/share/polkit-1/actions/org.freedesktop.color.policy")
    services.send_cmd(ssh_client, "sudo dnf install @MATE --allowerasing -y")
    services.send_cmd(ssh_client,
            """sudo tee /etc/sysconfig/desktop << 'EOF'
        #Gnome:

        #PREFERRED="/bin/gnome-session"
        #DESKTOP="gnome"
        #DISPLAYMANAGER="gnome"

        #Mate:

        PREFERRED="/bin/mate-session"
        DESKTOP="mate"
        DISPLAYMANAGER="mate"

        #Cinnamon:

        #PREFERRED="/bin/cinnamon-session"
        #DESKTOP="cinnamon"
        #DISPLAYMANAGER="cinnamon"

        #KDE:

        #DESKTOP="KDE"
        #DISPLAYMANAGER="KDE"
        EOF"""
    )
    services.send_cmd(ssh_client, "dnf install gdm -y")
    services.send_cmd(ssh_client, "sudo systemctl disable sddm")
    services.send_cmd(ssh_client, "systemctl enable gdm")
    services.send_cmd(ssh_client,"rpm -qa --last | head -n 5")
    services.send_cmd(ssh_client,"systemctl --failed")
    services.send_cmd(ssh_client,"hostname -I")

def remove_agent(agent_ip):
    """Удаление агента"""
    ssh_client = services.connection(agent_ip)
    services.send_cmd(ssh_client, "hostname -I")
    services.send_cmd(ssh_client, "pwd")
    services.send_cmd(ssh_client, "dnf remove redvrm-agent reddirect-client reddirect-server -y")
    services.send_cmd(ssh_client, "rm -f *.rpm")
    services.send_cmd(ssh_client, "dnf autoremove -y")

if __name__ == "__main__":
    main()
