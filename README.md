# blog

Wasa's Build Log: notes on the Python packages and learning games I build.

Built with [Hugo](https://gohugo.io/) and the
[PaperMod](https://github.com/adityatelange/hugo-PaperMod) theme. A GitHub
Actions workflow (`.github/workflows/hugo.yml`) builds and deploys it to GitHub
Pages on every push to `main`.

## Add a post

Create `content/posts/my-post.md`:

```markdown
---
title: "My post"
date: 2026-12-05
tags: ["python"]
summary: "One line shown on the home page."
---

Post body in Markdown.
```

Commit and push. The site rebuilds on its own.

## Run it locally

```bash
git clone --recurse-submodules https://github.com/700799/blog
cd blog
hugo server
```

The deploy workflow uses Hugo extended 0.134.3.

## One-time setup

In the repository, open **Settings → Pages** and set **Source** to
**GitHub Actions**.
