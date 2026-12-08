# Проект «Защита сетевого периметра и методы криптографии»

| Папка | Содержимое |
|---|---|
| firewall/ | nftables.conf — правила МЭ R0–R5 с журналированием |
| pki/ | make_pki.sh — учебный УЦ и сертификат portal.test; out/ — ca.crt, portal.crt (ключи не включены, сгенерируйте заново) |
| nginx/ | portal.test.conf — HTTPS для ВМ веб-сервера |
| stand/ | up.sh / tests.sh / down.sh — стенд на netns Linux; protocol.txt появится после запуска tests.sh; tls_local_check.txt — проверка TLS на loopback |
| SignTool/ | Program.cs (.NET 8), run_tests.sh/.ps1, sigtool_ref.py — эталон для перекрёстной проверки |
| crypto/ | crypto_perimeter.py и run_output.txt |
| report/ | build_report.py собирает index.html (отчёт на 8 вкладок) из файлов проекта |

Запуск стенда: `sudo ./pki/make_pki.sh && sudo ./stand/up.sh && sudo ./stand/tests.sh`
C#: `cd SignTool && ./run_tests.sh` (нужен .NET 8 SDK).

Отчёт: `AUTHOR="Имя" GROUP="Группа" python3 report/build_report.py`
