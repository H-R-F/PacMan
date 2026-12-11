# P2 — `HighscoreManager`: Full Explanation in Darija Latin

Had document kayشرح code dyal `pacman/highscore/manager.py` mn zero 7ta l details, b Darija Latin w technical terms b English. L'objectif howa tfhem code, data flow, decisions dyalk, w tkoun wajed l correction/defense f 42.

> **Scope:** Had explanation katشرح implementation li 3titi: `HighScoreEntry` w `HighscoreManager`, b format dyal file `name:score`.

---

# 1. Chno howa role dyal `manager.py`?

F Pac-Man, l-player kayجمع points. Mlli game katsali, khasna n9dro n7afdo score dyalo bach yb9a kayban f leaderboard 7ta ila tsed game w t7ell mn jdid.

Hadchi howa responsibility dyal highscore manager:

- Yqra scores mn file f disk mlli kaybda game.
- Yvalidi player names w scores li qrahom.
- Yskipi records li corrupted aw invalid.
- Yrteb scores mn l-kbir l-sghir.
- Y7afed ghir Top 10.
- Yzid score jdida ila katستاهل تدخل Top 10.
- Ysave leaderboard f file.
- Yhandle file errors bla ma yban traceback l-player f normal error cases.

B jomla wa7da:

**`HighscoreManager` howa l-component li kaymassek leaderboard mn file 7ta l-memory w mn memory 7ta l-file.**

## 1.1 Chno howa persistence?

Persistence kat3ni data katb9a محفوظة f disk, machi ghir f RAM.

Matalan, ila player jma3 5000 points w tsed game, bghina score dyalo tb9a f `highscores.txt`. Mlli game ybda marra khra, `HighscoreManager` yqra dak file w yrj3 scores.

```text
highscores.txt (disk)
        |
        | load()
        v
self.entries (RAM)
        |
        | add_score() + sort_entries()
        v
Updated Top 10 (RAM)
        |
        | save()
        v
highscores.txt (disk)
```

---

# 2. Format dyal highscore file

Implementation dyalk katستعمل simple text format: kol record f line bo7dha, w smiya w score mfro9in b colon `:`.

Example `highscores.txt`:

```text
Ayoub:2500
Yassine:1800
Sara:1500
Adam:900
```

Kol line katmattel record wa7ed:

```text
player_name:score
```

Matalan:

```text
Ayoub:2500
```

Kat3ni:

- Name = `Ayoub`
- Score = `2500`

3lach format simple?

- Sahla f l9raya w l-debugging.
- Ma kat7tajch JSON parser.
- Kol record بوحدو, donc ila chi line khsrat, n9dro nskipiwha w nحتافظو b records l-okhrin.
- Sahla f writing w reading b Python.

Walakin had format kayفرض wa7d rule: player name ma khasouch ykoun fih `:` 7it colon howa separator. Validation dyal name dyalk katرفض colon naturellement 7it machi f allowed characters.

---

# 3. Imports

```python
from typing import Any
```

`Any` howa type hint kay3ni belli value momkin tkoun mn ay Python type.

Matalan, `validate_name()` katakhod `Any` 7it data momkin tji mn sources mokhtalfin:

- Game code y3ti string.
- File parsing y3ti string.
- Bug f caller y3ti integer, list, aw `None`.

B `Any`, kanوضحّو belli method khasha tchecki type dyal input f runtime.

`Any` ma katdirch validation بوحدها. Ghir type annotation katعاون f readability w static type checking.

---

# 4. Class `HighScoreEntry`

```python
class HighScoreEntry:
    """Store one validated record(player name and score)"""

    def __init__(self, name: str, score: int) -> None:
        """Initialize a score entry"""
        self.name: str = name
        self.score: int = score
```

Hadi class katmattel **record wa7ed** f leaderboard.

## 4.1 Chno hiya class w object?

Class hiya blueprint/design. Object howa instance katخلق mn had class.

```python
entry = HighScoreEntry("Ayoub", 2500)
```

Hna created object fih:

```python
entry.name   # "Ayoub"
entry.score  # 2500
```

Bla had class, momkin nrepresentiw record b tuple:

```python
("Ayoub", 2500)
```

Walakin class katخلينا نستعملو named attributes `name` w `score`, w hadchi kayخلي code awda7 mn `entry[0]` w `entry[1]`.

## 4.2 Chno kaydir `__init__()`?

`__init__` howa special method kayتنفذ automatically fach kanخلقو object jdida.

```python
entry = HighScoreEntry("Ayoub", 2500)
```

Python kaycreate object, w kaynادي `__init__()` bach yinitialize attributes dyalo.

## 4.3 Chno howa `self`?

`self` kayشير l object li khدامين 3lih daba.

```python
self.name = name
self.score = score
```

Katخزن parameters f attributes dyal had object.

Matalan, ila créينا jouj entries:

```python
first = HighScoreEntry("Ayoub", 2500)
second = HighScoreEntry("Sara", 1800)
```

Kol object 3ando data dyalo:

```text
first  -> name="Ayoub", score=2500
second -> name="Sara", score=1800
```

## 4.4 Wach `HighScoreEntry` katvalidate?

La. F implementation dyalk, constructor ghir kayخزن values. Validation katوقع 9bel ma nخلقو `HighScoreEntry`, f `validate_name()`, `validate_score()` w `parse_line()`.

Hadi نقطة mohimma f defense: **`HighScoreEntry` data container, machi validator.**

---

# 5. Class `HighscoreManager`

```python
class HighscoreManager:
    """Load, validate, sort, and persist Top 10 highscores"""
```

Hadi hiya class l-asasiya li katmassek leaderboard kamla.

Katجمع state w behavior:

- State: `filename` w `entries`.
- Behavior: loading, validating, parsing, sorting, saving, checking qualification, adding scores.

Hadchi kayدخل f concept dyal **encapsulation**: related data w methods kayكونو mجموعين f class wa7da.

---

# 6. Constructor `__init__()`

```python
def __init__(self, filename: str) -> None:
    """Initialize the manager and load existing scores from disk"""
    self.filename: str = filename
    self.entries: list[HighScoreEntry] = []
    self.load()
```

Mlli kanخلقو manager:

```python
manager = HighscoreManager("highscores.txt")
```

Python kayنفذ `__init__()` automatically.

## 6.1 `self.filename`

```python
self.filename: str = filename
```

Kanخزنو smit file li manager ghadi yqra meno w ykteb fih.

Matalan:

```python
self.filename == "highscores.txt"
```

B had tariqa, methods b7al `load()` w `save()` ma محتاجينch n3tiwhom filename kul marra. Object deja 3aref file dyalo.

## 6.2 `self.entries`

```python
self.entries: list[HighScoreEntry] = []
```

Had list hiya leaderboard li kayna f memory (RAM).

F lbdya kanbdaوha khawya. Mn ba3d `load()` kat3merha b records li qrinahom mn file.

Type annotation:

```python
list[HighScoreEntry]
```

Kat3ni list li elements dyalha khas-hom ykono `HighScoreEntry` objects.

## 6.3 `self.load()`

```python
self.load()
```

Manager kayloadi existing scores automatically f creation.

Donc caller ma محتاجch ydir:

```python
manager = HighscoreManager("highscores.txt")
manager.load()
```

Hit `load()` deja t3aytat f constructor.

**Defense point:** This is a design choice: constructing `HighscoreManager` also initializes its leaderboard from disk.

---

# 7. Method `warn()`

```python
def warn(self, message: str) -> None:
    """Print a non-fatal highscore warning to the user"""
    print(f"[HIGHSCORE] Warning: {message}")
```

Had method katعرض warning message b format موحد.

Example:

```python
self.warn("Highscore file is not valid UTF-8.")
```

Output:

```text
[HIGHSCORE] Warning: Highscore file is not valid UTF-8.
```

## 7.1 3lach method بوحدها?

Bla `warn()`, ghadi nحتاجو nكتبو `print()` b nafs format f بزاف dyal blays.

Daba ay method f nafs object t9der t3ayet:

```python
self.warn("message")
```

Ila bghiti tbdel warning format, katبدلو f blassa wa7da.

## 7.2 Wach warning kayوقف program?

La. `warn()` katprinti message w katسالي. Ma katthrowich exception w ma katوقفch execution بوحدها.

Mola7ada: implementation katستعمل `print()`, machi Python `logging` module.

---

# 8. Method `validate_name()`

```python
def validate_name(self, value: Any) -> str | None:
    """Return a valid name or None"""
    if not isinstance(value, str):
        return None
    cleaned = value.strip()
    if not cleaned or len(cleaned) > 10:
        return None
    for char in cleaned:
        if not (char.isascii() and (char.isalnum() or char == " ")):
            return None
    return cleaned
```

Had method katchecki wach player name kayحترم policy:

- String.
- Length mn 1 7ta 10 characters, ba3d trimming.
- ASCII characters.
- Alphanumeric characters w spaces only.

Katرجع string valid, aw `None` ila invalid.

## 8.1 Type check

```python
if not isinstance(value, str):
    return None
```

Kanرفضو ay input li machi string.

Examples:

```python
validate_name(123)       # None
validate_name(None)      # None
validate_name(["Ali"])  # None
validate_name("Ayoub")  # katكمل validation
```

`isinstance(value, str)` katchecki runtime type.

3lach ma kanستعملوش `.strip()` 9bel had check?

Hit ila `value` integer, `value.strip()` ghadi tرفع `AttributeError`. Donc awalan kanأكدّو type, mn ba3d kanستعملو string methods.

## 8.2 `strip()`

```python
cleaned = value.strip()
```

`strip()` katحيد whitespace mn beginning w end.

Example:

```python
value = "  Ayoub  "
cleaned = value.strip()
```

Result:

```text
Ayoub
```

Hadchi kayمنع leading/trailing spaces yحتاسبو f player name. Spaces li f middle kayبقاو.

## 8.3 Length validation

```python
if not cleaned or len(cleaned) > 10:
    return None
```

Hna jouj checks:

- `not cleaned`: string khawya.
- `len(cleaned) > 10`: smiya twila kter mn 10.

F Python, empty string `""` falsy, donc `not cleaned` katكون `True`.

Examples:

| Input | After `strip()` | Result |
|---|---|---|
| `"Ayoub"` | `"Ayoub"` | Valid |
| `"  Ali  "` | `"Ali"` | Valid |
| `""` | `""` | Invalid |
| `"     "` | `""` | Invalid |
| `"ABCDEFGHIJK"` | 11 chars | Invalid |
| `"A"` | 1 char | Valid |

## 8.4 Check every character

```python
for char in cleaned:
    if not (char.isascii() and (char.isalnum() or char == " ")):
        return None
```

`for char in cleaned` katدور 3la kol character f smiya.

Condition fiha 3 parts:

### `char.isascii()`

Katأكد belli character ASCII.

Hadchi kayرفض characters li kharjin 3la ASCII, b7al بزاف dyal accented letters aw Arabic characters.

### `char.isalnum()`

Katرجع True ila character letter aw number.

Example:

```python
"A".isalnum()  # True
"7".isalnum()  # True
"_".isalnum()  # False
"!".isalnum()  # False
```

### `char == " "`

Katسمح b normal space f smiya.

Donc l-policy hiya: ASCII letters, ASCII digits, w spaces only.

Examples:

| Name | Result | Reason |
|---|---|---|
| `Ayoub` | Valid | ASCII letters |
| `Ayoub 7` | Valid | Letters, digit and space |
| `Ali Ben` | Valid | Space allowed |
| `Ali_7` | Invalid | Underscore not allowed |
| `Ali!` | Invalid | Exclamation mark not allowed |
| `محمد` | Invalid | Not ASCII |
| `A-B` | Invalid | Hyphen not allowed |

## 8.5 Return cleaned name

```python
return cleaned
```

Ila kol checks daزو, katرجع smiya clean.

**Mouhim:** method ma katطبعch warning. Katقول ghir valid name aw `None`. `add_score()` howa li kayعرض warning ila name invalid.

---

# 9. Method `validate_score()`

```python
def validate_score(self, value: Any) -> int | None:
    """Return a non-negative int score or None"""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    if value < 0:
        return None
    return value
```

Role dyalha hiya tأكد belli score integer w non-negative.

## 9.1 Type validation

```python
if isinstance(value, bool) or not isinstance(value, int):
    return None
```

3lach kanرفضو bool explicitement?

Hit f Python:

```python
isinstance(True, int)   # True
isinstance(False, int)  # True
```

Bool subtype mn int. Walakin `True` maشي score li bghina. Donc kanرفضوه 9bel ma nقبلو integers.

Examples:

| Value | Result |
|---|---|
| `250` | Valid type |
| `0` | Valid type |
| `-5` | Valid type, but negative |
| `250.5` | Invalid |
| `"250"` | Invalid |
| `True` | Invalid |
| `None` | Invalid |

## 9.2 Reject negative scores

```python
if value < 0:
    return None
```

Requirement katقول score non-negative, ya3ni zero aw positive.

- `0` accepted.
- `1` accepted.
- `2500` accepted.
- `-1` rejected.

## 9.3 Return score

```python
return value
```

Ila type s7i7 w value maشي negative, katرجع score.

**Difference bin `validate_name()` w `validate_score()`:** name validator katرجع cleaned string aw `None`; score validator katرجع integer aw `None`.

---

# 10. Method `parse_line()`

```python
def parse_line(self, line: str, line_num: int) -> HighScoreEntry | None:
    """Parse one 'name:score' line into a HighScoreEntry, or None"""
    if line.count(":") != 1:
        self.warn(f"Line {line_num} has invalid format; expected 'name:score'.")
        return None

    raw_name, raw_score = line.split(":")
    name = self.validate_name(raw_name)
    score_text = raw_score.strip()

    if name is None or not score_text:
        self.warn(f"Line {line_num} has invalid name or score; skipped.")
        return None

    if not (score_text.isascii() and score_text.isdigit()):
        self.warn(f"Line {line_num} has invalid score; skipped.")
        return None

    return HighScoreEntry(name, int(score_text))
```

Had method katاخد line wa7da mn file, katفهم format dyalha, katvalidi name w score, w katخلق `HighScoreEntry` ila kolchi valid.

## 10.1 Chno kay3ni `line: str, line_num: int`?

- `line`: text dyal record, b7al `Ayoub:2500`.
- `line_num`: number dyal line f file, bach warning yحدد fin kayn l-mochkil.

## 10.2 Check number of colons

```python
if line.count(":") != 1:
```

`count(":")` kat7seb ch7al mn colon kayn f string.

Format li bghina howa exactly wa7d colon:

```text
Ayoub:2500
```

Examples:

```text
Ayoub:2500       -> one colon, expected format
Ayoub2500        -> zero colons, invalid
Ayoub:2500:extra -> two colons, invalid
```

Ila number dyal colons maشي 1, katطبع warning w katرجع `None`.

## 10.3 Split name and score

```python
raw_name, raw_score = line.split(":")
```

`split(":")` katقسم string 3la colon.

Example:

```python
"Ayoub:2500".split(":")
```

Result:

```python
["Ayoub", "2500"]
```

Python kayوزع jouj elements 3la jouj variables:

```python
raw_name = "Ayoub"
raw_score = "2500"
```

Hit 9bel checkينا belli kayn exactly colon wa7ed, split ghadi يعطي jouj parts.

## 10.4 Validate the name

```python
name = self.validate_name(raw_name)
```

Kanستعملو name validator li شرحنا. Ila invalid, `name` ghadi tkoun `None`.

## 10.5 Clean score text

```python
score_text = raw_score.strip()
```

Kanحيدو whitespace mn jnab dyal score.

Example:

```text
Ayoub: 2500   
```

Score text katwli:

```text
2500
```

## 10.6 Check invalid name or empty score

```python
if name is None or not score_text:
```

- `name is None`: name validation failed.
- `not score_text`: score text khawi.

Ila chi wa7da True, kanطبعو warning w kanskipiw line.

## 10.7 Check score contains ASCII digits only

```python
if not (score_text.isascii() and score_text.isdigit()):
```

`isdigit()` katchecki wach characters digits. `isascii()` katضمن belli digits ASCII.

Examples:

| Text | Accepted? |
|---|---|
| `2500` | Yes |
| `0` | Yes |
| `-10` | No |
| `25.5` | No |
| `abc` | No |
| empty string | Already rejected |
| non-ASCII digits | No |

3lach ma kanستعملوش `validate_score()` hna مباشرة?

Hit score mn file kayji initially ka string. `validate_score()` katستنى Python integer. Donc `parse_line()` awalan kaychecki string format, mn ba3d kay7awlo integer.

## 10.8 Convert score to integer and create record

```python
return HighScoreEntry(name, int(score_text))
```

`int(score_text)` kat7awel score mn string l integer.

Example:

```python
int("2500")  # 2500
```

Mn ba3d kanخلقو record:

```python
HighScoreEntry("Ayoub", 2500)
```

**Important limitation f current implementation:** `int(score_text)` momkin tرفع `ValueError` ila string fih thousands dyal digits 7it Python 3 kayفرض limit 3la number of digits li momkin يتحولو l integer. Had conversion ma محميّاش b `try/except` hna. Ila bghiti tضمن no unhandled exceptions, catch `ValueError` w skip line b warning.

---

# 11. Method `sort_entries()`

```python
def sort_entries(self) -> None:
    """Sort entries from highest to lowest and keep the Top 10"""
    self.entries.sort(key=lambda entry: entry.score, reverse=True)
    self.entries = self.entries[:10]
```

Had method katرتب leaderboard w katخلي ghir Top 10.

## 11.1 `list.sort()`

```python
self.entries.sort(...)
```

`sort()` katرتب list **in place**, ya3ni katبدل nafs list li 3andna. Ma katخلقch list sorted jdida.

## 11.2 `key=lambda entry: entry.score`

Bghina sorting ykoun based 3la score, maشي 3la name aw object itself.

`lambda` hiya small anonymous function. Had expression:

```python
lambda entry: entry.score
```

Kat3ni: "For each entry, khod `entry.score` bach nرتب 3lih."

Equivalent conceptually l:

```python
def get_score(entry):
    return entry.score
```

## 11.3 `reverse=True`

By default sorting is ascending (small to large). `reverse=True` katقلب order bach ywli descending (large to small).

Example before:

```text
Ayoub:500
Sara:2000
Ali:1000
```

After sorting:

```text
Sara:2000
Ali:1000
Ayoub:500
```

## 11.4 Keep Top 10

```python
self.entries = self.entries[:10]
```

Slicing `[:10]` katرجع first 10 entries. Hit list already sorted descending, first ten homa highest scores.

Ila 15 entries kaynin, 5 l-akhrin kayتحيدو.

**Result:** `self.entries` katb9a sorted descending w fiha maximum 10 records.

---

# 12. Method `load()`

```python
def load(self) -> list[HighScoreEntry]:
    """Read and validate highscores line by line without crashing"""
    self.entries = []
    try:
        with open(self.filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return []
    except UnicodeDecodeError:
        self.warn("Highscore file is not valid UTF-8.")
        return []
    except (OSError, ValueError) as error:
        self.warn(f"Could not read highscore file: {error}")
        return []

    for i in range(len(lines)):
        stripped = lines[i].strip()
        if stripped:
            entry = self.parse_line(stripped, i + 1)
            if entry is not None:
                self.entries.append(entry)

    self.sort_entries()
    return self.get_top_scores()
```

Hadi method katقرا highscore file, katparse kol line, katvalidate records, w katرتب results.

## 12.1 Reset entries

```python
self.entries = []
```

Kanبدأو load process b empty list. Hadi katمنع records qdam yb9aw m3a records li ghadi nloadiw daba.

## 12.2 Open the file

```python
with open(self.filename, "r", encoding="utf-8") as file:
```

- `self.filename`: file path li tخزن f constructor.
- `"r"`: read mode.
- `encoding="utf-8"`: decode file as UTF-8.
- `with`: closes file automatically mlli nkhrjo mn block.

## 12.3 Read all lines

```python
lines = file.readlines()
```

`readlines()` katرجع list dyal lines.

Example file:

```text
Ayoub:2500
Sara:1800
Ali:900
```

Result conceptually:

```python
[
    "Ayoub:2500\n",
    "Sara:1800\n",
    "Ali:900\n"
]
```

## 12.4 Handle file errors

### Missing file

```python
except FileNotFoundError:
    return []
```

Ila highscore file mazal ma tخلقch (first game run, for example), manager kayرجع empty result. Hadi momkin tkoun normal situation, donc code ma kayطبعch warning.

Mola7ada: `self.entries` deja khawya, donc object state stays empty.

### Invalid UTF-8

```python
except UnicodeDecodeError:
    self.warn("Highscore file is not valid UTF-8.")
    return []
```

Ila bytes dyal file ma kayتحولوش l UTF-8 text, kanعرضو warning w kanبداو b empty leaderboard.

### Other read errors

```python
except (OSError, ValueError) as error:
    self.warn(f"Could not read highscore file: {error}")
    return []
```

`OSError` katغطي filesystem issues b7al permission problems. `ValueError` momkin tوقع f invalid file operation arguments/state.

## 12.5 Loop through file lines

```python
for i in range(len(lines)):
```

Katدوز 3la indexes dyal list mn 0 7ta `len(lines) - 1`.

Mola7ada: `enumerate(lines, start=1)` t9der tkoun simpler, walakin current code khدام.

## 12.6 Strip line whitespace

```python
stripped = lines[i].strip()
```

Katحيد whitespace mn beginning w end, b7al newline `\n`.

Example:

```python
"Ayoub:2500\n".strip()
```

Result:

```text
Ayoub:2500
```

## 12.7 Ignore empty lines

```python
if stripped:
```

Empty string falsy, donc blank lines katskipiw.

Example:

```text
Ayoub:2500

Sara:1800
```

The empty line ma katsaybch record w ma katdirch warning.

## 12.8 Parse each line

```python
entry = self.parse_line(stripped, i + 1)
```

Kan3ayto l `parse_line()` w kan3tiwha line number.

3lach `i + 1`?

Python list index kaybda mn 0, walakin file line numbers kaybdaw mn 1. Donc index 0 howa line 1.

## 12.9 Add only valid entries

```python
if entry is not None:
    self.entries.append(entry)
```

`parse_line()` katرجع:

- `HighScoreEntry` ila line valid.
- `None` ila line invalid.

Kanضيفو ghir valid objects l `self.entries`.

## 12.10 Sort and return

```python
self.sort_entries()
return self.get_top_scores()
```

Mlli salina reading:

1. Sort scores from highest to lowest.
2. Keep Top 10.
3. Return a copy of the list using `get_top_scores()`.

**Important:** `load()` katرجع list, walakin katخزن nafs valid results f `self.entries` too.

---

# 13. Method `save()`

```python
def save(self) -> bool:
    """Write the current Top 10 entries to disk as 'name:score'"""
    try:
        with open(self.filename, "w", encoding="utf-8") as file:
            for entry in self.entries:
                file.write(f"{entry.name}:{entry.score}\n")
    except (OSError, ValueError) as error:
        self.warn(f"Could not save highscore file: {error}")
        return False
    return True
```

Had method katكتب current leaderboard f disk.

## 13.1 Return type `bool`

```python
-> bool
```

Kat3ni method katرجع wa7d mn jouj:

- `True`: save succeeded.
- `False`: save failed.

## 13.2 Open in write mode

```python
with open(self.filename, "w", encoding="utf-8") as file:
```

`"w"` hiya write mode. Ila file deja kayna, Python katفرغ content l9dim w katbda tكتب content jdid mn lbdya. Ila file ma kaynach, `open()` katخلقha ila directory parent kayna w permissions kayسمحو.


Hada sabab 3lach `save()` khaso yكون حذر: ila write failed after opening, old content momkin ykoun deja tفرغ. Had implementation ma katستعملch temporary file / atomic replace.

## 13.3 Write every entry

```python
for entry in self.entries:
    file.write(f"{entry.name}:{entry.score}\n")
```

Kanمرّو 3la records li f leaderboard, w kanكتبو kol wa7ed f line b format `name:score`.

Example:

```text
Ayoub:2500
Sara:1800
Ali:900
```

`\n` katضيف newline bach record jdid ybda f line jdida.

## 13.4 Handle save errors

```python
except (OSError, ValueError) as error:
    self.warn(f"Could not save highscore file: {error}")
    return False
```

Ila filesystem operation failed, katطبع warning w katرجع `False`.

Ila write kamel b success:

```python
return True
```

**Important integration point:** `add_score()` f current code kay3ayet l `self.save()` walakin ma kaycheckich return value. Donc `add_score()` momkin yrجع `True` 7ta ila save failed. Hadi نقطة khas-ha تتصلح bach caller ma يتفهمch belli persistence نجحات ila ma نجحاتش.

---

# 14. Method `get_top_scores()`

```python
def get_top_scores(self) -> list[HighScoreEntry]:
    """Return a copy of the Top 10 scores."""
    return list(self.entries)
```

Had method katرجع list jdida fiha entries li f leaderboard.

3lach `list(self.entries)` machi `return self.entries`?

Hit ila رجعنا `self.entries` directly, caller y9der yبدل list internal dyal manager b `append()`, `clear()`, aw assignment.

Example:

```python
scores = manager.get_top_scores()
scores.clear()
```

B `list(self.entries)`, `scores.clear()` katفرغ ghir list copy, ma katفرغch `manager.entries`.

**Important nuance:** hadi *shallow copy*. Elements li f list ba9yin nafs `HighScoreEntry` objects. Donc:

```python
scores = manager.get_top_scores()
scores[0].score = 0
```

Momkin tbdel object li kayn 7ta f `manager.entries`. Ila bghiti حماية أقوى, `HighScoreEntry` t9der tkoun immutable aw tرجع copies dyal entries too.

---

# 15. Method `is_high_score()`

```python
def is_high_score(self, score: Any) -> bool:
    """Return True if a valid score qualifies for Top 10"""
    valid_score = self.validate_score(score)
    if valid_score is None:
        return False
    if len(self.entries) < 10:
        return True
    last = len(self.entries) - 1
    return valid_score > self.entries[last].score
```

Had method katقرر wach score jdida katستاهل تدخل leaderboard Top 10.

## 15.1 Validate score first

```python
valid_score = self.validate_score(score)
if valid_score is None:
    return False
```

Ma kanقارنوش score invalid. Awalan khasna nأكدّو type integer w value non-negative.

## 15.2 Ila leaderboard mazal ma 3amrash 10

```python
if len(self.entries) < 10:
    return True
```

Ila 3andna 9 records aw أقل, ay score valid y9der يدخل 7it mazal kayn blassa f Top 10.

Example: ila current leaderboard fiha 6 records w player jbed 10 points, score valid w kayدخل 7it mazal kayn blassa.

## 15.3 Ila leaderboard 3amra

```python
last = len(self.entries) - 1
return valid_score > self.entries[last].score
```

Hit `sort_entries()` katخلي list descending, last element howa lowest score f Top 10.

Matalan:

```text
1. Sara  - 5000
2. Ayoub - 4000
3. Ali   - 3000
...
10. Adam - 500
```

Lowest score howa 500.

- New score 700 -> qualifies.
- New score 500 -> does not qualify.
- New score 300 -> does not qualify.

3lach condition strict `>`?

Hit code dyalk kayقرر belli score khaso ykoun strictly greater mn 10th place bach yدخل. Equal score ma kayبدلch existing record.

**Business rule:** ties at 10th place do not qualify in this implementation.

---

# 16. Method `add_score()`

```python
def add_score(self, name: Any, score: Any) -> bool:
    """Validate, insert, sort, trim, and persist a qualifying score"""
    valid_name = self.validate_name(name)
    if valid_name is None:
        self.warn(f"Invalid player name: {name!r}")
        return False
    valid_score = self.validate_score(score)
    if valid_score is None:
        self.warn(f"Invalid score value: {score!r}")
        return False
    if not self.is_high_score(valid_score):
        return False

    self.entries.append(HighScoreEntry(valid_name, valid_score))
    self.sort_entries()
    self.save()
    return True
```

Hadi main method li game y9der y3ayet liha mlli player ykمل game w yكون 3ando score.

Responsibility dyalha hiya: validate → check qualification → insert → sort → save.

## 16.1 Validate player name

```python
valid_name = self.validate_name(name)
if valid_name is None:
    self.warn(f"Invalid player name: {name!r}")
    return False
```

Kanرفضو name invalid. `!r` kayعرض representation dyal input, b quotes ila string, w kayوضح values b7al `None` w numbers.

Ila name invalid, ma kanمشيوch l score validation w ma kanبدلوch leaderboard.

## 16.2 Validate score

```python
valid_score = self.validate_score(score)
if valid_score is None:
    self.warn(f"Invalid score value: {score!r}")
    return False
```

Khas score ykoun integer non-negative, w bool mam9bolch.

## 16.3 Check Top 10 qualification

```python
if not self.is_high_score(valid_score):
    return False
```

Ila leaderboard 3amra w score ma kayfoutch lowest Top 10 score, ma kanزيدوهch.

## 16.4 Create and append record

```python
self.entries.append(HighScoreEntry(valid_name, valid_score))
```

Kanخلقو `HighScoreEntry` jdida b validated name w score, w kanزيدوha l list.

3lach ma kanضيفوش raw `name` w `score`?

Hit validated versions homa li khas ydkhلو l leaderboard.

## 16.5 Sort and trim

```python
self.sort_entries()
```

Katرتب leaderboard descending w katحيد ay records zaydin 3la 10.

## 16.6 Save to disk

```python
self.save()
return True
```

Katحاول tsave current leaderboard, w katرجع `True`.

**Limitation:** `save()` katرجع bool walakin `add_score()` ma kaycheckich had result. Ila save failed, `add_score()` mazal katرجع `True`. Hada kayعني score tzadat f memory, walakin persistence ma daratch necessarily. Khas tراجع had behavior.

---

# 17. Complete flow: mn startup 7ta save

Nfترضو game bda, w `highscores.txt` fih:

```text
Sara:4000
Ayoub:2500
Ali:1500
```

## Step 1 — Create manager

```python
manager = HighscoreManager("highscores.txt")
```

Constructor kayخزن filename, kayخلق empty entries, w kay3ayet `load()` automatically.

## Step 2 — Load records

`load()` katفتح file, katqra lines, katدوز kol line l `parse_line()`.

## Step 3 — Validate each record

Matalan `Sara:4000`:

- Exactly one colon? Yes.
- Name valid? Yes.
- Score text ASCII digits? Yes.
- Convert to integer? `4000`.
- Create `HighScoreEntry("Sara", 4000)`.

Nafss process l records l-okhrin.

## Step 4 — Sort

Records kayترتبو mn highest l lowest.

## Step 5 — Player finishes a game

Game y3ayet:

```python
manager.add_score("Ayoub", 3000)
```

Name valid, score valid, w ila leaderboard mazal fih less than 10 records, score kayqualify.

## Step 6 — Update leaderboard

Manager kayضيف record jdida, kayرتب, kayحتافظ b maximum 10.

## Step 7 — Save

`save()` katكتب leaderboard updated l `highscores.txt`.

---

# 18. Example use from another module

Matalan, game core aw `pac-man.py` y9der ydir:

```python
from pacman.highscore.manager import HighscoreManager

highscores = HighscoreManager("highscores.txt")

# After the player finishes a game:
success = highscores.add_score("Ayoub", 2500)

# Display the leaderboard:
for position, entry in enumerate(highscores.get_top_scores(), start=1):
    print(position, entry.name, entry.score)
```

`HighscoreManager` kayخبي details dyal file parsing w sorting. Caller kayستعمل public methods:

- `add_score()` bach yzid score.
- `get_top_scores()` bach yجيب leaderboard.
- `is_high_score()` bach ychecki wach score katqualify.

`HighScoreEntry` kayوفر attributes b7al `entry.name` w `entry.score`.

Hadchi howa abstraction: component li kayستعمل manager ma محتاجch يعرف kifach file kayt9ra aw kifach records kayترتبو.

---

# 19. Important edge cases and current behavior

| Situation | Current behavior |
|---|---|
| Highscore file does not exist | Starts with empty leaderboard, no warning |
| File is not valid UTF-8 | Warning, returns empty leaderboard |
| File cannot be read | Warning, returns empty leaderboard |
| Blank line | Silently skipped |
| Line has no colon | Warning, line skipped |
| Line has more than one colon | Warning, line skipped |
| Invalid name | Warning, line skipped |
| Invalid score text | Warning, line skipped |
| Negative score in file | Rejected because `-` is not a digit |
| Score is `0` | Accepted |
| More than 10 valid records | Highest 10 kept |
| New score when fewer than 10 records | Any valid non-negative score qualifies |
| New score when 10 records exist | Must be strictly greater than the lowest Top 10 score |
| Duplicate player names | Allowed |
| Equal score to 10th place | Does not qualify |
| Save operation fails | `save()` returns False, but current `add_score()` ignores it |

---

# 20. Important limitations to know before defense

Ma khassekch tقول belli implementation katضمن chi behavior ila code ma kayضمنhach. Hadi أهم limitations f version li t3tit:

## 20.1 Very long score text

`parse_line()` kaychecki ASCII digits, mn ba3d kaydir `int(score_text)`. Very long digit strings momkin yرفعو `ValueError` due Python's integer string conversion limit. Catch had exception ila bghiti no unhandled parsing exceptions.

## 20.2 `get_top_scores()` is a shallow copy

New list, walakin same entry objects. Caller y9der yبدل `entry.score` w يأثر 3la manager's internal objects. Immutable entries aw copies dyal entries kayزيدو safety.

## 20.3 Save is not atomic

`open(..., "w")` kaytruncate file before writing. Ila write failed halfway, old data momkin tضيع. More robust solution: write to temporary file, then replace original only after success.

## 20.4 `add_score()` ignores `save()` result

Currently it returns True even if persistence fails. Caller should not interpret True as guaranteed disk save unless this behavior gets fixed.

## 20.5 Broad no-crash guarantee

The code handles several expected file errors, but it does not catch every possible unexpected exception. For example, `ValueError` from `int(score_text)` is outside the file-reading try block. So the docstring/claim “without crashing” should be backed by additional handling and tests.

## 20.6 `HighScoreEntry` is mutable

Any code holding an entry can change `name` or `score`. If entries should never change after validation, consider making them immutable. Not mandatory unless your design requires it.

---

# 21. OOP concepts used in this implementation

| Concept | How it appears in your code |
|---|---|
| Class | `HighScoreEntry` and `HighscoreManager` are blueprints for objects |
| Object / instance | `HighscoreManager("highscores.txt")` creates a manager object |
| Constructor | `__init__()` initializes filename and entries, then loads data |
| `self` | Refers to the current manager or entry object |
| Instance attributes | `self.filename`, `self.entries`, `self.name`, `self.score` |
| Encapsulation | Leaderboard state and operations are grouped in `HighscoreManager` |
| Abstraction | Other modules call `add_score()` / `get_top_scores()` without handling file format |
| Composition | `HighscoreManager.entries` contains `HighScoreEntry` objects |

Important: had design kayستعمل OOP, walakin ma kayستعملch inheritance. Ma kayn 7ta darora l inheritance f had problem.

---

# 22. Defense questions the evaluator may ask

## General design

**Q1. What is the responsibility of `HighscoreManager`?**

Jawab: "It loads existing high scores, validates records, sorts them in descending order, keeps the Top 10, and saves updates to disk."

**Q2. Why do you have two classes?**

Jawab: "`HighScoreEntry` represents one record, while `HighscoreManager` manages the whole leaderboard. This separates the data representation from leaderboard operations."

**Q3. Why do you store entries as objects instead of tuples?**

Jawab: "Named attributes like `entry.name` and `entry.score` are more readable and make the record's meaning explicit compared with tuple indexes."

**Q4. What does `self` mean?**

Jawab: "`self` refers to the current instance. I use it to access the object's attributes and call its methods."

## Validation

**Q5. Why do you use `Any` in `validate_name()` and `validate_score()`?**

Jawab: "The input can have any runtime type, especially when it comes from external data or another module. I check its actual type before using it."

**Q6. Why do you reject booleans in `validate_score()`?**

Jawab: "Because bool is a subclass of int in Python, so `isinstance(True, int)` returns True. A boolean is not a valid game score, so I reject it explicitly."

**Q7. Why use `strip()` for player names?**

Jawab: "To remove leading and trailing whitespace, so accidental spaces don't count as part of the player's name."

**Q8. Why check `isascii()` as well as `isalnum()`?**

Jawab: "`isalnum()` can accept letters and numbers from many Unicode scripts. The `isascii()` check restricts the policy to ASCII characters, as required by my chosen name policy."

## File parsing

**Q9. Why check `line.count(':') != 1`?**

Jawab: "The storage format is exactly `name:score`, so every valid record must contain one separator colon. Zero or multiple colons mean the line doesn't follow our format."

**Q10. Why is score text checked with `isascii()` and `isdigit()`?**

Jawab: "The file stores scores as text. I allow only ASCII digit characters before converting them to an integer. This rejects negative signs, decimals, letters and non-ASCII digits."

**Q11. Why pass `line_num` to `parse_line()`?**

Jawab: "So warnings identify which line in the highscore file is invalid, making corrupted files easier to debug."

## Sorting and Top 10

**Q12. What does `key=lambda entry: entry.score` do?**

Jawab: "It tells sort to compare entries using their score attribute."

**Q13. Why `reverse=True`?**

Jawab: "To sort descending, with the highest score first."

**Q14. Why `self.entries[:10]`?**

Jawab: "After sorting, it keeps only the first ten highest-scoring entries."

**Q15. How do you decide if a new score qualifies?**

Jawab: "If fewer than ten entries exist, any valid score qualifies. If the leaderboard is full, the new score must be strictly greater than the lowest score currently in the Top 10."

**Q16. What happens if the new score equals the tenth-place score?**

Jawab: "It doesn't qualify, because the comparison uses strictly greater than (`>`), not greater than or equal to (`>=`)."

## Persistence and errors

**Q17. Why use `with open()`?**

Jawab: "It uses a context manager that automatically closes the file when the block ends, including when an exception occurs."

**Q18. What is the difference between read mode and write mode?**

Jawab: "`r` opens an existing file for reading. `w` opens for writing, creating the file if it doesn't exist and truncating it if it already exists."

**Q19. What happens if the highscore file doesn't exist?**

Jawab: "The manager starts with an empty leaderboard. This is a normal first-run situation."

**Q20. What happens if one line is corrupted?**

Jawab: "`parse_line()` rejects that record and returns None. `load()` skips it and continues reading the other lines."

**Q21. Does `save()` success guarantee the previous data is safe if the process crashes during writing?**

Jawab: "No. The current implementation writes directly to the file in `w` mode, so it is not atomic. A temporary file and replace operation would be more robust."

---

# 23. Short defense speech

T9der tتمرن 3la had explanation f defense:

> "My P2 responsibility for the highscore manager is to persist and validate the Top 10 leaderboard. I implemented two classes. `HighScoreEntry` represents one record containing a player name and score. `HighscoreManager` owns the leaderboard and handles loading, validation, sorting and saving.
>
> When the manager is initialized, it stores the filename, creates an empty entries list and calls `load()` to read existing records. The file uses a simple `name:score` format, one record per line. Each line is passed to `parse_line()`, which checks the separator, validates the name and validates the score before creating a `HighScoreEntry` object.
>
> Player names must be strings containing between one and ten ASCII alphanumeric characters or spaces. Scores must be non-negative integers, and booleans are explicitly rejected because bool is a subclass of int in Python.
>
> After loading, `sort_entries()` sorts records by score in descending order and keeps only the first ten. When a new score is submitted, `add_score()` validates it, checks whether it qualifies for the Top 10, adds the entry, sorts the leaderboard and saves the result to disk.
>
> The goal is to keep a valid Top 10 leaderboard across game sessions and recover gracefully from missing or corrupted score files."

---

# 24. Final mental model

F defense, tfker l-code b had way:

- `HighScoreEntry` = **record wa7ed** (name + score).
- `HighscoreManager` = **mas2oul 3la leaderboard kamla**.
- `validate_name()` = wach smiya kat7ترm rules?
- `validate_score()` = wach score integer w non-negative?
- `parse_line()` = wach line f file katتبع `name:score` format?
- `load()` = qra records mn disk w 7ethom f memory.
- `sort_entries()` = رتّب scores w khlli Top 10.
- `save()` = kteb leaderboard l disk.
- `is_high_score()` = wach score jdida katqualify?
- `add_score()` = process kamel dyal إضافة score jdida.
- `get_top_scores()` = rje3 leaderboard l caller.

**The central design principle:** `HighscoreManager` kayستقبل data, kayvalidiha, kayحافظ 3la ترتيب Top 10, w kaypersistiha f disk. Ba9i modules f game kayحتاجو ghir public methods dyalo, maشي details dyal file format.
