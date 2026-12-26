# Can differences between readers hide a useful edit?

Development only. Reuse the two [original files and split](README.md).
Keep the 150 reserved cases and automated edit ratings closed. We know
the earlier results; this is not confirmation. No text or model calls.

For each of the 349 matched comparisons, hold out the focal reader ID
everywhere. Work separately by generator file and signal (sharing,
or craft = focus + coherence + detail). Compare the original and human
edit using the other four readers per version. Before averaging, subtract
each reader's typical difference from the **other** nonfocal readers
of the same version, estimated only on development cases outside the
current connected photo group. Pool original and edited versions for
this offset. Add five zero residuals to shrink sparse estimates toward
zero; use zero if no other observations exist. No clipping or rounding.
This is a panel comparison, not a replacement rating on the 1–5 scale.
A common reader's offset cancels; only changes in composition can matter.

Choose the edit only on a strict positive gap. Primary: corrected craft
minus raw craft in (better edits selected − worse edits selected) per
100 opportunities, using the focal reader's higher sharing score for
direction. Report gains missed, unchanged outcomes, strict-pair credit
with half ties, coverage and transitions. Compare sharing, always editing
and keeping the original. Check AREL and GLAC separately. Report paired
95% ranges from 4,000 photo-group resamples, seed 1658, conditional on
the recorded readers and fixed offset estimates. Do not treat slots as
independent. Reproduce raw counts before using results.

For both signals also enumerate the same balanced disjoint two-reader
splits as [before](PANELS.md). Report average agreement, reversals,
ties and net stable on strict references. The two halves share historical
calibration data but not current reader IDs. This is panel sensitivity,
not repeated grading by a fixed judge. Only consider a broader test if
corrected craft beats raw craft and always editing with positive lower
limits, improves over raw craft on both files, and has no lower net
stable score. No promotion or reserve access.
