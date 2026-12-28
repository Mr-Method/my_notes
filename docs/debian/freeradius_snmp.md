---
title: "FreeRADIUS SNMP"
---

# FreeRADIUS SNMP

!!! danger "Увага!"

    Пакети Debian **3.2.7** і InkBridge **3.2.11** SNMP не вміють. У бінарнику `freeradius` немає `rlm_snmp`, `mods-available/snmp` немає, `scripts/snmp-proxy` у `.deb` не кладуть. Файл `/usr/share/doc/freeradius/configuration/snmp` — інструкція до патча 2.1.11.

Робочий шлях: `control-socket` → `radmin` → скрипт → `snmpd extend`. OID — `NET-SNMP-EXTEND-MIB`, дерево `.1.3.6.1.4.1.8072.1.3.2`. Модуля `sql` у цій збірці немає, пул SQL не знімай.

Сокет в обох пакетах `/var/run/freeradius/freeradius.sock`. Конфіг: Debian **3.2.7** — `/etc/freeradius/3.0`, InkBridge **3.2.11** — `/etc/freeradius`. Нижче команди для InkBridge; для Debian допиши `/3.0`.

Встановлення: [freeradius](freeradius.md), [freeradius_last](freeradius_last.md). Status-Server лишається для `radclient` і NAS-пінгів, SNMP його не питає.

## control-socket

`sites-enabled` після пакета містить лише `default` і `inner-tunnel`. Сокет треба увімкнути самому.

InkBridge:

```bash
ln -sfn ../sites-available/control-socket /etc/freeradius/sites-enabled/control-socket
nano /etc/freeradius/sites-available/control-socket
```

Debian:

```bash
ln -sfn ../sites-available/control-socket /etc/freeradius/3.0/sites-enabled/control-socket
nano /etc/freeradius/3.0/sites-available/control-socket
```

Лиши дефолт: `peercred = yes`, `uid`/`gid` закоментовані, `mode` закоментований (= `ro`). `mode` тут — ACL команд `radmin`, не права файлу. Для статистики вистачає `ro`: `stats`, `show version`, `show uptime` мають прапорець `FR_READ`.

!!! danger "Увага!"

    `mode = rw` відкриває `terminate` і зміну конфігу.

    `uid` і `gid` лишай закоментованими. При увімкненому `peercred` сервер звіряє UID і **основний** GID процесу. У `Debian-snmp` основна група `Debian-snmp`; додаткова `freerad` цю перевірку не проходить. `root` проходить завжди, тому скрипт від root бачить цифри, а `snmpd` отримує відмову.

    Сокет створюється з правами `0660`, власник `freerad:freerad`. Каталог `/var/run/freeradius` дає systemd: `RuntimeDirectoryMode=0775`. `freeradius -XC` лише перевіряє конфіг. Якщо каталог `root:root`, bind падає з `Permission denied`.

```bash
freeradius -XC
ls -ld /var/run/freeradius
systemctl restart freeradius
ls -l /var/run/freeradius/freeradius.sock
radmin -f /var/run/freeradius/freeradius.sock -e "show version"
radmin -f /var/run/freeradius/freeradius.sock -e "show uptime"
radmin -f /var/run/freeradius/freeradius.sock -e "stats queue"
radmin -f /var/run/freeradius/freeradius.sock -e "stats client auth"
radmin -f /var/run/freeradius/freeradius.sock -e "stats client acct"
```

`show version` друкує один рядок, на 3.2.11 це `3.2.11 (git #…), for host …`. `show uptime` друкує `Up since …`, ключа `uptime` там немає.

`radmin` лежить у `/usr/sbin/radmin`, пакет `freeradius-utils`.

## snmpd

Користувача `Debian-snmp` створює пакет `snmpd`. Поки пакета немає, `su Debian-snmp` і `setfacl -m u:Debian-snmp` не працюють.

```bash
apt-get install -y snmp snmpd acl
getent passwd Debian-snmp
```

Дефолтний `/etc/snmp/snmpd.conf` на trixie:

```
agentaddress  127.0.0.1,[::1]
view   systemonly  included   .1.3.6.1.2.1.1
view   systemonly  included   .1.3.6.1.2.1.25.1
rocommunity  public default -V systemonly
rocommunity6 public default -V systemonly
includeDir /etc/snmp/snmpd.conf.d
```

`public` з `-V systemonly` ріже все, крім `system`. Walk по extend тоді відповідає `No more variables left in this MIB View`. Те саме буде, якщо в drop-in написати `allview included .1` без слова `view`: view не існує, snmpd закриває все дерево, включно з `.1`.

!!! danger "Увага!"

    `agentaddress` у drop-in дописується до рядка в головному файлі, а не замінює його. Два активні рядки = bind `127.0.0.1:161` і потім `0.0.0.0:161` → `Error opening specified endpoint "udp:161"`, сервіс не стартує. Зайвий `[::1]` при вимкненому IPv6 теж валить старт.

```bash
sed -i.bak -E 's/^[[:space:]]*(agentaddress|rocommunity|rocommunity6|view)[[:space:]]/#\1 /' /etc/snmp/snmpd.conf
grep -nE '^[[:space:]]*agentaddress' /etc/snmp/snmpd.conf /etc/snmp/snmpd.conf.d/*
```

Після `sed` незакоментованого `agentaddress` у головному файлі бути не має. Після drop-in активним лишається лише `99_bind_address.conf`.

`udp:161` слухає всі IPv4-адреси хоста, включно з `127.0.0.1`. Обмеження хто може питати — `WHITE_LIST` на UDP/161.

```bash
cat <<'EOF' > /etc/snmp/snmpd.conf.d/10_community.conf
view allview included .1
rocommunity public default -V allview
rocommunity public localhost -V allview
rocommunity public 127.0.0.1 -V allview
EOF

cat <<'EOF' > /etc/snmp/snmpd.conf.d/99_bind_address.conf
agentaddress udp:161
EOF

cat <<'EOF' > /etc/snmp/snmpd.conf.d/99_extends.conf
extend freeradius /usr/local/bin/freeradius-snmp.sh
EOF

chmod 644 /etc/snmp/snmpd.conf.d/*.conf
grep -nE '^[[:space:]]*agentaddress' /etc/snmp/snmpd.conf /etc/snmp/snmpd.conf.d/*
```

!!! danger "Увага!"

    `public` з view на все дерево лишається лише разом із правилом `ip saddr @WHITE_LIST ct state new udp dport 161`. Zabbix — `172.16.0.21`. У `WHITE_LIST` на rad ще стоїть `172.16.32.0/24`, тож SNMP з цієї мережі теж проходить на будь-який локальний IP хоста. Сторінка [nftables](nftables.md) цього правила не містить — дивись живий `nft list ruleset`.

```bash
systemctl enable --now snmpd
systemctl restart snmpd
ss -ulnp | grep ':161'
```

`ss` має показати `0.0.0.0:161`.

## Права Debian-snmp

`snmpd` ганяє `extend` від `Debian-snmp`. Сокет `0660` цьому користувачу закритий.

Група `freerad` читає `clients.conf` і решту конфігу з секретами. Для моніторингу вужче ACL на каталог і сокет. Сокет пересоздається при старті `freeradius`, тому ACL вішається і на старт radius, і на старт `snmpd`. Обидва хуки йдуть від root: `+`. У `freeradius` ще `-`, щоб збій ACL не валив radius. Немає сокета — скрипт виходить з `0`: `snmpd` стартує і без radius. Коли radius підніметься, `ExecStartPost` знову поставить ACL.

```bash
cat <<'EOF' > /usr/local/sbin/freeradius-sock-acl.sh
#!/bin/sh
sock=/var/run/freeradius/freeradius.sock
getent passwd Debian-snmp >/dev/null || exit 1
if [ ! -S "$sock" ] && systemctl is-active --quiet freeradius.service; then
    i=0
    while [ ! -S "$sock" ] && [ "$i" -lt 50 ]; do
        i=$((i + 1))
        sleep 0.1
    done
fi
[ -S "$sock" ] || exit 0
[ -d /var/run/freeradius ] && setfacl -m u:Debian-snmp:rx /var/run/freeradius
setfacl -m u:Debian-snmp:rw "$sock"
EOF
chmod 755 /usr/local/sbin/freeradius-sock-acl.sh

install -d /etc/systemd/system/freeradius.service.d
cat <<'EOF' > /etc/systemd/system/freeradius.service.d/snmp-acl.conf
[Service]
ExecStartPost=-+/usr/local/sbin/freeradius-sock-acl.sh
EOF

install -d /etc/systemd/system/snmpd.service.d
cat <<'EOF' > /etc/systemd/system/snmpd.service.d/freeradius-acl.conf
[Unit]
After=freeradius.service

[Service]
ExecStartPre=+/usr/local/sbin/freeradius-sock-acl.sh
EOF

systemctl daemon-reload
systemctl restart freeradius
systemctl restart snmpd
getfacl /var/run/freeradius/freeradius.sock
runuser -u Debian-snmp -- radmin -f /var/run/freeradius/freeradius.sock -e "stats client auth"
```

!!! danger "Увага!"

    Швидкий варіант, якщо ACL не хочеться: `usermod -aG freerad Debian-snmp` і `systemctl restart snmpd`. Після цього `Debian-snmp` читає секрети radius.

    Права `0666` на сокет відкривають `radmin` будь-якому локальному процесу. Навіть `mode = ro` віддає список клієнтів і статистику. `radmin` пише в сокет, тому потрібні саме `rw`.

## Скрипт

Один рядок скрипта = один OID. Порядок фіксований, 42 рядки. Лічильники віддавай накопичувальні: швидкість рахують Zabbix і PRTG, і вони не заважають одне одному.

`radmin` викликається 5 разів, по одному на команду. Розбір по ключу: порядок рядків у `stats client auth` інший, ніж порядок OID.

```bash
cat <<'EOF' > /usr/local/bin/freeradius-snmp.sh
#!/bin/bash
SOCKET=/var/run/freeradius/freeradius.sock
RADMIN=/usr/sbin/radmin

rad() {
    "$RADMIN" -f "$SOCKET" -e "$1" 2>/dev/null
}

OUT_VER=$(rad "show version") || exit 1
OUT_UP=$(rad "show uptime") || exit 1
OUT_Q=$(rad "stats queue") || exit 1
OUT_AUTH=$(rad "stats client auth") || exit 1
OUT_ACCT=$(rad "stats client acct") || exit 1

[ -n "$OUT_VER" ] && [ -n "$OUT_UP" ] && [ -n "$OUT_AUTH" ] || exit 1

val() {
    awk -v k="$2" '
        {
            sub(/^[ \t]+/, "")
            if ($1 == k) {
                sub(/^[^ \t]+[ \t]+/, "")
                print
                exit
            }
        }
    ' <<< "$1"
}

echo "$OUT_VER" | head -n1
echo "$OUT_UP" | head -n1

for k in queue_len_internal queue_len_proxy queue_len_auth queue_len_acct queue_len_detail queue_pps_in queue_pps_out; do
    v=$(val "$OUT_Q" "$k")
    echo "${v:-0}"
done

for k in requests responses accepts rejects challenges malformed bad_authenticator dropped invalid dup; do
    v=$(val "$OUT_AUTH" "$k")
    echo "${v:-0}"
done

for k in requests responses malformed bad_authenticator dropped invalid dup; do
    v=$(val "$OUT_ACCT" "$k")
    echo "${v:-0}"
done

for k in elapsed.1us elapsed.10us elapsed.100us elapsed.1ms elapsed.10ms elapsed.100ms elapsed.1s elapsed.10s; do
    v=$(val "$OUT_AUTH" "$k")
    echo "${v:-0}"
done

for k in elapsed.1us elapsed.10us elapsed.100us elapsed.1ms elapsed.10ms elapsed.100ms elapsed.1s elapsed.10s; do
    v=$(val "$OUT_ACCT" "$k")
    echo "${v:-0}"
done
EOF

chown root:root /usr/local/bin/freeradius-snmp.sh
chmod 755 /usr/local/bin/freeradius-snmp.sh
systemctl restart snmpd
```

Секрета в скрипті немає, `0755` достатньо. `Debian-snmp` має вміти його виконати і достукатися до сокета.

```bash
/usr/local/bin/freeradius-snmp.sh | nl -ba
runuser -u Debian-snmp -- /usr/local/bin/freeradius-snmp.sh | head
```

Від root і від `Debian-snmp` мають зійтися рядки 10–12. Порожній вивід і код 1 — `radmin` не відкрив сокет, або в `control-socket` виставлені `uid`/`gid`. Тоді `snmpwalk` покаже порожні `STRING`, не нулі.

## OID

Префікс: `.1.3.6.1.4.1.8072.1.3.2.4.1.2.10.102.114.101.101.114.97.100.105.117.115`

`10` — довжина імені `freeradius`, далі ASCII `f r e e r a d i u s`. Останній компонент — номер рядка скрипта.

```bash
snmpwalk -On -v2c -c public 127.0.0.1 'NET-SNMP-EXTEND-MIB::nsExtendOutLine."freeradius"'
```

`extend` завжди віддає `STRING`, навіть для чисел. Zabbix і PRTG самі приводять рядок до числа.

Ім’я `elapsed.*` — нижня межа кошика. Код 3.2.11 кладе відповідь так:

| Ключ | Затримка |
|---|---|
| `elapsed.1us` | `< 10 µs` |
| `elapsed.10us` | `10 µs … < 100 µs` |
| `elapsed.100us` | `100 µs … < 1 ms` |
| `elapsed.1ms` | `1 ms … < 10 ms` |
| `elapsed.10ms` | `10 ms … < 100 ms` |
| `elapsed.100ms` | `100 ms … < 1 s` |
| `elapsed.1s` | `1 s … < 10 s` |
| `elapsed.10s` | `≥ 10 s` |

Пакети без відповіді в гістограму не потрапляють. Сума `elapsed.*` дорівнює `responses`.

| Рядок | OID | Метрика | Тип |
|---|---|---|---|
| 1 | `….1` | `show version` | рядок |
| 2 | `….2` | `Up since …` | рядок |
| 3 | `….3` | `queue_len_internal` | gauge |
| 4 | `….4` | `queue_len_proxy` | gauge |
| 5 | `….5` | `queue_len_auth` | gauge |
| 6 | `….6` | `queue_len_acct` | gauge |
| 7 | `….7` | `queue_len_detail` | gauge |
| 8 | `….8` | `queue_pps_in` | gauge |
| 9 | `….9` | `queue_pps_out` | gauge |
| 10 | `….10` | auth `requests` | counter |
| 11 | `….11` | auth `responses` | counter |
| 12 | `….12` | auth `accepts` | counter |
| 13 | `….13` | auth `rejects` | counter |
| 14 | `….14` | auth `challenges` | counter |
| 15 | `….15` | auth `malformed` | counter |
| 16 | `….16` | auth `bad_authenticator` | counter |
| 17 | `….17` | auth `dropped` | counter |
| 18 | `….18` | auth `invalid` | counter |
| 19 | `….19` | auth `dup` | counter |
| 20 | `….20` | acct `requests` | counter |
| 21 | `….21` | acct `responses` | counter |
| 22 | `….22` | acct `malformed` | counter |
| 23 | `….23` | acct `bad_authenticator` | counter |
| 24 | `….24` | acct `dropped` | counter |
| 25 | `….25` | acct `invalid` | counter |
| 26 | `….26` | acct `dup` | counter |
| 27–34 | `….27` … `….34` | auth `elapsed.1us` … `elapsed.10s` | counter |
| 35–42 | `….35` … `….42` | acct `elapsed.1us` … `elapsed.10s` | counter |

`invalid` — пакет з IP, якого немає в `clients.conf`. `bad_authenticator` — не той secret або зіпсований `Message-Authenticator`. `dropped` — черга, таймаут, відмова модуля. `dup` — NAS повторив запит, бо не дочекався відповіді.

Повний OID рядка 10:

```
.1.3.6.1.4.1.8072.1.3.2.4.1.2.10.102.114.101.101.114.97.100.105.117.115.10
```

З Zabbix ходи на IP хоста, community `public`. `snmpd` слухає `0.0.0.0:161`.

## Zabbix

На хості radius, інтерфейс SNMP.

- Рядки 1–2: Type of information `Character` / `Text`.
- Рядки 3–9: `Numeric (unsigned)`, без preprocessing.
- Рядки 10–42: `Numeric (float)`, preprocessing `Change per second`.

Шаблон вішай на всі rad-хости. OID від імені `freeradius` не залежить від IP.

Якщо на хості вже стоїть [zabbix-agent](zabbix_agent.md), можна без SNMP:

```bash
usermod -aG freerad zabbix
cat <<'EOF' > /etc/zabbix/zabbix_agentd.d/freeradius.conf
UserParameter=freeradius.auth,/usr/sbin/radmin -f /var/run/freeradius/freeradius.sock -e "stats client auth"
UserParameter=freeradius.acct,/usr/sbin/radmin -f /var/run/freeradius/freeradius.sock -e "stats client acct"
UserParameter=freeradius.queue,/usr/sbin/radmin -f /var/run/freeradius/freeradius.sock -e "stats queue"
EOF
systemctl restart zabbix-agent
```

Користувачу `zabbix` теж потрібен доступ до сокета: ACL `u:zabbix:rx` на каталог і `u:zabbix:rw` на сокет, або група `freerad`. Агент віддає сирий текст `radmin`, ключі розбирай dependent item / preprocessing.

## PRTG

Сенсор `SNMP Custom` на кожен числовий OID. `SNMP Custom Advanced` тримає до 10 каналів, на 42 метрики треба кілька сенсорів.

- Рядки 1–2: `SNMP Custom String`.
- Рядки 3–9: Value Type `Absolute`.
- Рядки 10–42: Value Type `Delta (counter)`.

Community і порт ті самі, що для walk.

## Діагностика

Walk порожній, скрипт від root друкує цифри:

```bash
grep -vE '^\s*(#|$)' /etc/snmp/snmpd.conf /etc/snmp/snmpd.conf.d/*
snmpwalk -On -v2c -c public 127.0.0.1 .1
runuser -u Debian-snmp -- /usr/local/bin/freeradius-snmp.sh
ls -ld /var/run/freeradius
journalctl -u snmpd -u freeradius -n 50 --no-pager
```

| Симптом | Причина |
|---|---|
| `No more variables left in this MIB View` навіть на `.1` | лишився `rocommunity public … -V systemonly`, або рядок `allview included .1` без `view` |
| `snmpwalk` порожні `STRING` або всі нулі, root бачить лічильники | `Debian-snmp` не відкриває сокет, або в `control-socket` стоять `uid`/`gid`. Старий скрипт підставляв `0`, цей виходить з кодом 1 |
| рядок 2 = `0`, решта жива | скрипт шукає ключ `uptime`; `show uptime` друкує `Up since …` |
| рядок 1 порожній `STRING:` | `radmin` не відповів, `show version` не дійшов |
| `snmpd` не стартує, journal `Error opening specified endpoint "udp:161"` | у `snmpd.conf` лишився `agentaddress 127.0.0.1,[::1]`, drop-in дописав `udp:161` |
| `snmpd` не стартує, journal `Error opening specified endpoint "[::1]"` | у списку `agentaddress` лишився `[::1]` при вимкненому IPv6 |
| `snmpd` active, extend порожній, `freeradius` inactive | сокета немає, ACL ще не ставився. `systemctl start freeradius` — `ExecStartPost` повісить ACL |
| `extend` не виконується | скрипт не `+x`, або шлях не `/usr/local/bin/freeradius-snmp.sh` |
| `Failed binding to .../freeradius.sock: Permission denied` | `/var/run/freeradius` не `freerad:freerad` або немає `w` у власника. Після зупинки сервісу каталог інколи лишається `root:root` |
| `Service has no ExecStart=` і `Assignment outside of section` у `/etc/systemd/system/freeradius.service` | цей файл повністю підміняє юніт пакета. Drop-in має лежати лише в `freeradius.service.d/`. Битий файл прибери: `mv /etc/systemd/system/freeradius.service /root/freeradius.service.bad` |
| `su: user Debian-snmp does not exist` | пакет `snmpd` ще не ставили |

## Trap-и

Polling це не замінює. `trigger.conf` кличе `/usr/bin/snmptrap` на start/stop і HUP.

InkBridge:

```bash
apt-get install -y snmp
sed -i 's/^#\$INCLUDE trigger.conf/$INCLUDE trigger.conf/' /etc/freeradius/radiusd.conf
nano /etc/freeradius/trigger.conf
freeradius -XC
systemctl restart freeradius
```

Debian: ті самі файли в `/etc/freeradius/3.0/`.

У `trigger.conf` заміни `community` і `agent` на приймач. Без `FREERADIUS-NOTIFICATION-MIB` `snmptrap` пакет не збере. Вмикай лише якщо trap-и хтось слухає.
