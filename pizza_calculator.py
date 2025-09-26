import streamlit as st
import math
import pandas as pd
import plotly.graph_objects as go

# --- Page config --------------------------------------------------------------
st.set_page_config(page_title="Best Dollar Per Square Inch for Pizza 🍕", layout="wide")

# --- Background styling (gradient overlay that works with theme) --------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
  background: radial-gradient(circle at top left, rgba(255,165,0,0.08), transparent 60%),
              radial-gradient(circle at bottom right, rgba(255,69,0,0.08), transparent 60%);
  background-attachment: fixed;
}
</style>
""", unsafe_allow_html=True)

# --- Helper functions ---------------------------------------------------------
def pizza_area(diameter: float) -> float:
    if diameter is None or diameter <= 0:
        return 0.0
    radius = diameter / 2
    return math.pi * (radius ** 2)  # πr²

def dollar_per_square_inch(price: float, diameter: float) -> float:
    area = pizza_area(diameter)
    return price / area if area > 0 else float("inf")

# --- Header ------------------------------------------------------------------
st.markdown("""
<h1 style='text-align: center;
           font-size: 3em;
           font-weight: 800;
           color: #ff4500;
           text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
           margin-bottom: 0.3em;'>
    🍕 What Pizza Delivers the Best Value? 🍕
</h1>
""", unsafe_allow_html=True)

# --- Multi-compare ------------------------------------------------------------
num_pizzas = st.slider("How many pizzas do you want to compare?", min_value=1, max_value=8, value=3)

pizza_data = []
for i in range(num_pizzas):
    st.markdown(f"**Pizza {i+1}**")
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        d = st.number_input(
            f"Diameter (in) — Pizza {i+1}",
            key=f"diameter_{i+1}",
            min_value=1.0,
            value=float(10 + 2*i),
            step=0.1
        )
    with c2:
        p = st.number_input(
            f"Price ($) — Pizza {i+1}",
            key=f"price_{i+1}",
            min_value=0.1,
            value=float(8.99 + 2*i),
            step=0.1
        )
    with c3:
        custom_name = st.text_input(
            f"Name (optional) — Pizza {i+1}",
            key=f"name_{i+1}",
            placeholder=f"Pizza {i+1}"
        )

    name = custom_name.strip() if custom_name else f"Pizza {i+1}"
    dpi = dollar_per_square_inch(p, d)
    pizza_data.append({
        "Pizza": name,
        "Diameter (in)": d,
        "Price ($)": p,
        "Cost per sq.in ($)": dpi
    })

# --- Results table + chart ----------------------------------------------------
if pizza_data:
    df = pd.DataFrame(pizza_data)

    if (df["Cost per sq.in ($)"] == float("inf")).all():
        st.warning("All entries are invalid (zero/negative diameters). Please adjust inputs.")
    else:
        best_idx = df["Cost per sq.in ($)"].idxmin()
        best_name = df.loc[best_idx, "Pizza"]

        df_display = df.copy()
        df_display.loc[best_idx, "Pizza"] += " ⭐"

        st.markdown("**Summary**")
        st.dataframe(
            df_display.style.format({
                "Diameter (in)": "{:.1f}",
                "Price ($)": "${:.2f}",
                "Cost per sq.in ($)": "${:.4f}"
            }),
            use_container_width=True
        )

        best_row = df.loc[best_idx]
        st.success(
            f"Best value: **{best_name}** "
            f"(cost per sq.in = **${best_row['Cost per sq.in ($)']:.4f}**)"
        )

        # --- Plotly chart (best bar highlighted, no logos) -------------------
        st.markdown("**Cost per Square Inch (lower is better)**")
        df_sorted = df.sort_values("Cost per sq.in ($)", ascending=True)

        x_vals = df_sorted["Pizza"].tolist()
        y_vals = df_sorted["Cost per sq.in ($)"].tolist()

        mask_best_sorted = [x == best_name for x in x_vals]
        x_others = [x for x, m in zip(x_vals, mask_best_sorted) if not m]
        y_others = [y for y, m in zip(y_vals, mask_best_sorted) if not m]
        x_best   = [x for x, m in zip(x_vals, mask_best_sorted) if m]
        y_best   = [y for y, m in zip(y_vals, mask_best_sorted) if m]

        fig = go.Figure()

        # Others (neutral)
        fig.add_bar(
            name="Others",
            x=x_others,
            y=y_others,
            text=[f"${v:.4f}" if v != float("inf") else "∞" for v in y_others],
            textposition="auto",
            hovertemplate="<b>%{x}</b><br>Cost per sq.in: $%{y:.4f}<extra></extra>",
            marker=dict(line=dict(width=0.5))
        )

        # Best (highlight, orange fill)
        fig.add_bar(
            name="Best value",
            x=x_best,
            y=y_best,
            text=[f"${v:.4f}" if v != float("inf") else "∞" for v in y_best],
            textposition="auto",
            hovertemplate="<b>%{x}</b><br><b>Best</b> • $%{y:.4f}<extra></extra>",
            marker=dict(
                color="#ff4500",
                line=dict(width=2)
            )
        )

        fig.update_layout(
            template="plotly",
            xaxis_title="Pizza",
            yaxis_title="Cost per square inch ($)",
            barmode="overlay",
            margin=dict(l=40, r=20, t=40, b=40),
            showlegend=True
        )

        if x_best:
            fig.add_annotation(
                x=x_best[0],
                y=y_best[0],
                text="Best",
                showarrow=True,
                arrowhead=2,
                ay=-30
            )

        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
