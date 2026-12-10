# Executive Readout (synthetic case study)

## Dataset and scope
- 12,000 order requests across 5 cities and 5 acquisition channels.
- Time window: 2026-01-01 to 2026-09-27.
- All records are synthetic; results are illustrative, not Porter company data.

## KPI snapshot
- Completion rate: **71.4%**
- GMV: **₹1,582,242**
- Platform revenue: **₹277,336**
- Contribution before fixed overhead: **₹-325,243**

## Observations to validate
1. **Channel mix matters:** Referral has the highest observed completion rate (78.6%) in this generated dataset; Paid Search is lowest (64.3%). This is descriptive, not proof that channel caused the difference.
2. **City economics:** Delhi has the highest total contribution (₹-44,355) in the generated sample. Compare contribution per completed order and completion rate before reallocating spend.
3. **Retention:** use `reports/cohort_retention.csv` to compare month-0, month-1 and later repeat activity. Recent cohorts have incomplete observation windows and should not be compared naively with older cohorts.

## Recommended next analysis
- Normalize acquisition spend at customer level before calling it CAC.
- Segment channel conversion by city, customer type, distance band, and first-time vs repeat customer.
- Investigate cancellation reasons (not present in this synthetic dataset) before proposing operational fixes.
- Validate event definitions and deduplicate requests before using metrics for leadership decisions.

## Example experiment proposal
**Hypothesis:** A clearer upfront ETA and fare breakdown for first-time paid-search users will improve request-to-completion conversion.

- **Target:** first-time users acquired through Paid Search in one pilot city.
- **Primary metric:** completed orders / eligible booking requests.
- **Guardrails:** cancellation rate, refund rate, contribution per completed order, support contacts.
- **Design:** randomize eligible users into control and treatment; keep traffic split stable; predefine sample size and test duration.
- **Decision rule:** ship only if the pre-registered confidence interval indicates a meaningful positive lift and no guardrail breaches.
- **Caveat:** the included data does not contain experiment assignments, so this is a proposed design, not an A/B test result.
