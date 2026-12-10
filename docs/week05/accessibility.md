# Week 5 accessibility and responsive evidence

The production `/sales` page scored **100/100 for accessibility** in Lighthouse
13.8.0 using Headless Chromium 159. The audit reported zero failed applicable
automated checks. Lighthouse also lists manual checks; those still need human
review and are not guaranteed by the automated score.

The page was checked at 375 px, 768 px, and 1280 px. At each width,
`document.documentElement.scrollWidth` and `document.body.scrollWidth` stayed
within `window.innerWidth`, so the page itself did not scroll horizontally. The
sales table scrolls within its own keyboard-focusable region on narrow screens.

## Screenshots

- [Sales page at 375 px](./screenshots/sales-375.png)
- [Sales page at 768 px](./screenshots/sales-768.png)
- [Sales page at 1280 px](./screenshots/sales-1280.png)
- [Lighthouse accessibility score](./screenshots/lighthouse-accessibility.png)

The Lighthouse report was run against the local production build with Chrome
headless and only the accessibility category selected.
