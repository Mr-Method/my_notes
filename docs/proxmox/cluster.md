---
title: "Додатково"
---

# Додатково

## інструмени НРЕ

```
167 nano /etc/apt/sources.list.d/mcp.list
168 curl http://downloads.linux.hpe.com/SDR/hpePublicKey2048_key1.pub | apt-key add -
169 apt-get update
170 curl http://downloads.linux.hpe.com/SDR/hpPublicKey1024.pub | sudo apt-key add -
171 curl http://downloads.linux.hpe.com/SDR/repo/mcp/debian/dists/buster/current/Release.gpg
172 wget http://downloads.linux.hpe.com/SDR/repo/mcp/debian/dists/buster/current/Release.gpg
173 wget http://downloads.linux.hpe.com/SDR/repo/mcp/debian/dists/buster/current/Release.gpg | sudo apt-key add -
174 apt install curl
175 curl http://downloads.linux.hpe.com/SDR/repo/mcp/debian/dists/buster/current/Release.gpg
176 curl http://downloads.linux.hpe.com/SDR/repo/mcp/debian/dists/buster/current/Release.gpg | sudo apt-key add -
177 curl http://downloads.linux.hpe.com/SDR/hpPublicKey1024.pub | sudo apt-key add -
178 apt-get update
179 curl http://downloads.linux.hpe.com/SDR/hpPublicKey2048.pub | sudo apt-key add -
180 curl http://downloads.linux.hpe.com/SDR/hpPublicKey2048_key1.pub | sudo apt-key add -
181 curl http://downloads.linux.hpe.com/SDR/hpePublicKey2048_key1.pub | sudo apt-key add -
182 sudo apt-get update
183 sudo gpg --no-default-keyring --keyring /etc/apt/trusted.gpg --list-keys
184 sudo gpg --no-default-keyring --keyring /etc/apt/trusted.gpg --verify /var/lib/apt/lists/{downloads.linux.hpe.com_SDR_repo_mcp_dists_wheezy_current_Release.gpg,downloads. com_SDR_repo_mcp_dists_wheezy_current_Release}
185 curl http://downloads.linux.hpe.com/SDR/hpePublicKey2048_key1.pub | apt-key add -
186 apt-get install hponcfg -y
187 hponcfg -f passwd_reset_ilo.xml -l log.txt
188 ssacli ctrl all show config
189 sudo ssacli ctrl all show config
190 apt-get install ssacli
191 ssacli ctrl all show config
192 ssacli ctrl all show status
193 ssacli rescan
194 ssacli ctrl slot = 0 ld all show status
195 ssacli ctrl slot=0 create type=ld drives=2I:2:7,2I:2:8 raid=1
196 ssacli ctrl slot = 0 ld all show status
```

https://wiki.debian.org/HP/ProLiant#Installer_Compatibility_Table

https://blog.it-kb.ru/2018/02/27/installing-hpe-system-management-tools-smh-ssa-on-the-hp-proliant-dl380-g5-server-with-debian- linux-9-3-stretch/

https://wiki.webko.net.ua/index.php?title=HP_ProLiant_G8

https://blog.sleeplessbeastie.eu/2017/06/26/how-to-fix-the-missing-hpe-public-keys/

https://www.nntp.perl.org/group/perl.beginners/2003/01/msg40076.html

# urls

[https://forum.proxmox.com/threads/proxmox-ve-6-removing-cluster-configuration.56259/](https://forum.proxmox.com/threads/proxmox-ve-6-removing-cluster-configuration.56259/)

[https://www.youtube.com/watch?v=EMQdN6W_y1Y&ab_channel=Geeked](https://www.youtube.com/watch?v=EMQdN6W_y1Y&ab_channel=Geeked)

[https://unix.stackexchange.com/questions/442944/tmpfs-usage-and-resizing](https://unix.stackexchange.com/questions/442944/tmpfs-usage-and-resizing)

[Извлечение конкретной директории из бекапа Proxmox (*.vma.lzo)](https://www.flynet.pro/ru/blog/izvlechenie-konkretnoy-direktorii-iz-bekapa-proxmox-vmalzo-dlya-vds-c-freebsd)

[Надежное хранилище с DRBD9 и Proxmox (Часть 1: NFS)](https://habr.com/ru/post/417473/)

[Разворачиваем хранилище LINSTOR для Proxmox](https://habr.com/ru/post/423101/)

[Fail2ban Proxmox](https://forum.proxmox.com/threads/pmg-7-debian-11-with-fail2ban.96109/)

[Proxmox VE Community Helper-Scripts](https://community-scripts.github.io/ProxmoxVE/scripts)

[cloud-init-tutorial](https://github.com/mmmex/proxmox-cloud-init-tutorial)
