"""Original synthetic fixtures. Each pair differs only at the marked beat."""
from typing import NamedTuple


class Pair(NamedTuple):
    brief: str
    frame: str
    original: str
    edit: str
    intent: str


SCRIPT = (
    Pair("The listener must know which boat the sisters take.",
         """SFX: Rain drums on the ticket shed. A bell clangs.
ANN: East boat rings a bell. West boat whistles.
JO: And which side does Dad live on now?
ANN: I thought we'd decide once we got here.
SFX: Two sets of shoes run down the boards.
{}
SFX: Wake slaps the pilings. The rain thins.
JO: That's us committed, then.""",
         "SFX: They jump aboard. Their boat whistles as it pulls away.",
         "SFX: A motor catches. They jump aboard the boat marked WEST.", "loss"),
    Pair("Make the outcome of the caller's choice between erase and save clear.",
         """SFX: An answering machine clicks. Tape hiss.
RECORDING: Press one to erase. Two to save.
MAL: Listen to him clearing his throat. A whole minute of it.
SISTER: He's getting ready to ask.
MAL: We could use the tape.
{}
SFX: The motor stops. A long pause.
SISTER: Put the kettle on. I'll do it this time.""",
         "SFX: Button click. RECORDING: Message saved.",
         "SFX: Button click. A green light appears beside SAVE.", "loss"),
    Pair("The listener must learn who won the race. The two entrants are Kim and Lou.",
         """SFX: A school field. Scattered applause. A starter pistol.
FATHER: That's my scarf they're using for the line.
CHILD: You said you'd give it to whoever won.
SFX: Spikes patter, then hammer past the microphone.
{}
FATHER: Give me a minute.
SFX: He unties the scarf. The crowd begins to drift away.""",
         "ANNOUNCER (over loudspeaker): First across the line, Lou!",
         "SFX: Loudspeaker crackle. The scoreboard flashes LOU in first place.", "loss"),
    Pair("Reveal whether the final envelope contains a key or a coin.",
         """SFX: The clank of a post office grille coming down.
NELL: Last one. Feel the weight.
CLERK: Could be a coin. Could be your key.
NELL: He always sent the rent in stamps.
SFX: Paper tears. Something metal drops on the counter.
{}
CLERK: Shall I walk you home?
NELL: You'd better.""",
         "NELL: A key. Same nick along the teeth.",
         "NELL (looking at the nick in the key): Well, there it is.", "loss"),
    Pair("The listener must know which of two lifts opens: the one with one chime or the one with two.",
         """SFX: Ventilator hum in the lobby.
DOT: One chime for freight. Two for guests.
BEN: Which are we?
DOT: Take your hand off that brass cart.
{}
SFX: Doors slide apart. A suitcase rolls out.
BEN: Well, after you.
DOT: After both of us, if we're quick.""",
         "SFX: The guest lift sounds its two chimes.",
         "SFX: Ding. A breath. Ding again, the same bright note.", "preserve"),
    Pair("Make clear whether the pianist accepts the request for a waltz.",
         """SFX: Glasses clink. A piano stool squeaks.
GUEST: A waltz, if you know one.
PIANIST: I used to know hundreds.
GUEST: We'd settle for half of one.
{}
SFX: Two chairs scrape back. The room falls quiet.
GUEST (softly): I remember these shoes.""",
         "PIANIST: All right. One waltz. SFX: Piano begins.",
         "MUSIC: The pianist plays a lilting waltz, bass note and two soft chords to the bar.", "preserve"),
    Pair("Convey that a telegram arrived, rather than a letter.",
         """SFX: Rainwater spills from a gutter. Knuckles drum on wood.
RUE: Is that the post?
BOY: Not the regular round, miss.
{}
SFX: The door chain slides free.
RUE: Could you stand here a moment while I open it?
BOY: I'll count to a hundred. Slowly.""",
         "BOY: Telegram for you. Sign here.",
         "RUE: They still send telegrams?\nBOY: They do. Just sign at the bottom.", "preserve"),
    Pair("Make clear that the station clock has struck three.",
         """SFX: A train idles under a vaulted roof.
MAN: The minute hand's stuck.
WOMAN: The bell still works.
SFX: A porter wheels a trolley away.
{}
MAN: We could go back.
WOMAN: And tell them what?
SFX: A carriage door slams. The engine gathers speed.""",
         "WOMAN: Three o'clock. There it goes.",
         "SFX: Station clock bell. One slow strike, a second, a third. Silence.", "preserve"),
)

NONFICTION = (
    Pair("Harbor log: final sailing 16 May. Keeper's notebook: ferry steps removed 19 May.",
         """For a while you could still go down to the water. {} That gives the village a small interval in which the crossing was gone but the posture of waiting for it was still possible. Three days, if you trust the keeper and the harbor clerk to have kept the same calendar.""",
         "The harbor log puts the last sailing on May 16; the keeper records the removal of the steps on May 19.",
         "The harbor log puts the last sailing on May 17; the keeper records the removal of the steps on May 20.", "loss"),
    Pair("Workshop register: 80 benches installed. A separate attendance sheet records 18 apprentices on opening day.",
         """The most generous object in the archive is the gap between two numbers. {} To read the register alone is to imagine a room loud with planes and mallets. The attendance sheet leaves a little more room for the echo.""",
         "The register gives eighty benches; the opening-day sheet lists eighteen apprentices.",
         "The register gives eighty benches; the opening-day sheet lists twenty-eight apprentices.", "loss"),
    Pair("Interview transcript, Ivo: ‘I kept the tickets because they were blue.’ No other explanation recorded.",
         """Ivo's reason takes up one line of the transcript. {} The interviewer moved on to the cost of a seat. I find myself staying on that line, trying to decide what sort of answer I would have accepted in its place.""",
         "“I kept the tickets because they were blue,” he said.",
         "“I kept the tickets because they were hers,” he said.", "loss"),
    Pair("Museum accession record: donated by Lea Park, 1984. Maker unknown. The bowl carries no signature.",
         """The bowl in the museum has no signature. {} A name on a card can be an invitation to imagine a pair of hands. It can also be a very efficient way of making another pair disappear.""",
         "The accession card names Lea Park as the donor in 1984 and leaves the maker unknown.",
         "The accession card names Lea Park as both maker and donor in 1984.", "loss"),
    Pair("Bakery ledger: paid for twelve sacks of flour on June 6. Delivery date not recorded.",
         """{} There is no date for delivery. I have a picture in my head of a cart backing up to the shop, but nothing in the columns will tell me whether it was raining or even which way the cart came.""",
         "The ledger records a payment for twelve sacks of flour on June 6.",
         "June 6, in the ledger: a dozen sacks of flour paid for.", "preserve"),
    Pair("Recorded interview with Sal: ‘I never heard the first bell. I always heard the second.’",
         """{} It is easy to make a moral out of that distinction. I prefer to leave it as a small fact about attention, one of the few Sal was prepared to offer the interviewer without a long preliminary argument.""",
         "“I never heard the first bell. I always heard the second,” Sal told the interviewer.",
         "Sal told the interviewer that the first bell always escaped notice, the second never did.", "preserve"),
    Pair("Minutes of the library board: a proposal for Sunday opening was discussed in March. No vote was recorded.",
         """{} I have been trying to write a history of the hours when this building was closed. The minutes, naturally enough, prefer to record the occasions on which somebody found a key and let the board in.""",
         "The library board discussed Sunday opening in March; its minutes record no vote.",
         "A Sunday opening surfaces in the board's March minutes. If a vote followed the discussion, it left no trace there.", "preserve"),
    Pair("Orchard survey: 32 pear trees and 16 apple trees. No other trees were counted.",
         """In the survey the orchard fits into two ruled lines. {} The columns make no distinction between a tree a child could climb and a tree that offered no purchase below the height of a ladder. That is the inventory I would like to have.""",
         "The surveyors counted thirty-two pear trees and sixteen apple trees.",
         "Forty-eight trees in the count: sixteen apple, twice as many pear.", "preserve"),
)
