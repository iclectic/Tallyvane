# Copy style

Code can render perfectly and the email still fails if it reads like a machine wrote it. People skim an email for a few seconds before deciding whether to click or delete. Copy that sounds generic tells them nobody in particular wrote it, so nothing in it is worth their time.

These rules apply to every word in the email: subject, preheader, headings, body, buttons, alt text and footer. `scripts/validate.py` warns about dashes and the most common stock phrases. The rest is down to you.

## Write to one person

Picture a single customer reading on their phone. Write what a careful person at the company would send to them. Use "you" and "we". Say things the way you'd say them out loud.

> **Not this:** Unlock the full potential of your data with our seamless new insights experience.
> **This:** Each dashboard now opens with a few lines on what changed since last week.

## Let each sentence lead to the next

A paragraph should read as a chain, not a pile of claims. The second sentence follows from the first. Keep sentences short, but vary their length so the reading has a rhythm. Give one idea a paragraph, and start a new one when the idea changes. The white space is a pause, and readers need it.

> **Not this:** Fast. Powerful. Intuitive. Plant care, reimagined.
> **This:** Point your camera at a plant that's struggling. Within a few seconds the app tells you what it thinks is wrong, then gives you a care plan to follow.

## Punctuation

- **No em dashes (—) or en dashes used as dashes (–).** Use a full stop, a comma, a colon or brackets. The em dash has become one of the surest signs of AI-written text.
- Use one exclamation mark per email at most, and preferably none.
- Don't string three adjectives together ("fast, simple and powerful").
- Use curly apostrophes and quotes (`&rsquo;`, `&ldquo;`, `&rdquo;`) in the HTML. They look finished.
- Don't use ellipses to build suspense.

## Words to avoid

These are the most common giveaways. `validate.py` flags most of them.

delve, seamless, elevate, unlock, unleash, leverage, harness, empower, supercharge, streamline, effortless, robust, cutting-edge, state-of-the-art, world-class, best-in-class, game-changer, revolutionise, transformative, holistic, synergy, unparalleled, tapestry, testament, embark, journey (unless it's a real trip), "in today's fast-paced world", "ever-evolving", "look no further", "whether you're a … or a …", "we're thrilled", "we're excited to announce", "dive in", "next level".

Replace them with the specific thing. If you can't say what the specific thing is, the sentence probably needs to go.

## Patterns to avoid

- **"It's not X, it's Y."** One of these is too many.
- **Lists of three for the sake of rhythm.** Use two items or four if that's what's true.
- **Closing summaries.** No "In short…" or "The bottom line…" at the end.
- **Vague praise.** "Powerful", "beautiful" and "smart" tell the reader nothing. Say what it does.
- **Questions you then answer.** "Want better plants? Of course you do."
- **Emoji as bullet points.** One emoji in a subject line is fine if the brand does that.

## Buttons and links

- Start with a verb and name the result: "Try Leaf Scan", "Read the full piece", "Create your first dashboard".
- Never "Click here", "Learn more" on its own, or "Submit".
- Link text should still make sense when it's read out of context by a screen reader.

## Subject lines and preheaders

- Keep the subject to about 30 to 50 characters. Be concrete and don't use clickbait.
- The preheader carries on from the subject. It doesn't repeat it.
- Don't use all capitals or false urgency ("Last chance!!") unless the brief says there really is a deadline, and give the date.

## Facts

Only use numbers, dates, prices, names and claims that are in the brief. If the copy would read better with a statistic you don't have, write it without one or ask the user for one.

## Spelling

Match the user's spelling. If they write "colour", use British English throughout. If they write "color", use American English. When you can't tell, ask once or follow the brand's website.

## Final read

Read the email once from top to bottom as the recipient would. For each sentence, ask whether you'd miss it if it were gone. Cut the ones you wouldn't.
