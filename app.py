"""Streamlit app shell for Agentic Campaign Optimization Engine.

This initial version loads generated data and provides the four-page
sidebar navigation with placeholders for the interactive features.
"""
import os
from pathlib import Path
import time
import io

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from data.generate_data import generate_marketing_data


st.set_page_config(page_title="Agentic Campaign Optimization Engine", layout="wide", initial_sidebar_state="expanded")


@st.cache_data
def load_or_generate_data(path: str = "data/marketing_data.xlsx") -> pd.DataFrame:
    p = Path(path)
    if p.exists():
        df = pd.read_excel(p)
    else:
        df = generate_marketing_data(n_rows=500, output_path=path)
    return df


def _to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Sheet1") -> bytes:
    """Return an Excel file as bytes for a download button."""
    with io.BytesIO() as buffer:
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=False)
        return buffer.getvalue()


def styled_table(df: pd.DataFrame, cpa_thresh: float, ctr_thresh: float) -> str:
    """Return HTML of a styled DataFrame highlighting CPA/CTR offenders."""
    styled = df.style.format({"CTR": "{:.2%}", "CPA": "${:,.2f}"})
    # Highlight CPA
    def cpa_style(v):
        return "background-color: #ffcccc" if pd.notna(v) and v > cpa_thresh else ""

    def ctr_style(v):
        return "background-color: #fff2cc" if pd.notna(v) and v < ctr_thresh else ""

    styled = styled.applymap(cpa_style, subset=["CPA"]).applymap(ctr_style, subset=["CTR"])
    return styled.to_html()


def main():
    st.title("Agentic Campaign Optimization Engine — Workshop Demo")

    # Sidebar navigation and theme controls
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Choose page",
        [
            "Campaign Dashboard",
            "Anomaly Detection",
            "Agentic Creative Optimization",
            "Budget Reallocation Engine",
        ],
        label_visibility="collapsed",
    )

    palette = {
        "Meta": "#4267B2",
        "Google": "#DB4437",
        "LinkedIn": "#0077B5",
    }

    df = load_or_generate_data()

    if page == "Campaign Dashboard":
        st.markdown("## Campaign Dashboard")
        st.markdown("The agent constantly monitors these KPIs for each campaign.")

        avg_ctr = df["CTR"].mean()
        avg_cpa = df["CPA"].mean()
        avg_roas = df["ROAS"].mean()
        underperf_count = len(df[(df["CPA"] > 50) | (df["CTR"] < 0.005)])

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Avg CTR", f"{avg_ctr:.2%}")
        kpi2.metric("Avg CPA", f"${avg_cpa:,.2f}")
        kpi3.metric("Avg ROAS", f"{avg_roas:.2f}x")
        kpi4.metric("Underperformers", underperf_count)

        st.info(
            "The agent watches spend efficiency, attribution, creative resonance, and audience fit. "
            "Underperforming segments are flagged automatically and fed into the creative and budget workflows."
        )

        col1, col2 = st.columns((2, 1))
        with col1:
            fig = px.scatter(
                df,
                x="Spend ($)",
                y="Conversions",
                color="Platform",
                color_discrete_map=palette,
                hover_data=["Audience Segment", "Campaign ID"],
                title="Spend vs Conversions",
                template="plotly_white",
            )
            fig.update_traces(marker=dict(opacity=0.8, line=dict(width=0)))
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            cpa_by_platform = df.groupby("Platform")["CPA"].mean().reset_index()
            fig2 = px.bar(
                cpa_by_platform,
                x="Platform",
                y="CPA",
                title="Average CPA by Platform",
                color="Platform",
                color_discrete_map=palette,
                template="plotly_white",
                text_auto='.2f',
            )
            st.plotly_chart(fig2, use_container_width=True)

        with st.expander("Sample Data (first 10 rows)"):
            st.dataframe(df.head(10))

    elif page == "Anomaly Detection":
        st.markdown("## Anomaly Detection — Identifying Underperformers")
        st.markdown("Adjust thresholds to tune what the agent considers an underperformer.")

        # Interactive thresholds
        cpa_thresh = st.slider("CPA Threshold ($)", min_value=5.0, max_value=500.0, value=50.0, step=5.0)
        ctr_thresh_pct = st.slider("CTR Threshold (%)", min_value=0.01, max_value=5.0, value=0.5, step=0.1)
        ctr_thresh = ctr_thresh_pct / 100.0

        # Flags: CPA > cpa_thresh or CTR < ctr_thresh
        underperf = df[(df["CPA"] > cpa_thresh) | (df["CTR"] < ctr_thresh)].copy()

        st.metric("Total Campaigns", len(df))
        st.metric("Underperforming Rows", len(underperf))

        if not underperf.empty:
            st.markdown("### Worst Offenders (sample)")
            worst = underperf.sort_values(by=["CPA"], ascending=False).head(20)
            # Show styled HTML table
            st.write(styled_table(worst[["Campaign ID", "Platform", "Audience Segment", "Ad Creative Name", "Spend ($)", "Impressions", "Clicks", "Conversions", "CTR", "CPA"]], cpa_thresh=cpa_thresh, ctr_thresh=ctr_thresh), unsafe_allow_html=True)

            with st.expander("Show raw table"):
                st.dataframe(worst)
        else:
            st.success("No underperformers detected — nice work!")

    elif page == "Agentic Creative Optimization":
        st.markdown("## Agentic Creative Optimization")
        st.markdown("Select a flagged audience segment and run the agent to generate new creative. Use the download button to export variants.")

        underperf_segs = df.loc[(df["CPA"] > 50) | (df["CTR"] < 0.005), "Audience Segment"].unique().tolist()
        if not underperf_segs:
            st.info("No underperforming segments to optimize.")
        else:
            seg = st.selectbox("Choose underperforming segment", options=underperf_segs)

            # Agent controls
            tone = st.selectbox("Tone", options=["Conversational", "Authoritative", "Playful"], index=0)
            variants_count = st.slider("Number of Variants", min_value=1, max_value=6, value=3)

            if st.button("Run AI Agent"):
                progress = st.progress(0)
                status = st.empty()
                for i in range(1, 6):
                    time.sleep(0.4)
                    progress.progress(i * 20)
                    status.text(f"Step {i}/5 — analyzing data, drafting copy, scoring variants...")

                # Simulated LLM analysis
                analysis = (
                    f"The selected segment **{seg}** has low CTR and low conversion rates. The creative appears generic and does not reference the segment's core motivators. "
                    "Recommendations: emphasize a clear benefit, include social proof, and use a concise CTA tailored to their lifestyle."
                )
                st.markdown("**Agent Analysis**")
                st.write(analysis)

                # Generate variants
                variants = []
                for i in range(1, variants_count + 1):
                    headline = f"{seg.split()[0]} {['Now','Today','Exclusive','Limited'][i%4]} — Benefit {i}"
                    primary = (
                        f"{tone} copy variant {i}: Speak directly to {seg}, highlight one strong benefit, add quick social proof, and end with a tight CTA."
                    )
                    variants.append({"Variant": i, "Headline": headline, "Primary Text": primary})

                var_df = pd.DataFrame(variants)
                st.markdown("**Suggested Ad Copy Variants**")
                st.dataframe(var_df)

                # Offer download as Excel
                excel_bytes = _to_excel_bytes(var_df, sheet_name="variants")
                st.download_button("Download Variants (Excel)", data=excel_bytes, file_name=f"creative_variants_{seg.replace(' ','_')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    elif page == "Budget Reallocation Engine":
        st.markdown("## Budget Reallocation Engine")
        st.markdown("Agent suggests moving 20% budget away from underperformers to top performers and models diminishing returns.")

        # Current allocation by audience segment
        alloc = df.groupby("Audience Segment")["Spend ($)"].sum().reset_index().rename(columns={"Spend ($)": "Current Spend"})

        # Identify underperforming segments (same filter)
        underperf_list = df.loc[(df["CPA"] > 50) | (df["CTR"] < 0.005), "Audience Segment"].unique().tolist()
        underperf_segs = alloc[alloc["Audience Segment"].isin(underperf_list)]

        # Top performers by ROAS
        perf = df.groupby("Audience Segment")["ROAS"].mean().reset_index().sort_values(by="ROAS", ascending=False)
        top3 = perf.head(3)["Audience Segment"].tolist()

        # Build recommendation: remove 20% from each underperformer and distribute proportionally to top3 with diminishing returns model
        alloc["Recommended Spend"] = alloc["Current Spend"].copy()
        total_shift = 0.0
        for s in underperf_segs["Audience Segment"]:
            cur = float(alloc.loc[alloc["Audience Segment"] == s, "Current Spend"].values[0])
            shift = cur * 0.2
            alloc.loc[alloc["Audience Segment"] == s, "Recommended Spend"] = cur - shift
            total_shift += shift

        if top3 and total_shift > 0:
            # Distribute proportional to current ROAS among top3
            top_roas = perf[perf["Audience Segment"].isin(top3)].set_index("Audience Segment")["ROAS"].to_dict()
            roas_sum = sum(max(0.01, v) for v in top_roas.values())
            for t in top3:
                share = (max(0.01, top_roas.get(t, 0)) / roas_sum) * total_shift
                alloc.loc[alloc["Audience Segment"] == t, "Recommended Spend"] = alloc.loc[alloc["Audience Segment"] == t, "Recommended Spend"] + share

        # Projected conversions using diminishing returns: conversions * (new_spend / cur_spend) ** elasticity
        conv_by_seg = df.groupby("Audience Segment").agg({"Conversions": "sum", "Spend ($)": "sum"}).reset_index()
        conv_by_seg = conv_by_seg.merge(alloc, on="Audience Segment")

        def project_row(r):
            cur_spend = float(r["Spend ($)"])
            cur_conv = float(r["Conversions"])
            new_spend = float(r["Recommended Spend"])
            if cur_spend <= 0 or cur_conv <= 0:
                # If no historical conversions, assume a small baseline conversion rate
                baseline_rate = 0.0005
                return new_spend * baseline_rate
            # Elasticity: top performers slightly more elastic (0.9), others 0.7 (diminishing returns)
            elasticity = 0.9 if r["Audience Segment"] in top3 else 0.7
            projected = cur_conv * ((new_spend / cur_spend) ** elasticity)
            return projected

        conv_by_seg["Projected Conversions"] = conv_by_seg.apply(project_row, axis=1)
        conv_by_seg["Projected Conversions"] = conv_by_seg["Projected Conversions"].round(0).astype(int)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Current Budget Allocation**")
            st.dataframe(alloc[["Audience Segment", "Current Spend"]].sort_values(by="Current Spend", ascending=False).head(10))
        with col2:
            st.markdown("**Agent Recommended Allocation**")
            st.dataframe(alloc[["Audience Segment", "Recommended Spend"]].sort_values(by="Recommended Spend", ascending=False).head(10))

        st.markdown("**Projected impact (top segments)**")
        st.dataframe(conv_by_seg[["Audience Segment", "Conversions", "Projected Conversions"]].sort_values(by="Projected Conversions", ascending=False).head(10))

        # Show total impact
        total_current_conv = conv_by_seg["Conversions"].sum()
        total_projected_conv = conv_by_seg["Projected Conversions"].sum()
        st.metric("Total Conversions (current)", int(total_current_conv))
        st.metric("Total Conversions (projected)", int(total_projected_conv))
        st.success(f"Projected change: {int(total_projected_conv - total_current_conv)} conversions ({(total_projected_conv / max(1,total_current_conv) - 1)*100:.1f}% change)")

        # Download recommended allocation
        out_df = alloc.sort_values(by="Recommended Spend", ascending=False)
        out_bytes = _to_excel_bytes(out_df, sheet_name="recommended_allocation")
        st.download_button("Download Recommended Allocation (Excel)", data=out_bytes, file_name="recommended_allocation.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


if __name__ == "__main__":
    main()
