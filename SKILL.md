---
name: inbox-ready
description: Build a responsive HTML email from a short brief, ready to send. Covers newsletters, product announcement emails, welcome emails, digests, event invitations, win-back emails, receipts and survey emails, built to render in Gmail, Apple Mail and Outlook. Output is table-based HTML with inline CSS, Outlook (MSO/VML) fallbacks, dark mode support, a hidden preheader and a plain-text version. Use when the user asks for an HTML email, email template, newsletter, marketing email, responsive email, email design, a Mailchimp or Klaviyo style email, a welcome or onboarding email, a product announcement or launch email, a digest email, an event invitation, a re-engagement or win-back email, a receipt or order confirmation, or a feedback or survey email. Also use when an existing email breaks in Outlook or gets clipped by Gmail.
license: MIT
---

# inbox-ready

This skill turns a brief into two files: `<name>.html` and `<name>.txt`. The HTML uses tables for layout and inline CSS. It has Outlook fallbacks, dark mode styles and a preheader, and it stays under the size at which Gmail clips an email. The text file is the plain-text alternative that goes out with it.

Paths below are relative to this file.

| File | When to read it |
|---|---|
| `references/email-compatibility.md` | Every time, before you write any HTML. These rules win over design preferences. |
| `references/design-system.md` | When you pick colours, type sizes, spacing and buttons. |
| `references/template-library.md` | When you choose a layout. |
| `references/copy-style.md` | Before you write or edit any words that will appear in the email. |
| `templates/*.html`, `templates/*.txt` | Always start from one of these. Never start from a blank file. |
| `scripts/build.py` | Runs inlining, text conversion, validation and the size check in one go. |
| `scripts/validate.py`, `check_size.py`, `contrast.py`, `inline_css.py`, `to_text.py` | The individual checks. Python 3.8 or later, standard library only. |
| `examples/product-launch/` | A worked example, from brief to finished email. |

## Method

Work through the steps in order. Don't skip the last one.

### 1. Gather the brief

Pull these from the conversation and any files the user points you to.

| Field | Required | If it's missing |
|---|---|---|
| Type of email (newsletter, announcement, welcome, digest, event, win-back, receipt, survey or something else) | Yes | Ask. |
| Audience, and how they know the sender | Yes | Ask. |
| Brand name, colours and logo | Yes | Ask for the name. For colours, offer the default Indigo palette. With no logo, use a styled text wordmark and say that you did. |
| Subject line and preheader | Yes | Draft both from the content and label them as drafts. |
| Headline and body content | Yes | Ask for the facts. You can write and tidy the copy, but only from facts the user has given you. |
| Main call to action: the button label and its link | Yes | Ask for the URL. Until you have it, use `{{cta_url}}`. |
| Footer: company name, postal address, how unsubscribing works (usually the email platform), why the reader is getting this | Yes | Use `{{company_address}}` and `{{unsubscribe_url}}` placeholders. Never make these up. |
| Images, with hosted URLs | No | Keep the template's image slot with `{{hero_image_url}}` and good alt text, or remove the row. |
| Email platform (Mailchimp, Klaviyo, SendGrid and so on) | No | Keep the `{{snake_case}}` merge tags. |

Ask for everything that's missing in one short message, as a checklist, and then carry on. If the user says "just make something", go ahead and mark every gap with a placeholder.

Never invent links, prices, discounts, dates, statistics, testimonials, people's names or job titles, addresses, or legal wording. Anything you don't know becomes a `{{placeholder}}` and goes on the list you hand back at the end.

### 2. Choose a template

Open `references/template-library.md` and pick `newsletter`, `announcement`, `welcome`, `digest`, `event`, `winback`, `receipt` or `survey` using its decision table. Copy that template into the output file. It already meets every compatibility rule. Tell the user which one you picked and why, in a sentence. You can move blocks between templates because they share the same skeleton.

### 3. Apply the design system

Use `references/design-system.md`.

- Map the brand colours onto the roles: `primary`, `ink`, `muted`, `canvas`, `surface`, `tint` and `link`. If the brand has one colour, that's `primary`. Keep the default neutrals for the rest.
- Check the contrast of every text and background pair you change. For example, run `python3 scripts/contrast.py "#FFFFFF" "#<primary>"`. The ratio must be at least 4.5. If a brand colour fails as a button fill, darken it, or use `ink` for the button and keep the brand colour for accents. Tell the user what you changed and why.
- Update the dark mode values in the `<style>` block in `<head>`, such as the `.dm-link` colour, to match the new palette.
- Keep the type scale and spacing as they are. Use one main call to action.

### 4. Build within the compatibility rules

Replace the sample content with the brief, one section at a time, following `references/email-compatibility.md`. The templates' sample brand, Tallyvane, is made up. None of its copy should survive into the user's email.

- Lay everything out with nested `<table role="presentation" cellpadding="0" cellspacing="0" border="0">`. Keep the 600px width, the centring and the MSO ghost table.
- Buttons have two halves: a VML `v:roundrect` for Outlook and a padded `<a>` for everything else. When you change a button, change the URL, label and colour in every place it appears. That means the VML `href`, `fillcolor` and `width`, the cell's `bgcolor`, and the `<a>` tag's `href` and background.
- Every `<img>` needs an absolute https `src`, a `width` attribute, `alt` text and `display:block`, and should point to an image at twice the display size. Headlines, offers and buttons stay as live text. Never put them inside an image.
- Use the web-safe font stacks and px units. No flexbox, grid, floats or positioning.
- If the brief doesn't need a block, delete it. Don't fill it with invented content. Duplicate repeating rows (story cards, digest items, steps) as needed.

### 5. Write and check the copy

Follow `references/copy-style.md`. Write the way a careful person at the company would write to one customer. Use short sentences that follow on from each other, no em dashes, and no stock phrases like "unlock", "seamless" or "elevate". Read it back once as the recipient. Every sentence should tell them something, or help them decide whether to click.

### 6. Inline the CSS, then add the plain text and preheader

- All styling has to end up inline. If you wrote class-based rules to save time, put them in `<style data-inline>` and run:
  ```bash
  python3 scripts/build.py email.src.html --out out --name <name> --minify
  ```
  This writes `out/<name>.html` and `out/<name>.txt` and runs the validation and size checks. If you edited an already-inlined template directly, run it anyway. There's nothing to inline, but it still makes the text version and the reports.
- The preheader is the hidden `<div>` straight after `<body>`. Give it 40 to 130 characters that add to the subject line rather than repeat it. Keep the run of `&#847;&zwnj;&nbsp;` after it.
- Open the generated `.txt` and edit it into something a person would actually send. That means a headline, short paragraphs, each link as `Label (URL)`, and a footer with the unsubscribe link and address. The templates' own `.txt` files show the target.
- Set `<title>` to the subject line.

### 7. Check everything, then hand it over

Run:
```bash
python3 scripts/validate.py out/<name>.html --text out/<name>.txt
python3 scripts/check_size.py out/<name>.html
```

Fix every ERROR. Read every WARN. Image paths that aren't hosted yet are expected, and you should tell the user about them. Dash and phrasing warnings mean the copy needs another pass. Then go through the quality bar.

**Quality bar. Every item must be true.**

- [ ] **Gmail, Apple Mail and Outlook:** the layout uses tables with `role="presentation"`, all CSS is inline, the MSO ghost table and VML buttons are in place, and there's no flexbox, grid or floats.
- [ ] **Images off:** no text inside images, alt text is styled, image cells have a `bgcolor`, and the logo's alt text is the brand name.
- [ ] **Preheader:** the first element after `<body>`, 40 to 130 characters.
- [ ] **Plain text:** included, and read through by you.
- [ ] **Size:** under Gmail's 102 KB limit including link tracking. Aim for under 90 KB.
- [ ] **Unsubscribe:** visible and linked in the footer, next to a postal address or its placeholder. The one exception is a strictly transactional email such as a receipt, marked with `<body data-email-type="transactional">`.
- [ ] **Contrast:** at least 4.5:1 for every text pair, in light and dark mode.
- [ ] **Numbers:** figures in rows and columns use `tabular-nums`, money is right-aligned, dates and plurals read correctly.
- [ ] **Mobile:** 600px maximum width, columns stack, body text at least 16px, buttons at least 44px tall.
- [ ] **Dark mode:** `color-scheme` meta tags present, and the `prefers-color-scheme` and `[data-ogsc]` styles updated for the palette.
- [ ] **Copy:** no em dashes, no stock AI phrasing, no claims the brief didn't make.
- [ ] **Nothing made up:** no invented links, prices or legal text. Every unknown is a `{{placeholder}}`.

**What to give the user**

1. The two files, `<name>.html` and `<name>.txt`, saved where the user asked. If they didn't say, use `./emails/<name>/`.
2. The subject line and preheader, marked as drafts if you wrote them.
3. A list of every remaining `{{tag}}` and what it needs. `validate.py` prints them.
4. The validation results and size, reported honestly.
5. One line on testing: send it to real Gmail, Outlook and Apple Mail accounts, or run it through Litmus or Email on Acid. `validate.py` checks the structure. It can't see how the email looks.

## Fixing an existing email

Start at step 3. Run `validate.py` on the user's file first. Fix the errors: swap div or flexbox layouts for tables, add ghost tables, rebuild buttons in the two-part form, and inline the CSS with `inline_css.py --all`. Then go through step 7.

## Things not to do

- Don't start from a blank file or a web page layout.
- Don't use div layouts, CSS grid or flexbox, background images without a VML fallback, SVG or base64 images, web fonts without a fallback, JavaScript, forms or video.
- Don't put the only copy of the headline or the call to action inside an image.
- Don't ship `href="#"`, example.com links or legal wording you wrote yourself.
- Don't tell the user it "renders perfectly everywhere". Say it follows the cross-client rules and passed validation, and that a test send is the final check.
