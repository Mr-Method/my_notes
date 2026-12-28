---
title: "Fail2Ban"
tags: [debian, configure, install, fail2ban]
description: "Fail2Ban"
last_modified_at: 2026-12-23
weight: -8
---

# Fail2Ban

Встановимо fail2ban

```
apt install fail2ban -y
```

Збережемо оригінальні налашування (на всякий випадок)

```
cp -a /etc/fail2ban/ /etc/fail2ban.orig/
```

Додамо виправлення до '/etc/fail2ban/jail.local' для роботи з nftables

```bash
cat <<EOF > /etc/fail2ban/jail.local
[DEFAULT]
# Destination email for action that send you an email
destemail = admin@example.com

# Sender email. Warning: not all actions take this into account. Make sure to test if you rely on this
sender    = fail2ban@example.com

# Specify chain where jumps would need to be added in ban-actions expecting parameter chain
chain     = input

# configure nftables
banaction = nftables-multiport
banaction_allports = nftables-allports

# Default action. Will block user and send you an email with whois content and log lines.
## action    = %(action_mwl)s
action    = %(action_)s
EOF
```

## Білий список

`ignoreip` у секції `[DEFAULT]` не дає забанити ці адреси в жодному блокувальнику, включно з `recidive`. Значення замінює список із `jail.conf`, а не дописується до нього. Прибрати `127.0.0.1/8` і `::1` означає, що fail2ban зможе забанити і localhost.

Окремий файл, щоб не переписувати `jail.local`:

```bash
cat <<EOF > /etc/fail2ban/jail.d/whitelist.local
[DEFAULT]
# localhost з jail.conf обов'язково лишаємо: ignoreip не доповнює дефолт, а замінює його
ignoreip = 127.0.0.1/8 ::1 172.16.0.0/16
EOF
fail2ban-client reload
```

Сюди ж дописуй офісні мережі, IP моніторингу і свої адреси. CIDR працює. DNS-ім'я резолвиться один раз на старті jail, не на кожен пакет.

Перевірка, коли вже увімкнений jail `sshd`:

```
fail2ban-client get sshd ignoreip
```

Одна адреса до перезапуску, без запису у файл. Після `restart` її не буде, якщо рядок у `whitelist.local` не доданий:

```
fail2ban-client set sshd addignoreip 172.16.0.21
```

Додамо виправлення до /etc/fail2ban/fail2ban.local

```bash
cat <<EOF > /etc/fail2ban/fail2ban.local
[Definition]
allowipv6 = auto
#allowipv6 = yes
EOF
```

```
systemctl enable fail2ban
fail2ban-client reload
fail2ban-client status
```

Створюємо каталог для конфігурації fail2ban для файрвола

```
mkdir -p /etc/nftables/
```

```bash
cat <<EOF > /etc/nftables/fail2ban.conf
#!/usr/sbin/nft -f

# Use inet: fail2ban з allowipv6=auto банить і v4, і v6
table inet f2b-table {
        chain input {
                # Assign a high priority to reject as fast as possible and avoid more complex rule evaluation
                type filter hook input priority 100;
        }
}
EOF
```

Додамо створений файл в оновну конфігурацію файрвола

```
echo "include \"/etc/nftables/fail2ban.conf\"" >> /etc/nftables.conf
```

Також підвантажимо його в роботу

```
nft -f /etc/nftables/fail2ban.conf
```

## Налаштування Fail2Ban для запуску/зупинки за допомогою nftables

Ми намагаємося досягти наступного:
- під час завантаження сервер запускає спочатку nftables.service, а потім fail2ban.service;
- якщо ми запускаємо nftables.service, він також повинен запускати fail2ban.service;
- якщо ми зупинимо nftables.service, він також має зупинити fail2ban.service;
- якщо ми перезапустимо nftables.service, він також має перезапустити fail2ban.service;
- якщо ми запускаємо fail2ban.service, він також повинен запускати nftables.service;
- зупинка та перезапуск дій на fail2ban.service не повинні впливати на nftables.service.

Ми можемо зробити все це, створивши файл перевизначення для fail2ban, вказавши йому, що він залежить від nftables, а потім nftables хоче, щоб він запустився:

```
mkdir -p /etc/systemd/system/fail2ban.service.d/
```

```bash
cat <<EOF >  /etc/systemd/system/fail2ban.service.d/override.conf
[Unit]
Requires=nftables.service
PartOf=nftables.service

[Install]
WantedBy=multi-user.target nftables.service
EOF
```

Оскільки ми змінили розділ [Install], нам потрібно повторно ввімкнути відповідну службу, щоб створити відповідні символічні посилання. Ми також переконаємося, що nftables спочатку встановлено як сервісний блок:

```
# systemctl enable nftables.service
Created symlink /etc/systemd/system/sysinit.target.wants/nftables.service → /usr/lib/systemd/system/nftables.service.
# systemctl enable fail2ban.service
Created symlink /etc/systemd/system/nftables.service.wants/fail2ban.service → /usr/lib/systemd/system/fail2ban.service.
# systemctl daemon-reload
```

### Як саме це працює?

У нашому файлі заміни або повному файлі конфігурації (див. нижче) ми включаємо такі параметри:

```bash
[Unit]
Requires=nftables.service "запуск цієї служби спочатку запустить nftables.service."
PartOf=nftables.service "змушує цю службу зупинятися або перезапускатися (але не запускатися) за допомогою nftables.service."

[Install]
WantedBy=multi-user.target nftables.service "змушує цю службу запускатися, коли запускається будь-яка з перелічених служб."
```
Як бачите, нам потрібно встановити Requires, PartOf і WantedBy, щоб отримати бажану поведінку.

## Блокувальники

Після додавання або видалення блокувальниуів необхідно перезавантажити fail2ban

```
fail2ban-client reload
```

Також можна переглянути статус fail2ban

```
fail2ban-client status
```

### Рецедив

Повторно блокує по всіх портах іп адреси які раніше вже блокувались по іншим блокувальникам

```bash
cat <<EOF > /etc/fail2ban/jail.d/recidive.local
# Jail for more extended banning of persistent abusers
# !!! WARNINGS !!!
# 1. Make sure that your loglevel specified in fail2ban.conf/.local
#    is not at DEBUG level -- which might then cause fail2ban to fall into
#    an infinite loop constantly feeding itself with non-informative lines
# 2. If you increase bantime, you must increase value of dbpurgeage
#    to maintain entries for failed logins for sufficient amount of time.
#    The default is defined in fail2ban.conf and you can override it in fail2ban.local
#
# Manages the fail2ban history for hosts repeatedly banned by Fail2Ban and bans them
# according to the settings defined
#

[recidive]
enabled   = true
logpath   = /var/log/fail2ban.log
banaction = nftables-allports
backend   = systemd
bantime   = 9w
findtime  = 3d
maxretry  = 3
protocol  = 0-255
EOF
```

### SSH

Вмикаємо блокувальник ssh. Оскільки всі значення стандартні то файл простий

```bash
cat <<EOF > /etc/fail2ban/jail.d/sshd.local
[sshd]
enabled   = true
backend   = systemd
EOF
```

```
systemctl restart fail2ban
```

### Apache

Зараз один vhost: `*:80`, `DocumentRoot /var/www/nodeny`, `ErrorLog .../error.log`, `CustomLog .../access.log combined`. phpMyAdmin немає. Логін NoDeny — форма в `stat.pl`, Apache error.log його не бачить.

Apache пише в файли, не в journal. `backend = systemd` ігнорує `logpath` і jail мовчить. Лишай `auto`. Шляхи з `jail.conf` на Debian: `/var/log/apache2/*error.log` і `*access.log` — підхоплять `error.log` і `access.log`. Glob бере лише файли, які існують на старті jail.

Не розкоментуй `ErrorDocument 404 "/cgi-bin/stat.pl"`. Тоді 404 іде в білінг, access.log часто вже не 404, і jail на сканери сліпне.

`apache-auth` на цьому vhost майже порожній: Basic/Digest немає, `Require all granted` на cgi-bin. Логін білінгу він не захищає. Лишається на майбутній Auth і на `client denied by server configuration`.

`apache-badbots` чекає combined, IP на початку рядка. Цей vhost так і пише. `other_vhosts_access.log` (запити з чужим `Host`) — `vhost_combined`, badbots такі рядки не матчить.

`apache-noscript` матчить неіснуючі `.php` / `.pl` / `cgi-bin`. PHP на сервері немає, сканери якраз сиплють `.php`. Ризик: бите посилання в UI на відсутній `.pl` — після 5 хітів клієнт втратить сайт.

Бан на `http,https` (80/443). Після [certbot](certbot.md) той самий jail закриває і HTTPS.

У `/etc/apache2/apache2.conf` стоїть `LogLevel warn`. Apache 2.4 пише `AH00128: File does not exist` на `info`, тож `apache-botsearch`, `apache-nohome` і правило `File does not exist` в `apache-noscript` без цього рядка нічого не бачать. `script not found` для CGI лишається на `error`.

```bash
cat <<EOF > /etc/apache2/conf-available/fail2ban-loglevel.conf
# AH00128 File does not exist іде на info; при LogLevel warn botsearch/nohome сліпі
LogLevel warn core:info
EOF
a2enconf fail2ban-loglevel
apache2ctl configtest
systemctl reload apache2
```

`apache-botsearch` має `webroot = /var/www/`. Для `/var/www/nodeny` це правильно, `/var/www/html/` не став. Проби `/phpmyadmin`, `/pma`, `/wp-login.php` тут 404 і якраз його робота. `ScriptAlias /cgi-bin/` веде в `/usr/lib/cgi-bin` — botsearch цей шлях не бачить, дірки в `.pl` закриває noscript.

```bash
cat <<EOF > /etc/fail2ban/jail.d/apache.local
[apache-auth]
enabled  = true
backend  = auto
port     = http,https

[apache-badbots]
enabled  = true
backend  = auto
port     = http,https

[apache-noscript]
enabled  = true
backend  = auto
port     = http,https

[apache-overflows]
enabled  = true
backend  = auto
port     = http,https

[apache-nohome]
enabled  = true
backend  = auto
port     = http,https

[apache-botsearch]
enabled  = true
backend  = auto
port     = http,https

# ScriptAlias /cgi-bin/ і ExecCGI
[apache-shellshock]
enabled  = true
backend  = auto
port     = http,https
EOF
fail2ban-client reload
```

`apache-modsecurity` має сенс лише з `libapache2-mod-security2`. `apache-fakegooglebot` на кожен UA з `Googlebot` робить reverse+forward DNS.

Бан іде в `nftables-multiport` на 80/443. Три бани за 3 дні підхопить [рецедив](#retsedyv) і закриє всі порти.

```
fail2ban-client status
fail2ban-client status apache-botsearch
fail2ban-client get apache-botsearch logpath
fail2ban-client get apache-badbots logpath
fail2ban-regex /var/log/apache2/error.log apache-botsearch
fail2ban-regex /var/log/apache2/error.log apache-noscript
fail2ban-regex /var/log/apache2/access.log apache-badbots
```

З іншої машини, не з `ignoreip`, після `LogLevel warn core:info`: двічі `curl -sS -o /dev/null -w '%{http_code}\n' http://stat.lc.lviv.ua/phpmyadmin` — має бути 404, у `fail2ban-client status apache-botsearch` з’явиться Ban.

#### Сканери 404

Штатного jail на 404 немає. Botsearch ловить лише свій список URL. `.env`, `.git/config`, `xmlrpc.php` інакше крутяться вічно. `DirectoryIndex /cgi-bin/stat.pl` на `/` 404 не дає.

```bash
cat <<'EOF' > /etc/fail2ban/filter.d/apache-4xx.conf
[Definition]
failregex = ^(?:\S+:\d+ )?<HOST> \S+ \S+ \[\] "[A-Z]+ [^"]*" (?:<codes>)\s
ignoreregex = "(?:GET|HEAD) /(?:favicon\.ico|robots\.txt|apple-touch-icon\S*\.png)\s
datepattern = ^[^\[]*\[({DATE})
              {^LN-BEG}

[Init]
codes = 404
EOF
```

```bash
cat <<EOF > /etc/fail2ban/jail.d/apache-404.local
[apache-404]
enabled  = true
backend  = auto
filter   = apache-4xx
logpath  = %(apache_access_log)s
port     = http,https
findtime = 10m
maxretry = 30
bantime  = 1h
EOF
fail2ban-client reload
fail2ban-regex /var/log/apache2/access.log /etc/fail2ban/filter.d/apache-4xx.conf
```

`maxretry` тримай високим: пачка битих іконок на сторінці білінгу дає 404 кожному відвідувачу. Для 401/403 — той самий фільтр з `filter = apache-4xx[codes="401|403"]`.