import re
from settings import services

def parse_package_name(filename):
    """
    Вытаскивает чистое имя пакета из имени файла.
    """
    clean_input = filename.replace(".rpm", "")
    match = re.match(r"^(.*?)-\d+\..*$", clean_input)
    if match:
        return match.group(1)
    return clean_input

def main():

    services.setup_logging()

    broker_ip = input("Введитете IP-адрес хоста для обновление пакета: ").strip()

    if not broker_ip:
        print("Неверный IP-адрес. Отмена.")
        return

    print(f"Подключаюсь к {broker_ip}...")
    ssh_client = services.connection(broker_ip)

    download_dir = "/root/"
    
    print("Введите 'q' для выхода.\n")

    while True:

        package_url = input("Вставьте ссылку на новый .rpm (или 'q' для выхода): ").strip()
        
        if package_url.lower() == 'q':
            print("Выход.")
            break
        if not package_url:
            print("Cсылка пустая. Отмена операции.\n")
            continue

        filename = package_url.split('/')[-1]
        if not filename.endswith(".rpm"):
            print(f"Это не пакет .rpm: {filename}\n")
            continue

        package_name = parse_package_name(filename)
        print(f"\nИз ссылки распознан пакет: {package_name}")

        rpm_path = f"{download_dir}{filename}"
        
        print(f"Очищаю все старые версии {package_name}*.rpm из {download_dir}...")
        services.send_cmd(ssh_client, f"rm -f {download_dir}{package_name}*.rpm", check=False)

        print(f"Скачиваю {filename} в {download_dir}...")
        services.send_cmd(ssh_client, f"wget -O {rpm_path} {package_url}", check=True)

        print(f"Удаляю старую версию {package_name} из системы...")
        services.send_cmd(ssh_client, f"dnf remove {package_name} -y --noautoremove", check=False)

        print(f"Устанавливаю новый {filename}...")
        services.send_cmd(ssh_client, f"dnf localinstall {rpm_path} --nogpgcheck -y", check=True)

        print("Проверяю, что пакет встал...")
        installed_version = services.send_cmd(ssh_client, f"rpm -q {package_name}", check=True)
        print(f"Результат: {installed_version}")

        print(f"Пакет {package_name} успешно обновлен! Файл сохранен в {rpm_path}\n")

if __name__ == "__main__":
    main()
