import time

from settings import constants, services, config

ssh_client = services.connection(constants.BROKER_IP)

def send_cmd(cmd, inputs=None):
    stdin, stdout, stderr = ssh_client.exec_command(cmd)
    count = 0
    if inputs:
        for inp in inputs:
            stdin.write(str(inp) + '\n')
            if count == 5 or count == 15:
                time.sleep(20) # ожидание установки базы данных
                stdin.flush()
            count += 1
            stdin.flush()
    for line in stdout:
        print(line.strip())

"""Обновление ОС"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")

"""Установка Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {constants.BROKER_URL}")
send_cmd(f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
send_cmd(f"chmod +x {constants.INSTALLATION_PATH}/install.sh")
send_cmd(
    f"{constants.INSTALLATION_PATH}/install.sh",
    config.fdb, #TODO требуется доработка
)
send_cmd("systemctl status broker_admin")

"""Удаление Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf remove $(rpm -qp --nosignature *.rpm) -y")
send_cmd("rm -rf /opt/redvrm /var/lib/firebird/data/dbvdi")
send_cmd("rm -f /etc/redis/redis.conf.rpmsave /etc/selinux/config.rpmsave")
send_cmd("dnf autoremove -y")
