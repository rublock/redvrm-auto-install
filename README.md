# redsoft-paramiko
Автоматизация рутинных задач в компании Red-Soft

Установка Брокера, Агента на виртуальной машине

- Переименоваить файл sample.env -> .env
- Заполнить .env
- Запустить вирутальное окружение
```bash

source .venv/bin/activate
```

установка Брокера
```bash

python broker.py
```
удаление Брокера
```bash

python broker.py --remove
```
запуск уcтановки Клиента с Селениум сервером
```bash

python client.py --selenium
```
