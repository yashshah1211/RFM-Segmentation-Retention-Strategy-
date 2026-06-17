from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SNAPSHOT = pd.Timestamp("2025-09-30")


def main():
    customers = pd.read_csv(DATA / "customers.csv", parse_dates=["signup_date"])
    orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
    tickets = pd.read_csv(DATA / "support_tickets.csv", parse_dates=["ticket_date"])
    web = pd.read_csv(DATA / "web_events_snapshot.csv", parse_dates=["snapshot_date"])
    interventions = pd.read_csv(DATA / "intervention_history.csv", parse_dates=["snapshot_date"])

    pre = orders[orders.order_date <= SNAPSHOT].copy()
    # Deduplicate: Remove '_DUP' suffix and drop duplicate order rows
    pre["order_id"] = pre["order_id"].astype(str).str.replace("_DUP", "")
    pre = pre.drop_duplicates(subset=["order_id"])
    # Cap outlier gross amounts at 99th percentile
    cap_val = pre["gross_amount"].quantile(0.99)
    pre["gross_amount"] = pre["gross_amount"].clip(upper=cap_val)
    
    rfm = pre.groupby("customer_id").agg(
        last_order_date=("order_date", "max"),
        frequency=("order_id", "count"),
        monetary=("gross_amount", "sum"),
        avg_discount_pct=("discount_pct", "mean"),
        return_rate=("returned", "mean"),
        category_diversity=("category", "nunique"),
        avg_rating=("rating", "mean"),
    ).reset_index()
    rfm["recency_days"] = (SNAPSHOT - rfm.last_order_date).dt.days
    t90 = tickets[tickets.ticket_date >= SNAPSHOT - pd.Timedelta(days=90)]
    support = t90.groupby("customer_id").agg(
        ticket_count_90d=("ticket_id", "count"),
        negative_ticket_rate_90d=("sentiment_score", lambda s: float((s < 0).mean())),
    ).reset_index()
    seg = customers.merge(rfm, on="customer_id", how="left").merge(support, on="customer_id", how="left")
    seg = seg.merge(web, on="customer_id", how="left").merge(interventions, on="customer_id", how="left")
    for col in ["frequency", "monetary", "avg_discount_pct", "return_rate", "category_diversity", "ticket_count_90d", "negative_ticket_rate_90d"]:
        seg[col] = seg[col].fillna(0)
    seg["recency_days"] = seg.recency_days.fillna(999)
    seg["r_score"] = pd.qcut(seg.recency_days.rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    seg["f_score"] = pd.qcut(seg.frequency.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    seg["m_score"] = pd.qcut(seg.monetary.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def assign(r):
        if r.r_score >= 4 and r.f_score >= 4 and r.m_score >= 4 and r.return_rate < 0.2:
            return "Champions"
        if r.f_score >= 4 and r.r_score >= 3:
            return "Loyal Customers"
        if r.avg_discount_pct >= 0.25 and r.frequency >= 2:
            return "Discount-Sensitive"
        if r.recency_days >= 120 or (r.sessions_30d <= 1 and r.last_visit_days_ago >= 20):
            return "Dormant"
        if r.recency_days >= 60 and r.m_score >= 3:
            return "At-Risk Value"
        if r.ticket_count_90d > 0 and r.negative_ticket_rate_90d > 0:
            return "Service-Recovery"
        return "Nurture"

    seg["segment_name"] = seg.apply(assign, axis=1)
    seg["priority_score"] = seg.m_score * 2 + seg.f_score + seg.recency_days.clip(0, 180) / 45 + seg.negative_ticket_rate_90d * 2
    cols = ["customer_id", "segment_name", "recency_days", "frequency", "monetary", "r_score", "f_score", "m_score", "return_rate", "avg_discount_pct", "category_diversity", "ticket_count_90d", "negative_ticket_rate_90d", "sessions_30d", "last_visit_days_ago", "last_campaign_received", "manual_priority_bucket", "priority_score"]
    seg[cols].to_csv(ROOT / "segments.csv", index=False)
    print("segments.csv regenerated.")


if __name__ == "__main__":
    main()
