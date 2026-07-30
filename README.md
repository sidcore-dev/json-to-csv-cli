# json-to-csv-cli

A small, dependency-free command-line tool that converts a JSON array of
flat objects to CSV, and back again.

## Why

JSON and CSV are both everywhere, and converting between them by hand is
tedious and error-prone once nested objects or lists show up. This tool
does the conversion with one clear, documented flattening rule instead of
guessing.

## Install

```bash
pip install .
```

This installs a `json-to-csv-cli` command on your PATH.

## Usage

```bash
json-to-csv-cli users.json
```

Example input (`users.json`):

```json
[
  { "name": "Ann", "age": 30, "address": { "city": "NYC", "zip": "10001" } },
  { "name": "Bo", "age": 25, "tags": ["admin", "staff"] }
]
```

Output:

```
name,age,address.city,address.zip,tags
Ann,30,NYC,10001,
Bo,25,,,"[""admin"", ""staff""]"
```

Convert CSV back to JSON with `--reverse`:

```bash
json-to-csv-cli users.csv --reverse
```

Reads from a file argument or stdin, and writes to stdout or `--out PATH`:

```bash
cat users.json | json-to-csv-cli --out users.csv
```

### Flattening rule (JSON to CSV)

- Nested objects are flattened with dot-joined keys, e.g.
  `{"address": {"city": "NYC"}}` becomes the column `address.city`.
- Lists are **not** expanded into columns. Instead the list is
  JSON-encoded (`json.dumps`) and stored as a single string in the cell,
  e.g. `{"tags": ["a", "b"]}` becomes the column `tags` with the cell
  value `["a", "b"]`.
- The column set is the union of every flattened key across all input
  objects, in first-seen order. Objects missing a key get an empty cell.

### Un-flattening rule (CSV to JSON, `--reverse`)

CSV has no type system, so every cell is read back as a plain string,
with one exception: a cell whose contents parse as valid JSON *and*
decode to a list is converted back into a JSON array (reversing the list
encoding above). Dot-joined column names are split back into nested
objects.

### Options

| Flag        | Description                                          |
|-------------|-------------------------------------------------------|
| `file`      | Input file to read (default: stdin)                   |
| `--reverse` | Convert CSV to a JSON array of objects instead        |
| `--out`     | Write output to this path (default: stdout)           |

### Exit codes

- `0` — conversion succeeded
- `2` — the input couldn't be read, was invalid JSON, or the JSON was not an array

## Development

```bash
pip install -e .
python -m unittest discover -s tests -v
```

## License

All rights reserved. This code is public for viewing and reference only —
no license is granted to use, copy, modify, or redistribute it. See
[LICENSE](LICENSE) for details.
