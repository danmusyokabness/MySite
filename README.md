# Duncan Wamwathi · website package

This folder is a complete website. It needs no server software and no database, so any static host can serve it.

## What is in it

- One page with your contacts and all projects side by side, one image each.
- Opening a project shows its options: Full BQ, Drawings, Details and schedules, Take-offs and abstract, and Bill of quantities.
- Everyone sees the **censored** version (client names, contacts and prices blacked out, unpriced BQ only).
- Anyone with that project's password types it on the project page and the **full** version appears in place: priced BQ, architect's drawings, client details.
- Only the table abstract is published for every job.
- Old client links (`/clients/2612-001/`, `/clients/2612-002/`) now open the matching project page.

## How projects are numbered

- Every project on the site gets the next job number in one running sequence, in the form YYMM-NNN (2612-001, 2612-002, then 2612-003 and so on). Projects are listed in that order.
- The name and number printed on the architect's or engineer's drawings are kept as well, under "Name on the drawings" on each project page. On the public portfolio, client names are withheld from that line.
- Projects added to the site outside the project chats are renumbered into the same sequence, and their drawing name and number are kept the same way.
- The drawings and the architect's and engineer's notes always take priority. Where they are silent, any assumption is recorded as a numbered query.

## How the client passwords work

The full version of each project, and every sheet image in it, is **encrypted** (AES-256-GCM, key made from the password with PBKDF2, 310,000 rounds). The files on the host are unreadable scrambled data. The page decrypts them in the visitor's browser only after the right password is typed.

- This is real protection. Someone who downloads the files without the password gets nothing.
- The host never sees the password.
- A short or guessable password weakens it. Use three words and a number, like the ones you have now.
- To change a password, the site is rebuilt and uploaded again (ask Claude in the project).
- After unlocking, the full version stays open until the browser tab is closed, or until "Lock again" is pressed.
- The contact email is set at build time with the CONTACT_EMAIL environment variable.

## This repository

- `site/` is the website itself. Cloudflare Pages serves this folder (build command: none, output directory: `site`).
- `tools/make_site.py` rebuilds `site/` from the project files. Passwords are never stored here; they are passed in a separate `pw.json` that is ignored by git.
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
