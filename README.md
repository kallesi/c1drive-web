# C1Drive dealership site

Commercial product demonstration for independent used car dealerships. The site uses the static files under `docs/`. English is at the root, Finnish at `fi.html` and Dutch at `nl.html`. Use the globe menu to keep the current section when switching language.

## Preview

[View the full page](previews/full.jpg)

![C1Drive on desktop](previews/desktop.jpg)

| English | Suomi | Nederlands |
| --- | --- | --- |
| ![English on mobile](previews/en.jpg) | ![Suomi](previews/fi.jpg) | ![Nederlands](previews/nl.jpg) |

[Download the site](https://github.com/kallesi/c1drive-web/archive/refs/heads/main.zip), extract the archive and open `docs/index.html`.

## Maintenance

Edit the language copy in `translations.py`, or the HTML template in `build.py`. Run `python3 build.py` and commit the regenerated pages. Styles and behaviour live in `docs/site.css` and `docs/site.js`. Preview with `python3 -m http.server 8080 --directory docs`.

For project checks install Python Playwright and Chromium, then run `python3 test_site.py`. The tests use a temporary localhost web server.

## Hosting

Use GitHub Pages with **Deploy from a branch**, **main** and **/docs**. All asset references are relative. No backend, external analytics or cookie storage is used by this project. The quote form prepares a mail draft for the visitor to review and send. GitHub hosts the pages and processes requests according to its privacy terms.

## Credits and commercial review

[View the stock and C1Drive screens side by side](previews/comparison.jpg)

The stock radio is an original illustration of a generic aftermarket interface. It does not represent a particular vendor. Select Stock on the first screen and enlarge it to compare with the current C1Drive preview.

The cabin, car and supplier packing illustrations were generated for this site. The Controls, Display and My car previews are from 2.7.0. The [2.5.0 launcher](https://github.com/kallesi/c1drive/releases/tag/v2.5.0) previews cover Light, Dark and Wide, including the three assignable shortcuts. The driving and orbit GIFs use the 2.5.0 dock with the optional primary shortcut hidden. GPS shows a suggested cruising gear. Directional shift arrows appear only with speed and RPM from diagnostics or the simulator. The dealer website option is included in the email draft only when selected. The GIFs combine Android emulator dashboards with the native Kotlin projection and rasterizer at 25 fps. Trip and OBD2 readings are simulated. The diagnostic preview is at #diagnostics. The C1 is adapted from [3DDomino’s Citroen C1](https://sketchfab.com/3d-models/citroen-c1-334053c217c749c2ab12f664050c9435) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with new materials and trim. See the [launcher credits](https://github.com/kallesi/c1drive/blob/main/ATTRIBUTION.md). The homepage opens on Light. Showroom displays the GPS-free road scene from a preview build. Light, Dark and Wide support all nine paint colours. Only the Dark tab uses a dark dashboard. The Light and Dark dashboards, Wide, Controls and the live readings are captured from 2.5.0 with simulated inputs. History and fault codes use the 2.4.3 layout. The handbook dialog remains a 2.3.1 light design preview. The filenames in media.json map these previews to the matching launcher and dealer assets. Other layouts are captured in blue. Market figures use Eurostat road_eqs_carage (2025), age group Y10-20 divided by TOTAL. The calculator estimates contribution per order using illustrative amounts excluding VAT. Each block of five supported cars costs €80 and remaining cars cost €19 each. Optional 3D (€20) and diagnostics with handbook (€30) apply per selected car. The diagnostics add-on includes handbook integration. The result deducts software, radio and fitting costs from the extra revenue. Before commercial rollout, confirm rights to product branding and assets, local business disclosures and compatibility with each head unit. See LICENSE and the bundled Manrope licence.

## Automatic media updates

On page load, the site checks the [launcher demo index](https://raw.githubusercontent.com/kallesi/c1drive/demo-media/demo.json). The launcher workflow updates it on pushes to main that change media in `docs/screenshots/`. Keep the same filenames. The browser only requests changed previews, pinned to the indexed commit, and displays them once decoded. GitHub caching can delay updates by a few minutes. The bundled copy stays visible if a request fails.

`media.json` maps each bundled preview to its source filename and SHA-256 at capture time. Refresh the corresponding hash when replacing a local fallback. New screens need a matching entry and UI control. The workflow publishes existing screenshots and GIFs. It does not record an APK.

## Package selector

The selector uses four captures of the 2.6.0 dashboard with simulated data. The basic and 3D configurations each have a separate diagnostics preview. The quantity and selected features set the margin calculator inputs and prefill the editable enquiry. The email draft includes the selected software price and number of cars. Local assumptions about the dealer’s revenue, hardware costs and labour stay out of the draft. The compatibility check confirms availability before ordering.
