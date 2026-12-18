import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Dashboard Warung Bang Jack", layout="wide"
)
st.title("Dashboard Pemantauan Bisnis — Warung Bang Jack")

# 1. Pembaruan data via unggahan file (fallback ke file lokal jika belum upload)
uploaded_file = st.file_uploader(
    "Unggah file CSV transaksi baru (opsional)", type=["csv"]
)
if uploaded_file is not None:
  df = pd.read_csv(uploaded_file)
else:
  df = pd.read_csv("cleaned_transactions_warung_bang_jack.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df["Date"] = pd.to_datetime(df["Date"]).dt.date

# 2. Filter interaktif di sidebar
st.sidebar.header("Filter Data")
selected_category = st.sidebar.multiselect(
    "Kategori",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique()),
)
selected_payment = st.sidebar.multiselect(
    "Metode Pembayaran",
    options=sorted(df["Payment_Method"].unique()),
    default=sorted(df["Payment_Method"].unique()),
)

min_date, max_date = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input("Rentang Tanggal", value=(min_date, max_date))

filtered_df = df[
    (df["Category"].isin(selected_category))
    & (df["Payment_Method"].isin(selected_payment))
]
if isinstance(date_range, tuple) and len(date_range) == 2:
  filtered_df = filtered_df[
      (filtered_df["Date"] >= date_range[0])
      & (filtered_df["Date"] <= date_range[1])
  ]

# 3. Indikator bisnis utama
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Penjualan", f"Rp{filtered_df['Total_Revenue'].sum():,}")
col2.metric("Total Modal", f"Rp{filtered_df['Total_Cost'].sum():,}")
col3.metric("Estimasi Laba", f"Rp{filtered_df['Profit'].sum():,}")
col4.metric("Total Transaksi", f"{len(filtered_df)}")

# 4. Grafik & tabel ringkasan
st.subheader("Tren Penjualan per Jam")
hourly_rev = filtered_df.groupby("Hour")["Total_Revenue"].sum()
st.bar_chart(hourly_rev)

st.subheader("Ringkasan Produk Terlaris")
top_prod = (
    filtered_df.groupby("Product_Name")
    .agg(
        Terjual=("Quantity", "sum"),
        Omset=("Total_Revenue", "sum"),
        Laba=("Profit", "sum"),
    )
    .reset_index()
    .sort_values(by="Terjual", ascending=False)
)
st.dataframe(top_prod, use_container_width=True)
