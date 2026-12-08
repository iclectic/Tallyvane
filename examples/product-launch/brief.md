# Worked example: a product launch

## The brief, as the user typed it

> Use inbox-ready. We're launching **Leaf Scan** in the Pottlewick app next week and I need the announcement email.
>
> - Audience: existing Pottlewick users who opted into product news
> - Brand: Pottlewick. Our colour is teal `#14B8A6`. No logo file yet.
> - Headline idea: "Find out what's wrong with a plant from one photo"
> - What it does: take a photo of a struggling plant, get a diagnosis in a few seconds, then a step-by-step care plan with reminders. Recognises more than 300 common problems (pests, over- and under-watering, light, nutrients).
> - Free for everyone until 31 December.
> - Button: "Try Leaf Scan", linking to https://pottlewick.example/app/leaf-scan
> - Also link "How Leaf Scan works" to https://pottlewick.example/blog/leaf-scan
> - Hero image: `hero.png`, attached. We'll upload it to our CDN.
> - Subject: "Meet Leaf Scan 🌿"
> - We send with Mailchimp. Company: Pottlewick Ltd.

Pottlewick and Leaf Scan are made up. `.example` is a reserved domain that can never be registered, so the links stand in safely for real ones.

---

## What the skill did

### 1. Gathered the brief

Everything required was there apart from the **postal address**, which anti-spam law requires in the footer. The skill asked for it once. The user said they'd add it later, so it stays as `{{company_address}}`. There was no preheader, so the skill drafted one and marked it as a draft. There was no logo either, so the skill used a styled text wordmark, which has the side benefit of still showing when images are blocked.

### 2. Chose a template

It picked `announcement.html`, because the email is about one product with one action. The feature grid in the template has four items. The brief gave three facts, so the skill used three items. It didn't invent a fourth to fill the space.

### 3. Applied the design system

The brand teal fails as a button colour:

```
$ python3 scripts/contrast.py "#FFFFFF" "#14B8A6"
#FFFFFF on #14B8A6: 2.49:1  FAIL
$ python3 scripts/contrast.py "#FFFFFF" "#0F766E"
#FFFFFF on #0F766E: 5.47:1  AA
```

So it switched to the **Evergreen** palette. Buttons and links use `#0F766E`, a darker teal from the same family. The original `#14B8A6` appears as the accent bar beside each feature, where contrast doesn't matter. The dark mode link colour became `#5EEAD4`.

### 4 to 6. Built, wrote the copy, inlined and made the text version

The email was written as [`email.src.html`](email.src.html), with a small `<style data-inline>` block for the repeated feature styles. Then:

```
$ python3 scripts/build.py examples/product-launch/email.src.html --out examples/product-launch --name email
```

This produced [`email.html`](email.html), with everything inlined, and [`email.txt`](email.txt), which was then tidied by hand.

### 7. Checked it and handed it over

This is the message the user got back:

> **Subject:** Meet Leaf Scan 🌿
> **Preheader (draft):** Leaf Scan is in the app now, and it's free for everyone until the end of December.
>
> The layout is built from tables with inline CSS, and it includes the Outlook fallbacks. It reads properly with images turned off. The plain-text version is included. It's 18 KB, well under Gmail's 102 KB limit. The unsubscribe link uses Mailchimp's `*|UNSUB|*` tag. Every colour pair passes WCAG AA.
>
> **Two things are still needed before you send it:**
> - Your postal address in place of `{{company_address}}`. The law requires it in the footer.
> - Upload `hero.png` to your CDN and change `src="hero.png"` to its full https address.
>
> Send yourself a test in Gmail, Outlook and Apple Mail, or run it through Litmus, before the real send.
