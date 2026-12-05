# Verify the native header across widths and on scroll

1. Identify the actual desktop-to-compact transition in the host CSS and the other breakpoints that change logo, type, or action widths. Reproduce the issue on the integrated preview and record the browser's CSS viewport width. A screenshot's pixel width includes browser chrome and may be scaled.
2. Keep the desktop navigation on one row. Give the navigation and action groups room for their intrinsic widths, including the widest guest label. Allow the gaps or logo to give up space with readable minimums. If the controls still cannot fit, switch to the existing compact menu earlier. Use scoped rules in the host adapter for native header markup. Fix component-owned layout in the shared component package.
3. Run the probe using the target project's Playwright installation. Pass JSON containing the header selector and one relative selector per intended row or group. Target the visible controls, including the logo and menu toggle. Use sibling control boxes, since a parent and its child are expected to overlap. Add the host's observed breakpoint widths.

```sh
node <skill-dir>/scripts/check-header-fit.cjs <preview-url> <config.json>
```

```json
{
  "header": "[data-site-header]",
  "ready": "[data-site-header] [data-account]",
  "groups": [
    ":scope [data-main-nav] > li > a",
    ":scope [data-header-actions] > :is(a, button)",
    ":scope [data-logo]"
  ],
  "breakpoints": [600, 768, 1200],
  "scroll": { "mode": "sticky" }
}
```

The probe checks control bounds, overlaps, wrapped rows, and horizontal page overflow at common widths, at breakpoint ±1 px, and in 4 px steps around each supplied breakpoint. It exits with a failure listing the offending widths. To test the signed-in state, call the exported `checkHeaderFit(page, config)` from the host's existing browser test after setting up its sample guest session. Run it on the homepage, results, and a property page wherever the native header is shared.

4. For a sticky or fixed header, enable `scroll`. The probe checks its rendered position and whether actions are clipped or covered after scrolling down, reversing direction, and returning to the top. It runs at phone, tablet, and desktop widths and immediately around each supplied breakpoint. Add the reported failing width to `scroll.widths` to target it. Set `top` for an intentional fixed offset, `initialTop` if a banner precedes the header at page load, and `pinnedAfter` if the header begins pinning later. For a header designed to hide on scroll down and reappear on scroll up, use `mode: "reveal"`. A fully hidden header is allowed on the way down. A visible strip with inaccessible actions fails. Adjust `offsets` to sample around the host's scroll threshold, and `settleMs` to match its animation. Omit `scroll` for a header that scrolls with the page.
5. If the header clips, inspect its computed `position`, inset, transform, and overflow ancestors before and after the scroll threshold. Prefer one in-flow sticky wrapper when the header should remain visible. Keep the host-specific wrapper rules in the adapter and measure its rendered bottom for the embedded map, search toolbar, and property calendar. If the host uses a fixed header, preserve its flow space and calculate hiding from its actual height. At the tightest widths, open the native menu and account drawer after scrolling, then verify the results toolbar and calendar remain reachable. Run the probe in preview CI when the host lets you automate its deployment.
