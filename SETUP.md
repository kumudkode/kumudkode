# K / KODE — GitHub profile installation

This package is a monochrome, project-first profile redesign. It uses original dependency-free web implementations inspired by Vengeance UI's public examples and the supplied curved TOC screenshot, not copied TSX components. No name, employer, education, location, email or LinkedIn profile is included in the authored profile content. Public contribution repository names can include organization names because they identify where work occurred.

## Install

1. Back up your current public `kumudkode/kumudkode` repository, particularly its existing README, assets and workflows. Copy this package's README.md, assets/, scripts/, .github/workflows/profile-activity.yml and docs/ into the root. Do not overwrite unrelated work. Disable any old workflow that rewrites the same README or data files. The old Pac-Man graph and quote widget are no longer used.
2. Commit and push. Under Actions, select **Refresh public profile activity** → Run workflow. It uses the built-in repository token and runs daily; no ChatGPT connection or personal token is normally needed. If public search returns permission errors, add an optional read-only GitHub token as the repository Actions secret `PROFILE_READ_TOKEN`, with only public access needed. Never paste a token into the README or script. Allow the workflow contents-write permission for its generated commits; protected branches can prevent pushes.
3. Under Settings → Pages, select Deploy from a branch, the default branch, and `/docs`. The expected URL is https://kumudkode.github.io/kumudkode/. **Important:** pushes by the built-in Actions token do not trigger a branch-based Pages build. The live Pages data may require a normal push or a Pages Actions deployment workflow; see the optional deployment workflow below. GitHub README updates immediately when the workflow commits.
4. Preview locally: `python -m http.server 8000` from package root, then visit http://localhost:8000/docs/. The site reads its local activity.json. Initial counts are blank until a successful refresh.

## Data scope

- Rolling 365 days, public, GitHub-indexed authored commits on default branches and PRs authored in that period; merged/open/closed statuses as of refresh. Repositories touched = union of those with matching commits or PRs. Merged is a subset of authored PRs, not a separate count of PRs merged by the user.
- Repo table includes all matching repositories within API search limits; recent PR detail shows 20 links, with a link to the full public search. No private activity or PR titles, commit messages, emails, or bodies are copied. Counts are not time spent or lines of code.
- Language percentages use GitHub's repository language-byte endpoint for the four featured repositories, not personal proficiency or attribution. Technology groups and project descriptions come from your provided README; verify links and content before publishing.
- Search API caps at 1,000 results per query. On incomplete results, cap exceedance, or errors, the workflow fails and retains the previous snapshot rather than fabricate or publish misleading counts. Date is shown. If a featured repo is inaccessible the refresh fails; adjust FEATURED in scripts/update_profile.py if needed.

## Motion and compatibility

GitHub README supports image-based animations and native details sections, but custom React/JavaScript and scroll-driven UI cannot run there. The interactive Pages version supports curved scroll-progress TOC, ASCII ripple, pop and flip buttons, elastic tech tiles, counter animation and tap reveal; reduced-motion preference is respected by the page. SVG animation rendering depends on the GitHub/browser renderer. The exact toc.tsx source was not accessible; the curve is a local reimplementation from the provided screenshot.

Reference docs: https://www.vengenceui.com/icons and /components/pop-button, /components/social-flip-button, /components/stats-counter, /components/ascii-glitch-ripple, /components/tap-reveal, /components/elastic-stack.

## Optional automatic Pages deployment

For automatic Pages refresh, select **GitHub Actions** as the Pages source, then use the `profile-pages.yml` included here. It runs manually, on normal pushes affecting docs/, and after a successful activity workflow. It deploys the current default branch docs folder without relying on a token-triggered branch build.
