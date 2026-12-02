PROJECT PRESENTATION — Chetana Patel

text2sql-qlora-presentation.pptx is the editable PowerPoint deck.
text2sql-qlora-presentation.pdf is a rendered slide preview.
speaker-notes.txt contains the notes also embedded in every PowerPoint slide.

19 slides: main narrative 1–16, references 17, technical/Q&A backup 18–19.
Suggested presentation length: 10–15 minutes, selecting backup slides only when needed.
Seven native PowerPoint charts have embedded editable data. Text, shapes, and tables are editable.

Figures use the verified experiment outputs and common held-out execution subset.
The deck distinguishes custom validation/local-test metrics, single-seed limitations, AI-assisted annotation, reference diagnostics, and optional demo/live inference.
Before presenting: review notes in Presenter View; verify website access, import real examples, and refresh website aggregate results if using the initial deployed page. Live inference is not connected. Do not describe recorded outputs as live generation or AI labels as independent human annotation.

Rebuild from repository root:
python scripts/build_presentation.py
Requires python-pptx. PDF preview is exported with LibreOffice.

SIMPLIFIED VERSION
text2sql-qlora-simple.pptx and text2sql-qlora-simple.pdf contain a shorter 10-slide version for about 7–10 minutes. It uses plain language, fewer numbers, one main result chart, a public demo link, and short speaker notes. simple-speaker-notes.txt is a rehearsal guide. The original 19-slide presentation is preserved for technical backup.
Rebuild with: python scripts/build_simple_presentation.py

USER-SUPPLIED OUTLINE VERSION
text2sql-qlora-outline.pptx and .pdf follow the supplied CS747_AI_Text_Detection.pptx outline and dark visual style in nine slides:
1. Title / solo author
2. Project overview / three objectives
3. Dataset and model
4. Pretrained baseline pipeline
5. QLoRA and adapter-rank pipeline
6. Adapter-placement pipeline
7. Training-data and prompt experiments
8. Validation comparison and held-out results
9. Public recorded demo with clickable URL and a new QR code

The source presentation's topic, authors, screenshots, results and QR were not carried over. Original detailed and simplified decks remain available. Editable tables and speaker notes are included. The QR points to https://chetsp.github.io/text2sql-qlora/ . Recorded outputs are not live inference.
Rebuild: python scripts/build_outline_presentation.py

ACADEMIC PDF OUTLINE + ARCHITECTURE VERSION
text2sql-qlora-academic-outline.pptx and .pdf follow the supplied Deep_Learning_Project_Presentation_Farhan_Manju.pdf's 14-slide sequence and white/blue academic style. The source project's communications/UAV content and authors were not reused.

Slides: title; contents; motivation; problem/goal; dataset; methods overview; model architecture; held-out results; rank/placement; data/prompt; overfitting/errors; conclusion; training setup; thanks/demo.
Slide 7 contains an editable two-part architecture diagram separating training from inference/offline evaluation, with a feedback path to LoRA adapters only. The same diagram is exported separately as text2sql-qlora-architecture.pdf and assets/text2sql-qlora-architecture.png.
Six native charts, editable tables, and speaker notes are included. The public recorded demo has a clickable URL and QR on slide 14. No live inference is implied.
Rebuild: python scripts/build_academic_outline_presentation.py (requires existing assets/text2sql-demo-qr.png from the nine-slide outline deck).
