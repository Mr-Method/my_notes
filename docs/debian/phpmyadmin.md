---
title: "phpMyAdmin"
---

# phpMyAdmin

У Debian 13 PHP **8.4**. Пакета `php8.2-*` в репозиторії немає. `mbstring.func_overload` вирізаний ще в PHP 8.0 — рядок у конфігу апача валить старт інтерпретатора.

### Install phpMyAdmin php

```bash
apt -y install wget php php-cgi php-pear php-mbstring php-gettext php-common php-phpseclib php-mysql libapache2-mod-php
a2enmod php8.4
```

```bash
cd /tmp
DATA="$(wget https://www.phpmyadmin.net/home_page/latest.txt -q -O-)"
URL="$(echo $DATA | cut -d ' ' -f 3)"
VERSION="$(echo $DATA | cut -d ' ' -f 1)"
wget https://files.phpmyadmin.net/phpMyAdmin/${VERSION}/phpMyAdmin-${VERSION}-all-languages.tar.gz
tar xvf phpMyAdmin-${VERSION}-all-languages.tar.gz
```

Delete compressed file and move the resulting folder to /usr/share/phpmyadmin folder.
```bash
rm phpMyAdmin-${VERSION}-all-languages.tar.gz
mv phpMyAdmin-*/ /var/www/phpmyadmin
```

Create directory for phpMyAdmin temp files.
```bash
mkdir -p /var/lib/phpmyadmin/tmp
chown -R www-data:www-data /var/lib/phpmyadmin
mkdir /etc/phpmyadmin/
cp /var/www/phpmyadmin/config.sample.inc.php  /var/www/phpmyadmin/config.inc.php
nano /var/www/phpmyadmin/config.inc.php
find /var/www/phpmyadmin/ -type d -exec chmod 755 {} \;
find /var/www/phpmyadmin/ -type f -exec chmod 644 {} \;
```

```bash
# openssl rand -base64 24
$cfg['blowfish_secret'] = 'ВСТАВ_СЮДИ';

//Configure Temp directory by add
$cfg['TempDir'] = '/var/lib/phpmyadmin/tmp';
```

```bash
nano /etc/apache2/conf-available/phpmyadmin.conf
```

```bash
# phpMyAdmin default Apache configuration

Alias /pma /var/www/phpmyadmin

<Directory /var/www/phpmyadmin>
    Options SymLinksIfOwnerMatch
    DirectoryIndex index.php

    <IfModule mod_php.c>
        <IfModule mod_mime.c>
            AddType application/x-httpd-php .php
        </IfModule>
        <FilesMatch ".+\.php$">
            SetHandler application/x-httpd-php
        </FilesMatch>

        php_value include_path .
        php_admin_value upload_tmp_dir /var/lib/phpmyadmin/tmp
        php_admin_value open_basedir /var/www/phpmyadmin/:/etc/phpmyadmin/:/var/lib/phpmyadmin/:/usr/share/php/php-gettext/:/usr/share/php/php-php-gettext/:/usr/share/javascript/:/usr/share/php/tcpdf/:/var/www/doc/phpmyadmin/:/usr/share/php/phpseclib/
    </IfModule>

</Directory>

# Authorize for setup
<Directory /var/www/phpmyadmin/setup>
    <IfModule mod_authz_core.c>
        <IfModule mod_authn_file.c>
            AuthType Basic
            AuthName "phpMyAdmin Setup"
            AuthUserFile /etc/phpmyadmin/htpasswd.setup
        </IfModule>
        Require valid-user
    </IfModule>
</Directory>

# Disallow web access to directories that don't need it
<Directory /var/www/phpmyadmin/templates>
    Require all denied
</Directory>
<Directory /var/www/phpmyadmin/libraries>
    Require all denied
</Directory>
<Directory /var/www/phpmyadmin/setup/lib>
    Require all denied
</Directory>
```

You can restrict access from specific IP by adding line like below

```
Require ip 127.0.0.1 192.168.18.0/24
```

```bash
a2enconf phpmyadmin.conf
systemctl reload apache2
systemctl restart apache2
```

Visit phpMyAdmin Web interface
Open the URL http://[ServerIP/Hostname]/pma to login into phpMyAdmin dashboard with your Database credentials – username & password.
