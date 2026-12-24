# Do visual anchors find phrases linked to pictured objects?

Test the existing [Oz lookup](../vdl-visual-anchor-v1/PROTOCOL.md) on a
different task. A hit means a word falls in a phrase whose chain has at
least one human bounding box. This is object grounding in captions, not
literary quality, a visualness judgment, or confirmation on another novel.

Use [Plummer et al., Flickr30k Entities](https://github.com/BryanPlummer/flickr30k_entities/tree/68b3d6f12d1d710f96233f6bd2b6de799d6f4e5b)
at that revision. Use only the 1,000 validation images, all their captions
except listed unrelated captions (one-based). No images required. Keep train
and test closed. SHA-256 for annotations.zip, val.txt, UNRELATED_CAPTIONS:

    1bdde439e41fa936e31e6d72898f1886d49bb4298f2abcdb50771de4f516b026
    764e1d2b2bae38bde75f8edda435a7ad20d404e83b77233934844f6a7dbccd9a
    160c7f08433af2a24f762e936c54b276b082f88a8e8aa3a1621ef30a3758d39d

Before reading any caption or box entries, fix the following rules.
Strip markup, retain word positions within brackets. Use the Oz token
pattern, exact Lancaster lookup and tied maxima on the same covered
positions. Commit prediction hashes before reading validation XML.
Phrase boundaries and chain IDs are in the caption files; only the
privileged control may use boundaries. No phrase types as features.

Count whole tokens from any boxed chain, excluding scene-only, no-box
and unannotated positions from positives. Require at least one positive
and one other matched position per caption. Give tied choices fractional
credit, average within image then equally across supported images. Report
coverage, ties, exclusions and 10,000 paired image bootstrap percentile
ranges (seed 20261223). Compare highest visual strength with general
perceptual strength, longest, nearest center and uniform matched word;
also report uniform among matched words in any bracketed phrase,
including unboxed phrases. This last comparator uses privileged annotation
and isn't available in ordinary text.

Require 800 supported images and at least +.05 with lower 95% bound
above zero against each of the four text-only controls for a positive
transfer result. Report the boundary control regardless. No tuning,
model calls, repeated grades, or change to grading defaults. Publish
aggregate data only. No inference that unboxed words lack visual meaning.
