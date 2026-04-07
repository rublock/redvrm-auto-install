# REDVRM AUTO INSTALL

Автоматизация рутинных задач в компании Red-Soft

Установка компонентов РЕД ВРМ на виртуальную машину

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