import sys
import threading
import time
import json

from settings.api_requests import get_json, post_json, post_raw
from settings.services import spinner


def extract_vm(data):
    """Привести ответ API к одному объекту VM

    :param data: Ответ API с данными виртуальной машины
    :return: Словарь с данными виртуальной машины
    """
    vm_data = data.get("vm", data)

    if isinstance(vm_data, list):
        return vm_data[0]

    return vm_data

def get_vm_by_name(vm_name):
    """Получить виртуальную машину по имени

    :param vm_name: Имя виртуальной машины
    :return: Словарь с данными виртуальной машины или None
    """
    data = get_json("vms", params={"search": f"name={vm_name}"})
    vm_list = data.get("vm", [])

    if isinstance(vm_list, list):
        return vm_list[0] if vm_list else None

    if isinstance(vm_list, dict):
        return vm_list

    return None

def get_vm_id_by_name(vm_name):
    """Получить ID виртуальной машины по имени

    :param vm_name: Имя виртуальной машины
    :return: ID виртуальной машины
    """
    vm = get_vm_by_name(vm_name)
    return vm["id"]

def wait_until_vm_is_created(vm_id, timeout=600, delay=10):
    """Ждать завершения создания виртуальной машины из шаблона

    :param vm_id: ID виртуальной машины
    :param timeout: Таймаут ожидания в секундах
    :param delay: Интервал между проверками в секундах
    :return: Словарь с данными виртуальной машины
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        vm = get_vm_by_id(vm_id)
        status = vm.get("status")
        creation_status = vm.get("creation_status")

        if status == "down" and creation_status in (None, "complete"):
            return vm

        time.sleep(delay)

def create_vm_from_template(vm_name, cluster_name, template_name):
    """Создает виртуальную машину из шаблона
    
    :param vm_name: Имя создаваемой виртуальной машины
    :param cluster_name: Имя кластера, в котором будет создана ВМ
    :param template_name: Имя шаблона, из которого создается ВМ
    :return: Словарь с данными созданной виртуальной машины, содержащий ID и другую информацию
    """
    data = {
        "cluster": {"name": cluster_name},
        "name": vm_name,
        #TODO: сделать выбор шаблона пользователем
        "template": {"name": template_name},
    }

    return post_json("vms", data=data)

def start_vm(vm_id):
    """Запустить виртуальную машину

    :param vm_id: ID виртуальной машины
    :return: Ответ API
    """
    response = post_raw(
        f"vms/{vm_id}/start",
        raw_data=b"<action/>",
        headers={
            "Content-Type": "application/xml",
            "Accept": "application/json",
        },
    )
    raw = response.read().decode("utf-8")
    return json.loads(raw) if raw else {}

def get_vm_by_id(vm_id):
    """Получить виртуальную машину по ID

    :param vm_id: ID виртуальной машины
    :return: Словарь с данными виртуальной машины
    """
    data = get_json(f"vms/{vm_id}")
    return extract_vm(data)

def get_vm_status(vm_id):
    """Получить статус виртуальной машины по ID

    :param vm_id: ID виртуальной машины
    :return: Статус виртуальной машины
    """
    vm_json = get_vm_by_id(vm_id)
    return vm_json["status"]

def wait_for_vm_status(vm_id, expected_status, timeout=300, delay=5):
    """Ждать перехода виртуальной машины в нужный статус

    :param vm_id: ID виртуальной машины
    :param expected_status: Ожидаемый статус
    :param timeout: Таймаут ожидания в секундах
    :param delay: Интервал между проверками в секундах
    :return: Достигнутый статус виртуальной машины
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        current_status = get_vm_status(vm_id)
        if current_status == expected_status:
            return current_status
        time.sleep(delay)

def get_reported_devices(vm_id):
    """Получить reporteddevices виртуальной машины

    :param vm_id: ID виртуальной машины
    :return: Ответ API с reporteddevices
    """
    return get_json(f"vms/{vm_id}/reporteddevices")

def get_vm_ip(vm_id):
    """Получить первый валидный IPv4-адрес виртуальной машины

    :param vm_id: ID виртуальной машины
    :return: IPv4-адрес виртуальной машины или None
    """
    data = get_reported_devices(vm_id)
    devices = data.get("reported_device", [])

    for device in devices:
        ips_section = device.get("ips", {})
        ip_list = ips_section.get("ip", [])

        for ip_item in ip_list:
            if ip_item.get("version") != "v4":
                continue

            address = ip_item.get("address", "")
            if not address:
                continue
            if address.startswith("127.") or address.startswith("169.254."):
                continue

            return address

    return None

def wait_for_vm_ip(vm_id, timeout=600, delay=10):
    """Ждать появления IPv4-адреса у виртуальной машины

    :param vm_id: ID виртуальной машины
    :param timeout: Таймаут ожидания в секундах
    :param delay: Интервал между проверками в секундах
    :return: IPv4-адрес виртуальной машины
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        vm_ip = get_vm_ip(vm_id)
        if vm_ip:
            return vm_ip
        time.sleep(delay)

def ensure_vm_ready(vm_id, timeout=1200, delay=10):
    """Убедиться, что виртуальная машина запущена и получила IP-адрес

    :param vm_id: ID виртуальной машины
    :param timeout: Таймаут ожидания в секундах
    :param delay: Интервал между проверками в секундах
    :return: Словарь с ID и IP-адресом виртуальной машины
    """
    wait_for_vm_status(
        vm_id=vm_id,
        expected_status="up",
        timeout=timeout,
        delay=delay,
    )

    ip = wait_for_vm_ip(
        vm_id=vm_id,
        timeout=timeout,
        delay=delay,
    )

    return {
        "vm_id": vm_id,
        "vm_ip": ip,
    }

def make_vm(vm_name, cluster_name, template_name):
    """Создать виртуальную машину, запустить её и получить IP-адрес

    :param vm_name: Имя виртуальной машины
    :param cluster_name: Имя кластера
    :param template_name: Имя шаблона
    :return: Словарь с именем, ID и IP-адресом виртуальной машины
    """
    stop_event = threading.Event()
    spinner_thread = threading.Thread(target=spinner, args=(stop_event, vm_name, template_name))
    spinner_thread.daemon = True
    spinner_thread.start()

    try:
        create_vm_from_template(vm_name=vm_name, cluster_name=cluster_name, template_name=template_name)
        vm_id = get_vm_id_by_name(vm_name)
        wait_until_vm_is_created(vm_id)
        start_vm(vm_id)

        ready = False
        for _ in range(5):
            ready = ensure_vm_ready(vm_id)
            if ready:
                break
            time.sleep(10)

        if not ready:
            raise RuntimeError(f"VM {vm_id} is not ready")

        return ready["vm_ip"]
    finally:
        stop_event.set()
        spinner_thread.join()
        sys.stdout.write('\r' + ' ' * 50 + '\r')
