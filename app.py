
from flask import Flask, render_template
import pandas as pd

app = Flask(__name__)

# Membaca dataset hasil clustering
rfm = pd.read_csv("hasil_clustering_pelanggan.csv")
cluster_profile = pd.read_csv("profil_cluster.csv")

@app.route("/")
def index():

    # Menghitung jumlah pelanggan
    total_pelanggan = len(rfm)

    # Menghitung jumlah cluster
    jumlah_cluster = rfm["Cluster"].nunique()

    # Menghitung rata-rata RFM setiap cluster
    rfm_profile = rfm.groupby("Cluster")[
        ["Recency", "Frequency", "Monetary"]
    ].mean().round(2)

    recency_values = rfm_profile["Recency"].tolist()
    frequency_values = rfm_profile["Frequency"].tolist()
    monetary_values = rfm_profile["Monetary"].tolist()


    # Nama segmen dan rekomendasi bisnis
    segment_names = {
        0: "High Value, One-Time Customers",
        1: "Low Value, Recent Customers",
        2: "Inactive Customers",
        3: "Repeat, High Value Customers"
    }

    recommendations = {
        0: "Tawarkan program pembelian ulang dan loyalty reward.",
        1: "Berikan promo produk dan rekomendasi produk terkait.",
        2: "Jalankan kampanye reaktivasi melalui voucher atau promo.",
        3: "Pertahankan pelanggan dengan loyalty program dan penawaran eksklusif."
    }

    # Membuat ringkasan setiap cluster
    cluster_summary = rfm.groupby("Cluster").agg(
        jumlah_pelanggan=("Cluster", "size"),
        recency=("Recency", "mean"),
        frequency=("Frequency", "mean"),
        monetary=("Monetary", "mean")
    ).reset_index()

    cluster_summary["persentase"] = (
        cluster_summary["jumlah_pelanggan"] / total_pelanggan * 100
    ).round(2)

    cluster_summary["segmen"] = cluster_summary["Cluster"].map(segment_names)
    cluster_summary["rekomendasi"] = cluster_summary["Cluster"].map(recommendations)

    cluster_summary = cluster_summary.round({
        "recency": 2,
        "frequency": 2,
        "monetary": 2
    })

    cluster_summary = cluster_summary.to_dict(orient="records")

    # Menghitung distribusi pelanggan setiap cluster
    cluster_counts = (
        rfm["Cluster"]
        .value_counts()
        .sort_index()
    )

    # Mengubah hasil menjadi list agar bisa dikirim ke HTML
    cluster_labels = cluster_counts.index.astype(str).tolist()
    cluster_values = cluster_counts.values.tolist()

    return render_template(
        "index.html",
        cluster_summary=cluster_summary,
        recency_values=recency_values,
        frequency_values=frequency_values,
        monetary_values=monetary_values,
        total_pelanggan=total_pelanggan,
        jumlah_cluster=jumlah_cluster,
        cluster_labels=cluster_labels,
        cluster_values=cluster_values
    )

if __name__ == "__main__":
    app.run(debug=True)
