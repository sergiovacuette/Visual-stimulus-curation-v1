# Screening Tool — functional specification

A desktop application that makes normative metadata explorable and filterable
without programming. It was built for the researcher who holds the
methodological criteria but does not necessarily write code; in many teams these
are different people, and each revision of a criterion otherwise requires a
request to a programmer.

## 1. Architecture

- **GUI** — PyQt6, cross-platform
- **Data engine** — pandas DataFrames
- **IO** — openpyxl and xlrd for `.xlsx` and `.xls`

Runs locally, without server infrastructure, so stimulus lists and selection
reports stay under the control of the research team.

## 2. Filtering logic: the sequential funnel

Filters are applied top to bottom, each row taking the previous result as its
input.

- **Relational operators** — `==`, `>`, `<`, `>=`, `<=`, and `contains` for text
- **Logical chaining** — `AND` (intersection) and `OR` (union) between rows
- **String handling** — whitespace stripped and matching is case-insensitive, so
  a typing slip in a category name does not silently return nothing

`AND` narrows: `orientation == h` followed by `AND all_valence_m > 5` returns
landscape images that are also positively rated. `OR` widens: filtering one
category and adding another with `OR` combines both.

## 3. Workflow

1. **Ingestion** — load the data file; available columns are detected automatically
2. **Criteria** — add filter rows in the order they should apply
3. **Execution and preview** — results shown in a grid, first 200 rows, for quick validation
4. **Export** — write the refined selection to a new Excel file, which can be
   archived as evidence of the screening stage

## 4. What it does and does not decide

The tool does not judge which images are scientifically preferable. It makes the
filtering process visible, repeatable and exportable.

Its limit is what motivated the Classification Tool: metadata screening
establishes whether an image falls within an acceptable affective or perceptual
range, but not whether the image represents the category the experiment
requires. A photograph may satisfy every valence and arousal criterion and still
be conceptually wrong for the condition it would be assigned to.

## 5. Quick start

1. Run the Screening Tool.
2. Click **Open Excel File** and select the normative database.
3. The filename appears at the top; columns (valence, arousal, luminance,
   orientation and the rest) are identified automatically.
4. Build the filter sequence, preview, export.
