
## Percona Monitoring & Management

На Debian 13 є тільки PMM 3. Пакет `pmm2-client` і реп `pmm2-client` для trixie порожні. Клієнт 3.x говорить лише з сервером 3.x.

### pmm Server

[https://docs.percona.com/percona-monitoring-and-management/3/install-pmm/install-pmm-server/docker.html](https://docs.percona.com/percona-monitoring-and-management/3/install-pmm/install-pmm-server/docker.html)

### pmm client

Не викликай `percona-release setup`: він вимкне вже увімкнений реп сервера (`ps-84-lts` / `pxc-84-lts`). Тільки `enable`.

```bash
percona-release enable pmm3-client release
apt update
apt install -y pmm-client
pmm-admin --version
```

```
pmm-admin config --server-insecure-tls --server-url=https://admin:admin@172.16.0.21:8443
```

```bash
mysql -u root -p
```

```mysql
CREATE USER 'pmm'@'127.0.0.1' IDENTIFIED BY 'Pmm_clien210-' WITH MAX_USER_CONNECTIONS 10;
GRANT SELECT, PROCESS, REPLICATION CLIENT, RELOAD, BACKUP_ADMIN ON *.* TO 'pmm'@'127.0.0.1';
FLUSH PRIVILEGES;
```

```
pmm-admin add mysql --server-insecure-tls --username=pmm --password=Pmm_clien210- --server-url=https://admin:admin@172.16.0.21/
```
