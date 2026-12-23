# Duncan Wamwathi · website package

This folder is a complete website. It needs no server software and no database, so any static host can serve it.

## What is in it

- `/` is the public portfolio: contacts and all projects side by side, one image each. Opening a project shows Full BQ, Drawings, Details and schedules, Take-offs and abstract, and Bill of quantities.
- Visitors only ever see the **censored** versions: client names and plot numbers blacked out, unpriced BQ, drawings marked "client only". There is no password box on the public pages.
- `/owner/` is Duncan's private page. It is not linked from anywhere and search engines are told to skip it. One owner password opens the **full** versions of every project (priced BQ, drawings, rate build-ups, client details).
- Only the table abstract is published for every job.
- Old client links (`/clients/2612-001/` and so on) open the public project page.

## How projects are numbered

- Every project on the site gets the next job number in one running sequence, in the form YYMM-NNN (2612-001, 2612-002, then 2612-003 and so on). Projects are listed in that order.
- The name and number printed on the architect's or engineer's drawings are kept as well, under "Name on the drawings" on each project page. On the public portfolio, client names are withheld from that line.
- Projects added to the site outside the project chats are renumbered into the same sequence, and their drawing name and number are kept the same way.
- The drawings and the architect's and engineer's notes always take priority. Where they are silent, any assumption is recorded as a numbered query.

## How the owner page is protected

The full versions, and every sheet image in them, are stored **encrypted** (AES-256-GCM, key made from the owner password with PBKDF2, 310,000 rounds). Anyone can load the files, but without the password they are scrambled data. The page decrypts them in your browser only after the right password is typed, and stays open until the tab is closed or you press Sign out. The password is never stored in this repository.

## This repository

- `site/` is the website itself. Cloudflare Pages serves this folder (build command: none, output directory: `site`).
- `tools/make_site.py` rebuilds `site/` from the project files. The owner password is never stored here; it is passed in a separate `pw.json` that is ignored by git.
- Every push to `main` goes live automatically once Cloudflare Pages is connected.

## Put it online (pick one)

### Option A: Cloudflare Pages (recommended, free)
1. Make a free account at dash.cloudflare.com.
2. Go to **Workers & Pages → Create → Pages → Upload assets** (Direct Upload).
3. Name the project (for example `duncan-qs`). Your address becomes `duncan-qs.pages.dev`.
4. Unzip the package, then drag the whole unzipped folder in. Click **Deploy**.
5. To update later, open the project and upload a new version the same way.

Limits on drag and drop: 1,000 files and 25 MB per file. This site is about 300 files, all under 1 MB.

### Option B: Netlify (free)
1. Sign up at app.netlify.com.
2. **Add new site → Deploy manually**, then drag the unzipped folder in.
3. Rename the site under **Site configuration** to get `yourname.netlify.app`.

### Option C: GitHub Pages (free, needs a public repository on the free plan)
The client pages stay safe because they are encrypted, but everything in the repository is public. Use this only if you already like working with GitHub.

## Your own domain (optional)
- A `.co.ke` name from a Kenyan registrar (for example Truehost) is about KSh 1,000 for the first year and about KSh 1,500 a year to renew.
- In Cloudflare Pages: project → **Custom domains → Set up a custom domain**, then follow the DNS steps it shows.
- In Netlify: **Domain management → Add a domain**.

## Even stronger, for one client (optional)
On Cloudflare you can also put **Cloudflare Access** in front of `/clients/2612-001/*`. The client then has to sign in with their own email (a one-time code) before the page even loads, and you can remove their access any time. Free for small numbers of users. The encrypted password still applies inside.

## Adding a project later
Send the new files in the project and ask for the website to be rebuilt. Claude regenerates this folder; you upload it again.
