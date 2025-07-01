from settings import constants, services


ssh_client = services.connection(constants.AGENT_IP)

def send_cmd(cmd, inputs=None):
    stdin, stdout, stderr = ssh_client.exec_command(cmd)
    if inputs:
        for inp in inputs:
            stdin.write(str(inp) + '\n')
            stdin.flush()
    for line in stdout:
        print(line.strip())

"""Обновление ОС"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf makecache && dnf upgrade -y")

"""Установка Агента"""
send_cmd("hostname -I")
send_cmd("pwd")
send_cmd("dnf install wget -y")
send_cmd(f"wget -P {constants.INSTALLATION_PATH} -r -np -nd -nH --cut-dirs=1 -R README.md,*index.html* {constants.AGENT_URL}")
send_cmd(f"dnf install {constants.INSTALLATION_PATH}/*.rpm -y")
send_cmd("sed -i 's/no<\/allow_inactive>/yes<allow_inactive>/gi' \
/usr/share/polkit-1/actions/org.freedesktop.color.policy")
