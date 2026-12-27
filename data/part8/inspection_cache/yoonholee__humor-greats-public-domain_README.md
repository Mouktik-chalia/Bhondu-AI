---
license: cc0-1.0
language:
- en
tags:
- humor
- jokes
- aphorisms
- public-domain
- gutenberg
size_categories:
- 10K<n<100K
pretty_name: Humor Greats (Public Domain)
---

# Humor Greats

Short humorous texts -- jokes, aphorisms, quips, anecdotes -- extracted from public-domain humor collections on Project Gutenberg. All source texts are pre-1929 and public domain in the US. Intended as a reference set of "gold" humorous writing for evaluation, few-shot prompting, and stylistic study.

## Contents

19,354 entries across 8 books, spanning two clear registers:

**Concentrated wit (authored):**

| Book | Author | Entries |
|---|---|---|
| The Devil's Dictionary | Ambrose Bierce | 852 |
| Miscellaneous Aphorisms | Oscar Wilde | 552 |
| Quotations from Mark Twain | Mark Twain | 121 |

**Period joke / anecdote collections:**

| Book | Year | Entries |
|---|---|---|
| Toaster's Handbook | 1914 | 5,528 |
| More Toasts | 1922 | 6,428 |
| Jokes For All Occasions | 1923 | 2,556 |
| The Jest Book | 1864 | 1,903 |
| Book of Anecdotes and Budget of Fun | 1907 | 1,414 |

The first register -- Bierce, Wilde, Twain -- is the densest "gold." The second contains classic Victorian and Edwardian jest-book material of mixed quality; use it as a reference for period humor style rather than as peak wit.

## Schema

| Column | Type | Description |
|---|---|---|
| `author` | string | Author or compiler |
| `book_title` | string | Source book |
| `gutenberg_id` | int | Project Gutenberg book ID |
| `year` | int | Publication year |
| `text` | string | The joke / aphorism / anecdote body |
| `char_count` | int | Character count |
| `line_count` | int | Non-blank line count |

## Source books

- [Ambrose Bierce, *The Devil's Dictionary*](https://www.gutenberg.org/ebooks/972) (1911)
- [Oscar Wilde, *Miscellaneous Aphorisms; The Soul of Man*](https://www.gutenberg.org/ebooks/33979) (1893)
- [Mark Twain, *Quotations from the Project Gutenberg Editions of the Works of Mark Twain*](https://www.gutenberg.org/ebooks/3432)
- [Mark Lemon, *The Jest Book: The Choicest Anecdotes and Sayings*](https://www.gutenberg.org/ebooks/20352) (1864)
- [Herbert L. Fanning, *Toaster's Handbook: Jokes, Stories, and Quotations*](https://www.gutenberg.org/ebooks/12444) (1914)
- [Paul Mosher, *More Toasts*](https://www.gutenberg.org/ebooks/15338) (1922)
- [Anonymous, *Jokes For All Occasions*](https://www.gutenberg.org/ebooks/21084) (1923)
- [Various, *The Book of Anecdotes and Budget of Fun*](https://www.gutenberg.org/ebooks/29419) (1907)

## Parsing notes

Each book was split on blank-line paragraph boundaries after stripping Gutenberg front/back matter and skipping the first 4% of body (preface / table of contents). A paragraph was kept as an entry if: it was 1-15 lines, 30-1800 chars, started with an uppercase letter / quotation mark / digit, and did not look like a ToC or all-caps section header. Bierce entries additionally required the `WORD, pos.` dictionary-format header to filter out his prose interludes. Twain's file had a 12% ToC which was skipped explicitly.

Expect some noise:
- **The Jest Book** and **Toaster's Handbook** style conventions (numbered sections with titles like "VIII.--BEARDING A BARBER") mean titles sometimes appear mixed into the body text.
- Italic markers from the Gutenberg plaintext (`_word_`) are preserved as-is.
- Mark Twain's quotations are formatted as single-line fragments in the source; the paragraph-based parser undercounts them.

## Intended uses

- Reference / few-shot prompting for humor generation.
- Stylistic evaluation: "does this text read like Bierce? Wilde? a period joke book?"
- Pairwise preference collection: "which of these two aphorisms is funnier / more in-voice?"
- Training data for humor classifiers (period vs. modern, concentrated wit vs. punchline).

## License

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) -- all source texts are public domain. Parsing and curation are also released under CC0.

## Citation

Source texts courtesy of [Project Gutenberg](https://www.gutenberg.org/). Curation by Yoonho Lee.
