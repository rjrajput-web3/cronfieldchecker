# cronfieldchecker

A small standard-library Python tool that checks a five-field cron
expression and explains each field in plain words. It catches the mistakes
that make a job silently never run: out-of-range values, reversed ranges,
zero steps, and unknown month or weekday names.

## What it does

- Validates minute, hour, day of month, month, and day of week fields.
- Supports `*`, lists (`1,3,5`), ranges (`9-17`), steps (`*/15`, `5/10`),
  month names (`jan` to `dec`), and weekday names (`sun` to `sat`).
- Accepts `@daily`, `@weekly`, and the other standard shortcuts.
- With `--file`, checks every schedule line in a crontab file. Blank lines,
  comments, and `NAME=value` environment lines are skipped, and the command
  after the five fields is ignored.
- Exit codes: `0` every expression valid, `1` at least one invalid,
  `2` usage or file error. That makes it usable as a pre-commit or CI check.

## How to run

Check one expression:

```sh
python3 cronfieldchecker.py "*/15 9-17 * * 1-5"
```

Check a whole crontab file:

```sh
python3 cronfieldchecker.py --file sample.crontab
```

No dependencies. Python 3.8 or newer.

## Example output

```text
$ python3 cronfieldchecker.py "*/15 9-17 * * 1-5"
expression: OK  */15 9-17 * * 1-5
  minute: */15
  hour: 9-17
  day of month: every value
  month: every value
  day of week: 1-5
```

An invalid expression names every problem, not just the first:

```text
$ python3 cronfieldchecker.py "61 25 32 13 8"
expression: INVALID  61 25 32 13 8
  - minute: 61 out of range 0-59
  - hour: 25 out of range 0-23
  - day of month: 32 out of range 1-31
  - month: 13 out of range 1-12
  - day of week: 8 out of range 0-7
```

Checking the bundled `sample.crontab`:

```text
$ python3 cronfieldchecker.py --file sample.crontab
line 4: OK  */15 9-17 * * 1-5 /usr/local/bin/report.sh
  minute: */15
  hour: 9-17
  day of month: every value
  month: every value
  day of week: 1-5
line 5: OK  30 2 * * sun /usr/local/bin/backup.sh
  minute: 30
  hour: 2
  day of month: every value
  month: every value
  day of week: sun
line 6: OK  @daily /usr/local/bin/cleanup.sh
  shortcut: @daily
```
