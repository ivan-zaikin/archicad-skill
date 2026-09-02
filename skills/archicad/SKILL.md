---
name: archicad
description: >-
  Работа с открытым проектом Archicad 25 через встроенный JSON API и аддон
  Tapir (полигоны зон, этажи, выделенные элементы): получение
  элементов и их свойств, расчёты объёмов и площадей, сводки и ведомости
  (стены, перекрытия, зоны, окна/двери), классификации, атрибуты и навигатор.
  Типовые документы российской практики (ГОСТ 21.501, СП 54.13330): экспликация
  помещений, ведомость отделки, спецификация заполнения проёмов (окна/двери),
  квартирография и площади квартир, ТЭП, экспликация полов, ведомости объёмов
  работ. Используй этот скилл всегда, когда пользователь упоминает Archicad,
  BIM-проект, любую из этих ведомостей/спецификаций или подсчёт
  количеств/объёмов по модели — даже если слово «API» не прозвучало.
  Archicad must be running with a project open; works via HTTP on
  127.0.0.1:19723.
---

# Archicad 25 JSON API

Скилл для чтения данных и расчётов по открытому проекту Archicad 25.
API работает только когда Archicad запущен: `POST http://127.0.0.1:19723`
с телом `{"command": "API.<Имя>", "parameters": {...}}`.

Если у пользователя установлен аддон **Tapir**, поверх штатных 46 команд
доступны ещё ~50 рабочих на AC25 (полигоны зон, этажи с именами, выделение,
координаты стен, IFC). Скилл определяет его сам — см. раздел «Аддон Tapir».

## С чего начать

1. Проверь соединение: `python scripts/ac.py info` — вернёт версию и сборку.
   Если ошибка — попроси пользователя запустить Archicad и открыть проект.
2. Для обзора проекта: `python scripts/ac.py types` — количество элементов по типам.
3. **Перед любой ведомостью с зонами:** `python scripts/ac.py validate-zones` —
   расхождение NetArea/CalculatedArea > 1% означает устаревшие зоны; скажи
   пользователю пересчитать (Документ → Обновить → Зоны) до начала расчётов.
4. **Этажи:** используй `python scripts/ac.py stories` вместо вычисления
   разности отметок вручную — команда возвращает готовый список с elevation.
5. **Tapir:** `python scripts/ac.py tapir-check`. Если установлен — площади
   зон бери из `zone-polygons` (полигон, не bbox), этажи из `stories` придут
   с именами, а «посчитай по выделенному» решается через `selected`.
6. Дальше выбирай инструмент под задачу (см. ниже).

## Инструменты

`scripts/ac.py` — клиент без внешних зависимостей, вывод всегда JSON:

```
python scripts/ac.py info                        # версия Archicad
python scripts/ac.py types                       # элементы по типам
python scripts/ac.py call API.GetAllElements     # произвольная команда
python scripts/ac.py call API.GetElementsByType "{\"elementType\": \"Zone\"}"
python scripts/ac.py find-prop Volume            # поиск встроенных свойств
python scripts/ac.py values Wall General_NetVolume,General_Area > walls.json
python scripts/ac.py values-for GUID1,GUID2 General_Area,Construction_CompositeName
python scripts/ac.py stories                     # список этажей из отметок стен
python scripts/ac.py validate-zones              # кросс-проверка зон перед ведомостью
python scripts/ac.py zone-geometry               # bbox-геометрия зон: fill_ratio, height_mismatch
python scripts/ac.py zone-categories             # имена + коды категорий зон (расшифровка ZoneCategoryCode)
python scripts/ac.py tapir-check                 # установлен ли аддон Tapir
python scripts/ac.py tapir GetStories            # любая команда Tapir, ответ развёрнут
python scripts/ac.py selected                    # выделенные в Archicad элементы (Tapir)
python scripts/ac.py details GUID1,GUID2         # геометрия элементов: полигон зоны, концы стены, хост проёма (Tapir)
python scripts/ac.py zone-polygons               # зоны: площадь по полигону + этаж + сверка со свойствами (Tapir)
```

`values` — главная рабочая лошадка для сводок: выгружает значения встроенных
свойств для всех элементов типа. Дальше агрегируй полученный JSON
коротким Python-скриптом (суммы, группировки, таблицы).

`values-for` — то же, но для **конкретных GUID** (одна зона, найденные колонны,
отфильтрованные стены): первый аргумент — список guid через запятую, `@файл`
или `-` (stdin). Не пиши одноразовый Python ради чтения свойств у горстки
элементов — `values-for` уже делает правильно две вещи, на которых легко
споткнуться вручную: берёт ответ из ключа `propertyValuesForElements`
(не `propertyValues`) и разворачивает перечисления. Нераспознанные имена
свойств обе команды пропускают с предупреждением в stderr, а не валят весь
запрос (имена сверяй через `find-prop`).

Для сложных запросов (фильтрация по этажам, связки зон с элементами,
классификации) пиши Python-скрипт, импортируя функции из ac.py:
`from ac import call, get_property_ids`. В долгих пакетных скриптах вместо
`call` бери `call_with_retry(command, params, attempts=5, delay=4)` — при
открытом в Archicad диалоге (ошибка 4001) она повторяет запрос, давая время
закрыть диалог, вместо немедленного падения.

**Если Python недоступен** — `scripts/ac.ps1`: PowerShell-порт с теми же
командами и форматом вывода (info, call, types, find-prop, values), работает
на голой Windows без установки чего-либо:

```
pwsh -File scripts/ac.ps1 values Wall General_NetVolume,General_Area
```

Все рецепты переносятся 1:1 (замени `python scripts/ac.py` на
`./ac.ps1`). Агрегацию делай средствами PowerShell: `ConvertFrom-Json`,
`Group-Object`, `Measure-Object -Sum`. Для разовых сырых вызовов хватает
и curl: `curl -X POST http://127.0.0.1:19723 -H "Content-Type: application/json" -d "{\"command\":\"API.GetProductInfo\"}"`.

## Справочники (читай по необходимости)

- `references/commands.md` — все 46 команд AC25 с параметрами и JSON-структурами
  обёрток. Читай, когда нужна команда за пределами ac.py.
- `references/recipes.md` — готовые рецепты: экспликация зон, ведомости
  объёмов, окна/двери, классификации, слои конструкций.
  Включает: надёжный список этажей (`stories`) и их группировку с русскими
  названиями, кросс-валидация зон (`validate-zones`), геометрия из bounding
  boxes (`zone-geometry`), категории зон (`zone-categories`), различие
  `Zone_NetArea`/`Zone_CalculatedArea`, фильтр витражей среди окон, сверка
  округления с ведомостями Archicad, матчинг зон с перекрытиями как
  геометрический fallback, проверка суммы стен зоны, BIM-классификации.
- `references/ru-reports.md` — типовые документы российской практики
  (ГОСТ 21.501, СП 54.13330): экспликация помещений, ведомость отделки,
  спецификация заполнения проёмов, квартирография, ТЭП, экспликация полов.
  Читай при любой задаче «сделай ведомость/спецификацию/экспликацию/ТЭП».
- `references/builtin-properties.md` — 527 встроенных свойств по группам.
  Быстрее искать через `ac.py find-prop <подстрока>`.
- `references/supported_commands.json` — точный список команд, реально
  поддерживаемых сборкой пользователя (результат зондирования).
- `references/tapir-commands.md` — все 236 команд аддона Tapir с параметрами
  и статусом на сборке пользователя (работает / требует AC27–29 / запись /
  не вызывать). Читай, когда нужна команда Tapir за пределами ac.py.
- `references/tapir_supported.json` — результат `scripts/probe_tapir.py`:
  что из Tapir реально отвечает на этой сборке.

## Когда свойствам зон нельзя доверять

В реальных проектах зоны часто не пересчитаны, площади — 0 или устаревшие.
Иерархия источников для площади зоны (от надёжного к приближённому):

1. **С Tapir:** `polygon_area` из `zone-polygons` — площадь самого контура
   зоны (с вычетом отверстий), не зависит от пересчёта. Совпадает с
   `Zone_CalculatedArea` у пересчитанных зон; расхождение (`mismatch`) —
   либо зона устарела, либо категория с понижающим коэффициентом
2. `Zone_NetArea` при `validate-zones` без ошибок → **доверяй**
3. Площадь верхней грани перекрытия под зоной (`General_NetTopSurfaceArea`) →
   геометрический факт, независимый от зон; подходит для суммы по этажу
4. `bbox_area` из `zone-geometry` при `fill_ratio ≥ 0.85` →
   комната прямоугольная, bbox близок к реальности
5. `bbox_area` при `fill_ratio < 0.85` → только порядок величины

Для высоты: `bbox_height` из `zone-geometry` (`Get3DBoundingBoxes`) —
геометрически точен; используй при наличии `height_mismatch` в выводе.

**Штатный API не отдаёт полигон зоны** — без Tapir точная площадь
нестандартной формы невозможна, остаётся IFC-экспорт (IfcSpace содержит
контур; отдельный пайплайн с IfcOpenShell). С Tapir полигон есть:
`ac.py zone-polygons` / `ac.py details` (`polygonOutline`, `holes`).

## Аддон Tapir

Tapir — бесплатный аддон ([установка — README, шаг 7](../../README.md)),
регистрирует 236 команд в namespace `TapirCommand`. Вызов — через штатную
`API.ExecuteAddOnCommand`; `ac.py tapir <Команда> [JSON]` и функция
`tapir(name, params)` из ac.py делают это за тебя и разворачивают ответ.

**Проверка:** `ac.py tapir-check` → `{"installed": true, "version": "1.5.8"}`.
Без Tapir все Tapir-команды ac.py завершаются понятной ошибкой, остальное
работает как раньше — рецепты ниже всегда имеют fallback без аддона.

Что Tapir даёт на AC25 (проверено на build 5010, Tapir 1.5.8):

- **Полигон зоны** — `GetDetailsOfElements` → `details.polygonOutline` +
  `holes`. Готово: `ac.py zone-polygons` (площадь, этаж, категория, сверка
  со свойствами). Это снимает главное ограничение штатного API.
- **Этажи с именами** — `GetStories` (index, name, level, height);
  `ac.py stories` использует его автоматически. Этаж любого элемента —
  `floorIndex` из `ac.py details`; больше не нужно вычитать отметки.
- **Выделенные элементы** — `GetSelectedElements`; `ac.py selected` сразу
  добавляет тип, ID и этаж. Сценарий «посчитай по тому, что я выделил».
- **Геометрия элементов** — `ac.py details`: у стен `begCoordinate`/
  `endCoordinate`/`height`/`begThickness`/`compositeId` (длина стены —
  расстояние между концами); у окон/дверей `ownerElementId` (хост-стена),
  `width`/`height`/`sillHeight`, `libPart.name`; у перекрытий `thickness`,
  `level`, `buildingMaterialId`; у колонн `origin`/`height`. Крыши: «Not yet
  supported element type».
- **Свойства целиком** — `GetAllProperties` отдаёт все определения, включая
  пользовательские, с guid и именами; дальше guid идёт в штатный
  `GetPropertyValuesOfElements`.
- **IFC** — `GetIFCTypeOfElements`, `GetIFCPropertiesOfElements`,
  `GetIFCIdsOfElements`; **связи** — `GetConnectedElements` (окна/двери
  стены), `GetSubelementsOfHierarchicalElements`, `GetCollisions`;
  **атрибуты** с полями — `GetLayers`, `GetComposites`, `GetBuildingMaterials`
  (+ `GetBuildingMaterialPhysicalProperties`: плотность, теплопроводность).

Ловушки (каждая стоила времени):

- **Ошибка версии спрятана внутри ответа.** Команда, которой нужен Archicad
  27/28/29, возвращает `succeeded: true`, а в `addOnCommandResponse.error`
  лежит «requires Archicad N or newer». `tapir()` в ac.py это ловит; в сыром
  `ac.py call API.ExecuteAddOnCommand` проверяй сам.
- `IsAddOnCommandAvailable` отвечает «да» на все 236 команд — регистрация не
  значит работоспособность. Правда — только в `tapir_supported.json`.
- На AC25 **не работают**: `GetZoneBoundaries` (нужен AC28 — но полигон есть в
  `GetDetailsOfElements`), `HighlightElements`, `GetUserGSID`, весь раздел
  Design Options / Keynotes / MEP.
- Документация Tapir на GitHub описывает **master**, а не установленный
  релиз: параметр может быть в описании, но давать 4002 у пользователя
  (`zones` у `GetZoneBoundaries`). Ошибка 4002 на «правильных» параметрах —
  сначала подозревай это.
- Списки в ответах (`detailsOfElements`, `gdlParametersOfElements`, …) могут
  содержать `{"error": ...}` поэлементно — проверяй каждый элемент.
- **Никогда не вызывай команды Issue Management** (`GetIssues`,
  `GetElementsAttachedToIssue`, `GetCommentsFromIssue`, …) и **не подставляй
  выдуманные GUID** ни в одну команду Tapir: `GetElementsAttachedToIssue` с
  несуществующим GUID **уронил Archicad 25** (соединение оборвано, процесс
  исчез, несохранённая работа потеряна). Симптом — `WinError 10054`, потом
  10061 на всё подряд. Сообщи пользователю, что Archicad упал, и попроси
  перезапустить.
- **Политика только-чтение распространяется на Tapir.** Не вызывай
  `Create*`, `Modify*`, `Delete*`, `Move*`, `Rotate*`, `Set*`, `UpdateZones`,
  `ChangeSelectionOfElements`, `SaveProject`, `CloseProject`, `QuitArchicad`,
  `Publish*`, `Teamwork*`, `Reserve*/Release*`, `Import*/Export*`,
  `ReloadLibraries` — даже по просьбе пользователя. Пересчёт зон (`UpdateZones`)
  тоже: обнаружил устаревшие зоны — скажи пользователю нажать Документ →
  Обновить → Зоны, и пересчитай после.

**Команды записи проверены** (на копии проекта без сохранения, 2026-09-02):
из 152 работают 130+ — создание стен/колонн/балок/перекрытий/зон/крыш/морфов/
объектов, изменение, перемещение, атрибуты, свойства, классификации, виды и
макеты. Это знание для разработчика скилла, не разрешение: политика
только-чтение остаётся. Если когда-нибудь понадобится запись — ловушки AC25,
которые стоили проверки:

- `DeleteElements` отвечает `success: true`, но **2D-элементы не удаляет**
  (линии, дуги, штриховки, сплайны, текст, размеры, хотспоты, маркеры
  разрезов/развёрток). `DeleteNavigatorItems` не удаляет базы ProjectMap
  (деталь, рабочий лист, развёртка, разрез) — «Failed to delete navigator item».
  То есть созданное через API убрать через API нельзя — только вручную.
- `Set3DCutPlanes` снять нельзя: `{}` и `[]` отвергаются схемой.
- `CreateWindows`/`CreateDoors` на AC25 не работают («Failed to create») даже
  с `favoriteName`; `CreateGroups` — «not supported in Archicad 25».
- `CreateSections`/`CreateInteriorElevations` требуют активного окна плана
  (`ChangeWindow FloorPlan`), в 3D-окне — «Failed to create section».
- `CreateObjects`/`CreateLamps` хотят точное `documentName` из
  `GetAvailableLibraryParts` («Обеденная Группа с Круглым Столом 25»), не «Стол».
- `CreateLabels` — только с `favoriteName`; `CreateProfiles` — только с
  `sourceAttributeId`; `CreateMEPSystems` — только с `domain`;
  `CreatePropertyDefinitions` — только с `defaultValue.basicDefaultValue`.
- `ApplyFavoritesToElementDefaults` меняет настройки инструмента по умолчанию.
- Create-команды навигатора возвращают `databaseId`, а `CreateLayoutSubset` —
  голый `{success: true}`: id для удаления придётся искать по имени в дереве.

Полные статусы и пояснения — в `tapir_supported.json` (`note`) и
`tapir-commands.md`.

Новую сборку Archicad/Tapir зондируй заново: `python scripts/probe_tapir.py`
(пишет `references/tapir_supported.json`, статусы команд записи из прошлого
файла сохраняет), затем `python tools/gen_tapir_md.py` обновит справочник.
Зонд вызывает только команды чтения.

## Особенности Archicad 25 (важно, сэкономит время)

- Документация на сайте Graphisoft описывает последнюю версию API. В AC25
  **нет** `GetTypesOfElements`, `GetSelectedElements`, `GetStoryNavigatorItems`
  и ещё ~24 команд. Тип элементов определяй циклом `GetElementsByType`
  (так делает ac.py types). Сомневаешься — сверься с supported_commands.json
  или прогони `scripts/probe_commands.py`.
- Свойство объёма называется `General_NetVolume` (не `General_Volume`),
  площади — `General_Area`. Свойства с **именем** этажа в AC25 нет
  (`General_HomeStoryName` появился в более новых версиях): отметку этажа
  элемента вычисляй как `General_BottomElevationToProjectZero` −
  `General_BottomElevationToHomeStory` и группируй по ней. **Но для зон** эта
  разность может выйти 0 у всех помещений (homeStory зон совпадает с project
  zero) — тогда группируй по абсолютной `General_BottomElevationToProjectZero`
  (для подвала она даёт реальную отметку, напр. −3,15). **С Tapir** этаж
  элемента — `floorIndex` из `ac.py details`, имена этажей — `ac.py stories`;
  вычитание отметок остаётся только как fallback.
- **Ловушки имён свойств** (каждая даёт ошибку 4005 — всегда сверяй через
  `find-prop` перед составлением списка): высоты зоны `Zone_Height` **нет** →
  `General_Height`; у стен `General_NetArea` **нет** → `General_Area`;
  `Construction_BuildingMaterialName` **нет** → `Construction_CompositeName`
  (имя многослойной конструкции) или `SurfaceAndMaterials_ComponentBuildingMaterialName`.
  Длины стены `General_Length` в AC25 **нет** (а `Geometry_General3DLength`
  ненадёжна) — длину стены бери из габаритов `Get3DBoundingBoxes`; с Tapir —
  расстояние между `begCoordinate` и `endCoordinate` из `ac.py details`
  (точно и для повёрнутых стен). Материала
  колонны в `Construction_CompositeName` нет (всегда `null`) →
  `SurfaceAndMaterials_ComponentBuildingMaterialName`; `Construction_LayerCompositions`
  не существует.
- `GetElementsRelatedToZones` возвращает **неполный** список стен/элементов
  зоны (часть стен, которые Archicad не «привязал» к зоне, в выборку не
  попадёт) — для обмеров на нём полагаться нельзя. Полную поверхность стен
  зоны бери из свойства `Zone_WallsSurfaceArea`; команду используй только для
  перечисления связанных элементов, не для подсчёта площадей. С Tapir
  элементы к зоне привязывай по полигону зоны (point-in-polygon, см.
  recipes.md «Tapir») — это полный и точный список.
- Списки elements/properties требуют обёрток: `{"elementId": {...}}`,
  `{"propertyId": {...}}` — голые guid дают ошибку 4002.
- API спокойно обрабатывает запросы на десятки тысяч элементов за один вызов —
  не дроби на батчи без необходимости.
- **Скилл работает только на чтение.** Никогда не вызывай
  `SetPropertyValuesOfElements`, `SetClassificationsOfElements` и любые другие
  команды записи/изменения — даже если пользователь просит. Архитектор должен
  вносить изменения в модель сам, вручную в Archicad. Полный список запретов
  для Tapir — в разделе «Аддон Tapir».
- Ошибка соединения = Archicad не запущен или проект не открыт.
- **Открытый модальный диалог блокирует API.** Если в Archicad открыт диалог
  (настройки, сообщение) или активен инструмент ввода — API отвечает ошибкой
  4001 «ongoing user input» на любой запрос. `ac.py` ловит её и просит закрыть
  диалог; увидев такое — скажи пользователю закрыть диалог/завершить ввод в
  Archicad и повтори.
- **Кодировка вывода всегда UTF-8.** `ac.py` принудительно ставит UTF-8 на
  stdout/stderr, поэтому `... > out.json` пишет корректный UTF-8 даже на русской
  Windows (без этого консоль cp1251 ломала чтение файла). Открывай выгрузки как
  UTF-8.
- Локализованные имена (RUS-версия) встречаются в значениях свойств — это
  нормально; nonLocalizedName свойств всегда английские.
- Перечисления (например, `Construction_StructureType`) сырой API отдаёт
  обёрткой `{"type": "nonLocalizedValue", "nonLocalizedValue": "Basic"}`;
  `ac.py values` разворачивает её в строку автоматически, в сыром
  `ac.py call` разворачивай сам.

## Формат результатов

Для сводок и ведомостей по умолчанию давай компактную таблицу с итогами
(количество, сумма площадей/объёмов) и указывай единицы: длины и объёмы в API —
метры и м³, площади — м². Суммы считай через `math.fsum()` — точное
суммирование float без накопления ошибки (для строительных величин и обычный
`sum()` точен, но fsum снимает вопрос). **Но если итог сверяется с готовой
ведомостью/каталогом Archicad** — округляй каждое значение до 0,01 перед
суммированием (`sum(round(v, 2) ...)`): Archicad суммирует уже округлённые
числа, и сырые float расходятся с ним на ±0,1 м² по зданию (см. recipes.md,
«Сверка итогов с ведомостями Archicad»). Большие выгрузки сохраняй в
JSON/CSV-файл рядом с проектом пользователя и давай ссылку на файл.

**Кириллица в терминале Windows.** Консоль PowerShell/cmd часто рендерит
кириллицу из stdout как `???` (особенно при `python -c "..."`). Это искажение
**только отображения** — не порть из-за него данные. Не полагайся на
кириллический вывод в консоли: перенаправляй результат в файл
(`ac.py … > out.json` — пишет корректный UTF-8) и читай файл через Read-tool,
а не из терминала. Промежуточные Python-скрипты тоже пиши вывод в файл
(`open(path, "w", encoding="utf-8")`), а не в `print`.
