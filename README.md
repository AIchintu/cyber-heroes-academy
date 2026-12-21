# Cyber Heroes Academy

Website and daily Instagram poster for **Cyber Heroes Academy**, a 45-day live online course in ethical hacking and AI security, taught in Telugu and English.

Live site: https://aichintu.github.io/cyber-heroes-academy/

## What is in this repository

| Path | Purpose |
|---|---|
| `index.html` | Home page with the free demo sign-up form |
| `curriculum.html` | Week-by-week 45-day plan |
| `styles.css` | Shared styles |
| `app.js` | Sends the sign-up form to WhatsApp |
| `sitemap.xml` | Helps search engines find the pages |
| `topics.csv` | One row per day: topic, slide title, three points and hashtags |
| `scripts/make_slide.py` | Builds the day's 1080×1350 slide into `posts/` |
| `scripts/post_daily.py` | Publishes the slide to Instagram through the Graph API |
| `scripts/make_marketing_carousel.py` | Generates a six-slide cybersecurity career roadmap carousel |
| `scripts/post_carousel.py` | Publishes the prepared carousel through the Graph API |
| `.github/workflows/daily-post.yml` | Runs the daily post at 7:00 PM IST and supports manual campaign runs |
| `posts/` | Generated slides (JPEG), served by GitHub Pages; includes the career-roadmap carousel |

## How the daily post works

1. At 13:30 UTC (7:00 PM IST) GitHub Actions starts the **Daily Instagram post** workflow.
2. `make_slide.py` finds today's row in `topics.csv` and builds the slide if it doesn't exist.
3. The workflow commits the slide to `posts/` and waits two minutes for GitHub Pages to publish it.
4. `post_daily.py` creates an Instagram media container from the public image link and publishes it.

To test a specific day, open **Actions > Daily Instagram post > Run workflow** and enter the day number.
The six-slide career-roadmap carousel is in `posts/cyber-career-roadmap/`; upload `slide-01.jpg` through `slide-06.jpg` in order and use `caption.txt`.
To publish it with the configured Instagram Graph API credentials, run the workflow manually and select `career-roadmap` as the campaign.

## Setup

### Repository secrets

Add these under **Settings > Secrets and variables > Actions**:

| Name | Value |
|---|---|
| `IG_ACCOUNT_ID` | The Instagram Business Account ID |
| `IG_ACCESS_TOKEN` | A long-lived Page access token |

Never commit tokens or secrets to the repository.

### Workflow permissions

Under **Settings > Actions > General**, set **Workflow permissions** to **Read and write permissions**, so the workflow can commit the generated slides.

### GitHub Pages

Under **Settings > Pages**, deploy from the `master` branch, folder `/ (root)`.

## Editing content

- **Website text:** edit `index.html` or `curriculum.html`, then commit.
- **Daily topics:** edit `topics.csv`. Keep the columns in the same order and the dates in `YYYY-MM-DD` format.
- **Slide look:** change the colours and sizes in `scripts/post_daily.py` (in `build_slide`).

## Token renewal

The Instagram access token expires after about 60 days. Generate a new long-lived token, then update the `IG_ACCESS_TOKEN` secret. If the posts stop working, renew the token first.

## Troubleshooting

- **No Instagram post was published:** check that `topics.csv` contains a row for today's date. The workflow now fails rather than reporting success when no topic is scheduled.
- **Post fails with an image error:** check that the Pages site is live and that `https://aichintu.github.io/cyber-heroes-academy/posts/` opens the slide.
- **Commit step fails:** check that workflow permissions are set to read and write.
- **Authentication error:** the token has expired or lacks the `instagram_content_publish` permission. Renew it.

## Security

- The site has no backend, no login and no trackers.
- Secrets stay in GitHub Actions secrets only.
- Posts only use course information and public topics. Do not add live attack details or real target names.

## Licence

All rights reserved by Cyber Heroes Academy. Add an open-source licence here if you want to share the code.
