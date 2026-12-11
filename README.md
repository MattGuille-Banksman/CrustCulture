# Crust Culture website

The website for Crust Culture, stonebaked pizza pop up, Huddersfield.

It is a static site built from simple content files, with an editor at crustculture.uk/admin. There is nothing to install and no monthly software to pay for. Netlify hosts it and handles the booking and contact forms.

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

## Editing the website: crustculture.uk/admin

Blog posts, the menu, Google reviews and the main page text are all edited at **https://crustculture.uk/admin**. Log in with a GitHub account that has write access to this repository.

- **Blog posts:** new post, add a title, date, category, photo, a short summary (used on the post cards and as the Google description) and the post itself. Click **Publish**. The post gets its own page, appears on the blog page and the home page, and is added to the sitemap. Tick "Save as draft" to keep it hidden.
- **Menu:** add, remove, reorder and edit pizzas and extras, with Vegetarian, New and Spicy labels.
- **Google reviews:** add reviews word for word from the Google Business Profile. The reviews section on the home page appears as soon as there is at least one.
- **Page text:** the home page headline and intro, the about story, the book us page lists and deposit note, and the contact intro.

Each save goes to GitHub and Netlify rebuilds the site, live in a minute or two. Every save is a new deploy, which uses Netlify credits, so make several changes and publish them together where you can.

### One off: switching on the admin login
1. **GitHub** (the account that owns the repo): Settings, Developer settings, OAuth Apps, **New OAuth App**.
   - Application name: `Crust Culture admin`
   - Homepage URL: `https://crustculture.uk`
   - Authorization callback URL: `https://api.netlify.com/auth/done`
   - Click Register, copy the **Client ID**, then **Generate a new client secret** and copy it.
2. **Netlify:** Project configuration, Access & security, **OAuth**, Install provider, **GitHub**. Paste the Client ID and secret and install.
3. Go to crustculture.uk/admin and click **Login with GitHub**.
4. To give someone else access (for example Tom), add their GitHub account to this repository with **Write** access: repo Settings, Collaborators.

## How the site is built
`build.py` turns the files in `content/` (what the admin edits) and the templates in `src/` into the finished site in `public/`. Netlify runs it on every deploy. To preview locally: `python3 build.py`, then open the `public` folder with any local web server.

| Folder | What is in it |
| --- | --- |
| `content/` | Words, menu, reviews and blog posts (edited through /admin) |
| `src/pages/` | Page layouts. Privacy and cookie policy text lives here too |
| `src/partials/` | Header, footer, cookie banner and business details shared by every page |
| `assets/` | Shared CSS and JavaScript |
| `img/` | Photos. Uploads from the admin go in `img/uploads` |
| `admin/` | The editor at /admin and its settings (`config.yml`) |

## Before announcing the site
- [ ] Confirm `crustculture@outlook.com` is the right inbox
- [ ] Add real Google reviews (through /admin)
- [ ] Read through the three blog posts
- [ ] Add the reCAPTCHA keys in Netlify (step 4b)
- [ ] Send one test booking and one test contact message

## Other files
| File | What it does |
| --- | --- |
| `404.html` | Shown for any page that does not exist |
| `netlify.toml` | Netlify settings: build command, caching and security headers |
| `netlify-build.sh` | Runs after the build and switches on reCAPTCHA once the keys are in Netlify |
| `favicon.ico`, `favicon-48.png`, `apple-touch-icon.png` | Browser and phone icons |
| `og-image.jpg` | The preview image shown when the link is shared |
| `robots.txt` | Lets search engines in, keeps them out of /admin. The sitemap is built automatically |
