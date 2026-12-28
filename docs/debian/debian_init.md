---
title: "Debian configure"
tags: [debian, configure, install]
description: "Debian configure"
last_modified_at: 2026-12-20
weight: -10
---

# Debian configure

## Встановлення системи

Ця інструкція написана для Debian 13.8 (trixie)

Не буду розписувати як встановлювати Debian, скажу тільки те, що я використовую розмітку диска під LVM, все в одному розділі.

Інсталятор пише репозиторії у deb822: `/etc/apt/sources.list.d/debian.sources`. Файла `/etc/apt/sources.list` на свіжій системі немає. `apt-key` видалено, ключі третіх репів тільки через `signed-by=`.

При встановленні пакетів відзначаємо тільки:
- SSH Server
- Standard system utilities

після перезавантаження вже у встановлену OS, даємо права рута своєму користувачеві
```bash
apt install sudo
/sbin/usermod -aG sudo ваш користувач
```
якщо не хочемо повторно вводити свій пароль при виконанні `sudo` змінимо налаштування для групи 'sudo':

```
sudo sed -i 's/^%sudo\s\+ALL=(ALL:ALL)\s\+ALL/%sudo\tALL=(ALL:ALL) NOPASSWD:ALL/' /etc/sudoers
```

## History key search

Покращимо навігацію та зберігання історії введених команд
```bash
cat <<EOT >> ~/.bashrc
eval "$(dircolors -b)"                # Підтримка кольорів у терміналі
export LS_OPTIONS='--color=auto'
alias ls='ls $LS_OPTIONS'
alias ll='ls $LS_OPTIONS -l'
alias l='ls $LS_OPTIONS -lA'
alias df='df -h -x tmpfs'
alias du='du -sh'

# ===== [ІСТОРІЯ КОМАНД] =====
# Увімкнути розширення історії лише в інтерактивному режимі
if [[ $- == *i* ]]; then
#    shopt -s histappend 2>/dev/null   # Додає до історії, а не перезаписує
#    shopt -s cmdhist 2>/dev/null      # Команди в одному рядку записуються повністю
    shopt -s lithist 2>/dev/null      # Зберігає багаторядкові команди з перенесенням
fi
export PROMPT_COMMAND="history -a; history -n" # Зберігає історію в реальному часі (після кожної команди)
export HISTSIZE=10000 # Кількість команд у сесії
export HISTFILESIZE=20000 # Кількість команд у файлі
export HISTCONTROL=ignoreboth:erasedups # Ігнорує дублікати та команди з пробілом; знищує дублікати з історії
export HISTIGNORE='ls:ps:history*:cd ..:clear:EOT:EOL:EOF' # Не зберігати певні команди в історії
# ===== [АВТОДОПОВНЕННЯ] =====
if [ -f /etc/bash_completion ]; then
    . /etc/bash_completion
elif [ -f /usr/share/bash-completion/bash_completion ]; then
    . /usr/share/bash-completion/bash_completion
fi
EOT
source ~/.bashrc
```

## Навігація в істрії команд стрілками

Створюємо файл ~/.inputrc:
```bash
cat <<EOT >> ~/.inputrc
# Respect default shortcuts.
\$include /etc/inputrc
## arrow up
"\e[A":history-search-backward
## arrow down
"\e[B":history-search-forward
EOT
bind '"\e[A": history-search-backward'
bind '"\e[B": history-search-forward'
```

## Встановлення необхідних програм

Після встановлення системи та налаштування мережі, підключаємось по SSH

Налаштування будемо проводити під користувачем root
```bash
sudo -s
вводимо пароль, якщо потрібно
```

оновимо репозиторій
```bash
apt update && apt -y full-upgrade && sync
```

Потім я встановлюю стандартний набір софту
```bash
apt -y install linux-headers-amd64 gcc make gnupg net-tools wget curl mc htop nano
apt -y install libperl-dev cpanminus subversion git
apt -y autoremove
```

`linux-headers-$(uname -r)` після `full-upgrade` часто не збігається з метапакетом ядра. `linux-headers-amd64` їде за `linux-image-amd64`.

Можемо зразу змінити текстовий редактор за замовчуванням командою

```
select-editor
```

вона покаже такий вивід:
```bash
Select an editor.  To change later, run 'select-editor'.
  1. /bin/nano        <---- easiest
  2. /usr/bin/mcedit
  3. /usr/bin/vim.tiny

Choose 1-3 [1]:
```
Я обираю `nano`

Якщо система на віртуалці під KVM\QEMU, то установимо QEMU-агент для зв'язку з гіпервізором
```bash
apt install qemu-guest-agent

systemctl enable qemu-guest-agent
systemctl start qemu-guest-agent
systemctl status qemu-guest-agent
```

## Очищення локальної пошти

```bash
cat <<EOT > /etc/cron.daily/cleanup-clientmqueue
#!/bin/sh
find /var/spool/clientmqueue/ -type f -delete
EOT
chmod +x /etc/cron.daily/cleanup-clientmqueue
```

## Change hostname

```
hostnamectl set-hostname nod2.examle.org
nano /etc/hosts
```

## Renew ssh certs & machine-id

За потреби, особливо після клонування віртуалок, на новій вм бажано оновити сертифікати і ідентифікатор машини

OpenSSH 10. DSA-ключів більше немає, навіть як `HostKey`. `dpkg-reconfigure` зробить rsa, ecdsa, ed25519.

```
rm -v /etc/ssh/ssh_host_*
dpkg-reconfigure openssh-server
```

```bash

OLD_ID=$(cat /etc/machine-id)
rm -f /etc/machine-id /var/lib/dbus/machine-id && \
dbus-uuidgen --ensure && \
systemd-machine-id-setup &&
systemctl restart systemd-journald && \
NEW_ID=$(cat /etc/machine-id) && \
for DIR in /var/log/journal/* /run/log/journal/*; do
    if [ -d "$DIR" ] && [ "$(basename "$DIR")" != "$NEW_ID" ]; then
        rm -rf "$DIR"
        echo "Видалено старий каталог: $DIR"
    fi
done && \
echo -e "=== Перевірка ID ===\n\tOLD ID: $OLD_ID\n\tNEW ID: $NEW_ID"
```

## Disabling the IPv6

В разі не використання IPv6 їх краще вимкнути

```bash
cat <<EOT > /etc/sysctl.d/no_ipv6.conf
# Disabling the IPv6
net.ipv6.conf.all.disable_ipv6 = 1
net.ipv6.conf.default.disable_ipv6 = 1
net.ipv6.conf.lo.disable_ipv6 = 1
EOT
sysctl --system
update-initramfs -u
```

Перевіримо

```
sysctl net.ipv6.conf.all.disable_ipv6
```

## /tmp

На trixie `/tmp` — tmpfs, стеля 50% RAM. Дамп бази або розпакування архіву туди з'їсть пам'ять. Каталог на диску:

```bash
systemctl mask tmp.mount
reboot
```

Або лишити tmpfs, але врізати розмір — `systemctl edit tmp.mount`:

```bash
[Mount]
Options=mode=1777,nosuid,nodev,size=2G
```

## swapfile

Імена з інсталятора: VG `debian-vg`, LV `root` і `swap_1`. Перед видаленням перевір `vgs` і `lvs` — VG може зватись за hostname.

```bash
swapoff -a
lvremove -y /dev/debian-vg/swap_1
fallocate -l 8G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
printf '%s\n' '/swapfile none swap sw 0 0' >> /etc/fstab
printf '%s\n' 'RESUME=none' > /etc/initramfs-tools/conf.d/resume
lvresize -l +100%FREE /dev/debian-vg/root
resize2fs /dev/debian-vg/root
update-initramfs -uk all
update-grub
```

У `/etc/fstab` закоментуй старий рядок swap на LV, якщо він лишився.

## Інше

[https://www.aitishnik.ru/razmetka-diskov-v-debian-s-pomoschiu-lvm.html](https://www.aitishnik.ru/razmetka-diskov-v-debian-s-pomoschiu-lvm.html)
