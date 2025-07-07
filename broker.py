import threading
import time

from settings import constants, services, config

ssh_client = services.connection(constants.BROKER_IP)

def read_output(stdout):
    for line in stdout:
        print(line.strip())

def read_inputs(inputs, stdin):
    for inp in inputs:
        if inp == 'timeout':
            time.sleep(30)
            continue
        else:
            stdin.write(str(inp) + '\n')
    stdin.flush()


def send_cmd(cmd, inputs=None):
    print(f'Запускается команда: {cmd}')
    stdin, stdout, stderr = ssh_client.exec_command(cmd, get_pty=True)

    output_thread = threading.Thread(target=read_output, args=(stdout,))
    output_thread.daemon = True
    output_thread.start()

    if inputs:
        read_inputs(inputs, stdin)

    output_thread.join()

"""Обновление ОС"""
# send_cmd("hostname -I")
# send_cmd("pwd")
# send_cmd("dnf makecache && dnf upgrade -y")

"""Установка Брокера"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {constants.BROKER_URL}")
send_cmd(f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
send_cmd(f"chmod +x {constants.INSTALLATION_PATH}/install.sh")
send_cmd(f"{constants.INSTALLATION_PATH}/install.sh", config.fdb)
send_cmd("systemctl --failed")

"""Удаление Брокера"""
# send_cmd("hostname -I")
# send_cmd("pwd")
# send_cmd("dnf remove $(rpm -qp --nosignature *.rpm) -y")
# send_cmd("rm -rf /opt/redvrm /var/lib/firebird/data/dbvdi")
# send_cmd("rm -f /etc/redis/redis.conf.rpmsave /etc/selinux/config.rpmsave")
# send_cmd("dnf autoremove -y")
