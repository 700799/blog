---
title: FAQ
url: /faq/
ShowToc: false
ShowReadingTime: false
---

### What is this site?

A build log. Each post covers one package or site I have made: what it is for,
how it works, and how to use it.

### Where is the code?

On GitHub at [github.com/700799](https://github.com/700799). Each post links
to its repository when the repository is public.

### Where are the Python packages?

On PyPI. Every package post starts with the `pip install` line, and the
[notebooks repository](https://github.com/700799/notebooks) has a runnable
notebook for each one.

### How is this site built?

With [Hugo](https://gohugo.io/) and the
[PaperMod](https://github.com/adityatelange/hugo-PaperMod) theme, deployed to
GitHub Pages by a GitHub Actions workflow on every push to `main`.

### How do I add a post?

Add a Markdown file to `content/posts/` with a title, date and tags in the
front matter, then push. The site rebuilds on its own.
