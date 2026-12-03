# Processed Text: {{SUBJECT}} ({{LEVEL}})

Plain-text mirrors of `Direct_Resources/` for search, grepping, and LLM use.

## Rules

- **Generated only.** Do not hand-edit a `.txt` file. If the source changes,
  regenerate the mirror.
- Mirror the relative path:
  `Direct_Resources/<subfolder>/<name>.pdf` → `Processed_Text/<subfolder>/<name>.txt`.
- One `.txt` per source file. Do not concatenate a folder into one blob.
- Preserve the original basename (including spaces and brackets).
- If a file has no extractable text, write one line:
  `Visual material: <description> (<basename>). No machine-readable text — analyse the image file directly.`
- Do not create empty `.txt` files for link-only shares. Put the link in
  `Direct_Resources/WebResources.txt`.

## Parse commands

| Type | Command |
|:--|:--|
| PDF | `pdftotext -layout "in.pdf" "out.txt"` |
| Scanned PDF | `pdftoppm -png -r 200 "in.pdf" /tmp/page` then `tesseract` |
| DOCX | Python `docx`: paragraphs + tables |
| PPTX | `unzip -p file.pptx 'ppt/slides/slide*.xml'` then extract `<a:t>` |
| XLSX | `openpyxl` or `pandas` |
| Image | `tesseract "in.jpg" "out" -l eng` |

## Verify

- File is non-zero bytes.
- Content is real, not just page headers.
- Spot-check one file per subject.
- Record parse failures in the sync report.

Full algorithm: `../../UPDATE_RESOURCES.md`.
