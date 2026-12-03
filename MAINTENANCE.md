# First Contact — maintenance and acceptance

This is a fictional creative identity. No actual classified affiliation is implied.

- Review the branch README on desktop and mobile in light and dark modes. Check image legibility and expandable dossiers; confirm reduced-motion behavior using browser preferences.
- Validation is offline and uses mocked public API responses. It does not establish live API availability or GitHub's SVG animation behavior.
- After merging, run Public signal telemetry from the Actions tab once, verify the generated summary and profile, and check the next daily refresh.
- API reads are unauthenticated and fail closed on rate limits or unexpected results. No private contribution data, tokens, visitor tracking, external scripts or production infrastructure are used.
- Workflow write permissions apply to this repository only. Scheduled runs may be delayed or disabled by GitHub. No force pushes.
- Avatar changes, GitHub Pages and interactive games remain outside PR #2. Terrain, constellation and primary language panels use the same filtered public repository snapshot. After merge, dispatch the refresh to replace the new panels' explicit pending placeholders.
- Animation sequences are finite, honor reduced-motion preferences, and have text alternatives. GitHub rendering remains subject to its image proxy and browser behavior.

## Anonymized contribution feasibility (investigation only)

GitHub supports opt-in public visibility of anonymized private contributions. Official docs: https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/manage-visibility-settings-for-private-contributions-and-achievements and https://docs.github.com/en/graphql/reference/users . The GraphQL contribution calendar and restricted contribution count are distinct from the existing authored-commit metric. No private repository access, new credentials, visibility changes, or private aggregates are implemented here. A future increment must obtain explicit owner approval for disclosure, verify a minimal-access source against a logged-out/public view, label the metric and time window, and avoid storing any private names, commits, code, dates beyond the approved public granularity, or raw responses. Do not use a broad repo-scoped token. A revocation must remove generated aggregates and explain that public Git history can retain previously published values.

## PR #3: public profile calendar mirror (disabled by default)

- Distinct metric: 364 complete calendar days ending yesterday UTC, including only the contribution counts exposed to signed-out visitors by GitHub. It is not private-only, cannot be subtracted from authored-commit statistics, and may include profile repository activity.
- Source: first-party public HTML calendar fragment (not a documented stable API). No authentication, cookies, third-party service, private repository permissions, or raw response files. Read-only compatibility probe prints only success/failure. Exact counts required for every day; no inference from color or fabricated zero values. Unexpected source errors replace the current mirror with an unavailable panel.
- Activation: only after owner approves republication of public calendar counts and verifies the signed-out GitHub profile. If desired, enable Private contributions on the profile. In this repository only, Settings > Secrets and variables > Actions > Variables, create FIRST_CONTACT_PUBLIC_CALENDAR with value true. Run Public signal telemetry on main. Compare displayed counts against the native public calendar for the matching window. If the read-only probe fails, do not enable the variable until corrected.
- Revocation: delete the variable or change it to false, optionally turn off native private contribution sharing, and dispatch refresh. The current mirror is overwritten; old public Git commits, caches and clones may retain published counts. Avoid publishing if that retention is unacceptable. No history rewriting is automatic.
- Public-only repository metrics and workflows remain independent; the new refresh step uses no credential and writes only two named output files. No changes to account profile settings are made by this repository.
