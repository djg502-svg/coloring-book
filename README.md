# Coloring Book

A toddler coloring app for iPad: pick one of 15 colors (plus white to rub a color out), then tap any part of a picture to fill it. It has 34 pages on three shelves (Unicorns, Mermaids, Halloween), undo, and a hold-to-start-over button. Coloring is remembered on the device for each page.

**My pages:** press and hold the + card, then tap "Choose picture" to add any coloring sheet saved on the iPad. It's turned into black outlines on white. Added pages stay on that iPad only (IndexedDB) and are never uploaded or put in this repo. Hold an added page to remove it.

- `index.html` is the app source.
- `art/pages.json` lists the built-in pages; `art/svg/` holds the original clip art, and `art/Gemini Art/` holds the mermaid pages (line-art images, listed with `src`).
- `python3 tools/make_pages.py [id ...]` turns the drawings into outline pages in `docs/pages/` and thumbnails in `docs/thumbs/`. It needs `rsvg-convert` and ImageMagick.
- `python3 build.py` builds the offline Home Screen web app into `docs/`, which GitHub Pages serves.

Tap-to-fill splits each page into fill areas when it opens. Lines are fattened a little first, so small gaps in a drawing don't let one tap spill into the next part.

## Art

The three mermaid scenes were made with Gemini and supplied by the owner. The unicorn and Halloween drawings come from [Openclipart](https://openclipart.org), released into the public domain under CC0. The number in each file name is its Openclipart id (`https://openclipart.org/detail/<id>`). Colored clip art was turned into outlines by `make_pages.py`.
