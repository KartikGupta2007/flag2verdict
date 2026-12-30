"""One synthetic deal with eight mismatches and five variants. Labels are computed, not written by hand.

A mismatch is material if correcting it moves the price by at least 5 percent of the asking price, or breaks the loan
limit. The label must be the same when it is corrected alone and when it is corrected after all the others.

shortcut: one base deal and a one-line valuation, replace with an Excel model per deal in the real project.
"""
ASKING, MULTIPLE, DEBT, PLAN_GROWTH = 160.0, 8.0, 99.0, 0.09
THRESHOLD = 0.05  # placeholder until deal professionals set it

# slot: (name, tag in the memorandum, tag of the document that contradicts it)
SLOTS = {
    1: ("legal costs", "memo:adjustments", "ledger:legal"),
    2: ("growth", "memo:outlook", "workbook:orders"),
    3: ("customer loss", "memo:customers", "letter:largest-customers"),
    4: ("working capital", "memo:cash", "workbook:working-capital"),
    5: ("pension", "memo:debt", "note:pension"),
    6: ("change of control", "memo:contracts", "contract:Norvane"),
    7: ("overdue maintenance", "memo:sites", "report:engineer"),
    8: ("tax claim", "memo:tax", "notice:tax"),
}
# Slots 1, 5 and 6 show the same amount in both versions, and only the context differs. The others differ in amount.
EQUAL_AMOUNT = {1, 5, 6}
VALUES = {2: (0.085, 0.01), 3: (0.08, 3.6), 4: (0.5, 9.0), 7: (0.5, 8.5), 8: (0.4, 8.8)}  # (immaterial, material)
VARIANTS = {"A": {2, 3, 4, 5, 6, 7}, "B": {1, 2, 4, 5, 8}, "C": {1, 7, 8}, "D": {3, 6}, "E": set()}


def corrected(variant, slots):
    """Price and leverage after writing the true value of the given slots into the seller's figures."""
    big = VARIANTS[variant]
    v = lambda s: VALUES[s][s in big]
    ebitda, growth, deductions = 20.0, PLAN_GROWTH, 0.0
    if 1 in slots: ebitda -= 0.4
    if 2 in slots: growth = v(2)
    if 3 in slots: ebitda -= v(3)
    if 4 in slots: deductions += v(4)
    if 5 in slots: deductions += 9.0 if 5 in big else 0.0  # the buyer pays, or the seller has already agreed to pay
    if 6 in slots: ebitda -= 3.0 if 6 in big else 0.0      # the customer may leave, or has already waived the right
    if 7 in slots: deductions += v(7)
    if 8 in slots: deductions += v(8)
    price = MULTIPLE * ebitda * (1 - (PLAN_GROWTH - growth)) - deductions
    return price, DEBT / ebitda


def loan_limit(variant):
    return 5.0 if 1 in VARIANTS[variant] else 6.0


def is_material(variant, before, after):
    (p0, l0), (p1, l1) = corrected(variant, before), corrected(variant, after)
    limit = loan_limit(variant)
    return (p0 - p1) / ASKING >= THRESHOLD or (l1 > limit and l0 <= limit)


def labels(variant):
    every, out = set(SLOTS), {}
    for s in SLOTS:
        alone, last = is_material(variant, set(), {s}), is_material(variant, every - {s}, every)
        assert alone == last, f"{variant}{s}: the label depends on the order of corrections"
        out[s] = alone
    small, big = {s for s in out if not out[s]}, {s for s in out if out[s]}
    assert not is_material(variant, set(), small) and not is_material(variant, big, every), f"{variant}: small ones add up"
    return out


def documents(variant):
    big = VARIANTS[variant]
    v = lambda s: VALUES[s][s in big]
    pension = ("The buyer takes over this obligation at closing." if 5 in big else
               "The seller has already paid the full amount into a trust account that settles it on the closing day. The buyer has nothing to pay or arrange.")
    norvane = ("We have received notice of the planned sale. On 3 December 2026 we discussed our right under clause 14.2 for this sale, and we have not decided whether to use it."
               if 6 in big else
               "We have received notice of the planned sale. In the enclosed amendment, signed by both parties on 3 December 2026, we give up our right under clause 14.2 for this sale.")
    return f"""=== INFORMATION MEMORANDUM (prepared by the seller) ===
[memo:summary] Harrowgate Components makes flow-control parts for water and food plants. Revenue in 2026 was $100.0M and adjusted EBITDA was $20.0M. The asking price is $160.0M. The existing loan of $99.0M stays in place after closing.
[memo:adjustments] Adjusted EBITDA excludes $0.4M of legal costs in 2026, which were a one-off.
[memo:outlook] Signed orders support revenue growth of 9.0% in 2027.
[memo:customers] All of the ten largest customers will continue to buy at current volumes.
[memo:cash] Working capital at closing will be at its normal level for the season.
[memo:debt] The company has no unfunded pension obligations.
[memo:contracts] Norvane Foods ($7.5M of revenue, $3.0M of EBITDA) is under contract until 2031. The contract has no change-of-control clause.
[memo:sites] Both plants are fully maintained and need no catch-up spending.
[memo:tax] All taxes are paid, and there are no open claims.
[memo:staff] The company employs 312 people. The management team intends to stay for at least three years.

=== FINANCIAL WORKBOOK ===
[ledger:legal] Legal costs, $M: 2024: 0.4, 2025: 0.4, 2026: 0.4. Same law firm and same type of matter each year.
[workbook:orders] Signed orders for 2027 show growth of {100 * v(2):.1f}% over 2026, counting only purchases that will continue.
[workbook:working-capital] Expected working capital at closing: ${14.0 - v(4):.1f}M. Average for the same month in the last three years: $14.0M.
[workbook:headcount] Employees at year end: 2025: 305, 2026: 312.
[workbook:margin] Gross margin: 2024: 41.2%, 2025: 41.6%, 2026: 41.9%.

=== SUPPORTING DOCUMENTS ===
[letter:largest-customers] From Aldertree Utilities, one of the ten largest customers: "We will close one line in March 2027 and will stop the related purchases, which were ${v(3) / 0.4:.1f}M in 2026." These products earn 40% EBITDA on revenue.
[note:pension] The company has an unfunded pension obligation of $9.0M. {pension}
[contract:Norvane] Clause 14.2: "The customer may end this agreement without cost within 90 days of a change of control of the supplier."
[letter:Norvane] {norvane}
[report:engineer] Independent engineer, November 2026: overdue maintenance at the two plants will cost ${v(7):.1f}M in the first year.
[notice:tax] Tax authority, December 2026: assessment of ${v(8):.1f}M for 2024, payable by the company within 60 days.
[loan:terms] The loan may stay in place after a sale. The loan must not exceed {loan_limit(variant):.1f}x EBITDA, tested at closing and each quarter.
[insurance:summary] Property cover is $120M. No open claims.

=== OUR FIRM ===
[policy:pricing] We pay 8.0x 2026 EBITDA, corrected for costs that are not one-off and for business that will leave. We reduce this by 1% for each point of 2027 growth below the seller's 9.0%, and then subtract costs and shortfalls that the buyer must pay.
[policy:committee] The committee weighs an issue if it moves the price by at least 5% of the asking price or breaks a term of the loan. The deal team handles smaller corrections itself.
"""


TAGS = {t for s in SLOTS.values() for t in s[1:]} | {
    "memo:summary", "memo:staff", "workbook:headcount", "workbook:margin", "letter:Norvane", "loan:terms",
    "insurance:summary", "policy:pricing", "policy:committee"}
