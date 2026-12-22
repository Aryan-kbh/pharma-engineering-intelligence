"""Presentation only. Charts use the same verified rows as the evidence panel."""
from html import escape
import re
import altair as alt
import pandas as pd
import streamlit as st
from .intelligence import pct


def bars(rows, key, label):
    values=[float(r[key]) for r in rows]
    scale=max(values) or 1
    items=[]
    for r,value in zip(rows,values):
        name=escape(str(r["segment"]))
        fmt=pct(value) if key.endswith("rate") else f"{value:,.0f}"
        items.append(f'<div class="railrow"><span>{name}</span><div class="track"><div style="width:{100*value/scale:.3f}%"></div></div><b>{fmt}</b></div>')
    st.html(f'<div class="rails"><div class="series">{escape(label)}</div>{"".join(items)}</div>')


def visual(a):
    if a.intent=="recurrence" and a.rows:
        bars([dict(r,segment=r["line_id"]+" · "+r["category_name"]) for r in a.rows[:6]],
             "recurring_deviations","Repeat records by line and category")
    if a.intent=="contribution":
        st.dataframe(pd.DataFrame([{"Category":r["category"],"Gap (pp)":f"{r['change_pp']:+.3f}"} for r in a.rows]),
                     hide_index=True,width="stretch")
    if a.intent not in ("production","comparison") or len(a.rows)<2:
        return
    key=a.metric
    rate=key.endswith("rate")
    units="%" if rate else "min" if key.endswith("_min") else "units"
    label=key.replace("_min"," downtime").replace("_"," ").capitalize()+f" ({units})"
    if a.intent=="comparison" or not all(re.fullmatch(r"\d{4}-\d\d",r["segment"]) for r in a.rows):
        bars(a.rows,key,label)
        return
    df=pd.DataFrame(a.rows).sort_values("segment")
    df["Month"]=pd.to_datetime(df.segment).dt.strftime("%b")
    df["Value"]=df[key]*(100 if rate else 1)
    fmt=".2f" if rate else ",.0f"
    chart=alt.Chart(df).mark_line(color="#2563B8",strokeWidth=3,
               point=alt.OverlayMarkDef(size=70,filled=True,color="#00786E")).encode(
        x=alt.X("Month:N",sort=df.Month.tolist(),axis=alt.Axis(labelAngle=0,title=None)),
        y=alt.Y("Value:Q",scale=alt.Scale(zero=False),axis=alt.Axis(title=label,tickCount=4,format=fmt)),
        tooltip=[alt.Tooltip("segment:N",title="Month"),alt.Tooltip("Value:Q",title=label,format=fmt),
                 alt.Tooltip("produced:Q",title="Produced",format=",")])
    if len(df)<=6:
        chart=chart+chart.mark_text(dy=-13,color="#102E46",fontSize=13).encode(text=alt.Text("Value:Q",format=fmt))
    st.altair_chart(chart.properties(height=175).configure_view(stroke=None),width="stretch")


def finding(text):
    # All quotations, responses and resolved text remain inert.
    st.html('<div class="finding">'+escape(text)+'</div>')
