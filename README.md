# KJ Design Portfolio

The public website of **Kamden Johnson, KJ Design**: a Virtual Design and Construction student at Brigham Young University–Idaho. Live site: https://kamsisll.github.io/kj-design-portfolio/

This repository contains only what is published.

| Path | What it is |
|---|---|
| `site/` | The website (HTML, CSS, JavaScript, images, fonts, résumé PDF). **The only folder that is published.** |
| `tools/check_site.py` | The release check that runs before every deployment |
| `.github/workflows/deploy.yml` | Validates the site, then deploys it to GitHub Pages. A failed check stops the deployment. |
| `CHANGELOG.md` | Release notes |

Releases are tagged (`V1.0`, `V1.1`, …). To roll back, run the **Validate and deploy** workflow manually and enter an earlier tag.

© Kamden Johnson. All rights reserved. The drawings, models, renderings, text and résumé are my own work and are not licensed for reuse. Fonts (DM Sans, Baskervville) are used under the SIL Open Font License; the licenses are in `site/fonts/`. Third-party sources cited on the Design Research page are credited and linked, not reproduced.
