# VSEM MUSEUM

[Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3864785800) · [English](#english) · [Русский](#русский)

![Trophy inspection](docs/screens/exhibit.jpg)

<a id="english"></a>

## VSEM MUSEUM • 350 exhibits in ten galleries
Start at the trophy case with `!hall 3` or enter `!item 100` in chat to inspect the Champions trophy up close. Rotate the exhibit, change the angle, zoom in and step through the collection without leaving the inspection view.

### Explore the collection

[*]Two service medal galleries, trophies, Major and Premier items, operation coins, pins, two map galleries, Pick'Em and the archive.
[*]Aim at an exhibit. E shows the collection details and F opens inspection. Away from the cases, E opens the menu.
[*]Use `!hall 1` through `!hall 10` or `!item 1` through `!item 350`. Pin favourites for your next visit.
### How to visit
Subscribe and open VSEM MUSEUM in CS2 under Play → Workshop Maps. Start a local Custom session alone. Type `!menu` to return to the menu. `!en` and `!ru` switch languages.

Exhibits use models from the installed game. Labels are abbreviated. Personal engravings and inventory attributes are not displayed. This museum cannot grant, transfer or change inventory items. Favourites persist when CS2 provides local Workshop storage.

### Local installation on Windows

Use Python 3.11+ and a local ZIP containing `compiled/release.json`. Before running any code, compare `Get-FileHash .\map.zip -Algorithm SHA256` with the ZIP digest from an independently trusted release record. Stop on a mismatch. A manifest next to the payload checks consistency only. Use your own build only if you trust the source and build machine.

Extract to a separate directory. Sign in to Steam and close CS2, Hammer and Workshop Tools. Run these commands from the extracted directory for a fresh install.

```powershell
python install.py --status
python install.py --dry-run
python install.py
python install.py --verify
```

Use the same Windows and Steam accounts and the same paths for every command. The default library is under Steam. For another library append, for example, `--game "D:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive"`. The installer uses its `game/csgo` subfolder. The default resource store is `~/VSEM/Trio`. If the path contains spaces, quotes or command separators, choose a simple path such as `--store D:\VSEM\Trio` before installation. Moving either root requires separate planning. Keep the two roots and the extracted files separate. Avoid links, junctions and shared write access.

After installation, open the CS2 console at the main menu and run `exec vsem_trio/museum`. If the interface is missing, check the library and use the full command.

#### Migration and maintenance

Choose the relevant pair of commands below. Each preview makes no changes. The real run checks everything again.

```powershell
python install.py --adopt --legacy-zip OLD.zip --ownership standalone --dry-run
python install.py --adopt --legacy-zip OLD.zip --ownership standalone
python install.py --update --source NEW --dry-run
python install.py --update --source NEW
python install.py --list-backups
python install.py --rollback TXID --dry-run
python install.py --rollback TXID
python install.py --recover --dry-run
python install.py --recover
python install.py --remove --dry-run
python install.py --remove
```

- **Old installation.** `UNMANAGED` means that matching bytes alone cannot establish ownership. Use the original ZIP for **1.0.0** in place of `OLD.zip`. Adoption checks its known SHA-256 and every installed VPK and CFG, then backs up and registers the existing version. Use `standalone` only if Trio does not use these files. For confirmed shared use choose `--ownership shared` in both commands. For a verified read-only set, `external` keeps files in place after removal. Stop if provenance is uncertain or any file differs. Older installers ignore the lock. Do not mix them with this protocol.
- **Update.** Run the new installer. Replace `NEW` with the folder containing the new manifest, such as `compiled` or `build/TIMESTAMP`. Exact repeats do nothing. A changed build requires a higher numeric version. Shared resources must stay identical until all owners support coordinated updates.
- **Rollback.** Replace `TXID` with the latest committed ID for these roots. Only its initiating package can undo it. The installer checks the state and backup, then creates another transaction. Later changes or missing files block rollback.
- **Interrupted operation.** Close the game and tools again. Use `--recover` to finish a verified commit or undo uncommitted changes. If a conflict remains, keep the files and history intact and investigate the reported path. Replacement is per file. The whole set may span volumes.
- **Removal.** Only this standalone owner is removed. Shared and external files remain. Status, verification, removal, backup listing, recovery and rollback need only the new runtime and registry. Keep `%ProgramData%\VSEM\TrioInstaller` including the state, journals and backups. History is retained without automatic pruning. Use a trusted local PC. Checks do not protect against an active process with the same permissions.

Exit codes are 0 for success, 2 for incorrect arguments, 3 for a conflict, 4 for invalid data, 5 for a busy or unsafe environment, 6 for an I/O failure with no pending target changes and 7 for recovery required.

[Full exhibit catalogue and item numbers](projects/vsem_museum/catalogue.md)

### Source and tests

The editable map, materials and scripts are in `projects/vsem_museum/source`. Regenerate with `python prepare.py` using Pillow. Run `python qa/source.py` with Node.js available. For compilation, install CS2 Workshop Tools, close CS2 and run `python build.py`. The default build is for Workshop. For a local build, choose an explicit version (1.0.1 is an example), then substitute the generated directory for `build/TIMESTAMP`.

```powershell
python prepare.py
python qa/source.py
python build.py --local --version 1.0.1
python package.py --source build/TIMESTAMP --out map.zip
python package.py --check map.zip
python install.py --source build/TIMESTAMP --dry-run
python install.py --source build/TIMESTAMP
```

Run offline installer tests from the checkout with `python -IB -m unittest discover -s qa -p test_installer.py -v`. They use temporary data. Keep both checkouts in sibling directories named `vsem-movement` and `vsem-museum` for the cross-package check.

### In game

![Trophy case](docs/screens/trophies.jpg)

<a id="русский"></a>

## VSEM MUSEUM • 350 экспонатов в десяти залах
Начните с витрины кубков через `!hall 3` или напишите в чат `!item 100`, чтобы рассмотреть кубок Champions вблизи. Вращайте экспонат, меняйте наклон, приближайте детали и листайте коллекцию прямо в режиме осмотра.

### Что есть в музее

[*]Два зала медалей за службу, кубки, предметы мейджоров и Premier, монеты операций, значки, два зала карт, Pick'Em и архив.
[*]Наведите прицел на экспонат. E показывает сведения о серии, F открывает осмотр. В стороне от витрин E открывает меню.
[*]Для перехода используйте от `!hall 1` до `!hall 10` или от `!item 1` до `!item 350`. Добавляйте понравившиеся экспонаты в избранное.
### Как посетить музей
Подпишитесь и откройте VSEM MUSEUM в CS2 через «Играть» → «Карты из Мастерской». Запустите локальный режим Custom в одиночку. Команда `!menu` возвращает в меню. `!ru` и `!en` меняют язык.

Экспонаты используют модели из установленной игры. Названия сокращены. Личные гравировки и атрибуты инвентаря не отображаются. Музей не выдаёт, не передаёт и не меняет предметы в инвентаре. Избранное сохраняется, если CS2 предоставляет локальное хранилище Мастерской.

### Локальная установка в Windows

Нужны Python 3.11+ и локальный ZIP с `compiled/release.json`. До запуска кода сравните результат `Get-FileHash .\map.zip -Algorithm SHA256` с хешем ZIP из независимого доверенного источника. При расхождении остановитесь. Манифест рядом с файлами проверяет их целостность, но не подтверждает издателя. Используйте собственную сборку, только если доверяете исходникам и компьютеру сборки.

Распакуйте архив отдельно. Войдите в Steam, закройте CS2, Hammer и Workshop Tools. Для первой установки выполните в распакованной папке следующие команды.

```powershell
python install.py --status
python install.py --dry-run
python install.py
python install.py --verify
```

При каждом запуске используйте те же учётные записи Windows и Steam и те же пути. По умолчанию используется библиотека Steam. Для другой библиотеки добавьте к каждой команде, например, `--game "D:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive"`. Установщик работает с подпапкой `game/csgo`. Ресурсы по умолчанию хранятся в `~/VSEM/Trio`. Если путь содержит пробелы, кавычки или разделители команд, заранее выберите простой путь, например `--store D:\VSEM\Trio`. Перенос любого корня требует отдельной процедуры. Разделяйте оба корня и каталог распаковки. Избегайте ссылок, соединений каталогов и общего доступа на запись.

После установки откройте консоль из главного меню CS2 и выполните `exec vsem_trio/museum`. Если интерфейс отсутствует, проверьте библиотеку и используйте полную команду.

#### Миграция и обслуживание

Выберите нужную пару команд. Предварительный просмотр ничего не записывает. При выполнении установщик повторяет проверки.

```powershell
python install.py --adopt --legacy-zip OLD.zip --ownership standalone --dry-run
python install.py --adopt --legacy-zip OLD.zip --ownership standalone
python install.py --update --source NEW --dry-run
python install.py --update --source NEW
python install.py --list-backups
python install.py --rollback TXID --dry-run
python install.py --rollback TXID
python install.py --recover --dry-run
python install.py --recover
python install.py --remove --dry-run
python install.py --remove
```

- **Старая установка.** При `UNMANAGED` совпадения байтов недостаточно для подтверждения владельца. Подставьте вместо `OLD.zip` исходный ZIP версии **1.0.0**. Установщик проверит известный SHA-256 архива и все установленные VPK и CFG, сделает резервную копию и зарегистрирует текущую версию. Выбирайте `standalone`, только если Trio не использует эти файлы. При подтверждённом совместном использовании укажите `--ownership shared` в обеих командах. Для проверенного набора только для чтения вариант `external` сохраняет файлы после удаления. При сомнениях в происхождении и расхождениях остановитесь. Старые установщики игнорируют блокировку. Не смешивайте их с этим протоколом.
- **Обновление.** Запускайте новый установщик. Вместо `NEW` укажите каталог нового манифеста, например `compiled` или `build/TIMESTAMP`. Точный повтор ничего не меняет. Для изменённой сборки нужен больший номер версии. Общие ресурсы должны оставаться идентичными до появления согласованного обновления всех владельцев.
- **Откат.** Подставьте вместо `TXID` идентификатор последней зафиксированной операции для этих корней. Отменить её может только пакет, который её выполнил. После проверки состояния и копии установщик создаст новую транзакцию. Последующие правки и потеря файлов блокируют откат.
- **Сбой.** Снова закройте игру и инструменты. Команда `--recover` завершит подтверждённую операцию или отменит незафиксированные изменения. Если конфликт остался, сохраните файлы и историю, проверьте указанный путь. Замена происходит по одному файлу. Набор может находиться на нескольких томах.
- **Удаление.** Снимается только владение этой отдельной карты. Общие и внешние файлы остаются. Для просмотра состояния и копий, проверки, удаления, восстановления и отката достаточно нового установщика с модулями и реестра. Сохраните `%ProgramData%\VSEM\TrioInstaller` с состоянием, журналами и копиями. Автоматической очистки истории нет. Используйте доверенный компьютер. Проверки не защищают от активного процесса с теми же правами.

Коды завершения — 0 при успехе, 2 при ошибке параметров, 3 при конфликте, 4 при неверных данных, 5 при блокировке или небезопасной среде, 6 при ошибке ввода-вывода без незавершённых изменений целевых файлов и 7 при необходимости восстановления.

[Полный каталог с номерами экспонатов](projects/vsem_museum/catalogue.md)

### Исходники и проверка

Карта, материалы и скрипты находятся в `projects/vsem_museum/source`. Для обновления исходников установите Pillow и выполните `python prepare.py`. Для проверки выполните `python qa/source.py` с установленным Node.js. Для компиляции установите CS2 Workshop Tools, закройте CS2 и запустите `python build.py`. Обычная сборка предназначена для Мастерской. Для локальной сборки укажите версию явно (1.0.1 приведена для примера), затем замените `build/TIMESTAMP` именем созданного каталога.

```powershell
python prepare.py
python qa/source.py
python build.py --local --version 1.0.1
python package.py --source build/TIMESTAMP --out map.zip
python package.py --check map.zip
python install.py --source build/TIMESTAMP --dry-run
python install.py --source build/TIMESTAMP
```

Автономные тесты установщика запускаются из дерева исходников командой `python -IB -m unittest discover -s qa -p test_installer.py -v`. Они используют временные данные. Для проверки совместимости разместите проекты рядом в папках `vsem-movement` и `vsem-museum`.

---

Counter-Strike 2 and the game assets referenced by this map belong to Valve. The game supplies these resources at runtime.
