# First Contact OS / PR #8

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

Confirm desktop/mobile layout, introduction or reduced-motion bypass, module navigation, archive details, predefined terminal commands, malicious-looking input as plain text, missing snapshot fallback and accessible text reports. Browser CI runs only on a disposable loopback server. Production Pages publication and visual review are owner acceptance gates. Final audit acceptance follows PR #8 publication.

## Immersive language standard

Public-facing labels, dossiers, commands and artwork use consistent in-universe terminology. A discreet science-fiction experience label remains in the profile and site footer. Technical documentation retains the simulation, privacy, security and deployment boundaries. Preserve accurate metric definitions, unavailable-data states, accessible labels and public repository identification; do not imply real authentication or request credentials.

## Interactive spacecraft and star maps

The Craft systems module renders a local three-dimensional polygon mesh using Canvas 2D perspective projection and depth sorting, with drag rotation, labeled rotation/tilt/zoom controls, reset and four selectable fictional components. No WebGL, external libraries, real technical specifications or physical simulation are required. The static craft diagram remains available when JavaScript or Canvas is unavailable. The interactive view is manually controlled, with no automatic motion.

Star navigation provides two separate simulated sectors: fictional celestial destinations and a public repository constellation. The build derives `repositories.json` exclusively from the already-published public-only intelligence report; malformed, duplicate, missing or inconsistent records fail closed. Repository names are validated and links use the fixed public profile owner. The display shows at most 20 public repositories, with the complete published text report still available. Coordinates, course plotting and scanning are fictional, with no network navigation or real sensor data. Selectable destination controls provide a keyboard equivalent to clicking map nodes. The site uses no new remote runtime resources or private repository permissions.

Browser acceptance: rotate and zoom the craft, select each component, inspect a celestial destination, plot a course, scan, switch to the public constellation and verify the repository links. Check desktop and mobile sizing, reduced-motion behavior and the static fallback. No additional owner configuration is necessary: the already-enabled Pages workflow publishes trusted main after merge.

## Operation: Abduction

Flight simulator is a local Canvas arcade experience, launched through module 07 or the predefined terminal command `abduct`. Arrow keys/WASD, Space and P operate the focused game canvas. Labeled hold controls support pointer and keyboard input. Start, pause/resume, restart and debriefing controls remain accessible outside the canvas. Mission time pauses when the module is hidden, the window loses focus or the document becomes hidden. Three repeating environments, progressively harder patrols and defense hazards, a finite 30-sector progression, rechargeable beam energy, combos and bonus drones are deterministic in the pure flight core. Sound is off by default and uses only short synthesized tones after explicit opt-in. No network calls, dependencies, external media, remote leaderboards or analytics. A single bounded numeric high score is stored under `first-contact-abduction-high-v1` on the device; it can be cleared and unavailable storage gracefully falls back to session memory. Canvas gameplay is inherently visual; status and controls have text alternatives, not a full nonvisual equivalent. No automatic animation outside an active mission. Verify the active game, controls, visual appearance and local record behavior after owner-controlled merge. Existing deployment and telemetry boundaries remain unchanged.

## Project BLACK VAULT

A hidden, publicly shipped puzzle module connects the profile's existing transmissions, terminal intercepts, the original 26-character G-series line-mark alphabet and a Star Navigation clue. Four sequential puzzles unlock interconnected dossiers and five clearance ranks; three separate discovery achievements reward terminal, sector and legacy-key-sequence exploration. The module is not listed in the ordinary navigation menu. Keyboard and form controls provide equivalent access to the glyph reference and puzzles; the terminal is an accessible alternative to the legacy key sequence. The sequence is ignored while typing, interacting with controls or operating the flight simulator. All puzzle answers and content are public client-side game data; clearance is not authentication or authorization and must never protect sensitive information. Only the version, known solved-puzzle identifiers and known discovery identifiers persist under the dedicated `first-contact-black-vault-v1` localStorage key. Invalid progress is normalized, denied storage falls back to session memory and a confirmed reset clears only this key. No answers entered by visitors, credentials, private metadata, network calls or new runtime dependencies are collected. Existing telemetry and Pages boundaries remain unchanged. Browser CI covers entry, full progression, clues, glyph accessibility, persistence, reset, input isolation and unavailable storage; owner visual acceptance follows deployment.

## Final audit and maintenance

See [CONTINUITY.md](CONTINUITY.md) for the accepted baseline, owner-controlled gates, cost assumptions and residual limits. The Legacy Input Protocol becomes discoverable after the first recovered transmission; the button panel provides equivalent touch input without revealing the sequence. The final audit adds static asset and CSP checks, report size/symlink validation, bounded local storage decoding, navigation/skip focus, and tablet sizing. All core game/archive tests now run in the Pages build as well as read-only CI. No new external dependencies or hosted operations. The audit does not claim exhaustive security or accessibility certification.
