# Шаг 3.1 · Simplest

14 декабря 2026 · база `8b06a851c861a508f98749e4af162b33e0a25d64` · AE 25.6x101 · macOS 26.6.2 arm64.

**Пункты 3.1 и 3.2 закрыты.** AE 2025 штатно загрузил учебный эффект Simplest и отрендерил три эталонных кадра.

## Итог штатного запуска

Версия `ae3030003eb39e694dd7a2f484dd0de70576cb87`, запуск `4507d71b5eb24082862f7bf74c408e19`, процесс 98373.
Автономная проверка прошла, включая 964 теста Python. AE подтвердил регистрацию и применение. Режим — `NATIVE`.
Sol независимо проверил PNG RGBA8. В A все 3072 пикселя имеют альфу 51.
В B и OFF слева прозрачны 768 пикселей. У остальных 2304 альфа равна 153 и 255 соответственно.
Все каналы RGB равны нулю. Расхождений с расчётом нет.

| Кадр | SHA-256 декодированных байтов RGBA8 |
|---|---|
| A | `7815d79e5fe4ddb430494fc740a90caac59c25c3d3ef4786064ea7aac336618d` |
| B | `69178613244d1118f1dc25297881d43711b51d39d764a92cc1c92e2fd318b5bd` |
| OFF | `132ec25af41902e217557d812915632de023968f61dd1e566f8435b448d328c5` |

AE завершился с кодом 0. Sol сверил десять оригиналов, пустую резервную папку и отсутствие временных установок.
Отчёт `report-1797242081709011000.json` содержит `PASS` и `RESTORED`.
SHA-256 отчёта — `b8af7e84a2ecd03d9c1693b11c633b5ae0d3726df480d8632caf6097ca829415`.
Архив `build-ae-hot-loader/evidence/4507d71b5eb24082862f7bf74c408e19/evidence.tar.gz`.
SHA-256 архива — `b7f9824ff4b29d0cea22f3aad44c991e64dd398a041518e96f5b90caa2f0257e`.

## Происхождение

AdrianEddy [добавил обработку прозрачности](https://github.com/virtualritz/after-effects/commit/680137d48ffbb0b69822fba4fbf4cc6d8dffb120) 27 декабря 2023 года.
В SDK Adobe 25.6_61 нет примера Simplest. Префикс `ADBE` и идентификатор `com.adobe.AfterEffects.Simplest` задаёт сам [проект](https://github.com/virtualritz/after-effects/tree/83dcc93734fd5db1335b6ec83cba7a6505a39dcc/examples/simplest).
Собрали неизменённые исходники из этой ревизии. Лицензия — MIT или Apache-2.0.

## Идентификация сборки

| Проверка | Результат |
|---|---|
| Репозиторий | `virtualritz/after-effects` · `83dcc93734fd5db1335b6ec83cba7a6505a39dcc` |
| Версия | Cargo 0.0.1 · PiPL 1.0.0 Develop 0 (`524288`) · matchName `ADBE Simplest` |
| Интерфейс | PiPL 16000, `ma64`, API 13.28. Заголовки SDK 25.6_61 объявляют 13.29. |
| Файл | Mach-O arm64 · минимум macOS 12.0 · экспорты `EffectMain`, `PluginDataEntryFunction2` · только системные зависимости |
| SHA-256 исходника `src/lib.rs` | `96da00ae94b177042b7078d7358746aa1529915a4e14a85e3d318b1a22af1e60` |
| SHA-256 `Contents/MacOS/Simplest` | `20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b` |
| SHA-256 списка пяти файлов `files.sha256` | `4494cc348e72572ba9454e569ee348de603b80bf8b22e66586278215334710fd` |

Локальная папка — `build-ae-hot-loader/third-party/simplest-83dcc93734fd-arm64/`.
Использовали Rust 1.98.1, `cargo build --frozen --release --target aarch64-apple-darwin`, встроенные привязки SDK 25.6 и локальную подпись.
В папке лежат `Cargo.lock`, `inputs.sha256`, `build-info.txt`, `pipl.txt` и два сценария сборки.
Смена пути к исходникам в `rebuild.zsh` изменила SHA-256 исполняемого файла.
При фиксированном пути `rebuild-fixed.zsh` повторил все пять файлов побайтно в новом каталоге.
Для обоих испытаний берём только проверенную копию первой сборки.

```sh
cd build-ae-hot-loader/third-party/simplest-83dcc93734fd-arm64
shasum -a 256 files.sha256
shasum -a 256 -c files.sha256
codesign --verify --strict --verbose=2 Simplest.plugin
xcrun DeRez -only PiPL -useDF Simplest.plugin/Contents/Resources/Simplest.rsrc
```

## Что потребуется мосту

- [Эффект](https://github.com/virtualritz/after-effects/blob/83dcc93734fd5db1335b6ec83cba7a6505a39dcc/examples/simplest/src/lib.rs) получает входной слой и один параметр `Opacity` типа `PF_Param_FLOAT_SLIDER` от 0 до 100. При настройке нужен `inter.add_param`.
- [Обвязка Rust](https://github.com/virtualritz/after-effects/blob/83dcc93734fd5db1335b6ec83cba7a6505a39dcc/after-effects/src/plugin_base.rs) через `SPBasicSuite` получает `PF_HandleSuite1`. Она создаёт `global_data` при `GLOBAL_SETUP` и освобождает при `GLOBAL_SETDOWN`. Состояние экземпляра отсутствует.
- [Обработка кадра](https://github.com/virtualritz/after-effects/blob/83dcc93734fd5db1335b6ec83cba7a6505a39dcc/after-effects/src/pf/layer.rs) использует `extent_hint`, `PF_WorldSuite2.PF_GetPixelFormat` и `in_data.utils->iterate` для ARGB8. Для 16 бит служит `iterate16`. Начинаем с ARGB8.
- [GainBridge](../experiments/marker_bridge/GainBridge.cpp) принимает только Skeleton, ожидает Gain и Color, отвергает `global_data` и ограничивает файл 128 КиБ. Simplest занимает 491600 байт. Нужен отдельный профиль с проверкой всех пяти файлов и жизненного цикла `global_data`.

## Как отличить результат

### Пункт 3.2 · условия до запуска

Проверяем, применит ли AE 2025 исходный Simplest без моста и сохранит ли прозрачность при экспорте.
Берём чёрный непрозрачный слой 64×48 в прозрачной композиции того же размера. Нумеруем столбцы с нуля.
Эффект сохраняет RGB и вычисляет `floor(255 × Opacity / 100)` внутри слоя.

| Кадр | Центр слоя | Opacity | Альфа в столбцах 0–15 | Альфа в столбцах 16–63 |
|---|---|---|---|---|
| A | 32, 24 | 20 | 51 | 51 |
| B | 48, 24 | 60 | 0 | 153 |
| OFF | 48, 24 | 60, эффект выключен | 0 | 255 |

Во всех строках RGB равен нулю. Проверяем каждый канал каждого пикселя PNG RGBA8. Допуск нулевой.
RGB без записанного альфа-канала отклоняем. Сохранение и повторное открытие с результатом B проверяем позднее через мост.
При совпадении всех кадров и восстановлении принимаем эталон. При ошибке сохраняем отчёт и выясняем причину до нового запуска.

В Plug-ins AE 2025 и обоих каталогах MediaCore не нашли файлов `Simplest.plugin` и `Simplest`.
До испытаний проверим [реестр и загруженные модули](../experiments/startup_calibration/CalibrationObserver.cpp) внутри отдельного AE.
При штатной загрузке требуем единственное совпадение `ADBE Simplest` и точный путь с проверенной контрольной суммой.
Перед подключением моста требуем отсутствие этого имени и модуля. После подключения сверяем модуль и неизменность полного реестра.
При конфликте останавливаем проверку. Посторонние плагины оставляем на месте.
