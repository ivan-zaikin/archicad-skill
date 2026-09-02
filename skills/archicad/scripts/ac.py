"""CLI-клиент JSON API Archicad (стандартная библиотека, без зависимостей).

Команды:
  python ac.py info                       — версия Archicad, проверка соединения
  python ac.py call <API.Команда> [JSON]  — произвольная команда; параметры —
                                            JSON-строкой, @файл или из stdin
  python ac.py types                      — количество элементов по типам
  python ac.py find-prop <подстрока>      — поиск встроенных свойств по имени
  python ac.py values <Тип> <Свойство,..> — значения встроенных свойств для всех
                                            элементов типа (JSON в stdout)
  python ac.py values-for <guid,..> <Свойство,..>
                                          — то же, но для конкретных GUID
                                            (список, @файл или - из stdin)
  python ac.py stories                    — список этажей: с Tapir — имена и
                                            отметки из проекта, без него — из
                                            отметок стен (elevation, wall_count)
  python ac.py validate-zones             — кросс-проверка зон: NetArea vs
                                            CalculatedArea; предупреждение >1%
  python ac.py zone-geometry              — зоны + bounding box геометрия:
                                            bbox_area, fill_ratio, height_mismatch
  python ac.py zone-categories            — категории зон: имя + код
                                            (расшифровка Zone_ZoneCategoryCode)

Команды, требующие аддон Tapir (см. tapir-check):
  python ac.py tapir-check                — установлен ли Tapir, версия
  python ac.py tapir <Команда> [JSON]     — любая команда Tapir (без префикса
                                            TapirCommand.), ответ развёрнут
  python ac.py selected                   — выделенные в Archicad элементы:
                                            guid, тип, ID, этаж
  python ac.py details <guid,..|@файл|->  — GetDetailsOfElements: геометрия
                                            (полигон зоны, концы стены, хост
                                            проёма, floorIndex)
  python ac.py zone-polygons              — зоны с площадью по полигону,
                                            этажом и сверкой с Zone_NetArea

Примеры:
  python ac.py call API.GetAllElements
  python ac.py call API.GetElementsByType "{\"elementType\": \"Wall\"}"
  python ac.py find-prop Volume
  python ac.py values Wall General_NetVolume,General_Area > walls.json
  python ac.py values-for AAAA-...,BBBB-... General_Area,Construction_CompositeName
  python ac.py tapir GetStories
  python ac.py tapir GetDetailsOfElements "{\"elements\": [{\"elementId\": {\"guid\": \"...\"}}]}"

Выход всегда JSON (удобно для дальнейшей обработки). Код возврата 1 при ошибке.
"""

import json
import sys
import time
import urllib.error
import urllib.request

API_URL = "http://127.0.0.1:19723"


class ApiBusyError(Exception):
    """Archicad занят вводом (ошибка 4001): открыт модальный диалог или активен
    инструмент. Запросы не выполняются, пока диалог не закрыт."""

ELEMENT_TYPES = [
    "Wall", "Column", "Beam", "Window", "Door", "Object", "Lamp", "Slab",
    "Roof", "Mesh", "Zone", "CurtainWall", "Shell", "Skylight", "Morph",
    "Stair", "Railing", "Opening",
]


def _request(command: str, parameters: dict | None = None) -> dict:
    """Низкоуровневый вызов API. При ошибке 4001 (открыт диалог) бросает
    ApiBusyError, при прочих ошибках — fail() (аварийный выход)."""
    payload: dict = {"command": command}
    if parameters is not None:
        payload["parameters"] = parameters
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        fail(f"Archicad API недоступен ({e}). Archicad запущен?")
    if not result.get("succeeded"):
        err = result.get("error") or {}
        msg = err.get("message", "") if isinstance(err, dict) else ""
        code = err.get("code") if isinstance(err, dict) else None
        # 4001 / «ongoing user input» — в Archicad открыт модальный диалог или
        # активен инструмент ввода; пока он не закрыт, API не отвечает на запросы.
        if code == 4001 or "user input" in msg.lower():
            raise ApiBusyError(msg or "ongoing user input")
        fail(f"{command}: {json.dumps(err, ensure_ascii=False)}")
    return result["result"]


def call(command: str, parameters: dict | None = None) -> dict:
    """Вызов API. При открытом диалоге (4001) сразу падает с подсказкой.
    Для пакетных скриптов, где диалог можно успеть закрыть, см. call_with_retry."""
    try:
        return _request(command, parameters)
    except ApiBusyError:
        fail("Archicad занят вводом: похоже, открыт модальный диалог или активен "
             "инструмент. Закрой диалог/заверши ввод в Archicad и повтори.")


def call_with_retry(command: str, parameters: dict | None = None,
                    attempts: int = 5, delay: int = 4) -> dict:
    """Как call(), но при ошибке «занят вводом» (открыт диалог) повторяет до
    attempts раз с паузой delay сек — даёт время закрыть диалог в Archicad.
    Полезно в долгих пакетных скриптах: from ac import call_with_retry."""
    for attempt in range(1, attempts + 1):
        try:
            return _request(command, parameters)
        except ApiBusyError:
            if attempt == attempts:
                fail(f"Archicad всё ещё занят вводом после {attempts} попыток. "
                     "Закрой модальный диалог/заверши ввод в Archicad и запусти снова.")
            print(json.dumps(
                {"retry": f"Archicad занят (открыт диалог?), попытка {attempt}/{attempts}, "
                          f"жду {delay} с — закрой диалог в Archicad"},
                ensure_ascii=False), file=sys.stderr)
            time.sleep(delay)


def fail(message: str) -> None:
    print(json.dumps({"error": message}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def out(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_info() -> None:
    out(call("API.GetProductInfo"))


def cmd_call(args: list[str]) -> None:
    if not args:
        fail("Укажите команду, например: ac.py call API.GetAllElements")
    command = args[0]
    parameters = None
    if len(args) > 1:
        raw = args[1]
        if raw.startswith("@"):
            raw = open(raw[1:], encoding="utf-8").read()
        elif raw == "-":
            raw = sys.stdin.read()
        parameters = json.loads(raw)
    out(call(command, parameters))


def cmd_types() -> None:
    counts = {}
    for el_type in ELEMENT_TYPES:
        elements = call("API.GetElementsByType", {"elementType": el_type})["elements"]
        if elements:
            counts[el_type] = len(elements)
    out(dict(sorted(counts.items(), key=lambda kv: -kv[1])))


def cmd_find_prop(args: list[str]) -> None:
    if not args:
        fail("Укажите подстроку, например: ac.py find-prop Volume")
    needle = args[0].lower()
    props = call("API.GetAllPropertyNames")["properties"]
    matches = sorted(
        p["nonLocalizedName"]
        for p in props
        if p.get("type") == "BuiltIn" and needle in p["nonLocalizedName"].lower()
    )
    out(matches)


def resolve_property_ids(names: list[str]) -> tuple[list[str], list[dict], list[str]]:
    """Распознаёт имена свойств без аварийного выхода.

    Возвращает (хорошие_имена, их_propertyId в том же порядке, плохие_имена).
    Удобно, когда часть имён может быть с опечаткой/неприменима — остальные
    всё равно обработаются.
    """
    result = call(
        "API.GetPropertyIds",
        {"properties": [{"type": "BuiltIn", "nonLocalizedName": n} for n in names]},
    )["properties"]
    good_names: list[str] = []
    ids: list[dict] = []
    bad: list[str] = []
    for name, item in zip(names, result):
        if "propertyId" in item:
            good_names.append(name)
            ids.append(item["propertyId"])
        else:
            bad.append(name)
    return good_names, ids, bad


def get_property_ids(names: list[str]) -> list[dict]:
    """Строгий вариант: при любом нераспознанном имени — выход, но с перечислением
    СРАЗУ ВСЕХ плохих имён (а не только первого). Порядок id совпадает с входным.
    """
    good_names, ids, bad = resolve_property_ids(names)
    if bad:
        fail(f"Свойства не найдены (проверь через find-prop): {', '.join(bad)}")
    return ids


def _rows_for(elements: list[dict], prop_names: list[str]) -> list[dict]:
    """Считывает свойства для заданных элементов в строки {guid, prop: value}.

    Нераспознанные имена пропускаются с предупреждением в stderr (а не валят
    весь запрос). Перечисления разворачиваются через unwrap().
    """
    good_names, prop_ids, bad = resolve_property_ids(prop_names)
    if bad:
        print(
            json.dumps(
                {"warning": f"Свойства пропущены (не найдены): {', '.join(bad)}"},
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
    if not prop_ids:
        return [{"guid": e["elementId"]["guid"]} for e in elements]
    values = call(
        "API.GetPropertyValuesOfElements",
        {
            "elements": elements,
            "properties": [{"propertyId": pid} for pid in prop_ids],
        },
    )["propertyValuesForElements"]

    rows = []
    for element, value_set in zip(elements, values):
        row = {"guid": element["elementId"]["guid"]}
        for name, pv in zip(good_names, value_set.get("propertyValues", [])):
            row[name] = unwrap(pv.get("propertyValue", {}).get("value"))
        rows.append(row)
    return rows


def _read_guids(raw: str) -> list[str]:
    if raw.startswith("@"):
        raw = open(raw[1:], encoding="utf-8").read()
    elif raw == "-":
        raw = sys.stdin.read()
    return [g.strip() for g in raw.replace("\n", ",").split(",") if g.strip()]


def cmd_values(args: list[str]) -> None:
    if len(args) < 2:
        fail("Формат: ac.py values <Тип> <Свойство1,Свойство2,...>")
    el_type, prop_names = args[0], args[1].split(",")
    elements = call("API.GetElementsByType", {"elementType": el_type})["elements"]
    if not elements:
        out([])
        return
    out(_rows_for(elements, prop_names))


def cmd_values_for(args: list[str]) -> None:
    if len(args) < 2:
        fail(
            "Формат: ac.py values-for <guid,guid,...|@файл|-> <Свойство1,Свойство2,...>"
        )
    guids = _read_guids(args[0])
    prop_names = args[1].split(",")
    if not guids:
        fail("Укажите хотя бы один GUID")
    elements = [{"elementId": {"guid": g}} for g in guids]
    out(_rows_for(elements, prop_names))


# ---------------------------------------------------------------------------
# Tapir — аддон с дополнительными командами (namespace TapirCommand).
# Вызывается через штатную API.ExecuteAddOnCommand; ответ лежит в
# result.addOnCommandResponse. Ловушка: команда, недоступная в этой версии
# Archicad, возвращает succeeded=true, а ошибка «requires Archicad N or newer»
# лежит внутри ответа — tapir() её вытаскивает и падает с понятным текстом.
# ---------------------------------------------------------------------------

TAPIR_NAMESPACE = "TapirCommand"


class TapirError(Exception):
    """Ошибка внутри addOnCommandResponse (в т.ч. «requires Archicad N»)."""


def tapir_raw(name: str, params: dict | None = None):
    """Вызов команды Tapir без аварийного выхода. Бросает TapirError, если
    команда вернула ошибку в теле ответа; ApiBusyError/fail — как у call()."""
    p: dict = {"addOnCommandId": {"commandNamespace": TAPIR_NAMESPACE,
                                  "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    result = call("API.ExecuteAddOnCommand", p)
    resp = result.get("addOnCommandResponse")
    if isinstance(resp, dict) and isinstance(resp.get("error"), dict) \
            and "message" in resp["error"]:
        raise TapirError(f"{name}: {resp['error']['message']}")
    return resp


def tapir(name: str, params: dict | None = None):
    """Команда Tapir: возвращает содержимое addOnCommandResponse.
    При ошибке внутри ответа — выход с текстом (напр. «requires Archicad 28»)."""
    try:
        return tapir_raw(name, params)
    except TapirError as e:
        fail(str(e))


def tapir_version() -> str | None:
    """Версия аддона Tapir или None, если он не установлен."""
    try:
        r = _request("API.IsAddOnCommandAvailable", {"addOnCommandId": {
            "commandNamespace": TAPIR_NAMESPACE, "commandName": "GetAddOnVersion"}})
    except ApiBusyError:
        return None
    if not (r or {}).get("available"):
        return None
    try:
        return (tapir_raw("GetAddOnVersion") or {}).get("version")
    except TapirError:
        return None


def has_tapir() -> bool:
    return tapir_version() is not None


def wrap_guids(guids: list[str]) -> list[dict]:
    return [{"elementId": {"guid": g}} for g in guids]


def polygon_area(points: list[dict]) -> float:
    """Площадь многоугольника по формуле шнурков; контур может быть замкнут
    (первая точка = последняя) или нет."""
    pts = [(pt["x"], pt["y"]) for pt in points]
    if len(pts) < 3:
        return 0.0
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    acc = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        acc += x1 * y2 - x2 * y1
    return abs(acc) / 2


def cmd_tapir_check() -> None:
    ver = tapir_version()
    if ver is None:
        out({"installed": False,
             "hint": "Аддон Tapir не найден. Установка: README, шаг 7 "
                     "(Параметры → Менеджер Дополнений → Добавить .apx)."})
        return
    out({"installed": True, "version": ver})


def cmd_tapir(args: list[str]) -> None:
    if not args:
        fail("Укажите команду Tapir, например: ac.py tapir GetStories")
    name = args[0].removeprefix("TapirCommand.")
    parameters = None
    if len(args) > 1:
        raw = args[1]
        if raw.startswith("@"):
            raw = open(raw[1:], encoding="utf-8").read()
        elif raw == "-":
            raw = sys.stdin.read()
        parameters = json.loads(raw)
    out(tapir(name, parameters))


def _details(guids: list[str]) -> list[dict]:
    """GetDetailsOfElements → строки {guid, type, id, floorIndex, details}."""
    resp = tapir("GetDetailsOfElements", {"elements": wrap_guids(guids)})
    rows = []
    for g, d in zip(guids, resp.get("detailsOfElements", [])):
        row = {"guid": g}
        if "error" in d:
            row["error"] = d["error"].get("message", d["error"])
        else:
            row.update({"type": d.get("type"), "id": d.get("id"),
                        "floorIndex": d.get("floorIndex"),
                        "layerIndex": d.get("layerIndex"),
                        "details": d.get("details")})
        rows.append(row)
    return rows


def cmd_selected() -> None:
    """Выделенные в Archicad элементы (нужен Tapir): guid, тип, ID, этаж."""
    sel = tapir("GetSelectedElements").get("elements", [])
    guids = [e["elementId"]["guid"] for e in sel]
    if not guids:
        out([])
        return
    rows = _details(guids)
    for r in rows:
        r.pop("details", None)   # компактно: за геометрией — ac.py details
    out(rows)


def cmd_details(args: list[str]) -> None:
    if not args:
        fail("Формат: ac.py details <guid,guid,...|@файл|->")
    guids = _read_guids(args[0])
    if not guids:
        fail("Укажите хотя бы один GUID")
    out(_details(guids))


def cmd_zone_polygons() -> None:
    """Зоны через Tapir GetDetailsOfElements: площадь по полигону (с вычетом
    отверстий), этаж по floorIndex, сверка с Zone_NetArea/CalculatedArea."""
    zones = call("API.GetElementsByType", {"elementType": "Zone"})["elements"]
    if not zones:
        out([])
        return
    guids = [z["elementId"]["guid"] for z in zones]
    details = _details(guids)
    props = _rows_for(zones, ["Zone_NetArea", "Zone_CalculatedArea",
                              "Zone_ZoneCategoryCode"])
    stories = {s["index"]: s for s in tapir("GetStories").get("stories", [])}

    cat_names: dict[str, str] = {}
    cat_ids = sorted({(d.get("details") or {}).get("categoryAttributeId", {}).get("guid")
                      for d in details if d.get("details")} - {None})
    if cat_ids:
        cats = call("API.GetZoneCategoryAttributes",
                    {"attributeIds": [{"attributeId": {"guid": g}} for g in cat_ids]})
        for g, item in zip(cat_ids, cats.get("attributes", [])):
            attr = item.get("zoneCategoryAttribute", item)
            if attr.get("name"):
                cat_names[g] = attr["name"]

    rows = []
    for d, p in zip(details, props):
        row = {"guid": d["guid"], "id": d.get("id")}
        det = d.get("details") or {}
        if "error" in d or not det:
            row["error"] = d.get("error", "нет деталей")
            rows.append(row)
            continue
        story = stories.get(d.get("floorIndex"), {})
        outline = det.get("polygonOutline") or []
        holes = det.get("holes") or []
        area = polygon_area(outline) - sum(polygon_area(h) for h in holes)
        net = p.get("Zone_NetArea") or 0
        calc = p.get("Zone_CalculatedArea") or 0
        row.update({
            "name": det.get("name"), "number": det.get("numberStr"),
            "floorIndex": d.get("floorIndex"),
            "story_name": story.get("name") or None,
            "story_level": story.get("level"),
            "category": cat_names.get(det.get("categoryAttributeId", {}).get("guid")),
            "categoryCode": p.get("Zone_ZoneCategoryCode"),
            "polygon_area": round(area, 4),
            "Zone_NetArea": round(net, 4), "Zone_CalculatedArea": round(calc, 4),
            "points": max(len(outline) - 1, 0), "holes": len(holes),
            "isManual": det.get("isManual"),
        })
        ref = net or calc
        if ref and area and abs(area - ref) / ref > 0.005:
            row["mismatch"] = {
                "diff_m2": round(area - ref, 3),
                "diff_pct": round((area - ref) / ref * 100, 1),
                "hint": "полигон ≠ свойство площади: зона не пересчитана или "
                        "категория с понижающим коэффициентом — сверь validate-zones",
            }
        rows.append(row)
    out(rows)


def cmd_stories() -> None:
    """Список этажей. С Tapir — из настроек этажей проекта (index, имя, отметка,
    высота); без него — из отметок стен (elevation, wall_count). В обоих
    случаях `story` — порядковый номер снизу вверх, `elevation` — м от нуля."""
    if has_tapir():
        st = tapir("GetStories").get("stories", [])
        rows = []
        for i, s in enumerate(sorted(st, key=lambda x: x["index"])):
            rows.append({"story": i + 1, "index": s["index"],
                         "name": s.get("name") or None,
                         "elevation": round(s.get("level", 0.0), 3),
                         "height": s.get("height"), "source": "tapir"})
        out(rows)
        return
    elements = call("API.GetElementsByType", {"elementType": "Wall"})["elements"]
    if not elements:
        fail("Стены не найдены — невозможно определить этажи")
    rows = _rows_for(elements, [
        "General_BottomElevationToProjectZero",
        "General_BottomElevationToHomeStory",
    ])
    counts: dict[float, int] = {}
    for row in rows:
        z_proj = row.get("General_BottomElevationToProjectZero")
        z_home = row.get("General_BottomElevationToHomeStory")
        if z_proj is None or z_home is None:
            continue
        elev = round(z_proj - z_home, 2)
        counts[elev] = counts.get(elev, 0) + 1
    stories = sorted(counts.items())
    out([{"story": i + 1, "elevation": e, "wall_count": c, "source": "walls"}
         for i, (e, c) in enumerate(stories)])


def cmd_zone_geometry() -> None:
    """Зоны + геометрия из bounding boxes: bbox_area, fill_ratio, height cross-check."""
    zones = call("API.GetElementsByType", {"elementType": "Zone"})["elements"]
    if not zones:
        out([])
        return
    rows = _rows_for(zones, [
        "Zone_ZoneName", "Zone_ZoneNumber",
        "Zone_NetArea", "Zone_CalculatedArea",
        "Zone_WallsSurfaceArea",
        "General_Height",
        "General_BottomElevationToProjectZero",
    ])
    bb2d = call("API.Get2DBoundingBoxes", {"elements": zones})["boundingBoxes2D"]
    bb3d = call("API.Get3DBoundingBoxes", {"elements": zones})["boundingBoxes3D"]

    results = []
    for row, b2, b3 in zip(rows, bb2d, bb3d):
        entry = dict(row)
        if "boundingBox2D" in b2:
            box = b2["boundingBox2D"]
            w = box["xMax"] - box["xMin"]
            d = box["yMax"] - box["yMin"]
            bbox_area = round(w * d, 4)
            entry["bbox_area"] = bbox_area
            net = row.get("Zone_NetArea") or 0
            if net > 0 and bbox_area > 0:
                fill = round(net / bbox_area, 3)
                entry["fill_ratio"] = fill
                if net > bbox_area * 1.05:
                    entry["warning"] = "Zone_NetArea > bbox — зона не пересчитана"
                elif fill < 0.35:
                    entry["note"] = "fill_ratio<0.35 — нестандартная форма или зона смещена"
        if "boundingBox3D" in b3:
            box3 = b3["boundingBox3D"]
            bbox_h = round(box3["zMax"] - box3["zMin"], 3)
            entry["bbox_height"] = bbox_h
            prop_h = row.get("General_Height") or 0
            if prop_h > 0 and abs(bbox_h - prop_h) > 0.05:
                entry["height_mismatch"] = {
                    "General_Height": round(prop_h, 3),
                    "bbox_height": bbox_h,
                    "diff": round(abs(bbox_h - prop_h), 3),
                }
        results.append(entry)
    out(results)


def cmd_zone_categories() -> None:
    """Категории зон: имя + код одним вызовом.

    Иначе нужны два шага: GetAttributesByType(ZoneCategory) → берёшь attributeId →
    GetZoneCategoryAttributes. Код категории здесь — то же, что свойство
    `Zone_ZoneCategoryCode` у зон (по нему фильтруются жилые/летние/МОП).
    """
    listed = call("API.GetAttributesByType", {"attributeType": "ZoneCategory"})
    items = listed.get("attributes", [])
    ids = [{"attributeId": it["attributeId"]} for it in items if "attributeId" in it]
    if not ids:
        out([])
        return
    details = call("API.GetZoneCategoryAttributes", {"attributeIds": ids})
    rows = []
    for d in details.get("attributes", []):
        # Структура: {"zoneCategoryAttribute": {...}}; имя поля кода может
        # отличаться между сборками — берём оба распространённых варианта.
        attr = d.get("zoneCategoryAttribute", d)
        rows.append({
            "name": attr.get("name"),
            "categoryCode": attr.get("categoryCode") or attr.get("code"),
            "guid": (attr.get("attributeId") or {}).get("guid"),
        })
    out(rows)


def cmd_validate_zones() -> None:
    """Валидация зон: NetArea vs CalculatedArea; предупреждение при расхождении >1%."""
    elements = call("API.GetElementsByType", {"elementType": "Zone"})["elements"]
    if not elements:
        out({"ok": True, "zones_checked": 0})
        return
    rows = _rows_for(elements, [
        "Zone_ZoneName", "Zone_ZoneNumber",
        "Zone_NetArea", "Zone_CalculatedArea", "Zone_WallsSurfaceArea",
    ])
    issues = []
    for row in rows:
        net = row.get("Zone_NetArea") or 0
        calc = row.get("Zone_CalculatedArea") or 0
        if net > 0 and calc > 0 and abs(net - calc) / net > 0.01:
            issues.append({
                "guid": row["guid"],
                "name": row.get("Zone_ZoneName"),
                "number": row.get("Zone_ZoneNumber"),
                "Zone_NetArea": round(net, 4),
                "Zone_CalculatedArea": round(calc, 4),
                "diff_pct": round(abs(net - calc) / net * 100, 1),
            })
    result: dict = {"zones_checked": len(rows), "issues_count": len(issues)}
    if issues:
        result["warning"] = (
            "Расхождение NetArea/CalculatedArea. Причина 1: зоны устарели — "
            "пересчитай (Документ → Обновить/Перегенерировать → Зоны), особенно "
            "если CalculatedArea = 0. Причина 2 (норма, не ошибка): летние "
            "помещения (лоджия/балкон) — CalculatedArea применяет понижающий "
            "коэффициент категории, поэтому законно меньше NetArea. Проверь "
            "категорию зоны (zone-categories), прежде чем пересчитывать."
        )
        result["zones_with_issues"] = issues
    else:
        result["ok"] = True
    out(result)


def unwrap(value):
    # Перечисления приходят как {"type": "nonLocalizedValue", "nonLocalizedValue": ...}
    if isinstance(value, dict):
        return value.get("nonLocalizedValue", value.get("displayValue", value))
    if isinstance(value, list):
        return [unwrap(v) for v in value]
    return value


def main() -> None:
    # Вывод всегда в UTF-8, независимо от кодовой страницы консоли Windows.
    # Без этого `... > out.json` на русской Windows пишет файл в cp1251, и
    # последующее чтение как UTF-8 падает с UnicodeDecodeError.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    cmd, args = sys.argv[1], sys.argv[2:]
    handlers = {
        "info": lambda: cmd_info(),
        "call": lambda: cmd_call(args),
        "types": lambda: cmd_types(),
        "tapir-check": lambda: cmd_tapir_check(),
        "tapir": lambda: cmd_tapir(args),
        "selected": lambda: cmd_selected(),
        "details": lambda: cmd_details(args),
        "zone-polygons": lambda: cmd_zone_polygons(),
        "find-prop": lambda: cmd_find_prop(args),
        "values": lambda: cmd_values(args),
        "values-for": lambda: cmd_values_for(args),
        "stories": lambda: cmd_stories(),
        "validate-zones": lambda: cmd_validate_zones(),
        "zone-geometry": lambda: cmd_zone_geometry(),
        "zone-categories": lambda: cmd_zone_categories(),
    }
    if cmd not in handlers:
        fail(f"Неизвестная команда: {cmd}. Доступно: {', '.join(handlers)}")
    handlers[cmd]()


if __name__ == "__main__":
    main()
