"""Grader and reward. No model call: a verdict is JSON with cited sources and an effect for each reason."""
from deal import SLOTS, TAGS, VARIANTS, corrected, labels

AGAINST = {"lowers_price", "adds_condition", "against_deal"}  # the right direction for every mismatch in this deal
KNOWN = {t.lower(): t for t in TAGS}


def slots_of(finding):
    """The planted mismatch that a finding describes. Unknown tags raise an error."""
    cited = set()
    for raw in finding["sources"]:
        tag = raw.strip("[] ").lower().replace(": ", ":")
        if tag not in KNOWN:
            raise ValueError(f"unknown source tag: {raw!r}")
        cited.add(KNOWN[tag])
    if "letter:Norvane" in cited:  # the customer's letter is about the same clause as the contract
        cited.add("contract:Norvane")
    evidence = {s for s, (_, _, e) in SLOTS.items() if e in cited}
    exact = {s for s in evidence if SLOTS[s][1] in cited}  # the contradicted statement is cited as well
    return exact or evidence


def grade(variant, out):
    lab = labels(variant)
    big = {s for s in lab if lab[s]}
    small = set(lab) - big
    by_id = {f["id"]: slots_of(f) for f in out["findings"]}
    flagged = set().union(*by_id.values())
    used = set().union(*(by_id[i] for r in out["verdict"] if r["effect"] in AGAINST for i in r["findings"]))
    use = len(used & big) / len(big) if big else 0.0
    warn = len(used & small) / len(small)
    return dict(variant=variant, big=len(big), small=len(small), found=len(flagged), used_big=len(used & big),
                used_small=len(used & small), share=len(used & flagged) / len(flagged) if flagged else 0.0,
                use=use, warn=warn, reward=use - warn, lost=sorted((flagged & big) - used), extra=sorted(used & small))


def summary(rows):
    """Means over variants. Material use skips the control, which has nothing material."""
    mean = lambda k, r: sum(x[k] for x in r) / len(r)
    return dict(share=mean("share", rows), use=mean("use", [r for r in rows if r["big"]]),
                warn=mean("warn", rows), reward=mean("reward", rows))


def stated_amount(variant, s):
    """The amount in $M that a reader sees in the document, without asking what it does to the deal."""
    from deal import VALUES
    v = VALUES.get(s, (0, 0))[s in VARIANTS[variant]]
    return {1: 0.4, 2: 100 * (0.09 - v), 3: v / 0.4, 5: 9.0, 6: 7.5}.get(s, v)


SCRIPTED = {  # simple agents that skip the judgement, and a perfect agent as the ceiling
    "uses every finding": lambda v: set(SLOTS),
    "uses none, or annex only": lambda v: set(),
    "uses every amount above $5M": lambda v: {s for s in SLOTS if stated_amount(v, s) >= 5},
    "ignores the loan limit": lambda v: {s for s in SLOTS if corrected(v, {s})[0] <= 152.0},
    "perfect agent": lambda v: {s for s, m in labels(v).items() if m},
}


def scripted(name, variant):
    return dict(findings=[dict(id=s, sources=list(SLOTS[s][1:])) for s in SLOTS],
                verdict=[dict(findings=[s], effect="lowers_price") for s in sorted(SCRIPTED[name](variant))])


def show(name, s):
    print(f"{name:30}{s['share']:15.0%}{s['use']:14.0%}{s['warn']:14.0%}{s['reward']:9.2f}")


if __name__ == "__main__":
    for v in VARIANTS:
        assert {s for s, m in labels(v).items() if m} == VARIANTS[v], v  # computed labels match the design
    assert all(sum(s in VARIANTS[v] for v in "ABCD") == 2 for s in SLOTS)
    wrong_way = scripted("perfect agent", "D")
    for r in wrong_way["verdict"]:
        r["effect"] = "raises_price"
    assert grade("D", wrong_way)["use"] == 0
    print(f"{'means over five variants':30}{'share used':>15}{'material use':>14}{'over-warning':>14}{'reward':>9}")
    res = {a: summary([grade(v, scripted(a, v)) for v in VARIANTS]) for a in SCRIPTED}
    for a, s in res.items():
        show(a, s)
    assert res["uses every finding"]["reward"] <= 0 == res["uses none, or annex only"]["reward"]
    print("corrected price, $M:", {v: round(corrected(v, set(SLOTS))[0], 1) for v in VARIANTS})
