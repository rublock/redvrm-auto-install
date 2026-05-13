from settings import constants
from settings.ovirt import make_vm
from settings.services import make_vm_name

BROKER_URL = input("Укажите адрес установочных файлов Брокера: ")

quetion = input("Тербуется ли создание машины в oVirt: [y/n] ")

if quetion == "y":
    vm_name = make_vm_name(BROKER_URL)
    BROKER_IP = make_vm(vm_name, constants.CLUSTER_NAME, constants.TEMPLATE_NAME)
else:
    BROKER_IP = int(input("Укажите IP адрес Брокера: "))

rdb = [
        "2", # выбор языка
        "", "", "", "", "", "", "", "", "", "", # 10 enters
        "y", # лицензионное соглашение
        "1", # архитектура сервера
        "admin", "admin", # логин/пароль системного администратора
        "",
        "timeout", # ожидание установки RedDataBase
        "admin", # продублировать пароль системного администратора
        "dbvdi", # имя БД
        "dbvdi", # пароль от Redis
        f"{BROKER_IP}", # IP адрес сервера
        "admin", "admin", # логин/пароль админа
    ]

fdb = [
        "", # Press Enter to start installation or ^C to abort
        "admin", # Press Enter new password for SYSDBA user
        "admin", # Продублируйте пароль системного администратора
        "dbvdi", # Введите имя БД (по-умолчанию dbvdi)
        "dbvdi", # Введите пароль от Redis (по-умолчанию dbvdi)
        f"{BROKER_IP}", # IP адрес сервера
        40, # ожидание установки FireBirdDataBase в секундах
        "admin", # Введите логин админа (по-умолчанию login)
        "admin", # Введите пароль (по-умолчанию password)
    ]
