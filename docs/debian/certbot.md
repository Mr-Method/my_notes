---
title: "CertBot Lets Encrypt"
---

# CertBot Let`s Encrypt

Щукаємо варіанти для встановлення:

```
apt search certbot
```

Встановимо certbot з плагіном для apache

```
apt install certbot python3-certbot-apache
```

## Спосіб 2: Через глобальний конфіг cli.ini

Цей метод застосовує правила і для оновлення наявних сертифікатів, і для випуску нових. `pre-hook` відкриває 80 до запиту в ACME, `post-hook` прибирає правило навіть якщо випуск не вдався.

`nft insert` ставить accept на початок ланцюга `inet filter input`, тому дірка працює і при `policy drop`. У `cli.ini` один `post-hook`: якщо тут лише nft, релоад apache/nginx вішай у цей самий рядок через `&&` або в `deploy-hook`.

Відкрийте або створіть `/etc/letsencrypt/cli.ini` і додайте:

```bash
cat <<EOF >> /etc/letsencrypt/cli.ini

pre-hook = nft insert rule inet filter input tcp dport 80 accept comment "certbot-acme"
post-hook = nft -a list chain inet filter input | awk '/certbot-acme/ {print $NF}' | xargs -r -n1 nft delete rule inet filter input handle
EOF
nano /etc/letsencrypt/cli.ini
```

Перевірка, що дірка відкривається і закривається:

```bash
certbot renew --dry-run
nft -a list chain inet filter input | grep certbot-acme || echo "правила certbot-acme немає"
```

Виконаємо запит на отримання сертифікату з використанням майстру

```
certbot --apache -d example.com -d sub.example.com
```

Або з використанням ключів для автозаповнення відповідей майстру

```
certbot --apache --agree-tos --redirect -m youremail@email.com -d example.com -d sub.example.com
```

Після успішного отримання сертифікату можна перевірити можливість його оновлення

```
certbot renew --dry-run
```

Для перегляду стану всіх ваших сертифікатів на даному сервері виконаємо:

```
certbot certificates
```

Або стан для конкретного домену

```
certbot certificates -d sub.example.com
```

Отримаємо такий вивід
```
Saving debug log to /var/log/letsencrypt/letsencrypt.log

- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
Found the following certs:
  Certificate Name: sub.example.com
    Serial Number: 477974251c015f65b___b4e118aeebf0
    Key Type: ECDSA
    Domains: sub.example.com
    Expiry Date: 2023-09-19 10:09:01+00:00 (VALID: 87 days)
    Certificate Path: /etc/letsencrypt/live/sub.example.com/fullchain.pem
    Private Key Path: /etc/letsencrypt/live/sub.example.com/privkey.pem
- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
```

Пакет `certbot` сам вмикає `certbot.timer` (двічі на добу).

# Додатково

```bash
cat <<EOF > /usr/local/bin/certbot-renew.sh
#!/bin/bash

certbot renew --apache
EOF
chmod +x /usr/local/bin/certbot-renew.sh
ln -sf /usr/local/bin/certbot-renew.sh /etc/cron.weekly/certbot-renew
```

[https://serverfault.com/questions/1062849/when-using-lets-encrypt-certbot-how-do-i-restart-reload-a-network-service-only](https://serverfault.com/questions/1062849/when-using-lets-encrypt-certbot-how-do-i-restart-reload-a-network-service-only)

[https://gist.github.com/dbirks/0b659a149cab038ef696fd8a6274c48b](https://gist.github.com/dbirks/0b659a149cab038ef696fd8a6274c48b)

```
  certbot renew -q --renew-hook "service apache2 reload" --post-hook "service nginx reload" >> /var/log/certbot-renew.log
```

[https://gist.github.com/mpolinowski/50b5d82f8b15842b3e2aa1dc4fa59483](https://gist.github.com/mpolinowski/50b5d82f8b15842b3e2aa1dc4fa59483)
