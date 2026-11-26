# Data rules

Medical images come from real people. These rules protect them, and they apply to you and to any AI agent
working in this repo. Breaking them can end a project, so when in doubt, ask your mentor first.

## 1. Patient data never goes into git

- Images, scan files (DICOM `.dcm`, NIfTI `.nii`), label files and model outputs stay in `data/` and `results/`.
  Both folders are git-ignored.
- Never use `git add -f` on them, and never edit `.gitignore` to let them in.
- Even "public" datasets come with a license. Most do not allow re-sharing, and a public GitHub repo is re-sharing.

## 2. Patient data never leaves your computer or your own Colab session

- Do not upload scans to online chatbots, web APIs or file-sharing sites.
- Run models locally or on a GPU session that only you control.

## 3. Respect each dataset's access rules

- Fully open datasets (for example NIH ChestX-ray14) can be downloaded directly.
- Credentialed datasets (for example MIMIC-CXR on PhysioNet) need ethics training such as CITI and a signed
  data use agreement. Do the training first, and never pass the data to someone without access.
- Hospital data from the lab is only for the approved project and stays on approved machines.

## 4. Split by patient, not by image

One patient often has several scans. If some of their scans are in the tuning set and others in the confirm
set, the model gets an unfair preview and scores look better than they are. Keep all of a patient's images
in one set. `split_by_patient` in `src/lvlm_project/data.py` does this for you.

## 5. Secrets stay secret

Hugging Face tokens and API keys go in a `.env` file (git-ignored) or your environment, never in code or notebooks.

## 6. Results are research, not diagnosis

Never describe a result as a diagnosis or as clinically accurate. Say what was measured and on how many images.
