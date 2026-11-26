# data/ (stays on your machine)

Everything in this folder except this README is git-ignored. Put your images and labels here.

Expected layout:

```
data/
├── images/        ← the image files
└── labels.csv     ← one row per image
```

`labels.csv` needs three columns:

```csv
image,patient_id,label
00000013_005.png,00000013,yes
00000032_001.png,00000032,no
```

- `image`: the file name inside `images/`
- `patient_id`: the same for every image of one patient (used to keep each patient in one set)
- `label`: `yes` if the finding is there, `no` if not

For NIH ChestX-ray14, the MedGemma practice notebook in the starter kit shows how to download images and
build these labels. Read `docs/data-rules.md` before adding any data.
