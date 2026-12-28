
## Видалення кластера ProxMox

Іноді треба видалити створений кластер Proxmox і зібрати новий. У мережі є інструкції, але вони не годяться: після видалення кластер не працює, старі ноди висять сірими (неактивними), і зібрати новий кластер неможливо.

```bash
  rm -fr /etc/pve/nodes/*
  systemctl stop pve-cluster
  systemctl stop corosync
```

```bash
  pmxcfs -l
```

```bash
  rm /etc/pve/corosync.conf
  rm -r /etc/corosync/*
```

```bash
  killall pmxcfs
```

```
pmxcfs: no process found
```

```bash
  rm -fr /etc/pve/nodes
```
```bash
  systemctl start corosync
  systemctl start pve-cluster
```

```bash
  service pveproxy restart
```
