"""Зондирование аддона Tapir: что реально работает на сборке пользователя.

Tapir регистрирует все свои команды в любой поддерживаемой версии Archicad,
поэтому `API.IsAddOnCommandAvailable` отвечает «да» даже на команды, которым
нужен Archicad 27/28/29. Узнать правду можно только реальным вызовом: тогда
внешний `succeeded` = true, а внутри `addOnCommandResponse.error.message`
лежит «requires Archicad N or newer».

Скрипт делает три вещи:
1. проверяет регистрацию всех известных команд (список ниже — из
   command_definitions.js Tapir, ветка master);
2. **безопасно** вызывает команды только-чтения на живом проекте с реальными
   параметрами и записывает статус: ok / version / error;
3. команды записи и заведомо опасные (Issue Management роняет Archicad 25,
   QuitArchicad, CloseProject, SaveProject, Teamwork*) не вызывает никогда.

Запуск: python probe_tapir.py [выходной.json]
По умолчанию пишет references/tapir_supported.json рядом со скиллом.
Дальше: python tools/gen_tapir_md.py — обновит справочник tapir-commands.md.
"""

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "http://127.0.0.1:19723"
DEFAULT_OUT = Path(__file__).parent.parent / "references" / "tapir_supported.json"

ALL_TAPIR_COMMANDS = {
    "Application Commands": [
        "GetAddOnVersion", "GetArchicadLocation", "QuitArchicad",
        "GetCurrentWindowType", "ChangeWindow", "GetUserGSID", "ShowAlert",
        "GetSpecialFolders",
    ],
    "Project Commands": [
        "GetProjectInfo", "GetProjectInfoFields", "SetProjectInfoField",
        "CreateProjectInfoFields", "DeleteProjectInfoFields", "GetStories",
        "SetStories", "GetHotlinks", "OpenProject", "CloseProject", "SaveProject",
        "GetCalculationUnits", "GetGeoLocation", "SetGeoLocation", "PrintView",
        "RebuildView",
    ],
    "Element Commands": [
        "GetSelectedElements", "GetElementsByType", "GetAllElements",
        "ChangeSelectionOfElements", "FilterElements", "GetDetailsOfElements",
        "SetDetailsOfElements", "Get3DBoundingBoxes",
        "GetSubelementsOfHierarchicalElements", "GetConnectedElements",
        "GetSectionElements", "GetRelationsOfElements", "GetZoneBoundaries",
        "UpdateZones", "GetCollisions", "HighlightElements", "MoveElements",
        "RotateElements", "DeleteElements", "LockElements", "UnlockElements",
        "GetGDLParametersOfElements", "SetGDLParametersOfElements", "CreateColumns",
        "CreateWalls", "CreateBeams", "CreateStairs", "CreateSlabs", "CreateWindows",
        "CreateDoors", "CreateOpenings", "CreateMorphs", "CreateRoofs",
        "CreateAssociativeDimensions", "CreateAssociativeDimensionsOnSection",
        "CreateWallThicknessDimensions", "GetDimensionData", "CreateZones",
        "CreatePolylines", "CreateLineElements", "CreateArcs", "CreateCircles",
        "CreateHotspots", "CreateHatches", "CreateSplines", "CreateObjects",
        "CreateLamps", "CreateMeshes", "CreateLabels", "CreateTexts", "ModifyWalls",
        "ModifyBeams", "ModifySlabs", "ModifyColumns", "ModifyWindows", "ModifyDoors",
        "ModifyMorphs", "ModifyRoofs", "ModifyMeshes", "ModifyObjects", "ModifyLamps",
        "GetElementPreviewImage", "GetRoomImage", "SetElementNotificationClient",
        "RemoveElementNotificationClient",
    ],
    "Element grouping Commands": [
        "CreateGroups", "GetGroupsOfElements", "GetElementsOfGroups",
        "GetSuspendGroupsMode", "SetSuspendGroupsMode",
    ],
    "Favorites Commands": [
        "GetFavoritesByType", "GetFavoritePreviewImage",
        "ApplyFavoritesToElementDefaults", "CreateFavoritesFromElements",
        "ImportFavorites", "ExportFavorites", "ApplyFavoritesToElements",
        "UpdateFavoritesFromElements", "RenameFavorites", "DeleteFavorites",
    ],
    "Property Commands": [
        "GetAllProperties", "GetPropertyValuesOfElements",
        "SetPropertyValuesOfElements", "GetPropertyValuesOfAttributes",
        "SetPropertyValuesOfAttributes", "CreatePropertyGroups",
        "DeletePropertyGroups", "CreatePropertyDefinitions",
        "DeletePropertyDefinitions", "UpdatePropertyDefinitions",
    ],
    "Classification Commands": [
        "GetClassificationsOfElements", "SetClassificationsOfElements",
        "CreateClassificationSystems", "CreateClassificationItems",
        "DeleteClassificationSystems", "DeleteClassificationItems",
    ],
    "Attribute Commands": [
        "GetAttributesByType", "DeleteAttributes", "CreateLayers",
        "CreateLayerCombinations", "CreateLines", "CreateFills",
        "CreateZoneCategories", "CreateMEPSystems", "CreatePenTables",
        "CreateProfiles", "CreateBuildingMaterials", "CreateComposites",
        "CreateSurfaces", "GetBuildingMaterialPhysicalProperties",
        "GetLayerCombinations", "GetLines", "GetFills", "GetZoneCategories",
        "GetMEPSystems", "GetPenTables", "GetProfiles", "GetComposites", "GetSurfaces",
        "GetLayers", "GetBuildingMaterials",
    ],
    "IFC Commands": [
        "IFCFileOperation", "GetElementsByIFCIds", "GetIFCIdsOfElements",
        "GetIFCTypeOfElements", "GetIFCPropertiesOfElements",
    ],
    "Library Commands": [
        "GetLibraries", "ReloadLibraries", "AddFilesToEmbeddedLibrary",
        "GetAvailableLibraryParts",
    ],
    "Teamwork Commands": [
        "TeamworkSend", "TeamworkReceive", "ReserveElements", "ReleaseElements",
    ],
    "Navigator Commands": [
        "PublishPublisherSet", "UpdateDrawings", "GetDatabaseIdFromNavigatorItemId",
        "CreateDetails", "CreateWorksheets", "CreateLayout", "CreateLayoutSubset",
        "CreateDrawings", "ChangeDrawingLink", "GetLayoutSettings",
        "SetLayoutSettings", "GetLayoutCustomScheme", "GetModelViewOptions",
        "GetViewSettings", "SetViewSettings", "GetView2DTransformations",
        "SetViewRotation", "CloneProjectMapItemToViewMap", "CreateViewsInViewMap",
        "CreateViewMapFolder", "Set3DCutPlanes", "FitInWindow", "CreateSections",
        "CreateInteriorElevations", "MoveNavigatorItem", "RenameNavigatorItem",
        "DeleteNavigatorItems", "GetNavigatorItemTree",
    ],
    "Issue Management Commands": [
        "CreateIssue", "DeleteIssue", "GetIssues", "AddCommentToIssue",
        "GetCommentsFromIssue", "AttachElementsToIssue", "DetachElementsFromIssue",
        "GetElementsAttachedToIssue", "ExportIssuesToBCF", "ImportIssuesFromBCF",
    ],
    "Revision Management Commands": [
        "GetRevisionIssues", "GetRevisionChanges", "GetDocumentRevisions",
        "GetCurrentRevisionChangesOfLayouts", "GetRevisionChangesOfElements",
    ],
    "Design Options Commands": [
        "GetDesignOptions", "GetDesignOptionSets", "GetDesignOptionCombinations",
        "GetElementsOfDesignOptions", "GetDesignOptionForElements",
        "CreateDesignOptionSets", "CreateDesignOptions",
        "CreateDesignOptionCombinations", "SetActiveDesignOptionsInCombinations",
        "MoveElementsToDesignOptions", "MoveDesignOptionsToAnotherSet",
    ],
    "Keynote Commands": [
        "GetKeynoteTree", "GetKeynoteAutoTexts", "CreateKeynoteFolders",
        "CreateKeynoteItems", "ModifyKeynoteFolders", "ModifyKeynoteItems",
        "DeleteKeynoteFolders", "DeleteKeynoteItems", "CreateKeynoteLabels",
    ],
    "MEP Commands": [
        "GetMEPElements", "GetMEPRoutingElements", "GetMEPPorts",
        "GetMEPDistributionSystems", "CreateMEPRoutingElements", "CreateMEPElements",
        "ModifyMEPRoutingElements", "ConnectMEPElements", "GetMEPPreferenceTables",
    ],
    "Solid Element Operation Commands": [
        "CreateSolidElementLinks", "RemoveSolidElementLinks", "GetSolidElementLinks",
    ],
    "Script UI Commands": [
        "ShowScriptUI", "GetScriptUIResult",
    ],
    "Developer Commands": [
        "GenerateDocumentation",
    ],
}

# Команды, которые нельзя вызывать при зондировании ни с какими параметрами.
UNSAFE = {
    "QuitArchicad": "закрывает Archicad",
    "CloseProject": "закрывает проект",
    "SaveProject": "сохраняет проект (запись на диск)",
    "ReloadLibraries": "перезагружает библиотеки (долго, меняет состояние)",
    "TeamworkSend": "отправляет изменения в Teamwork",
    "TeamworkReceive": "получает изменения из Teamwork",
    "GetScriptUIResult": "блокируется в ожидании UI",
    # Issue Management: вызов GetElementsAttachedToIssue с несуществующим GUID
    # уронил Archicad 25 build 5010 (соединение оборвано, процесс исчез).
    "GetIssues": "Issue Management на AC25 нестабилен — не трогать",
    "GetCommentsFromIssue": "Issue Management на AC25 нестабилен — не трогать",
    "GetElementsAttachedToIssue": "УРОНИЛ Archicad 25 — не вызывать",
    "GetRevisionIssues": "Issue Management на AC25 нестабилен — не трогать",
}


WRITE_PREFIXES = (
    "Create", "Modify", "Delete", "Set", "Move", "Rotate", "Lock", "Unlock",
    "Update", "Apply", "Import", "Export", "Reload", "Save", "Close", "Quit",
    "Publish", "Reserve", "Release", "Teamwork", "Change", "Rename", "Add",
    "Attach", "Detach", "Highlight", "Print", "Rebuild", "Fit", "Open",
    "Remove", "Show", "Connect", "Disconnect", "Generate", "Insert", "Cut",
    "Solid", "IFCFileOperation", "Clone",
)


def call(command: str, parameters: dict | None = None) -> dict:
    payload: dict = {"command": command}
    if parameters is not None:
        payload["parameters"] = parameters
    req = urllib.request.Request(
        API_URL, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def tapir(name: str, params: dict | None = None) -> dict:
    """Возвращает {"status": ok|version|error, "message": str, "response": ...}."""
    p: dict = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    try:
        r = call("API.ExecuteAddOnCommand", p)
    except urllib.error.URLError as e:
        return {"status": "error", "message": f"transport: {e}"}
    if not r.get("succeeded"):
        err = r.get("error") or {}
        return {"status": "error", "message": f"{err.get('code')}: {err.get('message')}"}
    resp = (r.get("result") or {}).get("addOnCommandResponse")
    if isinstance(resp, dict) and isinstance(resp.get("error"), dict) \
            and "message" in resp["error"]:
        msg = resp["error"]["message"]
        low = msg.lower()
        gated = ("requires" in low and "archicad" in low) \
            or "not supported for this ac version" in low \
            or "only supported in archicad" in low
        return {"status": "version" if gated else "error", "message": msg, "response": resp}
    return {"status": "ok", "message": "", "response": resp}


def elements_of(el_type: str, n: int = 3) -> list[dict]:
    r = call("API.GetElementsByType", {"elementType": el_type})
    if not r.get("succeeded"):
        return []
    return [{"elementId": {"guid": e["elementId"]["guid"]}}
            for e in r["result"]["elements"][:n]]


def attributes_of(attr_type: str, n: int = 3) -> list[dict]:
    r = call("API.GetAttributesByType", {"attributeType": attr_type})
    if not r.get("succeeded"):
        return []
    return r["result"]["attributeIds"][:n]


def property_ids(names: list[str]) -> list[dict]:
    r = call("API.GetPropertyIds", {"properties": [
        {"type": "BuiltIn", "nonLocalizedName": n} for n in names]})
    return [{"propertyId": p["propertyId"]}
            for p in r["result"]["properties"] if "propertyId" in p]


def build_safe_tests() -> list[tuple[str, dict | None]]:
    """Только чтение. Параметры — из живого проекта, чтобы схема прошла."""
    walls, zones, objs, slabs = (elements_of(t) for t in ("Wall", "Zone", "Object", "Slab"))
    any_el = walls or zones or objs or slabs
    props = property_ids(["General_Area"])
    tests: list[tuple[str, dict | None]] = [
        ("GetAddOnVersion", None), ("GetArchicadLocation", None),
        ("GetCurrentWindowType", None), ("GetUserGSID", None),
        ("GetProjectInfo", None), ("GetProjectInfoFields", None),
        ("GetStories", None), ("GetHotlinks", None),
        ("GetCalculationUnits", None), ("GetGeoLocation", None),
        ("GetSelectedElements", None), ("GetSuspendGroupsMode", None),
        ("GetAllProperties", None), ("GetLibraries", None),
        ("GetLayoutCustomScheme", None), ("GetModelViewOptions", None),
        ("GetRevisionChanges", None), ("GetDocumentRevisions", None),
        ("GetDesignOptions", None), ("GetDesignOptionSets", None),
        ("GetDesignOptionCombinations", None), ("GetKeynoteTree", None),
        ("GetMEPDistributionSystems", None),
        ("GetAvailableLibraryParts", {}), ("GetSectionElements", {}),
        ("GetView2DTransformations", {"databases": []}),
        ("GetCurrentRevisionChangesOfLayouts", {"layoutDatabaseIds": []}),
        ("GetFavoritesByType", {"elementType": "Wall"}),
        ("GetElementsByType", {"elementType": "Wall", "filters": ["IsVisibleByLayer"]}),
        ("GetAllElements", {"filters": ["OnActualFloor"]}),
    ]
    if any_el:
        tests += [
            ("GetDetailsOfElements", {"elements": any_el}),
            ("Get3DBoundingBoxes", {"elements": any_el}),
            ("FilterElements", {"elements": any_el, "filters": ["IsVisibleByLayer"]}),
            ("GetSubelementsOfHierarchicalElements", {"elements": any_el}),
            ("GetIFCIdsOfElements", {"elements": any_el}),
            ("GetIFCTypeOfElements", {"elements": any_el}),
            ("GetIFCPropertiesOfElements", {"elements": any_el[:1]}),
            ("GetGroupsOfElements", {"elements": any_el}),
            ("GetClassificationsOfElements",
             {"elements": any_el, "classificationSystemIds": []}),
            ("GetGDLParametersOfElements", {"elements": objs or any_el}),
            ("GetDimensionData", {"elements": elements_of("Dimension") or any_el}),
        ]
        if props:
            tests.append(("GetPropertyValuesOfElements",
                          {"elements": any_el, "properties": props}))
    if walls:
        tests.append(("GetConnectedElements",
                      {"elements": walls, "connectedElementType": "Window"}))
    if walls and slabs:
        tests.append(("GetCollisions",
                      {"elementsGroup1": walls[:2], "elementsGroup2": slabs[:2]}))
    if zones:
        tests.append(("GetZoneBoundaries", {"zoneElementId": zones[0]["elementId"]}))
    for cmd, attr_type in [
        ("GetLayers", "Layer"), ("GetComposites", "Composite"),
        ("GetBuildingMaterials", "BuildingMaterial"),
        ("GetBuildingMaterialPhysicalProperties", "BuildingMaterial"),
        ("GetZoneCategories", "ZoneCategory"), ("GetSurfaces", "Surface"),
        ("GetProfiles", "Profile"), ("GetLayerCombinations", "LayerCombination"),
        ("GetFills", "Fill"), ("GetLines", "Line"), ("GetPenTables", "PenTable"),
        ("GetMEPSystems", "MEPSystem"),
    ]:
        ids = attributes_of(attr_type)
        if ids:
            tests.append((cmd, {"attributeIds": ids}))
    bmat = attributes_of("BuildingMaterial")
    if bmat and props:
        tests.append(("GetPropertyValuesOfAttributes",
                      {"attributeIds": bmat, "properties": props}))
    return tests


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    try:
        info = call("API.GetProductInfo")["result"]
    except urllib.error.URLError as e:
        print(json.dumps({"error": f"Archicad API недоступен ({e}). Archicad запущен?"},
                         ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    ver = tapir("GetAddOnVersion")
    if ver["status"] != "ok":
        print(json.dumps({"error": "Tapir не установлен или не отвечает: " + ver["message"]},
                         ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    tapir_version = ver["response"].get("version")
    print(f"Archicad {info['version']} build {info['buildNumber']}, Tapir {tapir_version}")

    registered, not_registered = [], []
    for names in ALL_TAPIR_COMMANDS.values():
        for name in names:
            r = call("API.IsAddOnCommandAvailable", {"addOnCommandId": {
                "commandNamespace": "TapirCommand", "commandName": name}})
            ok = bool(r.get("succeeded")) and bool((r.get("result") or {}).get("available"))
            (registered if ok else not_registered).append(name)
    print(f"Зарегистрировано: {len(registered)}, не зарегистрировано: {len(not_registered)}")

    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    # Статусы команд записи получены отдельной ручной проверкой (на копии проекта
    # без сохранения) — зонд их не трогает, поэтому переносим из прошлого файла.
    runtime: dict[str, dict] = {}
    previous: dict = {}
    if out_path.exists():
        try:
            previous = json.loads(out_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            previous = {}
    for name, entry in (previous.get("runtime") or {}).items():
        if name.startswith(WRITE_PREFIXES):
            runtime[name] = entry
    for name, why in UNSAFE.items():
        runtime[name] = {"status": "unsafe", "message": why}
    tested = set(runtime)
    for name, params in build_safe_tests():
        if name in tested:
            continue
        tested.add(name)
        r = tapir(name, params)
        runtime[name] = {"status": r["status"], "message": r["message"]}
        mark = {"ok": "OK  ", "version": "VER ", "error": "ERR "}[r["status"]]
        print(f"  {mark} {name}" + (f" — {r['message']}" if r["message"] else ""))

    out_path.write_text(json.dumps({
        "productInfo": info,
        "tapirVersion": tapir_version,
        "registered": registered,
        "notRegistered": not_registered,
        "runtime": runtime,
        "writeCommandsTested": bool(previous.get("writeCommandsTested")),
        "note": "status: ok — работает; version — требует более новый Archicad; "
                "error — ошибка при проверке (см. message/note); unsafe — не вызывать. "
                "Команды записи зонд не вызывает — их статусы перенесены из прошлой "
                "ручной проверки; скилл их не использует.",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    counts: dict[str, int] = {}
    for v in runtime.values():
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    print(f"Итог по проверенным: {counts}")
    print(f"Сохранено в {out_path}")


if __name__ == "__main__":
    main()
