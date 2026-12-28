---
title: "MariaDB"
---

# MariaDB

У Debian 13 MariaDB **11.8**. Відгалуження від MySQL ще більше, ніж у 10.11: GTID між форками не реплікується, міграція на Percona без простою не вийде.

Для білінгу став [Percona Server 8.4](percona84.md).

Якщо MariaDB все ж потрібна:

```bash
apt install -y mariadb-server
systemctl status mariadb
```

`libmariadbclient-dev` у trixie немає. Заголовки клієнта: `libmariadb-dev`.

root через сокет ходить як `unix_socket`, пароль не питає:

```bash
sudo mariadb
```

Парольний root, якщо дуже треба:

```mysql
ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD('root');
FLUSH PRIVILEGES;
```

`UPDATE mysql.user SET plugin=...` на 11.8 не працює: `mysql.user` вже не та таблиця.

```bash
sudo mariadb-secure-installation
```

[https://galeracluster.com/library/documentation/galera-manager-monitoring-clusters.html](https://galeracluster.com/library/documentation/galera-manager-monitoring-clusters.html)
[https://galeracluster.com/library/documentation/galera-manager.html](https://galeracluster.com/library/documentation/galera-manager.html)
[https://bogachev.biz/2017/03/28/neskolko-sposobov-vosstanovleniya-mariadb-galera-cluster/](https://bogachev.biz/2017/03/28/neskolko-sposobov-vosstanovleniya-mariadb-galera-cluster/)
[https://galeracluster.com/library/documentation/arbitrator.html](https://galeracluster.com/library/documentation/arbitrator.html)
