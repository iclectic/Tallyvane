<div align="center">

# inbox-ready

### Describe the email you need. Get one that holds up in Gmail, Apple Mail and Outlook.

inbox-ready is a skill for Claude Code. Give it a short brief and it builds an HTML email you can send. There are eight starting layouts: a newsletter, a launch announcement, a welcome email, a digest, an event invitation, a win-back email, a receipt and a one-question survey. You get the HTML and a plain-text version. It won't make up links, prices or legal text.

[![Star this repo](https://img.shields.io/github/stars/iclectic/Tallyvane?style=for-the-badge&logo=github&label=Star%20this%20repo&color=4F46E5)](https://github.com/iclectic/Tallyvane)

![Gmail](https://img.shields.io/badge/Gmail-ready-EA4335?style=flat-square&logo=gmail&logoColor=white)
![Apple Mail](https://img.shields.io/badge/Apple%20Mail-ready-000000?style=flat-square&logo=apple&logoColor=white)
![Outlook](https://img.shields.io/badge/Outlook-ready-0078D4?style=flat-square&logo=microsoftoutlook&logoColor=white)
![Dark mode](https://img.shields.io/badge/dark%20mode-supported-1A1D24?style=flat-square)
![Plain text](https://img.shields.io/badge/plain%20text-included-5B6170?style=flat-square)
![No dependencies](https://img.shields.io/badge/dependencies-none-0F766E?style=flat-square)
![Licence: MIT](https://img.shields.io/badge/licence-MIT-C2410C?style=flat-square)

<br>

<img src="docs/showcase.png" alt="The four inbox-ready templates: a newsletter, a product announcement, a welcome email in dark mode and a weekly digest" width="100%">

**If this saves you an afternoon of fighting Outlook, please star the repo. It's the main way other people find it.**

</div>

---

## Why it exists

Getting an AI to write an email that looks good in a browser is easy. The trouble starts when you send it.

Outlook on Windows renders email with Microsoft Word. It drops the padding on your buttons, ignores `max-width`, and turns a flexbox layout into a single long column. Gmail sometimes removes your `<style>` block altogether. If the HTML is over about 102 KB, Gmail also cuts the email off partway through, usually somewhere above the unsubscribe link. The inbox preview shows "View in browser" where your opening line should be. Dark mode makes a dark logo disappear. And now and then an `href="#"` or an invented office address gets sent to 40,000 people.

None of this is new. Email developers have worked out a fix for each problem over the years. inbox-ready writes those fixes down as a method the agent follows every time:

- table layouts with inline CSS
- hidden tables and VML shapes that only Outlook sees
- styled alt text for when images are blocked
- a hidden preheader
- dark mode overrides
- a plain-text version

When the email is built, a set of scripts checks the result. It doesn't rely on the agent's word that it followed the rules.

## Before and after

<table>
<tr>
<td width="42%" valign="top">

**The brief you type**

> Use inbox-ready. We're launching **Leaf Scan** in the Pottlewick app next week.
> - Audience: users who opted into product news
> - Brand colour: teal `#14B8A6`. No logo yet.
> - Headline: "Find out what's wrong with a plant from one photo"
> - Photo, diagnosis in seconds, then a care plan with reminders. Over 300 problems. Free until 31 December.
> - Button "Try Leaf Scan", plus its link
> - Mailchimp. Pottlewick Ltd.

**What the skill caught**

- White text on `#14B8A6` has a contrast of only 2.49:1, so it moved to `#0F766E` (5.47:1).
- There was no logo, so it used a text wordmark. That still shows when images are blocked.
- There was no postal address, so it left `{{company_address}}` and asked for one instead of inventing it.
- The brief had three features, so the email has three. It didn't pad them out to four.

[Read the full worked example](examples/product-launch/brief.md)

</td>
<td width="58%" valign="top">

**The email you get back** (`email.html` and `email.txt`)

<img src="docs/screenshots/example-product-launch-desktop.png" alt="The finished Pottlewick Leaf Scan launch email" width="100%">

</td>
</tr>
</table>

## The templates

> **About these screenshots.** They're real renders of the files in this repo. They come from Chrome, a WebKit-style engine close to Apple Mail and Gmail on the web, with the merge tags filled in from [`docs/preview-data.json`](docs/preview-data.json). They are not Outlook captures. If you maintain this repo, please add real Gmail, Outlook and Apple Mail screenshots from Litmus or Email on Acid. [Here's how.](#adding-real-client-screenshots)

The sample brand in the templates, Tallyvane, is made up.

<table>
<tr>
<th>Newsletter</th>
<th>Product announcement</th>
</tr>
<tr>
<td><img src="docs/screenshots/newsletter-desktop.png" alt="Newsletter template" width="100%"></td>
<td><img src="docs/screenshots/announcement-desktop.png" alt="Announcement template" width="100%"></td>
</tr>
<tr>
<td>A lead story, then story cards two to a row that stack on a phone without needing media queries. A pull quote and a short list of links.</td>
<td>A large headline and one main button. A hero image, a grid of four features and a closing band that repeats the button.</td>
</tr>
<tr>
<th>Welcome</th>
<th>Digest</th>
</tr>
<tr>
<td><img src="docs/screenshots/welcome-desktop.png" alt="Welcome template" width="100%"></td>
<td><img src="docs/screenshots/digest-desktop.png" alt="Digest template" width="100%"></td>
</tr>
<tr>
<td>A personal greeting with one button to get started. Three numbered steps, then a sign-off from a real person.</td>
<td>Mostly text and no images, so nothing is lost when images are blocked. A row of figures, then a list that's quick to scan.</td>
</tr>
<tr>
<th>Event invitation</th>
<th>Win-back</th>
</tr>
<tr>
<td><img src="docs/screenshots/event-desktop.png" alt="Event invitation template" width="100%"></td>
<td><img src="docs/screenshots/winback-desktop.png" alt="Win-back template" width="100%"></td>
</tr>
<tr>
<td>A card with the date, place and format, a button to register, a calendar link, and an agenda with the times lined up.</td>
<td>A personal letter to people who've drifted away. What's changed since they left, one button, and an honest way out.</td>
</tr>
<tr>
<th>Receipt</th>
<th>One-question survey</th>
</tr>
<tr>
<td><img src="docs/screenshots/receipt-desktop.png" alt="Receipt template" width="100%"></td>
<td><img src="docs/screenshots/survey-desktop.png" alt="Survey template" width="100%"></td>
</tr>
<tr>
<td>Transactional, so it has no marketing unsubscribe. Order details, line items with the amounts lined up, totals and an invoice button.</td>
<td>One question and five numbers to click. Each number is a link, so one click answers it. Forms don't work in email.</td>
</tr>
</table>

### On a phone, in dark mode, and with images blocked

<table>
<tr>
<th>Phone (375px)</th>
<th>Dark mode</th>
<th>Images blocked</th>
</tr>
<tr>
<td width="28%"><img src="docs/screenshots/announcement-mobile.png" alt="The announcement on a phone" width="100%"></td>
<td width="36%"><img src="docs/screenshots/newsletter-dark.png" alt="The newsletter in dark mode" width="100%"></td>
<td width="36%"><img src="docs/screenshots/welcome-images-off.png" alt="The welcome email with images blocked" width="100%"></td>
</tr>
</table>

## Quick start

**1. Install the skill.** This makes it available in every project:

```bash
git clone https://github.com/iclectic/Tallyvane ~/.claude/skills/inbox-ready
```

To use it in one project only, clone it into that project's `.claude/skills/inbox-ready` folder instead.

**2. Ask Claude Code for an email in plain words:**

```text
Make a welcome email for our plant-care app. Brand colour #0F766E.
Button "Add your first plant" linking to https://yourbrand.com/onboarding. We use Klaviyo.
```

The skill picks up requests that mention an HTML email, a newsletter, an email template, a welcome email, a product announcement email, a responsive email or a Mailchimp or Klaviyo style email.

**3. You get back:**

- two files, `welcome.html` and `welcome.txt`, already inlined, checked and under the size limit
- a subject line and preheader
- a list of the `{{placeholders}}` that still need real values

The scripts need nothing installed apart from Python 3.8 or later.

## How the agent works through it

```
1 GATHER   type of email, audience, brand, headline, content, button and link, footer details
           It asks only for what's missing, and never invents links, prices or legal text.
2 CHOOSE   newsletter, announcement, welcome, digest, event, win-back, receipt or survey
3 APPLY    colour roles, a contrast check (with the maths shown), type and spacing
4 BUILD    nested tables, 600px wide, hidden Outlook tables and VML buttons, images at 2x, styled alt text
5 WRITE    plain copy with no em dashes and no stock AI phrases
6 INLINE   every style inline, a hidden preheader, the plain-text version
7 CHECK    validate.py, check_size.py and the quality checklist, then hand over the .html, the .txt and a to-do list
```

[`SKILL.md`](SKILL.md) has the full method, and [`references/copy-style.md`](references/copy-style.md) has the writing rules.

## What gets checked

| Rule | Checked by |
|---|---|
| Layout uses nested `<table role="presentation">`, with no flexbox, grid, floats or positioning | `validate.py` |
| All CSS is inline. The `<style>` block only adds extras. | `validate.py`, `inline_css.py` |
| Outlook gets its hidden tables and VML buttons | `validate.py` |
| Every image has a `width` attribute, `alt` text and `display:block`, and uses https | `validate.py` |
| `color-scheme` meta tags, dark mode overrides and a logo that swaps in dark mode | templates |
| A hidden preheader of 40 to 130 characters straight after `<body>` | `validate.py` |
| Under Gmail's 102 KB limit, allowing for link tracking | `check_size.py` |
| A visible unsubscribe link and a postal address in the footer (receipts excepted, as they're transactional) | `validate.py` |
| WCAG AA contrast for every pair of text and background colours | `contrast.py` |
| Figures that line up (tabular numbers), right-aligned money, and dates and plurals that read correctly | templates and the design system |
| No `href="#"`, no example.com links, and every unknown left as a `{{merge_tag}}` | `validate.py` and the method |
| No em dashes and no stock phrases such as "unlock", "seamless" or "elevate" in the copy | `validate.py` |

## Scripts

Everything is in [`scripts/`](scripts) and uses only the Python standard library.

```bash
python3 scripts/build.py email.src.html --out dist --name launch --minify   # inline, make the text, validate, check size
python3 scripts/validate.py dist/launch.html --text dist/launch.txt         # check against the compatibility rules
python3 scripts/check_size.py dist/launch.html                              # estimate whether Gmail will clip it
python3 scripts/inline_css.py email.src.html -o email.html                  # move <style data-inline> rules into style=""
python3 scripts/to_text.py email.html -o email.txt                          # make the plain-text version
python3 scripts/contrast.py --show-math "#FFFFFF" "#4F46E5"                 # WCAG contrast ratio, with the working
```

Here's what a build looks like:

```text
$ python3 scripts/build.py examples/product-launch/email.src.html --out examples/product-launch --name email
[1/4] inline     12 element(s) styled
[2/4] text       wrote examples/product-launch/email.txt (review and polish it)
[3/4] validate
      WARN  <img hero.png> has a relative/local src. Host it and use an absolute https URL before sending
      INFO  unresolved merge tags (fill them or map them to your ESP's syntax): company_address
      OK    preheader present as first element after <body>
      OK    size 18.1 KB (Gmail clips at 102 KB)
      OK    plain-text version present (1314 chars)
      OK    table layout + role=presentation + MSO conditionals present
[4/4] size
      raw 18.1 KB, ~20.1 KB after ESP link tracking (6 links); Gmail clips at 102 KB
```

## What's in the repo

```
inbox-ready/
├── SKILL.md                         the method the agent follows
├── references/
│   ├── email-compatibility.md       the rules for Outlook, Gmail and Apple Mail
│   ├── design-system.md             palettes, contrast maths, type, spacing and buttons
│   ├── template-library.md          which template to use when, and merge tags for each platform
│   └── copy-style.md                how to write copy that doesn't read as machine-made
├── templates/                       eight layouts, each as .html and .txt
├── assets/                          logos for light and dark mode, sample images, a palette sheet and SVG sources
├── scripts/                         build, validate, check_size, inline_css, to_text and contrast
│   └── dev/render.py                for maintainers: makes the PNG assets and screenshots
├── examples/product-launch/         brief.md, then email.src.html, then email.html and email.txt
└── docs/                            the banner image, screenshots and sample preview data
```

## Questions

**Does it really work in Outlook?**
The templates use the standard techniques for Outlook: hidden tables, VML buttons, widths set as attributes, and a font fallback that only Outlook reads. `validate.py` checks they're all there. It can't see the rendered result, though, so send a test or use Litmus before anything important goes out.

**Which email platforms does it work with?**
Any of them. The templates use neutral `{{snake_case}}` tags, and [`template-library.md`](references/template-library.md) shows the Mailchimp and Klaviyo equivalents.

**Can I use my own design?**
Yes. Give it your brand colours and fonts. The design system fits them into its colour roles and checks the contrast. You can also add your own template. The template library explains how.

**Do I need MJML?**
No. The output is plain HTML that you can paste into any platform's code editor.

## Adding real client screenshots

The screenshots in this README come from a browser. Captures from real email clients would be more convincing.

1. Send each file in `templates/` through Litmus or Email on Acid, or to real Gmail, Outlook 365 (Windows) and Apple Mail accounts. Host the images first, or fill in the values from `docs/preview-data.json`.
2. Save the captures as `docs/screenshots/<template>-<client>.png`, for example `newsletter-outlook-365.png`, at about 1200px wide.
3. Add a "Real clients" table to this README and open a pull request.

To regenerate the browser screenshots after changing a template:

```bash
python3 scripts/dev/render.py all    # needs Chrome. Pillow is optional, for trimming and the banner.
```

Other contributions are welcome too: new templates (password resets, abandoned baskets, shipping updates), tag mappings for more platforms, and extra checks for the validator.

## Licence

[MIT](LICENSE). Tallyvane, Pottlewick and Leaf Scan are made-up names used for the samples.

Some of the typography and number rules in the design system follow Emil Kowalski's design engineering notes ([emilkowalski/skills](https://github.com/emilkowalski/skills)), adapted for what email clients can do.

<div align="center">

**If inbox-ready saved you from Outlook, a star helps other people find it.**

</div>
