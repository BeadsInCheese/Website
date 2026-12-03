# Welcome

This post lives in `posts/welcome-to-the-blog.md`. Every blog entry is a **catalog item** with `"type": "blog"` plus a markdown file named after its `id`.

## Adding a post

1. Open the Catalog Manager and go to the **Blog** tab.
2. Write a title, pick a date, and type the post in the editor.
3. Hit save. The manager writes the markdown file and updates `projects.json`.

## What markdown is supported

- Headings, paragraphs, *italic*, **bold** and `inline code`
- [Links](https://example.com) and images
- Bullet and numbered lists
- Quotes and code blocks

> Raw HTML is never rendered, so a post can't break the page.

```js
console.log("fenced code blocks work too");
```

---

That's it. Happy writing!
