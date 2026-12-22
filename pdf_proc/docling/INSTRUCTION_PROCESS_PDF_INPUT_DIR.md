<h1 id="docling-instruction-title" style="color:#0d47a1;font-size:1.5em;font-weight:700;border-bottom:2px solid #90caf9;padding-bottom:0.25em;margin-top:0">Process PDFs under <code>input_pdf/</code> with Docling</h1>

**Scope:** Self-contained Docling batch processing under **`pdf_proc/docling`**.  
**Default recipe:** PDFs under a **`--src`** tree → **`output/<format>/…`** with **parameter tags in each filename** (no **`non_ocr` / `ocr`** subfolders).  
**Automation:** **`convert.sh`** → **`scripts/convert_input_dir.py`** (venv install + batch convert).

<h2 id="docling-instruction-outline" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">Document outline</h2>

1. [Layout](#docling-layout) — input, flat output, scripts.
2. [Output naming](#docling-naming) — CamelCase tags in filenames.
3. [CLI script](#docling-script) — recommended entrypoint.
4. [Manual Docling invoke](#docling-manual) — single-file reference.
5. [After conversion](#docling-after) — verify and re-runs.
6. [Troubleshooting](#docling-troubleshoot) — common issues.

---

<h2 id="docling-layout" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Layout</h2>

```text
pdf_proc/docling/
  .venv/                    # created by script (gitignore)
  requirements.txt          # docling pin
  INSTRUCTION_PROCESS_PDF_INPUT_DIR.md
  convert.sh                  # local venv (macOS Intel often broken)
  convert_docker.sh           # Linux Docling image via Docker Desktop (preferred on Intel Mac)
  scripts/
    convert_input_dir.py    # batch driver (called by convert.sh)
    _docling_env.py         # venv + subprocess
    _naming.py              # filename encoding
  input_pdf/                # example PDF drop zone
    fridge-docs/
      …/user-guide.pdf
  output/                   # mirror --src relative folders only
    md/
      fridge-docs/…/user-guide_NonOcr_ImgReferenced.md
    html/
    txt/
```

**No** **`output/md/non_ocr`** or **`output/md/ocr`** trees. Different Docling option sets are distinguished by **filename**, not by extra subdirectories.

**Convention:** For **`--src pdf_proc/docling/input_pdf/fridge-docs`**, outputs go under **`output/<format>/fridge-docs/…`** (same relative folders as under **`--src`**, not a duplicate **`input_pdf/`** prefix unless **`--src`** includes it).

Non-PDF files under the source tree (e.g. **`*.mul.txt`**) are ignored.

---

<h2 id="docling-naming" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Output naming</h2>

Primary artifact name (before extension):

```text
<original_pdf_stem>_<Ocr|NonOcr>_<NoImage|ImageEmbedded|ImgReferenced>.<ext>
```

| Tag | Docling meaning |
|-----|-----------------|
| **NonOcr** | **`--no-ocr`** (digital PDF text layer) |
| **Ocr** | OCR on (default Docling OCR path; omit **`--no-ocr`**) |
| **NoImage** | **`--image-export-mode placeholder`**, or **txt** export (no image modes) |
| **ImageEmbedded** | **`--image-export-mode embedded`** (self-contained md/html) |
| **ImgReferenced** | **`--image-export-mode referenced`** (sidecar PNGs) |

| **`--target-format`** | Extension | **`output/` subfolder |
|----------------------|-----------|-------------------------|
| **md** | **`.md`** | **`md/`** |
| **html** | **`.html`** | **`html/`** |
| **txt** | **`.txt`** | **`txt/`** (Docling **`--to text`**) |

**Examples** (same PDF stem **`user-guide`**):

```text
user-guide_NonOcr_ImgReferenced.md
user-guide_NonOcr_ImageEmbedded.md
user-guide_Ocr_NoImage.txt
user-guide_Ocr_ImageEmbedded.html
```

Referenced images may still appear in Docling-created subfolders next to the primary file; the **encoded basename** identifies the run.

---

<h2 id="docling-script" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. CLI script</h2>

Run from **repo root** (`second_brain`) — preferred:

```bash
./pdf_proc/docling/convert.sh \
  --src pdf_proc/docling/input_pdf/fridge-docs \
  --target-format md
```

Or call Python directly:

```bash
python3.12 pdf_proc/docling/scripts/convert_input_dir.py \
  --src pdf_proc/docling/input_pdf/fridge-docs \
  --target-format md
```

Full flag list: **`./pdf_proc/docling/convert.sh --help`** (comments in **`convert.sh`**).

| Flag | Default | Purpose |
|------|---------|---------|
| **`--src`** | (required) | PDF directory, **relative to repo root** |
| **`--target-format`** | (required) | **`md`**, **`html`**, or **`txt`** |
| **`--ocr`** | off | Set for **Ocr** tag (OCR on) |
| **`--image-export-mode`** | **`referenced`** | **`placeholder`** \| **`embedded`** \| **`referenced`** (md/html only) |
| **`--force`** | off | Reconvert even if output is newer than PDF |
| **`--project-root`** | auto | Override repo root detection |

**More examples:**

```bash
# Self-contained Markdown (embedded images)
./pdf_proc/docling/convert.sh \
  --src pdf_proc/docling/input_pdf/fridge-docs \
  --target-format md \
  --image-export-mode embedded

# HTML with external PNGs
./pdf_proc/docling/convert.sh \
  --src pdf_proc/docling/input_pdf/fridge-docs \
  --target-format html \
  --image-export-mode referenced

# Plain text, OCR on
./pdf_proc/docling/convert.sh \
  --src pdf_proc/docling/input_pdf/fridge-docs \
  --target-format txt \
  --ocr
```

**Venv behavior:** On each run, the script ensures **`pdf_proc/docling/.venv`** exists and runs **`pip install -r requirements.txt`** (fast when already satisfied). First Docling use still downloads model weights.

**Skip logic:** Without **`--force`**, a PDF is skipped when the encoded output file exists and is **newer than or equal to** the PDF mtime.

---

<h2 id="docling-manual" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Manual Docling invoke</h2>

Equivalent to one script iteration (after **`source pdf_proc/docling/.venv/bin/activate`**):

```bash
PDF="pdf_proc/docling/input_pdf/fridge-docs/kitchenaid_KRFF507HPS/user-guide.pdf"
DEST="pdf_proc/docling/output/md/fridge-docs/kitchenaid_KRFF507HPS"
OUT="$DEST/user-guide_NonOcr_ImgReferenced.md"
mkdir -p "$DEST"

docling convert "$PDF" \
  --from pdf --to md --no-ocr \
  --image-export-mode referenced \
  --output "$DEST" \
  --output-file "$OUT"
```

Self-contained HTML:

```bash
docling convert "$PDF" --from pdf --to html --no-ocr \
  --image-export-mode embedded \
  --output "$DEST" \
  --output-file "$DEST/user-guide_NonOcr_ImageEmbedded.html"
```

---

<h2 id="docling-after" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. After conversion</h2>

| Step | Action |
|------|--------|
| **Spot-check** | Open one output file per tag combination you care about. |
| **Inventory** | **`find pdf_proc/docling/output/md -name '*.md'`** (or **`html`**, **`txt`**) vs PDF count under **`--src`**. |
| **Re-run one variant** | Delete that encoded file (and any Docling sidecar folder) and rerun with the same flags, or use **`--force`**. |
| **Another variant** | Same PDF, different flags → **different filename** (e.g. add **`_Ocr_`** or **`ImageEmbedded`**); no separate output subdir needed. |

---

<h2 id="docling-troubleshoot" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. Troubleshooting</h2>

| Symptom | Likely cause | What to try |
|---------|----------------|-------------|
| **`docling: command not found`** | Venv missing | Run **`convert.sh`** once (creates **`.venv`**) |
| Very slow first run | Model download | Wait; optional **`HF_HOME=pdf_proc/docling/.cache/huggingface`** |
| Empty output on scans | No text layer | Rerun with **`--ocr`** (**Ocr** tag) |
| Huge **md/html** | **embedded** images | Use **`--image-export-mode referenced`** or **placeholder** |
| **`skip (up-to-date)`** but wrong content | Stale output | **`--force`** or delete the encoded file |
| First **`pip install`** very slow / **`docling-parse` compile fails** on macOS + Homebrew | C++ **`register`** vs **lcms2** headers | **`CXXFLAGS=-Wno-register CFLAGS=-Wno-register`** (set automatically in **`_docling_env.py`** on darwin) |
| **`exit -11` / SIGSEGV** during “Processing document …” | Native **`docling_parse`** stack (C++ PDF + layout models) on unsupported or fragile host combos | Try **Docling Serve Docker** on a Linux box, or a supported **arm64** Mac / Linux CI image; no reliable fix observed on this **macOS x86_64 + py3.12** host |
| **`Disabling PyTorch … >= 2.4`** + crash after layout download | **`transformers` 5.x** on macOS with **torch 2.2.x** only | **`requirements.txt`** pins **`transformers>=4.46,<5`**; reinstall venv deps |
| **`Failed to initialize NumPy`** / torch import crash | **NumPy 2.x** with **torch 2.2** wheels | **`numpy>=1.26,<2`** in **`requirements.txt`** |
| Docker **`exit 137`** on large PDFs | Container **OOM** (Docker Desktop RAM cap) | **Settings → Resources**: raise memory (e.g. **10–12 GB**), then **`convert_docker.sh --force`** for failed files only |

**References:** [Docling CLI](https://docling-project.github.io/docling/reference/cli/) · [Quickstart](https://docling-project.github.io/docling/getting_started/quickstart/)
