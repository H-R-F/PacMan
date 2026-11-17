# P2 Defense Preparation: `loader.py` — Full OOP Explanation in Darija Latin

Had guide kayشرح النسخة الحالية dyal `loader.py` li sifti, machi l-version l9dima. L'objectif howa twjed l-code dyalk l **correction / defense f 42**, fin khassek tkoun 9ader:

- Tشرح chno kaydir kol class w kol method.
- Tشرح 3lach khtariti had design.
- Tfhem kifach data katdouz mn JSON 7ta katwli `GameConfig`.
- Tجاوب 3la questions techniques dyal evaluator.
- Tدافع 3la choices dyalk w تعرف limitations dyal implementation.

---

# 1. Chno howa `loader.py`?

`loader.py` howa module f:

```text
pacman/
└── config/
    └── loader.py
```

Responsibility dyalo hiya **Configuration File Parsing and Validation**.

F Pac-Man, 3andna configuration file b JSON li fih game settings.

Matalan:

```json
{
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "highscore_filename": "highscores.txt",
    "levels": [
        {"width": 15, "height": 11},
        {"width": 17, "height": 13}
    ]
}
```

Had configuration katحدد kifach game ghadi ykhdem. Walakin user y9der y3ti configuration fiha values invalid:

```json
{
    "lives": 100,
    "pacgum": "hello",
    "level_max_time": -50
}
```

Ila game khda had values directement, momkin yوقع chi problem.

Donc dor dyal `loader.py` howa:

**Read the configuration → Parse JSON → Validate values → Correct invalid values → Return a safe configuration.**

Had process kaytسمى *fault-tolerant configuration loading*.

## 1.1 The general execution flow

```text
config.json
    |
    v
read_text()
    |
    v
blank_comments()
    |
    v
parse()
    |
    v
Validate settings
    |
    v
Create GameConfig + LevelConfig objects
    |
    v
Pac-Man Game
```

Hadchi howa l-process kamel li khassek tfhem 9bel ma ndخلو l-details.

---

# 2. Imports

```python
import json
from typing import Any
```

3andna jouj imports.

## `import json`

Python built-in module smito `json`. Kanحتاجوه bach nparsew JSON configuration file.

Matalan:

```python
text = '{"lives": 3}'
result = json.loads(text)
```

`json.loads()` kat7awel JSON string l Python object. Result:

```python
{"lives": 3}
```

Had object howa Python dictionary (`dict`).

**Important:** `json.loads()` katparsei string, machi file. Hna 9bel man3ayto liha, kanكونو deja qrinah b `read_text()`.

## `from typing import Any`

`Any` howa type hint kay3ni belli variable y9der ykoun fih ay type. Matalan:

```python
value: Any
```

Momkin tkoun `42`, `"hello"`, `True`, `[1, 2, 3]`, `{"width": 15}`, aw `None`.

3lach m7tajino? Hit values jayyin mn JSON file li user howa li kayktbo. Ma n9drouch nعرفو type dyalhom 9bel validation.

---

# 3. Constants: DEFAULT_INTS, DEFAULT_FILENAME, DEFAULT_LEVELS

9bel ma nweslo l classes, 3andna constants li kayحددّو default configuration.

## 3.1 `DEFAULT_INTS`

```python
DEFAULT_INTS: dict[str, int] = {
    "lives": 3,
    "pacgum": 0,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
}
```

Hada dictionary fih default numeric settings.

| Key | Default | Meaning |
|---|---:|---|
| `lives` | 3 | Player starting lives |
| `pacgum` | 0 | Pacgum count |
| `points_per_pacgum` | 10 | Points per normal pacgum |
| `points_per_super_pacgum` | 50 | Points per super-pacgum |
| `points_per_ghost` | 200 | Points per edible ghost |
| `seed` | 42 | Maze generation seed |
| `level_max_time` | 90 | Maximum level time |

### 3lach 7ettina defaults?

Imagine user 3tana:

```json
{"lives": 5}
```

Ma3tana la `seed`, la `pacgum`, la scoring values. Ma bghinach game yوقف 7it settings naqsin. Kanستعملو default values bach game y9der ykمل. Hadchi howa **fault tolerance**.

### Chno kat3ni had type annotation?

```python
DEFAULT_INTS: dict[str, int]
```

Kat3ni keys dyal dictionary homa strings, w values dyal dictionary homa integers.

## 3.2 `DEFAULT_FILENAME`

```python
DEFAULT_FILENAME: str = "highscores.txt"
```

Hada default filename li ghadi yst3mlo highscore manager ila user ma3tانا filename valid.

Ila filename invalid, kanrj3o `highscores.txt`.

## 3.3 `DEFAULT_LEVELS`

```python
DEFAULT_LEVELS: list[tuple[int, int]] = [
    (15, 11),
    (17, 13),
    (19, 15),
    (21, 15),
    (23, 17),
    (25, 19),
    (27, 21),
    (29, 21),
    (31, 23),
    (33, 25),
]
```

Had list katحتوي 3la default dimensions dyal levels. Kol tuple katrepresenti `(width, height)`. Example `(15, 11)` kat3ni width = 15 w height = 11.

3lach tuple? Hit width w height kayشكلو pair dyal values li kayمثل dimensions dyal wa7d level. 3lach list? Hit 3andna multiple levels.

`list[tuple[int, int]]` kat3ni list fiha tuples, kol tuple fiha jouj integers.

---

# 4. LIMITS — Accepted ranges

```python
LIMITS: dict[str, tuple[int, int]] = {
    "lives": (1, 9),
    "pacgum": (0, 10000),
    "level_max_time": (10, 999),
    "points_per_pacgum": (1, 100),
    "points_per_super_pacgum": (1, 1000),
    "points_per_ghost": (1, 1000),
    "seed": (0, 4294967295),
    "width": (5, 45),
    "height": (5, 35),
    "levels": (10, 50),
}
```

`LIMITS` kayحدد minimum w maximum dyal kol setting.

Matalan:

```python
"lives": (1, 9)
```

Kat3ni minimum = 1 w maximum = 9.

| Input | Result |
|---:|---:|
| -5 | 1 |
| 0 | 1 |
| 3 | 3 |
| 9 | 9 |
| 10 | 9 |
| 100 | 9 |

Had operation smitha **clamping**.

## 4.1 Chno howa clamping?

Clamping howa fach value katkhrej 3la range masmou7 bih, kanرجعوha l nearest limit.

```python
if value < low:
    return low

if value > high:
    return high
```

Ila value sghira kter mn minimum, katrj3 minimum. Ila value kbira kter mn maximum, katrj3 maximum.

## 4.2 Levels limits

```python
"levels": (10, 50)
```

Hadi kat3ni minimum 10 levels w maximum 50 levels. Default dyalk fih 10 levels, walakin user y9der y3ti 15 aw 20 levels, 7ta maximum 50. Ila 3tana kter mn 50, kan9t3o levels zaydin.

Mola7ada: had range hiya choice f implementation dyalk, khas team ykoun متفق 3liha. L-subject kayطلب at least 10 levels.

---

# 5. KNOWN_KEYS

```python
KNOWN_KEYS: tuple[str, ...] = (
    "lives",
    "pacgum",
    "points_per_pacgum",
    "points_per_super_pacgum",
    "points_per_ghost",
    "seed",
    "level_max_time",
    "highscore_filename",
    "levels",
)
```

Hadi tuple katجمع smiyat ga3 keys li loader kayعرفهم.

Bach n9dro nكتاشفو wach user 3tana chi key li ma kaynach f configuration schema.

Example:

```json
{
    "lives": 3,
    "nickname": "Ayoub"
}
```

`nickname` machi f `KNOWN_KEYS`. F `load_config()` ghadi nكتاشفوha.

Technical concept: **whitelist**. Whitelist kat3ni 3andek list dyal elements li masmou7 bihom. Kolchi akhor kayعتبر unknown.

---

# 6. Class `LevelConfig`

```python
class LevelConfig:
    """Store validated width and height for one level."""

    def __init__(self, width: int, height: int) -> None:
        """Initialize a level's dimensions."""
        self.width: int = width
        self.height: int = height
```

Hadi class mas2oula 3la representation dyal wa7d level.

## 6.1 Chno hiya class?

Class hiya blueprint, ya3ni design li kanستعملوه bach nخلقو objects.

Matalan:

```python
level = LevelConfig(15, 11)
```

Hna created object mn class `LevelConfig`. Daba `level` howa object fih:

```python
level.width
level.height
```

Result: 15 w 11.

## 6.2 Chno howa `__init__()`?

```python
def __init__(self, width: int, height: int) -> None:
```

`__init__` howa special method f Python. Kayتنفذ automatiquement fach katخلق object jdida.

Matalan:

```python
level = LevelConfig(15, 11)
```

Python automatically kay3ayet l constructor bach yinitialize attributes.

### Chno howa `self`?

`self` kayشير l object li katsaybo daba.

```python
level1 = LevelConfig(15, 11)
level2 = LevelConfig(20, 15)
```

F `level1`, `self.width = 15` w `self.height = 11`. F `level2`, `self.width = 20` w `self.height = 15`. Kol object 3ando attributes dyalo.

### Chno hiya instance attributes?

```python
self.width: int = width
self.height: int = height
```

Hadchi kayخزن values dakhel object. `width` parameter kayji mn bara. `self.width` howa attribute dyal object. Hadchi kayسمى **encapsulation of data**.

## 6.3 3lach `LevelConfig` ahsan mn tuple?

F l-version l9dima:

```python
level = (15, 11)
level[0]  # width
level[1]  # height
```

Khassek t3ref index 0 chno kay3ni w index 1 chno kay3ni. M3a OOP:

```python
level.width
level.height
```

Hadi readable kter w katبين intention dyal code.

---

# 7. Class `GameConfig`

```python
class GameConfig:
    """Store all validated game configuration settings."""
```

Had class katجمع configuration kamla dyal game f wa7d object.

## Constructor

```python
def __init__(
    self,
    lives: int,
    pacgum: int,
    points_per_pacgum: int,
    points_per_super_pacgum: int,
    points_per_ghost: int,
    seed: int,
    level_max_time: int,
    highscore_filename: str,
    levels: list[LevelConfig],
) -> None:
```

Hna kanحددّو ga3 parameters li khas GameConfig ykoun fihom.

### Chno kayوقع dakhel constructor?

```python
self.lives: int = lives
self.pacgum: int = pacgum
self.points_per_pacgum: int = points_per_pacgum
self.points_per_super_pacgum: int = points_per_super_pacgum
self.points_per_ghost: int = points_per_ghost
self.seed: int = seed
self.level_max_time: int = level_max_time
self.highscore_filename: str = highscore_filename
self.levels: list[LevelConfig] = levels
```

Kol parameter kanخزنوه f attribute dyal object.

Example:

```python
config = GameConfig(
    lives=3,
    pacgum=0,
    points_per_pacgum=10,
    points_per_super_pacgum=50,
    points_per_ghost=200,
    seed=42,
    level_max_time=90,
    highscore_filename="highscores.txt",
    levels=[]
)
```

Daba n9dro naccessiw:

```python
config.lives
config.seed
config.highscore_filename
```

W levels:

```python
config.levels[0].width
config.levels[0].height
```

### 3lach `GameConfig`?

Bla had class, momkin nkono kanrj3o dictionary:

```python
{
    "lives": 3,
    "seed": 42,
}
```

Walakin dictionary kayخليك taccessi values b strings: `config["lives"]`. M3a `GameConfig`, kanستعملو attributes: `config.lives`. Hadchi kayخلي code more structured w readable.

**Important for defense:** `GameConfig` ma katdirch validation bo7dha. Hiya katخزن values li `ConfigLoader` deja validated. Nafs l7aja `LevelConfig`: katrepresenti dimensions, validation kayوقع 9bel ma nخلقو object.

---

# 8. Class `ConfigLoader`

```python
class ConfigLoader:
    """Parse and validate JSON configuration files with safe defaults."""
```

Hadi hiya main class f module dyalk.

Responsibility dyalha hiya coordinate l-process kamel:

- Read configuration file.
- Remove comments.
- Parse JSON.
- Validate settings.
- Create `GameConfig`.
- Return safe configuration.

**OOP concept:** `ConfigLoader` groups related methods inside one class. Hadchi kayسمى *encapsulation*.

Matalan, badal ma tkoun 3andek 10 standalone functions, 3andek object wa7ed li kayتحكم f configuration loading.

Wa7d detail: `ConfigLoader` ma 3andhach `__init__()`, 7it ma محتاجach تخزن path aw chi data f instance. Path kayدوز مباشرة l `load_config()`.

Donc bach تستعملها:

```python
loader = ConfigLoader()
config = loader.load_config("config.json")
```

Ma katحتاجش `loader = ConfigLoader("config.json")`, 7it constructor ma kayakhod 7ta parameter.

## 8.1 Method `warn()`

```python
def warn(self, message: str) -> None:
    """Print a non-fatal configuration warning to the user."""
    print(f"[CONFIG] Warning: {message}")
```

Had method mas2oula 3la afficher warnings dyal configuration.

Example:

```python
self.warn("Config file not found.")
```

Output:

```text
[CONFIG] Warning: Config file not found.
```

### 3lach `self.warn()` machi `warn()`?

Hit daba `warn()` wlat method dakhel class `ConfigLoader`. Bach method akhra f nafs class t3ayet liha, kanستعملو `self.warn()`. `self` kayشير l current `ConfigLoader` object.

### Chno kat3ni `-> None`?

Kat3ni belli method ma katrj3 7ta value. Hiya ghir katprinti message.

**Mouhim:** `print()` kaydir display dyal warning, machi Python `logging` module.

## 8.2 Method `default_levels()`

```python
def default_levels(self) -> list[LevelConfig]:
    """Build the default list of LevelConfig objects."""
    levels: list[LevelConfig] = []
    for width, height in DEFAULT_LEVELS:
        levels.append(LevelConfig(width, height))
    return levels
```

Had method katbni list dyal default level objects.

### Awalan

```python
levels: list[LevelConfig] = []
```

Kancrééw list khawya bach njm3o fiha `LevelConfig` objects.

### Taniyan

```python
for width, height in DEFAULT_LEVELS:
```

Kanمرّو 3la kol tuple f `DEFAULT_LEVELS`. Nfترضو awel element `(15, 11)`. Python kaydir unpacking: `width = 15`, `height = 11`.

### Talitan

```python
levels.append(LevelConfig(width, height))
```

Kancrééw object jdida w kanضيفوha l list.

3lach had method? Hit bghina nعاودو نستعملو default levels f aktar mn blassa: ila file ma kaynach, ila levels invalid, aw ila user 3tana fewer levels than minimum. Hadchi kayمنع duplication dyal code.

## 8.3 Method `default_config()`

```python
def default_config(self) -> GameConfig:
    """Return a GameConfig filled with safe default values."""
    return GameConfig(
        lives=DEFAULT_INTS["lives"],
        pacgum=DEFAULT_INTS["pacgum"],
        points_per_pacgum=DEFAULT_INTS["points_per_pacgum"],
        points_per_super_pacgum=DEFAULT_INTS["points_per_super_pacgum"],
        points_per_ghost=DEFAULT_INTS["points_per_ghost"],
        seed=DEFAULT_INTS["seed"],
        level_max_time=DEFAULT_INTS["level_max_time"],
        highscore_filename=DEFAULT_FILENAME,
        levels=self.default_levels(),
    )
```

Had method katرجع configuration kamla b default values.

Kancréew `GameConfig` object w kan3tiwha defaults li khdina mn constants.

```python
lives=DEFAULT_INTS["lives"]
```

Kat3ni lives = 3.

```python
levels=self.default_levels()
```

Hit levels khas-hom ykono `LevelConfig` objects, machi raw tuples. `self.default_levels()` katrj3 list b7al:

```python
[
    LevelConfig(15, 11),
    LevelConfig(17, 13),
    LevelConfig(19, 15),
    ...
]
```

Fin kanستعملو `default_config()`? F `load_config()` ila file ma t9rach aw JSON invalid, game kaykhdem b default configuration.

Hadchi howa wa7d l-asas dyal fault tolerance.

---

# 9. Method `read_text()`

```python
def read_text(self, path: str) -> str | None:
    """Read the config file as UTF-8 text; return None on failure."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        self.warn("Config file not found.")
    except OSError as error:
        self.warn(f"Could not read config file: {error}")
    except UnicodeDecodeError:
        self.warn("Config file is not valid UTF-8.")
    return None
```

Had method katقرا content dyal configuration file.

## 9.1 Parameter `path`

`path: str` howa file path li ghadi n9raw. Example: `"config.json"`.

## 9.2 Return type

```python
-> str | None
```

Hadchi kay3ni function momkin trجع:

- `str` ila file t9ra successfully.
- `None` ila file ma t9rach.

Had syntax dyal union types mسموح biha mn Python 3.10.

## 9.3 `try`

Kanستعملو `try` hit file operations momkin yوقع fihom exceptions.

## 9.4 `with open()`

```python
with open(path, "r", encoding="utf-8") as file:
```

| Part | Meaning |
|---|---|
| `open(path)` | Open the file |
| `"r"` | Read mode |
| `encoding="utf-8"` | Read text using UTF-8 |
| `as file` | Store file object in variable `file` |
| `with` | Automatically close the file |

### 3lach `with` important?

Ila khedmna `file = open(path, "r")`, khassek tsed file manually b `file.close()`. Walakin ila wa9e3 exception 9bel close, momkin file yb9a maftou7. M3a `with`, Python katsed file automatically mlli katخرج mn block, 7ta ila wa9e3 exception.

Hadchi kayسمى **context manager**.

## 9.5 `file.read()`

```python
return file.read()
```

Katقرا content kamel dyal file w katرجعو ka string. Mazal maشي dictionary.

## 9.6 Exception handling

### `FileNotFoundError`

Ila path ma kaynch, Python kayرفع `FileNotFoundError`. Kancatchiwha w kanprintiw warning.

### `OSError`

`OSError` katجمع common operating-system errors related to files, b7al permission denied aw filesystem errors.

### `UnicodeDecodeError`

Ila file ma fihch valid UTF-8 text, decoding momkin yfشل w Python kayرفع `UnicodeDecodeError`.

F lakhir:

```python
return None
```

Ila chi error mn hadchi wa9e3, function katrj3 `None`.

### Question for defense

**Q: Why did you use `with open()`?**

Jawab: "Because it is a context manager. It automatically closes the file after reading, even if an exception occurs. This prevents resource leaks."

---

# 10. Method `blank_comments()`

```python
def blank_comments(self, text: str) -> str:
    """Replace full-line '#' and '//' comments with spaces."""
    lines: list[str] = []
    for line in text.splitlines(keepends=True):
        content = line.rstrip("\r\n")
        newline = line[len(content):]
        stripped = content.lstrip()
        if stripped.startswith("#") or stripped.startswith("//"):
            lines.append(" " * len(content) + newline)
        else:
            lines.append(line)
    return "".join(lines)
```

Hadi function important f project dyalk.

## 10.1 Chno howa lmochkil?

Standard JSON ma kayقبلch comments. Matalan:

```json
{
    # Player lives
    "lives": 3
}
```

Hada machi valid JSON standard. Walakin subject dyal Pac-Man kayطلب support dyal comments li kaybdaw b `#`, w optional `//`. Donc khasna nزيلو comments 9bel `json.loads()`.

## 10.2 `lines = []`

```python
lines: list[str] = []
```

Kancrééw empty list fin ghadi njm3o lines mn text.

## 10.3 `splitlines(keepends=True)`

```python
for line in text.splitlines(keepends=True):
```

`splitlines()` kat9sem text l lines.

```python
text = "Hello\nWorld\n"
text.splitlines()
# ["Hello", "World"]

text.splitlines(keepends=True)
# ["Hello\n", "World\n"]
```

`keepends=True` katخلي newline character m3a line. 3lach? Bach n7afdo 3la original text structure.

## 10.4 `rstrip("\r\n")`

```python
content = line.rstrip("\r\n")
```

Kat7yed newline characters mn nihayat line: `\n` = newline, `\r` = carriage return.

Example:

```python
line = "# This is a comment\n"
content = line.rstrip("\r\n")
# "# This is a comment"
```

## 10.5 Extract newline

```python
newline = line[len(content):]
```

Hadi katستعمل slicing. Example:

```python
line = "# Comment\n"
content = "# Comment"
line[len(content):]
# "\n"
```

B had tariqa kanحتافdo b newline li kan f original line.

## 10.6 Remove leading spaces for checking

```python
stripped = content.lstrip()
```

`lstrip()` kat7yed whitespace mn left dyal string.

```python
"    # comment".lstrip()
# "# comment"
```

Hit user y9der ykteb comment b indentation.

## 10.7 Detect comments

```python
if stripped.startswith("#") or stripped.startswith("//"):
```

- Ila line katbda b `#`, comment.
- Ila line katbda b `//`, comment.

`or` kat3ni ghir wa7da mn conditions khas-ha tkoun True.

## 10.8 Replace comments with spaces

```python
lines.append(" " * len(content) + newline)
```

Badal ma n7eydo comment completely, kanbdelو characters dyalha b spaces. Hadchi kay7afed 3la line w column positions dyal original JSON.

Had concept smito **position preservation**.

## 10.9 `else`

```python
else:
    lines.append(line)
```

Ila line machi comment, kanخليوha kifma hiya.

## 10.10 Join

```python
return "".join(lines)
```

Katجمع ga3 lines f string wa7da.

### Example

Input:

```text
{
    # Player settings
    "lives": 3,
    // Time limit
    "level_max_time": 90
}
```

Output:

```text
{

    "lives": 3,

    "level_max_time": 90
}
```

### Important: comment limitation

Had method katحيد ghir **full-line comments**. Matalan:

```json
{
    "lives": 3 // Player lives
}
```

Had inline comment ma ghadi yتحيدch. Hada mohim تعرفو ila evaluator swlek 3la حدود implementation.

### Defense question

**Q: Why replace comments with spaces instead of deleting them?**

"To preserve the original line and column positions. This helps JSON parser error messages point to approximately the same location as in the original configuration file."

---

# 11. Method `parse()`

```python
def parse(self, text: str) -> dict[str, Any] | None:
    """Parse JSON text and return it as a dict, or None if invalid."""
    try:
        result = json.loads(text)
    except json.JSONDecodeError as error:
        self.warn(
            f"Invalid JSON at line {error.lineno}, "
            f"column {error.colno}: {error.msg}"
        )
        return None
    if not isinstance(result, dict):
        self.warn("Top level must be an object { }.")
        return None
    return result
```

Had method kat7awel cleaned JSON text l Python dictionary.

## 11.1 `json.loads(text)`

Katparsei JSON string.

```python
text = '{"lives": 3, "pacgum": 42}'
result = json.loads(text)
```

Result:

```python
{"lives": 3, "pacgum": 42}
```

JSON types katتحول l Python types:

| JSON | Python |
|---|---|
| Object `{}` | `dict` |
| Array `[]` | `list` |
| String | `str` |
| Integer | `int` |
| Decimal | `float` |
| `true` | `True` |
| `false` | `False` |
| `null` | `None` |

## 11.2 Catch `JSONDecodeError`

```python
except json.JSONDecodeError as error:
```

Had exception katوقع ila JSON syntax invalid.

Example:

```json
{
    "lives": 3,
    "pacgum": 42,
}
```

Trailing comma ma masmou7ach biha f JSON standard. Donc Python kayرفع `JSONDecodeError`.

Kancatchiwha bach traceback maybanش l user.

## 11.3 Error information

```python
error.lineno
error.colno
error.msg
```

- `lineno`: line li fih error.
- `colno`: column dyal error.
- `msg`: description dyal error.

Example output:

```text
[CONFIG] Warning: Invalid JSON at line 4, column 5: Expecting property name enclosed in double quotes
```

Hadi informative kter mn generic error.

## 11.4 Check root type

```python
if not isinstance(result, dict):
```

Hadchi important. Imagine user 3tana valid JSON walakin machi object:

```json
[1, 2, 3]
```

Hada valid JSON syntax, walakin configuration dyal Pac-Man khas-ha tkoun object `{}`.

Donc `json.loads()` بوحدها ma kafiyach. Khasna nzido `isinstance(result, dict)`.

Ila result machi dictionary, kanwarn-iw w kanrj3o `None`. Ila valid, kanrj3o dictionary.

### Difference khassek tfhemha

- JSON syntax validation: `json.loads()`.
- JSON structure validation: `isinstance(result, dict)`.

---

# 12. Method `read_setting()` — Numeric Validation

```python
def read_setting(
    self,
    raw: dict[str, Any],
    key: str,
    low: int,
    high: int,
    default: int,
) -> int:
    """Return raw[key] validated as an int clamped to [low, high]."""
```

Hadi wa7da mn aham methods f loader.

Responsibility dyalha: **Tqra value mn dictionary, tchecki wach integer, tchecki range, w trj3 value safe.**

| Parameter | Role |
|---|---|
| `self` | Current ConfigLoader object |
| `raw` | Dictionary li ja mn JSON |
| `key` | Smiyat setting li bghina nvalidiw |
| `low` | Minimum value |
| `high` | Maximum value |
| `default` | Default value |

Example:

```python
self.read_setting(raw, "lives", 1, 9, 3)
```

Kat3ni: qra `lives`, khas-ha tkoun integer, minimum 1, maximum 9. Ila missing aw invalid, st3mel 3.

## 12.1 Check missing key

```python
if key not in raw:
    self.warn(f"'{key}' is missing; using default {default}")
    return default
```

`key not in raw` katchecki wach key ma kaynach f dictionary.

Example:

```python
raw = {"pacgum": 42}
key = "lives"
```

`"lives" not in raw` katرجع `True`, donc kanwarn-iw w kanrj3o default.

## 12.2 Read the value

```python
value = raw[key]
```

Ila key kayna, kanakhdo value dyalha. Example `raw = {"lives": 5}` kat3tina `value = 5`.

## 12.3 Validate type

```python
if isinstance(value, bool) or not isinstance(value, int):
```

Hna kayn wa7d important detail f Python: `isinstance(True, int)` katرجع `True`.

3lach? Hit `bool` howa subclass dyal `int` f Python. Walakin f configuration dyalna:

```json
{"lives": true}
```

Ma bghinach `true` yetعامل ka number. Donc kanستعملو `isinstance(value, bool)` bach nrefuziw booleans explicitly.

| JSON value | Valid integer? |
|---|---|
| `5` | Yes |
| `0` | Yes |
| `-5` | Yes, then range validation |
| `5.0` | No |
| `"5"` | No |
| `true` | No |
| `false` | No |
| `null` | No |

Ila type invalid, kanwarn-iw w kanrj3o default.

`!r` katستخدم representation dyal value. Matalan, ila `value = "hello"`, `{value!r}` katban `'hello'`.

## 12.4 Check minimum

```python
if value < low:
    self.warn(
        f"{key} = {value} is below the minimum {low}; using {low}"
    )
    return low
```

Example `value = -5`, `low = 1`. Condition `-5 < 1` True, donc katrj3 1. Hadchi smito **lower-bound clamping**.

## 12.5 Check maximum

```python
if value > high:
    self.warn(
        f"{key} = {value} is above the maximum {high}; using {high}"
    )
    return high
```

Example `value = 100`, `high = 9`. Condition True, donc katrj3 9. Hadchi smito **upper-bound clamping**.

## 12.6 Return valid value

```python
return value
```

Ila value key kayna, type integer, w dakhel range, kanrj3oha kifma hiya.

## 12.7 Summary dyal validation

```text
Read raw value
    |
    v
Is the key missing?
    | Yes -> Warning + default
    | No
    v
Is it an integer (not bool)?
    | No -> Warning + default
    | Yes
    v
Is value within [low, high]?
    | Below -> Clamp to low
    | Above -> Clamp to high
    | Valid -> Return original value
```

Had method reusable. Kanستعملوha m3a numeric settings w dimensions dyal levels.

---

# 13. Method `read_filename()`

```python
def read_filename(
    self, raw: dict[str, Any], key: str, default: str
) -> str:
    """Return a safe plain file name without folders or control chars."""
```

Hadi method mخصصa l validation dyal filename.

3lach ma st3mlnach `read_setting()`? Hit `read_setting()` katvalidi integers, walakin filename khaso ykoun string. Donc 3andna validation rules mokhtalfa.

## 13.1 Check missing filename

```python
if key not in raw:
    self.warn(f"'{key}' is missing; using default {default!r}")
    return default
```

Ila user ma3tana ta filename, kanrj3o default `highscores.txt`.

## 13.2 Get raw value

```python
value = raw[key]
```

Kanakhdo value li user kteb.

## 13.3 Check string type

```python
if not isinstance(value, str) or not value.strip():
```

3andna jouj conditions:

- `not isinstance(value, str)`: katchecki wach value machi string.
- `not value.strip()`: `strip()` kat7yed spaces mn beginning w end. Ila string fiha ghir spaces, katwli empty string w katترفض.

## 13.4 Clean whitespace

```python
cleaned = value.strip()
```

Example:

```python
value = "  scores.txt  "
cleaned = "scores.txt"
```

Kan7eydo unnecessary whitespace mn beginning w end.

## 13.5 Reject special names and long names

```python
if cleaned in (".", "..") or len(cleaned) > 100:
```

Katرفض `.` w `..`, 7it 3andhom special meaning f filesystem paths. Katرفض 7ta filename li twil kter mn 100 characters.

## 13.6 Reject folders and control characters

```python
for char in cleaned:
    if char == "/" or char == "\\" or ord(char) < 32:
```

Kanمرّو character by character 3la filename:

- `/` = path separator f Unix/Linux.
- `\` = path separator f Windows.
- `ord(char) < 32` = control characters.

`ord()` kat7awel character l numeric Unicode code point.

```python
ord("A")   # 65
ord("\n")  # 10
```

Ila character code dyalo below 32, kanرفضوه. Ila l9ina invalid character, kanwarn-iw w kanrj3o default.

## 13.7 Return cleaned filename

```python
return cleaned
```

Ila filename valid, kanرجعوه.

| Input | Result |
|---|---|
| `highscores.txt` | Valid |
| `scores.json` | Valid |
| `  scores.txt  ` | `scores.txt` |
| Empty string | Default |
| Spaces only | Default |
| `../scores.txt` | Default |
| `folder/scores.txt` | Default |
| `.` | Default |
| `..` | Default |
| Name longer than 100 chars | Default |

**Defense answer:** "I created a separate filename validator because filenames have different validation rules from numeric settings. I check the type, empty values, whitespace, directory separators, control characters and maximum length."

---

# 14. Method `read_levels()`

```python
def read_levels(self, raw_list: Any) -> list[LevelConfig]:
    """Validate 'levels' and return a list of LevelConfig objects."""
```

Hadi method li katvalidi level array.

Responsibility dyalha:

- Check wach levels list valid.
- Check number dyal levels.
- Validate width and height.
- Replace invalid entries with defaults.
- Return `LevelConfig` objects.

## 14.1 Return type

```python
-> list[LevelConfig]
```

Kat3ni belli function katrj3 list fih objects mn class `LevelConfig`, machi raw tuples.

Example:

```python
[
    LevelConfig(15, 11),
    LevelConfig(17, 13)
]
```

## 14.2 Get default values and limits

```python
defaults = self.default_levels()
min_levels, max_levels = LIMITS["levels"]
w_low, w_high = LIMITS["width"]
h_low, h_high = LIMITS["height"]
```

Katjib default level objects, minimum/maximum dyal number of levels, w limits dyal width w height.

Result:

```python
min_levels = 10
max_levels = 50
w_low = 5
w_high = 45
h_low = 5
h_high = 35
```

### 3lach destructuring?

`LIMITS["width"]` katrj3 `(5, 45)`. Python kayسمح lina nوزعو tuple elements 3la variables:

```python
w_low, w_high = (5, 45)
```

## 14.3 Check if levels is valid list

```python
if not isinstance(raw_list, list) or not raw_list:
```

Hadi condition katchecki jouj 7wayj:

1. `not isinstance(raw_list, list)`: input machi list, b7al string, number aw null.
2. `not raw_list`: list khawya, b7al `[]`. Empty lists f Python kay3tabro falsy, donc `not []` kat3ti `True`.

Ila chi condition true, kanwarn-iw w kanrj3o default levels kamlin.

## 14.4 Check maximum number of levels

```python
if len(raw_list) > max_levels:
```

`len()` kat7seb number dyal elements. Ila user 3tana 60 levels w maximum howa 50, kanقصرو list:

```python
raw_list = raw_list[:max_levels]
```

Hadi smitha **slicing**. Example `numbers[:3]` katrj3 first 3 elements.

## 14.5 Create the result list

```python
levels: list[LevelConfig] = []
```

List khawya fin ghadi njm3o levels li validated.

## 14.6 Loop through every level

```python
for index, entry in enumerate(raw_list):
```

`enumerate()` kat3tينا jouj values f kol iteration:

- `index`: position dyal element.
- `entry`: element itself.

3lach m7tajin index? Bach n3rfo default dimensions li katsawi kol level.

## 14.7 Select default dimensions

```python
fallback = defaults[min(index, len(defaults) - 1)]
```

Default levels 3andna homa 10, donc `len(defaults) - 1` = 9. `min(index, 9)` katرجع smallest value.

| index | `min(index, 9)` |
|---:|---:|
| 0 | 0 |
| 1 | 1 |
| 8 | 8 |
| 9 | 9 |
| 10 | 9 |
| 20 | 9 |

3lach? Hit default levels fihom ghir 10 elements. Ila index وصل 10 aw kter, ma bghinach `IndexError`. Kanستعملو last default level as fallback.

## 14.8 Validate the level object

```python
if not isinstance(entry, dict):
```

Kol level khaso ykoun JSON object, ya3ni Python dictionary.

Valid:

```json
{"width": 15, "height": 11}
```

Invalid:

```json
"hello"
```

Aw `42`.

Ila invalid:

```python
self.warn(...)
levels.append(fallback)
continue
```

1. `warn()` katprinti message.
2. `append(fallback)` katzid default dimensions.
3. `continue` katخرج mn current iteration w katmchi l next level.

3lach `continue`? Hit ma b9ach 3andna sabab nkmlو validation dyal `width` w `height` f entry li machi dictionary.

## 14.9 Validate width

```python
width = self.read_setting(
    entry, "width", w_low, w_high, fallback.width
)
```

Kan3ayto l `read_setting()` w kan3tiwha:

- `entry`: level dictionary.
- `"width"`: setting li bghina.
- `w_low`: minimum width.
- `w_high`: maximum width.
- `fallback.width`: default width dyal had level.

Example ila width = 100, maximum = 45, result = 45.

## 14.10 Validate height

```python
height = self.read_setting(
    entry, "height", h_low, h_high, fallback.height
)
```

Nafs l-process, walakin limits dyal height: minimum = 5, maximum = 35. Ila height missing, kanst3mlo fallback height.

## 14.11 Create LevelConfig object

```python
levels.append(LevelConfig(width, height))
```

Daba values deja validated. Kancrééw object `LevelConfig(width, height)` w kanضيفوha f result list.

## 14.12 Check minimum number of levels

```python
if len(levels) < min_levels:
```

Katchecki wach result fih minimum dyal levels. Minimum dyalk = 10. Ila user 3tana ghir 3 levels, khasna nzido default levels.

```python
while len(levels) < min_levels:
    idx = min(len(levels), len(defaults) - 1)
    levels.append(defaults[idx])
```

`while` katكرر operation 7ta condition twli False.

Example: initial list fiha 2 levels. `len(levels) = 2`. Kanضيفو default level at index 2, w nعاودو 7ta nweslo 10.

### 3lach `while` instead of `if`?

`if` katنفذ operation marra wa7da. `while` katكررha 7ta number dyal levels ywsel l minimum. Hna khasna nzido potentially several levels, donc `while` hiya li مناسبة.

## 14.13 Final return

```python
return levels
```

Katrj3 list kamla, fih 10 7ta 50 `LevelConfig` objects.

---
# 15. Method `load_config()` — The Main Method

```python
def load_config(self, path: str) -> GameConfig:
    """Load the config file and always return a valid GameConfig."""
```

Hadi hiya main method f `ConfigLoader`. Katجمع kolchi li chra7na. Responsibility dyalha hiya orchestrate the entire process.

## 15.1 Read the file

```python
text = self.read_text(path)
```

Kan3ayto l method li katقرا file. Result momkin ykoun `str` aw `None`.

## 15.2 Check reading result

```python
if text is None:
    return self.default_config()
```

Ila file ma t9rach, kanrj3o default configuration. Ma kanمشيوch l parsing. Game y9der ykمل b safe defaults.

3lach `is None` machi `if not text`? Hit `None` kat3ni read operation failed, walakin empty string `""` hiya string t9rat successfully, w khas-ha tmchi l JSON parser bach t3tina invalid JSON warning.

## 15.3 Remove comments and parse

```python
raw = self.parse(self.blank_comments(text))
```

Hadi nested method calls. Python kayنفذ dakchi mn dakhel l barra:

1. `self.blank_comments(text)`: kan7eydo comments.
2. `self.parse(cleaned_text)`: kanparsew JSON.

Result momkin ykoun dictionary aw `None`.

## 15.4 Check parsing result

```python
if raw is None:
    return self.default_config()
```

Ila JSON invalid aw root machi dictionary, kanrj3o defaults.

## 15.5 Check unknown keys

```python
for key in raw:
    if key not in KNOWN_KEYS:
        self.warn(f"Unknown key {key!r} ignored")
```

Kanمرّو 3la ga3 keys li user 3tana. Ila key ma kaynach f `KNOWN_KEYS`, kanطبعو warning. Value dyalo ma katدخلch l final configuration.

Example:

```json
{
    "lives": 3,
    "nickname": "Ayoub"
}
```

`nickname` unknown, donc kayظهر warning.

## 15.6 Validate numeric settings

```python
values: dict[str, int] = {}

for key in DEFAULT_INTS:
    low, high = LIMITS[key]
    values[key] = self.read_setting(
        raw, key, low, high, DEFAULT_INTS[key]
    )
```

Hna l-loop kayدور 3la numeric settings kamlin.

### Awalan

```python
values: dict[str, int] = {}
```

Kancrééw dictionary jdida li ghadi tجمع values validated.

### Taniyan

```python
for key in DEFAULT_INTS:
```

Kanمرّو 3la keys dyal `DEFAULT_INTS`: `lives`, `pacgum`, scoring values, `seed`, w `level_max_time`.

### Talitan

```python
low, high = LIMITS[key]
```

Kanجيبو minimum w maximum dyal had key. Example `key = "lives"` katعطina `low = 1`, `high = 9`.

### Rab3an

```python
values[key] = self.read_setting(
    raw, key, low, high, DEFAULT_INTS[key]
)
```

Kanvalidiw value, w kanخزنو result f `values`.

Example: ila `raw["lives"] = 100`, `read_setting()` ghadi ترجع 9, donc `values["lives"] = 9`.

3lach had loop useful? Hit ma محتاجينch nعاودو nafs validation code 7 mrat. Hadchi kayسمى **code reuse**.

## 15.7 Validate filename

```python
filename = self.read_filename(
    raw, "highscore_filename", DEFAULT_FILENAME
)
```

Kan3ayto l filename validator. Ila filename valid, katرجع value dyal user. Ila missing aw invalid, katرجع `highscores.txt`.

## 15.8 Validate levels

```python
levels = self.read_levels(raw.get("levels"))
```

Hna kanستعملو `.get()`.

`raw.get("levels")` katرجع:

- Value dyal levels ila key kayna.
- `None` ila key missing.

Ila `None`, `read_levels()` katrj3 defaults kamlin.

## 15.9 Create final GameConfig

```python
return GameConfig(
    lives=values["lives"],
    pacgum=values["pacgum"],
    points_per_pacgum=values["points_per_pacgum"],
    points_per_super_pacgum=values["points_per_super_pacgum"],
    points_per_ghost=values["points_per_ghost"],
    seed=values["seed"],
    level_max_time=values["level_max_time"],
    highscore_filename=filename,
    levels=levels,
)
```

Hadi hiya final step. Daba ga3 values deja validated. Kanجمعو:

- Numeric values mn `values`.
- Filename mn `filename`.
- Levels mn `levels`.

W kanمرروhom l `GameConfig` constructor. Result howa GameConfig object. Game ma kayakhodch raw JSON dictionary, kayakhod validated object.

**Hadchi howa l-main objective dyal OOP implementation.**

---

# 16. How all methods work together

Daba nربطو kolchi f wa7d scenario bach tfhem data flow mn lbedaya 7ta lnihaya.

Nfترضو 3andna `config.json`:

```json
{
    "lives": 100,
    "pacgum": -5,
    "points_per_pacgum": 20,
    "seed": 42,
    "levels": [
        {"width": 50, "height": 10},
        {"width": 17}
    ],
    "highscore_filename": "../scores.txt",
    "nickname": "Ayoub"
}
```

W f `pac-man.py`, bghina nloadiw configuration:

```python
from pacman.config.loader import ConfigLoader

loader = ConfigLoader()
config = loader.load_config("config.json")
```

Chno ghadi yوقع step by step?

### Step 1: Read file

`read_text()` kay9ra file successfully.

### Step 2: Remove comments

`blank_comments()` katحيد comments. Ma kaynach comments f example, donc text kayb9a kifma howa.

### Step 3: Parse JSON

JSON kayتحول l dictionary Python.

### Step 4: Check unknown keys

`nickname` ma kaynach f `KNOWN_KEYS`. Ghadi yظهر warning:

```text
[CONFIG] Warning: Unknown key 'nickname' ignored
```

### Step 5: Validate numeric settings

| Setting | Input | Result | Reason |
|---|---:|---:|---|
| lives | 100 | 9 | Above maximum |
| pacgum | -5 | 0 | Below minimum |
| points_per_pacgum | 20 | 20 | Valid |
| points_per_super_pacgum | Missing | 50 | Default |
| points_per_ghost | Missing | 200 | Default |
| seed | 42 | 42 | Valid |
| level_max_time | Missing | 90 | Default |

### Step 6: Validate filename

`"../scores.txt"` fih `/`, donc invalid. Result: `"highscores.txt"`.

### Step 7: Validate levels

First level has width 50 and height 10. Width maximum is 45, so result is `LevelConfig(width=45, height=10)`.

Second level has width 17 but height is missing. Default dimensions dyal level 2 are `(17, 13)`, so result is `LevelConfig(width=17, height=13)`.

Daba 3andna ghir two levels, walakin minimum howa 10. Donc `read_levels()` ghadi tzid 8 default levels.

### Step 8: Create GameConfig

F lakhir, `load_config()` katخلق `GameConfig` fih:

```text
lives = 9
pacgum = 0
points_per_pacgum = 20
points_per_super_pacgum = 50
points_per_ghost = 200
seed = 42
level_max_time = 90
highscore_filename = "highscores.txt"
levels = 10 LevelConfig objects
```

Game daba 3ando configuration safe.

---

# 17. How to use your OOP loader in the project

Hadi mohimma 7it nta P2, w 3andek responsibility dyal `pac-man.py` entry point / wiring.

F entry point momkin tdir:

```python
from pacman.config.loader import ConfigLoader


def main():
    loader = ConfigLoader()
    config = loader.load_config("config.json")

    print(config.lives)
    print(config.seed)
    print(config.levels[0].width)


if __name__ == "__main__":
    main()
```

Chno l-far9 bin hadchi w procedural version?

Old:

```python
config = load_config("config.json")
print(config["lives"])
```

Now:

```python
loader = ConfigLoader()
config = loader.load_config("config.json")
print(config.lives)
```

The game receives a structured object containing the validated settings.

Matalan:

```python
config.levels[0].width
config.levels[0].height
```

Katجيب width w height dyal first level.

Hadchi howa integration bin configuration module w ba9i components dyal game.

---

# 18. Important OOP concepts you need for the defense

## A. Class vs Object

Class hiya blueprint. Object howa instance créée mn class.

```python
class LevelConfig:
    pass

level = LevelConfig()
```

`LevelConfig` hiya class, `level` howa object.

## B. Constructor `__init__`

Special method katتنفذ automatically fach katخلق object.

```python
level = LevelConfig(15, 11)
```

Python kay3ayet l `__init__()` bach yinitialize attributes.

## C. `self`

`self` kayشير l current object.

```python
self.width = width
```

Katخزن parameter `width` dakhel current object. `self.warn()` katعيط l method `warn()` belonging to current object.

## D. Encapsulation

Katجمع related data w behavior dakhel class.

- `LevelConfig` katجمع width w height.
- `GameConfig` katجمع configuration.
- `ConfigLoader` kayجمع operations dyal loading w validation.

## E. Abstraction

Lgame ma khasouch يعرف details dyal parsing. Y9der ghir ydir:

```python
loader = ConfigLoader()
config = loader.load_config("config.json")
```

Ma kayhmouch kifach JSON t9ra, kifach comments t7eydo, aw kifach values tvalidaw. `load_config()` katخبي had complexity.

## F. Composition

`GameConfig` 3ando list dyal `LevelConfig` objects:

```python
self.levels: list[LevelConfig] = levels
```

Hadchi example dyal composition: object wa7ed kayحتوي 3la objects okhrin.

**One detail:** Had design OOP, walakin maشي inheritance. Ma 3andek 7ta class katورث mn class okhra. W hadchi normal; project ma kayحتاجch inheritance ghir bach yban OOP.

---

# 19. Questions the evaluator may ask you

Hadi questions mرتبين 7سب l'importance dyalhom.

## General architecture

**Q1. What is the responsibility of your loader?**

"Kanقرا JSON configuration file, kanحيد supported comments, kanparse JSON, kanvalidate all required settings, w kanرجع GameConfig object fih safe values."

**Q2. Why did you convert the code to OOP?**

"Bach norganizi responsibilities inside classes, nجمعو related data w behavior, w nرجعو configuration object structured li easy l game bach yستهلك."

**Q3. Why do you have three classes?**

"`LevelConfig` katrepresenti one level, `GameConfig` katجمع all gameplay settings, w `ConfigLoader` mas2oula 3la reading, parsing and validation."

**Q4. Why didn't you use a dictionary for GameConfig?**

"Using a class gives named attributes, better organization, and clearer access. For example, `config.lives` is more explicit than `config['lives']`."

**Q5. What is `self`?**

"`self` refers to the current instance of the class. Kanستعملوه bach nweslo l attributes w methods dyal dak object."

## Parsing and comments

**Q6. Why do you use `json.loads()` instead of `json.load()`?**

"`json.loads()` katparse a string, while `json.load()` katقرأ directly from a file object. F code dyali, kanقرا file first using `read_text()`, donc kanستعمل `loads()`."

**Q7. Why do you remove comments before parsing?**

"Hit standard JSON doesn't support comments. Kanحيد comments before passing text to the JSON parser."

**Q8. Why replace comments with spaces?**

"Bach n7afdo 3la line and column positions, w JSON parsing errors تبقى قريبة l positions dyal original file."

**Q9. Does your code support inline comments?**

"La, currently supports only full-line comments starting with `#` or `//`, after optional leading whitespace."

**Q10. What happens if the JSON root is a list?**

"`json.loads()` y9der yparse list, walakin kanchecki `isinstance(result, dict)`. Ila machi dict, kanرجعو None w default configuration."

## Validation

**Q11. What is clamping?**

"Clamping howa ila value khrejat 3la allowed range, kanرجعوha l nearest boundary. Matalan lives = 100, maximum = 9, donc result = 9."

**Q12. Why do you explicitly reject booleans?**

"Hit f Python, bool is a subclass of int. `isinstance(True, int)` katرجع True. Donc khasni nرفض bool explicitly bach true ma يتقبلش ka numeric setting."

**Q13. Why are type validation and range validation separate?**

"Type validation katأكد belli value mn type correct. Range validation katأكد belli numerical value f allowed boundaries. Value khas-ha tdوز mn jouj checks."

**Q14. What happens if a numeric key is missing?**

"`read_setting()` katطبع warning w katرجع default value."

**Q15. What happens if width is invalid?**

"Kanستعمل `read_setting()` m3a width limits. Ila value wrong type, kanستعمل default width. Ila out of range, kanclamp l minimum aw maximum."

## Levels and OOP

**Q16. Why did you create `LevelConfig` instead of keeping tuples?**

"Bach nrepresentiw dimensions b named attributes. `level.width` w `level.height` more readable mn `level[0]` w `level[1]`."

**Q17. What is `enumerate()` used for?**

"Kat3tini index w element f nafs lwa9t. Kanحتاج index bach nحدد default dimensions corresponding l kol level."

**Q18. What is the purpose of `continue`?**

"Katskip remaining code dyal current iteration w katmchi l next iteration. Kanستعملha ila entry dyal level machi dictionary."

**Q19. Why use `while` to fill missing levels?**

"Hit momkin nkoun 3andna several missing levels. `while` katكرر adding defaults 7ta nweslo minimum number."

**Q20. Why does `GameConfig` contain `LevelConfig` objects?**

"Hit configuration kamla katجمع several levels. Kol level 3ando dimensions dyalo, donc kanستخدمو composition."

---

# 20. Important things you must know about your current implementation

Bach twjed l-defense mzyan, khassek تعرف حتى limitations dyal code. Ma tقولch belli chi requirement guaranteed ila l-code ma kayنفذهاش.

## 1. Unknown keys are warned about, not silently ignored

```python
if key not in KNOWN_KEYS:
    self.warn(f"Unknown key {key!r} ignored")
```

Code kayignore value, walakin kayprinti warning. Ila team contract kayفرض silent ignore, khas t7yed `self.warn()`.

## 2. No global exception handler

Your code kayhandle:

- `FileNotFoundError`
- `OSError`
- `UnicodeDecodeError`
- `json.JSONDecodeError`

Walakin `load_config()` ma fihach final `try/except Exception`.

Donc ma tقولch belli literally any possible exception cannot escape. L-code kayhandle expected configuration and file errors, walakin unexpected runtime exceptions mazal momkin yظهرو.

## 3. Config objects don't validate themselves

Matalan:

```python
LevelConfig(-100, 999)
```

Had constructor ghadi yقبل had values, 7it `LevelConfig.__init__()` ghir kayخزن values. Validation katوقع f `ConfigLoader.read_levels()` 9bel ma nخلقو object.

Nafs l7aja m3a `GameConfig`.

## 4. The maximum number of levels is 50

```python
"levels": (10, 50)
```

Ila user 3tana 51 levels, extra levels kayt7eydo. Ila 3tana 5, defaults kaytzado 7ta nweslo 10. Ila 3tana 20 valid levels, kayb9aw 20.

## 5. Filename validation has specific boundaries

Your validator kayرفض paths, control characters, empty filenames, `.` / `..`, and names longer than 100 characters. Walakin ma kayفرضch extension specific, b7al `.txt`. Donc `"my_scores.json"` valid according to current rules.

## 6. `ConfigLoader` has no constructor

Hadchi machi error. Class ma katحتاجch store state. Path kayدوز l method:

```python
loader.load_config("config.json")
```

W `self` kayسمح liha t3ayet l methods dyal nafs object.

## 7. Warning output uses `print()`

```python
print(f"[CONFIG] Warning: {message}")
```

Hadchi kayعرض warning f terminal. Ma katستعملch standard `logging` module.

---

# 21. A practical defense speech

Hadi version t9der tتمرن 3liha bach tشرح architecture dyalk f 1–2 minutes b English technical vocabulary, w Darija Latin explanations f rassk:

> My responsibility as P2 is configuration file parsing and validation.
>
> I implemented three classes: `LevelConfig`, `GameConfig`, and `ConfigLoader`.
>
> `LevelConfig` represents the dimensions of one level, using width and height attributes.
>
> `GameConfig` represents the complete validated game configuration. It contains the numeric settings, highscore filename, and a list of LevelConfig objects.
>
> `ConfigLoader` handles the loading process. First, it reads the configuration file using a context manager and UTF-8 encoding.
>
> Then, it removes supported full-line comments because standard JSON doesn't support comments.
>
> After that, it parses the JSON text using `json.loads()` and checks that the root is a dictionary.
>
> Once the JSON is parsed, it validates every numeric setting. It checks the type, rejects booleans, verifies minimum and maximum values, and uses defaults or clamping when necessary.
>
> It also validates the highscore filename and each level's dimensions.
>
> Finally, it creates and returns a `GameConfig` object containing the validated values.
>
> The main objective is to prevent invalid configuration data from breaking the game.

### Chno khassek tfhem bach t9der tشرح had speech?

- `LevelConfig` = representation dyal one level.
- `GameConfig` = complete settings dyal game.
- `ConfigLoader` = orchestrator.
- `json.loads()` = JSON string to Python object.
- `read_setting()` = type and range validation.
- `read_levels()` = validation dyal dimensions w levels.
- `default_config()` = fallback ila file aw JSON fih mochkil.

---

# 22. Test your understanding — Defense simulation

Jawb 3la questions bla ma ترجع l explanation. Hada test bach tchouf wach fhemt concepts w implementation.

## Q1. Chno howa role dyal GameConfig?

A. Read JSON files  
B. Store all validated game settings  
C. Remove JSON comments  
D. Validate filename

## Q2. Chno kaydir `__init__()` f LevelConfig?

A. Parses JSON  
B. Automatically initializes width and height attributes when creating an object  
C. Removes comments  
D. Checks file existence

## Q3. 3lach kanst3mlo `isinstance(value, bool)` f `read_setting()`?

A. Hit bool is a subclass of int  
B. Hit bool is always invalid JSON  
C. Hit bool is a string  
D. Hit it checks the range

## Q4. Chno ghadi yrj3 `read_setting()` ila lives = 100?

A. 100  
B. 3  
C. 9  
D. None

## Q5. Chno kaydir `splitlines(keepends=True)`?

A. Removes all comments  
B. Splits text into lines while retaining line endings  
C. Converts text to JSON  
D. Removes spaces

## Q6. 3lach `blank_comments()` katبدل comments b spaces?

A. To make JSON shorter  
B. To preserve line and column positions  
C. To create Python dictionaries  
D. To validate types

## Q7. Chno kayrj3 `read_levels()` f had implementation?

A. List of integer tuples  
B. List of dictionaries  
C. List of LevelConfig objects  
D. One GameConfig object

## Q8. Ila user 3tana 4 levels, chno kayوقع?

A. Returns only 4  
B. Raises an exception  
C. Adds default levels until there are 10  
D. Deletes all levels

## Q9. Ila JSON root howa list `[1, 2, 3]`, chno kayوقع?

A. Accepts it  
B. Rejects it because root must be a dict  
C. Converts it to a tuple  
D. Returns empty levels

## Q10. Wach `LevelConfig` katvalidate dimensions inside `__init__()`?

A. Yes, it checks all limits  
B. No, it only stores the dimensions  
C. It reads the configuration file  
D. It checks JSON syntax

## Answer key with explanations

| Question | Correct answer | Explanation |
|---|---|---|
| Q1 | B | `GameConfig` katجمع gameplay settings f wa7d structured object. |
| Q2 | B | `__init__` is the constructor; kayinitialize attributes dyal object. |
| Q3 | A | Python kayعتبر `bool` subtype mn `int`, donc explicit rejection is necessary. |
| Q4 | C | Maximum dyal lives howa 9, donc value katclampa l 9. |
| Q5 | B | Katقسم text l lines w katخلي newline characters m3a lines. |
| Q6 | B | Position preservation helps JSON error locations remain aligned with original text. |
| Q7 | C | Return type is `list[LevelConfig]`. |
| Q8 | C | Minimum is 10, so the `while` loop adds defaults until 10. |
| Q9 | B | Valid JSON syntax is not sufficient; root must be a dictionary. |
| Q10 | B | `LevelConfig` only stores dimensions; validation takes place in `read_levels()`. |

---

# Final thing to remember for the defense

Ma tحاولch tشرح loader b7al chi wa7d kayقرا functions wa7da b wa7da.

شرح l-evaluator **architecture first, then data flow, then validation decisions**.

Ila swlek 3la chi method, رجع l purpose dyalha. Ila swlek 3lach st3melti chi Python concept, ربطو b problem li katحل.

| Python concept | Why it's used |
|---|---|
| `with open()` | Resource management |
| `isinstance()` | Type validation |
| `min()` | Safe indexing |
| `enumerate()` | Access index and element together |
| `continue` | Skip invalid level entry |
| `while` | Fill missing levels |
| `LevelConfig` | Structured representation of one level |
| `GameConfig` | Encapsulated game settings |

**L'objectif f correction machi tثبت belli katعرف syntax dyal Python. L'objectif howa tثبت belli katfhem decisions li khditi, data flow, w kifach implementation katحقق requirements dyal P2.**
