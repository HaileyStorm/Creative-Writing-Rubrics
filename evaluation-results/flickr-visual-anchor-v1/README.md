# Visual anchors in image captions

**The prespecified transfer test failed.** In captions, the word with
the highest general perceptual strength landed inside a phrase linked
to a human bounding box more often than the highest visual word.
The same two predictors had the opposite ordering for
[visually descriptive passages in Oz](../vdl-visual-anchor-v1/README.md).
Boxes locate pictured entities, while a literary description can also
depict motion, light or surroundings. These targets are not equivalent.

| Selection | Hit credit | Visual minus method [95%] | Tied maxima |
|---|---:|---:|---:|
| Highest visual rating | .8248 | — | 206 |
| Highest general perceptual strength | .8691 | −.0443 [−.0574, −.0312] | 132 |
| Longest | .4747 | +.3501 [.3316, .3683] | 1,316 |
| Nearest center | .4456 | +.3791 [.3624, .3961] | 2,271 |
| Uniform matched word | .5582 | +.2666 [.2551, .2778] | 4,913 |
| Uniform matched word inside any annotated phrase | .8309 | −.0061 [−.0170, .0047] | 4,896 |

The last row uses privileged phrase boundaries, including phrases with
no boxes. It cannot be used on unmarked prose. The difference against
that control was uncertain. Do not generalize the visual lookup to
object grounding or switch literary scoring to general sensory strength.

We used all 5,000 validation captions for 1,000 images. None was on the
unrelated list. The lexicon covered 56,757 of 61,777 tokens. Fourteen
captions had no word in a boxed phrase, 18 more lacked a matched boxed
word and 55 lacked a matched alternative. **4,913** remained across
all 1,000 images. A hit requires phrase membership, not identification
of the head noun. Unboxed words need not be nonvisual. Split ties equally,
average captions per image then weight images equally. Paired ranges
resample images 10,000 times; they do not capture annotation uncertainty.
These are deterministic lookups, not repeated grading or quality ratings.

[Protocol](PROTOCOL.md) committed at 8902e67 before reading captions;
[predictions](manifest.json) frozen at 2ea3f64 before reading box XML.
Caption markup was visible to the parser. No train or test entries were
read. A separate phrase parser using decimal lookup and fractional hit
credit reproduced eligibility and the visual, general, random and
phrase-control means.

Use the [pinned Flickr30k Entities release](https://github.com/BryanPlummer/flickr30k_entities/tree/68b3d6f12d1d710f96233f6bd2b6de799d6f4e5b)
and [Lancaster norms](https://osf.io/48wsc/). From this directory run
`python -B freeze.py annotations.zip val.txt UNRELATED_CAPTIONS NORMS.csv`
and then [analyze.py](analyze.py) with the same arguments for
[the aggregate](result.json). Only the validation captions and
corresponding annotations are decompressed.
