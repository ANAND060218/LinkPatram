# LinkPatram submission guide

## What is ready

The public repository contains the code, saved results, two-page report and a
portable evidence walkthrough in `docs/index.html`. The local Evidence Studio
also supports CPU PDF inspection. The GPU notebook performs Patram inference.
The public walkthrough uses recorded results and does not perform live inference.

The strongest evidence is the V3 reference recovery on BharatCrossRef and the
V4 unseen document test. V4 hybrid + graph achieved 11/12 exact answers on two
synthetically rasterized brochures. Tesseract matched retrieval. The graph was
not independently tested by the ISRO set. One arithmetic answer was incorrect.
The MMLongBench subset had 0/11 strict exact matches. Include these limits.
An award is possible and depends on judging. The official rubric awards 25 points
for evaluation, 25 for results, 20 for Patram, 15 for impact and 15 for demo/docs.

## 1. Verify locally

From PowerShell in the project folder

```powershell
python -m pip install -r requirements-ui.txt
python -m pytest -q
python audit_results.py
python audit_v4.py
python ui_app.py
```

Open http://127.0.0.1:8000. If page images are missing, restore the original
public PDFs into `data/bharatcrossref_v2/pdfs/` from your project files. The
portable `docs/index.html` already includes the selected demo page images.
The full GPU pipeline is in `Kaggle_V4_Unseen.ipynb`. Keep your HF token in
Kaggle Secrets. The saved run is in `results/v4_unseen_gpu/`.

## 2. Record the submission video

Use the local studio for an interactive demo. Open the recorded RBI example
`BCR-XR-07-en`, then Compare methods and enlarge the two source pages. Select
`BCR-XR-04-ta` for the Tamil example. Show the unanswerable example and the
Evaluation notebook. The generated walkthrough video, if supplied, is a narrated
presentation of saved evidence. You can upload it directly or record your own
screen with your voice. Keep the final video under three minutes.

Suggested timing

- 0:00–0:20 Explain why a policy reference can point to a distant annexure.
- 0:20–1:00 Show RBI pages 7 and 12 and the baseline comparison.
- 1:00–1:35 Show the Tamil example and its English source pages.
- 1:35–2:00 Show an abstention and the CPU upload view, labelled as CPU analysis.
- 2:00–2:35 Show V3 and V4 counts, the Tesseract tie and the arithmetic failure.
- 2:35–2:55 Show the repository, notebook and reproduction commands.

Upload to YouTube as Unlisted or Google Drive with link access. Check the link
in a signed-out window. Keep the local video file as a backup.

## 3. Publish the walkthrough if desired

The repository includes a GitHub Pages workflow. In GitHub open Settings > Pages
and select GitHub Actions as the source if Pages is not enabled. Under Actions,
run Publish evidence walkthrough. After success, use the deployment URL shown by
the workflow. The public walkthrough is static and contains recorded cases only.
The full local application and GPU notebook remain in the repository.

## 4. Submit on HackerEarth

Open https://bharatgen.hackerearth.com/ and follow the official HackerEarth
event link. Select Track 2, Read then retrieve. Check the deadline displayed in
your account. Enter the following material

- Project name · LinkPatram
- Repository · https://github.com/ANAND060218/LinkPatram
- Write-up · `LinkPatram_2Page_Report.pdf`
- Video · your accessible video URL, or upload if the form supports it
- Evaluation · link the V3 and V4 result folders in the repository

Suggested description

LinkPatram helps researchers trace answers across long public documents. Patram
reads page images, Param2 and BM25 rank candidates, and a reference graph brings
linked pages together under a two-page evidence budget. On BharatCrossRef-v2,
hybrid graph retrieval increased complete evidence from 30/52 to 33/52.
The system returns page citations and can abstain. An unseen ISRO test reached
11/12 exact answers with hybrid graph retrieval. Its synthetic raster copies
and small sample limit generalization. A cross-document arithmetic answer failed.

## 5. Final check

Open the repository and video while signed out. Confirm the PDF opens and has two
pages. Save the submission and check the confirmation in HackerEarth. The public
demo URL is optional if deployment succeeds. Never submit a localhost URL as a
public link. Do not claim an award or a 90 point score has been verified.
