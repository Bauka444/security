#!/usr/bin/env python3
"""Собирает report/index.html из реальных файлов проекта.
Автор/группа:  AUTHOR="Фамилия Имя" GROUP="XX-XXX" python3 report/build_report.py
Если есть stand/protocol.txt (вывод tests.sh), он включается в отчёт."""
import html, os, re
R = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(R)
rd = lambda p: open(os.path.join(P, p), encoding="utf-8").read()
e = html.escape
AUTHOR = os.environ.get("AUTHOR", "Фамилия Имя"); GROUP = os.environ.get("GROUP", "Группа")
DATE = os.environ.get("DATE", "08.12.2026")
orig = open(os.path.join(R, "_shell.html"), encoding="utf-8").read()   # CSS и JS отчёта
head = orig[:orig.index("<header>")]; script = orig[orig.rindex("<script>"):]
proto = os.path.join(P, "stand/protocol.txt"); has_stand = os.path.exists(proto)
PEND = '<td class="no">не выполнено — запустите stand/tests.sh</td>'

def pre(t, i=None, btn=None):
    b = f'<button class="copy" data-c="{i}">Копировать</button>' if i else ""
    return f'{b}<pre{f" id={chr(34)}{i}{chr(34)}" if i else ""}>{e(t)}</pre>'

ref = rd("SignTool/ref_protocol.txt"); cry = rd("crypto/run_output.txt"); tls = rd("stand/tls_local_check.txt")
s1 = f'''<section class="page band" id="stend" data-t="1. Стенд"><div class="wrap">
<h2>Межсетевой экран решает, кто достучится; TLS — с кем говорим; подпись — чей это файл</h2>
<p>Цель: организовать доступ к порталу <code>portal.test</code> и показать на опыте, что сетевые и криптографические механизмы закрывают разные угрозы.</p>
<div class="fig"><svg viewBox="0 0 960 360" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Схема стенда">
<defs><style>.n{{fill:var(--code);stroke:var(--ink);stroke-width:1.5}}.t{{fill:var(--ink);font:700 15px 'Red Hat Display',sans-serif}}.s{{fill:var(--mut);font:13px 'Red Hat Mono',monospace}}.zone{{fill:none;stroke:var(--line);stroke-width:2;stroke-dasharray:6 5}}.z{{fill:var(--mut);font:600 13px 'Red Hat Text',sans-serif}}.a{{stroke-width:3;fill:none}}</style></defs>
<rect class="zone" x="10" y="20" width="230" height="320" rx="12"/><text class="z" x="24" y="42">Внешняя сеть 203.0.113.0/24</text>
<rect class="zone" x="700" y="20" width="250" height="140" rx="12"/><text class="z" x="714" y="42">DMZ 172.16.10.0/24</text>
<rect class="zone" x="700" y="180" width="250" height="160" rx="12"/><text class="z" x="714" y="202">Внутренняя сеть 10.10.10.0/24</text>
<rect class="n" x="30" y="140" width="190" height="70" rx="8"/><text class="t" x="44" y="168">Внешний клиент</text><text class="s" x="44" y="192">203.0.113.10</text>
<rect x="370" y="110" width="200" height="130" rx="10" fill="var(--band)"/><text x="388" y="142" fill="#fff" style="font:700 16px 'Red Hat Display'">Межсетевой экран</text><text x="388" y="166" fill="#c4cde6" style="font:13px 'Red Hat Mono'">nftables, policy drop</text><text x="388" y="190" fill="#c4cde6" style="font:13px 'Red Hat Mono'">ext0 · dmz0 · lan0</text>
<rect class="n" x="720" y="60" width="210" height="80" rx="8"/><text class="t" x="734" y="88">Веб-сервер portal.test</text><text class="s" x="734" y="112">172.16.10.10 · 443, 80</text>
<rect class="n" x="720" y="220" width="210" height="50" rx="8"/><text class="t" x="734" y="242">Рабочая станция</text><text class="s" x="734" y="261">10.10.10.20</text>
<rect class="n" x="720" y="280" width="210" height="50" rx="8"/><text class="t" x="734" y="302">Учебный сервис</text><text class="s" x="734" y="321">10.10.10.30:8080</text>
<path class="a" d="M220 165 L370 140" stroke="var(--ok)"/><path class="a" d="M570 130 L720 95" stroke="var(--ok)"/><text x="250" y="138" fill="var(--ok)" style="font:700 13px 'Red Hat Text'">443 разрешён</text>
<path class="a" d="M220 190 L370 215" stroke="var(--no)" stroke-dasharray="7 5"/><text x="246" y="232" fill="var(--no)" style="font:700 13px 'Red Hat Text'">80 и LAN: запрет</text>
<path class="a" d="M570 215 L720 245" stroke="var(--ok)"/><text x="590" y="258" fill="var(--ok)" style="font:700 13px 'Red Hat Text'">LAN→DMZ 443</text>
<path class="a" d="M820 140 L820 220" stroke="var(--no)" stroke-dasharray="7 5"/><text x="828" y="175" fill="var(--no)" style="font:700 13px 'Red Hat Text'">DMZ→LAN: запрет</text>
</svg></div>
<div class="grid">
<div class="card"><h3 style="margin-top:0">Реализация стенда</h3><p>Каждый узел — отдельное сетевое пространство имён Linux со своим стеком TCP/IP: <code>client</code>, <code>fw</code>, <code>web</code>, <code>ws</code>, <code>intsrv</code> и коммутатор <code>lansw</code> (мост). Узлы соединены парами veth. Это функциональный аналог четырёх ВМ: правила nftables и журнал работают так же.</p></div>
<div class="card"><h3 style="margin-top:0">Исследовательский вопрос</h3><p><b>МЭ</b> — доступность: какие сегменты и порты достижимы. <b>TLS</b> — подлинность сервера, конфиденциальность и целостность канала на время сеанса. <b>Подпись</b> — целостность и происхождение самого файла независимо от канала и времени.</p></div>
</div></div></section>'''

rules = [("R1","Внешний клиент (ext0)","Веб-сервер DMZ 172.16.10.10","HTTPS, TCP 443","ok","Разрешить","—"),
("R2","Внешний клиент","Веб-сервер DMZ","HTTP, TCP 80","no","Запретить","FW-DENY R2"),
("R3","Внешний клиент","Внутренняя сеть (lan0)","Любые новые","no","Запретить","FW-DENY R3"),
("R4","Рабочая станция (lan0)","Веб-сервер DMZ","HTTPS, TCP 443","ok","Разрешить","—"),
("R5","Веб-сервер DMZ","Внутренняя сеть","Любые новые","no","Запретить","FW-DENY R5"),
("R0","Остальные межсегментные","—","Новые соединения","no","Запретить","FW-DENY R0"),
("—","Ответный трафик","—","ct state established,related","ok","Пропустить","—")]
rows = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td class="{k}">{v}</td><td>{j}</td></tr>' for a,b,c,d,k,v,j in rules)
fwlog = ""
if has_stand:
    t = open(proto, encoding="utf-8").read()
    m = re.findall(r"^.*FW-DENY.*$", t, re.M)
    fwlog = f'<h3>Журнал межсетевого экрана</h3>{pre(chr(10).join(m))}'
else:
    fwlog = '<div class="note">Журнал блокировок и счётчики правил появятся после запуска <code>sudo ./stand/tests.sh | tee stand/protocol.txt</code> и повторной сборки отчёта (<code>python3 report/build_report.py</code>). Среда, в которой собран проект, не содержит nftables, поэтому МЭ в ней не запускался.</div>'
s2 = f'''<section class="page band" id="firewall" data-t="2. Межсетевой экран"><div class="wrap">
<h2>Политика доступа: пять правил и запрет по умолчанию</h2>
<div class="scroll"><table class="stack"><thead><tr><th>№</th><th>Источник</th><th>Назначение</th><th>Сервис</th><th>Решение</th><th>Журнал</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Правила стоят до политики <code>drop</code> цепочки <code>forward</code>; запреты R2, R3, R5 пишутся в журнал отдельными префиксами, чтобы каждую блокировку можно было отнести к правилу.</p>
{fwlog}
<h3>Конфигурация nftables</h3>{pre(rd("firewall/nftables.conf"),"nft")}
</div></section>'''

s3 = f'''<section class="page band" id="tls" data-t="3. HTTPS и TLS"><div class="wrap">
<h2>Сертификат portal.test признан только после доверия к учебному УЦ</h2>
<div class="note">Ниже — реальный прогон на loopback (сервер <code>stand/web_server.py</code> с сертификатом из <code>pki/out</code>, клиент curl/openssl) без сетевого стенда. Он показывает именно работу TLS и цепочки доверия; блокировки межсетевого экрана здесь не проверяются.</div>
{pre(tls)}
<h3>Как проверка сертификата подтверждает подлинность сервера</h3>
<ol><li>Сервер присылает сертификат: открытый ключ, имя <code>DNS:portal.test</code>, срок, назначение <code>serverAuth</code>, подпись УЦ.</li>
<li>Клиент строит цепочку до корня в своём хранилище и проверяет подпись УЦ, срок и назначение. Без корня учебного УЦ цепочка обрывается — ошибка №5.</li>
<li>Клиент сверяет запрошенное имя с SAN; по IP-адресу проверка не проходит.</li>
<li>В TLS 1.3 сервер подписывает транскрипт рукопожатия закрытым ключом (CertificateVerify, здесь RSA-PSS) — это доказывает владение ключом из сертификата.</li></ol>
<p><b>Что даёт TLS:</b> конфиденциальность (AES-256-GCM), целостность каждой записи (AEAD), аутентификацию сервера, прямую секретность (ECDHE). Файл после окончания сеанса TLS не защищает и автора не подтверждает.</p>
<h3>Выпуск сертификата (pki/make_pki.sh)</h3>{pre(rd("pki/make_pki.sh"),"pki")}
<h3>Конфигурация Nginx для ВМ веб-сервера</h3>{pre(rd("nginx/portal.test.conf"),"ngx")}
<p style="color:var(--mut);font-size:14px">На стенде портал обслуживает Python-сервер с тем же поведением, что и конфигурация Nginx; соответствие <code>portal.test → 172.16.10.10</code> задаётся записью в <code>/etc/hosts</code> клиента.</p>
</div></section>'''

s4 = f'''<section class="page band" id="signature" data-t="4. Подпись на C#"><div class="wrap">
<h2>SignTool: RSA-PSS с SHA-256 для отдельного файла подписи</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Операция</th><th>Входные данные</th><th>Результат</th><th>Код</th></tr></thead><tbody>
<tr><td>Подписание</td><td>doc.txt + закрытый ключ автора</td><td>doc.txt.sig, 384 байта</td><td>0</td></tr>
<tr><td>Проверка</td><td>doc.txt, подпись, открытый ключ автора</td><td class="ok">Подпись действительна</td><td>0</td></tr>
<tr><td>После изменения</td><td>«1000» → «9000» (1 байт)</td><td class="no">Недействительна</td><td>1</td></tr>
<tr><td>Другой ключ</td><td>Исходные файл и подпись, чужой открытый ключ</td><td class="no">Недействительна</td><td>1</td></tr>
<tr><td>Доп.</td><td>Вместо открытого передан закрытый ключ</td><td>Отказ: проверяющему нужен только открытый</td><td>2</td></tr></tbody></table></div>
<div class="note">Таблица и вывод ниже получены эталонной реализацией <code>sigtool_ref.py</code> (те же команды и форматы: PKCS#8/SPKI PEM, PSS с MGF1-SHA-256 и солью 32 байта, как <code>RSASignaturePadding.Pss</code> в .NET). В среде сборки нет .NET SDK, поэтому <code>Program.cs</code> здесь не компилировался: запустите <code>SignTool/run_tests.sh</code> и подставьте его вывод.</div>
<h3>Зачем подпись, если есть SHA-256</h3>
<p>Хеш вычислить может кто угодно: злоумышленник подменит и файл, и опубликованный хеш. Подпись привязывает файл к владельцу закрытого ключа, а проверка требует доверенный открытый ключ.</p>
<h3>Program.cs</h3>{pre(rd("SignTool/Program.cs"),"cs")}
<h3>Вывод эталонной реализации</h3>{pre(ref)}
</div></section>'''

def bar(l, v, w, acc=False): return f'<div class="bar"><span>{l}</span><i style="width:{w}%{";background:var(--acc)" if acc else ""}"></i><b>{v}</b></div>'
s5 = f'''<section class="page band" id="crypto" data-t="5. Криптография"><div class="wrap">
<h2>Гибридная схема AES-GCM + RSA-OAEP: 10 из 10 проверок</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Метод</th><th>Что даёт</th><th>Проверка</th><th>Итог</th></tr></thead><tbody>
<tr><td>RSA-OAEP SHA-256</td><td>Доставка одноразового ключа AES</td><td>Ключ восстановлен закрытым ключом получателя</td><td class="ok">OK</td></tr>
<tr><td>AES-256-GCM</td><td>Конфиденциальность + целостность, включая AAD</td><td>Отчёт восстановлен; изменённый бит и подмена gateway-01→02 дают InvalidTag</td><td class="ok">OK ×3</td></tr>
<tr><td>SHA-256</td><td>Целостность при доверенном эталоне</td><td>Вектор «abc» совпал; allowed→denied меняет хеш</td><td class="ok">OK ×2</td></tr>
<tr><td>HMAC-SHA-256</td><td>Целостность и подлинность при общем секрете</td><td>Исходное принято, изменённое отклонено</td><td class="ok">OK ×2</td></tr>
<tr><td>RSA-PSS SHA-256</td><td>Происхождение и целостность по открытому ключу</td><td>Подпись подтверждена; изменённый отчёт — InvalidSignature</td><td class="ok">OK ×2</td></tr></tbody></table></div>
<style>.bars{{display:grid;gap:8px;margin:18px 0}}.bar{{display:grid;grid-template-columns:12em 1fr 4.5em;gap:10px;align-items:center}}.bar i{{display:block;height:18px;background:var(--band);border-radius:3px}}.bar b{{text-align:right;font-variant-numeric:tabular-nums}}</style>
<h3>Размеры, байт</h3><div class="bars">{bar("Отчёт",26,6.8)}{bar("Nonce",12,3.1)}{bar("Шифртекст + тег",42,10.9,True)}{bar("Ключ AES в RSA-OAEP",384,100)}{bar("Подпись RSA-PSS",384,100)}</div>
<p>Шифртекст длиннее отчёта ровно на 16 байт тега GCM. Обёртка ключа и подпись по 384 байта — размер модуля RSA-3072, он не зависит от длины сообщения.</p>
{pre(cry)}</div></section>'''

exp = [("1","Клиент открывает https://portal.test после установки корня","Без предупреждения"),
("2","Клиент → веб-сервер TCP 80","Блокируется (FW-DENY R2)"),
("3","Клиент → работающий сервис LAN 10.10.10.30:8080","Блокируется (FW-DENY R3)"),
("4","Веб-сервер DMZ → тот же сервис LAN","Блокируется (FW-DENY R5)"),
("5","Клиент до установки корня УЦ","Ошибка проверки сертификата")]
trs = "".join(f'<tr><td>{n}</td><td>{s}</td><td>{x}</td>{PEND if not has_stand else "<td>см. полный вывод ниже</td>"}</tr>' for n,s,x in exp)
trs += '<tr><td>6</td><td>Исходный файл, подпись, доверенный ключ</td><td>Действительна</td><td class="ok">Действительна, код 0</td></tr><tr><td>7</td><td>Изменённый файл, исходная подпись</td><td>Недействительна</td><td class="no">Недействительна, код 1</td></tr><tr><td>8</td><td>Исходный файл, другой открытый ключ</td><td>Недействительна</td><td class="no">Недействительна, код 1</td></tr>'
full = f'<h3>Полный вывод tests.sh</h3>{pre(open(proto,encoding="utf-8").read())}' if has_stand else ""
s6 = f'''<section class="page band" id="protocol" data-t="6. Протокол проверок"><div class="wrap">
<h2>Протокол: 8 сценариев</h2>
<p>Перед проверками блокировок tests.sh убеждается, что учебный сервис доступен из своего сегмента, а веб-сервер слушает порт 80 локально: значит, блокировки — работа МЭ, а не выключенные службы. Строки 6–8 — вывод эталонной реализации SignTool; сценарии 1 и 5 дополнительно подтверждены на loopback (вкладка 3).</p>
<div class="scroll"><table class="stack"><thead><tr><th>№</th><th>Сценарий</th><th>Ожидаемый результат</th><th>Фактический результат</th></tr></thead><tbody>{trs}</tbody></table></div>
{full}</div></section>'''

s7 = '''<section class="page band" id="run" data-t="7. Запуск"><div class="wrap"><h2>Инструкция запуска</h2><div class="grid">
<div class="card"><h3 style="margin-top:0">Стенд на Linux (root)</h3><pre>sudo ./pki/make_pki.sh
sudo ./stand/up.sh
sudo ./stand/tests.sh | tee stand/protocol.txt
sudo ./stand/down.sh
AUTHOR="Имя" GROUP="Группа" python3 report/build_report.py</pre><p>Нужны nft, openssl, curl, python3, util-linux.</p></div>
<div class="card"><h3 style="margin-top:0">Стенд на ВМ</h3><ol><li>4 ВМ: клиент, МЭ с тремя адаптерами (ext/dmz/lan), веб-сервер, рабочая станция.</li><li>Адреса и маршруты — по схеме на вкладке 1.</li><li>Применить <code>firewall/nftables.conf</code>, включить <code>ip_forward</code>.</li><li>Nginx — по <code>nginx/portal.test.conf</code>; <code>portal.test</code> прописать в hosts клиента.</li></ol></div>
<div class="card"><h3 style="margin-top:0">Программа на C#</h3><pre>cd SignTool
./run_tests.sh   # или .\\run_tests.ps1</pre><p>Нужен .NET 8 SDK. Коды выхода: 0 — действительна, 1 — недействительна, 2 — ошибка.</p></div>
<div class="card"><h3 style="margin-top:0">Криптография</h3><pre>pip install cryptography
python crypto/crypto_perimeter.py</pre></div></div></div></section>'''

s8 = '''<section class="page band" id="conclusion" data-t="8. Заключение"><div class="wrap"><h2>Заключение</h2><div class="grid">
<div class="card"><h3 style="margin-top:0">Что блокирует МЭ</h3><ul><li>Внешний клиент → веб-сервер, TCP 80 (R2).</li><li>Внешний клиент → сеть LAN (R3).</li><li>Веб-сервер DMZ → LAN (R5).</li><li>Всё остальное межсегментное (R0).</li></ul></div>
<div class="card"><h3 style="margin-top:0">Подлинность веб-сервера</h3><p>Сертификат принят только после добавления корня УЦ в доверенное хранилище и только для имени из SAN. Один лишь запуск порта 443 ничего не доказывает.</p></div>
<div class="card"><h3 style="margin-top:0">Когда подпись недействительна</h3><p>При изменении одного символа документа и при проверке чужим открытым ключом.</p></div></div>
<h3>Вопросы для защиты</h3>
<style>details{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:8px 0}summary{cursor:pointer;font-weight:700;min-height:28px}</style>
<details open><summary>1. Почему «разрешить TCP 443» не подтверждает подлинность сервера?</summary><p>Правило смотрит на адрес и порт, а не на то, кто отвечает. Подлинность даёт сертификат с цепочкой до доверенного корня.</p></details>
<details><summary>2. Зачем запрет DMZ → LAN, если есть HTTPS?</summary><p>HTTPS защищает канал, а не сервер. Если публичный сервер взломан, запрет не даёт атаке пойти во внутреннюю сеть.</p></details>
<details><summary>3. Почему подпись файла действует после окончания сеанса TLS?</summary><p>Ключи сеанса эфемерны, а подпись вычислена над содержимым файла и хранится отдельно — её можно проверить в любой момент.</p></details>
<details><summary>4. Что, если подменён открытый ключ автора?</summary><p>Злоумышленник подпишет изменённый документ своим ключом, и проверка покажет «действительна». Поэтому отпечаток ключа сверяют по доверенному каналу.</p></details>
</div></section>'''

hdr = f'''<header><div class="wrap"><h1>Защита сетевого периметра и методы криптографии</h1>
<p>Основы информационной безопасности · командный проект · отчёт от {DATE}</p>
<p style="color:#fff">Выполнил: {e(AUTHOR)} · Группа: {e(GROUP)}</p></div>
<nav id="nav" aria-label="Страницы отчёта"></nav></header>'''
out = head + hdr + "\n" + "\n".join([s1,s2,s3,s4,s5,s6,s7,s8]) + "\n" + script
open(os.path.join(R, "index.html"), "w", encoding="utf-8").write(out)
print("report/index.html", len(out), "байт")
