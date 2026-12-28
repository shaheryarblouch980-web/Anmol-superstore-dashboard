from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)
data = None  # upload ki hui file yahan yaad rahegi

def make_chart(title, kind, series):
    return {
        "title": title,
        "type": kind,
        "labels": series.index.astype(str).tolist(),
        "values": series.round(2).tolist(),
    }

@app.route("/", methods=["GET", "POST"])
def home():
    global data
    message = ""

    if request.method == "POST":
        file = request.files["file"]

        try:
            new_df = pd.read_csv(file, encoding="utf-8")
        except UnicodeDecodeError:
            file.seek(0)
            new_df = pd.read_csv(file, encoding="latin1")

        needed = {"Order ID", "Order Date", "Region", "Category",
                  "Sub-Category", "Sales", "Profit"}

        if needed.issubset(new_df.columns):
            new_df["Order Date"] = pd.to_datetime(new_df["Order Date"])
            data = new_df
        else:
            data = None
            message = "Is file mein zaroori columns nahi hain."

    if data is None:
        return render_template("index.html", message=message,
                               stats=None, charts=[])

    df = data
    region = request.args.get("region", "")
    category = request.args.get("category", "")

    if region:
        df = df[df["Region"] == region]
    if category:
        df = df[df["Category"] == category]

    stats = {
        "Total Sales": f"{df['Sales'].sum():,.2f}",
        "Total Profit": f"{df['Profit'].sum():,.2f}",
        "Total Orders": f"{df['Order ID'].nunique():,}",
    }

    month = df["Order Date"].dt.to_period("M")

    charts = [
        make_chart("Sales by Region", "bar",
                   df.groupby("Region")["Sales"].sum()),
        make_chart("Sales by Category", "bar",
                   df.groupby("Category")["Sales"].sum()),
        make_chart("Profit by Sub-Category", "bar",
                   df.groupby("Sub-Category")["Profit"].sum().sort_values()),
        make_chart("Monthly Sales", "line",
                   df.groupby(month)["Sales"].sum()),
    ]

    return render_template(
        "index.html",
        message=message,
        stats=stats,
        charts=charts,
        regions=sorted(data["Region"].dropna().unique()),
        categories=sorted(data["Category"].dropna().unique()),
        region=region,
        category=category,
        table=df.head(50).to_html(index=False),
    )

if __name__ == "__main__":
    app.run(debug=True)