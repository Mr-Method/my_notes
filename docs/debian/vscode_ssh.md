---
title: "VS Code SSH"
---

# VS Code SSH

Для нормальної роботи VS Code з підключенням по SSH до віддаленого каталогу розробки потрібно налаштувати доступ до віддаленого хосту від імені користувача root, sudo не підходить, оскільки постійно вимагає пароль, навіть якщо налаштовано sudo без паролю.

# На Windows

Нам потрібно згенерувати ключ для безпарольного доступу

```
win+r
```

```
powershell
```

```powershell
ssh-keygen -t rsa
```
На Debian 13 стоїть OpenSSH 10: DSA і підпис `ssh-rsa` (SHA-1) не приймаються. Свіжий ключ з `ssh-keygen -t rsa` іде як rsa-sha2, його пустить. Якщо старий ключ відбрикується — `ssh-keygen -t ed25519`.
На запит парольної фрази і на її підтвердження просто натикаємо ENTER

```powershell
Generating public/private rsa key pair.
Enter file in which to save the key (C:\Users\User/.ssh/id_rsa):
Enter passphrase (empty for no passphrase):
Enter same passphrase again:
Your identification has been saved in C:\Users\User/.ssh/id_rsa
Your public key has been saved in C:\Users\User/.ssh/id_rsa.pub
The key fingerprint is:
SHA256:6fDP*********************************cDlL8 User@User-DESKTOP
The key's randomart image is:
+---[RSA 3072]----+
|            .o.  |
| .           ..o.|
|o .   .     . +.+|
| + + =   . . o .o|
|o o B + S + .   .|
| . = + + + +   E |
|  o + . o B.     |
| . . o. .*.oo    |
|    .ooooo*+..   |
+----[SHA256]-----+
```

Виведемо в консоль згенерований ключ

```powershell
type $env:USERPROFILE\.ssh\id_rsa.pub
```

Весь вміст потрібно буде записати на віддаленому хості, тому не закриваємо це вікно, і переходимо до наступного кроку.

В каталозі `C:\Users\USERPROFILE\.ssh\` створимо файл конфігурації `config` з вмістом за шаблоном

```ini
Host example.com
  HostName example.com
  User root
  Port 22
  IdentityFile C:\Users\MyUser\.ssh\id_rsa
  ForwardAgent yes
  RequestTTY force
```

Для автоматизації можна скористатись наступним шаблоном
```powershell
$sshDir = Join-Path $env:USERPROFILE ".ssh"
$configFile = Join-Path $sshDir "config"

# створюємо каталог, якщо він ще не існує
if (-not (Test-Path $sshDir)) {
    New-Item -ItemType Directory -Path $sshDir | Out-Null
}

# вміст конфіга
$configContent = @"
Host example.com
  HostName example.com
  User root
  Port 22
  IdentityFile C:\Users\$env:USERNAME\.ssh\id_rsa
  ForwardAgent yes
  RequestTTY force

"@

# додаємо у кінець файлу (створюємо, якщо немає)
Add-Content -Path $configFile -Value $configContent -Encoding ASCII

# відкрити в Notepad
Start-Process notepad $configFile
# відредагуйте файл
```

Де вам потрібно змінити example.com на домен або іп вішого віддаленого хосту та C:\Users\MyUser\.ssh\id_rsa на справжню адресу до файлу ключа.


# На LINUX

Підключаємось до віддаленого хосту звичайним користувачем з паролем через SSH та переключаємось в режим sudo

```
sudo -s
```

Далі нам потрібно змінити налаштування SSH-сервера, щоб дозволити root користувачу підключатись файлом ключа до нашого хосту
```bash
tee /etc/ssh/sshd_config.d/root.conf<<EOF
PermitRootLogin prohibit-password
PasswordAuthentication yes
EOF
```

Взагалі то не рекомендується відкривати будь-який варіант віддаленого підключення під ROOT користувачем, краще обмежити файрволом перелік адрес для підключення по SSH, або взагалі, налаштувати VPN-сервер, тоді ви зможете підключатись до вашого віддаленого хосту як по локальній мережі.

Далі нампотрібно записати вміст вашого ключа id_rsa.pub згенерованого на Windows
```bash
echo "Вміст ключа id_rsa.pub" >> /root/.ssh/authorized_keys
```

перезапустити SSH-сервер
```bash
systemctl restart sshd
systemctl restart ssh
```

# У VS Code

Для початку потрібно встановити розширення "Remote - SSH"

Використовуючи Remote - SSH встановіть з'єднання з root@exaple.com

і нарешті, відкрийте каталог з вашим проєктом

користуйтесь :-)

надалі кожне підключення буде проходити автоматично.

інше

дуже великий ключ для ecdsa для старих систем
ssh-keygen -t ecdsa -b 521

для нових систем
ssh-keygen -t ed25519

перевірка ключа ed25519 на віддаленому хості
ssh -vvv -i ~/.ssh/id_ed25519 root@<ip_address/hostname>
