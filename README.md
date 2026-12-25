# fishtankcoach.com

Website for Fish Tank Coach, hosted on GitHub Pages.

- Edit pages in `src/` (guides in `src/guides/<slug>.html`), then run `python3 tools/build.py` from the repo root and commit the generated HTML.
- New guides appear automatically on the home page (first three by `order`), the guides index and `sitemap.xml`.
- No forms or personal data: the site links to @fishtankcoach on TikTok, Instagram and YouTube instead.
- Visits and clicks are counted with GoatCounter (no cookies), set by `GOATCOUNTER` in `tools/build.py`. At launch, fill in `APP_STORE_ID`, `APPLE_PROVIDER_TOKEN` and `PLAY_PACKAGE` there and rebuild: App Store and Google Play buttons then appear with campaign and UTM tags and click counting.
- Don't use an acronym or short form without explaining it first on the same page: "2 ppm (parts per million)", "reverse osmosis (RO) water", "pH (acid or alkaline)". People land on any page first, so each one explains its own.
