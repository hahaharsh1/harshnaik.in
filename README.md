# Harsh Naik · résumé site

A plain static site: HTML, CSS and JavaScript only. No build step and no frameworks.
Open `index.html` in a browser to see it, or push the folder to GitHub Pages.

## Files

```
index.html            All the page content (text, links, cards), section by section
css/styles.css        All the styling. Colours and fonts are at the top under "Theme"
js/chat-answers.js    Chat settings (CHAT_API) and the prewritten questions and answers
js/chat.js            How the chat works (you rarely need to touch this)
js/main.js            Page effects: typewriter, count-up, filters, confetti, copy email...
assets/               harsh.webp (cutout photo) and harsh-naik-resume.pdf
worker/               The optional AI chat backend for Cloudflare (see SETUP.md)
```

## Common changes

| I want to...                         | Go to |
|--------------------------------------|-------|
| Change any text on the page          | `index.html`, find the section by its big comment header |
| Change Harsh's photo              | Replace `assets/harsh.webp` (a transparent cutout works best). Move or zoom it with `.photo img` in the CSS |
| Change a colour across the site      | `css/styles.css`, section 1 "Theme" |
| Change the words after "I build"     | `js/main.js`, `TYPEWRITER_WORDS` at the top |
| Change a stat number                 | `index.html`, STATS section: the number is in `data-count="40"` (update the text next to it too) |
| Add an experience point              | `index.html`, copy one `<article class="highlight ...">` block |
| Make a skill pill light up a point   | Add the skill's exact pill text to that point's `data-skills` (separated by `|`) |
| Add a filter tab                     | Add a button with `data-filter="name"` and put `name` in the points' `data-category` |
| Change chat questions or answers     | `js/chat-answers.js`, `CHAT_ANSWERS` |
| Turn on the AI chat                  | Deploy the worker (SETUP.md), then paste its URL into `CHAT_API` in `js/chat-answers.js` |
| Change the CGPA                      | `index.html`, `data-cgpa="8.92"` and the number inside it |
| Turn off an effect                   | `js/main.js`, comment out its line at the very bottom |

## Colour tags

Cards and skill groups take one colour class: `tag-blue`, `tag-green`, `tag-red`,
`tag-purple`, `tag-yellow`, `tag-cyan` or `tag-grey`. They are defined in
`css/styles.css` under "Shared pieces".

## Checking your change

Open `index.html` directly in the browser, or run a tiny local server from this folder:

```
npx serve .
```
