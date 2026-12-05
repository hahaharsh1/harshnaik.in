# Harsh Naik: site

A static site: `index.html` plus image folders. It needs no database and no paid APIs.

## Daily news (free)
`scripts/update_news.py` reads free RSS feeds (ESPN NBA, BBC Sport cricket and F1, Autosport F1,
Inc42 and TechCrunch funding) and writes `news.json`. The Sports and Money pages load that file,
and use their built-in stories when it is missing.

`.github/workflows/news.yml` runs the script at 7 AM and 7 PM IST and commits `news.json`.

### One-time setup
1. Create a GitHub repository and upload everything in this folder, including `.github/`.
2. In the repository, open **Actions** and enable workflows. Run **Update news** once by hand.
3. Hosting, pick one:
   - **GitHub Pages / Cloudflare Pages / Netlify:** connect the repo and point your domain at it.
     Every news commit redeploys the site automatically.
   - **Your current web host (cPanel etc.):** add repository secrets `FTP_SERVER`, `FTP_USERNAME`,
     `FTP_PASSWORD` (and `FTP_DIR` if your site isn't in `public_html/`). The workflow then uploads
     changed files after each run.

To test locally: `python3 scripts/update_news.py` then `python3 -m http.server` and open http://localhost:8000.
