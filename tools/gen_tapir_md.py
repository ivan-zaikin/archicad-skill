"""Генерирует справочник команд аддона Tapir (references/tapir-commands.md)
из официального описания команд `command_definitions.js` (репозиторий
ENZYME-APD/tapir-archicad-automation, ветка master) и накладывает на него
результаты зондирования на сборке пользователя
(references/tapir_supported.json — создаёт scripts/probe_tapir.py).

Запуск: python tools/gen_tapir_md.py [путь/к/command_definitions.js]
Без аргумента файл скачивается с GitHub.

Важно: описание на master опережает установленный релиз — параметр может быть
описан, но у пользователя ещё не работать (пример: `zones` у
GetZoneBoundaries). Справочник помечает это только там, где зонд споткнулся.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent.parent
REFS = HERE / "skills" / "archicad" / "references"
OUT = REFS / "tapir-commands.md"
PROBE = REFS / "tapir_supported.json"
DEFS_URL = ("https://raw.githubusercontent.com/ENZYME-APD/tapir-archicad-automation/"
            "master/docs/archicad-addon/command_definitions.js")

# Глаголы, по которым команда считается изменяющей проект/состояние Archicad.
# Скилл работает только на чтение — такие команды помечаются и не используются.
WRITE_PREFIXES = (
    "Create", "Modify", "Delete", "Set", "Move", "Rotate", "Lock", "Unlock",
    "Update", "Apply", "Import", "Export", "Reload", "Save", "Close", "Quit",
    "Publish", "Reserve", "Release", "Teamwork", "Change", "Rename", "Add",
    "Attach", "Detach", "Highlight", "Print", "Rebuild", "Fit", "Open",
    "Remove", "Show", "Connect", "Disconnect", "Generate", "Insert", "Cut",
    "Solid",
)

# Категории Tapir, которых нет в Archicad 25 как функций продукта:
# все их команды гарантированно вернут «requires Archicad N or newer».
COLLAPSED_CATEGORIES = {
    "Design Options Commands": "Варианты проекта появились в Archicad 27",
    "Keynote Commands": "Keynotes появились в Archicad 28",
    "MEP Commands": "Встроенный MEP появился в Archicad 28",
}

CATEGORY_RU = {
    "Application Commands": "Приложение",
    "Project Commands": "Проект",
    "Element Commands": "Элементы",
    "Element grouping Commands": "Группы элементов",
    "Favorites Commands": "Избранное",
    "Property Commands": "Свойства",
    "Classification Commands": "Классификации",
    "Attribute Commands": "Атрибуты",
    "IFC Commands": "IFC",
    "Library Commands": "Библиотеки",
    "Teamwork Commands": "Teamwork",
    "Navigator Commands": "Навигатор и документация",
    "Issue Management Commands": "Замечания (Issue Management)",
    "Revision Management Commands": "Ревизии",
    "Design Options Commands": "Варианты проекта (Design Options)",
    "Keynote Commands": "Keynotes",
    "MEP Commands": "MEP",
    "Solid Element Operation Commands": "Операции с твёрдыми телами",
    "Script UI Commands": "UI скриптов",
    "Developer Commands": "Для разработчиков",
}


def load_defs(src: str | None) -> list[dict]:
    if src:
        text = Path(src).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(DEFS_URL, timeout=60) as resp:
            text = resp.read().decode("utf-8")
    text = text.strip()
    body = text[text.index("=") + 1:].strip().rstrip(";")
    return json.loads(body)


def load_probe() -> dict:
    if not PROBE.exists():
        return {}
    return json.loads(PROBE.read_text(encoding="utf-8"))


def is_write(name: str) -> bool:
    return name.startswith(WRITE_PREFIXES)


def type_of(schema: dict) -> str:
    if not isinstance(schema, dict):
        return "?"
    if "$ref" in schema:
        return schema["$ref"].split("/")[-1]
    t = schema.get("type")
    if t == "array":
        return f"array<{type_of(schema.get('items', {}))}>"
    if "enum" in schema:
        shown = " | ".join(map(str, schema["enum"][:8]))
        return "enum: " + shown + (" …" if len(schema["enum"]) > 8 else "")
    return t or "object"


def params_lines(scheme: dict | None) -> list[str]:
    if not scheme:
        return ["Параметры: нет."]
    props = scheme.get("properties") or {}
    if not props:
        return ["Параметры: объект без обязательных полей."]
    required = set(scheme.get("required") or [])
    lines = ["Параметры:"]
    for name, sub in props.items():
        desc = re.sub(r"\s+", " ", (sub.get("description") or "").strip())
        opt = "" if name in required else " (опционально)"
        suffix = f" — {desc}" if desc else ""
        lines.append(f"- `{name}`: {type_of(sub)}{opt}{suffix}")
    return lines


def returns_line(scheme: dict | None) -> str:
    if not scheme:
        return "Возвращает: `ExecutionResult`"
    if "$ref" in scheme:
        return f"Возвращает: `{scheme['$ref'].split('/')[-1]}`"
    props = scheme.get("properties") or {}
    if props:
        return "Возвращает: " + ", ".join(f"`{k}`" for k in props)
    if "oneOf" in scheme:
        return "Возвращает: " + " | ".join(f"`{type_of(s)}`" for s in scheme["oneOf"])
    return "Возвращает: объект"


def status_line(name: str, probe: dict) -> str:
    runtime = (probe.get("runtime") or {}).get(name)
    registered = name in set(probe.get("registered") or [])
    if probe and not registered:
        return "Статус на сборке пользователя: **не зарегистрирована** в установленном Tapir."
    if not runtime:
        if is_write(name):
            return "Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md)."
        return "Статус на сборке пользователя: не проверялась."
    st = runtime.get("status")
    msg = runtime.get("message") or ""
    note = runtime.get("note") or ""
    tail = f" {note}" if note else ""
    write_tag = " Команда **записи** — скилл её не вызывает." if is_write(name) else ""
    if st == "ok":
        return f"Статус на сборке пользователя: **работает** (проверено).{write_tag}{tail}"
    if st == "version":
        return f"Статус на сборке пользователя: **недоступна** — {msg}{tail}"
    if st == "unsafe":
        return f"Статус: **не вызывать** — {msg}"
    if st == "error":
        return f"Статус на сборке пользователя: ошибка при проверке — {msg}{write_tag}{tail}"
    return f"Статус: {st} {msg}{tail}".strip()


def main() -> None:
    src = sys.argv[1] if len(sys.argv) > 1 else None
    cats = load_defs(src)
    probe = load_probe()
    info = probe.get("productInfo") or {}
    tapir_ver = probe.get("tapirVersion")

    total = sum(len(c["commands"]) for c in cats)
    head = [
        "# Справочник команд аддона Tapir",
        "",
        "Сгенерировано из `command_definitions.js` проекта"
        " [tapir-archicad-automation](https://github.com/ENZYME-APD/tapir-archicad-automation)"
        f" (ветка master, {total} команд).",
    ]
    if info:
        head.append(
            f"Статусы — по зондированию `scripts/probe_tapir.py` на Archicad "
            f"{info.get('version')} build {info.get('buildNumber')}, Tapir {tapir_ver}."
            + (" Команды записи проверены отдельно на копии проекта без сохранения;"
               " скилл их не вызывает." if probe.get("writeCommandsTested") else ""))
    head += [
        "",
        "Вызов любой команды — через штатную `API.ExecuteAddOnCommand`:",
        "",
        "```jsonc",
        '{ "command": "API.ExecuteAddOnCommand",',
        '  "parameters": {',
        '    "addOnCommandId": { "commandNamespace": "TapirCommand", "commandName": "GetStories" },',
        '    "addOnCommandParameters": { }   // параметры команды; можно опустить',
        "  } }",
        "```",
        "",
        "Ответ приходит внутри `result.addOnCommandResponse`. **Ловушка:** если команда",
        "недоступна в этой версии Archicad, внешний `succeeded` всё равно `true`, а",
        "ошибка лежит внутри: `addOnCommandResponse.error.message` = «requires",
        "Archicad N or newer». `ac.py tapir` разворачивает ответ и ловит это сам.",
        "",
        "Общие структуры такие же, как у штатного API: `Elements` = массив",
        '`{"elementId": {"guid": ...}}`, `AttributeIds` = массив',
        '`{"attributeId": {"guid": ...}}`, `PropertyIds` = массив',
        '`{"propertyId": {"guid": ...}}`.',
        "",
        "Команды, помеченные «запись», меняют проект — скилл их не вызывает.",
        "",
        "## Оглавление",
        "",
    ]
    for c in cats:
        ru = CATEGORY_RU.get(c["name"], c["name"])
        names = ", ".join(f"`{x['name']}`" for x in c["commands"])
        head.append(f"- **{ru}**: {names}")
    head.append("")

    body: list[str] = []
    for c in cats:
        ru = CATEGORY_RU.get(c["name"], c["name"])
        body.append(f"## {ru}")
        body.append("")
        if c["name"] in COLLAPSED_CATEGORIES:
            body.append(f"{COLLAPSED_CATEGORIES[c['name']]} — в Archicad 25 все команды"
                        " раздела возвращают «requires Archicad N or newer».")
            body.append("")
            for cmd in c["commands"]:
                desc = re.sub(r"\s+", " ", (cmd.get("description") or "").strip())
                body.append(f"- `{cmd['name']}` — {desc}")
            body.append("")
            continue
        for cmd in c["commands"]:
            name = cmd["name"]
            body.append(f"### TapirCommand.{name}")
            body.append("")
            desc = re.sub(r"\s+", " ", (cmd.get("description") or "").strip())
            if desc:
                body.append(desc)
                body.append("")
            body.extend(params_lines(cmd.get("inputScheme")))
            body.append("")
            body.append(returns_line(cmd.get("outputScheme")))
            body.append("")
            body.append(status_line(name, probe))
            body.append("")

    OUT.write_text("\n".join(head + body), encoding="utf-8")
    print(f"Команд: {total}; записано в {OUT}")


if __name__ == "__main__":
    main()
