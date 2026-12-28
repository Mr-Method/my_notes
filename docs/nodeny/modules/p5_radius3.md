---
title: "p5-radius3"
tags: [nodeny, modules, p5-radius3]
description: "p5-radius3"
last_modified_at: 2026-12-28
weight: -10
---

# p5-radius3

### Встановлення FreeRadius v3

Даний варіант встановлення не з офіційної документації і розроблений для нашої мережі, але може бути портований і в інші мережі!
Він не має MySQL модуля, але є потужний модуль PERL, який дозволяє робити запити до бази набагато зручніше в плані маніпуляцій.
На офіційному сайті FreeRadius сказано, що rlm_perl продуктивніше rlm_sql.
Використання цього варіанта ви робите на свій страх і ризик :).

Пакет Debian 13: FreeRADIUS **3.2.7**. Конфіг — `/etc/freeradius/3.0/`. Бінарник — `/usr/sbin/freeradius`, юніт — `freeradius.service`, процес — `freerad`.

Спрощений варіант: [freeradius](../../debian/freeradius.md). InkBridge **3.2.11**: [freeradius_last](../../debian/freeradius_last.md). SNMP: [freeradius_snmp](../../debian/freeradius_snmp.md).

Спочатку має стояти білінг і `_radius.pl`: [nodeny](../../debian/nodeny.md).

### Встановлення пакетів

```bash
apt-get install freeradius freeradius-utils libauthen-radius-perl acl
```

`Digest::MD5` уже в пакеті `perl`. `rlm_perl.so` лежить у самому `freeradius`. Модуль `perl` після пакета вимкнений: postinst лінкує `default` і `inner-tunnel`, плюс набір `mods-enabled` без `perl`.

`freeradius-config.postinst` створює ці лінки лише на першій установці. Upgrade їх не повертає, тож `pkg lock` з FreeBSD тут зайвий. `apt-mark hold freeradius` ще й ріже security (`3.2.7+dfsg-1+deb13u3`).

Після пакета сервіс уже слухає 1812/1813 зі стоковим `default`. Поки не викинеш `sites-enabled/default` і `inner-tunnel`, свій `nodeny` на ті самі порти не сяде.

### Налаштування FreeRadius v3

Резервна копія оригінальних конфігів

```bash
cp -a /etc/freeradius/3.0/ /etc/freeradius/3.0.orig/
```

Видалимо зайве

```bash
rm -rf /etc/freeradius/3.0/sites-enabled/*
rm /etc/freeradius/3.0/mods-enabled/eap
```

Створимо основний конфіг

```bash
nano /etc/freeradius/3.0/sites-enabled/nodeny
```

з таким вмістом:
```text
server nodeny {
    listen {
        type = auth
        ipaddr = *
        port = 1812
        limit {
            max_connections = 64
            lifetime = 0
            idle_timeout = 30
        }
    }
    listen {
        type = acct
        ipaddr = *
        port = 1813
    }

#  Authorization.
    authorize {
        #detail
        preprocess
        pap
        chap
        files
        perl
#        if((User-Name =~ /^.*%{Calling-Station-ID}.*$/i)){
#            update control {
#                &Auth-Type = 'Perl'
#            }
#        }
        if (ok || updated) {
            update control {
                Auth-Type := Perl
            }
        }

    }

#  Authentication.
    authenticate {
        Auth-Type Perl {
            perl
        }
        Auth-Type PAP {
            pap
        }
        Auth-Type CHAP {
            chap
        }
    }

#  Pre-accounting.  Decide which accounting type to use.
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

# Post-Authentication
    post-auth {
        Post-Auth-Type REJECT {
            attr_filter.access_reject # pppoe
            perl #ipoe
        }
        perl
    }
}
```

також можна увімкнути сервер статусу командою:
```bash
ln -s ../sites-available/status /etc/freeradius/3.0/sites-enabled/status
```

```bash
echo '' > /etc/freeradius/3.0/clients.conf
nano /etc/freeradius/3.0/clients.conf
```

```text
client 127.0.0.1 {
    ipaddr    = 127.0.0.1
    secret    = hardpass5
    shortname = localhost
    nastype   = other
}
```

Стоковий `clients.conf` має `secret = testing123`. Сюди ж вписуємо всі свої БРАСи.

!!! danger "Увага!"

    У дефолтному `mods-available/perl` стоїть `perl_flags = "-T"`. `_radius.pl` під taint не живе. Лінк на стоковий файл + зміна лише `filename` валить instantiate. Пиши свій файл у `mods-enabled`.

```bash
cat <<'EOF' > /etc/freeradius/3.0/mods-enabled/perl
perl {
	filename = /usr/local/nodeny/nod/_radius.pl
}
EOF
```

Перевірити відповідність
```bash
nano /etc/freeradius/3.0/mods-config/attr_filter/access_reject
```

```text
DEFAULT
    EAP-Message =* ANY,
    State =* ANY,
    Message-Authenticator =* ANY,
    Error-Cause =* ANY,
    Reply-Message =* ANY,
    MS-CHAP-Error = * ANY,
    Proxy-State =* ANY
```

```bash
nano /etc/freeradius/3.0/mods-config/files/authorize
```

```text
DEFAULT Auth-Type = Perl
        Fall-Through = yes
```

Файли, які створив root, віддай `freerad`. Юніт має `ReadOnlyDirectories=/etc/freeradius/`, демон конфіг лише читає.

```bash
chown freerad:freerad \
    /etc/freeradius/3.0/sites-enabled/nodeny \
    /etc/freeradius/3.0/clients.conf \
    /etc/freeradius/3.0/mods-enabled/perl \
    /etc/freeradius/3.0/mods-config/files/authorize \
    /etc/freeradius/3.0/mods-config/attr_filter/access_reject
chmod 640 \
    /etc/freeradius/3.0/sites-enabled/nodeny \
    /etc/freeradius/3.0/clients.conf \
    /etc/freeradius/3.0/mods-enabled/perl \
    /etc/freeradius/3.0/mods-config/files/authorize \
    /etc/freeradius/3.0/mods-config/attr_filter/access_reject
```

### Permission denied

Оскільки freeradius використовує модулі з директорії білінгу, при запуску можемо отримувати помилку, схожу на наступну
```bash
'Can`t open perl script "/usr/local/nodeny/nod/_radius.pl": Permission denied'
'rlm_perl: perl_parse failed: /usr/local/nodeny/nod/_radius.pl not found or has syntax errors'
'/etc/freeradius/3.0/mods-enabled/perl[1]: Instantiation failed for module "perl"'
```

`freeradius` лишається `freerad`: `user`/`group` у `radiusd.conf` і `User=`/`Group=` у юніті не чіпаємо. Файли в `/usr/local/nodeny` належать веб-користувачу (`www-data`, так ставить `install.pl -w=www-data`). Йому віддаємо читання і виконання через ACL, без групи `www-data` — у групи на цьому дереві є запис.

```bash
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

Запасний варіант, якщо ACL не підходить. Щоб це виправити, необхідно змінити користувача запуску `freeradius`, щоб він міг використовувати файли за межами каталогу своїх конфігурацій
```bash
nano /etc/freeradius/3.0/radiusd.conf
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
```

### Завершення встановлення

```bash
freeradius -XC
systemctl enable freeradius
systemctl restart freeradius
systemctl status freeradius
journalctl -xeu freeradius.service
```

`freeradius -XC` має закінчитись `Configuration appears to be OK`. У journal шукай `Perl version: 5.40` і `Auth-Type Perl`.

Не забуваємо налаштувати файрвол: UDP/1812 і UDP/1813 з БРАСів. [nftables](../../debian/nftables.md)

Перевіряємо використання портів

```bash
ss -alun4 | grep -E '1812|1813'
```

Бачимо
```bash
UNCONN 0      0            0.0.0.0:1812       0.0.0.0:*
UNCONN 0      0            0.0.0.0:1813       0.0.0.0:*
```

Якщо вмикав `status`, ще буде `127.0.0.1:18121`.

Дебаг: `systemctl stop freeradius`, потім `freeradius -X`.

## test

```bash
radtest [-t chap] login password 127.0.0.1 0 hardpass5
```

OR

```text
NAS-IP-Address = 127.0.0.1
User-Name = IPOE_VLAN|afaf.afaf.afaf|3410
User-Password = 6894244B56EB
NAS-Port = 0
Calling-Station-Id = SSID
NAS-Port-Id = jun:3410
```

```bash
cat rad.test | radclient -x 127.0.0.1 auth hardpass5
```

### radperf debian

Залежності вже стоять разом із `freeradius`: `libfreeradius3`, `freeradius-common`, `freeradius-config`. Пакет той самий `radperf_2.0.1_amd64.deb`.

```bash
wget https://networkradius.com/assets/packages/radperf/radperf_2.0.1_amd64.deb
dpkg -i radperf_2.0.1_amd64.deb
```

#### Prepeare file

Blank lines in the input separate individual packets. e.g.
```text
User-Name = "test"
User-Password = "123"

User-Name = "test1"
User-Password = "0007"

User-Name = "test2"
User-Password = "011998"
```

testing

```bash
radperf -s -f ../users.txt -p 800 -a pap 10.3.1.1 auth radiussomething
```

where users.csv file contains 10000 user names with password, I get this output:
```bash
Total succeeded        :  3811
     Total failed      :  6189
     Total no reply    :  0
     Total time (s)    :  10.588
     Packets/s         :  944
     Response times:
< 10 usec  : 0
< 100 usec : 0
< msec     : 0
< 10 msec  : 1
< 0.1s     : 3758
< s        : 5897
< 10s      : 344
< 100s     : 0
```

# ADDS

[https://docs.librenms.org/Extensions/Applications/#freeradius](https://docs.librenms.org/Extensions/Applications/#freeradius)
