# Classification Tool — technical and methodological description

> **Correction notice.** Earlier drafts of this document (*Descrição Técnica e
> Metodológica*, *Especificação Técnica*, *Fluxograma*) described an earlier
> configuration of the tool: confidence 80%, margin 20 percentage points,
> blocking 70%, eight prompts, and an "Urbanism" category. None of that matches
> the code that produced the reported results. The values below are those in
> `prompts/prompts.json` and `tools/classifier.py`.

## 1. Paradigm

The tool follows a neuro-symbolic design. A neural component estimates semantic
proximity; an explicit rule layer determines what follows from that estimate.
The separation matters because the rules can be inspected and reported in a way
model weights cannot.

## 2. Architecture

- **Transformers (Hugging Face)** — CLIP ViT-B/32 (`openai/clip-vit-base-patch32`)
- **PyTorch** — tensor backend for inference
- **Pandas, OpenPyXL** — tabular data and .xlsx integration
- **Pillow** — RGB conversion and pre-processing

The model is used as released. It is not fine-tuned on the image set.

## 3. Pipeline

1. **Ingestion** — read the stimulus table and the image directory
2. **Pre-processing** — normalise each image to the format the Vision Transformer expects
3. **Multimodal inference** — softmax over the similarity between the image tensor and the six prompts
4. **Symbolic decision** — blocking, then confidence and margin
5. **Serialisation** — write four columns back to the table, one row per image

## 4. Prompts

Six prompts: three inclusion, three exclusion. They are defined in
`prompts/prompts.json` and read from there at run time; they are deliberately
not duplicated in this document, since duplication is how the earlier drafts
came to disagree with the code.

The categories are supplied by the prompts and are not held by the model. Prompt
formulation is therefore a conceptual operation, not a configuration detail:
prompts that are too vague produce unstable assignments, prompts that overlap
compress the margin between categories, and prompts that are too narrow discard
relevant images.

## 5. Decision parameters

| Parameter | Value | Function |
|---|---|---|
| Confidence threshold | 75% | minimum probability for the leading category |
| Margin threshold | 10 pp | minimum separation between the leading and second categories |
| Blocking threshold | 80% | applied to the exclusion categories, evaluated first |

These are defensible operating choices, not universal values. No sensitivity
analysis across threshold settings was performed.

## 6. Decision logic

```
compute similarity for all prompts; take top, second, margin

if any exclusion category >= blocking threshold:
    state = blocked
else if top >= confidence threshold and margin >= margin threshold:
    state = classified, assign top category
else:
    state = uncertain
```

Three states result, and no image is forced into a category. Blocking is
evaluated first so that unsuitable content is removed before any inclusion
decision is considered.

## 7. Output and audit

The tool writes `IA_Category`, `IA_Confidence`, `IA_Margin` and `IA_Top2` for
every image, so the strength and clarity of each classification remain available
for later inspection. The published extract is
`data/clip_classification.csv`.

## 8. What the tool does not establish

Confidence and adequacy are different quantities. In the reported application,
expert review rejected a quarter of the candidates the classifier had accepted,
and among candidates with confidence at or above 90%, 18% were still judged
inadequate. A vision-language model can be confidently and systematically wrong
in ways no confidence-based rule detects, because the error is not registered as
uncertainty. Expert review is not a quality-assurance step appended to this
tool; it addresses a class of error the tool cannot see.

## 9. References

- Radford, A. et al. (2021). Learning transferable visual models from natural language supervision. *Proc. ICML* 139, 8748–8763.
- Garcez, A. d'A. & Lamb, L. C. (2023). Neurosymbolic AI: the 3rd wave. *Artificial Intelligence Review* 56, 12387–12406.
- Sarker, M. K., Zhou, L., Eberhart, A. & Hitzler, P. (2021). Neuro-symbolic artificial intelligence: current trends. *AI Communications* 34(3), 197–209.
