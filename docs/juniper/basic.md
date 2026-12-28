FIXME
Початкове налаштування Juniper

Обов'язково активуйте функцію керування абонентами (без цього аутентифікація не буде виконана і запити не будуть відправлятися в Радіус):

```
set chassis network-services enhanced-ip
set system services subscriber-management enable
set system configuration-database max-db-size 100М
commit
request system reboot
```

[https://ixnfo.com/en/configuring-juniper-mx-and-abills.html](https://ixnfo.com/en/configuring-juniper-mx-and-abills.html)
