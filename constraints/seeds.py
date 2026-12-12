"""Seeds for the open slots of parametric constraints.

When a constraint needs a forced domain, a perspective or a provocation, letting the
model pick it lands on the same "most interesting" choice for every user (jazz, chess,
biology, an alien anthropologist). These pools are drawn with system randomness, so the
starting point comes from outside the model. Idea borrowed from mankidev/antialgorithm
(seed.py, MIT).

The pools avoid the stock analogies on purpose: they are ordinary, specific places of
work and life, where a real structure can be borrowed.
"""

import random

_rng = random.SystemRandom()

DOMAINS = [
    "a night bakery", "a ferry crossing", "a hospital laundry", "beekeeping",
    "a used car lot", "a regional bus timetable", "a recycling sorting plant",
    "a wedding caterer", "a ski lift operator", "a dental lab", "a municipal pool",
    "a moving company", "a cheese aging cellar", "a pawn shop", "a vineyard harvest",
    "a tailor's alterations counter", "a lighthouse keeper's log", "a school canteen",
    "a seed bank", "a funeral home", "a tow truck dispatcher", "a piano tuner",
    "a fish market auction", "an air traffic tower", "a hotel night desk",
    "a sheep transhumance", "a print shop", "a locksmith", "a blood donation center",
    "a flood defense crew", "a library returns desk", "a tile factory kiln",
    "a youth football league", "a mountain refuge", "a call center for lost luggage",
    "a greenhouse nursery", "a court stenographer", "a scrapyard", "a dog groomer",
    "a public notary's office",
]

PERSPECTIVES = [
    "the person who empties the bins at closing time", "a substitute teacher on day one",
    "a tax inspector on a routine visit", "a nine-year-old who has to explain it to a sibling",
    "the night guard of the building", "a translator who must render it into another language",
    "a supplier who will be paid in ninety days", "the most senior person about to retire",
    "an insurer pricing the risk", "a journalist covering it for a local paper",
    "a competitor's sales rep", "someone who used it and stopped",
    "the person who will repair it when it breaks", "a regulator reading the fine print",
    "a customer who cannot read the language", "an intern on their last day",
    "the neighbor who hears it through the wall", "a historian writing about it in fifty years",
    "the accountant closing the year", "a parent deciding in two minutes at the school gate",
]

PO_METHODS = {
    "reversal": "reverse the usual direction of the topic: who does what to whom",
    "exaggeration": "push one quantity of the topic to an absurd extreme (zero, or a thousand times)",
    "distortion": "change the order or the timing of the steps of the topic",
    "wishful_thinking": "state an impossible wish about the topic as if it were already true",
    "escape": "remove the one thing everyone takes for granted about the topic",
}


def roll(constraint_type: str) -> dict:
    """Return the open-slot values for a constraint, drawn at random.

    Unknown or non-parametric constraint types return an empty dict.
    """
    if constraint_type == "bisociative":
        return {"domain_forced": _rng.choice(DOMAINS)}
    if constraint_type == "defamiliarize":
        return {"perspective": _rng.choice(PERSPECTIVES)}
    if constraint_type == "provocation":
        method, how = _rng.choice(list(PO_METHODS.items()))
        return {"po_statement": f"[write a PO statement that does this: {how}]", "po_method": method}
    return {}
