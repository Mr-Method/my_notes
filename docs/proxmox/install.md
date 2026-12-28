---
title: "Proxmox"
---

# Proxmox

Система віртуалізації з відкритим вихідним кодом заснована на Debian GNU/Linux. Розробляється австрійською фірмою Proxmox Server Solutions GmbH, яка спонсорується Internet Foundation Austria.
Як гіпервізори використовує [KVM](https://uk.wikipedia.org/wiki/Kernel-based_Virtual_Machine) та OpenVZ. Відповідно, здатна виконувати будь-які підтримувані [KVM](https://uk.wikipedia.org/wiki/Kernel-based_Virtual_Machine) ОС (Linux, *BSD, Windows та інші) з мінімальними втратами продуктивності та Linux без втрат.
Управління віртуальними машинами та адміністрування самого сервера проводяться через веб-інтерфейс або через стандартний інтерфейс командного рядка Linux.
Для створюваних віртуальних машин є безліч опцій: використовуваний гіпервізор, тип сховища (файл образу або [LVM](../debian/lvmresize.md)), тип емульованої дискової підсистеми (IDE, SCSI або VirtIO), тип емульованої мережевої карти, кількість доступних процесорів та інші .

[Proxmox VE Home](http://www.proxmox.com/proxmox-ve)

[Proxmox: Доступна віртуалізація російською](https://www.youtube.com/watch?v=Q6JAtmRhNf4&list=PLEFo-qGWcO2bIGEy7HbLX2nWfhVj3prmL&ab_channel=realmanual)

# Додамо користувача

```
sudo adduser username
New password: <type your password>
Retype new password: <retype your password>
...
Is the information correct? [Y/n] Y

usermod -aG sudo username
```

# Безкоштовний репозиторій

На жаль, розробники нав'язливо рекомендують оформити платну передплату на їхнє комерційне оновлення. Та й ціна покусується.
Тому відвучаємо від жадібності.

Для початку необхідно відключити підписку на платний репозиторій, доступу до якого зазвичай немає. Для цього редагуємо файл

```
/etc/apt/sources.list.d/pve-enterprise.list
```

і наводимо його до такого вигляду:
```bash
#deb https://enterprise.proxmox.com/debian/pve buster pve-enterprise
deb http://download.proxmox.com/debian/pve buster pve-no-subscription
```
[Джерело](https://pve.proxmox.com/wiki/Package_Repositories#sysadmin_no_subscription_repo)

# Оновлення та встановлення

```
apt -y update && apt -y full-upgrade
```

```
apt-get install libperl-dev gcc make gnupg net-tools sudo wget curl mc ifupdown2 openvswitch-switch
```

# Network

```
nano /etc/network/interfaces
/etc/init.d/networking restart
systemctl restart networking
#reboot
```

# PCI passthrough

Для прокидання переферії всередину віртуалок на Інтелівських хостах проробимо наступне

```
root@pve0:~# nano /etc/default/grub
 #GRUB_CMDLINE_LINUX_DEFAULT="quiet"
 GRUB_CMDLINE_LINUX_DEFAULT="quiet intel_iommu=on iommu=pt"
root@pve0:~# update-grub
root@pve0:~# reboot
```

після чого прокинути фізичну сіркову карту в вм стане можливим
[Source](https://pve.proxmox.com/wiki/Pci_passthrough)

# Let`s Encrypt

```
root@pve1:~# pvenode config set --acme domains=pve0.example.com
root@pve1:~# pvenode acme account register default a.system@example.com
Directory endpoints:
0) Let's Encrypt V2 (https://acme-v02.api.letsencrypt.org/directory)
1) Let's Encrypt V2 Staging (https://acme-staging-v02.api.letsencrypt.org/directory)
2) Custom
Enter selection: 0

Attempting to fetch Terms of Service from 'https://acme-v02.api.letsencrypt.org/directory'.
Terms of Service: https://letsencrypt.org/documents/LE-SA-v1.2-November-15-2017.pdf
Do you agree to the above terms? [y|N]: y

Примітка, що register account with 'https://acme-v02.api.letsencrypt.org/directory'..
Generating ACME account key.
Registering ACME account.
Registration successful, account URL: 'https://acme-v02.api.letsencrypt.org/acme/acct/122167440'
Task OK

root@pve1:~# pvenode acme cert order
...
Status is 'valid', domain 'pve0.example.com' OK!
...
Order is ready, finalizing order valid!
...
Restarting pveproxy
Task OK
```

[Source](https://pve.proxmox.com/wiki/Certificate_Management#_switching_from_the_tt_span_class_monospaced_staging_span_tt_to_the_regular_acme_directory)

# ADD pam user

```bash
adduser test
pveum user list
pveum user add test@pam
pveum user list
pveum acl modify < acl path like / > --roles PVEAdmin --users test@pam
pveum user list
```

# HDD

## Removing the 'Local LVM'

```
root@pve0:~# lvremove /dev/pve/data
  Do you really want to remove and DISCARD активного логічного volume pve/data? [y/n]: y
  Logical volume "data" успішно вилучений
root@pve0:~# lvresize -l +100%FREE /dev/pve/root
  Size of logical volume pve/root changed from 18.25 GiB (4672 extents) to <65.99 GiB (16894 extents).
  Logical volume pve/root successfully resized.
root@pve0:~# resize2fs /dev/mapper/pve-root
  resize2fs 1.44.5 (15-Dec-2018)
  Filesystem at /dev/mapper/pve-root is mounted on /; on-line resizing required
  old_desc_blocks = 3, new_desc_blocks = 9
  Filesystem на /dev/mapper/pve-root is now 17299456 (4k) блоки long.
```

[Source](https://blog.jarmosz.uk/posts/removing-local-lvm-on-proxmox-5/)

## Add local Storage

[Source](https://multeam.ru/blog/132)

# OTHER

## Нагадування про підписку

При кожному вході в систему нам виводитиметься чудове повідомлення, що непогано було б купити техпідтримку. Щоб уникнути цієї радості, необхідно зробити таке:

[https://github.com/Jamesits/pve-fake-subscription/tree/v0.0.11](https://github.com/Jamesits/pve-fake-subscription/tree/v0.0.11)

```
wget https://github.com/Jamesits/pve-fake-subscription/releases/download/v0.0.11/pve-fake-subscription_0.0.11+git-1_all.deb
dpkg -i pve-fake-subscription_*.deb
pve-fake-subscription
```

### Старий варіант

Викликаємо на редагування файл */usr/share/pve-manager/ext4/pvemanagerlib.js*

І наводимо його до такого вигляду:
```java
root@proxmox:/# diff -Naur /usr/share/pve-manager/ext4/pvemanagerlib.js.original /usr/share/pve-manager/ext4/pvemanagerlib.js
--- /usr/share/pve-manager/ext4/pvemanagerlib.js.original 2013-08-20 08:07:54.000000000 +0100
+++ /usr/share/pve-manager/ext4/pvemanagerlib.js 2013-08-21 18:16:22.417007719 +0100
@@ -447,22 +447,7 @@
         success: function(response, opts) {
         var data = response.result.data;

- if (data.status !== 'Active') {
- Ext.Msg.show({
- title: 'No valid subscription',
- icon: Ext.Msg.WARNING,
- msg: PVE.Utils.noSubKeyHtml,
- buttons: Ext.Msg.OK,
- callback: function(btn) {
- if (btn !== 'ok') {
- return;
- }
- orig_cmd();
- }
- });
- } else {
- orig_cmd();
- }
+ orig_cmd();
          }
      });
      },
```

Від версії до версії рядки зміщуються, але як слід зробити за наведеним прикладом цілком зрозуміло.

# remove cluster

```
 systemctl stop pve-cluster corosync
 pmxcfs -l
 rm -r /etc/corosync/*
 rm /etc/pve/corosync.conf
 killall pmxcfs
 systemctl start pve-cluster
```

[Source](https://forum.proxmox.com/threads/proxmox-ve-6-removing-cluster-configuration.56259/)

[!!!habr Source!!!](https://habr.com/ua/post/180699/)

# Alter Themes

[https://lunar.computer/posts/themes-proxmox/](https://lunar.computer/posts/themes-proxmox/)

### Dark Theme

[https://computingforgeeks.com/customize-proxmox-ve-web-ui-with-dark-theme/](https://computingforgeeks.com/customize-proxmox-ve-web-ui-with-dark-theme/)

[https://github.com/Weilbyte/PVEDiscordDark](https://github.com/Weilbyte/PVEDiscordDark)

# Backup Script

[https://github.com/Mr-Method/proxmox-stuff](https://github.com/Mr-Method/proxmox-stuff)

```
cd /etc/cron.daily/
wget https://raw.githubusercontent.com/DerDanilo/proxmox-stuff/master/prox_config_backup.sh
chmod +x ./prox_config_backup.sh
mv -v prox_config_backup.sh prox_config_backup
```

modify script:
comment line with "description" at the end of file;
change DEFAULT_BACK_DIR destenation;

```
nano prox_config_backup
```

# Hyper-V to PVE

1. створюємо ВМ з максимально схожими параметрами з диском в форматі qcow2
1. заливаємо на хост PVE образ диску ВМ з Hyper-V в форматі vhdx
1. з консолі PVE перевіряємо образ на помилки **qemu-img check -r all Hyper-V_vm122_Disk0.vhdx**
1. з консолі PVE конвертуємо диск  **qemu-img convert -O qcow2 Hyper-V_vm122_Disk0.vhdx ./vm-122-disk-0.qcow2**
1. підміняємо диск ВМ з першого пункту щойно згенерованим, замінивши назву файлу як в оригіналі
1. запускаємо ВМ

# Посилання

[Proxmox. Полное руководство. 2е изд.](http://onreader.mdl.ru/MasteringProxmox.2ed/content/index.html)

[https://forum.proxmox.com/threads/proxmox-ve-6-removing-cluster-configuration.56259/](https://forum.proxmox.com/threads/proxmox-ve-6-removing-cluster-configuration.56259/)

[http://pyatilistnik.org/spisok-komand-hpssacli-dlya-rabotyi-s-raid-smart-array-p410i-na-esxi-5-5/](http://pyatilistnik.org/spisok-komand-hpssacli-dlya-rabotyi-s-raid-smart-array-p410i-na-esxi-5-5/)

[http://downloads.linux.hpe.com/SDR/project/mcp/](http://downloads.linux.hpe.com/SDR/project/mcp/)

[https://wiki.webko.net.ua/index.php?title=HP_ProLiant_G8#SNMP_OID_List_for_iLO4](https://wiki.webko.net.ua/index.php?title=HP_ProLiant_G8#SNMP_OID_List_for_iLO4)

[http://sysadm.pp.ua/linux/monitoring-systems/hpraid-monitoring.html](http://sysadm.pp.ua/linux/monitoring-systems/hpraid-monitoring.html)

[https://pve.proxmox.com/wiki/Disk_Health_Email_Alerts](https://pve.proxmox.com/wiki/Disk_Health_Email_Alerts)

fail2ban

[https://pve.proxmox.com/wiki/Fail2ban](https://pve.proxmox.com/wiki/Fail2ban)

for freebsd

[https://www.freebsd.org/cgi/man.cgi?query=virtio&sektion=4](https://www.freebsd.org/cgi/man.cgi?query=virtio&sektion=4)

open vSwitch

[http://vladimir-stupin.blogspot.com/2016/06/open-vswitch-debian.html](http://vladimir-stupin.blogspot.com/2016/06/open-vswitch-debian.html)

fix ssh batch

[https://www.symmcom.com/docs/how-tos/hypervisors/how-to-fix-host-key-verification-error-for-proxmox-node](https://www.symmcom.com/docs/how-tos/hypervisors/how-to-fix-host-key-verification-error-for-proxmox-node)

[https://soar.name/ru/pro/linux-memory-hotplug/](https://soar.name/ru/pro/linux-memory-hotplug/)

```
for f in `grep -Fl offline /sys/devices/system/memory/*/state`; do echo online > $f; done;
```

other

https://i12bretro.github.io/tutorials/
