"""Small helpers shared by all four projects (Excel writing and simple charts).

Keeping these here means each project script can focus on the analysis itself.
"""
import matplotlib

matplotlib.use("Agg")  # draw charts to files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

BLUE = "#1F5FA8"
GREY = "#B8C2CC"
RED = "#C0392B"
NAVY = "#1F3A5F"


# ---------- Excel ----------
def write_table(wb, ws, df, row, col, formats=None):
    """Write a DataFrame into a worksheet starting at (row, col). Returns the last row used.

    formats: optional {column_name: xlsxwriter format} for number/date styling.
    """
    formats = formats or {}
    header = wb.add_format({"bold": True, "bg_color": NAVY, "font_color": "white"})
    for j, name in enumerate(df.columns):
        ws.write(row, col + j, name, header)
    for i, record in enumerate(df.itertuples(index=False), start=1):
        for j, value in enumerate(record):
            fmt = formats.get(df.columns[j])
            if isinstance(value, pd.Timestamp):
                ws.write_datetime(row + i, col + j, value.to_pydatetime(), fmt)
            elif pd.isna(value):
                ws.write_blank(row + i, col + j, None, fmt)
            else:
                if hasattr(value, "item"):  # numpy number -> plain Python number
                    value = value.item()
                ws.write(row + i, col + j, value, fmt)
    return row + len(df)


# ---------- Charts (PNG) ----------
def bar_png(labels, values, title, path, highlight=None, horizontal=False,
            value_fmt="{:,.0f}", xlabel=""):
    """Bar chart with one highlighted bar (blue), the rest grey, negatives red."""
    labels = [str(x) for x in labels]
    colors = []
    for lab, v in zip(labels, values):
        if v < 0:
            colors.append(RED)
        elif highlight is None or lab == str(highlight):
            colors.append(BLUE)
        else:
            colors.append(GREY)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if horizontal:
        bars = ax.barh(labels, values, color=colors)
        ax.invert_yaxis()
        ax.set_xlabel(xlabel)
    else:
        bars = ax.bar(labels, values, color=colors)
        ax.set_ylabel(xlabel)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.bar_label(bars, labels=[value_fmt.format(v).replace("$-", "-$") for v in values], padding=3, fontsize=8)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def line_png(x, y, title, path, ylabel=""):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot([str(v) for v in x], y, color=BLUE, marker="o")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel(ylabel)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


# ---------- Excel dashboard (used by projects 2-4) ----------
def build_dashboard(path, title, subtitle, kpis, tables, charts, data=None, data_formats=None):
    """Write an Excel workbook with Dashboard / Summary / Data sheets.

    kpis:   [(label, value, num_format)] or [(label, value, num_format, formula)]
    tables: {key: DataFrame} stacked on the Summary sheet (these feed the charts)
    charts: [{"table": key, "kind": "column"|"bar"|"line", "cat": column, "val": column, "title": str}]
    data:   optional DataFrame written to the Data sheet (so formulas stay checkable)
    """
    import xlsxwriter

    wb = xlsxwriter.Workbook(path)
    dash = wb.add_worksheet("Dashboard")
    summ = wb.add_worksheet("Summary")
    data_ws = wb.add_worksheet("Data") if data is not None else None

    # Summary: stack tables, remember where each one lives
    place, row = {}, 0
    for key, tbl in tables.items():
        tbl = tbl.reset_index() if tbl.index.name or not isinstance(tbl.index, pd.RangeIndex) else tbl
        write_table(wb, summ, tbl, row, 0)
        place[key] = (row, list(tbl.columns), len(tbl))
        row += len(tbl) + 3
    summ.set_column(0, 8, 18)

    if data is not None:
        write_table(wb, data_ws, data, 0, 0, data_formats)
        data_ws.freeze_panes(1, 0)
        data_ws.autofilter(0, 0, len(data), len(data.columns) - 1)
        data_ws.set_column(0, len(data.columns) - 1, 15)

    # Dashboard: title, KPI strip, chart grid
    dash.hide_gridlines(2)
    dash.write("A1", title, wb.add_format({"bold": True, "font_size": 20, "font_color": NAVY}))
    dash.write("A2", subtitle, wb.add_format({"italic": True, "font_color": "#666666"}))
    label_fmt = wb.add_format({"bold": True, "font_color": "#666666", "font_size": 10})
    for i, kpi in enumerate(kpis):
        label, value, num_fmt = kpi[:3]
        fmt = wb.add_format({"bold": True, "font_size": 22, "num_format": num_fmt, "font_color": BLUE})
        col = i * 3
        dash.write(3, col, label.upper(), label_fmt)
        if len(kpi) > 3:
            dash.write_formula(4, col, kpi[3], fmt, value)
        else:
            dash.write(4, col, value, fmt)
    dash.set_column(0, 12, 12)

    for i, spec in enumerate(charts):
        start, cols, n = place[spec["table"]]
        cat_i, val_i = cols.index(spec["cat"]), cols.index(spec["val"])
        ch = wb.add_chart({"type": spec["kind"]})
        color = spec.get("color", BLUE)
        ch.add_series({
            "name": spec["val"],
            "categories": [ "Summary", start + 1, cat_i, start + n, cat_i],
            "values": ["Summary", start + 1, val_i, start + n, val_i],
            "fill": {"color": color}, "line": {"color": color},
            "data_labels": {"value": spec["kind"] != "line"},
        })
        ch.set_title({"name": spec["title"], "name_font": {"size": 11}})
        ch.set_legend({"none": True})
        ch.set_size({"width": 480, "height": 290})
        dash.insert_chart(6 + (i // 2) * 16, (i % 2) * 6, ch)
    wb.close()
