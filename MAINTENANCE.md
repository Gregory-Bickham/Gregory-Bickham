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
