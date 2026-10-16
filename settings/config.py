from settings import constants, services
from settings.ovirt import make_vm
from settings.services import make_vm_name, make_vm_url


services.setup_logging()

install_urls = [
        "http://10.81.15.62/Release-Term-1.1.0/Broker/",
        "http://10.81.15.62/Release-1.1.0/Broker/",
        "http://10.81.15.62/VDI-1.1.3/Broker/",
        "http://10.81.15.62/VDI-1.1.4/Broker/",
        #TODO: добавить собстенный ввод url
        ]

numbered_install_urls = "\n".join(f"{i + 1}) {url}" for i, url in enumerate(install_urls))
numbered_templates = "\n".join(f"{i + 1}) {t}" for i, t in enumerate(constants.TEMPLATES))

print(f"Возможные варианты установки:\n{numbered_install_urls}")

BROKER_URL = make_vm_url(int(input("Выберите вариант: ")), install_urls)

print(f"Доступные шаблоны:\n{numbered_templates}")

TEMPLATE_NAME = make_vm_url(int(input("Выберите шаблон: ")), constants.TEMPLATES)

question = input("Требуется ли создание машины в oVirt: [y/n] ")

if question == "y":
    vm_name = make_vm_name(BROKER_URL)
    BROKER_IP = make_vm(vm_name, constants.CLUSTER_NAME, TEMPLATE_NAME)
else:
    BROKER_IP = input("Укажите IP адрес Брокера: ")

#TODO: вопросы вынести в отдельный файл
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

fdb_terminal = [
        "y", # Хотите сменить пароль SYSDBA? [д/Н]:
        "admin", # Введите новый пароль SYSDBA:
        "admin", # Повторите новый пароль SYSDBA:
        "dbvdi", # Введите имя БД (по-умолчанию dbvdi)
        "dbvdi", # Введите пароль от Redis (по-умолчанию dbvdi)
        "dbvdi", # Повторите пароль от Redis:
        f"{BROKER_IP}", # Введите IP сервера:
        240, # ожидание установки и настройки сервисов в секундах
        "admin", # Введите логин админа (по-умолчанию login)
        "admin", # Введите пароль (по-умолчанию password)
        "admin", # Повторите пароль:
        "n", # Хотите сменить пароль SYSDBA? [д/Н]:
    ]

fdb_vdi = [
        "y", # Хотите сменить пароль SYSDBA? [д/Н]:
        "admin", # Введите новый пароль SYSDBA:
        "admin", # Повторите новый пароль SYSDBA:
        "dbvdi", # Введите имя БД (по-умолчанию dbvdi)
        "dbvdi", # Введите пароль от Redis (по-умолчанию dbvdi)
        "dbvdi", # Повторите пароль от Redis:
        f"{BROKER_IP}", # Введите IP сервера:
        240, # ожидание установки и настройки сервисов в секундах
        "admin", # Введите логин админа (по-умолчанию login)
        "admin", # Введите пароль (по-умолчанию password)
        "admin", # Повторите пароль:
        "n", # Настроить SSL? [д/Н]:
    ]
