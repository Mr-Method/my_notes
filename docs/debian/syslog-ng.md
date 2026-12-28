---
title: "Syslog-NG"
---

# Syslog-NG

## Install Syslog-NG

Компонент репа для trixie — `debian-trixie`. `debian-bookworm` на 13 не зійдеться по бібліотеках. `apt-key` немає, ключ у `/etc/apt/keyrings`.

```bash
apt install -y gnupg ca-certificates
install -d -m 0755 /etc/apt/keyrings
wget -qO - https://ose-repo.syslog-ng.com/apt/syslog-ng-ose-pub.asc | gpg --dearmor -o /etc/apt/keyrings/syslog-ng-ose.gpg
echo "deb [signed-by=/etc/apt/keyrings/syslog-ng-ose.gpg] https://ose-repo.syslog-ng.com/apt/ stable debian-trixie" > /etc/apt/sources.list.d/syslog-ng-ose.list
apt update
apt install syslog-ng-core syslog-ng-scl
syslog-ng -V
```

test message from localhost

```bash
logger --server 127.0.0.1 -p local0.info -t test "This is a test message"
```

## A10 Thunder NAT logging

### Syslog-NG server configuration for A10

```bash
nano /etc/syslog-ng/conf.d/A10CGNat.conf
```

```ini
# Вхідні джерела
source s_tcp_a10nat_log {
    network(ip("0.0.0.0") port(1515) transport(tcp) ip-protocol(4));
};

# Фільтр для перевірки наявності слова "nat" у назві програми
filter f_a10nat_cgnat {
    program("(?i)nat");
};

# Журнал на виході у форматі JSON. Основне призначення
destination d_a10nat_json_main {
    file(
        "/nfs/syslog/jnat/${SOURCEIP}/${SOURCEIP}_${S_YEAR}-${S_MONTH}-${S_DAY}--${S_HOUR}-${S_MIN}.json"
        template("$(format-json --pair UNIXTIME=$R_UNIXTIME --pair PROGRAM=$PROGRAM --pair HOST=$HOST --pair SOURCEIP=$SOURCEIP --pair MSG=$MSGONLY)\n")
        create_dirs(yes)
    );
};

# Журнал на виході у форматі JSON. Запасне призначення
destination d_a10nat_json_backup {
    file(
        "/var/log/syslog-ng/jnat/${SOURCEIP}/${SOURCEIP}_${S_YEAR}-${S_MONTH}-${S_DAY}--${S_HOUR}-${S_MIN}.json"
        template("$(format-json --pair UNIXTIME=$R_UNIXTIME --pair PROGRAM=$PROGRAM --pair HOST=$HOST --pair SOURCEIP=$SOURCEIP --pair MSG=$MSGONLY)\n")
        create_dirs(yes)
    );
};

# Логічне об'єднання джерела, фільтра та призначень з умовою для використання запасного каталогу
log {
    source(s_tcp_a10nat_log);
    filter(f_a10nat_cgnat);
    destination(d_a10nat_json_main);
    flags(flow-control);
};

log {
    source(s_tcp_a10nat_log);
    filter(f_a10nat_cgnat);
    destination(d_a10nat_json_backup);
    when not exists("/nfs/syslog/jnat");
    flags(flow-control);
};
```

```bash
systemctl restart syslog-ng
```

test message from remote linux host

```bash
logger --server 172.16.0.37 --port 1515 --tcp --rfc3164 --tag NAT-TCP "This is a test message FROM nat"
```

### A10 Thunder Configuration

```ini
nat-0>show config cgnv6
!Section configuration: 2296 bytes
!
cgnv6 server syslog1 172.16.0.37
  health-check-disable
  port 1515 tcp
!

cgnv6 service-group syslog tcp
  member syslog1 1515
!
cgnv6 template logging lsn_logging
  facility local7
  severity informational
  batched-logging-disable
  service-group syslog
  source-address
    ip 172.16.0.6
  disable-log-by-destination
    icmp
!
```

### Скрипт міграції логів

```bash
nano /usr/local/bin/move_jnat_to_nfs
```

```bash
#!/bin/bash

# Перевірка, чи основний каталог доступний
if mountpoint -q /nfs/syslog; then
    echo "Основний каталог доступний. Переміщую логи старші за 2 хвилини..."
    find /var/log/syslog-ng/jnat/172.29.100.6/ -type f -mmin +2 -exec mv {} /nfs/syslog/jnat/172.29.100.6/ \;
    find /var/log/syslog-ng/jnat/172.29.101.6/ -type f -mmin +2 -exec mv {} /nfs/syslog/jnat/172.29.101.6/ \;
else
    echo "Основний каталог не доступний. Логи залишаються в запасному каталозі."
fi
```

```bash
chmod +x /usr/local/bin/move_jnat_to_nfs
crontab -e
```

```bash
*/5 * * * * /usr/local/bin/move_jnat_to_nfs
```

## DNS query logging

```bash
apt-get install syslog-ng-mod-python
```

Підготуємо каталоги

Створюємо tmpfs директорію та монтуємо

```bash
mkdir -p /var/log/syslog-ng/tmpfs
echo "tmpfs /var/log/syslog-ng/tmpfs tmpfs defaults,size=2G,noatime,nodiratime 0 0" >> /etc/fstab
mount -a
mkdir -p /var/log/syslog-ng/tmpfs/dnsdist
```

Створюємо директорію для архівів

```bash
mkdir -p /var/log/syslog-ng/archive/dnsdist
```

Створимо скрипт для переміщення логів
```bash
cat <<EOT > /usr/local/bin/move_old_dns_logs.sh
#!/bin/bash

SRC_DIR="/var/log/syslog-ng/tmpfs/dnsdist"
DST_DIR="/var/log/syslog-ng/archive/dnsdist"

# Знайти файли старші за 15 хвилин
find "$SRC_DIR" -type f -mmin +15 | while read -r file; do
    # Визначити відносний шлях
    rel_path="${file#$SRC_DIR/}"
    target_dir="$DST_DIR/$(dirname "$rel_path")"

    # Створити директорію в цільовому місці
    mkdir -p "$target_dir"

    # Перемістити файл
    mkdir -p "$(dirname "$target_dir/$rel_path")"
    mv "$file" "$target_dir/"
done

# Видалити всі порожні каталоги у вихідному каталозі
find "$SRC_DIR" -type d -empty -delete
EOT
```

```bash
chmod +x /usr/local/bin/move_old_dns_logs.sh
bash /usr/local/bin/move_old_dns_logs.sh
```

```bash
crontab -e
```

Вписуємо
- * * * * /usr/local/bin/move_old_dns_logs.sh

Додатково логи можна переміщати на віддаленний сервер по NFS

```bash
apt install nfs-common
mkdir -p /var/log/syslog-ng/nfs
showmount --exports 172.16.0.14
echo "172.16.0.14:/volume2/dns-log /var/log/syslog-ng/nfs/ nfs auto,nofail,noatime,nolock,intr,tcp,actimeo=1800 0 0" >> /etc/fstab
mount -a
mkdir -p /var/log/syslog-ng/nfs/dnsdist
```

Створимо скрипт для переміщення логів
```bash
cat <<EOT > /usr/local/bin/move_dns_logs_to_nfs.sh
#!/bin/bash

SRC_DIR="/var/log/syslog-ng/archive/dnsdist"
NFS_DIR="/var/log/syslog-ng/nfs/dnsdist"   # шлях до каталогу на NFS
NFS_MOUNT="/var/log/syslog-ng/nfs/" # основна точка монтування NFS
RETENTION_DAYS=100                   # кількість днів для зберігання файлів

# Перевірити, чи змонтовано NFS
if ! mountpoint -q "$NFS_MOUNT"; then
    echo "ERROR: NFS не змонтовано у $NFS_MOUNT."
    exit 1
fi

# Знайти файли старші за 15 хвилин
find "$SRC_DIR" -type f -mmin +15 | while read -r file; do
    # Визначити відносний шлях
    rel_path="${file#$SRC_DIR/}"
    target_dir="$NFS_DIR/$(dirname "$rel_path")"

    # Створити директорію на NFS
    mkdir -p "$target_dir"

    # Перемістити файл
    mkdir -p "$(dirname "$target_dir/$rel_path")"
    mv "$file" "$target_dir/"
done

# Видалити всі порожні каталоги у вихідному каталозі
find "$SRC_DIR" -type d -empty -delete

# Видалити файли на NFS, які старші за вказану кількість днів
find "$NFS_DIR" -type f -mtime +"$RETENTION_DAYS" -delete

# Також видалити порожні каталоги на NFS після видалення файлів
find "$NFS_DIR" -type d -empty -delete
EOT
```

```bash
chmod +x  /usr/local/bin/move_dns_logs_to_nfs.sh
ln -s /usr/local/bin/move_dns_logs_to_nfs.sh /etc/cron.hourly/move_dns_logs_to_nfs
bash /usr/local/bin/move_dns_logs_to_nfs.sh
```

```bash
cat <<EOT > /etc/syslog-ng/conf.d/source_net_udp_514.conf
source source_net_udp_514 {
    udp(ip(0.0.0.0) port(514) flags(no-parse));
};
EOT
cat <<EOT > /etc/syslog-ng/conf.d/source_net_tcp_514.conf
source source_net_tcp_514 {
    tcp(ip(0.0.0.0) port(514) flags(no-parse));
};
EOT
```

```bash
cat <<EOT > /etc/syslog-ng/conf.d/dnsdist.conf
#rewrite r_round_min_10 {
#    set("$(subst(\"((\\d*)(\\d)$)\", \"\\10\", $(env MIN)))" value("R_MIN_10"));
#};

#rewrite r_round_min_10 {
#    subst("^(\\d)(\\d)$", "${1}0", value("MIN") type("pcre") flags(global) condition(filter(f_dns)));
#    set("${MIN}" value("R_MIN_10"));  # Копіюємо MIN → R_MIN_10 після округлення останньої цифри
#};

# Округлення хвилин до 10
rewrite r_round_min_10 {
    # Використовуємо pcre для заміни останньої цифри на 0
    set("$R_MIN_10" value("env $MIN"));
    subst("^([0-9]?)([0-9])$", "$1\0", value("R_MIN_10"));
};

parser p_json {
    json-parser(prefix(".json."));
};

template t_full_dnsdist {
    template("${.json.timestamp},${.json.ip_version},${.json.client_ip},${.json.protocol},${.json.query_type},${.json.query_name}\n");
};

template t_custom_dnsdist {
    template("${.json.timestamp},${.json.client_ip},${.json.query_name}\n");
};

destination d_dns_csv {
    file("/var/log/syslog-ng/tmpfs/dnsdist/${YEAR}/${MONTH}/${DAY}/${HOUR}_${R_MIN_10}_queries.csv"
        #template("${.json.timestamp},${.json.ip_version},${.json.client_ip},${.json.protocol},${.json.query_type},${.json.query_name}\n")
        template(t_custom_dnsdist)
        template-escape(yes)
        create-dirs(yes)
        flush-lines(100)
        #flush-timeout(1000)
        log-fifo-size(2048)
        disk-buffer(
            mem-buf-size(10000)        # Або mem-buf-size, але краще length, залежно від версії
            disk-buf-size(1073741824)    # 1 GB у байтах
            reliable(yes)
            dir("/var/log/syslog-ng/tmpfs/buffer")
        )
        #init("echo 'timestamp,client_ip,query_name' > $FILENAME");
        flags(no-multi-line)
    );
};

destination d_debug_all {
    file("/var/log/syslog-ng/debug/all.log"
        template("${ISODATE} ${HOST} ${PROGRAM} [${PID}]: ${MSG}\n")
        template-escape(no)
        create-dirs(yes)
        flush-lines(1)
    );
};

#log {
#    source(source_net_udp_514);
#    destination(d_debug_all);
#};

# Фільтр для ігнорування доменів
filter f_ignore_domains {
    not match("($(cat /etc/syslog-ng/ignore_domains.list | tr '\n' '|' | sed 's/|$//'))" value("MESSAGE"));
};

log {
    source(source_net_udp_514);
    rewrite(r_round_min_10);
    parser(p_json);
    destination(d_dns_csv);
};
EOT
```

Налаштування продуктивності syslog-ng

- flush_lines - кількість рядків перед записом
- time_reopen - час перед повторним відкриттям
- log_fifo_size - розмір черги
- threaded - багатопотоковий режим

```bash
cat << EOF > /etc/syslog-ng/conf.d/performance.conf
options {
    flush_lines(1000);
    time_reopen(10);
    log_fifo_size(10000);
    stats_freq(0);
    threaded(yes);
    use_dns(no);
    use_fqdn(no);
    chain_hostnames(off);
    keep_hostname(yes);
};
EOF
```

Домени, які не будуть логуватися

Формат: один домен на рядок
```bash
cat << EOF > /etc/syslog-ng/ignore_domains.list
google.com
youtube.com
facebook.com
instagram.com
twitter.com
netflix.com
amazon.com
microsoft.com
apple.com
EOF
```

Перевіримо правильність конфігурацій

```bash
syslog-ng -s -f /etc/syslog-ng/syslog-ng.conf
```

Тестовий запуск

```bash
syslog-ng -Fev
```

або

```bash
syslog-ng -R /tmp/syslog-ng.persist -Fevdd
```

З іншої консолі посилаємо тестове повідомлення

```bash
logger -n 127.0.0.1 -P 514 -d "Тестове повідомлення через UDP"
```

Перезапуск служб

```
systemctl restart syslog-ng
```

FIXME

```
361  nano /usr/local/bin/move_logs_to_nfs.sh
362  nano /usr/local/bin/move_old_logs.sh
382  nano /etc/fstab
393  nano /etc/tmpfiles.d/syslog-ng.conf
394  systemd-tmpfiles --create /etc/tmpfiles.d/syslog-ng.conf
396  systemctl restart syslog-ng
```

FIXME
```bash
cat <<EOT > /etc/syslog-ng/conf.d/dnsdist.conf
D /var/log/syslog-ng/tmpfs 0755 root root
D /var/log/syslog-ng/tmpfs/buffer 0700 root root
D /var/log/syslog-ng/tmpfs/dnsdist 0755 root root
EOT
```
FIXME
