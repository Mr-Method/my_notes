Zabbix agent 8.0 LTS під Debian 13. Пакет `zabbix-release` 2:8.0-1+debian13, сам агент `2:8.0.0-1+debian13`. Мажор агента = мажор сервера. Реп уже deb822: `/etc/apt/sources.list.d/zabbix.sources` → `https://repo.zabbix.com/zabbix/8.0/stable/debian` suite `trixie`.

Якщо на машині лишився реп 7.x (файли `.list`), прибери їх до `dpkg -i`, інакше apt триматиме обидва.

```bash
rm -f /etc/apt/sources.list.d/zabbix.list /etc/apt/sources.list.d/zabbix-release.list /etc/apt/sources.list.d/zabbix-tools.list /etc/apt/sources.list.d/zabbix-unstable.list
wget https://repo.zabbix.com/zabbix/8.0/release/debian/pool/main/z/zabbix-release/zabbix-release_latest_8.0+debian13_all.deb
dpkg -i zabbix-release_latest_8.0+debian13_all.deb
apt update
```

```bash
apt -y install zabbix-agent
```

```bash
nft add rule inet filter input ct state new tcp dport 10050 counter accept comment "ZABBIX"
```

```bash
systemctl enable zabbix-agent
```

```bash
cat <<EOF > /etc/zabbix/zabbix_agentd.d/00_servers.conf
DenyKey=system.run[*]
Server=172.16.0.21
ServerActive=172.16.0.21
Hostname=zbx.example.com
EOF
nano /etc/zabbix/zabbix_agentd.d/00_servers.conf
```

```bash
systemctl restart zabbix-agent
```
