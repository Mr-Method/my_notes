---
title: "HPE RAID Tools"
---

# HPE RAID Tools

## Конфігурація RAID HP через утиліту hpssacli, ssacli (оновлена ​​утиліта hpacucli)

__для утиліти ssacli команди ідентичні, замініть hpssacli на ssacli при наборі команд__

__Для конфігурації RAID HP smart array через утиліту hpssacli необхідно зробити наступні кроки:__

---

### Встановлення на Debian

`hpssacli` 2.10 з прямого deb на trixie не стане. Пакет тепер `ssacli`, команди ті самі.

```bash
apt install -y ca-certificates curl gnupg
install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://downloads.linux.hpe.com/SDR/hpePublicKey2048_key2.pub | gpg --dearmor -o /etc/apt/keyrings/hpe-mcp.gpg
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/hpe-mcp.gpg] https://downloads.linux.hpe.com/SDR/repo/mcp trixie/current non-free" > /etc/apt/sources.list.d/hpe-mcp.list
apt update
apt install -y ssacli
ssacli version
```

Далі в прикладах `hpssacli` міняй на `ssacli`.

---

### Налаштування масиву

- Нам необхідно дізнатися на якому слоті перебувати наш контролер командою

```
 hpssacli ctrl all show status

 Smart Array P400i in Slot 0 (sn: XXXXXXXXXXXXXX)
 Smart Array P700m in Slot 3 (sn: XXXXXXXXXXXXXX)
```

- Нам необхідно дізнатися які диски встановлені на Slot 3 командою

```
  hpssacli ctrl slot=3 pd all show

 Smart Array P700m in Slot 3
 unassigned
    physicaldrive 75:1:29 (port 75:box 1:bay 29, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:30 (port 75:box 1:bay 30, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:31 (port 75:box 1:bay 31, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:32 (port 75:box 1:bay 32, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:33 (port 75:box 1:bay 33, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:34 (port 75:box 1:bay 34, SAS, 1000.2 GB, OK)
```

- Ми маємо в наявності 6 дисків, створимо з них RAID 10 командою

```
 hpssacli ctrl slot=3 create type=ld drives=75:1:29,75:1:30,75:1:31,75:1:32,75:1:33,75:1:34 raid=1+ 0 stripesize=128
```

- Перевіряємо чи створився масив командою

```
 hpssacli ctrl slot=3 ld all show

 Smart Array P700m in Slot 3
 array A
 logicaldrive 1 (2.7 TB, RAID 1+0, OK)
```

## Додаткові команди hpacucli

### Видалення конфігурації масиву

```
 hpssacli ctrl slot=3 ld all delete
```

### Перевірка стану контролера та батареї

```
 hpssacli ctrl all show config detail | grep -E "(Controller Status|Battery/Capacitor Status)"
```

### Додавання дисків у spare для RAID масиву

```
 hpssacli ctrl slot=3 array A add spares=allunassigned
```

Перевіряємо, що spare додався

```
 hpssacli ctrl slot=3 pd all show
 Smart Array P700m in Slot 3

 array A
    physicaldrive 75:1:29 (port 75:box 1:bay 29, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:30 (port 75:box 1:bay 30, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:31 (port 75:box 1:bay 31, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:32 (port 75:box 1:bay 32, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:33 (port 75:box 1:bay 33, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:34 (port 75:box 1:bay 34, SAS, 1000.2 GB, OK)
    physicaldrive 75:1:35 (port 75:box 1:bay 35, SAS, 1000.2 GB, OK, spare)
```

---

### Зміна розміру страйпу (stripe)

Перевіряємо налаштування контролера

```
 hpssacli ctrl all show config detail
```

Змінюємо розмір страйпу (stripe)

```
 hpssacli ctrl slot=3 logicaldrive 1 modify stripesize=512
```

---

### Зміна кешу читання/запису (cacheratio read/write)

```
 hpssacli ctrl slot=3 modify cacheratio=25/75
```

 за замовчуванням 10/90

---

### Включити діод на диску

```
hpssacli ctrl slot=1 pd 1I:1:1 modify led=on
```

### Вимкнути діод на диску

```
hpssacli ctrl slot=1 pd 1I:1:1 modify led=off
```

### включення кеш контролера при використанні SSD у raid масиві

```
hpssacli ctrl slot=2 array A modify ssdsmartpath=disable
hpssacli ctrl slot=2 logicaldrive 1 modify arrayaccelerator=enable
```

### Створення RAID 1 масиву

```
hpssacli ctrl slot=0 create type=ld drives=2I:2:7,2I:2:8 raid=1
```
