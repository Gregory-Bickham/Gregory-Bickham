# First Contact — maintenance and acceptance

This is a fictional creative identity. No actual classified affiliation is implied.

- Review the branch README on desktop and mobile in light and dark modes. Check image legibility and expandable dossiers; confirm reduced-motion behavior using browser preferences.
- Validation is offline and uses mocked public API responses. It does not establish live API availability or GitHub's SVG animation behavior.
- After merging, run Public signal telemetry from the Actions tab once, verify the generated summary and profile, and check the next daily refresh.
- Public repository API reads remain unauthenticated. The separate optional calendar uses a read-only ephemeral repository installation token. Both fail closed; no personal credentials, private repository access, visitor tracking or production infrastructure are used.
- Workflow write permissions apply to this repository only. Scheduled runs may be delayed or disabled by GitHub. No force pushes.
- Avatar changes, GitHub Pages and interactive games remain outside PR #2. Terrain, constellation and primary language panels use the same filtered public repository snapshot. After merge, dispatch the refresh to replace the new panels' explicit pending placeholders.
- Animation sequences are finite, honor reduced-motion preferences, and have text alternatives. GitHub rendering remains subject to its image proxy and browser behavior.

## Anonymized contribution feasibility (investigation only)

GitHub supports opt-in public visibility of anonymized private contributions. Official docs: https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/manage-visibility-settings-for-private-contributions-and-achievements and https://docs.github.com/en/graphql/reference/users . The GraphQL contribution calendar and restricted contribution count are distinct from the existing authored-commit metric. No private repository access, new credentials, visibility changes, or private aggregates are implemented here. A future increment must obtain explicit owner approval for disclosure, verify a minimal-access source against a logged-out/public view, label the metric and time window, and avoid storing any private names, commits, code, dates beyond the approved public granularity, or raw responses. Do not use a broad repo-scoped token. A revocation must remove generated aggregates and explain that public Git history can retain previously published values.

## PR #3: public profile calendar mirror (disabled by default)

- Distinct metric: 364 complete calendar days ending yesterday UTC, using contribution counts returned to a repository-limited API viewer; the owner must verify equivalence with the signed-out profile before enabling publication. It is not private-only, cannot be subtracted from authored-commit statistics, and may include profile repository activity.
- Source: documented GitHub GraphQL contributionCalendar, requesting only dates, daily counts and total. The earlier anonymous HTML source failed compatibility and is retired from production and required checks; its parser remains covered by regression tests for diagnostic use only. The read-only compatibility probe exercises the production API and SVG rendering without publishing. No personal token, cookies, third-party telemetry, private repository permissions or raw response files. Exact date coverage and matching sum required. Unexpected source errors replace the current mirror with an unavailable panel.
- Activation: only after owner approves republication of public calendar counts and verifies the signed-out GitHub profile. If desired, enable Private contributions on the profile. In this repository only, Settings > Secrets and variables > Actions > Variables, create FIRST_CONTACT_PUBLIC_CALENDAR with value true. Run Public signal telemetry on main. Compare displayed counts against the native public calendar for the matching window. If the read-only probe fails, do not enable the variable until corrected.
- Revocation: delete the variable or change it to false, optionally turn off native private contribution sharing, and dispatch refresh. The current mirror is overwritten; old public Git commits, caches and clones may retain published counts. Avoid publishing if that retention is unacceptable. No history rewriting is automatic.
- The calendar job receives only the ephemeral read-only token of this public profile repository. The separate write-permitted publishing job never queries the calendar API; it transfers only the two derived assets through a same-run artifact retained for one day. No raw responses or credentials are transferred. Public-only repository metrics remain independent. No changes to account profile settings are made by this repository.

## PR #4 operating system

See [SITE.md](SITE.md) for the allowlisted static build, browser checks, owner-controlled Pages configuration and deployment boundaries. Existing telemetry remains unchanged.

## PR #5 spacecraft and navigation

See [SITE.md](SITE.md). The static build adds a validated public repository constellation data file and local navigation script. Existing refresh, private-aggregate opt-in, Pages deployment permissions and publication boundaries remain unchanged. No new API access or runtime dependencies.

## PR #6 flight simulator

See [SITE.md](SITE.md). The allowlisted site now includes two local flight scripts. Core tests run with Node's built-in test runner; browser tests exercise the game on loopback only. No additional credentials, infrastructure, telemetry access or runtime services.

## PR #7 BLACK VAULT

See [SITE.md](SITE.md). Two allowlisted local scripts implement the public puzzle state and interface. Node core tests and disposable loopback browser checks cover progression, hidden commands and discovery persistence. The archive is not a real security boundary. No new credentials, APIs, infrastructure or tracking.

## Final audit and maintenance

See [CONTINUITY.md](CONTINUITY.md) for the accepted baseline, owner-controlled gates, cost assumptions and residual limits. The Legacy Input Protocol becomes discoverable after the first recovered transmission; the button panel provides equivalent touch input without revealing the sequence. The final audit adds static asset and CSP checks, report size/symlink validation, bounded local storage decoding, navigation/skip focus, and tablet sizing. All core game/archive tests now run in the Pages build as well as read-only CI. No new external dependencies or hosted operations. The audit does not claim exhaustive security or accessibility certification.
