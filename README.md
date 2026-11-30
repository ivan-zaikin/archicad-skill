# archicad-skill

Плагин для Claude и скилл для Codex и DeepSeek Harness. По данным открытого
проекта **Archicad 25** считает площади и объёмы, составляет экспликации
помещений, ведомости отделки, спецификации окон/дверей, квартирографию, ТЭП
и другие документы по ГОСТ 21.501 и СП 54.13330.

---

## Установка для Claude (пошагово)

### Шаг 1. Установить Git и открыть терминал

Claude Code требует Git. Перейдите на [git-scm.com/downloads/win](https://git-scm.com/downloads/win) и скачайте установщик. Запустите, везде нажимайте «Next».

После установки нажмите **Пуск**, найдите **PowerShell**,
кликните **правой кнопкой** → **«Запустить от имени администратора»**.

### Шаг 2. Установить Python

1. Перейдите на [python.org/downloads](https://www.python.org/downloads/) и скачайте последнюю версию
2. Запустите установщик
3. **Обязательно** поставьте галочку **«Add Python to PATH»** на первом экране
4. Нажмите «Install Now»

Проверка в терминале:
```
python --version
```
Должно появиться что-то вроде `Python 3.12.4`.

### Шаг 3. Установить Node.js

Нужен для установки Claude Code CLI.

1. Перейдите на [nodejs.org](https://nodejs.org/) и скачайте версию **LTS**
2. Запустите установщик, везде нажимайте «Next»

Проверка:
```
node --version
```

### Шаг 4. Установить Claude Code CLI

Сначала разрешите запуск скриптов (один раз, нужен админ):
```
Set-ExecutionPolicy RemoteSigned
```
На вопрос ответьте `Y` и нажмите **Enter**.

Затем установите Claude Code:
```
npm install -g @anthropic-ai/claude-code
```

Затем запустите и войдите в аккаунт:
```
claude
```

Следуйте инструкциям на экране — откроется браузер для авторизации через Anthropic.

### Шаг 5. Установить Claude Desktop

1. Перейдите на [claude.ai/download](https://claude.ai/download) и скачайте приложение для Windows
2. Установите и войдите в аккаунт

Claude Desktop — основной интерфейс для общения с Claude.

### Шаг 6. Установить плагин

Откройте PowerShell от имени администратора (Пуск → PowerShell → правая кнопка → «Запустить от имени администратора»). Запустите Claude Code:
```
claude
```

Затем выполните две команды прямо в чате:
```
/plugin marketplace add ivan-zaikin/archicad-skill
/plugin install archicad-skill@archicad-skill
```

### Шаг 7 (необязательно). Аддон Tapir для Archicad

Встроенный API Archicad 25 умеет в основном только читать данные. Бесплатный
аддон **Tapir** добавляет к нему более 200 команд: полигоны зон (точная
площадь, а не прямоугольник вокруг зоны), список этажей с именами, выделенные
в Archicad элементы, координаты стен и хост-стены проёмов, IFC-свойства.
Ставится на Archicad 25 — обновлять сам Archicad не нужно. Часть команд
(границы зон, подсветка, Design Options, Keynotes, MEP) требует Archicad 27–29
и на 25-й честно отвечает «requires Archicad N or newer».

1. Скачайте файл аддона для Archicad 25 (Windows):
   **[TapirAddOn_AC25_Win.apx](https://github.com/ENZYME-APD/tapir-archicad-automation/releases/latest/download/TapirAddOn_AC25_Win.apx)**
   Для Archicad 26–29 и для macOS — [таблица со всеми ссылками](https://github.com/ENZYME-APD/tapir-archicad-automation#archicad-add-on).
2. Положите файл в постоянную папку, например `C:\Archicad-AddOns\`.
   Archicad запоминает путь к файлу: если потом удалить или перенести его,
   аддон перестанет загружаться. Папка «Загрузки» для этого не годится.
3. Запустите Archicad и откройте **Параметры → Менеджер Дополнений**
   (в английской версии — *Options → Add-On Manager*).
4. Перейдите на вкладку **«Правка списка доступных Дополнений»**
   (*Edit List of Available Add-Ons*) и нажмите кнопку **«Добавить»** (*Add*).
5. Укажите скачанный файл `.apx` и нажмите **OK**.
6. Перезапустите Archicad.

**Проверка.** При запущенном Archicad с открытым проектом выполните в
PowerShell:

```
curl.exe -s -X POST http://127.0.0.1:19723 -H "Content-Type: application/json" -d '{"command":"API.IsAddOnCommandAvailable","parameters":{"addOnCommandId":{"commandNamespace":"TapirCommand","commandName":"GetAddOnVersion"}}}'
```

Ответ `{"succeeded":true,"result":{"available":true}}` означает, что аддон
установлен и отвечает. Можно и проще — спросить в чате: **«проверь, установлен ли аддон
Tapir»**.

> Команды Tapir вызываются через `API.ExecuteAddOnCommand` с
> `commandNamespace: "TapirCommand"`. Полный список —
> [в документации Tapir](https://enzyme-apd.github.io/tapir-archicad-automation/archicad-addon/).
> Скилл сам определяет, установлен ли Tapir (`ac.py tapir-check`), и при его
> наличии берёт площади зон из полигонов, этажи — из настроек проекта, а
> «посчитай по выделенному» работает напрямую. Без аддона всё продолжает
> работать по-старому.

---

## Установка для Codex (OpenAI)

Скилл работает и в [Codex](https://developers.openai.com/codex) — агенте от
OpenAI. Codex понимает тот же формат `SKILL.md` и ищет скиллы в папке
`%USERPROFILE%\.agents\skills`. Claude Code при этом ставить не нужно.

### Шаг 1. Git, Python, Node.js

Выполните шаги 1–3 из инструкции для Claude выше: установите Git, Python
(с галочкой «Add Python to PATH») и Node.js LTS.

### Шаг 2. Установить Codex CLI

В PowerShell от имени администратора разрешите запуск скриптов (один раз):
```
Set-ExecutionPolicy RemoteSigned
```
Затем установите Codex:
```
npm install -g @openai/codex
```
Запустите и войдите через аккаунт ChatGPT:
```
codex
```

### Шаг 3. Установить скилл

В обычном PowerShell (не от администратора) скачайте репозиторий в
постоянную папку:
```
git clone https://github.com/ivan-zaikin/archicad-skill.git "$HOME\archicad-skill"
```
Подключите скилл к Codex ссылкой на папку (права администратора не нужны):
```
New-Item -ItemType Directory -Force "$HOME\.agents\skills"
```
```
New-Item -ItemType Junction -Path "$HOME\.agents\skills\archicad" -Target "$HOME\archicad-skill\skills\archicad"
```
Перезапустите Codex. Проверка — в чате Codex введите `$`: в появившемся
списке скиллов должен быть **archicad**.

> Папку `archicad-skill` не удаляйте и не переносите — Codex читает скилл
> прямо из неё.

### Шаг 4 (необязательно). Аддон Tapir

То же, что шаг 7 для Claude выше — аддон ставится в Archicad и одинаково
работает с обоими агентами.

### Использование в Codex

1. Запустите Archicad 25 и откройте проект
2. В PowerShell перейдите в рабочую папку (туда Codex будет сохранять
   ведомости) и запустите `codex`
3. Напишите, например: **«сделай экспликацию помещений»**. Codex выберет
   скилл сам; если нет — укажите явно: **«$archicad посчитай объём бетона»**

Codex по умолчанию спрашивает разрешение на запуск команд и сетевые запросы —
соглашайтесь на вызовы `python ...ac.py`: они обращаются только к Archicad
на `127.0.0.1:19723`.

### Обновление в Codex

```
git -C "$HOME\archicad-skill" pull
```
После этого перезапустите Codex.

---

## Установка для DeepSeek Harness (Windows)

### Шаг 1. Запустить Harness и подключить модель

- **Desktop.** Установите [DeepSeek Harness для Windows](https://www.deepseek.com/en/download/)
  и войдите в аккаунт DeepSeek. При входе через аккаунт создавать API-ключ вручную не нужно.
- **Веб-интерфейс.** Установите [актуальную Node.js LTS](https://nodejs.org/) и запустите
  `npx.cmd @deepseek-ai/dsh web` в PowerShell. В открывшемся интерфейсе зайдите в
  **Settings → Models** и добавьте ключ, созданный на [DeepSeek Platform](https://platform.deepseek.com/api_keys).
  Поддерживаются и другие провайдеры. [Настройка моделей](https://deepseek-harness.github.io/deepseek-harness/en/guide/providers)

Для моделей DeepSeek ежемесячная подписка не требуется. Запросы к модели
оплачиваются по токенам с баланса DeepSeek Platform.
[Условия Harness](https://deepseek.com/en/harness/terms-of-use/) · [Тарифы API](https://api-docs.deepseek.com/quick_start/pricing/)

### Шаг 2. Установить плагин

Проверьте, что Python доступен в PowerShell (`python --version`). При необходимости
[установите Python](https://www.python.org/downloads/) и добавьте его в `PATH`.
Пакет рассчитан на DeepSeek Harness 0.2.x начиная с `0.2.2-rc.5`.

В Harness откройте **Plugins → Add plugin**, вставьте `github:ivan-zaikin/archicad-skill`
и подтвердите установку. Если Harness предложит включить плагин, согласитесь.

Для установки из локального архива укажите в том же окне полный путь к файлу
`dsh-archicad-skill-0.2.0.tgz`. Архив можно собрать командой `npm.cmd pack`
из корня репозитория. Для сборки нужен Node.js с npm.

Плагин регистрирует скилл `archicad` и содержит его скрипты и справочники.

### Шаг 3. Проверить подключение к Archicad

Запустите Archicad 25 и откройте проект на том же компьютере, где работает
Harness. Скилл обращается к Archicad по `http://127.0.0.1:19723`.
Выберите рабочую папку в Harness и напишите в новом чате **«Используй скилл
archicad, проверь версию Archicad и наличие Tapir»**. Для чтения контуров зон
и выделенных элементов установите [аддон Tapir](#шаг-7-необязательно-аддон-tapir-для-archicad).

### Ручная установка скилла

Скачайте репозиторий через **Code → Download ZIP** и распакуйте его или клонируйте через Git.

Выполните эти команды в PowerShell, открытом в корне скачанного репозитория.

```powershell
$dshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $env:USERPROFILE '.dsh' }
$skillDir = Join-Path $dshHome 'skills\archicad'
New-Item -ItemType Directory -Path $skillDir -Force | Out-Null
Copy-Item -Path '.\skills\archicad\*' -Destination $skillDir -Recurse -Force
```

По умолчанию `SKILL.md`, `scripts` и `references` окажутся в
`%USERPROFILE%\.dsh\skills\archicad`. Для установки только в один проект можно
указать в `$skillDir` путь к `.dsh\skills\archicad` в корне этого проекта.
[Каталоги скиллов Harness](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/skills#local-discovery-priority)

Чтобы проверить подключение из PowerShell после ручной установки, выполните
команду в том же окне.

```powershell
python (Join-Path $skillDir 'scripts\ac.py') info
```

Команда должна вернуть версию и сборку Archicad. Для обновления скачайте
свежую версию репозитория и повторите команды копирования.

---

## Обновление плагина (Claude)

1. Откройте PowerShell от имени администратора (Пуск → PowerShell → правая кнопка → «Запустить от имени администратора»)
2. Запустите Claude Code:
```
claude
```
3. Выполните в чате:
```
/plugin marketplace update archicad-skill
```

---

## Использование (Claude)

1. Запустите Archicad 25 и откройте проект
2. Откройте **Claude Desktop** и перейдите на вкладку **Code**
3. Напишите что-нибудь вроде: **«сделай экспликацию помещений»** или
   **«посчитай объём бетона»** — Claude сам разберётся

> Плагин работает только во вкладке **Code**. В обычном чате Claude он недоступен.

---

## Что умеет

- Экспликация помещений, ведомость отделки, спецификация окон/дверей
- Квартирография, ТЭП, экспликация полов
- Объёмы бетона и кладки с разбивкой по конструкциям
- Проверка данных: валидация зон, кросс-проверка площадей
- Классификации, пользовательские свойства, навигатор
- С аддоном Tapir: площади по полигонам зон (точно для любой формы), этажи
  по именам, расчёт по выделенным элементам, длины стен и хост-стены проёмов,
  IFC-типы и свойства

---

## Состав (для разработчиков)

```
skills/archicad/
├── SKILL.md                    — инструкции для Claude
├── scripts/
│   ├── ac.py                   — CLI-клиент API (+ команды Tapir)
│   ├── probe_commands.py       — проверка штатных команд
│   └── probe_tapir.py          — проверка команд Tapir (только чтение)
└── references/
    ├── commands.md             — справочник 46 штатных команд AC25
    ├── tapir-commands.md       — справочник 236 команд Tapir со статусами
    ├── recipes.md              — рецепты: зоны, стены, окна/двери, этажи, BIM, Tapir
    ├── ru-reports.md           — формы ГОСТ 21.501 и СП 54.13330
    ├── builtin-properties.md   — 527 встроенных свойств
    ├── supported_commands.json — штатные команды AC25 build 5010
    └── tapir_supported.json    — команды Tapir, работающие на AC25 build 5010
tools/
├── gen_commands_md.py          — генератор commands.md
├── gen_properties_md.py        — генератор builtin-properties.md
└── gen_tapir_md.py             — генератор tapir-commands.md
```

## Ограничения

- Скилл только читает модель — ничего не создаёт, не меняет и не сохраняет,
  даже с Tapir. Изменения в модель вносит архитектор вручную. (Команды записи
  Tapir проверены на копии проекта — 130+ работают на AC25, статусы в
  `tapir-commands.md` — но скилл их сознательно не вызывает)
- Без Tapir полигон зоны недоступен (только bounding box) — для точных площадей
  нестандартных форм нужен аддон или IFC-экспорт
- Поддерживается AC25; часть команд Tapir (границы зон, подсветка, Design
  Options, Keynotes, MEP) требует Archicad 27–29
- Команды Issue Management через Tapir на AC25 не используются: в проверке
  такой вызов уронил Archicad
