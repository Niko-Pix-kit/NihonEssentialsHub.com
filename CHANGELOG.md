# Changelog

## 1.0.13 - 2026-12-19

- Applications are listed newest first in every language: Wakaru (added 2026-12-18) now leads
  the carousel, followed by Scribosaurus, Pix Moments and Pix Graph.
- Every application card must carry its `publishedAt` date; a card without one stops the build
  instead of being listed last.

## 1.0.12 - 2026-12-19

- The Wakaru card shows the app's feature graphic with its final badge: « Designed with the
  expertise of a PhD scientist » (French « Conçu avec l’expertise d’un docteur en sciences »,
  Japanese 「理学博士の知見を活かして開発」), in English for every language but French and
  Japanese.

## 1.0.11 - 2026-12-18

- The Wakaru card shows the app's corrected Google Play feature graphic: « Developed with a
  doctor of science » (French « Conçue avec un docteur en sciences », Japanese
  「博士と協力して開発」), in English for every language but French and Japanese.
- Catalog card images are addressed by their content (`?v=` and the start of their SHA-256),
  so a replaced image is never shown from a browser's cache under its old address.

## 1.0.10 - 2026-12-18

- Every carousel (products, applications, books) shows each slide for three seconds instead of
  one: `AUTOPLAY_INTERVAL_MS` in `scripts/catalog.py` sets `data-carousel-autoplay`, and the
  script's own fallback is also 3000 ms.
- App cards show each app's current Google Play feature graphic in the page's language, taken
  from the apps' store assets: Pix-Moments (new graphic with its subtitle) and Scribosaurus in
  all 19 languages, Wakaru in English, French and Japanese, Pix-Graph in English only (the app
  has no translated graphic). Other languages show the English graphic.
- One table-driven test checks the graphic of every app card in every site language.

## 1.0.9 - 2026-12-18

- The Wakaru card names Dropbox and Google Drive equally in all 19 languages: daily, weekly or
  monthly reports are saved to Dropbox or Google Drive, so parents follow their child's
  progress from their computer or phone. It no longer says the reports sync automatically to a
  Dropbox folder.

## 1.0.8 - 2026-12-18

- The Wakaru card links to its Google Play listing
  (`https://play.google.com/store/apps/details?id=com.pixkit.wakaru`) with Google's official
  « Get it on Google Play » badge in the page's language, and keeps a « Privacy policy » link
  to its policy on pix-kit.com in that language, beside the badge.
- Its description, in all 19 languages, says that parents follow their child's progress with
  daily, weekly and monthly reports synced automatically to a Dropbox folder of their choice.
- Cards accept `linkKind: store`, shown as the Google Play badge, and an optional `privacyUrl`
  that adds a privacy policy link; an invalid `privacyUrl` fails the build. The 19 badges are
  in `assets/catalog/badges/google-play/`, checked against `data/catalog/google-play-badges.json`.

## 1.0.7 - 2026-12-18

- The applications carousel shows Wakaru, Pix-kit's app that teaches the Japanese primary
  school curriculum, in all 19 languages: its Google Play feature graphic (French and Japanese
  versions on those pages), a description that mentions the kind corrections written on the
  phone by Gemini Nano, and its languages (English, French, Japanese). Wakaru is not on Google
  Play yet, so its card links to its privacy policy on pix-kit.com in the page's language, under
  a « Privacy policy » label, instead of « Discover ».
- Cards accept `linkKind: privacy`; any other unknown link kind is rejected at build time.

## 1.0.6 - 2026-12-18

- The Scribosaurus card of the applications carousel shows the app's current Google Play
  feature graphic (« No more layout headaches ») in the page's language: one image per site
  language under `assets/catalog/applications/scribosaurus/`, English in
  `assets/catalog/applications/scribosaurus.webp`, replacing the former dark graphic.
- Its description says, in all 19 languages, that a book can be protected with a password,
  free since Scribosaurus 1.0.61, with the wording of pix-kit.com.
- A test checks that every site language shows its own Scribosaurus graphic.

## 1.0.5 - 2026-12-16

- The author page no longer says the Arkarys saga has four volumes available: in all 19
  languages it now says Book 1 is out in seven languages and the next volumes, for four in
  all, are being written (page text and search description).
- Remove the "All volumes" link under each edition, which only led back to Book 1 on Amazon.
- `BookSeries` structured data now counts one published volume.

## 1.0.4 - 2026-12-14

- Add an author page for Nicolas Loffredo at `/nicolas-loffredo/` in all 19 site languages:
  portrait, his own biography (English, French, German, Italian, Japanese, Spanish and
  Brazilian Portuguese; Portuguese uses the Brazilian text, other languages show the English
  text marked as English), a link to his Amazon author page, and Book 1 of The Arkarys Anomaly
  in its seven editions with links to Amazon and to every volume.
- Describe the page for search engines with `ProfilePage`, `Person`, `BookSeries` and seven
  `Book` entries, a `profile` Open Graph type and the portrait as share image.
- Point the "Our authors" navigation entry and the author's name on the home page to the new
  page, and list its 19 addresses in the sitemap.
- Cover the page with tests for every locale: copy completeness, title, canonical and
  alternate links, structured data, language marking of the biography, sitemap and links.
- Limit the GitHub workflow to building and publishing the pages on `main`: tests and lint run
  only locally before a push, never on GitHub, and no run starts for work branches.

## 1.0.3 - 2026-12-14

- New author portrait on the about and team pages (`assets/people/author.webp` and
  `author-360.webp`): a head-and-shoulders studio photo without retouching, same sizes.
- The seven editions of *The Arkarys Anomaly – Volume 1* in the book carousel show the redrawn
  covers: sober lettering and a line emblem, cut from the books' cover wraps at trim size.
- `VERSION` now follows the release numbers.
