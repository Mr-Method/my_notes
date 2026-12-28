
## Apache 2.4

Встановлення Apache
```bash
apt-get install -yq apache2
```

Включаємо потрібні нам модулі для апача:
```bash
sudo a2enmod ssl
sudo a2enmod rewrite
sudo a2enmod suexec
sudo a2enmod include
```

Застосовуємо зміни
```bash
systemctl restart apache2
systemctl status apache2
```

(1) Для включення https дивись [certbot](certbot.md)
