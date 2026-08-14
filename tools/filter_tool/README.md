# Screening Tool

PyQt6 desktop application for sequential filtering of normative metadata.
See `docs/screening-tool.md` for the functional specification.

## Run from source

```bash
pip install -r ../../requirements.txt
python screening_tool.py
```

Python 3.11 or higher.

## Build a standalone executable

The command used for the distributed build is in `build.txt`:

```
pyinstaller --noconsole --onefile --clean --collect-all PyQt6 \
  --hidden-import openpyxl --hidden-import xlrd \
  --name "NAPS_Filter_Tool" screening_tool.py
```

The resulting binary is roughly 125 MB and is deliberately not committed here:
it exceeds GitHub's per-file limit, and a PyInstaller bundle cannot be audited,
so it does not support the reproducibility claim this repository exists to make.
Attach it to a GitHub Release if it is useful to others.

## Input format

`input_template_schema.xlsx` gives the expected column layout: `image_id`,
`naps_category`, `naps_nr`, `orientation`, `description`, the normative ratings
by rater group, and the computed image statistics. It contains **one synthetic
row only**. Populate it from your own NAPS export; the normative values are
licensed and are not redistributed here.

The application detects available columns automatically, so a table with a
different set of columns will also load.
