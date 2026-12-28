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

Download the release ZIP with the compiled map and extract it. Keep Steam open with CS2 closed.

1. Install Python 3.11 or later and run `python install.py` in the extracted directory. For a different Steam library use `--game "D:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive"`.
2. Open the CS2 developer console from the main menu and run `exec vsem_trio/museum`. If the interface is missing, check the selected library and use the full command.
3. To remove the installed copy, close CS2 and run `python install.py --remove` with the same options. This edition shares local files with the VSEM Trio bundle.

[Full exhibit catalogue and item numbers](projects/vsem_museum/catalogue.md)

### Source and tests

The editable map, materials and scripts are in `projects/vsem_museum/source`. Regenerate with `python prepare.py` using Pillow. Run `python qa/source.py` with Node.js available. For compilation, install CS2 Workshop Tools, close CS2 and run `python build.py`. Install the result with `python install.py --source build/TIMESTAMP`, replacing TIMESTAMP with the generated folder name.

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

Скачайте ZIP из раздела Releases с готовой картой и распакуйте его. Оставьте Steam открытым и закройте CS2.

1. Установите Python 3.11 или новее и выполните `python install.py` в распакованном каталоге. Для другой библиотеки Steam укажите, например, `--game "D:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive"`.
2. Откройте CS2. Из главного меню введите в консоль `exec vsem_trio/museum`. Если интерфейс отсутствует, проверьте путь к игре и используйте полную команду.
3. Для удаления закройте CS2 и запустите `python install.py --remove` с теми же параметрами. Локальная карта и комплект VSEM Trio используют общие файлы.

[Полный каталог с номерами экспонатов](projects/vsem_museum/catalogue.md)

### Исходники и проверка

Карта, материалы и скрипты находятся в `projects/vsem_museum/source`. Для обновления исходников установите Pillow и выполните `python prepare.py`. Для проверки выполните `python qa/source.py` с установленным Node.js. Для компиляции установите CS2 Workshop Tools, закройте CS2 и запустите `python build.py`. Установите результат командой `python install.py --source build/TIMESTAMP`, подставив вместо TIMESTAMP имя созданного каталога.

---

Counter-Strike 2 and the game assets referenced by this map belong to Valve. The game supplies these resources at runtime.
