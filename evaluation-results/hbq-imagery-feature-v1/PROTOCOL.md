# Same object, different evidence

Follow up the [earlier feature check](../hbq-imagery-bridge-v1/README.md)
without changing either prompt or scale. Two new invented blocks
cross two contexts with three nine-word third lines. The object stays
fixed. The first two lines supply different details; the third names
the object without either detail. One block asks for physical clues;
the other permits tension between a claim and an object. Intended
links (matching context and feature indices) are design hypotheses,
not human judgments. Plain lines may also contribute meaning.

For both arms and both readings:

1. Primary: within each context subtract the crossed detail's role
   from the intended detail's role. Count strict intended wins on
   both readings, losses, ties and transitions. Repeat with feature
   fixed across contexts as a secondary view of the same grades.
2. Subtract plain-line vividness from each detailed line's vividness
   in the same context, and compare intended role with plain role.
   Report all differences, drift, endpoints and coverage. Describe
   explanations without treating them as independent labels.
3. Advance the feature check only to broader testing if it has at
   least three of four stable primary wins, more than removal alone,
   at least six of eight stable vividness wins over plain lines, and
   no intended role below 2. Show both blocks separately. The sample
   is too small to infer population effects or reader alignment.

Use current-account GPT-6.1 Sol/high, tools off, one poem and one
arm per session. Each pass uses prompt SHA-256 order with identical
bytes and no visible condition tags. The 24 planned second readings
are new observations, not retries. Keep any failure or ambiguous
attempt, stop without replacement, and require all 48 valid responses
for a decision. No other judgments, stored reader ratings or held
requests are inputs.
