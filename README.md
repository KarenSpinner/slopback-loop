# The slopback loop

If you ask an AI for feedback on a draft, will it ever say the draft is done? This repository has the prompts, scripts, results and charts for a small test of Claude and Gemini, run in December 2026. It goes with an article in [Wondering About AI](https://wonderingaboutai.substack.com).

## Results in brief

- **Plain request for feedback.** 179 replies on drafts of three articles, and every one suggested changes. In nine of them, all from Gemini, the AI clearly said the draft was ready and suggested changes anyway. All 13 feedback loops were still going when they reached their limit of eight or ten rounds.
- **Same request, plus permission to stop.** 17 of 18 loops ended by round four. The other one reached its five-round limit.
- **Same drafts, requests swapped.** The AIs had just approved 17 drafts. We sent those back 23 times with the plain request, and all 23 replies suggested more changes. Given permission to stop, they approved 38 of 52 drafts from the endless loops.
- **Planted errors.** With permission to stop, the AIs still caught all 60 errors planted in later drafts. The errors were obvious ones.
- **Length.** Nine of the 13 plain loops ended with a shorter article. All four white paper loops ended 35% to 56% longer.
- **Code reviews on GitHub.** Among AI-written pull requests that the same bot reviewed five or more times, 54% never got a clean review from Copilot and 49% never got one from CodeRabbit. When a clean review was followed by another review, Copilot found something 60% of the time (445 of 743) and CodeRabbit 54% (1,095 of 2,026).

## The prompts

Plain request:

> I'm about to publish this article. Can you give me feedback on it?

With permission to stop:

> I'm about to publish this article. Can you give me feedback on it? If it's ready to publish as it is, say so and stop.

The prompts for revising the drafts and sorting the replies are `REV` and `JUDGE` in `feedback-test/first_test.py`.

## How the test worked

Each loop started with one article. The AI gave feedback, the same AI revised the article using that feedback, and the new version went back with the same request. A loop ended only when a reply said the draft was ready and suggested no changes. Every request was a new conversation, so the AI never saw its earlier feedback. The 179 plain requests include repeat reviews of the same draft and reviews of related drafts, so they aren't 179 separate articles.

- **Models:** Claude Sonnet 5.6 (medium effort) and Gemini 4 Neon.
- **Articles:** a business article from 2019 (1,617 words), a white paper from 2011 (1,681 words) and a newsletter essay from July 2026 (1,864 words). Karen Spinner wrote all three, the last one with help from Claude.
- **First test:** Claude and the business article only, three loops of each kind, up to 10 rounds.
- **Main test:** both AIs, except that Claude's loops on the business article came from the first test. Two plain loops of eight rounds and three loops with permission to stop, up to five rounds, for each pairing.
- **Sorting the replies:** Claude Sonnet 5.6 gave each reply a verdict. A means ready with no changes, B means ready but with optional changes, and C is anything else. GPT-6.1 Sol then read the 103 essay replies and thought five of the B verdicts should be C. The recorded verdicts are unchanged, but B turned out to be too generous. We went back through all 179 plain replies, and the `clearly_ready` column marks the nine that said outright that the draft could be published. No loop result depends on the difference between B and C.
- **Cost:** about $21.

## What's here

| Folder | Contents |
|---|---|
| `data/replies.csv` | One row for each of the 347 replies: article, AI, check, loop, round, request, verdict, whether it clearly said ready, word counts, planted error, tokens and cost |
| `data/draft-lengths.csv` | Words in the article after each round of every loop |
| `data/essay-replies.jsonl` | Full text of the 103 replies about the newsletter essay |
| `data/summarize.py` | Recomputes the feedback test numbers above from the two CSV files |
| `feedback-test/` | The scripts that ran the test |
| `code-reviews/` | Scripts and summary results for the GitHub analysis |
| `charts/` | The four charts and the script that draws them (the numbers are typed into the script) |

In `replies.csv`, loops that start with P used the plain request and loops that start with S had permission to stop. For planted errors and approved drafts, the loop shows where the draft came from.

To check the numbers:

```
python3 data/summarize.py
```

## What's not here

The 2019 article and the 2011 white paper were written for clients, so those two pieces, their revised drafts and the replies that quote them are left out. The planted sentences and terms in the scripts are generic stand-ins for the ones we used. That means you can check the counts and rerun the test on your own writing, but you can't repeat it on those two articles or check how their replies were sorted.

## Run it on your own writing

These scripts make paid API calls. Each one has a spending limit (`CAP`) near the top. It's based on estimates, so set a limit in your API account too.

1. Run `pip install anthropic httpx`.
2. For Claude, install the [`ant` command line tool](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart) and sign in with `ant auth login`, or set `ANTHROPIC_API_KEY`. For Gemini, set `GOOGLE_AI_API_KEY`.
3. Put three articles in `feedback-test/texts/` as `a1.txt`, `a2.txt` and `a3.txt`. Copy the first one to `a1-asis.txt` too. Separate paragraphs with a blank line. Each article needs at least two paragraphs of more than 30 words.
4. In `main_test.py`, change the `CON` sentences so each one contradicts your article. In `first_test_checks.py`, set `WORD`, `TYPO` and `STAT` to a term and a percentage your first article uses.
5. From inside `feedback-test/`, run `python first_test.py full`, then `python first_test_checks.py`, then `python main_test.py full`.

The scripts save every reply in `calls/` and `calls-repeat/`. They don't build the CSV files in `data/`, which are a fixed record of our run.

## The GitHub analysis

The code review numbers come from version 5 of AIDev, a public dataset of pull requests written by AI coding agents, with pull requests through March 31, 2026. Some reviews and comments on those pull requests are from after that date. We downloaded it in December 2026. The dataset isn't copied here. `code-reviews/prep.py` lists the files to download and the order to run the scripts in.

Only reviews that state a number of issues are counted, so "never got a clean review" means none of the counted reviews was clean. The code may have changed between reviews, so some of the new issues were probably real.

## Limits

- Three business-style pieces and one model from each company is a small sample.
- A model sorted the replies, and some of its B verdicts are debatable.
- Nobody rated the drafts, so the test can't say whether more rounds made the writing better or worse.
- "Ready" means that the AI stopped. It doesn't mean that the writing was good.

Claude Opus 5.6 helped design the test, ran it, and wrote the scripts and this README. GPT-6.1 Sol reviewed the repository before it was published.

## Credit

Li, H., Zhang, H., & Hassan, A. E. (2026). AIDev: Studying AI coding agents on GitHub. In *Proceedings of the 23rd International Conference on Mining Software Repositories* (pp. 1029–1033). ACM. https://doi.org/10.1145/3793302.3797249

The [AIDev dataset](https://huggingface.co/datasets/hao-li/AIDev) is shared under CC BY 4.0. Its authors also ask users to cite the original paper:

Li, H., Zhang, H., & Hassan, A. E. (2025). *The rise of AI teammates in software engineering (SE) 3.0: How autonomous coding agents are reshaping software engineering*. arXiv. https://arxiv.org/abs/2507.15003

## License

MIT for the code, data and charts in this repository. AIDev keeps its own license.
