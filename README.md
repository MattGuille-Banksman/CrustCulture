# Crust Culture website

The website for Crust Culture, stonebaked pizza pop up, Huddersfield.

It is a plain static site: one HTML file per page, a shared stylesheet and script, plus images. There is nothing to install and no monthly software to pay for. Netlify hosts it and handles the booking and contact forms.

## Going live tonight (about 20 minutes)

### 1. Accounts (Tom)
1. Tom signs up at github.com and at netlify.com (use "Sign up with GitHub" on Netlify, it saves a step).
2. Tom creates a new repository on GitHub called `crust-culture-site`. Private is fine.
3. Settings, Collaborators: add Matt.

### 2. Put the files on GitHub
Easiest way: on the new empty repo page, click **uploading an existing file**, drag in everything from this folder (including the `img` folder), then **Commit changes**.

Or from a terminal, inside this folder:
```
git remote add origin https://github.com/TOMS-USERNAME/crust-culture-site.git
git branch -M main
git push -u origin main
```

### 3. Connect Netlify
1. Netlify: **Add new project**, then **Import an existing project**, then GitHub, then pick `crust-culture-site`.
2. Leave every build setting blank (the `netlify.toml` file already tells Netlify what to do). Click **Deploy**.
3. A few seconds later the site is live on a temporary `something.netlify.app` address.

### 4. Switch the forms on
1. In the project, go to **Forms** and click **Enable form detection**.
2. Go to **Deploys**, then **Trigger deploy**, then **Deploy site** (forms are only picked up on a deploy after detection is on).
3. Forms should now list two forms: `booking` and `contact`.
4. **Forms, Form notifications, Add notification, Email notification**: send submissions from **Any form** to `crustculture@outlook.com`.
5. Send a test booking from the live site and check it arrives (and check the junk folder the first time).

### 4b. Spam protection: honeypot and reCAPTCHA
Both forms (booking and contact) have three layers:
1. **Honeypot:** a hidden field people never see. Bots fill it in and Netlify bins the submission. Already working, nothing to do.
2. **Google reCAPTCHA:** the "I'm not a robot" tick box. It needs keys from Google, about five minutes:
   1. Go to google.com/recaptcha/admin and sign in with the Crust Culture Google account (the one with the Google Business Profile is ideal).
   2. Create a key: type **Challenge (v2)**, then **"I'm not a robot" tickbox**.
   3. Domains: add Tom's domain (`crustculture.uk`) and the Netlify address (`something.netlify.app`).
   4. Copy the **site key** and the **secret key**.
   5. In Netlify: **Project configuration, Environment variables, Add a variable**. Add `SITE_RECAPTCHA_KEY` with the site key, and `SITE_RECAPTCHA_SECRET` with the secret key. Leave the scopes on the default (all scopes).
   6. **Deploys, Trigger deploy, Deploy site.** The deploy log says "reCAPTCHA switched on" when it has worked.
   7. Send a test booking: the tick box should appear above the Send button.
3. **Netlify's own spam filter**, which runs on every submission automatically. Anything flagged shows under **Forms, Spam** rather than in the inbox.

Until the keys are added the tick box simply does not show, and the forms still work with the honeypot and spam filter, so this step can happen after launch if time is short tonight. Do not add only one of the two keys.

### 5. The domain
1. Netlify: **Domain management, Add a domain**, type the domain Tom owns.
2. Netlify shows the DNS records to add. Add them where the domain was bought (or switch the nameservers to Netlify, which is simplest).
3. HTTPS turns itself on once the domain points at Netlify. It can take up to an hour or so.

### 6. Billing
All billing sits in Tom's Netlify account. The free plan is enough to start. Keep an eye on usage in the first month: deploys and bandwidth use credits, and the hero video is the heaviest file on the site.

## Making changes later
Edit files in the repo (on GitHub directly, or push from a computer). Every change to `main` redeploys the site automatically within a minute. Nothing else to do.

Where to make common edits:

| What | File |
| --- | --- |
| Menu | `menu/index.html` (and the short list on the home page, `index.html`) |
| Blog posts | `blog/<post name>/index.html`, plus the post cards on `blog/index.html` and `index.html` |
| Google reviews | `assets/site.js`, search for `const REVIEWS` |
| Styles | `assets/site.css` |
| Privacy and cookies | `privacy/index.html`, `cookies/index.html` |
| Cookie banner | paste its code where every page says `<!-- COOKIE BANNER` |

New blog post: copy one of the folders in `blog/`, rename it, change the title, description, canonical link and text, then add it to `sitemap.xml` and link to it from `blog/index.html`.

**Reviews:** the reviews section stays hidden until real reviews are added. Find `REVIEWS` in `assets/site.js`, replace the placeholder with real quotes from Tom's Google Business Profile (name, star rating and text), commit, and the section appears on its own.

## Before announcing the site
- [ ] Confirm `crustculture@outlook.com` is the right inbox
- [ ] Add real Google reviews
- [ ] Read through the three blog posts
- [ ] Add the reCAPTCHA keys in Netlify (step 4b)
- [ ] Send one test booking and one test contact message

## What is in here
| File | What it does |
| --- | --- |
| `index.html` | Home page |
| `menu/`, `book-us/`, `about/`, `blog/`, `contact/`, `privacy/`, `cookies/` | One folder per page, each with its own `index.html` |
| `blog/<post>/` | One folder per blog post |
| `assets/site.css`, `assets/site.js` | Shared styles and script for every page |
| `404.html` | Shown for any page that does not exist |
| `netlify.toml` | Netlify settings: deploy script, image caching, security headers |
| `netlify-build.sh` | Runs on each deploy and switches on reCAPTCHA once the keys are in Netlify |
| `img/` | Photos and the hero video |
| `logo-h.svg`, `logo.svg` | Header and footer logos |
| `favicon.ico`, `favicon-48.png`, `apple-touch-icon.png` | Browser and phone icons |
| `og-image.jpg` | The preview image shown when the link is shared |
| `sitemap.xml`, `robots.txt` | Help search engines find every page |
