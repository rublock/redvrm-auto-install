import paramiko

from settings import constants


def connection(host_ip):
    ssh_client = paramiko.SSHClient()
    ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh_client.connect(
        hostname=host_ip, port=constants.PORT, username=constants.USER_NAME, password=constants.PASSWORD
    )
    return ssh_client
