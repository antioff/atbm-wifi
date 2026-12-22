# atbm-wifi: драйвер USB Wi-Fi AltoBeam для AltLinux (p11)

Пакеты `kernel-modules-atbm-wifi-6.12` и `kernel-modules-atbm-wifi-6.18`:
модуль `atbm6032.ko` для USB Wi-Fi адаптеров AltoBeam ATBM6032
(USB `007a:8888`, в `lsusb` «AltoBeam_WIFI», 802.11b/g/n, HT20/HT40).
В ядре драйвера для них нет. После установки пакета под своё ядро
адаптер становится `wlan0`, дальше NetworkManager как обычно.

Прошивка чипа вшита в модуль (`firmware_usb.h` из upstream), файл в
`/lib/firmware` не нужен. Второй интерфейс адаптера, USB-накопитель
(виртуальный CD с драйверами Windows, в системе `sr1` «MSC»), работе не
мешает.

Upstream: https://github.com/gtxaspec/atbm-wifi (драйвер AltoBeam для
линейки 6xxx, исходно для встраиваемых систем), лицензия GPL-2.0
(`MODULE_LICENSE("GPL")`), тегов нет. Зеркало: `antioff/atbm-wifi`
(публичный).

## Описание программы

### Что это и для чего

Драйвер для дешёвых USB-адаптеров Wi-Fi на чипе AltoBeam ATBM6032. Без него
Linux видит адаптер в `lsusb`, но сеть не появляется. Стандарт 802.11b/g/n, только
2,4 ГГц.

### Установка

От root, под своё ядро (`uname -r`):

```bash
apt-get update && apt-get install kernel-modules-atbm-wifi-6.12
```

Для ядра 6.18 пакет `kernel-modules-atbm-wifi-6.18`. Затем переподключите
адаптер.

### Настройка

Модуль загружается сам при подключении адаптера. Настройка сети обычная, через
NetworkManager. Параметры модуля (нужны редко) можно посмотреть так:

```bash
/sbin/modinfo -p atbm6032
```

Задают их в `/etc/modprobe.d/atbm6032.conf` строкой `options atbm6032 ИМЯ=ЗНАЧЕНИЕ`.

### Как пользоваться

1. Вставить адаптер.
2. Проверить, что появился интерфейс `wlan0`.
3. Выбрать сеть в значке NetworkManager или командой `nmcli`.

### Примеры

Подключиться из командной строки (пароль программа спросит сама):

```bash
nmcli device wifi list
nmcli --ask device wifi connect "ИМЯ_СЕТИ"
```

Точка доступа, если её умеет драйвер (не проверялось):

```bash
iw list | grep -A10 'Supported interface modes'
nmcli device wifi hotspot ifname wlan0 ssid test
```

### Быстрые команды

| Задача | Команда |
|---|---|
| виден ли адаптер | `lsusb -d 007a:8888` |
| загружен ли модуль | `lsmod \| grep atbm` |
| загрузить вручную (от root) | `modprobe atbm6032` |
| сообщения драйвера | `dmesg \| grep -i atbm` |
| состояние Wi-Fi | `nmcli device status` |
| не выключен ли радиомодуль | `rfkill list` |

После обновления ядра Wi-Fi пропал: нужна сборка модуля под новое ядро, обновите
пакет.

### Что проверено

Имя модуля, код устройства и автозагрузка сверены с содержимым пакета. Команды
`nmcli` приведены по её документации.

## Как устроен репозиторий

Клон upstream (remote `upstream`), ветка `afalina` от `upstream/master`.
Наши правки сборки отдельным коммитом «AltLinux: build for ALT p11
kernels 6.12 and 6.18»:

- `.config`: конфигурация `configs/atbm6032.config` (USB, 007a:8888), но
  прошивка вшита (`CONFIG_ATBM_USE_FIRMWARE_H=y` вместо `..._BIN`);
- `Makefile`: убран голый `export` (выгружал все переменные kbuild в
  окружение, каждый вызов shell заново их вычислял, сборка не кончалась);
- `hal_apollo/Makefile`: аргумент `net_device` у `set_monitor_channel()`
  (cfg80211, появился в 6.13, ALT перенёс его в своё 6.12) определяется
  по заголовку ядра, а не по версии;
- `hal_apollo/mac80211/wext_cfg.c`: не хватало `return` в функции
  (ошибка `-Werror=return-type`).

`.gear/rules`: `tar: .` (всё дерево `afalina`), spec `.gear/atbm-wifi.spec`.

Версия: `Version` = `DRIVER_VER` из `hal_apollo/svn_version.h` (3174),
`Release: alt<N>.git<дата коммита upstream>`, коммит upstream в
`%define upcommit`.

## Сборка и выкладка

```bash
~/aflinux/git/RPM/build-gear.sh atbm-wifi
```

## Обновление

Модули собираются ровно под версию ядра (как `usb-vhci`), поэтому
после каждого обновления ядер 6.12 или 6.18 в p11 пакет пересобирается:

```bash
cd ~/aflinux/git/RPM/atbm-wifi
./update-sources.sh        # новые коммиты upstream и версии ядер p11, коммит, тег
./update-sources.sh -c     # то же и сборка с выкладкой
```

Вручную: `git fetch upstream && git merge upstream/master`, в spec
`upcommit`, `Version`, `Release`, версии ядер `k612_*`, `k618_*`
(`apt-cache policy kernel-headers-modules-6.12`), `add_changelog`,
`git commit`, `gear-create-tag`, сборка.

Если upstream поменяет те же строки, что и наш коммит, `merge` даст
конфликт: разрешить руками, сохранив смысл правок выше. Проверка после
сборки: `modinfo atbm6032.ko | grep -E 'vermagic|alias'` (нужен alias
`usb:v007Ap8888`).

## Что встроено и почему

- Своя копия mac80211 внутри модуля (`hal_apollo/mac80211`, символы с
  префиксом): так устроен драйвер AltoBeam, с системным mac80211 он не
  работает.
- Прошивка чипа (`firmware/firmware_usb.h`): двоичный образ AltoBeam,
  отдельно нигде не поставляется.
