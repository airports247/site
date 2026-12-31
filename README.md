# airports-247.com

The public site for Airports 24/7: a homepage, a privacy policy, and terms of
service. It exists to satisfy the App Domain requirements on the Google Cloud
OAuth consent screen (Branding page) so the project's OAuth app can be moved
from **Testing** to **In production**, which is what stops refresh tokens
expiring after seven days.

Static HTML, with no JavaScript. GitHub Pages builds the site with Jekyll 3.10.0.
Only `index.html` and `sitemap.xml` use it, for the launch switch below. Every
other file is served as it is.

## Files

| File | Purpose |
|---|---|
| `index.html` | Homepage. Describes the project's functionality and links to both policies — Google requires both. |
| `chat.html` | The commands viewers can type in the live chat. List only commands that work. Not served until launch. |
| `privacy.html` | Privacy policy. Carries the YouTube API Services disclosures. |
| `terms.html` | Terms of service. Links the YouTube ToS and states users are bound by it. |
| `style.css` | The only stylesheet. |
| `email-header.png` | The header picture of the emails from flights.airports-247.com. Emails already sent load it from here, so keep the name. |
| `robots.txt` | Allows every crawler and points at the sitemap. Added 23 Sep 2026 after Search Console reported pages "Blocked by robots.txt" while the site had no robots.txt at all. |
| `sitemap.xml` | Every page. Add a line here when a page is added. |
| `_config.yml` | The launch switch, and nothing else. |
| `CNAME` | Custom domain for GitHub Pages. Do not delete — Pages rewrites it from repo settings. |

## The launch switch

The line `exclude: [chat.html]` in `_config.yml` keeps these off the site until
launch:

- the page `chat.html`
- the "Live chat" section on the homepage, with the link to that page
- the line for that page in the sitemap

Until then, the homepage says "Coming soon."

At launch, delete that line and change nothing else. An empty `_config.yml` is
fine. When GitHub Pages has built the site, check that:

- <https://airports-247.com/chat.html> opens
- the homepage links to it, and no longer says "Coming soon."
- <https://airports-247.com/sitemap.xml> lists it

The switch hides the page from the site only. This repo is public, so anybody
can read the page here.

## Checks

Each pull request runs `.rwx/check_pages.py`: every tag is closed, every link
within the site leads somewhere, the sitemap lists every page, and the links
under "Constraints" below are there. Run it with `python3 .rwx/check_pages.py`,
and add a folder to check a built site.

`.rwx/check_launch.py` builds the site with Jekyll twice, as it is and with the
switch line removed. It fails when the switch hides or shows the wrong things.

## Before first publish

Replace the contact email placeholder in all three pages:

```
sed -i 's/CONTACT_EMAIL_PLACEHOLDER/you@example.com/g' index.html privacy.html terms.html
```

Grep for `CONTACT_EMAIL_PLACEHOLDER` afterwards to confirm none remain.

## Deploying

1. Push to a **public** repo (GitHub Pages needs public on the free tier).
2. Settings → Pages → Source: deploy from `main`, root.
3. Settings → Pages → Custom domain: `airports-247.com`. Set this **before**
   changing DNS, so the hostname cannot be claimed by someone else.
4. DNS at the registrar: four A records on `@` →
   `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`,
   and a `www` CNAME → `airports247.github.io`. Remove any pre-existing records
   the previous host left on `@`.
5. Wait for the certificate, then tick **Enforce HTTPS**.
6. Verify the domain in Google Search Console (TXT record), signed in as the
   Google account that owns the Cloud project.

## Constraints these pages are written against

Do not edit them into breach of the following without checking the sources.

- The homepage must describe the app's functionality and must not be only a
  login page; it must link the privacy policy, and that link must match the URL
  entered on the consent screen.
  <https://support.google.com/cloud/answer/15549049>
- The privacy policy must be hosted on the same domain as the homepage, linked
  from the homepage, and linked from the consent screen.
- The privacy policy must link Google's security settings page at
  <https://security.google.com/settings/security/permissions> and disclose how
  the client accesses, uses, stores and shares Google user data.
  <https://developers.google.com/youtube/terms/developer-policies>
- The terms must link <https://www.youtube.com/t/terms> and state that users of
  the API Client agree to be bound by it.
- If the service starts using API data in a way the accepted policy did not
  cover, the policy must be updated and users re-prompted to accept it.

## Note on the consent screen

Do not upload an app logo. On an external app with publishing status
*In production*, a logo triggers brand verification. Without one, the project
stays in Google's personal-use lane (fewer than 100 users, click through the
unverified-app warning) and needs no review.
