# Template library

There are eight layouts in `templates/`. Each is a complete HTML file with its CSS already inlined, plus a matching `.txt`. They share one skeleton: the same head, dark mode styles, preheader, ghost table and footer. That means you can move blocks from one to another.

All the sample copy belongs to **Tallyvane**, a made-up analytics company. Replace every word, image and `{{merge_tag}}` with what's in the user's brief. The links are `{{placeholders}}` on purpose. Never replace them with URLs you've made up.

## Choosing a template

| If the email is… | Use | Why |
|---|---|---|
| A regular editorial send with several stories | `newsletter.html` | A lead story, story cards two to a row, and quick links. It works for anywhere from 3 to 8 items. |
| About one big thing: a launch, a feature, an event or a sale | `announcement.html` | One message, a large headline, a hero image, one call to action and a grid of features to back it up. |
| The first email after someone signs up or buys | `welcome.html` | A personal greeting, three numbered steps, one button to get started, and a sign-off from a real person. |
| A roundup of lots of small items, such as activity, links or changes | `digest.html` | Mostly text and no images, so it still works when images are blocked. A row of figures, then a list that's easy to scan. |
| An invitation to an event, in person or online | `event.html` | A details card (when, where, format), a button to register, a calendar link and a timed agenda. |
| A note to people who've stopped using the product | `winback.html` | Reads like a personal letter. What's changed since they left, one button, and an honest way out. |
| A receipt or order confirmation | `receipt.html` | Transactional. Order details, a line-item table with aligned figures, totals, the billing address and an invoice button. |
| A request for feedback | `survey.html` | One question with a row of linked numbers. One click answers it, because forms don't work in email. |

If you're still not sure, count the actions you want the reader to take. If there's **one**, use the announcement or the welcome. If there are **several of equal weight**, use the newsletter. If there are **lots of small links**, use the digest. If the email confirms something the reader did, such as a payment, use the receipt, and keep anything promotional out of it.

---

## `newsletter.html`

**Use it for** weekly or monthly newsletters, blog roundups, community updates and company news.
**Don't use it** when there's a single launch (use the announcement) or more than ten small items (use the digest).

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | 40 to 130 characters |
| 2 | Header | The logo, with light and dark versions, and an issue label such as `Issue 24 · {{issue_date}}` |
| 3 | Lead story | An inset image (520 × 280), an eyebrow, an H1, two paragraphs and a text link |
| 4 | Divider | A 1px row in the `border` colour |
| 5 | Story cards | An H2, then two columns, each with a thumbnail (248 × 160), an H3, a summary and a link. They stack on mobile without media queries. Copy the row for four or six stories. |
| 6 | Callout | A `tint` cell with a quote or a tip, and who said it |
| 7 | Quick links | Three to five text links in a list |
| 8 | Call to action | A primary button. Optional, for example "Share the Letter" or "Join the event". |
| 9 | Footer | Social links, why the reader is getting this, the address, and the unsubscribe and preferences links |

## `announcement.html`

**Use it for** product and feature launches, pricing changes, event invitations, sales and major company news.
**Don't use it** when the content is a set of unrelated items.

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | Adds the main benefit to what the subject line says |
| 2 | Header | The logo, centred |
| 3 | Hero | An eyebrow pill ("New in…"), a display headline at 36/44, a lede, the primary button and an inset image |
| 4 | Feature grid | An H2, then a two-by-two grid. Each item has an accent bar, an H3 and one sentence. |
| 5 | Detail | A short paragraph and a secondary link, for example to the documentation or the release notes |
| 6 | Closing call to action | A dark band with a one-line reminder and the primary button again |
| 7 | Footer | The same in every template |

## `welcome.html`

**Use it** after someone signs up, creates an account, makes a purchase or joins a community.
**Don't use it** for an audience who already know you (use the newsletter).

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | What happens next |
| 2 | Header | The logo |
| 3 | Hero | An inset illustration, an H1 with `{{first_name}}` (make sure the platform falls back to something like "there"), and a short, friendly intro |
| 4 | Call to action | The one thing to do first |
| 5 | Steps | Three numbered rows, each with a number badge, an H3 and a sentence |
| 6 | Help callout | A `tint` cell inviting the reader to reply. Only promise the support the user has confirmed they offer. |
| 7 | Sign-off | A real name and role from the brief. Never make up a person. |
| 8 | Footer | The same in every template |

## `digest.html`

**Use it for** weekly activity summaries, curated link roundups, changelog summaries, team or community digests, and alert summaries.
**Don't use it** when you want the email to have emotional impact. It deliberately has no hero image.

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | Lead with the most interesting change or figure |
| 2 | Header | The logo, the digest's name and `{{date_range}}` |
| 3 | Figures | Three columns, each a large number with a label. Only use figures from the brief or the user's data. |
| 4 | Items | A repeating block with a category label, a linked H3 title, a line of detail (source and time) and a one or two line summary. Four to ten items. |
| 5 | Divider and "See all" | A text link to the full list |
| 6 | Settings line | How often the digest arrives, with a link to change it |
| 7 | Footer | The same in every template |

## `event.html`

**Use it for** meetups, webinars, launch events, workshops and conferences.
**Don't use it** for a recording or write-up after the event (use the newsletter).

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | What the event is and what the reader gets from it |
| 2 | Header | The logo, centred |
| 3 | Hero | An eyebrow ("You're invited"), an H1 with the event's name and a short description |
| 4 | Details card | A `tint` card with label and value rows: when, where and format. Date, time and venue are always placeholders until the user gives them. |
| 5 | Register | The primary button, then an "add to your calendar" text link. The calendar link needs a hosted `.ics` file or a calendar service URL from the user. |
| 6 | Agenda | Rows with the time in a fixed-width column (tabular figures), the session title and the speaker |
| 7 | Callout | What happens if they can't come, for example a recording. Only promise one if the brief does. |
| 8 | Footer | The same in every template |

Write times the way the audience reads them (18:00 in the UK, 6pm in the US) and include the time zone if people attend online.

## `winback.html`

**Use it for** people who haven't logged in or bought anything for a while.
**Don't use it** as a discount blast. If the brief includes an offer, state it plainly and give its end date.

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | Says what's changed, and that it's easy to stop these emails |
| 2 | Header | The logo |
| 3 | Opening | An H1 with `{{first_name}}`, when they were last active (`{{last_login_date}}`, only if the platform provides it), and a plain sentence that it's fine if they've moved on |
| 4 | What's new | Three short items, each with a dot, an H3 and a sentence. Only list real changes from the brief. |
| 5 | Call to action | One button back into the product |
| 6 | Personal note | An invitation to reply, signed by a real person from the brief |
| 7 | Footer | The same in every template. The unsubscribe link matters more than usual here. |

## `receipt.html` (transactional)

**Use it for** payment receipts, order confirmations and subscription renewals.
**Don't use it** for anything with a marketing purpose. The `<body>` carries `data-email-type="transactional"`, which tells `validate.py` not to require an unsubscribe link. That only holds if the email is strictly about the transaction, so no promotions or "you might also like" blocks.

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | Confirms the payment and says what's inside |
| 2 | Header | The logo |
| 3 | Confirmation | An H1 confirming what happened, and a sentence telling the reader whether they need to do anything |
| 4 | Order details | A `tint` card with the receipt number, date and payment method |
| 5 | Line items | A table: item name with a detail line on the left, the amount right-aligned in tabular figures. Then subtotal, tax and total. Every amount is a placeholder. Never work out or invent a price. |
| 6 | Billed to | Name and address placeholders |
| 7 | Invoice | A button to download the invoice |
| 8 | Help | Where to go with questions about the charge |
| 9 | Footer | The transactional version: billing and browser links, the address, and no marketing unsubscribe |

## `survey.html`

**Use it for** quick feedback: rating a feature, a digest, a support conversation or an event.
**Don't use it** for long surveys. Link to a proper form instead, using the announcement layout.

| # | Section | Notes |
|---|---|---|
| 1 | Preheader | How long it takes (one click) and why it matters |
| 2 | Header | The logo |
| 3 | Question | An eyebrow ("One question"), the question as the H1, and a sentence of context |
| 4 | Scale | Five linked cells, 56px square, each linking to `{{rating_url}}?score=N`. Labels underneath say what 1 and 5 mean. Five fits a phone screen. An 11-point NPS scale doesn't, so split it into two rows if the user needs one. |
| 5 | Reassurance | That one click records the answer, and that a comment is optional |
| 6 | Why we're asking | A short, honest reason |
| 7 | Footer | The same in every template |

The page behind `{{rating_url}}` must record the score from the link itself. Some email security scanners open every link in a message, so ask the user to make sure their survey tool ignores those automatic clicks (most do) or asks the reader to confirm.

---

## Shared building blocks

| Block | Where to find it | Notes |
|---|---|---|
| Head, with the dark mode and mobile `<style>` | The top of any template | If you change the palette, update the dark mode values here too. |
| Preheader | The first `<div>` in `<body>` | Replace the text and keep the spacer characters after it. |
| Light and dark logo swap | The header of any template | Both PNGs at twice the display size |
| Button | The `announcement.html` hero | Change the colour in three places: `bgcolor`, the VML `fillcolor` and the `<a>` background. |
| Two columns | The `newsletter.html` story cards and the `announcement.html` feature grid | |
| Three columns | The `digest.html` figures | |
| Callout | `newsletter.html`, `welcome.html` and `event.html` | |
| Label and value card | `event.html` details, `receipt.html` order details | |
| Timed list | `event.html` agenda | Fixed-width time column with tabular figures |
| Line-item table with totals | `receipt.html` | Right-aligned amounts with tabular figures |
| Linked rating scale | `survey.html` | |
| Divider | Any template | |
| Footer | Any template | Identical in all the marketing templates. `receipt.html` has the transactional version. |

## Merge tags

The templates use `{{snake_case}}` placeholders. Map them to the user's email platform before sending.

| Tag | What it is | Mailchimp | Klaviyo |
|---|---|---|---|
| `{{first_name}}` | The recipient's first name | `*\|FNAME\|*` | `{{ first_name\|default:'there' }}` |
| `{{unsubscribe_url}}` | One-click unsubscribe | `*\|UNSUB\|*` | `{% unsubscribe_url %}` |
| `{{preferences_url}}` | Preference centre | `*\|UPDATE_PROFILE\|*` | `{% manage_preferences_url %}` |
| `{{view_in_browser_url}}` | Web version | `*\|ARCHIVE\|*` | `{% web_view_url %}` |
| `{{company_address}}` | Postal address | `*\|LIST:ADDRESSLINE\|*` | `{{ organization.full_address }}` |
| Everything else, such as `{{cta_url}}` and `{{story_1_url}}` | Real URLs from the brief | | |

Platforms change their tag syntax from time to time, so check the platform's current documentation before sending. If the user hasn't said which platform they use, leave the `{{snake_case}}` tags in and list them when you hand the email over.

## Adding a template

1. Copy the existing template closest in shape to what you need.
2. Keep the head, the preheader, the wrapper with its ghost table, and the footer.
3. Rebuild the middle from the blocks above.
4. Run `python3 scripts/validate.py templates/new.html` and fix everything until there are no errors.
5. Generate the `.txt`, edit it by hand, and add a section for the new template to this file.
