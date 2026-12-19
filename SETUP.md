# Chat with Harsh: setup

The site works straight away with prewritten answers. These steps switch on the real AI. It takes about 15 minutes, once.

## What's in here
- `site/`: the website (index.html, css/, js/, assets/ with the CV PDF). See `site/README.md` for what lives where. Host it on GitHub Pages like the other site.
- `worker/`: a tiny Cloudflare Worker. It keeps the Anthropic API key secret and only answers from Harsh's résumé.

## 1. Get an Anthropic API key
1. Sign in at https://console.anthropic.com and add a little credit under Billing.
2. Under Limits, set a monthly spend limit you are happy with (for example $5).
3. Under API keys, create a key. Copy it somewhere safe for step 2. Never put it in the website or send it in chat.

## 2. Deploy the Worker (free Cloudflare account)
You need Node.js installed. In a terminal:

```
cd worker
npm install
npx wrangler login                          # opens the browser, sign in or sign up (free)
npx wrangler secret put ANTHROPIC_API_KEY   # paste the key when asked
npx wrangler deploy
```

`deploy` prints a URL like `https://harsh-chat.<your-name>.workers.dev`. Copy it.

### Optional but recommended: daily caps
```
npx wrangler kv namespace create CHAT_KV
```
Paste the printed id into `worker/wrangler.toml` (uncomment the three `kv_namespaces` lines) and run `npx wrangler deploy` again. The default caps are 300 messages a day in total and 25 per visitor. Change `DAILY_LIMIT` and `PER_VISITOR_LIMIT` in `wrangler.toml`.

## 3. Connect the site
Open `site/js/chat-answers.js`, find this line at the top and paste the Worker URL:

```
const CHAT_API = "";
```

Upload the `site/` files to the GitHub Pages repo. If the site lives somewhere other than harshnaik.in, add that address to `ALLOWED_ORIGINS` in `wrangler.toml` and redeploy.

## Costs
- Cloudflare Workers: free (100,000 requests a day).
- Claude: the Worker uses Claude Haiku 5.5, about ₹0.02 per answer. A normal month is around ₹10, and even if the 300-a-day cap were hit every day it would be about ₹200. Set a monthly spend limit in the Anthropic Console anyway.

## Updating what the bot knows
Edit `worker/src/resume.js` and run `npx wrangler deploy`.

## If the AI is down, out of credit or over the cap
The page quietly switches to the prewritten answers and shows a small note. Nothing breaks.
