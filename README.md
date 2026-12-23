# Telusur

**Image source retrieval and semantic change analysis**  
Research Methodology (25TI3102) · D4 Informatics Engineering · Politeknik Negeri Bandung  
Julian Dio Saputra and Gilang Maulana

Telusur investigates whether a system can retrieve a reference for an edited image and explain how the edit changes its message. The prototype compares images using SIFT and RANSAC and uses Qwen3.5 4B through Ollama for search descriptions and pair interpretation. The current evaluation covers retrieval and visual verification. Semantic classification remains open.

## Final mini proposal

Download the seven-page UAS submission ([PDF](mini-proposal/UAS-Submission.pdf), [Word](mini-proposal/UAS-Submission.docx)).

The final submission is separate from Modules 01–14. The course guide lists it under the final assessment. The coursework PDFs and prototype interface retain their original Indonesian wording.

| Deliverable | Location |
|---|---|
| Revised research proposal, five pages | [Mini proposal](mini-proposal/Mini-Proposal.pdf) |
| One-page summary of all 22 components | [Research Canvas](mini-proposal/Research-Canvas.pdf) |
| Revision decisions and supporting evidence | [Internal evaluation log](mini-proposal/Evaluation-Log.pdf) |
| Code and dataset documentation | [Prototype](prototype/) · [Data access and manifest](data/) |
| Evidence and bibliography | [Pilot results](results/) · [BibTeX and RIS](references/) |

The internal log records technical revisions. Module 12 includes the review form, revision log and one-page Research Canvas. No presentation panel feedback is on file. The [Zotero import check](references/Verifikasi-Zotero.csv) covers all ten papers. The [technical audit](results/Audit-teknis.csv) records the nine development queries.

## Coursework

- 01 · Research Canvas and research workflow ([PDF](modules/module-01/Modul-01-Research-Canvas-dan-Alur-Riset.pdf), [Word](modules/module-01/Modul-01-Research-Canvas-dan-Alur-Riset.docx))
- 02 · Problem statement and empirical evidence ([PDF](modules/module-02/Modul-02-Masalah-dan-Bukti-Empiris.pdf), [Word](modules/module-02/Modul-02-Masalah-dan-Bukti-Empiris.docx))
- 03 · Research questions and objectives ([PDF](modules/module-03/Modul-03-Pertanyaan-dan-Tujuan.pdf), [Word](modules/module-03/Modul-03-Pertanyaan-dan-Tujuan.docx))
- 04 · Literature review and ten-paper matrix ([PDF](modules/module-04/Modul-04-Matriks-Literatur.pdf), [Word](modules/module-04/Modul-04-Matriks-Literatur.docx))
- 05 · Research gap and novelty ([PDF](modules/module-05/Modul-05-Research-Gap-dan-Kebaruan.pdf), [Word](modules/module-05/Modul-05-Research-Gap-dan-Kebaruan.docx))
- 06 · Operational definitions and variables ([PDF](modules/module-06/Modul-06-Operasionalisasi-Variabel.pdf), [Word](modules/module-06/Modul-06-Operasionalisasi-Variabel.docx))
- 07 · Experimental design and hypotheses ([PDF](modules/module-07/Modul-07-Desain-dan-Hipotesis.pdf), [Word](modules/module-07/Modul-07-Desain-dan-Hipotesis.docx))
- 08 · Sampling and dataset partitioning ([PDF](modules/module-08/Modul-08-Sampling-dan-Partisi.pdf), [Word](modules/module-08/Modul-08-Sampling-dan-Partisi.docx))
- 09 · Data quality, validity and leakage controls ([PDF](modules/module-09/Modul-09-Kendali-Mutu-Data.pdf), [Word](modules/module-09/Modul-09-Kendali-Mutu-Data.docx))
- 10 · Analysis plan and preliminary results ([PDF](modules/module-10/Modul-10-Rencana-Analisis.pdf), [Word](modules/module-10/Modul-10-Rencana-Analisis.docx))
- 11 · Ethics and reproducibility ([PDF](modules/module-11/Modul-11-Etika-dan-Keterulangan.pdf), [Word](modules/module-11/Modul-11-Etika-dan-Keterulangan.docx))
- 12 · Research Canvas and peer review form ([PDF](modules/module-12/Modul-12-Research-Canvas.pdf), [Word](modules/module-12/Modul-12-Research-Canvas.docx))
- 13 · Draft mini proposal ([PDF](modules/module-13/Modul-13-Draf-Mini-Proposal.pdf), [Word](modules/module-13/Modul-13-Draf-Mini-Proposal.docx))
- 14 · Proposal presentation and defense preparation ([PDF](modules/module-14/Modul-14-Presentasi-dan-Pertahanan.pdf), [Word](modules/module-14/Modul-14-Presentasi-dan-Pertahanan.docx))

The [10 slides](modules/module-14/Slide-untuk-Rekaman.pdf) follow the seven sections of the course guide. The [two-speaker script](modules/module-14/Naskah-dan-Panduan-Rekam.pdf) ([Word](modules/module-14/Naskah-dan-Panduan-Rekam.docx)) includes a 20-minute recording plan and a 10-minute classroom outline.

## Pilot findings

| Test | Observation | Interpretation |
|---|---|---|
| Local reference index | 9 of 9 matching IDs at rank one, 5 of 9 passed both thresholds | The expected reference was present. IDs alone do not establish authorship. |
| Wikimedia Commons and Openverse | 69 candidates returned, 64 examined, 0 of 9 queries with a verified visual match | Four queries were retried. Two still had incomplete Openverse coverage. |
| Google Lens | Automated run stopped on the first query. Manual evaluation is incomplete. | No accuracy score is available. |
| Cloud Vision Web Detection | The interface reported HTTP 403. | Access was denied. The underlying reason remains unconfirmed. |

The pilot required at least 12 geometrically consistent points and 8% spatial coverage. Each catalogue query contributes its latest attempt only. No comparative Recall@1, semantic Macro-F1 or hypothesis test is claimed.

## Verify the recorded results offline

From the repository root, run the following with Python 3. No private data, network access or additional packages are required.

```sh
python verify.py
```

The script recomputes the summary from the numerical records. It does not rerun image matching. See the [nine-query table](results/Rekap-9-Kueri.csv) and [data handling protocol](data/README.md).

## Run the prototype

Recorded development environment: Windows, Python 3.14.4, OpenCV 5.0.0, NumPy 2.5.3, Pillow 12.3.0, Ollama 0.40.21. The model request uses seed 42, temperature 0, a 4,096-token context and up to 500 output tokens.

With Ollama installed and running, use a virtual environment and execute:

```sh
cd prototype
python -m pip install -r requirements.txt
ollama pull qwen3.5:4b
python app.py
```

Open [Telusur on localhost](http://127.0.0.1:8765). Catalogue search sends descriptions to external services. Lens and Vision send image copies. Review permissions before submitting any input.

- **Local control:** After preparing authorized files, run `python pilot.py` from the prototype directory.
- **Catalogue pilot:** Review `kueri-pilot-daring.json` first. The stored phrases correspond to the original queries. Run `python pilot_daring.py`, then optionally `python pilot_daring.py --retry` for failed services. These commands send the reviewed phrases to both catalogues.
- **Google Lens:** Install Node.js and Chrome, then run `npm install` inside the prototype directory. Use the Lens option in the browser. Human verification may be required.
- **Cloud Vision:** Use a restricted Cloud Vision API key through the local form. Billing may apply. Never commit a key or share it in a screenshot.

Archive new outputs before rerunning a pilot. Scripts write into the prototype directory and may replace prior run files. The historical records under `results/` are separate. Online results may change with service availability and index updates.
