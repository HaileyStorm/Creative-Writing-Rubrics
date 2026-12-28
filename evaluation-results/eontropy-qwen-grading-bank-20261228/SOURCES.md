# Sources and redistribution

This directory collects historical model observations. The CWR software license does not supersede the underlying data licenses. The work registry identifies the source of each submission. Hashes are over the exact versions used for inference, including any prior normalization of layout, whitespace, title omission and prompt framing. The associated Qwen responses are machine judgments.

* **TMAS** — [Huot et al., Tell Me A Story](https://github.com/google-deepmind/tell_me_a_story/tree/e4910ea1d2bae82efcaf8ba9fde50ab3a419320e), copyright 2024 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [notice](TMAS-NOTICE.txt). Selection from training originals only. Prompt grouping does not identify every writer.
* **benchmark** — [Story Writing Benchmark, lars1234](https://huggingface.co/datasets/lars1234/story_writing_benchmark/tree/0aab83bf0fbc716db74ee3ff895fd2087c5bebdd), MIT per release card. Original English generated alternatives with added Qwen outputs. See [license](BENCHMARK-LICENSE.txt).
* **Shared-Character** — [Mori, Yamane, Ushiku and Harada](https://doi.org/10.1016/j.ipm.2019.03.006), [pinned stories](https://github.com/mil-tokyo/SharedCharacterStories/tree/0ade6bfe9f97ec9b9a96852b50b9392f640cf64f). The entire separate shared-character-by-sa.jsonl.gz file, selected sentences with added prompts and model observations, is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Preserve attribution, changes and share-alike. Diagnostic only. The four audit pairs remain excluded.
* **WPB** — [Ying et al., WritingPreferenceBench](https://github.com/WritingPreferenceBench/Writing-Preference-Bench/tree/c6ac5821582e77fb34d27f6b54aac937904ee112), [ODC Attribution 1.0](https://opendatacommons.org/licenses/by/1-0/). The database license distinguishes individual contents in §2.4. This release contains original Qwen results and digest joins, without redistributing the underlying submissions or free-text responses quoting them.
* **dry** — [Doshi and Hauser, Dryad](https://doi.org/10.5061/dryad.qfttdz0pm), CC0. Development subset only.
* **psych** — [PlusLab, PsychDepth](https://github.com/PlusLabNLP/psychdepth/tree/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa), [MIT](PSYCHDEPTH-LICENSE.txt).
* **ttcw** — [Salesforce, Art or Artifice](https://github.com/salesforce/creativity_eval/tree/3d029879df6878f611363db88cc02d465699bc51/Art_or_Artifice), [BSD 3-Clause](TTCW-LICENSE.txt). AI-written versions only. Magazine references excluded.
* **hanna** — [HANNA benchmark](https://github.com/dig-team/hanna-benchmark-asg), [MIT](HANNA-LICENSE.txt), AI versions only.
* **generated-grid**, **generated-set**, **forms**, **spectrum**, **whole**, **atlas**, **book**, **folio**, **tri** — original synthetic development writing. Set entries reference the ordered single works. The system that wrote a piece need not be its grading model. No creator or editor identity is inferred from prose.

## Standard Ebooks and Bindery

Selected sections from these [Standard Ebooks editions](https://standardebooks.org/about) use originals identified as public domain in the US and edition contributions offered under CC0. Check local copyright duration elsewhere. The records include extracted prose sections and research brief framing. Bindery also uses local revised variants. The credit field identifies the author. The links resolve to the exact edition manifests.

* [H G Wells](https://raw.githubusercontent.com/standardebooks/h-g-wells_short-fiction/b318d270680b086117f65811192fa00e389f980f/src/epub/content.opf) (h-g-wells)
* [Kate Chopin](https://raw.githubusercontent.com/standardebooks/kate-chopin_short-fiction/88d4ad6178d17f168a3be5fe1d1a1fcb0e00b1d9/src/epub/content.opf) (kate-chopin)
* [O Henry](https://raw.githubusercontent.com/standardebooks/o-henry_short-fiction/b95b7a591df2799b11d8d4c60891486ad499ef1d/src/epub/content.opf) (o-henry)
* [Saki](https://raw.githubusercontent.com/standardebooks/saki_short-fiction/e5cc22ba01a9e6601a80fc3f543c9047d200b6cf/src/epub/content.opf) (saki)
* [Clark Ashton Smith](https://raw.githubusercontent.com/standardebooks/clark-ashton-smith_short-fiction/b8307371e527cd6e22261e8ebb83808866f094b9/src/epub/content.opf) (clark-ashton-smith)
* [E M Forster](https://raw.githubusercontent.com/standardebooks/e-m-forster_short-fiction/0349f9ad87825c13459560c49d4869dbf7a9d1ad/src/epub/content.opf) (e-m-forster)
* [Edgar Saltus](https://raw.githubusercontent.com/standardebooks/edgar-saltus_short-fiction/91ffd83e6d3398b42a62fbe05672d960b53b8b6d/src/epub/content.opf) (edgar-saltus)
* [Ernest Hemingway](https://raw.githubusercontent.com/standardebooks/ernest-hemingway_short-fiction/5c9a0856dfc8c7895b2f6e90df16c681a5d168d6/src/epub/content.opf) (ernest-hemingway)
* [Herman Melville](https://raw.githubusercontent.com/standardebooks/herman-melville_short-fiction/0b189a04150ba3973bf985c2f4b9827dda28fd58/src/epub/content.opf) (herman-melville)
* [John Buchan](https://raw.githubusercontent.com/standardebooks/john-buchan_short-fiction/8a1cdedb5636df9b67ad3caf9fb4423a355c94ce/src/epub/content.opf) (john-buchan)
* [Robert E Howard](https://raw.githubusercontent.com/standardebooks/robert-e-howard_short-fiction/b9b6b17e5c91c4bec740a6dc47aa4b0f743b84d0/src/epub/content.opf) (robert-e-howard)
* [Voltairine De Cleyre](https://raw.githubusercontent.com/standardebooks/voltairine-de-cleyre_short-fiction/06817aaf572de2e9c65bed11c5b7cef6bb9e91f9/src/epub/content.opf) (voltairine-de-cleyre)
