"""Calibrated synthetic vendor/transaction data.
Schema mirrors the Kaggle 'Vendor Performance' dataset so real CSVs can be
dropped into data/raw/ as a replacement (see README)."""
import numpy as np
import pandas as pd
from . import config as C

rng = np.random.default_rng(C.SEED)


def _bisect_rest_scale(w_top, w_rest, target):
    lo, hi = 1e-4, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        share = w_top.sum() / (w_top.sum() + mid * w_rest.sum())
        lo, hi = (mid, hi) if share > target else (lo, mid)
    return (lo + hi) / 2


def generate():
    # ---------- Vendors ----------
    vids = 1000 + 7 * np.arange(C.N_VENDORS)
    boutique = rng.choice(C.N_VENDORS, 18, replace=False)          # low-volume, high-margin
    is_boutique = np.zeros(C.N_VENDORS, bool); is_boutique[boutique] = True
    markup = np.where(is_boutique, rng.normal(1.62, 0.05, C.N_VENDORS),
                                   rng.normal(1.40, 0.05, C.N_VENDORS)).clip(1.15, 2.2)
    lead = rng.integers(4, 15, C.N_VENDORS)
    top10_idx = np.where(~is_boutique)[0][:10]

    w_top = rng.lognormal(2.0, 0.45, 10)
    w_rest = rng.lognormal(0.0, 0.70, C.N_VENDORS - 10)
    s = _bisect_rest_scale(w_top, w_rest, C.TARGET_TOP10)
    weights = np.empty(C.N_VENDORS)
    weights[top10_idx] = w_top
    rest_idx = np.setdiff1d(np.arange(C.N_VENDORS), top10_idx)
    weights[rest_idx] = s * w_rest
    weights /= weights.sum()

    vendors = pd.DataFrame({"VendorNumber": vids,
                            "VendorName": [f"V{i:02d} Beverage Co" for i in range(C.N_VENDORS)],
                            "LeadTimeDays": lead, "Segment": np.where(is_boutique, "Boutique", "Volume")})

    # ---------- Brands (each belongs to one vendor) ----------
    owner = np.concatenate([np.tile(np.arange(C.N_VENDORS), 3),
                            rng.choice(C.N_VENDORS, C.N_BRANDS - 3 * C.N_VENDORS, p=weights)])[:C.N_BRANDS]
    base_cost = rng.lognormal(np.log(60), 0.50, C.N_BRANDS).clip(10, 300)
    sizes = rng.choice(["750ml", "1L", "1.75L", "375ml"], C.N_BRANDS, p=[.55, .2, .15, .1])
    ml = np.array([float(x.replace("ml", "").replace("L", "")) * (1000 if "L" in x and "ml" not in x else 1)
                   for x in sizes])
    dead = np.zeros(C.N_BRANDS, bool)
    dead_pool = np.where(np.isin(owner, rest_idx) & is_boutique[owner])[0]
    dead[rng.choice(dead_pool, 30, replace=False)] = True          # 30 zero-sales SKUs

    # Brand purchase weights: vendor share preserved; dead brands get tiny weight
    bw = np.empty(C.N_BRANDS)
    for v in range(C.N_VENDORS):
        m = owner == v
        w = np.where(dead[m], 0.08, 1.0)
        bw[m] = weights[v] * w / w.sum()
    bw /= bw.sum()

    brands = pd.DataFrame({"Brand": 10_000 + np.arange(C.N_BRANDS),
                           "Description": [f"Brand_{i} {'Premium' if is_boutique[owner[i]] else 'Classic'}" for i in range(C.N_BRANDS)],
                           "VendorNumber": vids[owner], "Size": sizes, "Volume": ml,
                           "PurchasePrice": base_cost.round(2),
                           "Classification": rng.integers(1, 3, C.N_BRANDS)})
    brands["Description"] = [f"Brand_{b} {'Premium' if is_boutique[owner[i]] else 'Classic'} {sizes[i]}"
                             for i, b in enumerate(brands["Brand"])]

    # ---------- Purchases ----------
    n = C.N_PURCHASES
    bidx = rng.choice(C.N_BRANDS, n, p=bw)
    vidx = owner[bidx]
    tier = rng.choice(len(C.BULK_TIERS), n, p=[.30, .30, .22, .12, .06])
    qty = np.array([rng.integers(C.BULK_TIERS[t][0], C.BULK_TIERS[t][1] + 1) for t in tier])
    factor = np.array([C.BULK_TIERS[t][2] for t in tier])
    unit = (base_cost[bidx] * factor * rng.uniform(0.97, 1.03, n)).round(2)

    # Keep dead-brand purchase value below the unsold-capital target
    dead_val = (qty * unit)[dead[bidx]].sum()
    if dead_val > 0.85 * C.TARGET_UNSOLD:
        f = 0.85 * C.TARGET_UNSOLD / dead_val
        m = dead[bidx]
        qty[m] = np.maximum(1, (qty[m] * f).astype(int))

    dollars = (qty * unit).round(2)
    city = rng.integers(0, C.N_CITIES, n)
    po = pd.Timestamp(C.START) + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
    actual_lead = np.maximum(1, lead[vidx] + np.where(rng.random(n) < .85, 0, rng.integers(1, 8, n))
                             - rng.integers(0, 3, n))
    recv = po + pd.to_timedelta(actual_lead, unit="D")
    inv = recv + pd.to_timedelta(rng.integers(1, 6, n), unit="D")

    purchases = pd.DataFrame({
        "InventoryId": [f"{i+1}_{C.CITIES[i]}" for i in city],
        "Brand": brands["Brand"].values[bidx], "Description": brands["Description"].values[bidx],
        "Size": sizes[bidx], "VendorNumber": vids[vidx],
        "VendorName": vendors["VendorName"].values[vidx],
        "PONumber": 10_000 + np.arange(n), "PODate": po.strftime("%Y-%m-%d"),
        "ReceivingDate": recv.strftime("%Y-%m-%d"), "InvoiceDate": inv.strftime("%Y-%m-%d"),
        "PayDate": (inv + pd.Timedelta(days=30)).strftime("%Y-%m-%d"),
        "PurchasePrice": unit, "Quantity": qty, "Dollars": dollars,
        "Classification": brands["Classification"].values[bidx]})

    # ---------- Vendor invoices (aggregated vendor × invoice-week) ----------
    wk = pd.to_datetime(purchases["InvoiceDate"]).dt.strftime("%G-W%V")
    vi = (purchases.assign(Week=wk)
          .groupby(["VendorNumber", "VendorName", "Week"], as_index=False)
          .agg(InvoiceDate=("InvoiceDate", "max"), Quantity=("Quantity", "sum"), Dollars=("Dollars", "sum")))
    vi["Freight"] = (vi["Dollars"] * rng.uniform(.006, .018, len(vi))).round(2)
    vi["Approval"] = np.where(rng.random(len(vi)) < .93, "Approved", "Pending")
    vi = vi.drop(columns="Week")

    # ---------- Sales (dead brands excluded) ----------
    n = C.N_SALES
    active = np.where(~dead)[0]
    pa = bw[active] / bw[active].sum()
    sidx = rng.choice(active, n, p=pa)
    svidx = owner[sidx]

    cost_map = (purchases.groupby("Brand").apply(lambda g: g["Dollars"].sum() / g["Quantity"].sum(),
                include_groups=False))
    brand_cost = brands.set_index("Brand").index.map(cost_map).to_series().fillna(
                 pd.Series(base_cost * 0.9, index=brands["Brand"])).values

    sqty = rng.lognormal(np.log(60), 0.9, n)
    price = brand_cost[sidx] * markup[svidx] * rng.uniform(0.95, 1.05, n)
    excise_rate = ml[sidx] * 0.0004
    mw = np.array([.07, .07, .08, .08, .08, .08, .08, .08, .09, .09, .10, .11]); mw /= mw.sum()
    month = rng.choice(12, n, p=mw)
    day = rng.integers(1, 28, n)
    sdate = pd.to_datetime([f"2025-{m+1:02d}-{d:02d}" for m, d in zip(month, day)])
    scity = rng.integers(0, C.N_CITIES, n)

    # --- Exact calibration: scale qty to hit COGS+Tax = Sales−Profit; scale price to hit Sales ---
    unit_cost = brand_cost[sidx]
    scale_q = (C.TARGET_SALES - C.TARGET_PROFIT) / (sqty * (unit_cost + excise_rate)).sum()
    sqty = np.maximum(1, np.round(sqty * scale_q)).astype(int)
    sdollars = sqty * price
    price = (price * C.TARGET_SALES / sdollars.sum()).round(2)
    sdollars = (sqty * price).round(2)
    excise = (sqty * excise_rate).round(2)

    sales = pd.DataFrame({
        "InventoryId": [f"{i+1}_{C.CITIES[i]}" for i in scity],
        "Brand": brands["Brand"].values[sidx], "Description": brands["Description"].values[sidx],
        "Size": sizes[sidx], "SalesQuantity": sqty, "SalesDollars": sdollars,
        "SalesPrice": price, "SalesDate": sdate.strftime("%Y-%m-%d"),
        "Volume": ml[sidx], "Classification": brands["Classification"].values[sidx],
        "ExciseTax": excise, "VendorNo": vids[svidx],
        "VendorName": vendors["VendorName"].values[svidx]})

    # ---------- Inventory snapshots ----------
    purch_bc = purchases.assign(City=purchases["InventoryId"]).groupby(["Brand", "InventoryId"])["Quantity"].sum()
    sold_bc = sales.groupby(["Brand", "InventoryId"])["SalesQuantity"].sum()
    cost_by_brand = dict(zip(brands["Brand"], brand_cost))
    rows = []
    for b_i, b in enumerate(brands["Brand"]):
        for c_i in range(C.N_CITIES):
            iid = f"{c_i+1}_{C.CITIES[c_i]}"
            begin = int(rng.integers(20, 400))
            p = int(purch_bc.get((b, iid), 0)); s_ = int(sold_bc.get((b, iid), 0))
            rows.append((b, iid, begin, max(0, begin + p - s_), cost_by_brand[b]))
    inv_df = pd.DataFrame(rows, columns=["Brand", "InventoryId", "Begin", "End", "Cost"])

    # Calibrate dead-stock capital to target via begin-on-hand of dead brands
    dead_mask = inv_df["Brand"].isin(brands.loc[dead, "Brand"])
    dead_end_val = (inv_df.loc[dead_mask, "End"] * inv_df.loc[dead_mask, "Cost"]).sum()
    gap = C.TARGET_UNSOLD - dead_end_val
    if gap > 0:
        w = rng.random(dead_mask.sum()); w /= w.sum()
        add_units = np.round(gap * w / inv_df.loc[dead_mask, "Cost"].values).astype(int)
        inv_df.loc[dead_mask, "Begin"] += add_units
        inv_df.loc[dead_mask, "End"] += add_units

    def snap(col, date):
        d = inv_df[inv_df[col] > 0].copy()
        d["Description"] = d["Brand"].map(brands.set_index("Brand")["Description"])
        d["Size"] = d["Brand"].map(brands.set_index("Brand")["Size"])
        d["Price"] = d["Cost"].round(2); d["City"] = d["InventoryId"].str.split("_").str[1]
        d = d.rename(columns={col: "onHand"})
        d["startDate" if col == "Begin" else "endDate"] = date
        return d[["InventoryId", "City", "Brand", "Description", "Size", "onHand", "Price",
                  "startDate" if col == "Begin" else "endDate"]]

    tables = {"vendors": vendors, "purchase_prices": brands.drop(columns="VendorNumber"),
              "purchases": purchases, "vendor_invoice": vi, "sales": sales,
              "begin_inventory": snap("Begin", C.START), "end_inventory": snap("End", C.END),
              "brand_vendor_map": brands[["Brand", "VendorNumber"]]}
    for name, df in tables.items():
        df.to_csv(C.RAW / f"{name}.csv", index=False)
    total_txn = len(purchases) + len(sales) + len(vi)
    print(f"[generate] {total_txn:,} transactions written to data/raw/")
    return tables


if __name__ == "__main__":
    generate()
