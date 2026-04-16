import time

import requests

import xml.etree.ElementTree as ET

base_url = "https://vrm-engine.qa.qa/ovirt-engine/api/vms/"
auth = ('maksim.evlanov@internal', 'qqqwww12!')
vm_id = None


def create_vm():
    """Создает виртуальную машину и возращает ее id"""
    data = {
        'cluster': {'name': 'Default'},
        'name': 'cli-autotest-11571b14',
        'template': {'name': 'Godunov_R_110_Image_REDOS8_template_2026_04_08_22_15'}
    }

    response = requests.post(base_url, json=data, verify=False, auth=auth)

    root = ET.fromstring(response.text)

    return root.attrib.get('id')

def start_vm():
    """Запускает виртуальную машину по id"""
    headers = {"Content-Type": "application/xml", "Accept": "application/xml"}
    xml_data = "<action/>"

    global vm_id
    vm_id = create_vm()

    time.sleep(30)

    start_vm_url = base_url + f"{vm_id}/start"

    response = requests.post(start_vm_url, data=xml_data, headers=headers, verify=False, auth=auth)

    time.sleep(60)

    # Отладка
    print(response.status_code)
    print(response.text)
    print(response.headers)
    print(vm_id)

def get_reported_devices(vm_id):
    """Получить reporteddevices виртуальной машины"""
    pass


