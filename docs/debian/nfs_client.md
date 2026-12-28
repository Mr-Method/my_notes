---
title: "NFS Share"
---

# NFS Share

## Client

```
apt install nfs-common
mkdir -p /nfs/dir/
showmount --exports nfs-server-ip-or-host
mount nfs-server-ip-or-host:/volume1/dir/ /nfs/dir/
nano /etc/fstab
  nfs-server-ip-or-host:/volume1/dir/ /nfs/dir/ nfs auto,nofail,noatime,nolock,intr,tcp,actimeo=1800 0 0
```
