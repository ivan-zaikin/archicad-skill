# Справочник команд аддона Tapir

Сгенерировано из `command_definitions.js` проекта [tapir-archicad-automation](https://github.com/ENZYME-APD/tapir-archicad-automation) (ветка master, 236 команд).
Статусы — по зондированию `scripts/probe_tapir.py` на Archicad 25 build 5010, Tapir 1.5.8. Команды записи проверены отдельно на копии проекта без сохранения; скилл их не вызывает.

Вызов любой команды — через штатную `API.ExecuteAddOnCommand`:

```jsonc
{ "command": "API.ExecuteAddOnCommand",
  "parameters": {
    "addOnCommandId": { "commandNamespace": "TapirCommand", "commandName": "GetStories" },
    "addOnCommandParameters": { }   // параметры команды; можно опустить
  } }
```

Ответ приходит внутри `result.addOnCommandResponse`. **Ловушка:** если команда
недоступна в этой версии Archicad, внешний `succeeded` всё равно `true`, а
ошибка лежит внутри: `addOnCommandResponse.error.message` = «requires
Archicad N or newer». `ac.py tapir` разворачивает ответ и ловит это сам.

Общие структуры такие же, как у штатного API: `Elements` = массив
`{"elementId": {"guid": ...}}`, `AttributeIds` = массив
`{"attributeId": {"guid": ...}}`, `PropertyIds` = массив
`{"propertyId": {"guid": ...}}`.

Команды, помеченные «запись», меняют проект — скилл их не вызывает.

## Оглавление

- **Приложение**: `GetAddOnVersion`, `GetArchicadLocation`, `QuitArchicad`, `GetCurrentWindowType`, `ChangeWindow`, `GetUserGSID`, `ShowAlert`, `GetSpecialFolders`
- **Проект**: `GetProjectInfo`, `GetProjectInfoFields`, `SetProjectInfoField`, `CreateProjectInfoFields`, `DeleteProjectInfoFields`, `GetStories`, `SetStories`, `GetHotlinks`, `OpenProject`, `CloseProject`, `SaveProject`, `GetCalculationUnits`, `GetGeoLocation`, `SetGeoLocation`, `PrintView`, `RebuildView`
- **Элементы**: `GetSelectedElements`, `GetElementsByType`, `GetAllElements`, `ChangeSelectionOfElements`, `FilterElements`, `GetDetailsOfElements`, `SetDetailsOfElements`, `Get3DBoundingBoxes`, `GetSubelementsOfHierarchicalElements`, `GetConnectedElements`, `GetSectionElements`, `GetRelationsOfElements`, `GetZoneBoundaries`, `UpdateZones`, `GetCollisions`, `HighlightElements`, `MoveElements`, `RotateElements`, `DeleteElements`, `LockElements`, `UnlockElements`, `GetGDLParametersOfElements`, `SetGDLParametersOfElements`, `CreateColumns`, `CreateWalls`, `CreateBeams`, `CreateStairs`, `CreateSlabs`, `CreateWindows`, `CreateDoors`, `CreateOpenings`, `CreateMorphs`, `CreateRoofs`, `CreateAssociativeDimensions`, `CreateAssociativeDimensionsOnSection`, `CreateWallThicknessDimensions`, `GetDimensionData`, `CreateZones`, `CreatePolylines`, `CreateLineElements`, `CreateArcs`, `CreateCircles`, `CreateHotspots`, `CreateHatches`, `CreateSplines`, `CreateObjects`, `CreateLamps`, `CreateMeshes`, `CreateLabels`, `CreateTexts`, `ModifyWalls`, `ModifyBeams`, `ModifySlabs`, `ModifyColumns`, `ModifyWindows`, `ModifyDoors`, `ModifyMorphs`, `ModifyRoofs`, `ModifyMeshes`, `ModifyObjects`, `ModifyLamps`, `GetElementPreviewImage`, `GetRoomImage`, `SetElementNotificationClient`, `RemoveElementNotificationClient`
- **Группы элементов**: `CreateGroups`, `GetGroupsOfElements`, `GetElementsOfGroups`, `GetSuspendGroupsMode`, `SetSuspendGroupsMode`
- **Избранное**: `GetFavoritesByType`, `GetFavoritePreviewImage`, `ApplyFavoritesToElementDefaults`, `CreateFavoritesFromElements`, `ImportFavorites`, `ExportFavorites`, `ApplyFavoritesToElements`, `UpdateFavoritesFromElements`, `RenameFavorites`, `DeleteFavorites`
- **Свойства**: `GetAllProperties`, `GetPropertyValuesOfElements`, `SetPropertyValuesOfElements`, `GetPropertyValuesOfAttributes`, `SetPropertyValuesOfAttributes`, `CreatePropertyGroups`, `DeletePropertyGroups`, `CreatePropertyDefinitions`, `DeletePropertyDefinitions`, `UpdatePropertyDefinitions`
- **Классификации**: `GetClassificationsOfElements`, `SetClassificationsOfElements`, `CreateClassificationSystems`, `CreateClassificationItems`, `DeleteClassificationSystems`, `DeleteClassificationItems`
- **Атрибуты**: `GetAttributesByType`, `DeleteAttributes`, `CreateLayers`, `CreateLayerCombinations`, `CreateLines`, `CreateFills`, `CreateZoneCategories`, `CreateMEPSystems`, `CreatePenTables`, `CreateProfiles`, `CreateBuildingMaterials`, `CreateComposites`, `CreateSurfaces`, `GetBuildingMaterialPhysicalProperties`, `GetLayerCombinations`, `GetLines`, `GetFills`, `GetZoneCategories`, `GetMEPSystems`, `GetPenTables`, `GetProfiles`, `GetComposites`, `GetSurfaces`, `GetLayers`, `GetBuildingMaterials`
- **IFC**: `IFCFileOperation`, `GetElementsByIFCIds`, `GetIFCIdsOfElements`, `GetIFCTypeOfElements`, `GetIFCPropertiesOfElements`
- **Библиотеки**: `GetLibraries`, `ReloadLibraries`, `AddFilesToEmbeddedLibrary`, `GetAvailableLibraryParts`
- **Teamwork**: `TeamworkSend`, `TeamworkReceive`, `ReserveElements`, `ReleaseElements`
- **Навигатор и документация**: `PublishPublisherSet`, `UpdateDrawings`, `GetDatabaseIdFromNavigatorItemId`, `CreateDetails`, `CreateWorksheets`, `CreateLayout`, `CreateLayoutSubset`, `CreateDrawings`, `ChangeDrawingLink`, `GetLayoutSettings`, `SetLayoutSettings`, `GetLayoutCustomScheme`, `GetModelViewOptions`, `GetViewSettings`, `SetViewSettings`, `GetView2DTransformations`, `SetViewRotation`, `CloneProjectMapItemToViewMap`, `CreateViewsInViewMap`, `CreateViewMapFolder`, `Set3DCutPlanes`, `FitInWindow`, `CreateSections`, `CreateInteriorElevations`, `MoveNavigatorItem`, `RenameNavigatorItem`, `DeleteNavigatorItems`, `GetNavigatorItemTree`
- **Замечания (Issue Management)**: `CreateIssue`, `DeleteIssue`, `GetIssues`, `AddCommentToIssue`, `GetCommentsFromIssue`, `AttachElementsToIssue`, `DetachElementsFromIssue`, `GetElementsAttachedToIssue`, `ExportIssuesToBCF`, `ImportIssuesFromBCF`
- **Ревизии**: `GetRevisionIssues`, `GetRevisionChanges`, `GetDocumentRevisions`, `GetCurrentRevisionChangesOfLayouts`, `GetRevisionChangesOfElements`
- **Варианты проекта (Design Options)**: `GetDesignOptions`, `GetDesignOptionSets`, `GetDesignOptionCombinations`, `GetElementsOfDesignOptions`, `GetDesignOptionForElements`, `CreateDesignOptionSets`, `CreateDesignOptions`, `CreateDesignOptionCombinations`, `SetActiveDesignOptionsInCombinations`, `MoveElementsToDesignOptions`, `MoveDesignOptionsToAnotherSet`
- **Keynotes**: `GetKeynoteTree`, `GetKeynoteAutoTexts`, `CreateKeynoteFolders`, `CreateKeynoteItems`, `ModifyKeynoteFolders`, `ModifyKeynoteItems`, `DeleteKeynoteFolders`, `DeleteKeynoteItems`, `CreateKeynoteLabels`
- **MEP**: `GetMEPElements`, `GetMEPRoutingElements`, `GetMEPPorts`, `GetMEPDistributionSystems`, `CreateMEPRoutingElements`, `CreateMEPElements`, `ModifyMEPRoutingElements`, `ConnectMEPElements`, `GetMEPPreferenceTables`
- **Операции с твёрдыми телами**: `CreateSolidElementLinks`, `RemoveSolidElementLinks`, `GetSolidElementLinks`
- **UI скриптов**: `ShowScriptUI`, `GetScriptUIResult`
- **Для разработчиков**: `GenerateDocumentation`

## Приложение

### TapirCommand.GetAddOnVersion

Retrieves the version of the Tapir Additional JSON Commands Add-On.

Параметры: нет.

Возвращает: `version`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetArchicadLocation

Retrieves the location of the currently running Archicad executable.

Параметры: нет.

Возвращает: `archicadLocation`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.QuitArchicad

Performs a quit operation on the currently running Archicad instance.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — закрывает Archicad

### TapirCommand.GetCurrentWindowType

Returns the type of the current (active) window.

Параметры: нет.

Возвращает: `currentWindowType`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.ChangeWindow

Changes the current (active) window to the given window.

Параметры: объект без обязательных полей.

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetUserGSID

Get the current registered User-GSID and OrganizationsID. Requires Archicad 27 or later.

Параметры: нет.

Возвращает: `userId`, `organizationIds`

Статус на сборке пользователя: **недоступна** — GetUserGSID requires Archicad 27 or later.

### TapirCommand.ShowAlert

Display a dialog with up to three buttons.

Параметры:
- `alertType`: enum: information | warning | error — The type of the alert dialog.
- `title`: string — The title of the alert dialog.
- `message`: string — The main message text.
- `subMessage`: string (опционально) — Optional smaller sub-message text below the main message.
- `button1`: string — Label for the first (default) button.
- `button2`: string (опционально) — Label for the second button (e.g. Cancel).
- `button3`: string (опционально) — Label for the optional third button.

Возвращает: `clickedButton`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetSpecialFolders

Retrieves the filesystem paths of the special folders of the running Archicad (preferences, cache, data, temporary, application, defaults, templates, help, embedded project library, etc.).

Параметры:
- `folderTypes`: array<SpecialFolderType> — The types of the special folders to retrieve.

Возвращает: `folderPaths`

Статус на сборке пользователя: не проверялась.

## Проект

### TapirCommand.GetProjectInfo

Retrieves information about the currently loaded project.

Параметры: нет.

Возвращает: `isUntitled`, `isTeamwork`, `projectLocation`, `projectPath`, `projectName`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetProjectInfoFields

Retrieves the names and values of all project info fields.

Параметры: нет.

Возвращает: `fields`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetProjectInfoField

Sets the value of a project info field.

Параметры:
- `projectInfoId`: string — The id of the project info field.
- `projectInfoValue`: string — The new value of the project info field. An empty string clears the field.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.CreateProjectInfoFields

Creates one or more custom project info fields.

Параметры:
- `projectInfoFields`: array<object> — Array of custom project info fields to create.

Возвращает: `fields`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает; id поля — в ответе (autotext-…), в GetProjectInfoFields оно не видно

### TapirCommand.DeleteProjectInfoFields

Deletes one or more custom project info fields. Hardcoded fields cannot be deleted.

Параметры:
- `projectInfoIds`: array<string> — List of project info field ids to delete. Only custom fields (ids starting with 'autotext-') can be deleted.

Возвращает: `executionResults`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetStories

Retrieves information about the story sructure of the currently loaded project.

Параметры: нет.

Возвращает: `firstStory`, `lastStory`, `actStory`, `skipNullFloor`, `stories`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetStories

Sets the story sructure of the currently loaded project.

Параметры:
- `stories`: StoriesSettings

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetHotlinks

Gets the file system locations (path) of the hotlink modules. The hotlinks can have tree hierarchy in the project.

Параметры: нет.

Возвращает: `hotlinks`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.OpenProject

Opens the given project.

Параметры:
- `projectFilePath`: string — The target project file to open.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.CloseProject

Closes the currently opened project.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — закрывает проект

### TapirCommand.SaveProject

Saves the currently opened project.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — сохраняет проект (запись на диск)

### TapirCommand.GetCalculationUnits

Gets the project calculation units.

Параметры: нет.

Возвращает: `length`, `area`, `volume`, `angle`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetGeoLocation

Gets the project location details.

Параметры: нет.

Возвращает: `projectLocation`, `surveyPoint`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetGeoLocation

Sets the project location details.

Параметры:
- `projectLocation`: object (опционально)
- `surveyPoint`: object (опционально)

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.PrintView

Prints from the current view.

Параметры:
- `grid`: boolean (опционально) — Print the grid. The default is false.
- `fixText`: boolean (опционально) — Use fixed text size. The default is false.
- `scale`: integer (опционально) — Print scale. The default is 100.
- `printArea`: enum: currentView | entireDrawing | marquee (опционально) — The area to print. The default is 'currentView'.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.RebuildView

Rebuilds the current view.

Параметры:
- `regenerate`: boolean (опционально) — Regenerate the view. The default is false, meaning the view will not be regenerated, but rebuilt.

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

## Элементы

### TapirCommand.GetSelectedElements

Gets the list of the currently selected elements.

Параметры: нет.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetElementsByType

Returns the identifier of every element of the given type on the plan. It works for any type. Use the optional filter parameter for filtering.

Параметры:
- `elementType`: ElementType
- `filters`: array<ElementFilter> (опционально)
- `databases`: Databases (опционально)

Возвращает: `ElementsWithExecutionResultsOrError`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetAllElements

Returns the identifier of all elements on the plan. Use the optional filter parameter for filtering.

Параметры:
- `filters`: array<ElementFilter> (опционально)
- `databases`: Databases (опционально)

Возвращает: `ElementsWithExecutionResultsOrError`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.ChangeSelectionOfElements

Adds/removes a number of elements to/from the current selection.

Параметры:
- `addElementsToSelection`: Elements (опционально)
- `removeElementsFromSelection`: Elements (опционально)

Возвращает: `executionResultsOfAddToSelection`, `executionResultsOfRemoveFromSelection`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает (добавить/снять выделение)

### TapirCommand.FilterElements

Tests an elements by the given criterias.

Параметры:
- `elements`: Elements
- `filters`: array<ElementFilter> (опционально)

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetDetailsOfElements

Gets the details of the given elements (geometry parameters etc).

Параметры:
- `elements`: Elements

Возвращает: `detailsOfElements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetDetailsOfElements

Sets the details of the given elements (floor, layer, order etc).

Параметры:
- `elementsWithDetails`: array<object> — The elements with parameters.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.Get3DBoundingBoxes

Get the 3D bounding box of elements. The bounding box is calculated from the global origin in the 3D view. The output is the array of the bounding boxes respective to the input array of elements.

Параметры:
- `elements`: Elements

Возвращает: `boundingBoxes3D`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetSubelementsOfHierarchicalElements

Gets the subelements of the given hierarchical elements.

Параметры:
- `elements`: Elements

Возвращает: `subelements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetConnectedElements

Gets the elements hosted by (connected to) the given owner elements, filtered to the given element type: for example the Windows or Doors of a Wall, the frames, panels, junctions and accessories of a Curtain Wall, the risers, treads and structures of a Stair, or the posts, rails and panels of a Railing.

Параметры:
- `elements`: Elements — The owner (host) elements whose connected elements are collected, e.g. Walls, Curtain Walls, Stairs or Railings.
- `connectedElementType`: ElementType — The type of the connected elements to collect, e.g. Window or Door for a Wall owner, or a subelement type of a Curtain Wall, Stair or Railing owner.

Возвращает: `ConnectedElementsOrError`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetSectionElements

Gets the elements drawn in the given section, elevation or interior elevation databases, each with the owner element it was generated from. This is the only command that returns raw section element identifiers - every other listing command converts them to their owner - so it is the way to obtain the sectionElementId that CreateAssociativeDimensionsOnSection requires.

Параметры:
- `databases`: Databases (опционально) — The section, elevation or interior elevation databases to list the section elements of. If omitted, the current database is used.

Возвращает: `sectionElements`, `executionResultForDatabases`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetRelationsOfElements

Gets the type-specific relations of the given elements: endpoint and reference line connections of walls, beams and beam segments, boundary elements and boundary sections of zones, the zones on the two sides of windows, doors, skylights and curtain wall panels, and the zones connected to roofs and shells. Available from Archicad 26.

Параметры:
- `elements`: Elements
- `otherElementType`: ElementType (опционально) — Optional filter: only relations to elements of this type are returned.

Возвращает: `relations`

Статус на сборке пользователя: не проверялась.

### TapirCommand.GetZoneBoundaries

Gets the boundaries of the given Zones (connected elements, neighbour zones, etc.). Accepts either a single zoneElementId or a list of zones. Prefer the list: the expensive boundary recalculation runs once per call, so querying many Zones in one call is much faster than calling the command once per Zone.

Параметры:
- `zoneElementId`: ElementId (опционально) — The identifier of a single Zone. Prefer the zones array: querying many Zones in one call is much faster than one call per Zone.
- `zones`: Elements (опционально) — A list of Zones. Only one of zoneElementId and zones can be given.

Возвращает: `ZoneBoundariesOrError` | `ZoneBoundariesOfZonesWrapper`

Статус на сборке пользователя: **недоступна** — This command is only supported in ArchiCAD 28 or later.

### TapirCommand.UpdateZones

Updates all Zones (recalculates their geometry, updates their Zone Stamps and the connected elements).

Параметры:
- `keepStampPosition`: boolean (опционально) — Keep the position of the Zone Stamps. The default is true.
- `undoTopTrim`: boolean (опционально) — Undo the trimming of the top of the Zones. The default is false.
- `undoBottomTrim`: boolean (опционально) — Undo the trimming of the bottom of the Zones. The default is false.

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает (пересчёт всех зон)

### TapirCommand.GetCollisions

Detect collisions between the given two groups of elements.

Параметры:
- `elementsGroup1`: Elements
- `elementsGroup2`: Elements
- `settings`: object (опционально)

Возвращает: `collisions`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.HighlightElements

Highlights the elements given in the elements array. In case of empty elements array removes all previously set highlights.

Параметры:
- `elements`: Elements
- `highlightedColors`: array<array<integer>> — A list of colors to highlight elements.
- `wireframe3D`: boolean (опционально) — Optional parameter. Switch non highlighted elements in the 3D window to wireframe.
- `nonHighlightedColor`: array<integer> (опционально) — Optional parameter. Color of the non highlighted elements as an [r, g, b, a] array. Each component must be in the 0-255 range.

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **недоступна** — HighlightElements command is not supported for this AC version.

### TapirCommand.MoveElements

Moves elements with a given vector.

Параметры:
- `elementsWithMoveVectors`: array<object> — The elements with move vector pairs.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.RotateElements

Rotates elements around a reference point.

Параметры:
- `elementsWithRotations`: array<object> — The elements with rotation settings.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeleteElements

Deletes elements.

Параметры:
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. 3D-элементы удаляет; 2D (линии, дуги, штриховки, текст, размеры, сплайны, хотспоты) — success:true, но элементы остаются

### TapirCommand.LockElements

Locks the given elements. Manual lock, not teamwork!

Параметры:
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.UnlockElements

Unlocks the given elements. Manual lock, not teamwork!

Параметры:
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetGDLParametersOfElements

Gets all the GDL parameters (name, type, value) of the given elements.

Параметры:
- `elements`: Elements

Возвращает: `gdlParametersOfElements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetGDLParametersOfElements

Sets the given GDL parameters of the given elements.

Параметры:
- `elementsWithGDLParameters`: array<object> — The elements with GDL parameters dictionary pairs.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateColumns

Creates Column elements based on the given parameters.

Параметры:
- `columnsData`: array<object> — Array of data to create Columns.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateWalls

Creates Wall elements based on the given parameters.

Параметры:
- `wallsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateBeams

Creates Beam elements based on the given parameters.

Параметры:
- `beamsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает

### TapirCommand.CreateStairs

Creates Stair elements based on the given baseline and parameters.

Параметры:
- `stairsData`: array<object> — Array of data to create Stair elements.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateSlabs

Creates Slab elements based on the given parameters.

Параметры:
- `slabsData`: array<object> — Array of data to create Slabs.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateWindows

Creates Window elements in host walls based on the given parameters.

Параметры:
- `windowsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: ошибка при проверке — Failed to create window. Команда **записи** — скилл её не вызывает. на AC25 не удалось ни с параметрами, ни с favoriteName («Failed to create window»)

### TapirCommand.CreateDoors

Creates Door elements in host walls based on the given parameters.

Параметры:
- `doorsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: ошибка при проверке — Failed to create door. Команда **записи** — скилл её не вызывает. на AC25 не удалось ни с параметрами, ни с favoriteName («Failed to create door»)

### TapirCommand.CreateOpenings

Creates Opening elements in the given host elements.

Параметры:
- `openingsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateMorphs

Creates Morph elements from simple box definitions.

Параметры:
- `morphsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateRoofs

Creates Roof elements based on footprint, level and roof profile data. Creates a multi-plane roof by default; pass 'pivotLine' (and optionally 'angle') to create a single-plane roof instead.

Параметры:
- `roofsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает: и односкатная (pivotLine+angle), и многоскатная (levels)

### TapirCommand.CreateAssociativeDimensions

Creates associative linear dimensions from explicit witness point references.

Параметры:
- `dimensionsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateAssociativeDimensionsOnSection

Creates associative linear dimensions on section elements using common wall, slab, beam, column and opening presets.

Параметры:
- `dimensionsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: ошибка при проверке — The referenced 'sectionElementId' is not a valid section element. Команда **записи** — скилл её не вызывает. нужен guid элемента, нарисованного в базе разреза (GetSectionElements), а не маркера разреза

### TapirCommand.CreateWallThicknessDimensions

Creates associative wall thickness dimensions for the given walls.

Параметры:
- `dimensionsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetDimensionData

Gets witness point data (coordinates, measured values) from existing dimension chains.

Параметры:
- `elements`: array<object> — The identifier of the dimension elements.

Возвращает: `dimensionsData`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.CreateZones

Creates Zone elements based on the given parameters.

Параметры:
- `zonesData`: array<object> — Array of data to create Zones.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreatePolylines

Creates Polyline elements based on the given parameters.

Параметры:
- `polylinesData`: array<object> — Array of data to create Polylines.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateLineElements

Creates Line elements based on the given parameters.

Параметры:
- `linesData`: array<object> — Array of data to create Lines.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateArcs

Creates Arc elements based on the given parameters.

Параметры:
- `arcsData`: array<object> — Array of data to create Arcs.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateCircles

Creates Circle elements based on the given parameters.

Параметры:
- `circlesData`: array<object> — Array of data to create Circles.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateHotspots

Creates Hotspot elements based on the given parameters.

Параметры:
- `hotspotsData`: array<object> — Array of data to create Hotspots.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateHatches

Creates Hatch elements based on the given parameters.

Параметры:
- `hatchesData`: array<object> — Array of data to create Hatches.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateSplines

Creates Spline elements based on the given parameters.

Параметры:
- `splinesData`: array<object> — Array of data to create Splines. Only auto-smoothed curves are supported (bezier handle positions are calculated automatically by Archicad from the point positions).

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateObjects

Creates Object elements based on the given parameters.

Параметры:
- `objectsData`: array<object> — Array of data to create Objects.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает; libraryPartName — точное documentName библиотечного элемента (см. GetAvailableLibraryParts), короткие имена вроде «Стол» не находятся

### TapirCommand.CreateLamps

Creates Lamp elements based on the given parameters.

Параметры:
- `lampsData`: array<object> — Array of data to create Lamps.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает с точным documentName светильника (напр. «Люстра 25»)

### TapirCommand.CreateMeshes

Creates Mesh elements based on the given parameters.

Параметры:
- `meshesData`: array<object> — Array of data to create Meshes.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateLabels

Creates Label elements based on the given parameters.

Параметры:
- `labelsData`: array<object> — Array of data to create Labels.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает только с favoriteName; без него «Failed to create new Label»

### TapirCommand.CreateTexts

Creates standalone Text elements based on the given parameters.

Параметры:
- `textsData`: array<object> — Array of data to create Texts.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyWalls

Modifies Wall elements based on the given parameters.

Параметры:
- `wallsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyBeams

Modifies Beam elements based on the given parameters.

Параметры:
- `beamsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. геометрия (level/координаты) меняется, сечение (width/height) — «Failed to modify beam cross section»

### TapirCommand.ModifySlabs

Modifies Slab elements based on the given parameters.

Параметры:
- `slabsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyColumns

Modifies Column elements based on the given parameters.

Параметры:
- `columnsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyWindows

Modifies Window elements based on the given parameters.

Параметры:
- `windowsWithDetails`: array<object>

Возвращает: `executionResults`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ModifyDoors

Modifies Door elements based on the given parameters.

Параметры:
- `doorsWithDetails`: array<object>

Возвращает: `executionResults`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ModifyMorphs

Modifies Morph elements based on the given parameters.

Параметры:
- `morphsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyRoofs

Modifies multi-plane Roof elements based on the given parameters.

Параметры:
- `roofsWithDetails`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. только многоскатные крыши (levels); односкатная — «Only multi-plane roofs are supported»

### TapirCommand.ModifyMeshes

Modifies the attributes of Mesh elements based on the given parameters.

Параметры:
- `meshesData`: array<object> — Array of meshes to modify.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyObjects

Modifies Object elements based on the given parameters.

Параметры:
- `objectsWithDetails`: array<object> — Array of elements to modify, with the fields to change. Only provided fields are changed; omitted fields are left as-is.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ModifyLamps

Modifies Lamp elements based on the given parameters.

Параметры:
- `lampsWithDetails`: array<object> — Array of elements to modify, with the fields to change. Only provided fields are changed; omitted fields are left as-is.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetElementPreviewImage

Returns the preview image of the given element.

Параметры:
- `elementId`: ElementId
- `imageType`: enum: 2D | Section | 3D (опционально) — The type of the preview image. Default is 3D.
- `format`: enum: png | jpg (опционально) — The image format. Default is png.
- `width`: integer (опционально) — The width of the preview image in pixels. Default is 128.
- `height`: integer (опционально) — The height of the preview image in pixels. Default is 128.

Возвращает: `previewImage`

Статус на сборке пользователя: не проверялась.

### TapirCommand.GetRoomImage

Returns the room image of the given zone.

Параметры:
- `zoneId`: ElementId
- `format`: enum: png | jpg (опционально) — The image format. Default is png.
- `width`: integer (опционально) — The width of the preview image in pixels. Default is 256.
- `height`: integer (опционально) — The height of the preview image in pixels. Default is 256.
- `offset`: number (опционально) — Offset of the clip polygon from the edge of the zone. Default is 0.001.
- `scale`: number (опционально) — Scale of the view (e.g. 0.005 for 1:200). Default is 0.005.
- `backgroundColor`: ColorRGB (опционально) — Background color of the generated image. Default is white (1.0, 1.0, 1.0).

Возвращает: `roomImage`

Статус на сборке пользователя: не проверялась.

### TapirCommand.SetElementNotificationClient

Sets up a new notification client to receive element events.

Параметры:
- `host`: string (опционально) — The host address of the notification client. If not provided, localhost is used.
- `port`: integer — The port number of the notification client.
- `notifyOnNewElement`: boolean (опционально) — Notify on creation of a new element. Optional parameter, by default true.
- `notifyOnModificationOfAnElement`: boolean (опционально) — Notify on modification/deletion of an element. Optional parameter, by default true.
- `notifyOnReservationChanges`: boolean (опционально) — Notify on reservation changes of an element. Optional parameter, by default true.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.RemoveElementNotificationClient

Removes an element notification client.

Параметры:
- `host`: string (опционально) — The host address of the notification client. If not provided, localhost is used.
- `port`: integer — The port number of the notification client.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

## Группы элементов

### TapirCommand.CreateGroups

Creates groups of the passed elements

Параметры:
- `elementGroups`: array<ElementGroupParameters> — A list of element groups to create.

Возвращает: `groupGuids`

Статус на сборке пользователя: ошибка при проверке — The Create Groups command is not supported in Archicad 25 or older. Команда **записи** — скилл её не вызывает. «not supported in Archicad 25 or older»

### TapirCommand.GetGroupsOfElements

Gets the identifier of the group that directly contains each given element. Returns an error for elements that are not part of any group.

Параметры:
- `elements`: Elements

Возвращает: `groupGuids`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetElementsOfGroups

Gets the elements directly contained by each given group.

Параметры:
- `groups`: array<GroupIdArrayItem> — The groups to get the elements of.

Возвращает: `elementsOfGroups`

Статус на сборке пользователя: ошибка при проверке — 4002: Invalid command parameters (The JSON is invalid according to the JSON schema. Validation failed on schema rule 'additionalProperties' while trying to validate field on path '#/groupIds'.) не проверена (ошибка в параметрах теста); группы на AC25 всё равно не создать

### TapirCommand.GetSuspendGroupsMode

Gets the current state of the Suspend Groups mode.

Параметры: нет.

Возвращает: `suspendGroups`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetSuspendGroupsMode

Turns the Suspend Groups mode on or off. Suspend groups to perform operations on elements that are part of a group; remember to restore the previous state afterwards.

Параметры:
- `suspendGroups`: boolean — Turn the Suspend Groups mode on or off.

Возвращает: `executionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

## Избранное

### TapirCommand.GetFavoritesByType

Returns a list of the names of all favorites with the given element type

Параметры:
- `elementType`: ElementType

Возвращает: `FavoritesOrError`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetFavoritePreviewImage

Returns the preview image of the given favorite.

Параметры:
- `favorite`: string — The name of the favorite.
- `imageType`: enum: 2D | Section | 3D (опционально) — The type of the preview image. Default is 3D.
- `format`: enum: png | jpg (опционально) — The image format. Default is png.
- `width`: integer (опционально) — The width of the preview image in pixels. Default is 128.
- `height`: integer (опционально) — The height of the preview image in pixels. Default is 128.

Возвращает: `previewImage`

Статус на сборке пользователя: не проверялась.

### TapirCommand.ApplyFavoritesToElementDefaults

Apply the given favorites to element defaults.

Параметры:
- `favorites`: Favorites

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает — и меняет параметры инструмента по умолчанию в текущей сессии

### TapirCommand.CreateFavoritesFromElements

Create favorites from the given elements.

Параметры:
- `favoritesFromElements`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.ImportFavorites

Import Favorites from a .prefs file or folder into the current project.

Параметры:
- `path`: string — Absolute path on the AC host to a Favorites file (.prefs) or folder.
- `targetFolder`: array<string> (опционально) — Folder hierarchy under which to import. Empty = root.
- `importFolders`: boolean (опционально) — If true and `path` is a folder, the folder structure is preserved.
- `conflictPolicy`: enum: Error | Skip | Overwrite | Append (опционально) — How to resolve name conflicts. Default Overwrite.

Возвращает: `firstConflictName`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ExportFavorites

Export the project's Favorites to a .prefs file or folder.

Параметры:
- `path`: string — Absolute path on the AC host. If extension matches the Favorite binary format (.prefs), writes a single file; otherwise treats as folder.
- `names`: array<string> (опционально) — Optional subset of Favorites to export. Default: export all.

Возвращает: объект

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ApplyFavoritesToElements

Apply the given favorites to existing elements. Only settings-type parameters are changed - geometry (position, floor, and dimensions such as a Wall's height) is left untouched, so applying a Favorite never moves or resizes the target element. By default settings, classifications, categories and properties are all applied; each can be opted out of individually.

Параметры:
- `favoritesToApply`: array<object>
- `applySettings`: boolean (опционально) — Whether to apply the Favorite's settings-type parameters (structure, materials, pens, etc. - never geometry). Default is true.
- `applyClassifications`: boolean (опционально) — Whether to apply the Favorite's classifications. Default is true.
- `applyCategories`: boolean (опционально) — Whether to apply the Favorite's element categories (e.g. IFC categories). Default is true.
- `applyProperties`: boolean (опционально) — Whether to apply the Favorite's property values. Default is true.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.UpdateFavoritesFromElements

Update existing favorites from the given elements.

Параметры:
- `favoritesFromElements`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.RenameFavorites

Rename existing favorites.

Параметры:
- `renames`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeleteFavorites

Delete existing favorites.

Параметры:
- `favorites`: Favorites

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

## Свойства

### TapirCommand.GetAllProperties

Returns all user defined and built-in properties.

Параметры: нет.

Возвращает: `properties`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetPropertyValuesOfElements

Returns the property values of the elements for the given property. It works for subelements of hierarchal elements also.

Параметры:
- `elements`: Elements
- `properties`: PropertyIds

Возвращает: `propertyValuesForElements`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetPropertyValuesOfElements

Sets the property values of elements. It works for subelements of hierarchal elements also.

Параметры:
- `elementPropertyValues`: ElementPropertyValues

Возвращает: `executionResults`

Статус на сборке пользователя: ошибка при проверке — Failed to set property value for element Команда **записи** — скилл её не вызывает. на созданном свойстве вернул «Failed to set property value» — доступность свойства (availability) должна включать классификацию элемента

### TapirCommand.GetPropertyValuesOfAttributes

Returns the property values of the attributes for the given property.

Параметры:
- `attributeIds`: AttributeIds
- `properties`: PropertyIds

Возвращает: `propertyValuesForAttributes`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetPropertyValuesOfAttributes

Sets the property values of attributes.

Параметры:
- `attributePropertyValues`: AttributePropertyValues

Возвращает: `executionResults`

Статус на сборке пользователя: ошибка при проверке — Failed to set property value for attribute Команда **записи** — скилл её не вызывает. «Failed to set property value for attribute» — свойство должно быть доступно для атрибутов

### TapirCommand.CreatePropertyGroups

Creates Property Groups based on the given parameters.

Параметры:
- `propertyGroups`: array<PropertyGroupArrayItem> — The parameters of the new property groups.

Возвращает: `propertyGroupIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeletePropertyGroups

Deletes the given Custom Property Groups.

Параметры:
- `propertyGroupIds`: array<PropertyGroupIdArrayItem> — The identifiers of property groups to delete.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreatePropertyDefinitions

Creates Custom Property Definitions based on the given parameters.

Параметры:
- `propertyDefinitions`: array<PropertyDefinitionArrayItem> — The parameters of the new properties.

Возвращает: `propertyIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает, но обязателен defaultValue.basicDefaultValue; без него «failed to create the property»

### TapirCommand.DeletePropertyDefinitions

Deletes the given Custom Property Definitions.

Параметры:
- `propertyIds`: array<PropertyIdArrayItem> — The identifiers of properties to delete.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.UpdatePropertyDefinitions

Updates the expression(s) of existing expression-based Custom Property Definitions.

Параметры:
- `propertyDefinitions`: array<object> — The list of expression-based property definitions to update.

Возвращает: `executionResults`

Статус на сборке пользователя: ошибка при проверке — property is not expression-based Команда **записи** — скилл её не вызывает. только для expression-свойств («property is not expression-based»)

## Классификации

### TapirCommand.GetClassificationsOfElements

Returns the classification of the given elements in the given classification systems. It works for subelements of hierarchal elements also.

Параметры:
- `elements`: Elements
- `classificationSystemIds`: ClassificationSystemIds

Возвращает: `elementClassifications`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetClassificationsOfElements

Sets the classifications of elements. In order to set the classification of an element to unclassified, omit the classificationItemId field. It works for subelements of hierarchal elements also.

Параметры:
- `elementClassifications`: ElementClassifications

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateClassificationSystems

Creates Classification Systems including Classification Items based on the given parameters.

Параметры:
- `classificationSystemsWithItems`: ClassificationSystemsWithItems

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateClassificationItems

Creates Classification Items in the given Classification Systems based on the given parameters.

Параметры:
- `newClassificationItems`: NewClassificationItems

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeleteClassificationSystems

Deletes the given Classification Systems.

Параметры:
- `classificationSystemIds`: ClassificationSystemIds

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeleteClassificationItems

Deletes the given Classification Items.

Параметры:
- `classificationItemIds`: ClassificationItemIds

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

## Атрибуты

### TapirCommand.GetAttributesByType

Returns the details of every attribute of the given type.

Параметры:
- `attributeType`: AttributeType

Возвращает: `AttributeHeadersOrError`

Статус на сборке пользователя: не проверялась.

### TapirCommand.DeleteAttributes

Deletes the given attributes.

Параметры:
- `attributesToDelete`: array<object> — Array of attributes to delete.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateLayers

Creates or overwrites Layer attributes based on the given parameters.

Параметры:
- `layerDataArray`: array<object> — Array of data to create new Layers.
- `overwriteExisting`: boolean (опционально) — Overwrite the Layer if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateLayerCombinations

Creates or overwrites Layer Combination attributes based on the given parameters.

Параметры:
- `layerCombinationDataArray`: array<object> — Array of data to create new Layer Combinations.
- `overwriteExisting`: boolean (опционально) — Overwrite the Layer Combination if exists with the same guid/index/name. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateLines

Creates or overwrites Line attributes based on the given parameters.

Параметры:
- `lineDataArray`: array<object> — Array of data to create new Lines.
- `overwriteExisting`: boolean (опционально) — Overwrite the Line if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateFills

Creates or overwrites Fill attributes based on the given parameters.

Параметры:
- `fillDataArray`: array<object> — Array of data to create new Fills.
- `overwriteExisting`: boolean (опционально) — Overwrite the Fill if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateZoneCategories

Creates or overwrites Zone Category attributes based on the given parameters.

Параметры:
- `zoneCategoryDataArray`: array<object> — Array of data to create new Zone Categories.
- `overwriteExisting`: boolean (опционально) — Overwrite the Zone Category if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateMEPSystems

Creates or overwrites MEP System attributes based on the given parameters.

Параметры:
- `mepSystemDataArray`: array<object> — Array of data to create new MEP Systems.
- `overwriteExisting`: boolean (опционально) — Overwrite the MEP System if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает при domain (Piping/Ventilation/CableCarrier); без domain «Failed to create.»; MEPSystem не является attributeType штатного API AC25

### TapirCommand.CreatePenTables

Creates or overwrites Pen Table attributes based on the given parameters.

Параметры:
- `penTableDataArray`: array<object> — Array of data to create new Pen Tables.
- `overwriteExisting`: boolean (опционально) — Overwrite the Pen Table if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateProfiles

Creates or overwrites Profile attributes as a copy of an existing Profile's geometry, based on the given parameters.

Параметры:
- `profileDataArray`: array<object> — Array of data to create new Profiles.
- `overwriteExisting`: boolean (опционально) — Overwrite the Profile if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. на AC25 обязателен sourceAttributeId (копия существующего профиля); newSkins — «sourceAttributeId is required on this Archicad version»

### TapirCommand.CreateBuildingMaterials

Creates or overwrites Building Material attributes based on the given parameters.

Параметры:
- `buildingMaterialDataArray`: array<object> — Array of data to create new Building Materials.
- `overwriteExisting`: boolean (опционально) — Overwrite the Building Material if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateComposites

Creates or overwrites Composite attributes based on the given parameters.

Параметры:
- `compositeDataArray`: array<object> — Array of data to create Composites.
- `overwriteExisting`: boolean (опционально) — Overwrite the Composite if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateSurfaces

Creates or overwrites Surface attributes based on the given parameters.

Параметры:
- `surfaceDataArray`: array<object> — Array of data to create new surfaces.
- `overwriteExisting`: boolean (опционально) — Overwrite the Surface if exists with the same name, or if index is given with the same index. The default is false.

Возвращает: `attributeIds`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetBuildingMaterialPhysicalProperties

Retrieves the physical properties of the given Building Materials.

Параметры:
- `attributeIds`: AttributeIds

Возвращает: `properties`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetLayerCombinations

Returns the details of layer combination attributes.

Параметры:
- `attributes`: AttributeIds

Возвращает: `layerCombinations`

Статус на сборке пользователя: ошибка при проверке — 4002: Invalid command parameters (The JSON is invalid according to the JSON schema. Validation failed on schema rule 'additionalProperties' while trying to validate field on path '#/attributeIds'.)

### TapirCommand.GetLines

Returns the details of the given Line attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: scaleWithPlan | defineScale | lineType | period | height | dashItems | lineItems> (опционально) — Names of the fields to return for each Line. If omitted, every field is returned. Requesting only the fields you need avoids fetching dashItems/lineItems, which can be large.

Возвращает: `lines`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetFills

Returns the details of the given Fill attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: subType | scaleWithPlan | useForWalls | useForDraft | useForCover | horizontalSpacing | verticalSpacing | angle …> (опционально) — Names of the fields to return for each Fill. If omitted, every field is returned. Requesting only the fields you need avoids fetching lineItems/symbolLines/symbolArcs/symbolHotspots, which can be large.

Возвращает: `fills`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetZoneCategories

Returns the details of the given Zone Category attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: categoryCode | color | stampName | stampMainGuid | stampRevGuid> (опционально) — Names of the fields to return for each Zone Category. If omitted, every field is returned.

Возвращает: `zoneCategories`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetMEPSystems

Returns the details of the given MEP System attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: domain | contourPen | fillPen | fillBackgroundPen | centerLinePen | fillId | centerLineTypeId> (опционально) — Names of the fields to return for each MEP System. If omitted, every field is returned.

Возвращает: `mepSystems`

Статус на сборке пользователя: не проверялась.

### TapirCommand.GetPenTables

Returns the details of the given Pen Table attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: isActiveForModel | isActiveForLayout | pens> (опционально) — Names of the fields to return for each Pen Table. If omitted, every field is returned. Requesting only the fields you need avoids fetching the 255-element pens array.

Возвращает: `penTables`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetProfiles

Returns the details of the given Profile attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: wallType | beamType | coluType | handrailType | otherGDLObjectType | useWith | width | height …> (опционально) — Names of the fields to return for each Profile. If omitted, every field is returned. Note the raw cross-section vector geometry itself is not exposed; width/height/minimumWidth/minimumHeight/widthStretchable/heightStretchable/hasCoreSkin/profileModifiers are derived measurements matching what the Profile Editor shows, computed from the profile's internal stretch/parameter data.

Возвращает: `profiles`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetComposites

Returns the details of the given Composite attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: useWith | skins | separators> (опционально) — Names of the fields to return for each Composite. If omitted, every field is returned.

Возвращает: `composites`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetSurfaces

Returns the details of the given Surface attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: materialType | ambientReflection | diffuseReflection | specularReflection | transparency | shine | transparencyAttenuation | emissionAttenuation …> (опционально) — Names of the fields to return for each Surface. If omitted, every field is returned.

Возвращает: `surfaces`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetLayers

Returns the details of the given Layer attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: isHidden | isLocked | isWireframe | intersectionGroupNr> (опционально) — Names of the fields to return for each Layer. If omitted, every field is returned.

Возвращает: `layers`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetBuildingMaterials

Returns the details of the given Building Material attributes.

Параметры:
- `attributeIds`: AttributeIds
- `fields`: array<enum: id | manufacturer | description | connPriority | cutFillIndex | cutFillPen | cutFillBackgroundPen | cutSurfaceIndex …> (опционально) — Names of the fields to return for each Building Material. If omitted, every field is returned.

Возвращает: `buildingMaterials`

Статус на сборке пользователя: **работает** (проверено).

## IFC

### TapirCommand.IFCFileOperation

Executes an IFC file operation.

Параметры:
- `method`: enum: save | merge | open — The file operation method to use.
- `ifcFilePath`: string — The target IFC file to use.
- `fileType`: enum: ifc | ifcxml | ifczip | ifcxmlzip (опционально) — The type of the IFC file. The default is 'ifc'.

Возвращает: `ExecutionResult`

Статус на сборке пользователя: не проверялась.

### TapirCommand.GetElementsByIFCIds

Retrieves the elements by the given IFC identifiers.

Параметры:
- `ifcIds`: array<string> — A list of IFC identifiers to get the corresponding elements for.

Возвращает: `elementsByIFCIds`

Статус на сборке пользователя: не проверялась.

### TapirCommand.GetIFCIdsOfElements

Retrieves the IFC identifiers of the given elements.

Параметры:
- `elements`: Elements

Возвращает: `elementIFCIds`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetIFCTypeOfElements

Retrieves the IFC types of the given elements.

Параметры:
- `elements`: Elements

Возвращает: `elementIFCTypes`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetIFCPropertiesOfElements

Retrieves the IFC properties of the given elements.

Параметры:
- `elements`: Elements

Возвращает: `elementIFCProperties`

Статус на сборке пользователя: **работает** (проверено).

## Библиотеки

### TapirCommand.GetLibraries

Gets the list of loaded libraries.

Параметры: нет.

Возвращает: `libraries`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.ReloadLibraries

Executes the reload libraries command.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — перезагружает библиотеки (долго, меняет состояние)

### TapirCommand.AddFilesToEmbeddedLibrary

Adds the given files into the embedded library.

Параметры:
- `files`: LibraryFileAdditions

Возвращает: `executionResults`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetAvailableLibraryParts

Lists library parts currently available to the project. Filter by typeId (e.g. 'Door', 'Window', 'Object', 'Lamp').

Параметры:
- `filterByTypeId`: LibraryPartType (опционально) — Optional. Filter by libpart type (matches the value returned by LibPartTypeIdToString).

Возвращает: `libraryParts`, `skippedCount`, `skippedSample`

Статус на сборке пользователя: **работает** (проверено).

## Teamwork

### TapirCommand.TeamworkSend

Performs a send operation on the currently opened Teamwork project.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — отправляет изменения в Teamwork

### TapirCommand.TeamworkReceive

Performs a receive operation on the currently opened Teamwork project.

Параметры: нет.

Возвращает: `ExecutionResult`

Статус: **не вызывать** — получает изменения из Teamwork

### TapirCommand.ReserveElements

Reserves elements in Teamwork mode.

Параметры:
- `elements`: Elements

Возвращает: `executionResult`, `conflicts`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ReleaseElements

Releases elements in Teamwork mode.

Параметры:
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

## Навигатор и документация

### TapirCommand.PublishPublisherSet

Performs a publish operation on the currently opened project. Only the given publisher set will be published.

Параметры:
- `publisherSetName`: string — The name of the publisher set.
- `outputPath`: string (опционально) — Full local or LAN path for publishing. Optional, by default the path set in the settings of the publisher set will be used.
- `selectedNavigatorItemIds`: NavigatorItemIds (опционально) — Optional publisher-tree navigator items to publish instead of the whole publisher set.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.UpdateDrawings

Performs a drawing update on the given elements.

Параметры:
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetDatabaseIdFromNavigatorItemId

Gets the ID of the database associated with the supplied navigator item id

Параметры:
- `navigatorItemIds`: NavigatorItemIds

Возвращает: `databases`

Статус на сборке пользователя: не проверялась.

### TapirCommand.CreateDetails

Creates independent Detail databases.

Параметры:
- `detailsData`: array<object>

Возвращает: `databases`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает; возвращает databaseId

### TapirCommand.CreateWorksheets

Creates independent Worksheet databases.

Параметры:
- `worksheetsData`: array<object>

Возвращает: `databases`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает; возвращает databaseId

### TapirCommand.CreateLayout

Creates Layouts and their backing master layouts.

Параметры:
- `layoutsData`: array<object>

Возвращает: `databases`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает; возвращает databaseId, а не navigatorItemId

### TapirCommand.CreateLayoutSubset

Creates Layout Book subsets.

Параметры:
- `subsetsData`: array<object>

Возвращает: `navigatorItems`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает, но id созданного подмножества в ответе нет ({success:true}) — ищи по имени в LayoutBook

### TapirCommand.CreateDrawings

Creates Drawing elements on the specified or active layout from navigator items.

Параметры:
- `drawingsData`: array<object>

Возвращает: `elements`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ChangeDrawingLink

Relinks a Drawing to a different source navigator item. Archicad has no in-place relink API, so this recreates the Drawing against the new source and deletes the original - the returned elementId is a NEW guid, not the input one. The Drawing Title marker's own position is not preserved (undocumented Archicad limitation).

Параметры:
- `drawingsWithNewLinks`: array<object>

Возвращает: `elements`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetLayoutSettings

Gets settings of layouts, including Layout Info Panel custom data fields.

Параметры:
- `layoutDatabaseIds`: array<object>

Возвращает: `layoutSettings`

Статус на сборке пользователя: не проверялась.

### TapirCommand.SetLayoutSettings

Sets settings of layouts, including Layout Info Panel custom data fields.

Параметры:
- `layoutsData`: array<object>

Возвращает: `executionResults`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetLayoutCustomScheme

Gets the Layout Info Panel custom field definitions (name and key) from Book Settings.

Параметры: нет.

Возвращает: `customScheme`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetModelViewOptions

Gets all model view options

Параметры: нет.

Возвращает: `modelViewOptions`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetViewSettings

Gets the view settings of navigator items

Параметры:
- `navigatorItemIds`: NavigatorItemIds

Возвращает: `viewSettings`

Статус на сборке пользователя: не проверялась.

### TapirCommand.SetViewSettings

Sets the view settings of navigator items

Параметры:
- `navigatorItemIdsWithViewSettings`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetView2DTransformations

Get zoom and rotation of 2D views

Параметры:
- `navigatorItemIds`: NavigatorItemIds (опционально)
- `databases`: Databases (опционально)

Возвращает: `transformations`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.SetViewRotation

Set the rotation angle of 2D views via their floor plan database.

Параметры:
- `navigatorItemIdsWithRotation`: array<object>

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CloneProjectMapItemToViewMap

Clones Project Map viewpoints into the View Map, optionally into a specified folder.

Параметры:
- `viewsData`: array<object> — Array of views to clone from the Project Map to the View Map.

Возвращает: `navigatorItems`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.CreateViewsInViewMap

Creates independent (non-clone) navigator views in the View Map by copying database and settings from source items.

Параметры:
- `viewsData`: array<object> — Array of views to create as independent (non-clone) items in the View Map.

Возвращает: `navigatorItems`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateViewMapFolder

Creates a new folder in the View Map.

Параметры:
- `folderName`: string — Name of the new folder to create in the View Map.
- `parentNavigatorItemId`: NavigatorItemId (опционально) — Navigator item ID of the parent View Map folder. Optional; defaults to the View Map root.

Возвращает: `navigatorItemId`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.Set3DCutPlanes

Sets the 3D cut planes.

Параметры:
- `cutPlanes`: array<object> (опционально)

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. установить можно; снять через API на этой сборке нельзя ({} и [] отвергаются) — только вручную в Archicad

### TapirCommand.FitInWindow

Zooms to the given elements or fits everything in the window.

Параметры:
- `elements`: Elements (опционально)

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.CreateSections

Creates Section elements on the floor plan.

Параметры:
- `sectionsData`: array<object>

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает только при активном окне плана этажа (ChangeWindow FloorPlan); в 3D-окне «Failed to create section»

### TapirCommand.CreateInteriorElevations

Creates Interior Elevation elements on the floor plan. Every consecutive pair of the given points becomes one segment, each with its own viewpoint - feed it the corner points of a room to get an interior elevation of that room.

Параметры:
- `interiorElevationsData`: array<object> — Array of data to create Interior Elevation elements.

Возвращает: `elements`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. работает только при активном окне плана этажа

### TapirCommand.MoveNavigatorItem

Moves a navigator item to a new parent in the navigator tree.

Параметры:
- `navigatorItemIdToMove`: NavigatorItemId
- `parentNavigatorItemId`: NavigatorItemId
- `previousNavigatorItemId`: NavigatorItemId (опционально)

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.RenameNavigatorItem

Renames a navigator item or changes its ID.

Параметры:
- `navigatorItemId`: NavigatorItemId
- `newName`: string (опционально)
- `newId`: string (опционально)

Возвращает: `ExecutionResult`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.DeleteNavigatorItems

Deletes navigator items from the navigator tree.

Параметры:
- `navigatorItemIds`: NavigatorItemIds

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает. папки карты видов, виды и макеты удаляет; базы ProjectMap (деталь, рабочий лист, развёртка, разрез) на AC25 — «Failed to delete navigator item»

### TapirCommand.GetNavigatorItemTree

Returns the full navigator item tree for the specified map.

Параметры:
- `navigatorMapId`: enum: PublicViewMap | ProjectMap | LayoutBook | PublisherSets — The navigator map to retrieve.
- `publisherSetName`: string (опционально) — The name of the publisher set to retrieve. Used only when navigatorMapId is PublisherSets. Without it the first publisher set is returned.

Возвращает: `navigatorItemTree`

Статус на сборке пользователя: не проверялась.

## Замечания (Issue Management)

### TapirCommand.CreateIssue

Creates a new issue.

Параметры:
- `name`: string — The name of the issue.
- `parentIssueId`: IssueId (опционально)
- `tagText`: string (опционально) — Tag text of the issue, optional.

Возвращает: `issueId`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.DeleteIssue

Deletes the specified issue.

Параметры:
- `issueId`: IssueId
- `acceptAllElements`: boolean (опционально) — Accept all creation/deletion/modification of the deleted issue. By default false.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetIssues

Retrieves information about existing issues.

Параметры: нет.

Возвращает: `issues`

Статус: **не вызывать** — Issue Management на AC25 нестабилен — не трогать

### TapirCommand.AddCommentToIssue

Adds a new comment to the specified issue.

Параметры:
- `issueId`: IssueId
- `author`: string (опционально) — The author of the new comment.
- `status`: IssueCommentStatus (опционально)
- `text`: string — Comment text to add.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetCommentsFromIssue

Retrieves comments information from the specified issue.

Параметры:
- `issueId`: IssueId

Возвращает: `comments`

Статус: **не вызывать** — Issue Management на AC25 нестабилен — не трогать

### TapirCommand.AttachElementsToIssue

Attaches elements to the specified issue.

Параметры:
- `issueId`: IssueId
- `elements`: Elements
- `type`: IssueElementType

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.DetachElementsFromIssue

Detaches elements from the specified issue.

Параметры:
- `issueId`: IssueId
- `elements`: Elements

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetElementsAttachedToIssue

Retrieves attached elements of the specified issue, filtered by attachment type.

Параметры:
- `issueId`: IssueId
- `type`: IssueElementType

Возвращает: `elements`

Статус: **не вызывать** — УРОНИЛ Archicad 25 — не вызывать

### TapirCommand.ExportIssuesToBCF

Exports specified issues to a BCF file.

Параметры:
- `issues`: Issues (опционально) — Leave it empty to export all issues.
- `exportPath`: string — The os path to the bcf file, including it's name.
- `useExternalId`: boolean — Use external IFC ID or Archicad IFC ID as referenced in BCF topics.
- `alignBySurveyPoint`: boolean — Align BCF views by Archicad Survey Point or Archicad Project Origin.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.ImportIssuesFromBCF

Imports issues from the specified BCF file.

Параметры:
- `importPath`: string — The os path to the bcf file, including it's name.
- `alignBySurveyPoint`: boolean — Align BCF views by Archicad Survey Point or Archicad Project Origin.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

## Ревизии

### TapirCommand.GetRevisionIssues

Retrieves all issues.

Параметры: нет.

Возвращает: `revisionIssues`

Статус: **не вызывать** — Issue Management на AC25 нестабилен — не трогать

### TapirCommand.GetRevisionChanges

Retrieves all changes.

Параметры: нет.

Возвращает: `revisionChanges`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetDocumentRevisions

Retrieves all document revisions.

Параметры: нет.

Возвращает: `documentRevisions`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetCurrentRevisionChangesOfLayouts

Retrieves all changes belong to the last revision of the given layouts.

Параметры:
- `layoutDatabaseIds`: Databases

Возвращает: `currentRevisionChangesOfLayouts`

Статус на сборке пользователя: **работает** (проверено).

### TapirCommand.GetRevisionChangesOfElements

Retrieves the changes belong to the given elements.

Параметры:
- `elements`: Elements

Возвращает: `revisionChangesOfElements`

Статус на сборке пользователя: не проверялась.

## Варианты проекта (Design Options)

Варианты проекта появились в Archicad 27 — в Archicad 25 все команды раздела возвращают «requires Archicad N or newer».

- `GetDesignOptions` — Retrieves information about existing design options. Available from Archicad 29.
- `GetDesignOptionSets` — Retrieves information about existing design option sets. Available from Archicad 29.
- `GetDesignOptionCombinations` — Retrieves information about existing design option combinations.
- `GetElementsOfDesignOptions` — Retrieves the elements associated with the given design options. Available from Archicad 29.
- `GetDesignOptionForElements` — Retrieves the design option association for the specified elements. Available from Archicad 29.
- `CreateDesignOptionSets` — Creates new design option sets with the given names. Available from Archicad 29.
- `CreateDesignOptions` — Creates new design options with the given parameters. Available from Archicad 29.
- `CreateDesignOptionCombinations` — Creates new design option combinations with the given parameters. Available from Archicad 29.
- `SetActiveDesignOptionsInCombinations` — Sets active design options in the given combinations. Available from Archicad 29.
- `MoveElementsToDesignOptions` — Moves the given elements into the given design options. Use NULLGuid for design option to remove the element from any design options and move it to the main model. Available from Archicad 29.
- `MoveDesignOptionsToAnotherSet` — Moves the given design options to another sets. Available from Archicad 29.

## Keynotes

Keynotes появились в Archicad 28 — в Archicad 25 все команды раздела возвращают «requires Archicad N or newer».

- `GetKeynoteTree` — Retrieves the whole keynote folder and item hierarchy. The technical root folder is not included in the output; the top-level folders and items are returned directly. Available from Archicad 28.
- `GetKeynoteAutoTexts` — Retrieves the autotext tokens of the given keynote items. The tokens can be used as label text content to reference the fields of a keynote item. Available from Archicad 28.
- `CreateKeynoteFolders` — Creates keynote folders under the given parent folders (or under the root folder). Available from Archicad 28.
- `CreateKeynoteItems` — Creates keynote items in the given parent folders (or in the root folder). Available from Archicad 28.
- `ModifyKeynoteFolders` — Modifies the key, title or reference of the given keynote folders. Available from Archicad 28.
- `ModifyKeynoteItems` — Modifies the key, title, description or reference of the given keynote items. Available from Archicad 28.
- `DeleteKeynoteFolders` — Deletes the given keynote folders including their content. Available from Archicad 28.
- `DeleteKeynoteItems` — Deletes the given keynote items. Available from Archicad 28.
- `CreateKeynoteLabels` — Creates Label elements that reference the given keynote items via autotext. Available from Archicad 28.

## MEP

Встроенный MEP появился в Archicad 28 — в Archicad 25 все команды раздела возвращают «requires Archicad N or newer».

- `GetMEPElements` — Retrieves the MEP (Mechanical, Electrical, Plumbing) elements of the project, optionally filtered by type and domain. MEP elements are ordinary elements, so the generic element commands work on them as well (for example they can be deleted with the DeleteElements command). Available from Archicad 28.
- `GetMEPRoutingElements` — Retrieves the details of the given MEP routing elements: domain, MEP system, route polyline, segments with cross section data and nodes. Available from Archicad 28.
- `GetMEPPorts` — Retrieves the ports of the given MEP elements including position, shape, size and connection status. Available from Archicad 28.
- `GetMEPDistributionSystems` — Retrieves the MEP distribution systems of the project with their domain, MEP system attribute and member elements. Available from Archicad 28.
- `CreateMEPRoutingElements` — Creates MEP routing elements (duct, pipe or cable carrier routes) along the given polylines with optional cross section data and MEP system. Available from Archicad 28.
- `CreateMEPElements` — Creates MEP elements (Terminal, Accessory, Equipment or Fitting) at the given positions. Available from Archicad 28.
- `ModifyMEPRoutingElements` — Modifies the given MEP routing elements: MEP system, cross section data of all segments and node positions. Available from Archicad 28.
- `ConnectMEPElements` — Connects MEP routing elements to other MEP elements or routes. Merges routes, splits routes or creates branch elements as needed. Available from Archicad 28.
- `GetMEPPreferenceTables` — Gets the circular cross section preference tables (referenceId, diameter, description) of the Piping or Ventilation domain. Available from Archicad 28.

## Операции с твёрдыми телами

### TapirCommand.CreateSolidElementLinks

Creates solid element operation links between target and operator elements.

Параметры:
- `solidLinks`: array<object> — List of solid element operation links to create.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.RemoveSolidElementLinks

Removes solid element operation links between target and operator elements.

Параметры:
- `solidLinks`: array<object> — List of solid element operation links to remove.

Возвращает: `executionResults`

Статус на сборке пользователя: **работает** (проверено). Команда **записи** — скилл её не вызывает.

### TapirCommand.GetSolidElementLinks

Returns solid element operation links for each queried element, grouped by role (target or operator).

Параметры:
- `elements`: Elements — Elements to query. Returns all solid links where each element is a target or an operator.

Возвращает: `solidLinks`

Статус на сборке пользователя: **работает** (проверено).

## UI скриптов

### TapirCommand.ShowScriptUI

Shows the given HTML content in a native Archicad palette (a tkinter alternative for Python scripts).

Параметры:
- `htmlContent`: string — The full HTML document to display in the Script UI palette.
- `width`: integer (опционально) — Optional palette client width in pixels. Leave unset to keep the current size.
- `height`: integer (опционально) — Optional palette client height in pixels. Leave unset to keep the current size.
- `title`: string (опционально) — Optional palette window title. Leave unset to keep the current title.
- `resizable`: boolean (опционально) — Whether the user can drag-resize the palette. Defaults to true.
- `zoomEnabled`: boolean (опционально) — Whether Ctrl+scroll/pinch zooming is allowed in the page. Defaults to true.
- `zoomLevel`: number (опционально) — Optional initial zoom level (1.0 = 100%). Leave unset to keep the current zoom.
- `scrollBarsVisible`: boolean (опционально) — Whether the browser's own scrollbars are shown. Defaults to true.
- `contextMenuEnabled`: boolean (опционально) — Whether right-click shows the browser's context menu (e.g. Inspect Element). Defaults to true.
- `navigationDisabled`: boolean (опционально) — Prevents the page from navigating away (e.g. clicking a link to another site). Defaults to false.
- `allowSelfSignedCertificates`: boolean (опционально) — Only relevant if htmlContent links to a remote https:// resource with a self-signed certificate. Defaults to false.
- `clearCookies`: boolean (опционально) — Deletes all browser cookies before loading htmlContent. Defaults to false.
- `autoHeight`: boolean (опционально) — Automatically resizes the palette's height to fit the page content as it changes. Defaults to false.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).

### TapirCommand.GetScriptUIResult

Retrieves and clears the result last submitted from the Script UI palette's page (via window.ACAPI.SubmitResult), if any.

Параметры: нет.

Возвращает: `hasResult`, `result`

Статус: **не вызывать** — блокируется в ожидании UI

## Для разработчиков

### TapirCommand.GenerateDocumentation

Generates files for the documentation. Used by Tapir developers only.

Параметры:
- `destinationFolder`: string — Destination folder for the generated documentation files.

Возвращает: `ExecutionResult`

Статус: **запись**, не проверялась — скилл не вызывает (политика только-чтение, SKILL.md).
