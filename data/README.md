# Dataset and access

The [manifest](manifest.csv) lists all nine development pairs. Each row represents an event. The reference file uses the prefix `pre_` and the edited query uses `post_`. The shared integer is a provisional pair identifier. It does not establish provenance or publication order. Blank semantic labels are unannotated.

## Data handling

- The repository includes filenames and numerical results. Raw images, source URLs, candidate thumbnails and identity mappings remain outside Git. Publication permission has not been documented.
- Before running an image experiment, confirm permission for the intended processing and redact identifying content on a working copy. Stripping metadata does not remove faces or visible text. Do not upload sensitive images or identifiers to search services.
- For an authorized rerun, place 18 JPEG files in `data/private/` following the manifest. This directory is ignored by Git. Keep any source URL mapping separately under access controls.
- Keep all derivatives of the same source in one split. These nine pairs have already informed development. Reserve different source families for testing.
- The local control indexes the references. The online pilot uses post-derived phrases and freezes the ranking for each round before opening the corresponding references. A failed request is distinct from a completed search with no match.

Third-party papers and image rights remain with their respective owners. See the bibliography for source links. Access to this repository does not grant redistribution rights for the underlying data.
