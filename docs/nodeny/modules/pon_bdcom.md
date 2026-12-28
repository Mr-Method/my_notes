
## Pon::BDcom

Тестувався на:
- BDCOM(tm) EPON P3310B Software, Version 10.1.0B Build 39287
- BDCOM(tm) EPON P3310C Software, Version 10.1.0F Build 73588
- BDCOM(tm) EPON P3310D Software, Version 10.1.0F Build 73588 (up to) || ?74816
- BDCOM(tm) EPON P3608
- BDCOM(tm) GPON P3616-2TE Software, Version 10.1.0F Build 71203

Вміє:
- + Пошук ОНУ за ОЛТ та занесення її до БД білінгу
- + Моніторинг стану та згасання ОНУ
- + Отримання FDB таблиці ОЛТ та зіставлення з ОНУ (не працює з GPON)
Побажання:
- - Перезавантаження ОНУ
- - Вимкнення \ включення ОНУ (спец функція)
- - Моніторинг стану ОЛТ
- - Інформація про ПОН СФП

**Ченжлог:**
- 08.05.2020 фікс отримання ФДБ таблиці для BDCOM(tm) P3310C Software, Version 10.1.0F Build 69083
