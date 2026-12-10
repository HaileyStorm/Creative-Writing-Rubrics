# Reader agreement in a classical Arabic poetry study

Two nonspecialist readers rated poems from five generation conditions in [Zayed's *Form Without Meaning*](https://github.com/Kareem-3del/arabic-poet/blob/18a6479654a8cf86b52de29b92c85c00ca62b5a3/paper/PAPER.md). This is a descriptive reanalysis of their existing scores, not an evaluation of CWR. The readers used different scales; we compare ranks and do not average the raw scales.

We excluded five prompt groups selected independently for a separate development pilot. Of the remaining 25 prompts, each has five poems and two ratings: 125 poems total. The selection is reproducible using the frozen ID-based rule in `reproduce.py`. It is not an unseen or preregistered confirmation sample: the source report, aggregate results and examples were already public and inspected.

| Poems included | Count | Overall Spearman | Poetic-quality Spearman |
| --- | ---: | ---: | ---: |
| All five conditions | 125 | 0.904 | 0.922 |
| Three fine-tuned conditions | 75 | 0.680 | 0.626 |
| Two hosted-model conditions | 50 | 0.401 | 0.731 |

The pooled correlations combine substantial differences between systems with within-system variation. Within the 25 same-prompt hosted-model pairs, overall ratings agree in direction for 11, disagree for 5, and contain a tie for 9. Among 75 same-prompt pairs from the three fine-tuned conditions, 26 agree in direction and 49 contain a tie. Each poem, prompt and reader recurs, so these comparisons are dependent; they are not 100 independent reader pairs. The [aggregate JSON](report.json) retains ties and all other dimensions counted here.

The source reports that neither reader was a specialist in classical prosody. Correlation is not evidence that either reader is correct, and these results do not establish literary quality, model accuracy, human alignment, a confidence interval, a causal effect or a rubric promotion. The study's rated work is generated Arabic verse, not a representative sample of poetry.

## Reproduction

Obtain these three files from [the exact upstream revision](https://github.com/Kareem-3del/arabic-poet/tree/18a6479654a8cf86b52de29b92c85c00ca62b5a3/paper/data), preserving the paths under a local `paper/data` directory:

- `constrained_tashkeel_v2.json`
- `human_ratings/rater_A.csv`
- `human_ratings/rater_B.csv`

Run `python reproduce.py PATH_TO_PAPER_DATA`. The script checks the exact source hashes, determines the five excluded prompt IDs from the seed and source IDs, and prints only aggregate counts and correlations. It reads the supplied source files locally; it does not call a model or fetch data. The source README labels its code Apache-2.0 but does not state the same license for poems and ratings; this report does not redistribute those files or assert their separate rights.
