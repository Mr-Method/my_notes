---
title: "FreeRadius InkBridge"
---

# FreeRadius InkBridge

!!! danger "Увага!"

    Даний варіант встановлення не з офіційної документації і розроблений для нашої мережі, але може бути портований і в інші мережі!
    Він не має MySQL модуля, але є потужний модуль PERL, який дозволяє робити запити до бази набагато зручніше в плані маніпуляцій.
    На офіційному сайті FreeRadius сказано, що rlm_perl продуктивніше rlm_sql.
    Використання цього варіанта ви робите на свій страх і ризик.

Реп InkBridge для trixie зараз віддає **3.2.11-1** (збірка 2026-11-26, `libperl5.40`, `openssl-provider-legacy`). В індексі ще лежать 3.2.8–3.2.10, apt візьме 3.2.11. Гілка 3.0 на тому ж сайті є, вона не потрібна.

!!! danger "Увага!"

    Пакети з bookworm на trixie не ставляться: `libperl5.36` і `libpcre3`. Конфіг — `/etc/freeradius/` (без `3.0`, перевірено по `freeradius-config_3.2.11-1`).

Пакет Debian **3.2.7**: [freeradius](freeradius.md). SNMP: [freeradius_snmp](freeradius_snmp.md).

[https://packages.inkbridgenetworks.com/#fr32-debian](https://packages.inkbridgenetworks.com/#fr32-debian)

## Офіційний репозиторій

http://packages.inkbridgenetworks.com/#fr32-debian

Додамо PGP публічний ключ:

```bash
install -d -o root -g root -m 0755 /etc/apt/keyrings
curl -s 'https://packages.inkbridgenetworks.com/pgp/packages.networkradius.com.asc' | \
    sudo tee /etc/apt/keyrings/packages.networkradius.com.asc > /dev/null
```

!!! danger "Увага!"

    Pin має збігатися з хостом репа. Старий `origin "packages.networkradius.com"` на новому URL нічого не пінить.
```bash
printf 'Package: /freeradius/\nPin: origin "packages.inkbridgenetworks.com"\nPin-Priority: 999\n' | \
    sudo tee /etc/apt/preferences.d/networkradius > /dev/null
```

```bash
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/packages.networkradius.com.asc] http://packages.inkbridgenetworks.com/freeradius-3.2/debian/trixie trixie main" | \
    sudo tee /etc/apt/sources.list.d/inkbridge.list > /dev/null
rm -f /etc/apt/sources.list.d/networkradius.list
```

Встановимо пакети
```bash
apt-get install freeradius freeradius-utils libauthen-radius-perl

apt-mark hold freeradius*

cpanm -n Authen::Radius
```

## Конфігурація

Видалимо зайве, попередньо зробивши бекап :-D
```bash
cp -r /etc/freeradius/ /etc/freeradius.orig/
rm /etc/freeradius/sites-enabled/*
rm /etc/freeradius/mods-enabled/eap
rm /etc/freeradius/mods-enabled/ntlm_auth
rm /etc/freeradius/mods-enabled/mschap
```

```bash
nano /etc/freeradius/mods-config/attr_filter/access_reject
```
поправимо тут
```bash
DEFAULT
# EAP-Message = * ANY,
State =* ANY,
Message-Authenticator =* ANY,
Error-Cause =* ANY,
Reply-Message =* ANY,
MS-CHAP-Error = * ANY,
Proxy-State =* ANY
```

Створимо основний конфіг `/etc/freeradius/sites-enabled/nodeny` з таким вмістом:
```bash
cat <<EOT >> /etc/freeradius/sites-enabled/nodeny
server nodeny {
    listen {
        type = auth
        ipaddr = *
        port = 1812
    }
    listen {
        type = acct
        ipaddr = *
        port = 1813
    }
    authorize {
        detail
        # preprocess
        files
        perl
    }

    authenticate {
        Auth-Type PAP {
            pap
        }
        # Auth-Type CHAP {
            # chap
        # }
        # Auth-Type MSCHAP {
            # mschap
        # }
        Auth-Type Perl {
            perl
        }
    }

    preacct {
        acct_unique
        preprocess
    }

    accounting {
        attr_filter.accounting_response
        perl
    }

    session {
        radutmp
    }

    post-auth {
        perl
    }
}
EOT
```

Також, за бажанням, можна завантажити конфіг сервера статистики
```bash
ln -s /etc/freeradius/sites-available/status /etc/freeradius/sites-enabled/status
```

SNMP: [freeradius_snmp](freeradius_snmp.md) — `control-socket` + `snmpd extend`.

Опишемо локальний сервер доступу для тестів, сюди ж вписуємо всі свої БРАСи за аналогією
```bash
cat <<EOT > /etc/freeradius/clients.conf
client 127.0.0.1 {
    ipaddr = 127.0.0.1
    secret = hardpass5
    shortname=NoDenyDB
    nastype = cisco
}
EOT
```

```bash
cat <<EOT > /etc/freeradius/mods-config/files/authorize
DEFAULT Auth-Type = Perl
    Fall-Through = yes
EOT
```

```bash
cat <<EOT > /etc/freeradius/mods-enabled/perl
perl {
        filename = /usr/local/nodeny/nod/_radius.pl
}
EOT
```

## Permission denied

Оскільки freeradius використовує модулі з директорії білінгу, при запуску можемо отримувати помилку, схожу на наступну
```bash
'Can`t open perl script "/usr/local/nodeny/nod/_radius.pl": Permission denied'
'rlm_perl: perl_parse failed: /usr/local/nodeny/nod/_radius.pl not found or has syntax errors'
'/etc/freeradius/mods-enabled/perl[1]: Instantiation failed for module "perl"'
```

`freeradius` лишається `freerad`: `user`/`group` у `radiusd.conf` і `User=`/`Group=` у юніті не чіпаємо. Файли в `/usr/local/nodeny` належать веб-користувачу (`www-data`, так ставить `install.pl -w=www-data`). Йому віддаємо читання і виконання через ACL, без групи `www-data` — у групи на цьому дереві є запис.

```bash
apt-get install acl

find /usr/local/nodeny -type d -exec setfacl -m u:freerad:rx,d:u:freerad:rx {} +
find /usr/local/nodeny -type f -exec setfacl -m u:freerad:rx {} +
```

`d:u:freerad:rx` стоїть на каталогах і переходить на файли, які `www-data` створить пізніше. `install.pl -w=www-data` права переписує — після нього ці дві команди треба прогнати знову.

```bash
sudo -u freerad test -r /usr/local/nodeny/nod/_radius.pl \
    -a -x /usr/local/nodeny/nod/_radius.pl && echo ok
getfacl /usr/local/nodeny/nod/_radius.pl
```

На каталогах `x` обов'язковий, інакше до файлу не дійти. `rlm_perl` сам скрипт лише читає. Біт `x` на `_radius.pl` потрібен, коли його ще запускають окремим процесом.

```bash
systemctl restart freeradius
```

Запасний варіант, якщо ACL не підходить. Щоб це виправити, необхідно змінити користувача запуску `freeradius`, щоб він міг використовувати файли за межами каталогу своїх конфігурацій

```bash
nano /etc/freeradius/radiusd.conf
```

У секції `security` коментуємо користувача та групу
```bash
#user = freerad
#group = freerad
```

Юніт пакета не копіюй у `/etc/systemd/system/freeradius.service`: цей файл повністю підміняє vendor unit, і якщо в ньому немає `ExecStart=`, сервіс не стартує. Drop-in:

```bash
install -d /etc/systemd/system/freeradius.service.d
cat <<'EOF' > /etc/systemd/system/freeradius.service.d/root.conf
[Service]
User=root
Group=root
EOF
```

```bash
systemctl daemon-reload
systemctl restart freeradius
```

Перевіряємо
```bash
journalctl -xeu freeradius.service
```

Маємо побачити щось схоже на наступне
```bash
freeradius[240578]: Copyright (C) 1999-2026 The FreeRADIUS server project and contributors
freeradius[240578]: There is NO warranty; not even for MERCHANTABILITY or FITNESS FOR A
freeradius[240578]: PARTICULAR PURPOSE
freeradius[240578]: You may redistribute copies of FreeRADIUS under the terms of the
freeradius[240578]: GNU General Public License
freeradius[240578]: For more information about these matters, see the file named COPYRIGHT
freeradius[240578]: Starting - reading configuration files ...
freeradius[240578]: Debugger not attached
freeradius[240578]: Perl version: 5.40.0
freeradius[240578]: Creating attribute Unix-Group
freeradius[240578]: rlm_detail (auth_log): 'User-Password' suppressed, will not appear in detail output
freeradius[240578]: Compiling Autz-Type Status-Server for attr Autz-Type
freeradius[240578]: Compiling Auth-Type PAP for attr Auth-Type
freeradius[240578]: Compiling Auth-Type Perl for attr Auth-Type
freeradius[240578]: radiusd: #### Skipping IP addresses and Ports ####
freeradius[240578]: Configuration appears to be OK
```

## Завершення встановлення

```bash
systemctl enable freeradius
systemctl restart freeradius
systemctl status freeradius
```

Не забуваємо налаштувати файрвол

Перевіряємо використання портів

```
ss -alun4 | grep -E '1812|1813'
```

Бачимо
```bash
UNCONN 0      0          127.0.0.1:18121      0.0.0.0:*
UNCONN 0      0            0.0.0.0:1812       0.0.0.0:*
UNCONN 0      0            0.0.0.0:1813       0.0.0.0:*
```
