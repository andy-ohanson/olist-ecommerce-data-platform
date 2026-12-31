"""Render a recruiter-facing static BI dashboard from validated CSV aggregates."""
import argparse
import csv
from datetime import datetime
from pathlib import Path

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("results"))
    parser.add_argument("--out", type=Path, default=Path("visuals/dashboard.png"))
    args = parser.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    r = args.results
    kpi = read(r / "business_kpis.csv")[0]
    monthly = read(r / "monthly_sales.csv")
    cat = read(r / "category_sales.csv")
    delivery = {row["delivery_status_corrected"]:int(row["total_orders"]) for row in read(r / "delivery_performance.csv")}
    # Plot the complete Jan 2017–Aug 2018 observed trading series; 2016 sparse launch months remain in outputs.
    monthly = [row for row in monthly if row["sales_month"] >= "2017-01"]
    dates = [datetime.strptime(row["sales_month"], "%Y-%m") for row in monthly]
    sales = [float(row["merchandise_sales_brl"]) for row in monthly]
    orders = [int(row["total_orders"]) for row in monthly]
    total = float(kpi["merchandise_sales_brl"])
    ontime = delivery["on_time"]/(delivery["on_time"]+delivery["late"])
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.titleweight":"bold","text.color":"#243649","axes.labelcolor":"#243649","xtick.color":"#53677b","ytick.color":"#53677b"})
    fig = plt.figure(figsize=(15,9), facecolor="#f4f7fa")
    fig.text(.045,.95,"Olist | E-commerce performance",fontsize=25,fontweight="bold",color="#14304b")
    fig.text(.045,.912,"Delivered orders • Brazil • September 2016 – August 2018 • BRL",fontsize=12,color="#53677b")
    # Four compact KPI cards
    metrics = [
        ("Merchandise sales", f"R$ {total/1e6:.2f}M", "Excludes freight"),
        ("Delivered orders", f"{int(kpi['total_orders']):,}", "Distinct orders"),
        ("Items sold", f"{int(kpi['total_items']):,}", "Order-item rows"),
        ("On-time delivery", f"{ontime:.1%}", f"Known-date orders; {delivery['unknown']} unknown"),
    ]
    for x,(label,value,note) in zip([.045,.285,.525,.765],metrics):
        ax = fig.add_axes([x,.76,.19,.12]); ax.set_facecolor("white")
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.text(.07,.79,label,transform=ax.transAxes,fontsize=10,color="#53677b",weight="bold")
        ax.text(.07,.35,value,transform=ax.transAxes,fontsize=22,weight="bold",color="#14304b")
        ax.text(.07,.1,note,transform=ax.transAxes,fontsize=9,color="#53677b")
    def style(ax):
        ax.set_facecolor("white")
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.grid(axis="y",color="#e3e9ef")
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    ax1=fig.add_axes([.07,.48,.47,.21]); style(ax1)
    ax1.plot(dates,sales,color="#087f8c",lw=2.5,marker="o",markersize=3)
    ax1.set_title("Monthly merchandise sales",loc="left",pad=10)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda n,_: f"R$ {n/1e6:.1f}M"))
    ax1.set_ylim(0,1200000)
    peak=max(range(len(sales)),key=sales.__getitem__)
    ax1.scatter(dates[peak],sales[peak],color="#e28d25",s=45,zorder=4)
    ax1.annotate(f"Nov 2017: R$ {sales[peak]/1000:,.0f}k",(dates[peak],sales[peak]),xytext=(-65,15),textcoords="offset points",fontsize=9,color="#9a5c12",weight="bold")
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax2=fig.add_axes([.07,.16,.47,.21],sharex=ax1); style(ax2)
    ax2.plot(dates,orders,color="#3555a4",lw=2.5,marker="o",markersize=3)
    ax2.set_title("Monthly delivered order volume",loc="left",pad=10)
    ax2.set_ylim(0,8500)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda n,_: f"{n/1000:.0f}k"))
    ax2.scatter(dates[peak],orders[peak],color="#e28d25",s=45,zorder=4)
    ax2.annotate(f"{orders[peak]:,} orders",(dates[peak],orders[peak]),xytext=(-55,14),textcoords="offset points",fontsize=9,color="#9a5c12",weight="bold")
    ax3=fig.add_axes([.71,.16,.25,.53]); style(ax3)
    labels=[x["product_category"].replace("_"," ").title() for x in cat][::-1]
    amounts=[float(x["merchandise_sales_brl"])/1e6 for x in cat][::-1]
    bars=ax3.barh(labels,amounts,color=["#9ebfcc"]*7+["#4c9ca8"]*2+["#087f8c"],height=.65)
    ax3.set_title("Top 10 categories by sales",loc="left",pad=10)
    ax3.set_xlim(0,1.52)
    ax3.set_xticks([0, 0.5, 1.0, 1.5])
    ax3.xaxis.set_major_formatter(FuncFormatter(lambda n,_: f"{n:.1f}"))
    ax3.set_xlabel("Merchandise sales (R$ millions)", fontsize=10, labelpad=8)
    ax3.grid(axis="y",visible=False); ax3.grid(axis="x",color="#e3e9ef")
    for bar,amount in zip(bars,amounts):
        ax3.text(amount+.025,bar.get_y()+bar.get_height()/2,f"{amount:.2f}M",va="center",fontsize=9)
    fig.text(.045,.074,"Scope: delivered order items only. Time series begins Jan 2017 for readability; sparse 2016 trading is included in KPI totals.",fontsize=10,color="#53677b")
    fig.text(.045,.045,"Source: Olist public dataset • Original Spark exports reproduced by independent SQL pipeline • Analysis: Chidiebere Ohanson",fontsize=9,color="#53677b")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out,dpi=160,facecolor=fig.get_facecolor(),bbox_inches=None)
    plt.close(fig)

if __name__ == "__main__":
    main()
