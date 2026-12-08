# Design system

A small, opinionated system. It looks polished in Apple Mail and still holds together in Outlook. Every value here is safe for email: hex colours, px sizes, and no gradients or shadows doing structural work.

If the user gives you brand colours, map them onto the roles below and check the contrast again with `scripts/contrast.py`. Never ship a pair that fails AA.

---

## 1. Colour roles

| Role | Used for |
|---|---|
| `canvas` | The full-width background behind the card |
| `surface` | The 600px content card |
| `ink` | Headlines and body text |
| `muted` | Secondary text, captions and the footer |
| `primary` | Buttons, accents and eyebrow labels |
| `on-primary` | Text on `primary`, such as button labels |
| `link` | Links in body text, often a darker shade of `primary` |
| `tint` | A soft background for callouts and highlights |
| `border` | Hairlines and dividers. These are decoration, so no contrast requirement applies. |

## 2. Palettes

### Indigo (the default, for product, SaaS and general use)

| Role | Hex |
|---|---|
| canvas | `#F4F5F7` |
| surface | `#FFFFFF` |
| ink | `#1A1D29` |
| muted | `#5B6170` |
| primary | `#4F46E5` |
| on-primary | `#FFFFFF` |
| link | `#4338CA` |
| tint | `#EEF0FF` |
| border | `#E4E6EB` |

### Evergreen (calm: wellness, finance, climate)
canvas `#F2F6F5` · surface `#FFFFFF` · ink `#13201E` · muted `#4F5F5C` · primary `#0F766E` · on-primary `#FFFFFF` · link `#0F766E` · tint `#E3F2EF` · border `#DCE7E4`

### Ember (warm: food, retail, events)
canvas `#FBF6F2` · surface `#FFFFFF` · ink `#231A16` · muted `#665A54` · primary `#C2410C` · on-primary `#FFFFFF` · link `#B23B0B` · tint `#FDEBDD` · border `#F0E2D8`

### Graphite (editorial, luxury, minimal)
canvas `#F4F4F5` · surface `#FFFFFF` · ink `#18181B` · muted `#57575F` · primary `#18181B` · on-primary `#FFFFFF` · link `#18181B`, underlined · tint `#EDEDEF` · border `#E4E4E7`

### Dark theme (all palettes, applied through `prefers-color-scheme`)
canvas `#0F1115` · surface `#1A1D24` · ink `#E8EAF0` · muted `#A3A9B8` · border `#2A2E38` · tint `#232734`. The link colour depends on the palette: `#A5B4FC` for Indigo, `#5EEAD4` for Evergreen, `#FDBA74` for Ember and `#E4E4E7` for Graphite. Buttons keep the same `primary` fill they have in light mode.

There's a swatch sheet in [`assets/palette.png`](../assets/palette.png).

## 3. Contrast: WCAG AA, with the maths

The WCAG 2 contrast ratio is:

```
ratio = (L_lighter + 0.05) / (L_darker + 0.05)

L = 0.2126·R + 0.7152·G + 0.0722·B,   where for each 8-bit channel c:
    s = c / 255
    linear = s / 12.92                    if s ≤ 0.04045
           = ((s + 0.055) / 1.055) ^ 2.4   otherwise
```

AA needs **4.5:1** for body text, and **3:1** for large text (24px and up, or bold at 18.66px and up) and for interface elements.

**Worked example: a white button label (`#FFFFFF`) on the primary colour (`#4F46E5`)**

```
#4F46E5 → (79, 70, 229)
  R: 79/255 = 0.3098 → ((0.3098+0.055)/1.055)^2.4 = 0.0782
  G: 70/255 = 0.2745 → ((0.2745+0.055)/1.055)^2.4 = 0.0612
  B: 229/255 = 0.8980 → ((0.8980+0.055)/1.055)^2.4 = 0.7835
  L = 0.2126·0.0782 + 0.7152·0.0612 + 0.0722·0.7835 = 0.1170
#FFFFFF → L = 1.0000
ratio = (1.0000 + 0.05) / (0.1170 + 0.05) = 1.05 / 0.1670 = 6.29 : 1   passes AA
```

**Worked example: footer text (`#5B6170`) on the canvas (`#F4F5F7`).** L is 0.1194 against 0.9125, so the ratio is (0.9125 + 0.05) / (0.1194 + 0.05) = **5.68 : 1**, which passes.

These are the pairs the templates use, all calculated with `scripts/contrast.py`:

| Pair | Indigo | Evergreen | Ember | Graphite |
|---|---|---|---|---|
| on-primary on primary (buttons) | 6.29 | 5.47 | 5.18 | 17.72 |
| ink on surface | 16.78 | 16.76 | 17.06 | 17.72 |
| muted on surface | 6.20 | 6.72 | 6.66 | 7.16 |
| muted on canvas (footer) | 5.68 | 6.17 | 6.20 | 6.51 |
| link on surface | 7.90 | 5.47 | 5.96 | 17.72 |
| ink on tint | 14.81 | 14.54 | 14.71 | 15.15 |

In the dark theme: ink on surface is 14.02, muted on surface 7.17, muted on canvas 8.03, and the Indigo link on surface 8.46. All pass.

**Common combinations that fail.** Slate `#94A3B8` on white comes out at 2.56. It's a popular "subtle" grey and it's too faint. White on `#6366F1` gives 4.47, just one shade too light. Check any brand colour the user gives you before you put text on it. If it fails as a button fill, darken it by about 10%, or use it only for accents and make the button `ink`.

```bash
python3 scripts/contrast.py --show-math "#FFFFFF" "#4F46E5"
```

## 4. Spacing scale (px)

`4 · 8 · 12 · 16 · 24 · 32 · 48 · 64`

| Token | px | Use |
|---|---|---|
| `space-1` | 4 | Small nudges between an icon and its label |
| `space-2` | 8 | Between an eyebrow label and its headline |
| `space-3` | 12 | Between tightly packed list items |
| `space-4` | 16 | Below each paragraph |
| `space-5` | 24 | Card padding on mobile, and the gap between columns |
| `space-6` | 32 | Gaps between sections inside the card |
| `space-7` | 48 | Gaps between major sections |
| `space-8` | 64 | Space above a large announcement hero |

The card is 600px wide. It has 40px of padding on each side on desktop and 24px on mobile, set by the `.px` class in the media query. The canvas has 24px of padding above and below.

## 5. Typography: sizes that hold up in every client

The system stack is `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`. Outlook gets Arial through the MSO override.

| Style | Size / line height | Weight | Notes |
|---|---|---|---|
| Display (hero headline) | 36 / 44 | 700 | 28 / 36 on mobile. Letter spacing −0.5px. |
| H1 | 30 / 38 | 700 | 26 / 34 on mobile |
| H2 (section) | 22 / 30 | 700 | |
| H3 (card title) | 18 / 26 | 600 | |
| Eyebrow | 13 / 18 | 700 | Capitals, letter spacing 1.2px, `primary` colour |
| Lede (intro under a headline) | 18 / 28 | 400 | `muted` |
| Body | 16 / 26 | 400 | Never smaller than 16px |
| Small or caption | 14 / 22 | 400 | `muted` |
| Footer and legal | 13 / 20 | 400 | `muted`, tracking +0.1px. 13px is the minimum, because iOS enlarges anything smaller. |
| Button | 16 / 20 | 600 | |

A few rules:

- Set line heights in px, because Outlook needs them.
- Give headings `mso-line-height-rule:exactly;`.
- Set `margin` explicitly on every heading and paragraph.
- Left-align body text.
- Aim for lines of 60 to 75 characters. That's why the text column is 520px wide.
- Change letter spacing with size. Text at 22px and above gets negative tracking (about −0.5px at 36px, −0.3px at 26 to 30px), body text stays at 0, and text at 13px or smaller gets a little positive tracking (+0.1px) so it stays legible. One fixed value for every size is wrong somewhere.
- Build hierarchy from size, weight and line height together. To emphasise something without making it bigger, make it bolder.

### Numbers, dates and counts

- Wherever figures sit in a row or column, such as stats, prices or order totals, add `font-variant-numeric:tabular-nums;` so the digits line up. Apple Mail and iOS honour it and other clients ignore it without harm.
- Right-align money in tables, so the decimal points line up.
- Write dates in full once they're more than a week old ("3 November", not "34 days ago"). Relative dates are fine inside the last week ("yesterday", "on Tuesday"). Remember that the email may be read days after it was sent.
- Get plurals right: "1 comment", "2 comments". When a count comes from a merge tag, use the platform's pluralisation, or word it so either reads correctly ("Comments: 3").
- Use a thin space or no space between a number and its unit consistently ("18 KB", "£40"), and write currency the way the user's market does.

Some of these rules follow Emil Kowalski's design engineering notes ([emilkowalski/skills](https://github.com/emilkowalski/skills)), adapted to what email clients can actually do.

An optional web font, Inter at weights 400, 600 and 700, can be loaded with `<link>` for Apple Mail, iOS and some Android clients. Always follow it with the system stack.

## 6. Buttons

| Type | Fill | Label | Border | Use |
|---|---|---|---|---|
| Primary | `primary` | `on-primary` | None | One per email: the main call to action |
| Secondary | `surface` | `ink` | 2px `ink` | A second, less important action |
| Text link | None | `link`, underlined, weight 600 | None | Anything lower priority, such as "Read the full piece" |

Buttons have 14px by 28px padding, a height of about 48px and an 8px radius. Outlook shows square corners, and that's fine. Labels start with a verb and name the result, for example "Start your free trial" or "Read the full piece", never "Click here". Always build buttons with the two-part pattern in `email-compatibility.md` section 7. A full-width button on mobile is optional (the `.btn-full` class).

## 7. Components

- **Logo bar.** A logo 120 to 160px wide, from a PNG at twice that size. Left-aligned or centred, with 32px of space above. Optionally a "View in browser" link in `muted` at 13px on the right.
- **Eyebrow, headline and lede.** The core of every hero section.
- **Hero image.** Either full width at 600px, or inset at 520px with an 8px radius and a `tint` `bgcolor` behind it.
- **Callout.** A cell with a `tint` background and 24px padding, optionally with a 4px `primary` border on the left. `border-left` on a `<td>` works in Outlook.
- **Divider.** A 1px row: `<td style="height:1px;line-height:1px;font-size:1px;background-color:#E4E6EB;">&nbsp;</td>`. Don't use `<hr>`, because clients render it differently.
- **Card list item.** A thumbnail (240 × 160, supplied at twice the size), an H3, a two-line summary and a text link.
- **Footer.** On `canvas`, centred, 13/20 in `muted`. It holds social text links, the reason the reader is getting the email, the postal address, and the unsubscribe and preferences links.

## 8. Do and don't

**Do** leave plenty of white space, use one primary call to action and no more than two typefaces, and keep the brand colour to around a tenth of the area.

**Do** use solid colours. If a gradient really matters, put it inside an image and give the cell a solid `bgcolor` fallback.

**Don't** rely on CSS gradients, box shadows or background images to carry meaning. Outlook drops them.

**Don't** put text in images, write whole paragraphs in capitals, centre long passages, use more than three font sizes in one section, or pair neon colours with dark backgrounds.
