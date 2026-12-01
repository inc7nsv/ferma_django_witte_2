# Запуск через XAMPP и размещение сайта

## Локальный Apache в XAMPP

В этом варианте Apache принимает запрос на локальном порту 8081 и передаёт его Django на порт 8000. В Django остаются маршрутизация, шаблоны, файлы оформления и работа с SQLite. Для демонстрации понадобятся оба работающих процесса.

1. Запустите Django по инструкции в README и проверьте главную по адресу <http://127.0.0.1:8000/>.
2. Установите XAMPP для Windows. Остановите Apache в XAMPP Control Panel перед редактированием его конфигурации.
3. Скопируйте `deploy/xampp-farm.conf` в `C:\xampp\apache\conf\extra\xampp-farm.conf`. Если XAMPP находится в другом каталоге, замените начальную часть пути.
4. В `apache/conf/httpd.conf` включите модули `proxy_module` и `proxy_http_module`, сняв начальный символ `#` у соответствующих строк `LoadModule`, если он есть. Добавьте однократно строку `Include conf/extra/xampp-farm.conf`.
5. В командной строке Windows выполните `C:\xampp\apache\bin\httpd.exe -t`. При результате `Syntax OK` запустите Apache в панели XAMPP.
6. Откройте <http://127.0.0.1:8081/>. Проверьте вход и отправку сообщения именно по этому адресу. Если Apache не запускается, посмотрите журнал ошибок в панели и проверьте, свободны ли его порты. Если прокси возвращает 503, проверьте, работает ли Django на 8000.

## Публичный Git-репозиторий

В папке архива есть `history.bundle` с историей создания этой версии. Файл переносит локальную ветку main вместе с исходниками. Из родительского каталога выполните:

```sh
git clone farm/history.bundle farm-source
cd farm-source
git log --oneline
```

Создайте в своём GitHub или GitFlic пустой публичный репозиторий и скопируйте его HTTPS-адрес. Вместо `URL_РЕПОЗИТОРИЯ` введите этот адрес:

```sh
git remote set-url origin URL_РЕПОЗИТОРИЯ
git push -u origin main
```

В историю входят код, статьи, иллюстрации и инструкции. Локальные пароли и демонстрационная SQLite-база исключены. Для последующих изменений делайте обычные коммиты по мере работы. Ссылку на репозиторий скопируйте после проверки его доступности без входа. История описывает работу над этой версией и не подтверждает активность в прошедшие недели практики.

## Хостинг с постоянным диском и WSGI

Пример настройки приведён для PythonAnywhere. В аккаунте выберите доступный бесплатный тариф с Python Web app. Домен приложения и домашний каталог возьмите из панели аккаунта.

1. В Bash-консоли хостинга клонируйте публичный репозиторий в каталог `~/farm`. Установите зависимости и заполните чистую базу из исходников:

```sh
cd ~/farm
python3.12 -m venv ~/.venvs/farm
source ~/.venvs/farm/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_farm
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

2. В разделе Web создайте приложение с ручной настройкой и той же версией Python. В поле Virtualenv укажите абсолютный путь к `.venvs/farm`. Включите HTTPS для выданного адреса.
3. Сгенерируйте закрытый ключ вне каталога исходников. В консоли аккаунта:

```sh
umask 077
python -c "import secrets; print(secrets.token_urlsafe(64))" > ~/.farm-secret
```

4. В конфигурационном WSGI-файле панели разместите следующие строки. Укажите **собственный домен из панели** без схемы и пути:

```python
import os
import sys
from pathlib import Path

home = Path.home()
sys.path.insert(0, str(home / "farm"))
os.environ["FARM_HOST"] = "ИМЯ_ПРИЛОЖЕНИЯ.pythonanywhere.com"
os.environ["FARM_SECRET_KEY"] = (home / ".farm-secret").read_text().strip()
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

5. Для `/static/` можно указать каталог `/home/ИМЯ/farm/staticfiles` в настройках Static files. При отсутствии отдельного сопоставления собранные файлы раздаёт WhiteNoise. Нажмите Reload.
6. Войдите через HTTPS в `/admin/` под суперпользователем. Создайте отдельного пользователя для сотрудника, установите флажки «Активный» и «Статус персонала», добавьте группу «Сотрудники фермы». Пароль задайте при создании. Обычный кабинет создайте через регистрацию на сайте. В отчёт идут эти две демонстрационные учётные записи.
7. В приватном окне проверьте главную, стили, форму входа, переписку, контрастный режим и страницу 404. Для отчёта сохраните фактический HTTPS-адрес. После изменения кода обновите исходники, выполните миграции, сборку статики и Reload. Базу на постоянном диске сохраняйте между обновлениями.

[Инструкция PythonAnywhere по развёртыванию Django](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/)
