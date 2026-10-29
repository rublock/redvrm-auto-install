# REDVRM AUTO INSTALL

Автоматизация рутинных задач в компании Red-Soft

Установка компонентов РЕД ВРМ на виртуальную машину

Если оставить опле IP адрес пустым, то будет создана машина в системе РЕД Виртуализация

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
установка Агента
```bash
python agent.py
```
установка клиента
```bash
python client.py
```
запуск уcтановки Клиента с Селениум сервером
```bash
python client.py --selenium
```
обновление пакетов на хосте
```bash
python update.py
```
