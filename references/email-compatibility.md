# Email compatibility: the hard rules

HTML email isn't web development. Three quite different rendering engines have to be satisfied at the same time.

| Client | Engine | What it does to your email |
|---|---|---|
| **Outlook for Windows** (2016 to 2021, classic 365) | Microsoft **Word** | Ignores `max-width`, `border-radius`, CSS background images and `display:inline-block` layouts, and most CSS on `<div>` and `<a>`. It reads HTML attributes such as `width`, `bgcolor` and `align`, and it understands VML and `<!--[if mso]>` comments. |
| **Gmail** (web, iOS, Android) | Sanitiser plus WebKit/Blink | Renames classes. Sometimes removes the whole `<style>` block: for non-Google accounts in the Gmail app, in forwards, and whenever there's a CSS syntax error. Ignores `prefers-color-scheme`. Clips HTML over about 102 KB. The apps apply their own dark mode. |
| **Apple Mail** (macOS, iOS) | WebKit | The most capable of the three. Supports media queries and `prefers-color-scheme`. Rescales your layout unless you tell it not to. |

`scripts/validate.py` checks or flags every rule below. **If a rule here conflicts with a design preference, the rule wins.**

---

## 1. Document skeleton

Copy this exactly.

```html
<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="x-apple-disable-message-reformatting">
  <meta name="format-detection" content="telephone=no, date=no, address=no, email=no, url=no">
  <meta name="color-scheme" content="light dark">
  <meta name="supported-color-schemes" content="light dark">
  <title>Same as the subject line</title>
  <!--[if mso]>
  <noscript><xml><o:OfficeDocumentSettings><o:AllowPNG/><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
  <style>td,th,div,p,a,h1,h2,h3,h4,span{font-family:Arial,Helvetica,sans-serif;}</style>
  <![endif]-->
  <style>
    /* extras only: the email must look right without this block */
  </style>
</head>
<body id="body" style="margin:0;padding:0;...">
  <!-- first child: the hidden preheader -->
  <!-- second: the full-width wrapper table -->
</body>
</html>
```

What each line is for:

- `xmlns:v` and `xmlns:o` are needed for VML buttons and background images in Outlook.
- `x-apple-disable-message-reformatting` stops iOS Mail shrinking a 600px layout.
- `format-detection` stops iOS turning dates and addresses into blue links.
- The `color-scheme` meta tags opt the email into dark mode, so clients use your dark styles instead of guessing.
- The `PixelsPerInch` block stops Outlook scaling images oddly on high-DPI Windows screens.
- The MSO `font-family` rule stops Outlook falling back to Times New Roman when a web font comes first in the stack.

## 2. Layout: nested tables, never divs, flexbox or grid

- Build every layout from `<table role="presentation" cellpadding="0" cellspacing="0" border="0">`.
  - `role="presentation"` stops screen readers announcing "table, 3 rows, 2 columns".
  - `cellpadding`, `cellspacing` and `border` set to `0` remove Outlook's default gaps.
- Put spacing in `<td style="padding:...">`. Never use margin on tables or cells, because Outlook ignores it. Margin on `<p>` and `<h1>` is fine as long as you set it explicitly, for example `margin:0 0 16px`.
- Never use these for layout: `display:flex`, `display:grid`, `float`, `position:absolute` or `position:fixed`, or CSS columns. `validate.py` reports them as errors.
- A `<div>` is allowed in three places only: the preheader, the dark mode logo swap, and the column wrappers in section 4. Each has an MSO table around it.

## 3. Width: about 600px, centred, with a ghost table for Outlook

Modern clients get a fluid container with a `max-width`. Outlook ignores `max-width`, so it gets a fixed 600px "ghost table" that only it can see.

```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#F4F5F7" style="background-color:#F4F5F7;">
  <tr><td align="center" style="padding:24px 12px;">
    <!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" align="center"><tr><td><![endif]-->
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;margin:0 auto;">
      ... content rows ...
    </table>
    <!--[if mso]></td></tr></table><![endif]-->
  </td></tr>
</table>
```

- The content is 600px wide, or 552px inside 24px gutters. Never go wider than 640px.
- Always use px. Outlook ignores `rem`, `em` and `vw` for sizing, and handles `%` on images inconsistently.

## 4. Columns that stack on mobile

Some Gmail contexts drop media queries, so columns have to stack without them. This is often called a hybrid or "spongy" layout.

```html
<tr><td align="center" style="padding:0 12px;font-size:0;">
  <!--[if mso]><table role="presentation" width="576" cellpadding="0" cellspacing="0" border="0"><tr><td width="288" valign="top"><![endif]-->
  <div style="display:inline-block;width:100%;max-width:288px;vertical-align:top;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr><td style="padding:0 12px 24px;font-size:16px;"> column 1 </td></tr>
    </table>
  </div>
  <!--[if mso]></td><td width="288" valign="top"><![endif]-->
  <div style="display:inline-block;width:100%;max-width:288px;vertical-align:top;"> ... column 2 ... </div>
  <!--[if mso]></td></tr></table><![endif]-->
</td></tr>
```

- `font-size:0` on the parent removes the gap that whitespace leaves between inline-block elements. Set the font size again inside each column.
- Once the screen is narrower than about 576px, two 288px blocks can't sit side by side, so they wrap. No media query is needed.
- Outlook sees an ordinary table with two cells.

## 5. CSS: inline everything

- **Every visual style goes in a `style="..."` attribute on the element.** Assume the `<style>` block in `<head>` will be deleted.
- Use the `<head>` `<style>` block only for extras: mobile media queries, dark mode, `:hover`, link resets (`a[x-apple-data-detectors]`, `u + #body a`) and `@font-face` web fonts.
- Writing with classes is fine if you put those rules in `<style data-inline>` and run `scripts/inline_css.py` or `scripts/build.py`. `validate.py` reports an error if a `data-inline` block is still there.
- Use longhand properties where Outlook is fussy: `background-color` rather than `background`, and separate `padding-top`, `padding-right` and so on if the values differ. Use 3 or 6 digit hex colours only, not `rgb()`, `hsl()` or CSS variables.
- Repeat important values as attributes: `bgcolor="#..."` on tables and cells, `width="..."` on tables, cells and images, and `align` and `valign` on cells.
- Don't depend on `border-radius` (Outlook shows square corners, which is fine), `box-shadow`, `opacity`, CSS gradients, `transform`, `:nth-child`, CSS variables, `calc()` or inline `!important`.

## 6. Outlook fallbacks (MSO)

| What you need | How to do it |
|---|---|
| Centre a fixed-width layout | Ghost table, as in section 3. |
| Columns | Ghost table cells, as in section 4. |
| A button | The two-part button in section 7. Never a styled `<a>` on its own, because Outlook drops its padding and background. |
| A background image | Avoid it unless it's decoration. If you must use one, add VML (`<v:rect fill="true"><v:fill type="frame" src="..." color="#hex"/>`) and always a `bgcolor` that keeps the text readable on its own. |
| Rounded corners | Accept square corners in Outlook. Only buttons get VML `arcsize`. |
| Line height | Set `line-height` in px on every text cell, and add `mso-line-height-rule:exactly;` to headings. |
| Hide something from Outlook | Wrap it in `<!--[if !mso]><!-- --> ... <!--<![endif]-->` or add `mso-hide:all;`. |
| Show something only in Outlook | `<!--[if mso]> ... <![endif]-->` |
| Fonts | Outlook ignores web fonts, and falls back to Times New Roman if it doesn't recognise the first font in the stack. The MSO style block in section 1 prevents this. |

## 7. Buttons that survive Outlook

A VML shape for Outlook, and a padded link for everything else.

```html
<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="left">
  <tr>
    <td align="center" bgcolor="#4F46E5" style="border-radius:8px;background-color:#4F46E5;">
      <!--[if mso]>
      <v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word"
        href="{{cta_url}}" style="height:48px;v-text-anchor:middle;width:220px;" arcsize="17%" stroke="f" fillcolor="#4F46E5">
        <w:anchorlock/>
        <center style="color:#FFFFFF;font-family:Arial,sans-serif;font-size:16px;font-weight:bold;">Start your trial</center>
      </v:roundrect>
      <![endif]-->
      <!--[if !mso]><!-- -->
      <a href="{{cta_url}}" target="_blank" style="display:inline-block;padding:14px 28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;font-size:16px;line-height:20px;font-weight:600;color:#FFFFFF;text-decoration:none;border-radius:8px;background-color:#4F46E5;">Start your trial</a>
      <!--<![endif]-->
    </td>
  </tr>
</table>
```

- Use the same URL in both `href` attributes. A rough VML `width` is the label length multiplied by 9px, plus 56px, with a minimum of 160px. Keep the height between 44px and 52px so it's easy to tap.
- `arcsize` is the radius divided by the height. 8 divided by 48 is about 17%.
- The whole cell has a `bgcolor`, so even if the VML fails, the button still looks like a button.

## 8. Fonts

- Default body stack: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`
- Serif stack, for editorial newsletters: `Georgia, 'Times New Roman', Times, serif`
- Monospace, for code and figures: `'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace`
- An optional web font can go in `<head>`, for example `<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">`, followed by `font-family:'Inter', <system stack>`. Apple Mail and a few others will use it. **Gmail and Outlook won't**, so most readers see the system stack. Design for that.
- Minimum sizes: 16px for body text and 13px for small print. iOS enlarges anything under 13px.

## 9. Images

Every `<img>` needs all of this:

```html
<img src="https://cdn.yourbrand.com/email/hero@2x.png" width="600" height="300" alt="Describe the image, or use an empty alt for decoration"
     style="display:block;width:100%;max-width:600px;height:auto;border:0;outline:none;text-decoration:none;
            font-family:Arial,sans-serif;font-size:16px;color:#1A1D29;">
```

- A `width` **attribute** for Outlook, plus `max-width` and `width:100%` in the style for mobile.
- `display:block` removes the 3 to 4px gap that Gmail and Outlook leave under images.
- Always include `alt`, and style it with a font, size and colour on the `<img>`. When images are blocked, the reader sees branded text instead of a broken box.
- Supply images at **twice the display size**: a 600px slot gets a 1200px file. Compress them, ideally under 200 KB each. Use PNG for logos and JPG for photos. In an animated GIF, the first frame has to work on its own, because Outlook only shows that one.
- Use absolute **https** URLs on a server you control. Never `file://`, never relative paths, and never base64 data URIs. Gmail removes base64 images, and they count towards the clipping limit.
- Don't use SVG in `<img>`. Gmail and Outlook won't show it. Export a PNG instead.

### Designing for images off

Outlook on desktop and many corporate mail systems block images by default, so the email has to make sense without them.

- Never put the headline, the offer or the call to action inside an image. Keep them as live text.
- Give cells behind images a `bgcolor`, so an empty box still looks deliberate.
- Make the logo's alt text the brand name, styled like a wordmark.

## 10. Dark mode

Clients handle dark mode in one of three ways, and you can't choose which.

1. **No change.** Some clients show the email as it is.
2. **Partial inversion** (Outlook.com, the Gmail app on Android). Light backgrounds turn dark and dark text turns light. The client guesses the colours.
3. **Full inversion** (Gmail on iOS, the Outlook apps). Almost everything is inverted, whatever your CSS says.

Only Apple Mail, Outlook for macOS and iOS, and a few others respect `@media (prefers-color-scheme: dark)`. So:

- Pick a palette that survives inversion. Avoid pure black on pure white in brand images, avoid text inside images, and give logos a transparent background with a light outline, or provide a dark version.
- Add an explicit dark theme with classes (`.dm-bg`, `.dm-text` and so on) inside `@media (prefers-color-scheme: dark)`, using `!important`. Repeat the selectors with `[data-ogsc]` for text and `[data-ogsb]` for backgrounds, which covers Outlook.com.
- Swap the logo for a light version where the client supports it. The templates do this with a `display:none` div that the dark mode media query reveals.
- Keep the brand fill on buttons, and check the label still has a contrast of at least 4.5:1 in both themes.

## 11. Preheader

The preheader is the first element after `<body>`: hidden text that inboxes show next to the subject line.

```html
<div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all;color:transparent;">
  Your preheader: 40 to 130 characters that add to the subject line.
  &#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp; ... (repeat about 40 times)
</div>
```

The run of `&#847;&zwnj;&nbsp;` at the end stops clients pulling body text, such as "View in browser | Logo", into the preview.

## 12. Gmail's 102 KB limit

If an email's HTML is larger than about 102 KB, Gmail cuts it off and shows a "View entire message" link. Everything below the cut is hidden, **including the unsubscribe link and any tracking pixel**.

- Keep the file **under about 90 KB** before sending. Your email platform rewrites every link for click tracking, adding 60 to 150 bytes each.
- Run `python3 scripts/check_size.py email.html`.
- The biggest savings come from removing repeated inline styles on wrapper elements, removing comments (`build.py --minify`), and cutting sections. Linked images don't count towards the size. Base64 images do, which is another reason never to use them.

## 13. Footer and compliance

Every email needs these:

- A **visible** unsubscribe link. Use `{{unsubscribe_url}}` or your platform's own tag: Mailchimp `*|UNSUB|*`, Klaviyo `{% unsubscribe %}`, SendGrid `<%asm_group_unsubscribe_raw_url%>`, Postmark `{{{ pm:unsubscribe }}}`.
- The sender's **postal address**, which CAN-SPAM requires. Use the `{{company_address}}` placeholder until the user gives you the real one.
- A line explaining why the reader is getting the email, for example "You're getting this because you signed up at …". Only use facts the user has given you.
- **Never make up** legal wording, addresses, prices, dates, URLs or claims. Use `{{merge_tags}}` and list them for the user.
- Transactional emails, such as receipts, order confirmations and password resets, can leave out the marketing unsubscribe. Mark them with `<body data-email-type="transactional">` so `validate.py` knows. A transactional email must stay about the transaction: no promotions, no "you might also like". If marketing content creeps in, it's a marketing email again and needs the unsubscribe link.
- Every other template in this skill (newsletter, announcement, welcome, digest, event, win-back, survey) is marketing, so always include the unsubscribe link in those.

## 14. Not allowed

`<script>`, `<form>`, `<input>`, `<button>`, `<iframe>`, `<video>`, `<audio>`, `<object>` and `<embed>`. Also SVG images, base64 images, CSS animation as the only way to see content, external stylesheets (other than web fonts), and JavaScript event handlers.

## 15. Accessibility

- Put `lang` on `<html>` and `role="presentation"` on layout tables. Use real `<h1>`, `<h2>` and `<p>` elements for text, styled inline.
- Text contrast must be at least 4.5:1. Large text (24px and up, or bold at 18.66px and up) needs at least 3:1. Check with `scripts/contrast.py`.
- Link text should say where the link goes, for example "Read the full changelog", not "click here".
- Left-align body text longer than two lines. Only centre headlines and buttons.
- Make tap targets at least 44px tall.

## 16. Testing before a real send

At minimum, test in Gmail on the web and in the Gmail app, Apple Mail on macOS and iOS (light and dark), Outlook 2016, 2019 or 365 on Windows, and Outlook.com. Also test Outlook with images turned off. Use Litmus or Email on Acid, or send tests to real accounts. `validate.py` catches structural problems, but only screenshots show you how the email actually looks.
