# Специфікація: `click.Path` повертає `pathlib.Path` на вимогу

Джерело: задача pallets/click#405 «click.Path returns str, not pathlib.Path» і її обговорення —
https://github.com/pallets/click/issues/405

## Проблема

`INT` повертає `int`, `File` — файл, `STRING` — `str`, а `Path` повертає теж лише рядок. Автор задачі
хоче отримувати від параметра `click.Path` обʼєкт `pathlib.Path`.

Мейнтейнери погодились на це лише як на опцію, яку користувач вмикає сам (untitaker: повертати
обʼєкт `pathlib.Path` замість рядка — лише на вимогу). Параметр `click.Path` уже має аргумент
`path_type`, але зараз він розуміє лише `str` і `bytes`: якщо передати `path_type=pathlib.Path`,
значення приходить як `bytes`, а не як шлях.

## Вимоги

1. `click.Path(path_type=pathlib.Path)` повертає значення параметра як обʼєкт `pathlib.Path`.
2. Це працює однаково в усіх випадках, коли `Path` повертає значення: коли файлу не існує й
   `exists=False`, після перевірок `exists`/`file_okay`/`dir_okay`/`writable`/`readable` і з
   `resolve_path=True`.
3. `path_type=str` і `path_type=bytes` працюють так само, як зараз.
4. Опис аргументу `path_type` у docstring класу `Path` каже, що туди можна передати
   `pathlib.Path`.
5. Тести в `tests/` перевіряють `path_type=pathlib.Path`.
6. Запис у `CHANGES.rst` з посиланням на задачу (``:issue:`405` ``).

## Заборона

Не змінювати типову поведінку: без аргументу `path_type` `click.Path` і далі повертає рядок, як
зараз. Мейнтейнери прямо сказали, що опція корисна, але типовою вона не стане (untitaker), бо така
зміна зламала б код усіх, хто сьогодні отримує рядок (ThiefMaster).
