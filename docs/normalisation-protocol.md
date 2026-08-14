# Isometric normalisation and asset preparation

## 1. Purpose

Before inference or use in an experimental interface, every stimulus is
normalised. The aim is to remove extrinsic confounds arising from hardware,
browser rendering and network latency, so that a timing manipulation in the
experiment is not confounded with variation in the stimuli themselves.

## 2. Orientation filter

Portrait-oriented images are discarded, identified two ways: by the `_v`
filename suffix, and by pixel-ratio analysis where height exceeds width. Only
landscape images are admitted, so the visual field each stimulus occupies stays
constant across trials and the browser is not forced to reflow the grid.

## 3. Dimensional normalisation

Retained images are resized to a researcher-defined resolution, 500 × 375 pixels
in the reported run, using **Lanczos** resampling, which preserves spatial
frequencies and fine detail better than simpler methods.

## 4. Network isochrony (binary padding)

This is the component that matters for latency-sensitive designs. After
compression, null bytes are appended to each file until it approaches a common
target size, approximately 100 KB in the reported run.

The padding does not alter the visible image, and it reduces variability in
transfer time. It **approximates** isochrony rather than achieving it: browser
behaviour, hardware and local network conditions still vary. Files that remain
above target after compression are reported and left unpadded rather than
silently accepted.

## 5. Parameters

| Parameter | Value used | Where |
|---|---|---|
| Target resolution | 500 × 375 | `TARGET_SIZE` |
| Resampling filter | Lanczos | `Image.Resampling.LANCZOS` |
| Target file size | 100 KB | `TARGET_FILE_SIZE_KB` |
| Output format | JPEG, quality 85 | `OUTPUT_FORMAT`, `QUALITY` |

Run with `python tools/normalise_images.py`.
