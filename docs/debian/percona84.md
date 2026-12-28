---
title: "Percona MySQL Server 8.4"
---

# Percona MySQL Server 8.4

MySQL 8.0 LTS знято з підтримки 30 квітня 2026. [Докладніше ТУТ](https://endoflife.date/mysql)

На Debian 13 (trixie) пакети є з Percona Server 8.4.7-7. `mysql_native_password` у 8.4 не завантажується. Якщо старий клієнт (NoDeny, древній DBD::mysql) не логіниться — у `[mysqld]`:

`mysql_native_password=ON`

і користувача треба створити заново: `IDENTIFIED WITH mysql_native_password BY '...`, сам плагін старі хеші не перепише. Свіжий `libdbd-mysql-perl` з trixie вміє `caching_sha2_password`.

### Встановлення на Debian 13

#### Отримуємо репозиторій і встановлюємо його

```bash
apt update
apt install -y curl gnupg lsb-release
curl -O https://repo.percona.com/apt/percona-release_latest.generic_all.deb
apt install -y ./percona-release_latest.generic_all.deb
percona-release setup ps-84-lts --scheme https
```

#### Встановлюємо сервер

```bash
apt update
apt install percona-server-client percona-server-server
```

В процесі встановлення буде запропоновано встановити пароль для користувача root, я на цьому етапі встановлюю пароль також root, після чого його зміню сам.

- Percona Server is distributed with several useful UDF (User Defined Function) from Percona Toolkit.
- Run the following commands to create these functions:

```
      mysql -e "CREATE FUNCTION fnv1a_64 RETURNS INTEGER SONAME 'libfnv1a_udf.so'"
      mysql -e "CREATE FUNCTION fnv_64 RETURNS INTEGER SONAME 'libfnv_udf.so'"
      mysql -e "CREATE FUNCTION murmur_hash RETURNS INTEGER SONAME 'libmurmur_udf.so'"
```

- See https://docs.percona.com/percona-server/8.4/udf-percona-toolkit.html

#### При необхідності встановлюємо утиліти percona-toolkit

`setup ps-84-lts` вимикає інші репи Percona. XtraBackup 8.4 лежить в окремому `pxb-84-lts`. Пакет `percona-xtrabackup-80` до сервера 8.4 не підходить.

```bash
percona-release enable tools release --scheme https
percona-release enable pxb-84-lts release --scheme https
apt update
apt install percona-toolkit percona-xtrabackup-84 sysbench
```

Стартуємо сервер MySQL

```
systemctl enable --now mysql
```

### Datadir

Якщо є потреба в зміні розміщення каталогу даних на примотований диск, даний абзац допоможе в цьому.

Припустимо, що ми під'єднали додатковий диск та змонтували його в `/mysql_data`

```bash
mkdir -p /mysql_data/data/ /mysql_data/logs/
```

У `[mysqld]` (наприклад `/etc/mysql/mysql.conf.d/datadir.cnf`):

```bash
[mysqld]
datadir                    = /mysql_data/data/
log_bin                     = /mysql_data/logs/binlog
relay_log                   = /mysql_data/logs/relaylog
relay_log_index             = /mysql_data/logs/relaylog.index
binlog_expire_logs_seconds  = 604800
max_binlog_size             = 100M
relay_log_recovery          = on
```

`master_info_repository` і `relay_log_info_repository` у 8.4 видалені. Сервер з цими рядками не стартує. Реплікаційні метадані тепер тільки в таблицях.

```bash
systemctl stop mysql
rsync -auxHAXSv --chown=mysql:mysql /var/lib/mysql/ /mysql_data/data/
```

AppArmor на Debian увімкнений. Без цього mysqld не відкриє новий каталог:

```bash
cat <<'EOF' > /etc/apparmor.d/local/usr.sbin.mysqld
/mysql_data/data/ r,
/mysql_data/data/** rwk,
/mysql_data/logs/ r,
/mysql_data/logs/** rwk,
EOF
apparmor_parser -r /etc/apparmor.d/usr.sbin.mysqld
systemctl start mysql
```
