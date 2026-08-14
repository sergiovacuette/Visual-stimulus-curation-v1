"""
Neuro-symbolic semantic classifier for visual stimulus curation.

CLIP ViT-B/32 supplies the perceptual estimate; an explicit rule layer decides
what that estimate licenses. Every image ends in one of three states:
classified, blocked, or uncertain. The model is not fine-tuned.

Prompts and thresholds are read from ../prompts/prompts.json, which is the
single canonical source. Do not duplicate them here.

Input:  an .xlsx file with an `image_id` column, plus a folder of .jpg images
        named `<image_id>.jpg`
Output: the same table with four added columns, and (optionally) images copied
        into one folder per resulting state.
"""

import json
import os
import shutil
from pathlib import Path

import pandas as pd
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

# --- PATHS ---------------------------------------------------------------
# All paths are relative to the directory this script is run from.
BASE_DIR = Path(os.environ.get("STIMULUS_BASE_DIR", "."))
EXCEL_ORIGINAL = BASE_DIR / "NAPS_selection_template.xlsx"
INPUT_FOLDER = BASE_DIR / "NAPS_images"
OUTPUT_NAME = BASE_DIR / "NAPS_Augmented_with_AI.xlsx"
OUTPUT_FOLDER = BASE_DIR / "organized_results"

PROMPTS_FILE = Path(__file__).resolve().parent.parent / "prompts" / "prompts.json"

# --- OPTIONAL FLAGS ------------------------------------------------------
REORGANIZE_IMAGES = True  # copy images into one folder per state

# --- CONFIGURATION FROM prompts.json ------------------------------------
with open(PROMPTS_FILE, encoding="utf-8") as fh:
    CONFIG = json.load(fh)

MODEL_NAME = CONFIG["model"]
CONFIDENCE_THRESHOLD = CONFIG["thresholds"]["confidence"]
MARGIN_THRESHOLD = CONFIG["thresholds"]["margin"]
BLOCK_THRESHOLD = CONFIG["thresholds"]["blocking"]

class_descriptions = {**CONFIG["inclusion"], **CONFIG["exclusion"]}
labels = list(class_descriptions.keys())
prompts = list(class_descriptions.values())
block_list = list(CONFIG["exclusion"].keys())

print("Loading model and database...")
model = CLIPModel.from_pretrained(MODEL_NAME)
processor = CLIPProcessor.from_pretrained(MODEL_NAME)
df_original = pd.read_excel(EXCEL_ORIGINAL)


def process_and_merge():
    ai_results = {}
    valid_ids = df_original["image_id"].tolist()
    print(f"Starting analysis of {len(valid_ids)} images...")

    for img_id in valid_ids:
        img_path = INPUT_FOLDER / f"{img_id}.jpg"
        if not img_path.exists():
            continue

        try:
            image = Image.open(img_path).convert("RGB")
            inputs = processor(
                text=prompts, images=image, return_tensors="pt", padding=True
            )
            with torch.no_grad():
                outputs = model(**inputs)
                probs = outputs.logits_per_image.softmax(dim=1).tolist()[0]

            scores = {labels[i]: round(probs[i] * 100, 2) for i in range(len(labels))}
            sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            top1_label, top1_val = sorted_scores[0]
            top2_label, top2_val = sorted_scores[1]
            margin = top1_val - top2_val

            # --- symbolic decision layer ---
            # Blocking is evaluated first: unsuitable content is removed before
            # any inclusion decision is considered.
            final_cat = "Uncertain"
            is_blocked = False
            for blk in block_list:
                if scores[blk] >= BLOCK_THRESHOLD:
                    final_cat = f"BLOCKED_{blk}"
                    is_blocked = True
                    break

            if (
                not is_blocked
                and top1_val >= CONFIDENCE_THRESHOLD
                and margin >= MARGIN_THRESHOLD
            ):
                if top1_label not in block_list:
                    final_cat = top1_label

            ai_results[img_id] = {
                "IA_Category": final_cat,
                "IA_Confidence": top1_val,
                "IA_Margin": round(margin, 2),
                "IA_Top2": top2_label,
            }

            if REORGANIZE_IMAGES:
                dest_dir = OUTPUT_FOLDER / final_cat
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy(img_path, dest_dir / img_path.name)

            print(f"Processed: {img_id} -> {final_cat}")

        except Exception as exc:
            print(f"Error in {img_id}: {exc}")

    print("\nMerging results...")
    for col, key, default in [
        ("IA_Category", "IA_Category", "Not Found"),
        ("IA_Confidence", "IA_Confidence", 0),
        ("IA_Margin", "IA_Margin", 0),
        ("IA_Top2", "IA_Top2", "None"),
    ]:
        df_original[col] = df_original["image_id"].map(
            lambda x, k=key, d=default: ai_results.get(x, {}).get(k, d)
        )

    df_original.to_excel(OUTPUT_NAME, index=False)
    print(f"Augmented database saved as: {OUTPUT_NAME}")
    if REORGANIZE_IMAGES:
        print(f"Images copied to: {OUTPUT_FOLDER}")


if __name__ == "__main__":
    process_and_merge()
