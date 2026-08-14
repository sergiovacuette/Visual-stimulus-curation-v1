# Data files

Every table is keyed by `image_id`, the NAPS identifier including its
orientation suffix (`_h` landscape, `_v` portrait). No normative rating and no
image file appears here; join on `image_id` against your own copy of NAPS.

## clip_classification.csv (1,356 rows)

Output of `tools/classifier.py` for the full database.

| Column | Meaning |
|---|---|
| `image_id` | NAPS identifier |
| `clip_category` | resulting state: one of the three target categories, `Uncertain`, or `BLOCKED_<reason>` |
| `clip_confidence` | probability of the leading category, 0–100 |
| `clip_margin` | percentage points between the leading and second categories |
| `clip_second_category` | the second-ranked label |

Distribution: Uncertain 851, Nature 108, Gastronomy 96, Events 52,
BLOCKED_Violence_Weapons 86, BLOCKED_Neutral_Boring 84,
BLOCKED_Medical_Veterinary 79.

An image is `Uncertain` when it fails the confidence threshold, the margin
threshold, or both. Abstention is a property of the design: an image the model
cannot separate cleanly is one that should not enter a stimulus set without
review.

## expert_ratings.csv (169 rows)

The candidates that reached the expert panel, after the orientation filter
(−49) and researcher pre-screening (−39).

| Column | Meaning |
|---|---|
| `image_id` | NAPS identifier |
| `assigned_category` | the category the classifier had assigned |
| `rater_1` … `rater_4` | adequacy rating, 1–5 |
| `mean_rating` | mean of the four raters |

Raters are anonymised and the numbering is arbitrary but consistent across
rows. Rater 3 was systematically more severe than the others, which is why the
reliability estimate in the paper uses a two-way model with a rater effect
rather than a simple average.

## final_stimulus_set.csv (54 rows)

| Column | Meaning |
|---|---|
| `image_id` | NAPS identifier |
| `experimental_category` | nature, gastronomy, or events |
| `presentation_condition` | encoding, T1, or T2 |
| `expert_rated` | whether the image was rated by the panel |

Eighteen images per category, six per category in each presentation condition.

Three of the 54 are marked `expert_rated = False`. The pipeline did not yield
eighteen adequate candidates for events: fifteen reached the operational
threshold, and the research team added three further images outside the
classification pipeline. They are flagged rather than hidden, since a set that
is partly hand-completed is a different object from one produced end to end.
