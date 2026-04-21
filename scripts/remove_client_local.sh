#!/bin/bash

# Поиск и удаление пакетов redvrm-client-term и reddirect-client

# Находим оба пакета и удаляем одной командой
packages=$(rpm -qa | grep -E "^(redvrm-client-term|reddirect-client)-[0-9]")

if [ -n "$packages" ]; then
    echo "Найдены пакеты: $packages"
    dnf remove -y $packages
else
    echo "Пакеты не найдены"
fi
