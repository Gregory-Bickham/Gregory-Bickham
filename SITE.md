# First Contact OS / PR #4

Static fictional command interface. No authentication, actual clearance, remote shell, analytics, cookies, external runtime dependencies or private repository access. Only predefined local terminal commands; no evaluation of user-entered code. The local motion toggle selects generated static SVGs as well as disabling CSS animation. Native reduced-motion settings take priority.

## Local preview

From the repository root:

```
python3 -m unittest discover -s tests -v
python3 -m scripts.build_site .first-contact-preview
python3 -m http.server 8765 --bind 127.0.0.1 --directory .first-contact-preview
```

Open http://127.0.0.1:8765/ . Stop the server with Ctrl+C and remove the preview directory afterward. The output directory must not already exist. The build copies only an explicit allowlist of already-public assets and derives a numeric snapshot from published text summaries. Disabled or malformed summaries never become invented numeric values. All dates and metrics remain distinct.

## Owner-controlled publication

After PR acceptance, open repository Settings > Pages and select GitHub Actions as the publishing source. Create repository Actions variable FIRST_CONTACT_PAGES=true only when ready to publish. Run Deploy First Contact OS on main. The user repository is not named username.github.io, so the expected project URL is https://gregory-bickham.github.io/Gregory-Bickham/ . Verify the actual deployment URL and HTTPS from the Actions environment. Update the profile README link only after live deployment is verified.

The deployment workflow is gated by the variable and restricted to this repository/main. It builds from trusted main, never consumes upstream workflow artifacts, and responds to successful Public signal telemetry runs as well as pushes and manual dispatch. Its deployment job alone has Pages and OIDC write permissions; the build job is contents-read only. Existing telemetry workflows and files are unchanged. GitHub Pages publication is public, including already-approved aggregate calendar graphics; disable the profile calendar and refresh before publishing if that disclosure is no longer desired. Disabling FIRST_CONTACT_PAGES prevents new deployments but does not remove existing Pages content; unpublish in Pages settings if necessary.

## Acceptance

Confirm desktop/mobile layout, introduction or reduced-motion bypass, module navigation, archive details, predefined terminal commands, malicious-looking input as plain text, missing snapshot fallback and accessible text reports. Browser CI runs only on a disposable loopback server. Production Pages publication and visual review are owner acceptance gates. PR #5 interactive star maps/craft manipulation, PR #6 mini-game and PR #7 expanded archives are not part of this increment.
