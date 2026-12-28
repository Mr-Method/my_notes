---
title: "NoDeny Next"
tags: [debian, nodeny]
weight: -7
description: "NoDeny Next"
last_modified_at: 2026-12-20
---

# NoDeny Next

## Встановлення NoDeny Next на Debian

Встановлення NoDeny+ на Debian мені потрібне, бо всі свої сервери я тримаю на віртуалках, а як відомо, у FreeBSD проблеми зі швидкістю запису на диск під KVM QEMU!

До того ж, я не використовую файрвол білінгу, який заточений під FreeBSD

## NoDeny завантаження

**на момент написання статті є 3 репозиторії:**

- демоверсія `[svn://nodeny-plus.com.ua/nodenyfree](svn://nodeny-plus.com.ua/nodenyfree)`

- стабільна `[svn://nodeny-plus.com.ua/release](svn://nodeny-plus.com.ua/release)`

- нова гілка `[svn://nodeny-plus.com.ua/release/next](svn://nodeny-plus.com.ua/release/next)`

я буду використовувати останній, оскільки у мене є підписка 8-)

і так, завантажуємо білінг
```bash
cd /usr/local
svn co svn://nodeny-plus.com.ua/release/next nodeny
```

Ставимо пакети для білінгу
```bash
apt-get install -y libcrypt-rijndael-perl libdbd-mysql-perl libjson-perl libnet-arp-perl libcpanel-json-xs-perl liblwp-protocol-https-perl libcgi-pm-perl
```

liqpay\pingserver\та інші
```bash
apt-get install -y libxml-simple-perl libdigest-sha-perl liblwp-useragent-determined-perl libcrypt-ssleay-perl
```

для telegram
```bash
cpanm -n WWW::Telegram::BotAPI
```

для ponmon
```bash
apt-get install -y snmp libnet-telnet-cisco-perl libparallel-forkmanager-perl
cpanm -n Net::SNMP::Util
```

## База даних

Я не використовуватиму MySQL, оскільки з білінгом чудово працює і Percona server for mysql 8!
[Джерело](https://andreyex.ru/operacionnaya-sistema-debian/kak-ustanovit-mariadb-na-debian-10/)

А на Percona можна буде підняти Galera Cluster!

[percona84](percona84.md#vstanovlennja-na-debian-13)

```bash
mysql -u root -p
```

Створимо базу даних nodeny
```mysql
create database nodeny;
use nodeny;
source /usr/local/nodeny/bill.sql;
```

## Web Server

[apache](apache.md)

Включаємо потрібні нам модулі для опача:
```bash
sudo a2enmod cgid
```

Створимо конфіг замість дефолтного
```bash
nano /etc/apache2/sites-available/nodeny.conf
```
з таким вмістом
```bash
<VirtualHost *:80>
    ServerAdmin admin@example.com
    ServerName stat.example.com
    ServerAlias www.stat.example.com
    DocumentRoot /var/www/nodeny

    <IfModule alias_module>
        ScriptAlias /cgi-bin/ "/usr/lib/cgi-bin/"
        # ErrorDocument 404 "/cgi-bin/stat.pl"
        DirectoryIndex "/cgi-bin/stat.pl"

        <Directory "/usr/lib/cgi-bin">
            AllowOverride None
            Options +ExecCGI -MultiViews +SymLinksIfOwnerMatch
            Require all granted

            <FilesMatch "\.pl$">
                SetHandler cgi-script
                CGIPassAuth On
            </FilesMatch>
        </Directory>
    </IfModule>

    <IfModule !alias_module>
        DirectoryIndex index.html
    </IfModule>

    ErrorLog ${APACHE_LOG_DIR}/error.log
    CustomLog ${APACHE_LOG_DIR}/access.log combined
</VirtualHost>
```

Створимо симлінки для білінгу
```bash
rm -fR /usr/lib/cgi-bin
ln -s /usr/local/nodeny/htdocs/ /var/www/nodeny
ln -s /usr/local/nodeny/cgi-bin/ /usr/lib/cgi-bin
```

Виставимо права
```bash
perl /usr/local/nodeny/install.pl -w=www-data
```

Застосовуємо свій конфіг
```bash
sudo a2ensite nodeny.conf
sudo a2dissite 000-default.conf
```

перевіримо помилки конфігурації
```bash
sudo apache2ctl configtest
```

Ви повинні побачити наступний результат:
```bash
Syntax OK
```

Застосовуємо зміни
```bash
systemctl restart apache2
systemctl status apache2
```

(1) Для включення https дивись [certbot](certbot.md)

### Налаштування NoDeny Plus

Підключимо модулі (-x), встановимо власника та права на файли (-w), створимо стартовий конфіг (-m), створимо суперадміну (-p):
```bash
perl /usr/local/nodeny/install.pl -m
perl /usr/local/nodeny/install.pl -x
perl /usr/local/nodeny/install.pl -w=www-data
perl /usr/local/nodeny/install.pl -p admin=12345
```

## Install phpMyAdmin

За потреби встановлюємо phpMyAdmin

[phpmyadmin](phpmyadmin.md)

## FreeRadius

[freeradius](freeradius.md)

[freeradius_last](freeradius_last.md)

[freeradius_snmp](freeradius_snmp.md)

https://wiki.mikbill.pro/billing/bez_deneg
