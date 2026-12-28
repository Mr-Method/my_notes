---
title: "HDD Resize"
---

# HDD Resize

```
 53  sudo su
 54  apt install parted
 55  fdisk -l /dev/sda
 resize vm hdd +1GB
 60  echo '1' > /sys/class/scsi_disk/2\:0\:0\:0/device/rescan
 61  fdisk -l /dev/sda
 62  parted
     parted /dev/sda resizepart 1 -1 #add all free space
 63   fdisk -l /dev/sda
 64  partprobe -s
 65  pvresize /dev/sda1
 66  pvdisplay
 67  vgdisplay
 68  lvdisplay
 69  lvextend -l +100%FREE /dev/deb/vg_root
 70  lvdisplay
 71  resize2fs /dev/deb/vg_root
 72  df -h
```
