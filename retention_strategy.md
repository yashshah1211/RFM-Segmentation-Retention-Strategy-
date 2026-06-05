# Retention Strategy

## Segment Design

RFM scores are quintiles where higher is better for frequency and monetary value, and higher recency score means a more recent purchase. Segments then combine RFM with support sentiment, returns, web/app activity, discount exposure, campaign history, and CRM priority.

## Segment Summary

| segment_name       | customers | churn_rate | avg_monetary | avg_recency | avg_priority |
| ------------------ | --------- | ---------- | ------------ | ----------- | ------------ |
| Champions          | 284       | 0.099      | 5002.358     | 20.792      | 15.294       |
| Loyal Customers    | 313       | 0.243      | 4067.589     | 49.812      | 15.194       |
| At-Risk Value      | 94        | 0.415      | 3592.598     | 90.617      | 14.467       |
| Discount-Sensitive | 713       | 0.623      | 2450.069     | 117.017     | 13.547       |
| Dormant            | 394       | 0.881      | 1977.071     | 184.373     | 13.350       |
| Service-Recovery   | 126       | 0.484      | 927.249      | 37.437      | 8.153        |
| Nurture            | 476       | 0.277      | 934.761      | 39.695      | 6.334        |

## Recommended Actions

| segment_name       | retention_action                                                                            |
| ------------------ | ------------------------------------------------------------------------------------------- |
| Champions          | Early access, replenishment reminders, loyalty recognition; avoid unnecessary discounts.    |
| Loyal Customers    | Personalized bundles and subscription/replenishment nudges.                                 |
| At-Risk Value      | Prioritized win-back with concierge support plus limited value-added offer.                 |
| Discount-Sensitive | Margin-aware offer ladder, bundles, free shipping thresholds, and holdout testing.          |
| Dormant            | Low-cost reactivation only; suppress expensive offers unless high historical value.         |
| Service-Recovery   | Resolve complaint root cause first, then send apology credit or replacement as appropriate. |
| Nurture            | Content, category education, and low-cost lifecycle messaging.                              |

## Budget Prioritization

Assumed pilot budget: INR 35,000. If the average paid intervention costs INR 40, the first wave can contact about 875 customers.

Prioritize `At-Risk Value`, `Service-Recovery`, and high-priority `Discount-Sensitive` customers first. This targets customers with recoverable value or a clear remediable pain point, instead of spending on every dormant account.

First-wave customer count selected by the budget rule: 875.
