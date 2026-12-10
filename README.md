# Markdown Blog

A lightweight, filesystem-based Markdown blog hosted on GitHub Pages.

Content, navigation, page groups, chronological archives and article tables of contents are generated automatically from Markdown files and their directory structure.

No database, CMS, JavaScript or manually maintained navigation is required.

## Repository structure

```text
blog/
├── .env
├── intro.md
├── pages/
│   ├── My Pages Subgroup 1/
│   │   └── My First Page.md
│   └── My Pages Subgroup 2/
│       └── My Second Page.md
├── posts/
│   └── 2026/
│       └── 12/
│           └── 10/
│               └── Some Blog Post.md
├── assets/
├── _sitegen/
│   ├── build.py
│   ├── style.css
│   └── requirements.txt
├── .github/
│   └── workflows/
│       └── publish.yml
├── .gitignore
└── README.md
```

## Installation

1. Copy all repository files, including hidden files and directories, into your public blog repository.
2. In **Settings → Pages**, select **GitHub Actions** as the deployment source.
3. Configure the blog title in `.env`.
4. Commit to `main` or manually run **Publish Blog** from the Actions tab.

The website URL is detected automatically during deployment. No manual URL configuration is required.

## Configuration

Public website configuration is stored in `.env` in the repository root.

```dotenv
# Blog configuration

BLOG_TITLE="My Blog"
```

Changes to this file take effect with the next deployment.

The configuration file is public and is sourced by Bash during the build. Use only trusted shell-compatible variable assignments. Never store passwords, API keys, access tokens or other credentials here.

## Editing and publishing

Create or edit Markdown files using GitHub's web editor, GitHub Codespaces or any local text editor.

Commit changes to `main` to automatically build and publish the website.

The filename becomes the page or article title. Do not repeat the title as a level-one heading within the document. Use `##` for sections and `###` for subsections.

No front matter or additional metadata is required.

### Homepage

The homepage is generated automatically during every build and contains:

- An optional introductory text.
- A recursive map of all pages and page groups.
- The five most recent blog posts.
- An expandable archive grouped by year and month.
- A link to the complete chronological post overview.

The optional `intro.md` file in the repository root provides the introductory content.

Unlike regular pages and posts, `intro.md` may contain its own level-one heading.

If `intro.md` does not exist, a default overview heading is displayed.

The generated homepage is available as both `index.html` and `index.md` in the published website.

Do not maintain a separate `index.md` in the repository root.

### Pages

Store permanent pages in `pages/`.

```text
pages/
├── About.md
├── Documentation/
│   ├── Getting Started.md
│   └── Reference/
│       └── Configuration.md
└── Projects/
    └── My Project.md
```

Folders automatically create subgroup landing pages.

Nested folders are supported recursively. New pages and groups appear automatically in the homepage page map and their corresponding navigation sections.

### Blog posts

Store blog posts using the following directory structure:

```text
posts/YYYY/MM/DD/Article Title.md
```

For example:

```text
posts/2026/12/10/My First Article.md
```

The publication date is derived from the directory structure, and the article title is derived from the filename.

Posts are displayed newest first. Posts published on the same day are sorted by title in descending order.

The archive is automatically grouped by year and month. Both years and months can be expanded to reveal their articles.

### Article table of contents

Blog posts containing Markdown headings automatically receive a table of contents.

```markdown
This is the introduction to the article.

## Background

Some background information.

## Implementation

Technical details.

### Configuration

Configuration instructions.

## Conclusion

Final thoughts.
```

The table of contents includes nested headings and clickable links to the corresponding sections.

On larger screens, it appears as a sticky sidebar alongside the article. On smaller screens, it appears above the article as an expandable section.

Articles without headings do not display a table of contents.

No manual anchor links or table of contents are required.

### Images and media

Store images and other public media files in `assets/`.

Markdown image syntax:

```markdown
![Image description](path/to/image.jpg)
```

Relative URLs must be calculated from the generated HTML page, not from the original Markdown file.

| Content location | Relative asset URL |
|---|---|
| Homepage / `intro.md` | `assets/photo.jpg` |
| Page without subgroup | `../../assets/photo.jpg` |
| Page within one subgroup | `../../../assets/photo.jpg` |
| Page within two subgroups | `../../../../assets/photo.jpg` |
| Blog post | `../../../../../assets/photo.jpg` |

Alternatively, use the full published asset URL.

Markdown links and image paths are not rewritten automatically.

### Renaming and deleting content

Renaming or moving Markdown files changes their published URLs.

Deleting a Markdown file removes its corresponding page or article during the next successful build.

Navigation, page maps, archives, RSS and sitemap entries are regenerated automatically.

Existing external links to renamed or deleted content may stop working.

### Drafts and proofreading

Keep unpublished content in a separate private `drafts` repository.

Use the same directory structure in both repositories to simplify publication.

Copy only approved Markdown files and associated media into the public `blog` repository.

All files committed to the public repository are publicly accessible, including their Git history.

Raw HTML is supported within Markdown. Only grant write access to trusted editors.

## Design

The website uses a neutral, responsive design with automatic light and dark mode based on the visitor's system preferences.

All styling is contained in:

```text
_sitegen/style.css
```

CSS variables at the beginning of the stylesheet define the theme colours.

The design includes:

- Responsive navigation and page dropdowns.
- Expandable yearly and monthly archives.
- Sticky article tables of contents.
- Mobile-friendly layouts.
- Markdown tables, code blocks and blockquotes.
- Visible keyboard focus indicators.
- System fonts without external font dependencies.

Content and design are maintained independently.

## Local preview and GitHub Codespaces

Python 3.12 is recommended.

Install the required dependencies:

```bash
pip install -r _sitegen/requirements.txt
```

Load the public configuration and generate the website:

```bash
set -a
source .env
set +a

BASE_URL="" python _sitegen/build.py
```

Start a local web server:

```bash
python -m http.server 8000 --directory _site
```

For local development, open:

```text
http://localhost:8000
```

When using GitHub Codespaces, open port `8000` from the **Ports** tab or follow the forwarded port notification.

Keep the preview port private unless public access is explicitly required.

After editing Markdown, configuration or styling, run the build command again and refresh the browser.

Stop the preview server with `Ctrl+C`.

## Deployment

The GitHub Actions workflow is located at:

```text
.github/workflows/publish.yml
```

It automatically:

1. Checks out the repository.
2. Configures Python and GitHub Pages.
3. Installs the required Python dependencies.
4. Loads the public configuration from `.env`.
5. Detects the published website URL.
6. Generates the website in `_site/`.
7. Uploads and deploys the generated website to GitHub Pages.

Deployment is triggered by commits to `main` and can also be started manually from the Actions tab.

No SSH keys or personal access tokens are required by the deployment workflow.

## RSS and sitemap

The generator creates the following files when an absolute `BASE_URL` is available:

```text
feed.xml
sitemap.xml
```

GitHub Actions provides the absolute website URL automatically.

The RSS feed contains blog post titles, links and publication dates. The sitemap contains the generated HTML page URLs.

These files are regenerated during each production build.

## Technical maintenance

| File or directory | Purpose |
|---|---|
| `.env` | Public website configuration |
| `intro.md` | Optional homepage introduction |
| `pages/` | Permanent Markdown pages |
| `posts/` | Dated Markdown articles |
| `assets/` | Public images and media |
| `_sitegen/build.py` | Static website generator |
| `_sitegen/style.css` | Website design |
| `_sitegen/requirements.txt` | Python dependencies |
| `.github/workflows/publish.yml` | Automated deployment |
| `_site/` | Generated website |

Do not edit or commit `_site/`. Its contents are replaced during every build.

Delete the example pages and posts when they are no longer needed.

The generator currently uses English interface labels and ISO-formatted publication dates.

## Design principles

- Markdown is the source of truth.
- The filesystem defines the content structure.
- Navigation is generated, not maintained manually.
- Configuration is stored in readable text files.
- Content, presentation and deployment remain separate.
- Keep dependencies and maintenance requirements to a minimum.
- Preserve content portability and Git revision history.

**The filesystem is the CMS.**