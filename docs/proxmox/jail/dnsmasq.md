---
title: "Встановлення і налаштування dnsmasq для proxmox"
---

# Встановлення і налаштування dnsmasq для proxmox

```bash
# Встановлення dnsmasq
apt install -y dnsmasq

# Створюємо конфіг для dnsmasq для інтерфейсу vmbr2:
echo " # dnsmasq
dhcp-range=set:10subnet, 10.3.0.2, 10.3.0.50, 255.255.255.0, 10m
dhcp-option=tag:10subnet, option:netmask, 255.255.255.0
dhcp-option=tag:10subnet, option:router, 10.3.0.1
dhcp-option=tag:10subnet, option:dns-server, 10.3.0.1
dhcp-option=tag:10subnet, option:ntp-server, 10.3.0.1

interface=vmbr2
" > /etc/dnsmasq.d/10xxx.conf

# Стартуємо сервіс dnsmasq

service dnsmasq restart
```

```
# Створюємо у веб-морді Proxmox інтерфейс vbmr0 з IP 10.20.30.1/24.

# Тепер вмикаємо NAT:
echo 1 > /proc/sys/net/ipv4/ip_forward
sed -i s/'^#net.ipv4.ip_forward=1'/'net.ipv4.ip_forward=1'/g /etc/sysctl.conf
iptables -t nat -A POSTROUTING -o enp2s0 -j MASQUERADE

Ваші віртуалки зможуть виходити в інтернет через NAT
```

```bash
# Перенаправлення портів у віртуалку

# SSH
iptables -t nat -A PREROUTING -p tcp --dport 32022 -j DNAT --to-destination $LOCAL_IP:$22
# MySQL
iptables -t nat -A PREROUTING -p tcp --dport 3306 -j DNAT --to-destination $LOCAL_IP:$3306
# і т.д...
```
