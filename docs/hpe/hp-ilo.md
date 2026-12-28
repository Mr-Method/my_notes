---
title: "Використання IP-KVM(HP-iLo) на серверах HP"
---

# Використання IP-KVM(HP-iLo) на серверах HP

На серверах HP надається доступ до консолі iLo для віддаленого керування виділеним сервером. Вона дає KVM over IP і можливість контролювати сервер. KVM також корисна для виявлення проблем із сервером, бо дозволяє зайти в меню завантаження і виправити помилки налаштування мережі.

Тільки з ключем консоль підтримує функцію virtual media, через яку можна встановити ОС, завантаживши образ мережею. Якщо ви орендуєте сервер HP, зверніться в підтримку через тікет-систему, щоб отримати доступ до консолі.

## Налаштування доступу до KVM

Після отримання IP-адреси для підключення до KVM від техпідтримки vps-server.ru потрібно додати користувача для входу. Для цього:

- Зайдіть на сервер по ssh
- Подивіться список користувачів ipmi (список може бути іншим):

```bash
# Отримання списку користувачів ipmi

ipmitool user list
ID  Name	     Callin  Link Auth	IPMI Msg   Channel Priv Limit
2   support          true    false      false      Unknown (0x00)
Get User Access command failed (channel 14, user 3): Unknown (0x32)
```

На цьому дампі видно, що в ipmi вже є користувач з ID=2 і ніком support, а використовуваний канал 14.

- Міняємо пароль користувачу ID 2:

```bash
# Зміна пароля користувача ipmi

ipmitool user set password 2 ZYEzIgTGnrW4lR
```

Хороші паролі завжди можна взяти тут
[https://vps-server.ru/pass](https://vps-server.ru/pass)

- За потреби можна перейменувати користувача ID 2 на username:

```bash
# Перейменовуємо user з ID=2:

ipmitool user set name 2 username
```

- Перевіряємо, звертаючи увагу, що channel=14:

```bash
# Отримуємо список користувачів

ipmitool user list
ID  Name	     Callin  Link Auth	IPMI Msg   Channel Priv Limit
2   username         true    false      false      Unknown (0x00)
Get User Access command failed (channel 14, user 3): Unknown (0x32)
```

- Все добре, але користувач не адміністратор, додамо права:

```bash
# Користувачу ID 2 в каналі 14 дозволяємо все і даємо привілеї адміністратора privilege=4
# Список привілеїв можна отримати командою ipmitool channel

ipmitool channel setaccess 14 2 callin=on ipmi=on link=on privilege=4
```

- Зміна в конфігуруванні прав користувачів.

```bash
ipmitool user priv         <user id> <privilege level> [<channel number>]
                     Privilege levels:
                      * 0x1 - Callback
                      * 0x2 - User
                      * 0x3 - Operator
                      * 0x4 - Administrator
                      * 0x5 - OEM Proprietary
                      * 0xF - No Access

ipmitool user priv 3 0x4 0x2

# Не забуваємо вмикати користувача:
ipmitool user enable 3
# Тепер і лістинг користувачів виконується інакше, треба вказувати канал
ipmitool user list 2

ID  Name	     Callin  Link Auth	IPMI Msg   Channel Priv Limit
1   Administrator    true    false      true       ADMINISTRATOR
2   sms26            true    false      true       ADMINISTRATOR
3   username         true    false      true       ADMINISTRATOR
4   empty4           true    false      false      NO ACCESS
5   empty5           true    false      false      NO ACCESS
6   empty6           true    false      false      NO ACCESS
7   empty7           true    false      false      NO ACCESS
8   empty8           true    false      false      NO ACCESS
9   empty9           true    false      false      NO ACCESS
10  empty10          true    false      false      NO ACCESS
11  empty11          true    false      false      NO ACCESS
12  empty12          true    false      false      NO ACCESS
```

- Перевіряємо ще раз, бачимо, що все вийшло:

```bash
# На дампі видно, що username отримав права ADMINISTRATOR

ipmitool user list
ID  Name	     Callin  Link Auth	IPMI Msg   Channel Priv Limit
1                    true    true       true       ADMINISTRATOR
2   username         true    true       true       ADMINISTRATOR
Get User Access command failed (channel 14, user 3): Unknown (0x32)
```

Налаштування прав доступу до ip-kvm завершено. Можна підключатися до web-інтерфейсу kvm з логіном username і паролем.

- Якщо виникли проблеми з підключенням до веб-інтерфейсу панелі, інколи потрібне перезавантаження карти ipmi, використайте команду:

```bash
# Перезавантаження карти ipmi

ipmitool mc reset cold
```

## Виявилося, що в нього є і SSH

- Раптово з'ясувалося, що в iLO є ще й SSH-доступ. Щоб оновити прошивку до однієї з останніх, з HTML 5 на борту, діємо так:

```bash
# Заходимо по SSH на сервер
ssh -oKexAlgorithms=+diffie-hellman-group1-sha1 -c aes256-cbc administrator@10.3.34.34

# Отримуємо доступ до дуже кривого CLI. Працюємо через нього, іншого шляху немає

# ну і як потрапив на ssh то:
</>hpiLO-> load /map1/firmware1 -source http://188.138.9.117/ilo4_278.bin
```

## Отримання trial-ключа для доступу до HP iLo

- Зареєструватися і отримати trial-ключ на 60 діб можна за [посиланням](https://www.hpe.com/us/en/resources/integrated-systems/ilo-advanced-trial.html)
- Деякі безкоштовні ключі 34RQQ-6D5R4-G8NW3-LBMG6-MLJXR  325WC-J9QJ7-495NG-CP7WZ-7GJMM
