# Data boundary

Git stores code, non-secret configuration, and links to licensed test sources. Keep production documents, labels, OCR outputs, and checkpoints in approved private encrypted storage, never in Git (including private Git repositories) or public notebook services. Ignore rules are a convenience, not a security control. Before committing, review `git diff --cached --stat` and `git diff --cached`.

Historical pages from one source document stay in one smoke-test group. Confirm the PDF page index, crop, headers, and reading order against its reference before scoring. Credit the Tamil Virtual Academy scan and Tamil Wikisource contributors separately. Keep attributions and license terms with any reused text. Published manifests should contain links, not copies. Synthetic pages and historical print cannot validate invoice or form accuracy.

For an actual benchmark, record the source, permitted use/license, category, source group, split, and reference revision. Keep source groups out of multiple splits. Use adjudicated labels and a fixed private test set; report clean invoices, forms, and handwriting/degraded scans separately. Do not fine-tune until the baseline error analysis shows a repeatable gap.
