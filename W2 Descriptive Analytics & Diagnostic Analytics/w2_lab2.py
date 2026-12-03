# %% บล็อกที่ 1: Step 2 - Data Preparation (ETL)
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. EXTRACT: โหลดข้อมูลพร้อมรักษาข้อความ "None" ไว้
df = pd.read_csv(
    "retail_analytics.csv",
    parse_dates=["TransactionDate"],
    keep_default_na=False,
)

# 2. TRANSFORM: แตกคอลัมน์เวลา (Year, Month, Quarter)
df["Year"] = df["TransactionDate"].dt.year
df["Month"] = df["TransactionDate"].dt.month
df["Quarter"] = df["TransactionDate"].dt.quarter.map(
    {1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"}
)

# 3. TRANSFORM: ติดธงธุรกรรมกำไรต่ำ (ต่ำกว่าเปอร์เซ็นไทล์ที่ 25)
profit_q25 = df["Profit"].quantile(0.25)
df["LowProfit"] = (df["Profit"] < profit_q25).astype(int)

print("Shape:", df.shape)
print("Duplicate rows:", df.duplicated().sum())
print(f"Low-profit threshold: ${profit_q25:.2f}")

# %% บล็อกที่ 2: Step 3 - Descriptive Analytics
# 1. สรุปยอดขายและกำไรตามภูมิภาค (Region)
region_stats = (
    df.groupby("Region")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalProfit=("Profit", "sum"),
        AvgMarginPct=("ProfitMarginPct", "mean"),
        Transactions=("TransactionID", "count"),
    )
    .sort_values("TotalRevenue", ascending=False)
)
print("\n--- Revenue & Profit by Region ---\n", region_stats)

# 2. สรุปยอดขายตามหมวดหมู่สินค้า (ProductCategory)
cat_stats = (
    df.groupby("ProductCategory")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalUnits=("UnitsSold", "sum"),
        AvgPrice=("UnitPrice", "mean"),
    )
    .sort_values("TotalRevenue", ascending=False)
)
print("\n--- Revenue by Product Category ---\n", cat_stats)

# 3. สรุป KPI ภาพรวม
print(f"\nTotal Revenue: ${df['Revenue'].sum():,.2f}")
print(f"Total Profit:  ${df['Profit'].sum():,.2f}")
print(f"Avg Margin:    {df['ProfitMarginPct'].mean():.1f}%")
print(f"Avg Satisfaction: {df['SatisfactionScore'].mean():.2f} / 5.0")

# %% บล็อกที่ 3: Step 4 - Diagnostic Analytics
# 1. เทียบกลุ่มกำไรปกติ (0) กับกำไรต่ำ (1)
lp_stats = (
    df.groupby("LowProfit")[
        [
            "Revenue",
            "Profit",
            "ProfitMarginPct",
            "DiscountPct",
            "ReturnRate",
            "DaysToShip",
        ]
    ]
    .mean()
    .round(3)
)
print("\n--- Low-Profit (1) vs Normal-Profit (0) ---\n", lp_stats)

# 2. หาต้นตอจากประเภทโปรโมชัน (PromotionType)
promo_profit = (
    df.groupby("PromotionType")
    .agg(
        AvgProfit=("Profit", "mean"),
        AvgDiscount=("DiscountPct", "mean"),
        LowProfitRate=("LowProfit", "mean"),
        Count=("TransactionID", "count"),
    )
    .sort_values("AvgProfit", ascending=False)
)
print("\n--- Promotion Type Analysis ---\n", promo_profit)

# 3. ตรวจจับค่าผิดปกติของยอดขาย (IQR Outlier Detection)
Q1, Q3 = df["Revenue"].quantile([0.25, 0.75])
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

outliers = df[(df["Revenue"] < lower) | (df["Revenue"] > upper)]
print(
    f"\nOutliers detected: {len(outliers)} transactions (Upper fence: ${upper:,.2f})"
)

# %% บล็อกที่ 4: Step 5 - Visualisation Dashboard (3x3 Grid)
fig, axes = plt.subplots(3, 3, figsize=(16, 12))
fig.suptitle(
    "Lab 2 — Descriptive & Diagnostic Analytics\nRetail Analytics Dataset (600 Transactions)",
    fontsize=14,
    fontweight="bold",
)

# 1. [0,0] Descriptive: Total Revenue by Region (เรียงจากมากไปน้อยบนลงล่างด้วย [::-1])
reg_rev = region_stats["TotalRevenue"][::-1]
axes[0, 0].barh(reg_rev.index, reg_rev.values, color="royalblue")
axes[0, 0].set_title("1. Descriptive: Total Revenue by Region")
axes[0, 0].set_xlabel("Revenue ($)")

# 2. [0,1] Descriptive: Top 6 Categories
top6_cat = cat_stats["TotalRevenue"].head(6)[::-1]
axes[0, 1].barh(top6_cat.index, top6_cat.values, color="dodgerblue")
axes[0, 1].set_title("2. Descriptive: Revenue by Product Category (Top 6)")
axes[0, 1].set_xlabel("Revenue ($)")

# 3. [0,2] Descriptive: Customer Satisfaction Distribution
sat_counts = df["SatisfactionLabel"].value_counts()
axes[0, 2].pie(
    sat_counts.values,
    labels=sat_counts.index,
    autopct="%1.0f%%",
    startangle=90,
)
axes[0, 2].set_title("3. Descriptive: Customer Satisfaction Distribution")

# 4. [1,0..1] หรือ [1,0] Descriptive: Monthly Revenue Trend (2022 vs 2023)
monthly_rev = df.groupby(["Year", "Month"])["Revenue"].sum().unstack(0)
axes[1, 0].plot(
    monthly_rev.index, monthly_rev[2022], marker="o", label="2022"
)
axes[1, 0].plot(
    monthly_rev.index, monthly_rev[2023], marker="o", label="2023"
)
axes[1, 0].set_title("4. Descriptive: Monthly Revenue Trend (2022 vs 2023)")
axes[1, 0].set_xlabel("Month")
axes[1, 0].set_ylabel("Revenue ($)")
axes[1, 0].legend()

# 5. [1,1] Diagnostic: Avg Profit by Promotion Type (เน้นสีแดงตัวที่แย่สุด)
promo_sorted = promo_profit["AvgProfit"][::-1]
colors = ["crimson" if x == "BOGO" else "seagreen" for x in promo_sorted.index]
axes[1, 1].barh(promo_sorted.index, promo_sorted.values, color=colors)
axes[1, 1].set_title("5. Diagnostic: Avg Profit by Promotion Type")
axes[1, 1].set_xlabel("Avg Profit ($)")

# 6. [2,0] Diagnostic: Low-Profit Rate by Customer Segment (%)
seg_lp = (df.groupby("CustomerSegment")["LowProfit"].mean() * 100).sort_values(
    ascending=False
)
axes[2, 0].bar(seg_lp.index, seg_lp.values, color="orangered")
axes[2, 0].set_title("6. Diagnostic: Low-Profit Rate by Segment (%)")
axes[2, 0].set_ylabel("Low-Profit Rate (%)")

# 7. [2,1] Diagnostic: Discount Rate vs Profit (แยกสีจุดแดง=กำไรต่ำ, เขียว=ปกติ)
normal_df = df[df["LowProfit"] == 0]
low_df = df[df["LowProfit"] == 1]
axes[2, 1].scatter(
    normal_df["DiscountPct"],
    normal_df["Profit"],
    alpha=0.4,
    color="seagreen",
    label="Normal",
)
axes[2, 1].scatter(
    low_df["DiscountPct"],
    low_df["Profit"],
    alpha=0.7,
    color="crimson",
    label="Low Profit",
)
axes[2, 1].set_title("7. Diagnostic: Discount Rate vs Profit")
axes[2, 1].set_xlabel("Discount %")
axes[2, 1].set_ylabel("Profit ($)")

# 8. [2,2] Diagnostic: Avg Satisfaction by Channel
chan_sat = df.groupby("Channel")["SatisfactionScore"].mean().sort_values(
    ascending=False
)
axes[2, 2].bar(chan_sat.index, chan_sat.values, color="indigo")
axes[2, 2].set_title("8. Diagnostic: Avg Satisfaction by Channel")
axes[2, 2].set_ylim(0, 5)
axes[2, 2].set_ylabel("Avg Score (1-5)")

# ปิดช่อง [1,2] ที่ไม่ได้ใช้งาน (หรือจะสลับตำแหน่งให้เหมือนรูปอาจารย์เป๊ะก็ได้)
axes[1, 2].axis("off")

plt.tight_layout()
plt.savefig("w2_dashboard.png", dpi=150)
plt.show()