# Settings test: TotalSegmentator (segmentation)

A filled example of [`../prompt-test-template.md`](../prompt-test-template.md) for a **segmentation** model.
TotalSegmentator takes no text, so instead of wording we vary its **settings**: which task it runs and at
what resolution. The questions are the same as for a prompt test: what changes the answer, and by how much?

## 1. The model

| | |
|---|---|
| **Name and link** | [TotalSegmentator](https://github.com/wasserth/TotalSegmentator) (Wasserthal et al., *Radiology: AI*, 2023), built on nnU-Net |
| **Category / kind** | Segmentation |
| **Scan type** | CT (this test: chest CT). An MRI version exists too (`total_mr`). |
| **What you give it** | One CT scan (NIfTI file or a folder of DICOM slices) + settings |
| **What it gives back** | A mask: every voxel labelled with a structure (lung lobes, heart, ribs and 100+ more) |
| **Settings we vary** | `task` (`total` = 100+ structures, `lung_nodules` = lungs + nodules); resolution: `fastest` (6 mm), `fast` (3 mm) or full (1.5 mm); `roi_subset` (only some structures) |
| **Licence** | Code Apache-2.0. The tasks used here (`total`, `lung_nodules`) are open; some other tasks need a licence. |
| **Good to know** | `lung_nodules` only runs at full resolution (it refuses `fast`). Cite nnU-Net too if you publish. |

## 2. Sample data

| | |
|---|---|
| **What** | The same public chest CT the COLIPRI example uses (3D Slicer sample data, `builtin:sample_chest_ct`). |
| **Source and access** | Open; downloads automatically into `data/samples/` (git-ignored). |
| **Do we know the right answer?** | No expert outlines. COLIPRI's model card treats this scan as having lung nodules. |

So this test shows **how settings change the volumes and counts**, and gives a cross-check with COLIPRI.
It cannot show which setting is *correct*.

## 3. What stays fixed

- The same CT file, unchanged.
- The same TotalSegmentator version (the notebook installs the latest; write the version in your results).
- GPU if available. Reruns on the same machine give the same masks.

## 4. What I expect (written before running)

| Variant | Prediction |
|---|---|
| S1 fastest (6 mm) vs. S3 full (1.5 mm) | Total lung volume within a few percent. Big organs survive low resolution. |
| S1 → S2 → S3 | Run time goes up a lot at each step, especially without a GPU. |
| S3 with `roi_subset` | Faster than a full `total` run, with the same lung lobes. |
| S4 `lung_nodules` | Finds at least one nodule, matching COLIPRI's "nodules present". Nodule count is the number to watch: tiny specks can each count as a "nodule". |
| S4 lung volume vs. S3 | Close but not identical: a different model draws the lung boundary. |

## 5. Variants

```yaml
model: TotalSegmentator
kind: segmentation
finding: lung volume and lung nodules

# What to measure in each mask: a name -> the structures that add up to it.
# A structure a task doesn't produce is skipped ("not in task" in the results).
measures:
  lungs: [lung_upper_lobe_left, lung_lower_lobe_left, lung_upper_lobe_right,
          lung_middle_lobe_right, lung_lower_lobe_right, lung]
  nodules: [lung_nodules]
count: [nodules]       # also count separate pieces (roughly: how many nodules)

variants:
  - id: S1
    change: all structures, fastest (6 mm)
    task: total
    fastest: true

  - id: S2
    change: all structures, fast (3 mm)
    task: total
    fast: true

  - id: S3
    change: full resolution (1.5 mm), lung lobes only
    task: total
    roi_subset: [lung_upper_lobe_left, lung_lower_lobe_left, lung_upper_lobe_right,
                 lung_middle_lobe_right, lung_lower_lobe_right]

  - id: S4
    change: lung nodule task (1.5 mm)
    task: lung_nodules
```

## 6. Results and what I learned

Run it: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

The notebook writes `results/exploration/totalsegmentator-results.md`. Copy it next to this file to keep it.

- **How much did the lung volume change between 6 mm and 1.5 mm?** TODO
- **How many nodules did S4 find, and does that fit COLIPRI's result on the same scan?** TODO
- **Was the extra run time of full resolution worth it?** TODO
- **Next step:** TODO (e.g. look at the nodule mask over the CT slices to check it is a real nodule)
