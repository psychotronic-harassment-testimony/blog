# Markdown blog

Copy all files (including hidden `.github` and `.gitignore`) into your public blog repository. In Settings → Pages select GitHub Actions as source. Run Publish Blog from Actions or commit to main. The site URL is detected automatically. Change `TITLE` in `_sitegen/build.py` to your blog name. No URL configuration is required.

## Editing

- Create or edit `.md` files in `pages/` or `posts/YYYY/MM/DD/` using GitHub's editor. Commit to main to publish. The filename becomes the title; do not repeat it as a level-one heading. Use `##` for sections.
- Page folders create subgroup landing pages recursively. Posts are newest first; same-day posts are sorted by title descending. The monthly archive is expandable.
- Store images in `assets/`. For a Markdown image or link, use a relative URL from the generated page (for example `../../../../assets/photo.jpg` from a post needs **five** parent steps: `../../../../../assets/photo.jpg`; a page under one subgroup needs three). Alternatively use the full published asset URL. Markdown links are not rewritten automatically. Renaming a file changes its URL.
- Keep unpublished content in your private drafts repository. Copy only approved files into blog. All files committed to blog are public, including history. Raw HTML in Markdown is allowed; only grant write access to trusted editors.
- Delete the sample content when ready. Do not edit `_site/`; it is generated.

## Local preview

Install Python 3.12, then run `pip install -r _sitegen/requirements.txt`, `python _sitegen/build.py`, and `python -m http.server 8000 --directory _site`. Open http://localhost:8000. RSS and sitemap are generated only with an absolute BASE_URL (as supplied by Actions). The site uses English labels, dates from folders, and a simple system light/dark theme.
