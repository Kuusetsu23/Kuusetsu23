# Setup guide

This guide installs the **Wired GitHub Profile** kit on your own GitHub profile.
You need: a GitHub account, Python 3.9 or newer, and git.

Your profile repo is the special repo named exactly like your username: `github.com/<username>/<username>`.

---

## 1. Clone the kit

```bash
git clone https://github.com/Gh0st2222/wired-github-profile.git
cd wired-github-profile
```

You can also click **Use this template** on GitHub to get your own copy of the repo.

## 2. Edit your identity

Open `profile.json` and change the fields to your details:

```json
{
  "username": "yourname",
  "display_name": "Your Name",
  "alias": "youralias",
  "tagline": "builds things, breaks things, fixes things.",
  "role": "developer",
  "mode": "always shipping",
  "status": "OPEN FOR WORK",
  "contact": "email: you@example.com",
  "since": "2020",
  "about": [
    "I use AI tools as a **force multiplier**, not as an autopilot.",
    "I build **my own workflows** around them.",
    "I **read, run and revise** everything before it ships.",
    "The goal is **reliable products** built faster."
  ]
}
```

Tips:

- Keep `status`, `contact` and each `about` line short so they fit the cards.
- Wrap words in `**double asterisks**` inside `about` to make them bold.
- `username` must be your real GitHub login, case-sensitive. The updater uses it to fetch your stats.
- `display_name` scales down automatically in the header when it is long.

## 3. Rebuild all themes

```bash
python build_themes.py
```

This rewrites the static SVG panels, `README.md`, `theme.json`, the updater script and the workflow in all 6 theme folders, using your profile values.

## 4. Install a theme into your profile repo

Create the profile repo first if you do not have one yet: on GitHub click **New repository**, name it `<username>`, make it **Public**, and tick **Add a README**.

Then copy your favorite theme folder into it. Do not forget hidden folders (`.github`).

**macOS / Linux**

```bash
# 1. Clone your profile repo next to the kit
git clone https://github.com/<username>/<username>.git ../<username>

# 2. Copy the theme, including hidden files
cp -r matrix/. ../<username>/

# 3. Commit and push
cd ../<username>
git add -A
git commit -m "Switch to Wired GitHub profile"
git push
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/<username>/<username>.git ..\<username>
Copy-Item -Path matrix\* -Destination ..\<username> -Recurse -Force
Copy-Item -Path matrix\.github -Destination ..\<username> -Recurse -Force
cd ..\<username>
git add -A
git commit -m "Switch to Wired GitHub profile"
git push
```

**Already have a profile README?** Back it up first. The copy replaces `README.md` and `assets/`.

## 5. Enable GitHub Actions

1. Open `github.com/<username>/<username>`.
2. Go to **Settings → Actions → General**.
3. Under **Actions permissions**, select **Allow all actions and reusable workflows**.
4. Under **Workflow permissions**, select **Read and write permissions**, then save.
5. Go to the **Actions** tab, select **Update profile**, and click **Run workflow**.

After about a minute, the action rewrites `assets/snake.svg`, `assets/languages.svg`, `assets/telemetry.svg` and `assets/oss.svg` with your real GitHub data and commits them. It then repeats every 12 hours.

> Keep the workflow file at the exact path `.github/workflows/update-profile.yml`. A YAML file in the repo root is ignored by GitHub.

## 6. Optional: include private repository stats

By default the run uses the built-in `GITHUB_TOKEN`. It only sees public repositories.

If most of your work is private, add a personal token. Your private commits and languages are counted in totals. Private repo names, descriptions and URLs are never written to any SVG.

1. Open **GitHub → Settings → Developer settings → Personal access tokens**.
2. Create a token:
   - Classic token with scopes `repo` and `read:user`, or
   - Fine-grained, read-only, with access to your repositories (Contents and Metadata read).
3. Open your profile repo: **Settings → Secrets and variables → Actions → New repository secret**.
4. Name it `GH_STATS_TOKEN` and paste the token.
5. Run **Update profile** again.

The language card then shows scope `PUB + PRIV`. If the secret is later removed, the updater keeps the existing private language card and still refreshes telemetry and OSS cards.

## Switch themes later

Copy another theme folder over your profile repo the same way as step 4:

```bash
cp -r ../wired-github-profile/emerald/. .
git add -A && git commit -m "Theme: emerald" && git push
```

Then run the workflow once. No workflow edit is needed, because it reads `theme.json`.

## Change colors

Edit `theme.json` inside your profile repo (or inside the kit folder, then rebuild):

- `bg0`, `bg1` — background gradient
- `card_bg`, `bar_bg`, `track` — panel and bar surfaces
- `border`, `grid`, `accent`, `accent2`, `glow` — lines, highlights and glow
- `text`, `text_hi`, `muted` — text colors
- `snake_color`, `snake_dots` — contribution snake colors (hex without `#` for dots)
- `badge1`, `badge2`, `views`, `label_bg` — badge colors in `README.md` (hex without `#`)

If you only change colors, commit `theme.json` and the workflow auto-syncs the dynamic cards. To refresh the static panels too (header, terminal, cards, about, footer), run `python build_themes.py` in the kit and copy the theme again.

## Fill the stats right away (optional)

The committed SVGs already show sample data from the author. To replace them before the first workflow run, run the updater locally:

```bash
# macOS / Linux
cd <username>
GITHUB_USERNAME=<username> GITHUB_TOKEN=ghp_yourtoken python3 scripts/update_profile.py

# Windows PowerShell
cd <username>
$env:GITHUB_USERNAME="<username>"; $env:GITHUB_TOKEN="ghp_yourtoken"; python scripts\update_profile.py
```

Add `GH_STATS_TOKEN` with the same syntax to include private repositories. Set `LANG_MODE=bytes` to weight languages by code size instead of commits. The default is `commit-weighted`.

The script never prints or stores your token.

## Troubleshooting

**The action fails with "refusing to allow a GitHub App to create or update workflow".**
Your token needs the `workflow` scope, or you pushed with a token that lacks it. Push from your own git client, or use the GitHub web uploader.

**The action runs but the images do not change.**
Check **Settings → Actions → General → Workflow permissions** is set to **Read and write**. Check the run log for `Updated profile SVGs for <username>`.

**The snake is missing or empty.**
The snake comes from `Platane/snk` in the workflow. It needs at least one contribution in the last year. Check the run log for the `Generate contribution snake` step.

**The language card says "No public language data detected yet".**
Your repos have no detected language, or you are on the fallback path. Add `GH_STATS_TOKEN` and run again.

**An SVG looks cut off after I changed text.**
Long text does not wrap. Shorten the field in `profile.json`, rebuild, and copy the theme again.

**I want to remove the view counter badge.**
Delete the `komarev.com` image line in your profile `README.md`. The counter is a third-party service.

## Files at a glance

| Path | Role |
| --- | --- |
| `profile.json` | Your identity. Source for all generated text. |
| `build_themes.py` | Builds all 6 theme folders from `profile.json` and the theme palettes. |
| `update_profile.py` | GitHub GraphQL updater. Also copied to each theme as `scripts/update_profile.py`. |
| `<theme>/theme.json` | Colors for SVGs and snake. |
| `<theme>/assets/` | SVG panels. Four of them are auto-updated. |
| `<theme>/scripts/update_profile.py` | Updater used by GitHub Actions. |
| `<theme>/.github/workflows/update-profile.yml` | Scheduled workflow. |
