import base64
import inspect
import io
import os
import time

import altair as alt
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from sklearn.ensemble import (AdaBoostClassifier, BaggingClassifier, HistGradientBoostingClassifier,
                              RandomForestClassifier, StackingClassifier, VotingClassifier)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
# ADAPT 1: your project data file (put it in dashboard/data/ ** we put it into data/prepared/)
DEFAULT_FILE = os.path.join(HERE, "..","data", "prepared", "water_pumps_prepared.csv")
OUT_DIR = os.path.join(HERE, "outputs")    # saved runs and decision record, committed with the code
MAX_CLASSES = 20          # a classification target has a few classes, not hundreds
SEED = 42 # Same seed as Project_Analysis.ipynb so the test split matches

@st.cache_data
def read_csv(source):
    """Read a CSV file; sep=None detects commas or semicolons."""
    return pd.read_csv(source, sep=None, engine="python")


# Tanzanian flag colours (green, yellow, black, blue) used across the dashboard.
# The chart versions are a little darker than the flag so they read well on white.
TZ_GREEN, TZ_YELLOW, TZ_BLACK, TZ_BLUE = "#1EB53A", "#FCD116", "#000000", "#00A3DD"
TZ_GREEN_DARK, TZ_BLUE_DARK = "#0E6B2B", "#0072BC"

# Plot style: one palette, quiet axes, small figures. The positive class (needs crew) takes the flag blue,
# the second class (functional) the flag green.
SERIES = [TZ_BLUE_DARK, "#1A9E3F", "#eb6834", "#eda100", "#e87ba4", "#6250d6", "#e34948", "#52514e"]
INK, INK2, MUTED, GRID, AXIS, OTHER = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#c3c2b7"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlecolor": INK, "axes.titlelocation": "left", "axes.titlepad": 10,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 9, "legend.title_fontsize": 9,
})


def show(fig, share):
    """Show a figure across `share` of the page width (0 to 1). It is saved at high resolution and
    the browser scales it down, so it stays sharp on any screen."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    png = buf.getvalue()
    pixels = int.from_bytes(png[16:20], "big")             # image width, from the PNG header
    data = base64.b64encode(png).decode()
    st.markdown(f'<img src="data:image/png;base64,{data}" '
                f'style="width:{share:.0%}; max-width:min(100%, {pixels // 2}px)">', unsafe_allow_html=True)


def class_colors(values, positive):
    """The positive class is always blue; the other classes take the next colors in a fixed order."""
    others = sorted({str(v) for v in values} - {str(positive)})
    order = [str(positive)] + others
    return order, {c: SERIES[i % len(SERIES)] for i, c in enumerate(order)}


st.set_page_config(page_title="Tanzanian Water Pumps Dashboard", page_icon="🇹🇿", layout="wide")

# Language switch: English or Kiswahili. Titles, tab names, the overview and key labels are translated;
# the detailed technical explanations stay in English.
# The page address can carry the choices (?lang=sw&view=expert), so the reset link below keeps them.
LANG = "sw" if st.sidebar.radio("Language / Lugha", ["English", "Kiswahili"], horizontal=True, key="lang_choice",
                                index=1 if st.query_params.get("lang") == "sw" else 0) == "Kiswahili" else "en"


def tr(en, sw):
    """Return the text in the language picked in the sidebar."""
    return sw if LANG == "sw" else en


# Simple view shows only the tabs a manager needs; Expert view shows every tab. Nothing is removed:
# the technical tabs are only hidden from the tab bar, and all their settings keep working.
EXPERT = st.sidebar.radio(
    tr("Who is using the dashboard?", "Nani anatumia dashibodi?"), ["simple", "expert"],
    format_func=lambda v: tr("Manager: 3 tabs", "Meneja: vichupo 3") if v == "simple"
    else tr("Analyst: all 7 tabs", "Mchambuzi: vichupo vyote 7"),
    index=1 if st.query_params.get("view") == "expert" else 0, key="view_choice",
    help=tr("Manager: overview, crew planning and management insights. Analyst: also the model and data tabs. "
            "Switching never deletes anything.",
            "Meneja: muhtasari, mpango wa timu na maarifa ya usimamizi. Mchambuzi: pia vichupo vya modeli na data. "
            "Kubadilisha hakufuti chochote.")
) == "expert"

CLASS_SW = {"functional": "inafanya kazi", "needs crew": "inahitaji timu"}


def cls(value):
    """A class name (functional / needs crew) in the picked language, for charts and labels."""
    return CLASS_SW.get(str(value), str(value)) if LANG == "sw" else str(value)


# The flag of Tanzania as an inline image (2:3, diagonal black band with yellow edges).
FLAG_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 48" width="72" height="48" role="img" '
    'aria-label="Flag of Tanzania"><defs><clipPath id="tzc"><path d="M0 0h72v48H0z"/></clipPath></defs>'
    f'<path d="M0 48V0h72z" fill="{TZ_GREEN}"/><path d="M0 48h72V0z" fill="{TZ_BLUE}"/>'
    f'<g clip-path="url(#tzc)"><path d="M0 48 72 0" stroke="{TZ_YELLOW}" stroke-width="19"/>'
    f'<path d="M0 48 72 0" stroke="{TZ_BLACK}" stroke-width="13"/></g></svg>')

st.markdown(f"""
<style>
  /* Banner in the national colours */
  .tz-banner {{display:flex; align-items:center; gap:18px; padding:18px 22px; border-radius:10px 10px 0 0;
               background:linear-gradient(120deg, {TZ_GREEN_DARK} 0%, {TZ_GREEN} 100%); color:#fff;}}
  .tz-banner svg {{flex:none; border-radius:3px; box-shadow:0 0 0 2px rgba(255,255,255,.85);}}
  .tz-title {{font-size:1.75rem; font-weight:700; line-height:1.2; margin:0;}}
  .tz-sub {{font-size:1rem; opacity:.95; margin-top:4px;}}
  .tz-stripe {{height:8px; border-radius:0 0 10px 10px; margin-bottom:14px;
               background:linear-gradient(90deg, {TZ_GREEN} 0 38%, {TZ_YELLOW} 38% 43%, {TZ_BLACK} 43% 57%,
                                          {TZ_YELLOW} 57% 62%, {TZ_BLUE} 62% 100%);}}
  .tz-note {{font-size:.8rem; opacity:.75; margin:-6px 0 10px 2px;}}
  @media (max-width: 640px) {{ .tz-title {{font-size:1.25rem;}} .tz-banner svg {{width:48px; height:32px;}} }}
  /* Primary buttons in flag green */
  button[kind="primary"], [data-testid="stBaseButton-primary"] {{
      background-color:{TZ_GREEN_DARK} !important; border-color:{TZ_GREEN_DARK} !important; color:#fff !important;}}
  button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {{
      background-color:{TZ_GREEN} !important; border-color:{TZ_GREEN} !important;}}
  /* Tabs: larger, with a green marker under the open tab */
  .stTabs [data-baseweb="tab"] p {{font-size:1rem; font-weight:600;}}
  .stTabs [data-baseweb="tab-highlight"] {{background-color:{TZ_GREEN} !important; height:3px;}}
  /* Headline numbers as cards with a flag-coloured edge */
  [data-testid="stMetric"] {{border-left:5px solid {TZ_GREEN}; padding:8px 12px; border-radius:6px;
                             background:rgba(30,181,58,.07);}}
  /* Section headings underlined in yellow */
  h3 {{border-bottom:3px solid {TZ_YELLOW}; padding-bottom:.25rem;}}
  /* Sidebar edge in the national colours */
  [data-testid="stSidebar"] {{border-right:6px solid {TZ_BLUE};}}
</style>
""", unsafe_allow_html=True)
# Simple view keeps the analyst sections in a hidden container (key -> CSS class st-key-...), so their
# settings still run with the team's defaults but nothing of them shows on the page.
st.markdown("<style>.st-key-analyst_sections {display: none !important;}</style>", unsafe_allow_html=True)

# ADAPT 2: your project title and one sentence on the business question
TITLE = tr("Tanzanian Water Pumps: Predicting Pump Functionality", "Pampu za Maji Tanzania: Kutabiri Hali ya Pampu")
SUBTITLE = tr("Which water points need a repair crew first?",
              "Ni vituo vipi vya maji vinahitaji timu ya matengenezo kwanza?")
NOTE = tr("Prototype by COMM 4259 Team 5 for the Ministry of Water and RUWASA. Not an official government "
          "website. Data: Tanzanian water points recorded 2011–2013.",
          "Mfano wa majaribio wa Timu 5 ya COMM 4259 kwa Wizara ya Maji na RUWASA. Si tovuti rasmi ya serikali. "
          "Data: vituo vya maji vya Tanzania vilivyorekodiwa 2011–2013.")
st.markdown(f"""
<div class="tz-banner">{FLAG_SVG}
  <div><p class="tz-title">{TITLE}</p><div class="tz-sub">{SUBTITLE}</div></div>
</div>
<div class="tz-stripe"></div>
<div class="tz-note">{NOTE}</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown(FLAG_SVG.replace('width="72" height="48"', 'width="96" height="64"'), unsafe_allow_html=True)
    st.markdown(tr("**How to use this dashboard**", "**Jinsi ya kutumia dashibodi hii**"))
    st.markdown(tr(
        "1. **Overview**: the key findings and the recommendation.\n"
        "2. **Which pumps to visit**: plan crew visits for your region and download the list.\n"
        "3. **Management insights**: which pump types, installers and places break most.\n"
        "4. *Expert view only:* **Model playground, Data, Data exploration, Data preparation** "
        "(how we got there, for analysts).",
        "1. **Muhtasari**: matokeo makuu na pendekezo.\n"
        "2. **Pampu za kutembelea**: panga ziara za timu kwa mkoa wako na pakua orodha.\n"
        "3. **Maarifa ya usimamizi**: aina za pampu, wajenzi na maeneo yanayoharibika zaidi.\n"
        "4. *Mwonekano wa kitaalamu tu:* **Majaribio ya modeli, Data, Uchunguzi wa data, Maandalizi ya data** "
        "(jinsi tulivyofikia matokeo, kwa wachambuzi)."))
    if EXPERT:
        # Reloading the page starts a fresh session, so every setting goes back to the team's defaults.
        st.markdown(f'<a href="?lang={LANG}&view=expert" target="_self">'
                    f'{tr("↺ Reset to team settings", "↺ Rudisha mipangilio ya timu")}</a>', unsafe_allow_html=True)
        st.caption(tr("Restores the team's preparation and model settings. Your own runs are cleared; "
                      "save or download them first.",
                      "Inarudisha mipangilio ya timu. Majaribio yako yanafutwa; yahifadhi au yapakue kwanza."))
    tzs_rate = st.number_input(tr("Also show costs in TZS: shillings per US dollar (0 = off)",
                                  "Onyesha gharama pia kwa TZS: shilingi kwa dola moja (0 = zima)"),
                               min_value=0.0, value=0.0, step=50.0, key="tzs_rate",
                               help=tr("Type today's exchange rate to add a TZS column to the cost table.",
                                       "Andika kiwango cha leo cha kubadilisha fedha ili kuongeza safu ya TZS."))

# The tabs are shown in this order: decision first, methodology last. The code below still runs in
# the order data -> exploration -> preparation -> models -> cost, because each step needs the one before.
loading = st.empty()                  # a message while the risk scores are prepared the first time
MANAGER_TABS = [tr("🏠 Overview", "🏠 Muhtasari"),
                tr("🛠️ Which pumps to visit", "🛠️ Pampu za kutembelea"),
                tr("💡 Management insights", "💡 Maarifa ya usimamizi")]
ANALYST_TABS = [tr("🧪 Model playground", "🧪 Majaribio ya modeli"),
                tr("📄 Data", "📄 Data"),
                tr("📊 Data exploration", "📊 Uchunguzi wa data"),
                tr("⚙️ Data preparation", "⚙️ Maandalizi ya data")]
if EXPERT:
    tab_overview, tab_value, tab_insights, tab_model, tab_data, tab_eda, tab_prep = st.tabs(MANAGER_TABS + ANALYST_TABS)
else:
    tab_overview, tab_value, tab_insights = st.tabs(MANAGER_TABS)
    analyst_sections = st.container(key="analyst_sections")         # hidden: see the style rule above
    tab_model, tab_data, tab_eda, tab_prep = (analyst_sections.container() for _ in ANALYST_TABS)

# ---------------------------------------------------------------- 1. Data
def fit(n_rows):
    """Table height in pixels that shows every row (a header plus n rows) without scrolling."""
    return 35 * (n_rows + 1) + 3


def valid_classes(frame, column):
    """The classes of a column, or None if it cannot be a classification target."""
    values = sorted(frame[column].dropna().unique().tolist(), key=str)
    return values if 2 <= len(values) <= MAX_CLASSES else None


def default_positive(frame, column, values):
    """Prefer Good / 1 / Yes / True; otherwise the smallest class."""
    def same(c, want):                            # 1, 1.0 and "1" all count as 1; True stays True
        if isinstance(c, (int, float)) and not isinstance(c, bool) and isinstance(want, int) \
                and not isinstance(want, bool):
            return c == want
        return str(c) == str(want)
    preferred = ["needs crew", "Good", 1, "1", "Yes", "yes", "Y", "True", "true"]
    found = next((i for want in preferred for i, c in enumerate(values) if same(c, want)), None)
    return found if found is not None else values.index(frame[column].value_counts().idxmin())


with tab_data:
    st.subheader(tr("What data do we have?", "Tuna data gani?"))
    upload = st.file_uploader("Upload a CSV file, or leave empty to use the prepared water pumps data", type="csv")
    raw = read_csv(upload) if upload is not None else read_csv(DEFAULT_FILE)
    source_name = upload.name if upload is not None else "water_pumps_prepared.csv"
    st.write(f"**First 10 rows of {source_name}**")
    st.dataframe(raw.head(10))
    cols = list(raw.columns)

    # Step 1. Describe the dataset
    st.write("**Step 1. Describe the dataset**")
    if st.session_state.get("described") not in (None, source_name):
        st.session_state.described = None                      # new data: describe it again
    if st.button("Describe the dataset", type="primary"):
        bar = st.progress(0.0, text="Counting rows, columns, missing values and duplicates...")
        time.sleep(0.15)
        bar.progress(0.5, text="Summarizing each column...")
        time.sleep(0.15)
        bar.progress(1.0, text="Done")
        st.session_state.described = source_name
    if st.session_state.get("described") == source_name:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rows", f"{len(raw):,}")
        c2.metric("Columns", raw.shape[1])
        c3.metric("Missing values", int(raw.isna().sum().sum()))
        c4.metric("Duplicate rows", int(raw.duplicated().sum()))
        st.write("Column types, missing values, and number of different values")
        st.dataframe(pd.DataFrame({"type": raw.dtypes.astype(str), "missing": raw.isna().sum(),
                                   "different values": raw.nunique()}), height=fit(raw.shape[1]))
        numeric_cols = raw.select_dtypes("number")
        if not numeric_cols.empty:
            st.write("Summary statistics of the numeric columns")
            st.dataframe(numeric_cols.describe().T.round(3), height=fit(numeric_cols.shape[1]))
    else:
        st.caption("Click **Describe the dataset** to see its size, column types, missing values, "
                   "duplicates, and summary statistics.")

    # Step 2. Set the target variable and the positive class
    # ADAPT 3: your target column and positive class are picked here; set the defaults to yours
    st.write("**Step 2. Set the target variable and the positive class**")
    default_target = "status_group" if "status_group" in cols else cols[-1]
    default_classes = valid_classes(raw, default_target)
    if st.session_state.get("target_set", (None,))[0] != source_name:     # new data: start from defaults
        st.session_state.target_set = (
            (source_name, default_target, default_classes[default_positive(raw, default_target, default_classes)])
            if default_classes else (source_name, None, None))

    pick_target = st.selectbox("Target column (the column the model predicts)", cols, index=cols.index(default_target))
    pick_classes = valid_classes(raw, pick_target)
    pick_positive = None
    if pick_classes is None:
        st.error(f"'{pick_target}' has {raw[pick_target].nunique()} different values. A classification "
                 f"target needs between 2 and {MAX_CLASSES} classes. Pick another target column, or "
                 "prepare the target first (for example, turn a number into Good / Poor).")
    else:
        pick_positive = st.selectbox("Positive class (the class the business wants to catch)", pick_classes,
                                     index=default_positive(raw, pick_target, pick_classes))
        n_pos = int((raw[pick_target] == pick_positive).sum())
        if n_pos < 2 or raw[pick_target].notna().sum() - n_pos < 2:
            st.error("The positive class and the other classes each need at least 2 rows.")
            pick_positive = None
    if st.button("Set target and positive class", type="primary", disabled=pick_positive is None):
        bar = st.progress(0.5, text="Setting the target and the positive class...")
        st.session_state.target_set = (source_name, pick_target, pick_positive)
        bar.progress(1.0, text="Done")
        st.success(f"Target set: **{pick_target}**, positive class **{pick_positive}** (= 1). "
                   "The other tabs now use it.")

    _, target, positive = st.session_state.target_set
    if target is None:
        st.warning("Pick a target column with 2 to 20 classes and click **Set target and positive class**.")
        st.stop()
    if (pick_target, pick_positive) != (target, positive):
        st.info(f"Not set yet: the other tabs still use target **{target}** with positive class "
                f"**{positive}**. Click **Set target and positive class** to use your new choice.")
    st.caption(f"In use: target **{target}**, positive class **{positive}** (= 1). Precision, recall, F1, "
               "and the TP and FN cells all refer to the positive class.")
    classes = valid_classes(raw, target)
    others = [c for c in classes if c != positive]
    negative = str(others[0]) if len(others) == 1 else "other"     # the name of class 0 in labels

# ---------------------------------------------------------------- 2. EDA
with tab_eda:
    st.subheader(tr("What does the data look like?", "Data inaonekanaje?"))
    numeric = [c for c in raw.select_dtypes("number").columns if c not in (target, "id")]
    order, colors = class_colors(raw[target].dropna(), positive)
    labels = raw[target].astype(str)

    # Top row: the target distribution
    counts = labels.value_counts().reindex(order).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(6, 3.2))
    bars = ax.bar([cls(c) for c in counts.index], counts.values, width=0.55,
                  color=[colors[c] for c in counts.index], edgecolor="white", linewidth=2)
    for b, n in zip(bars, counts.values):
        ax.text(b.get_x() + b.get_width() / 2, n, f"{n:,} ({n / counts.sum():.0%})",
                ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_title(tr(f"Target distribution: {target} (all {len(raw):,} rows in the file, before preparation)",
                    f"Mgawanyo wa lengo: {target} (safu zote {len(raw):,} za faili, kabla ya maandalizi)"))
    ax.set_ylabel(tr("rows", "safu"))
    ax.set_ylim(0, counts.max() * 1.18)
    show(fig, 0.5)

    # Bottom row: one plot the user picks
    # ADAPT 4: add the EDA plots your team needs (e.g., a boxplot of a key feature, a bar chart of a category)
    st.write("**Explore one feature, or two features together**")
    if numeric:
        COUNT = "Count (distribution of the x-axis feature by class)"
        c1, c2 = st.columns(2)
        x_col = c1.selectbox("X axis", numeric, key="eda_x")
        y_col = c2.selectbox("Y axis", [COUNT] + [c for c in numeric if c != x_col], key="eda_y")
        eda_key = (source_name, target)
        if st.session_state.get("eda_key") != eda_key:          # new data or target: clear the old plot
            st.session_state.eda_key, st.session_state.eda_plot = eda_key, None
        if st.button("Show plot", type="primary"):
            bar = st.progress(0.2, text="Preparing the plot...")
            st.session_state.eda_plot = (x_col, y_col)
            bar.progress(1.0, text="Done")
        shown = st.session_state.get("eda_plot")
        if shown and shown != (x_col, y_col):
            st.info("You changed the axes. Click **Show plot** to update the plot.")
        if shown and shown[0] in raw.columns and (shown[1] == COUNT or shown[1] in raw.columns):
            x_show, y_show = shown
            fig, ax = plt.subplots(figsize=(9, 4))
            hue_labels = labels.map(cls)                                   # class names in the picked language
            hue_order = [cls(c) for c in order]
            hue_colors = {cls(c): v for c, v in colors.items()}
            if y_show == COUNT:
                sns.histplot(data=raw, x=x_show, hue=hue_labels, hue_order=hue_order, palette=hue_colors, bins=30,
                             element="step", fill=False, alpha=0.55, linewidth=1, kde=True,
                             line_kws={"linewidth": 2}, ax=ax)
                ax.set_title(tr(f"Distribution of {x_show} by {target}", f"Mgawanyo wa {x_show} kwa {target}"))
                ax.set_ylabel(tr("rows", "safu"))
            else:
                ax.grid(True, axis="both")
                sample = raw.sample(min(5000, len(raw)), random_state=SEED)
                sns.scatterplot(data=sample, x=x_show, y=y_show, hue=hue_labels.loc[sample.index], hue_order=hue_order,
                                palette=hue_colors, s=16, alpha=0.65, edgecolor="white", linewidth=0.4, ax=ax)
                ax.set_title(tr(f"{y_show} against {x_show}, by {target} (random sample of {len(sample):,} pumps)",
                                f"{y_show} dhidi ya {x_show}, kwa {target} (sampuli ya pampu {len(sample):,})"))
            legend = ax.get_legend()
            if legend:
                legend.set_title(target)
                legend.set_loc("upper right")
            show(fig, 0.75)
        elif not shown:
            st.caption("Pick the axes and click **Show plot**. With Y axis set to Count, the plot shows "
                       "how one feature is distributed in each class.")
            

    # The share of pumps that need a crew in each category (like notebook Section b, "Target by key variables")
    st.write("**Share of pumps that need a crew, by category**")
    CATEGORY_COLS = ["quantity", "extraction_type_group", "water_quality", "waterpoint_type", "payment_type"]
    category_options = [c for c in CATEGORY_COLS if c in raw.columns and c != target]
    if category_options:
        cat_col = st.selectbox("Category", category_options, key="eda_cat")
        is_positive = raw[target].astype(str) == str(positive)
        by_category = (is_positive.groupby(raw[cat_col].astype(str))
                       .agg(share="mean", pumps="size").sort_values("share"))
        overall = is_positive.mean()
        fig, ax = plt.subplots(figsize=(8, 0.4 * len(by_category) + 1.2))
        ax.barh(by_category.index, by_category["share"], color=colors[str(positive)], height=0.6)
        ax.axvline(overall, color=MUTED, linestyle="--", linewidth=1,
                   label=tr(f"all pumps: {overall:.0%}", f"pampu zote: {overall:.0%}"))
        for i, (share, pumps) in enumerate(zip(by_category["share"], by_category["pumps"])):
            ax.text(share + 0.01, i, f"{share:.0%} ({pumps:,} {tr('pumps', 'pampu')})", va="center", fontsize=9, color=INK2)
        ax.set_xlim(0, 1.15)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
        ax.grid(True, axis="x")
        ax.grid(False, axis="y")
        ax.legend(loc="lower right")
        ax.set_title(tr(f"Share of pumps that need a crew ({positive}), by {cat_col}",
                        f"Sehemu ya pampu zinazohitaji timu ({cls(positive)}), kwa {cat_col}"))
        show(fig, 0.75)
        st.caption("Each bar is the share of pumps in that category that need a crew; the dashed line is the "
                   "share across all pumps. quantity, water_quality and payment_type may only be known after "
                   "an inspector's visit (decision D12 in DECISIONS_AND_ASSUMPTIONS.md; the Ministry still has to confirm).")
        
# ---------------------------------------------------------------- 3. Data Preparation
OUTLIER_RULES = ["Keep outliers",
                 "Cap outliers at the 1.5 x IQR limits (limits use all rows before the split: test data leaks)",
                 "Remove rows with outliers (limits use all rows; also changes the test set)"]
MISSING_RULES = ["Leave them for the model: median + missing flag, fit on the training data only (team decision)",
                 "Drop rows with missing values",
                 "Fill numbers with the median and text with the most frequent value "
                 "(uses all rows before the split: test data leaks)"]


def iqr_limits(frame):
    q1, q3 = frame.quantile(0.25), frame.quantile(0.75)
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


def prepare(raw, target, positive, choice):
    """Apply the preparation choices; return X, y, and a log of what was done."""
    df, log = raw.copy(), []
    if choice["drop_dups"]:
        n = int(df.duplicated().sum())
        df = df.drop_duplicates().reset_index(drop=True)
        log.append(("Duplicate rows", f"removed {n}"))
    else:
        log.append(("Duplicate rows", "kept"))

    n_no_target = int(df[target].isna().sum())
    if n_no_target:
        df = df.dropna(subset=[target]).reset_index(drop=True)
        log.append(("Missing target", f"dropped {n_no_target} rows with no {target} value"))
    n_missing = int(df.drop(columns=target).isna().sum().sum())
    if n_missing == 0:
        log.append(("Missing values", "none found, no action needed"))
    elif choice["missing_rule"] == MISSING_RULES[0]:
        log.append(("Missing values", f"left {n_missing:,} values for the model: median + missing flag, "
                                      "fit on the training data only"))
    elif choice["missing_rule"] == MISSING_RULES[1]:
        n = len(df)
        df = df.dropna().reset_index(drop=True)
        log.append(("Missing values", f"dropped {n - len(df)} rows"))
    else:
        for c in df.columns.drop(target):
            if df[c].isna().any():
                fill = df[c].median() if pd.api.types.is_numeric_dtype(df[c]) else df[c].mode()[0]
                df[c] = df[c].fillna(fill)
        log.append(("Missing values", f"filled {n_missing} values with median / most frequent"))

    num = [c for c in df.select_dtypes("number").columns if c != target and c not in choice["drop_cols"]]
    if num and choice["outlier_rule"] != OUTLIER_RULES[0]:
        low, high = iqr_limits(df[num])
        outside = (df[num] < low) | (df[num] > high)
        if choice["outlier_rule"] == OUTLIER_RULES[1]:
            df[num] = df[num].clip(lower=low, upper=high, axis=1)
            log.append(("Outliers", f"capped {int(outside.sum().sum())} values at the 1.5 x IQR limits"))
        else:
            n = len(df)
            df = df[~outside.any(axis=1)].reset_index(drop=True)
            log.append(("Outliers", f"removed {n - len(df)} rows"))
    else:
        log.append(("Outliers", "kept"))

    if choice["drop_cols"]:
        df = df.drop(columns=choice["drop_cols"])
        log.append(("Dropped columns", ", ".join(choice["drop_cols"])))
    else:
        log.append(("Dropped columns", "none"))

    y = (df[target] == positive).astype(int)
    X = df.drop(columns=[target])
    text_cols = X.select_dtypes(exclude="number").columns.tolist()
    if text_cols:
        X = pd.get_dummies(X, columns=text_cols, dtype=int)
        log.append(("Text columns", f"one-hot encoded: {', '.join(text_cols)}"))
    log.append(("Target", f"{positive} = 1, everything else = 0"))
    return X, y, log


with tab_prep:
    st.subheader(tr("What did we do to the data, and why?", "Tulifanya nini kwenye data, na kwa nini?"))
    st.write("Each choice below is a data preparation decision. Look at the data quality checks, make "
             "your choices, and click **Apply preparation**. Write the reason for each choice in your "
             "decision table, including the choices where no action is needed.")
    if upload is None:
        st.info("**Already done in the notebook** (`notebooks/Project_Analysis.ipynb`, Section c) before "
                "this file was saved: 59,400 → 48,504 pumps. Dropped the 1,812 pumps with placeholder "
                "coordinates and the pumps with a missing public_meeting, permit or scheme_management value "
                "(18.3% in total; team decision D8: these pumps are not scored by the model and are inspected "
                "under the current process). "
                "Set construction_year, population and gps_height = 0 to missing. Built recorded_year, "
                "recorded_month and pump_age. Merged the target into functional / needs crew. Dropped 19 "
                "redundant or ID-like columns. Details: `data/PREPARATION_DECISIONS.md`.")

    # Data quality checks on the raw data
    numeric_raw = [c for c in raw.select_dtypes("number").columns if c != target]
    st.write("**Data quality checks (before preparation; outliers counted after removing duplicates)**")
    dedup = raw.drop_duplicates()
    checks = pd.DataFrame({"missing values": raw.drop(columns=target).isna().sum()})
    n_out_rows = 0
    if numeric_raw:
        low, high = iqr_limits(dedup[numeric_raw])
        outside_raw = (dedup[numeric_raw] < low) | (dedup[numeric_raw] > high)
        checks["outliers (1.5 x IQR)"] = outside_raw.sum()
        n_out_rows = int(outside_raw.any(axis=1).sum())
    st.dataframe(checks.fillna(0).astype(int), height=fit(len(checks)))
    st.caption(f"Duplicate rows: {int(raw.duplicated().sum())}. Rows with at least one outlier, after removing "
               f"duplicates: {n_out_rows} of {len(dedup)}. A value is an outlier here if it is more than 1.5 "
               "times the interquartile range below the first quartile or above the third quartile.")

    id_like = [c for c in cols if c != target and raw[c].nunique() == len(raw)
               and not pd.api.types.is_float_dtype(raw[c])]
    if id_like:
        st.warning(f"These columns have a different value in every row and look like IDs: "
                   f"{', '.join(id_like)}. IDs do not help a model generalize; consider dropping them.")

    # ADAPT 5: one step per row of your decision table; add steps here and in prepare() for your project
    st.write("**Your decisions, one step at a time.** Every step is a row of your decision table. "
             "\"No action\" is a decision too: record it with its evidence.")
    n_dup = int(raw.duplicated().sum())
    n_miss = int(raw.drop(columns=target).isna().sum().sum())

    st.markdown("**Step 1. Duplicate rows**")
    st.caption(f"Found {n_dup:,} duplicate rows.")
    drop_dups = st.checkbox("Remove duplicate rows", value=True)

    st.markdown("**Step 2. Missing values**")
    if n_miss == 0:
        st.caption("No missing values in the input columns, so this choice has no effect on this data. "
                   "Record \"no action needed\" and the count (0) in your decision table.")
    else:
        st.caption(f"Found {n_miss:,} missing values in the input columns; see the checks table above. "
                   "In the team's file, these blanks are on purpose: the notebook turned zeros in "
                   "construction_year, population and gps_height into missing values, and pump_age is missing "
                   "when construction_year is. The team fills them with the median and adds a missing flag.")
    
    missing_rule = st.radio("What to do with missing values", MISSING_RULES)

    st.markdown("**Step 3. Outliers**")
    st.caption(f"{n_out_rows:,} of {len(dedup):,} rows (after removing duplicates) have at least one value "
               "outside the 1.5 x IQR limits. The notebook does not treat outliers (team decision for "
               "amount_tsh: keep and don't modify). amount_tsh is 0 for most pumps, so the IQR limits are "
               "narrow and flag many ordinary values. Check the count before removing rows.")
    outlier_rule = st.radio("What to do with outliers", OUTLIER_RULES)

    st.markdown("**Step 4. Columns to drop**")
    st.caption("Drop columns that would not be available when the prediction is made, or that only "
               "identify a row (IDs).")
    id_default = ["id"] if "id" in cols and "id" != target else []
    drop_cols = st.multiselect("Columns to drop", [c for c in cols if c != target], default=id_default)

    st.markdown("**Step 5. Team decisions D11 and D12 (both unchecked = the team's main version; check the "
                "second box for the cautious version)**")
    VISIT_ONLY = ["quantity", "water_quality", "payment_type"]
    drop_lga = st.checkbox("Drop lga (D11: CV macro F1 0.8212 kept vs 0.8206 dropped)", value=False)
    drop_visit = st.checkbox("Drop the features known only after a visit: quantity, water_quality, "
                             "payment_type (D12: confirm with the Ministry)", value=False)
    extra_drops = (["lga"] if drop_lga else []) + (VISIT_ONLY if drop_visit else [])
    all_drops = drop_cols + [c for c in extra_drops if c in cols and c not in drop_cols]

    choice = {"drop_dups": drop_dups, "missing_rule": missing_rule, "outlier_rule": outlier_rule,
              "drop_cols": all_drops}
    default_choice = {"drop_dups": True, "missing_rule": MISSING_RULES[0], "outlier_rule": OUTLIER_RULES[0],
                      "drop_cols": id_default}
    
    data_key = (source_name, target, str(positive))
    if st.session_state.get("prep_data_key") != data_key:          # new data or target: start from defaults
        st.session_state.prep_data_key = data_key
        st.session_state.applied = default_choice
    if st.button("Apply preparation", type="primary"):
        bar = st.progress(0.0, text="Applying your choices...")
        steps = ["duplicate rows", "missing values", "outliers", "columns to drop", "target"]
        for k, step in enumerate(steps, 1):
            time.sleep(0.12)
            bar.progress(k / (len(steps) + 1), text=f"Applying: {step}")
        bar.progress(1.0, text="Done")
        st.session_state.applied = choice
        st.session_state.just_applied = time.strftime("%H:%M:%S")
    applied = st.session_state.applied
    if choice != applied:
        st.info("Your choices above are not applied yet. Click **Apply preparation** to use them; "
                "until then, the tables below and the Model Playground use the last applied choices.")

    X, y, log = prepare(raw, target, positive, applied)
    if st.session_state.pop("just_applied", None):
        st.success(f"Preparation applied: {len(X):,} rows and {X.shape[1]} input columns. The tables below "
                   "and the Model Playground now use these choices.")

    st.write("**Before and after (applied choices)**")
    st.dataframe(pd.DataFrame({
        "before": [len(raw), raw.shape[1] - 1, int(raw.isna().sum().sum()), int(raw.duplicated().sum())],
        "after": [len(X), X.shape[1], int(X.isna().sum().sum()),
                  int(pd.concat([X, y], axis=1).duplicated().sum())],
    }, index=["rows", "input columns", "missing values", "duplicate rows"]))
    st.caption("Capping changes values, not rows, so the counts above stay the same; the steps below "
               "show how many values were capped.")
    st.write("**Steps applied**")
    st.dataframe(pd.DataFrame(log, columns=["step", "what was done"]), hide_index=True)

    if y.sum() < 2 or len(y) - y.sum() < 2:
        st.error("After these steps, the positive class or the other class has fewer than 2 rows.")
        st.stop()

    st.info(f"**The Model playground tab trains on this prepared data:** {len(X):,} rows and "
            f"{X.shape[1]} input columns, with the applied choices above. To change it, change your "
            "choices and click **Apply preparation** again.")
    prepared = X.copy()
    prepared[f"{target} (1 = {positive})"] = y.values
    st.download_button("Download the prepared data as CSV", prepared.to_csv(index=False),
                       file_name="prepared_data.csv", mime="text/csv")

# ---------------------------------------------------------------- 4. Model Playground
# Version note: this app was tested with scikit-learn 1.5.1 and 1.9.1, and Streamlit 1.37.1 and 1.67.0.
# Team 5 pins the versions in requirements.txt (Streamlit 1.58.0, scikit-learn 1.9.1).
# The one exception is AdaBoost: scikit-learn 1.5 and earlier default to "SAMME.R", while 1.6 and later
# use "SAMME" and drop the "algorithm" argument. Asking for SAMME only where the argument still exists
# gives every student the same algorithm, whatever version they have.
ADABOOST_SAMME = ({"algorithm": "SAMME"}
                  if "algorithm" in inspect.signature(AdaBoostClassifier.__init__).parameters else {})

# ADAPT 6: the models and parameters your team compares, and the GridSearchCV values to try
# Each model: (estimator builder, needs scaling, {parameter: (type, default, minimum, values for GridSearchCV)})
# The type is int, float, INT_OR_NONE (a whole number, or None = no limit), or a tuple of allowed text choices.
# The team's four models use the notebook's settings: the default is the notebook's best setting
# (notebooks/Project_Analysis.ipynb, Section d), and the GridSearchCV values are the notebook's grid.
INT_OR_NONE = "int or None"
SPECS = {
    "Random forest": (lambda p: RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1, **p), False,
                      {"max_depth": (INT_OR_NONE, 20, 1, "20, None"),
                       "min_samples_leaf": (int, 1, 1, "1, 3"),
                       "class_weight": (("None", "balanced_subsample"), "balanced_subsample", None,
                                        "None, balanced_subsample")}),
    "Gradient boosting": (lambda p: HistGradientBoostingClassifier(max_iter=300, random_state=SEED, **p), False,
                          {"learning_rate": (float, 0.05, 0.0001, "0.05, 0.1"),
                           "max_leaf_nodes": (int, 63, 2, "31, 63"),
                           "class_weight": (("None", "balanced"), "None", None, "None, balanced")}),
    "Decision tree": (lambda p: DecisionTreeClassifier(random_state=SEED, **p), False,
                      {"criterion": (("gini", "entropy"), "gini", None, "gini, entropy"),
                       "max_depth": (INT_OR_NONE, None, 1, "10, 20, None"),
                       "min_samples_leaf": (int, 10, 1, "1, 10"),
                       "class_weight": (("None", "balanced"), "None", None, "None, balanced")}),
    "Logistic regression": (lambda p: LogisticRegression(max_iter=2000, random_state=SEED, **p), True,
                            {"C": (float, 1.0, 0.0001, "0.1, 1, 10"),
                             "class_weight": (("None", "balanced"), "None", None, "None, balanced")}),
    "K-nearest neighbor": (lambda p: KNeighborsClassifier(**p), True,
                           {"n_neighbors": (int, 5, 1, "3, 5, 11")}),
    "Support vector machine": (lambda p: SVC(random_state=SEED, **p), True,
                               {"C": (float, 1.0, 0.0001, "0.1, 1, 10")}),
    "Neural network (MLP)": (lambda p: MLPClassifier(hidden_layer_sizes=(100,), max_iter=1000,
                                                     random_state=SEED, **p), True,
                             {"alpha": (float, 0.0001, 0.0, "0.0001, 0.01")}),
    "Bagging": (lambda p: BaggingClassifier(random_state=SEED, **p), False,
                {"n_estimators": (int, 50, 1, "10, 50, 100")}),
    "AdaBoost": (lambda p: AdaBoostClassifier(random_state=SEED, **ADABOOST_SAMME, **p), False,
                 {"n_estimators": (int, 100, 1, "50, 100, 200"),
                  "learning_rate": (float, 1.0, 0.0001, "0.1, 0.5, 1")}),
    "Hard voting (tree, KNN, logistic regression)": (lambda p: VotingClassifier([
        ("dt", DecisionTreeClassifier(max_depth=5, random_state=SEED)),
        ("knn", KNeighborsClassifier(n_neighbors=5)),
        ("lr", LogisticRegression(max_iter=1000))], voting="hard"), True, {}),
    "Stacking (tree, KNN; logistic regression on top)": (lambda p: StackingClassifier([
        ("dt", DecisionTreeClassifier(max_depth=5, random_state=SEED)),
        ("knn", KNeighborsClassifier(n_neighbors=5))],
        final_estimator=LogisticRegression(max_iter=1000)), True, {}),
}
SLOW = {"Neural network (MLP)", "Support vector machine", "Stacking (tree, KNN; logistic regression on top)"}


def make_pipeline(name, params):
    build, scale, _ = SPECS[name]
    steps = [("impute", SimpleImputer(strategy="median", add_indicator=True))]
    if scale:
        steps.append(("scaler", StandardScaler()))
    return Pipeline(steps + [("model", build(params))])


def parse_values(text, typ, minimum):
    """'3, 5, 10' -> [3, 5, 10]; raises ValueError with a message a student can act on."""
    parts = [v.strip() for v in text.split(",") if v.strip()]
    if not parts:
        raise ValueError("enter at least one value")
    if isinstance(typ, tuple):                                   # text choices, for example None, balanced
        wrong = [v for v in parts if v not in typ]
        if wrong:
            raise ValueError(f"'{wrong[0]}' is not valid; choose from {', '.join(typ)}")
        return [None if v == "None" else v for v in parts]
    values = []
    for v in parts:
        if typ == INT_OR_NONE and v == "None":
            values.append(None)
            continue
        try:
            x = (int if typ == INT_OR_NONE else typ)(v)
        except ValueError:
            kind = "numbers" if typ is float else "whole numbers"
            raise ValueError(f"'{v}' is not valid; enter {kind} separated by commas, for example 3, 5, 10")
        if x < minimum or (typ is float and minimum > 0 and x <= 0):
            raise ValueError(f"{v} is too small; values must be at least {minimum}")
        values.append(x)
    return values


def save_runs():
    """Write every run to dashboard/outputs/model_runs.csv, with the analysis id; return the path."""
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "model_runs.csv")
    out = pd.DataFrame(st.session_state.runs)
    out.insert(0, "analysis_id", st.session_state.analysis_id)
    out.to_csv(path, index=False)
    return path


def record_run(model, name, setting_text, threshold):
    """Evaluate a trained model on the testing data and add it as one run to the runs table.
    Used by the Train and evaluate button and by the one-click button on the Overview tab."""
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= threshold).astype(int)
        setting_text += f"; threshold {threshold:.2f}"
        used_threshold = threshold
    else:
        proba = None
        pred = model.predict(X_test)
        setting_text += "; no probabilities, so the model's own prediction"
        used_threshold = None
    tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[0, 1]).ravel()
    st.session_state.runs.append({
        "run": len(st.session_state.runs) + 1, "model": name, "setting": setting_text,
        "threshold": used_threshold,
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred, zero_division=0),
        "f1": f1_score(y_test, pred, zero_division=0),
        "macro_f1": f1_score(y_test, pred, average="macro", zero_division=0),
        "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn)})
    if "run_proba" not in st.session_state:
        st.session_state.run_proba = {}
    run_no = len(st.session_state.runs)
    if proba is None:
        st.session_state.run_proba.pop(run_no, None)
    else:
        st.session_state.run_proba[run_no] = proba
    st.session_state.last_report = classification_report(
        y_test, pred, labels=[0, 1], target_names=[f"{negative} (0)", f"{positive} (1)"], zero_division=0)
    return run_no


# The team's recommended model (decision M5): random forest with the notebook's best settings, threshold 0.25.
TEAM_MODEL, TEAM_THRESHOLD = "Random forest", 0.25
TEAM_PARAMS = {p: (None if spec[1] == "None" else spec[1]) for p, spec in SPECS[TEAM_MODEL][2].items()}


@st.cache_resource(max_entries=2)
def team_model_for(signature, _X_train, _y_train):
    """Train the team's model once per analysis (data, preparation, test share) and keep it for every visitor."""
    return make_pipeline(TEAM_MODEL, TEAM_PARAMS).fit(_X_train, _y_train)


# The notebook's random forest, as its saved test-set probabilities. Retraining here gives slightly different
# numbers (the app one-hot encodes with get_dummies, the notebook with OneHotEncoder), so when the testing data
# is exactly the notebook's, the team's model uses the notebook's own predictions and every number matches
# the notebook and the presentation (USD 587,677 at 0.25, 3,262 found with a 40% budget).
NOTEBOOK_PREDICTIONS = os.path.join(HERE, "..", "reports", "test_predictions.csv")
NOTEBOOK_SETTING = "the notebook's model (reports/test_predictions.csv)"


class NotebookModel:
    """Gives the notebook's saved probability of 'needs crew' for each testing pump, in the app's test order."""
    def __init__(self, proba):
        self.proba = proba

    def predict_proba(self, X):
        return np.column_stack([1 - self.proba, self.proba])


def notebook_model_for(test_ids):
    """The notebook's model for these testing pumps, or None when they are not the notebook's test set."""
    if not os.path.exists(NOTEBOOK_PREDICTIONS):
        return None
    saved = read_csv(NOTEBOOK_PREDICTIONS)
    if "p_needs crew" not in saved.columns or len(saved) != len(test_ids) or set(saved["id"]) != set(test_ids):
        return None
    return NotebookModel(saved.set_index("id").loc[list(test_ids), "p_needs crew"].to_numpy())


with tab_model:
    st.subheader(tr("How well does each model work?", "Kila modeli inafanya kazi vizuri kiasi gani?"))
    choices_text = "; ".join(f"{step}: {done}" for step, done in log if step != "Target")
    st.info(f"**Data used here: the prepared data from the Data preparation tab** ({len(X):,} rows, "
            f"{X.shape[1]} input columns; target {positive} = 1). Applied choices: {choices_text}. To train on "
            "different data, go to the Data preparation tab, change the choices, and click **Apply preparation**.")
    with st.expander("How to use the Model Playground", expanded=False):
        st.markdown(
            "0. Every model here trains on the **prepared data** from the Data preparation tab (the last applied choices).\n"
            "1. Leave the testing share at 0.2 (the notebook's 80/20 split) unless you have a reason to change it.\n"
            "2. Pick a **Model**, then set its parameters in the boxes below it.\n"
            "3. To tune instead, check **Tune with GridSearchCV** and type the values to try for each "
            "parameter, separated by commas (for example `3, 5, 10`). GridSearchCV picks the best "
            "combination with cross-validation on the training data.\n"
            "4. Click **Train and evaluate**. The results of that run appear below: accuracy, precision, "
            "recall, F1, the confusion matrix, and the classification report.\n"
            "5. Each click **adds one run** to the table at the bottom. Repeat steps 2 to 4 for every model "
            "you want to compare.\n"
            "6. Click **Save the runs to the project folder** to save every run so far in "
            "`dashboard/outputs/model_runs.csv`. Runs are cleared if you "
            "refresh the page, click **Clear all runs**, or change the data, the preparation choices, "
            "or the testing share.\n"
            "7. Switching to another model resets that model's boxes to their defaults. The neural network "
            "may print a `ConvergenceWarning` in the terminal; the run is still valid.")
    test_size = st.slider("Share of the data held out for testing", 0.2, 0.4, 0.2, 0.05)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=SEED, stratify=y)
    st.caption(f"Training rows: {len(X_train):,}  |  Testing rows: {len(X_test):,}  |  random_state = {SEED}")

    # The team's data, preparation, target and test share: use the notebook's model (see NotebookModel).
    notebook_model = None
    if (upload is None and applied == default_choice and target == "status_group"
            and str(positive) == "needs crew" and test_size == 0.2 and "id" in raw.columns):
        notebook_model = notebook_model_for(tuple(raw.loc[X_test.index, "id"]))


    def team_model():
        """The team's random forest: the notebook's own predictions when possible, else trained here."""
        if notebook_model is not None:
            return notebook_model, f"{TEAM_PARAMS}; {NOTEBOOK_SETTING}"
        return team_model_for(signature, X_train, y_train), str(TEAM_PARAMS)

    # Runs are only comparable on the same data, preparation, and test set: clear them if any of these change.
    signature = (source_name, target, str(positive), str(sorted(applied.items())), test_size)
    if "runs" not in st.session_state:
        st.session_state.runs = []
    if st.session_state.get("signature") not in (None, signature) and st.session_state.runs:
        st.session_state.runs = []
        st.warning("The data, the applied preparation, or the testing share changed, so the earlier runs "
                   "were cleared: runs are only comparable on the same testing data.")
    if st.session_state.get("signature") != signature:            # a new analysis: new id
        st.session_state.analysis_id = time.strftime("%Y%m%d-%H%M%S")
    st.session_state.signature = signature

    # The answer should be ready when a manager opens the page: once per analysis, run the team's model
    # (cached, so the next visitor does not wait) and add it as a normal run. Clear all runs keeps it cleared.
    # Manager view only: in the analyst view the runs table starts empty, as in the original dashboard.
    if not EXPERT and st.session_state.get("auto_ran") != signature and not any(
            r["run"] in st.session_state.get("run_proba", {}) for r in st.session_state.runs):
        st.session_state.auto_ran = signature
        loading.info(tr("⏳ Preparing the risk scores for every pump. The first time after a restart this takes "
                        "about a minute; the page fills in by itself.",
                        "⏳ Inaandaa alama za hatari kwa kila pampu. Mara ya kwanza baada ya kuwasha upya inachukua "
                        "kama dakika moja; ukurasa utajaa wenyewe."))
        model, setting_text = team_model()
        record_run(model, TEAM_MODEL, setting_text, TEAM_THRESHOLD)
        loading.empty()

    name = st.selectbox("Model", list(SPECS))
    st.caption("For the team's four models (random forest, gradient boosting, decision tree, logistic "
               "regression), the defaults are the notebook's best settings and the GridSearchCV values are the "
               "notebook's grid. Results are close to the notebook but not identical, because the app one-hot "
               "encodes with get_dummies, and they change with the scikit-learn version. The one exception: the "
               "random forest with the team's settings, on the team's data and preparation with a testing share "
               "of 0.2, uses the notebook's own predictions, so its numbers match the notebook exactly.")
    _, _, pspec = SPECS[name]
    use_grid = bool(pspec) and st.checkbox("Tune with GridSearchCV", value=False, key=f"grid_{name}")
    if not pspec:
        st.caption("This model has fixed settings, so there is nothing to tune with GridSearchCV.")

    params, grid_text = {}, {}
    for p, (typ, default, minimum, grid_default) in pspec.items():
        if use_grid:
            grid_text[p] = st.text_input(f"{p}: values to try, separated by commas", grid_default, key=f"{name}_{p}_grid")
        elif isinstance(typ, tuple):
            pick = st.selectbox(p, typ, index=typ.index(default), key=f"{name}_{p}")
            params[p] = None if pick == "None" else pick
        elif typ == INT_OR_NONE:
            value = st.number_input(f"{p} (leave empty for None = no limit)", value=default, step=1,
                                    min_value=minimum, key=f"{name}_{p}")
            params[p] = None if value is None else int(value)
        elif typ is int:
            params[p] = int(st.number_input(p, value=default, step=1, min_value=minimum, key=f"{name}_{p}"))
        else:
            params[p] = float(st.number_input(p, value=default, min_value=minimum, format="%g", key=f"{name}_{p}"))
    folds = st.number_input("Cross-validation folds", 3, 10, 5) if use_grid else None
    if name in SLOW:
        st.caption("This model is slower; with GridSearchCV it can take more than a minute.")
    threshold = st.slider(f"Predict {positive} when its predicted probability is at least "
                          "(team decision: 0.25)", 0.05, 0.95, 0.25, 0.05)
    st.caption("Models without probabilities (hard voting, support vector machine) ignore the threshold "
               "and use their own prediction.")

    failed = False
    if st.button("Train and evaluate", type="primary"):
        bar = st.progress(0.1, text="Step 1 of 3: checking the settings")
        try:
            with st.spinner("Training..."):
                if use_grid:
                    grid = {f"model__{p}": parse_values(grid_text[p], pspec[p][0], pspec[p][2]) for p in pspec}
                    n_fits = int(folds) * int(np.prod([len(v) for v in grid.values()]))
                    bar.progress(0.3, text=f"Step 2 of 3: GridSearchCV is training {n_fits} models "
                                           f"({int(folds)} folds x each combination)")
                    search = GridSearchCV(make_pipeline(name, {}), grid, scoring="f1_macro",
                                          cv=StratifiedKFold(int(folds), shuffle=True, random_state=SEED))
                    search.fit(X_train, y_train)
                    model = search.best_estimator_
                    setting = {k.replace("model__", ""): v for k, v in search.best_params_.items()}
                    setting_text = f"GridSearchCV best: {setting}"
                elif notebook_model is not None and name == TEAM_MODEL and params == TEAM_PARAMS:
                    bar.progress(0.3, text="Step 2 of 3: using the notebook's random forest "
                                           "(same data, settings and testing pumps)")
                    model, setting_text = team_model()
                else:
                    bar.progress(0.3, text=f"Step 2 of 3: training the {name.lower()}")
                    model = make_pipeline(name, params).fit(X_train, y_train)
                    setting_text = str(params) if params else "fixed settings"
        except ValueError as err:
            bar.empty()
            failed = True
            st.error(f"Could not train the model: {err}. No run was added.")
        else:
            bar.progress(0.8, text="Step 3 of 3: evaluating on the testing data")
            record_run(model, name, setting_text, threshold)
            bar.progress(1.0, text="Done")
            st.success(f"Run {len(st.session_state.runs)} added: {name}. Its results are below, and the "
                       "runs table at the bottom now has this run.")

    if st.session_state.runs:
        last = st.session_state.runs[-1]
        heading = "Last successful run (the run above failed)" if failed else "Latest run"
        st.write(f"**{heading}. Run {last['run']}: {last['model']}** ({last['setting']})")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Accuracy", f"{last['accuracy']:.3f}",
                  help="Share of all testing pumps the model labels correctly.")
        c2.metric(f"Precision ({positive})", f"{last['precision']:.3f}",
                  help=f"Of the pumps the model sends a crew to, the share that really is {positive}. "
                       "Low precision = many wasted trips.")
        c3.metric(f"Recall ({positive})", f"{last['recall']:.3f}",
                  help=f"Of all pumps that really are {positive}, the share the model finds. "
                       "Low recall = broken pumps missed.")
        c4.metric(f"F1 ({positive})", f"{last['f1']:.3f}",
                  help="One score that balances precision and recall (1 = perfect).")
        c5.metric("Macro F1 (both classes)", f"{last['macro_f1']:.3f}",
                  help="The F1 score averaged over both classes; the team's main score for comparing models.")
        st.caption("In plain words: **recall** = how many broken pumps we find; **precision** = how many crew "
                   "trips are not wasted. Hover over the ⓘ next to each number for more.")
        st.write("Confusion matrix on the testing data (TP in the top left, as in the cost matrix on the "
                 "Which pumps to visit tab)")
        st.table(pd.DataFrame([[last["TP"], last["FN"]], [last["FP"], last["TN"]]],
                              index=[f"Actual {positive} (1)", f"Actual {negative} (0)"],
                              columns=[f"Predicted {positive} (1)", f"Predicted {negative} (0)"]))
        st.code(st.session_state.last_report, language=None)

        st.write(f"All runs so far (precision, recall, and F1 are for the positive class, {positive})")
        runs = pd.DataFrame(st.session_state.runs)
        st.dataframe(runs.round(4), hide_index=True)
        if st.button("Save the runs to the project folder", type="primary"):
            path = save_runs()
            st.success(f"Saved {len(runs)} run{'s' if len(runs) != 1 else ''} to `{os.path.relpath(path, os.path.dirname(HERE))}`.")
        st.download_button("Or download the runs as CSV", runs.to_csv(index=False), "model_runs.csv", "text/csv")
        st.caption("Runs are kept only while this browser tab is open. Save them before you refresh "
                   "or close the page.")
        if st.button("Clear all runs"):
            st.session_state.runs = []
            st.rerun()

# ---------------------------------------------------------------- 5. Cost-Benefit and Recommendation
def money(x, digits=0):
    return f"-${abs(x):,.{digits}f}" if x < 0 else f"${x:,.{digits}f}"


# ADAPT 7: the team's cost matrix, USD per pump (decision C2, reports/EVALUATION_DECISIONS.md).
# Positive = a cost, negative = a benefit. Any cell can be either.
DEFAULT_AMOUNTS = {"TP": "101", "FN": "326", "FP": "39", "TN": "0"}
CELL_NOTE = {"TP": "trip 39 + repair 62", "FN": "trip and repair 101 + downtime 225",
             "FP": "one wasted trip", "TN": "no action"}


def cost_cell(column, cell, label):
    """One cell of the cost matrix, in USD per pump. Positive = a cost, negative = a benefit."""
    with column:
        st.markdown(f"**{cell}**: {label}  \n*Team value: {DEFAULT_AMOUNTS[cell]} USD ({CELL_NOTE[cell]})*")
        text = st.text_input(f"{cell} amount in USD per pump (positive = cost, negative = benefit)",
                             key=f"amount_{cell}", value=DEFAULT_AMOUNTS[cell])
    if not text.strip():
        return None, f"{cell}: enter an amount."
    try:
        x = float(text.replace("$", "").replace(",", ""))
    except ValueError:
        return None, f"{cell}: '{text}' is not a number."
    return x, None


with tab_value:
    # The budget view is the part the Ministry acts on, so it is shown first; its code is further down.
    budget_box = st.container()
    st.divider()
    # ADAPT 7: describe your business case in the text below, and set DEFAULT_AMOUNTS above to your cost matrix
    st.subheader(tr("What does each model cost?", "Kila modeli inagharimu kiasi gani?"))
    st.write("Each cell of the cost matrix holds the cost of one pump, in USD. The cells start with the "
             "team's amounts: a crew trip costs about USD 39, a repair adds USD 62, and a missed broken pump "
             "adds USD 225 of downtime (150 people x 30 days x USD 0.05 per person-day, an assumption). "
             "**Positive numbers are costs; negative numbers are benefits.** The best option has the "
             "**lowest** expected cost.")
    st.caption("Try the team's sensitivity cases (reports/EVALUATION_DECISIONS.md): low trip cost USD 7 "
               "→ TP 69, FP 7, FN 294; high trip cost USD 268 → TP 330, FP 268, FN 555. The 18.3% of pumps "
               "the notebook dropped are not scored by the model; they are inspected under the current process "
               "(team decision D8).")

    st.write("**Step 1. The models you trained in the Model Playground (testing data)**")
    if not st.session_state.runs:
        st.info("No runs yet. Train at least one model on the Model playground tab (or click **Run the team's "
                "recommended model** on the Overview tab); its confusion matrix appears here, "
                "and the cost matrix below is applied to it.")
    else:
        st.caption("Each confusion matrix counts the testing cases. The expected cost multiplies each "
                   "count by the dollar amount in the same cell of the cost matrix below, and adds the four.")
        per_row = 3
        runs = st.session_state.runs
        for start in range(0, len(runs), per_row):
            cols_cm = st.columns(per_row)
            for col, r in zip(cols_cm, runs[start:start + per_row]):
                with col:
                    st.markdown(f"**Run {r['run']}: {r['model']}**  \n{r['setting']}")
                    st.dataframe(pd.DataFrame(
                        [[r["TP"], r["FN"]], [r["FP"], r["TN"]]],
                        index=[f"Actual {positive} (1)", f"Actual {negative} (0)"],
                        columns=[f"Predicted {positive} (1)", f"Predicted {negative} (0)"]))

    st.write("**Step 2. The cost matrix: dollars per case**")
    head = st.columns([1, 2, 2])
    head[1].markdown(f"**Predicted {positive} (1)**")
    head[2].markdown(f"**Predicted {negative} (0)**")
    row1 = st.columns([1, 2, 2])
    row1[0].markdown(f"**Actual {positive} (1)**")
    v_tp, p_tp = cost_cell(row1[1], "TP", f"predicted {positive}, actually {positive}")
    v_fn, p_fn = cost_cell(row1[2], "FN", f"predicted {negative}, actually {positive}")
    row0 = st.columns([1, 2, 2])
    row0[0].markdown(f"**Actual {negative} (0)**")
    v_fp, p_fp = cost_cell(row0[1], "FP", f"predicted {positive}, actually {negative}")
    v_tn, p_tn = cost_cell(row0[2], "TN", f"predicted {negative}, actually {negative}")

    problems = [p for p in (p_tp, p_fn, p_fp, p_tn) if p]          # in reading order of the matrix
    for p in problems:
        if not p.endswith("enter an amount."):
            st.warning(p)

    entered = {"TN": v_tn, "FP": v_fp, "FN": v_fn, "TP": v_tp}
    st.write("**Step 3. Calculate the expected cost of every run, and compare with two baselines**")
    if st.button("Calculate expected cost", type="primary", disabled=bool(problems)):
        bar = st.progress(0.0, text="Calculating...")
        n_options = len(st.session_state.runs) + 2
        for k in range(1, n_options + 1):
            time.sleep(0.1)
            bar.progress(k / n_options, text=f"Calculating the expected cost: {k} of {n_options} options "
                                             "(the runs and the two baselines)")
        st.session_state.cost_matrix = entered
        st.session_state.amounts_changed = False
        st.success(f"Expected cost calculated for {n_options} options. The results are below.")
    if problems:
        st.caption("Fill in all four cells with valid amounts to calculate the expected cost.")
    if st.session_state.get("cost_matrix") not in (None, entered):
        st.session_state.cost_matrix = None          # amounts changed since the last calculation
        st.session_state.amounts_changed = True
    if st.session_state.get("amounts_changed") and not st.session_state.get("cost_matrix") and not problems:
        st.info("The amounts changed. Click **Calculate expected cost** again.")

    cm = st.session_state.get("cost_matrix")
    if cm:
        n_pos, n_neg = int(y_test.sum()), int(len(y_test) - y_test.sum())
        rows = [{"option": "Baseline: inspect every pump", "TP": n_pos, "FP": n_neg, "FN": 0, "TN": 0},
                {"option": "Baseline: send no crews", "TP": 0, "FP": 0, "FN": n_pos, "TN": n_neg}]
        rows += [{"option": f"Run {r['run']}: {r['model']} ({r['setting']})",
                  "TP": r["TP"], "FP": r["FP"], "FN": r["FN"], "TN": r["TN"]}
                 for r in st.session_state.runs]
        table = pd.DataFrame(rows)
        table["expected cost ($)"] = (table.TP * cm["TP"] + table.FP * cm["FP"]
                                      + table.FN * cm["FN"] + table.TN * cm["TN"])
        table["cost per case ($)"] = table["expected cost ($)"] / len(y_test)
        table["recall (%)"] = 100 * table.TP / n_pos
        table["fewer wasted visits than inspect-every-pump (%)"] = 100 * (1 - table.FP / n_neg)
        table.loc[1, "fewer wasted visits than inspect-every-pump (%)"] = None   # sends no crews: not comparable
        table["saving vs inspect-every-pump ($)"] = table.loc[0, "expected cost ($)"] - table["expected cost ($)"]
        table = table.sort_values("expected cost ($)")

        if not st.session_state.runs:
            st.info("Train at least one model in the Model Playground to compare it with the baselines.")
        if tzs_rate > 0:                                  # optional: the same costs in Tanzanian shillings
            table["expected cost (TZS)"] = table["expected cost ($)"] * tzs_rate
        st.dataframe(table, hide_index=True, column_config={
            # Plain-language headers for the four cells; the data and downloads keep TP / FP / FN / TN.
            "TP": st.column_config.NumberColumn(tr("TP: broken, crew sent", "TP: mbovu, timu imetumwa")),
            "FP": st.column_config.NumberColumn(tr("FP: working, crew wasted", "FP: nzima, safari bure")),
            "FN": st.column_config.NumberColumn(tr("FN: broken, missed", "FN: mbovu, imekosekana")),
            "TN": st.column_config.NumberColumn(tr("TN: working, no visit", "TN: nzima, hakuna ziara")),
            "expected cost (TZS)": st.column_config.NumberColumn(format="localized"),
            "expected cost ($)": st.column_config.NumberColumn(format="%.0f"),
            "cost per case ($)": st.column_config.NumberColumn(format="%.2f"),
            "recall (%)": st.column_config.NumberColumn(format="%.1f"),
            "fewer wasted visits than inspect-every-pump (%)": st.column_config.NumberColumn(format="%.1f"),
            "saving vs inspect-every-pump ($)": st.column_config.NumberColumn(format="%.0f")})
        st.caption("Expected cost is the total over the testing data; cost per case divides it by the "
                   f"{len(y_test)} testing cases.")
        KIND_LABEL = {"Lowest-cost run": tr("Lowest-cost run", "Jaribio la gharama ndogo zaidi"),
                      "Model run": tr("Model run", "Jaribio la modeli"), "Baseline": tr("Baseline", "Msingi")}
        chart_df = table.assign(
            label=[(o.split(" (")[0] if o.startswith("Run") else o)
                   .replace("Baseline: inspect every pump", tr("Baseline: inspect every pump", "Msingi: kagua kila pampu"))
                   .replace("Baseline: send no crews", tr("Baseline: send no crews", "Msingi: usitume timu"))
                   .replace("Run ", tr("Run ", "Jaribio ")) for o in table.option],
            kind=["Baseline" if o.startswith("Baseline") else "Model run" for o in table.option],
            amount=[money(v) for v in table["expected cost ($)"]],
            per_case=[money(v, 2) for v in table["cost per case ($)"]])
        best_i = chart_df.index[chart_df.kind == "Model run"][:1]
        chart_df.loc[best_i, "kind"] = "Lowest-cost run"
        chart_df["kind"] = chart_df["kind"].map(KIND_LABEL)           # legend in the picked language
        order_y = chart_df.label.tolist()                              # lowest cost at the top
        base = alt.Chart(chart_df).encode(
            y=alt.Y("label:N", sort=order_y, title=None, axis=alt.Axis(labelLimit=260, labelColor=INK2, labelPadding=10)),
            x=alt.X("expected cost ($):Q",
                    title=tr("expected cost on the testing data ($)", "gharama inayotarajiwa kwa data ya majaribio ($)"),
                    scale=alt.Scale(nice=True, padding=10),
                    axis=alt.Axis(format="$,.0f", tickCount=6, gridColor=GRID, labelColor=INK2,
                                  titleColor=INK2, labelPadding=6)),
            tooltip=[alt.Tooltip("option:N", title=tr("option", "chaguo")),
                     alt.Tooltip("amount:N", title=tr("expected cost", "gharama inayotarajiwa")),
                     alt.Tooltip("per_case:N", title=tr("per case", "kwa kila pampu")), "TP:Q", "FP:Q", "FN:Q", "TN:Q"])
        bars = base.mark_bar(height=22, cornerRadiusEnd=4).encode(color=alt.Color(
            "kind:N", title=None, legend=alt.Legend(orient="top"),
            scale=alt.Scale(domain=[KIND_LABEL["Lowest-cost run"], KIND_LABEL["Model run"], KIND_LABEL["Baseline"]],
                            range=[TZ_GREEN_DARK, SERIES[0], OTHER])))
        pos = base.transform_filter("datum['expected cost ($)'] >= 0").mark_text(
            align="left", dx=6, color=INK2, fontSize=12).encode(text="amount:N")
        neg = base.transform_filter("datum['expected cost ($)'] < 0").mark_text(
            align="left", dx=8, color="white", fontSize=12, fontWeight="bold").encode(text="amount:N")
        zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color=AXIS).encode(x="x:Q")
        st.altair_chart((bars + pos + neg + zero).properties(width=700, height=alt.Step(44))
                        .configure_view(stroke=None).configure_axis(domain=False, tickColor=GRID))

        best = table.iloc[0]
        best_text = (f"{money(best['expected cost ($)'])} "
                     f"({money(best['cost per case ($)'], 2)} per case)").replace("$", "\\$")
        st.write(f"Lowest expected cost on the testing data: **{best['option']}**, {best_text}. "
                 "A negative expected cost is a net benefit.")
    with budget_box:   # shown at the top of this tab (the container is created above)
        st.subheader(tr("Budget view: which pumps to visit when crews cannot reach every pump",
                        "Mtazamo wa bajeti: pampu zipi zitembelewe wakati timu haziwezi kufikia kila pampu"))
        st.write("The Ministry cannot afford to inspect every pump. This view ranks the testing pumps by the "
                 "model's predicted risk and visits the top share. It compares the result with a random choice "
                 "of the same number of pumps, which stands in for the current ad hoc process. It does not use "
                 "the cost matrix (that comparison is further down this page).")
        run_proba = st.session_state.get("run_proba", {})
        budget_runs = [r for r in st.session_state.runs if r["run"] in run_proba]
        if not budget_runs:
            st.info(tr("Click **Run the team's recommended model** on the Overview tab, or train a model with "
                       "probabilities (for example the random forest) on the Model playground tab, to see the "
                       "budget view.",
                       "Bofya **Endesha modeli inayopendekezwa na timu** kwenye kichupo cha Muhtasari, au funza "
                       "modeli kwenye kichupo cha Majaribio ya modeli, ili kuona mtazamo wa bajeti."))
        else:
            labels_by_run = {r["run"]: f"Run {r['run']}: {r['model']} ({r['setting']})" for r in budget_runs}
            run_number = st.selectbox("Run used to rank the pumps", list(labels_by_run),
                                      format_func=labels_by_run.get, key="budget_run")
            shares = st.multiselect("Budget levels (share of pumps visited)", [0.10, 0.25, 0.40, 0.50, 0.75],
                                    default=[0.25, 0.40, 0.50], format_func=lambda s: f"{s:.0%}",
                                    key="budget_shares")
            PEOPLE_PER_PUMP, EXTRA_DAYS_DOWN = 150, 30
            actual = y_test.to_numpy()
            ranked = actual[np.argsort(-run_proba[run_number], kind="stable")]
            total = int(ranked.sum())
            budget_rows = []
            for share in sorted(shares):
                visits = int(share * len(ranked))
                found_model = int(ranked[:visits].sum())
                found_random = total * share
                extra = found_model - found_random
                budget_rows.append({
                    "budget (share of pumps)": f"{share:.0%}", "visits": visits,
                    "broken found: model": found_model,
                    "share of broken found: model (%)": round(100 * found_model / total, 1),
                    "broken found: random choice": round(found_random),
                    "extra broken found": round(extra),
                    "person-days of water restored": round(extra * PEOPLE_PER_PUMP * EXTRA_DAYS_DOWN)})
            if budget_rows:
                st.dataframe(pd.DataFrame(budget_rows), hide_index=True)
            st.caption(f"Testing pumps only ({len(actual):,}; {total:,} need a crew). Person-days restored = extra "
                       "broken pumps found x 150 people x 30 days (assumptions C6a and C6b). The current ad hoc "
                       "process is probably better than random, so the extra pumps found are an upper bound (B7). "
                       "The notebook also runs this view on all 48,504 pumps with out-of-fold predictions.")

            st.warning(tr("**This is a demonstration on 2011–2013 data, not a list to send crews with yet.** "
                          "Open *Limits of this list* below before using it.",
                          "**Huu ni mfano kwa data ya 2011–2013, si orodha ya kutuma timu bado.** Fungua "
                          "*Mipaka ya orodha hii* hapa chini kabla ya kuitumia."))
            with st.expander(tr("Limits of this list", "Mipaka ya orodha hii")):
                st.markdown(
                       f"1. **Only the {len(actual):,} testing pumps are ranked, not every pump.** The model learned "
                       "from the other pumps, so their risk scores would look better than they really are. The "
                       "list also leaves out the 18.3% of pumps the notebook dropped (placeholder coordinates or "
                       "missing permit, public meeting or scheme management records).  \n"
                       "2. **This is a demonstration, not a list to send crews with.** The data is from 2011–2013, "
                       "and we already know whether each of these pumps needed a crew; that is what lets us check "
                       "the ranking. For real use, the Ministry must retrain the model on all pumps and score "
                       "current pump records (Phase 2, item D18 in DECISIONS_AND_ASSUMPTIONS.md).")
            order_idx = np.argsort(-run_proba[run_number], kind="stable")
            if len(X) != len(raw):
                st.info("The priority list needs every row of the file, so it only shows when the Data "
                        "preparation tab keeps all rows "
                        "(no rows removed for duplicates, missing values or outliers).")
            else:
                info_cols = [c for c in ["id", "region", "lga"] if c in raw.columns]
                priority = raw.loc[X_test.index[order_idx], info_cols].reset_index(drop=True)
                priority.insert(0, "visit order", np.arange(1, len(priority) + 1))
                priority["risk score (P needs crew)"] = np.round(run_proba[run_number][order_idx], 3)
                priority[f"actually {positive}?"] = np.where(actual[order_idx] == 1, "yes", "no")

                # The crew planner: three steps for a manager. It filters the list; nothing is removed.
                st.markdown(tr("### Plan your crew visits in 3 steps", "### Panga ziara za timu kwa hatua 3"))
                p1, p2 = st.columns(2)
                ALL_REGIONS = tr("All regions", "Mikoa yote")
                region_options = [ALL_REGIONS] + (sorted(priority["region"].astype(str).unique())
                                                  if "region" in priority.columns else [])
                plan_region = p1.selectbox(tr("Step 1. Choose your region", "Hatua 1. Chagua mkoa wako"),
                                           region_options, key="plan_region")
                plan = priority if plan_region == ALL_REGIONS else priority[priority["region"].astype(str) == plan_region]
                plan_n = p2.number_input(
                    tr("Step 2. How many pumps can your crews visit?", "Hatua 2. Timu zako zinaweza kutembelea pampu ngapi?"),
                    min_value=1, max_value=max(len(plan), 1), value=max(1, min(len(plan), int(0.4 * len(plan)))),
                    step=10, key=f"plan_n_{plan_region}")
                plan_top = plan.head(int(plan_n)).rename(columns={
                    "visit order": tr("Visit order (all regions)", "Mpangilio wa ziara (mikoa yote)"),
                    "id": tr("Pump id", "Namba ya pampu"), "region": tr("Region", "Mkoa"),
                    "lga": tr("District (LGA)", "Wilaya (LGA)"),
                    "risk score (P needs crew)": tr("Chance it needs a crew", "Uwezekano wa kuhitaji timu"),
                    f"actually {positive}?": tr("Check: really needed a crew?", "Hakiki: kweli ilihitaji timu?")})
                found_plan = int((plan.head(int(plan_n))[f"actually {positive}?"] == "yes").sum())
                total_plan = max(int((plan[f"actually {positive}?"] == "yes").sum()), 1)
                m1, m2 = st.columns(2)
                m1.metric(tr("Pumps to visit", "Pampu za kutembelea"), f"{int(plan_n):,} / {len(plan):,}")
                m2.metric(tr("Broken pumps this finds", "Pampu mbovu zinazogunduliwa"),
                          f"{found_plan:,} ({found_plan / total_plan:.0%})",
                          help=tr("Share of all broken testing pumps in this region that the visit list reaches.",
                                  "Sehemu ya pampu mbovu zote za majaribio katika mkoa huu zinazofikiwa."))
                st.dataframe(plan_top, hide_index=True, height=min(400, fit(len(plan_top))),
                             column_config={tr("Chance it needs a crew", "Uwezekano wa kuhitaji timu"):
                                            st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1)})
                st.download_button(tr("Step 3. Download this visit list (CSV)", "Hatua 3. Pakua orodha hii ya ziara (CSV)"),
                                   plan_top.to_csv(index=False), type="primary",
                                   file_name=f"visit_list_{plan_region.replace(' ', '_')}.csv", mime="text/csv")

                with st.expander(tr("Full priority list (all testing pumps, original column names)",
                                    "Orodha kamili ya vipaumbele (pampu zote za majaribio)")):
                    st.dataframe(priority, hide_index=True, height=400)
                    st.download_button("Download the priority list as CSV", priority.to_csv(index=False),
                                       file_name="priority_list.csv", mime="text/csv")

            # Planning is done per region, so summarise the top of the list by region.
            if len(X) == len(raw) and "region" in priority.columns:
                with st.expander(tr("Crew visits by region", "Ziara za timu kwa mkoa")):
                    region_share = st.select_slider(
                        tr("Budget (share of the testing pumps visited)",
                           "Bajeti (sehemu ya pampu za majaribio zinazotembelewa)"),
                        [0.10, 0.25, 0.40, 0.50, 0.75], value=0.40, format_func=lambda s: f"{s:.0%}",
                        key="region_budget")
                    top = priority.head(int(region_share * len(priority)))
                    found_col = f"actually {positive}?"
                    by_region = (top.groupby("region")
                                 .agg(**{"crew visits": ("visit order", "size"),
                                         "broken pumps found": (found_col, lambda s: int((s == "yes").sum()))})
                                 .sort_values("crew visits", ascending=False))
                    by_region["share of visits (%)"] = (100 * by_region["crew visits"] / len(top)).round(1)
                    st.dataframe(by_region, height=min(400, fit(len(by_region))))
                    st.caption(tr(f"If crews visit the {len(top):,} highest-risk testing pumps, this is how the "
                                  "visits split over the regions. Use it to plan crews and budgets per region.",
                                  f"Timu zikitembelea pampu {len(top):,} zenye hatari kubwa zaidi, hivi ndivyo "
                                  "ziara zinavyogawanyika kwa mikoa. Tumia jedwali hili kupanga timu na bajeti "
                                  "kwa kila mkoa."))
                    st.download_button(tr("Download the visits by region as CSV", "Pakua ziara kwa mkoa (CSV)"),
                                       by_region.to_csv(), file_name="visits_by_region.csv", mime="text/csv")


# ---------------------------------------------------------------- Management insights
# Plain patterns in the 2011-2013 records that managers can act on. They describe the data; they are not
# model results and not proof of cause. installer and funder come from the raw file by pump id: they are
# not used by the model (decision D13), only described here.
RAW_FILE = os.path.join(HERE, "..", "data", "raw", "WaterPumps.csv")
MIN_PUMPS = 300                       # groups with fewer pumps are hidden: their shares are not reliable
NOT_A_GROUP = {"other", "unknown", "nan", "none", "0", "-"}
PAY_SW = {"never pay": "hawalipi kamwe", "annually": "kila mwaka", "per bucket": "kwa ndoo",
          "monthly": "kila mwezi", "on failure": "pampu ikiharibika", "other": "nyingine", "unknown": "haijulikani"}


@st.cache_data
def read_installers(path):
    """installer and funder by pump id, with names in capitals so spelling differences in case merge."""
    if not os.path.exists(path):
        return None
    out = pd.read_csv(path, usecols=lambda c: c in ("id", "installer", "funder"))
    for c in ("installer", "funder"):
        if c in out.columns:
            out[c] = out[c].astype(str).str.strip().str.upper()
    return out


def rate_by(groups, needs, minimum=MIN_PUMPS):
    """Share of pumps that need a crew per group, for groups with at least `minimum` pumps, lowest first."""
    g = needs.groupby(groups, observed=True).agg(share="mean", pumps="size")
    g.index = g.index.astype(str)
    return g[g["pumps"] >= minimum].sort_values("share")


# Colours for the interactive charts, chosen separately for Streamlit's light and dark backgrounds.
# Checked: bar contrast 5.1:1 (light) and 6.2:1 (dark), text 16:1 or more, and each map ramp gets
# steadily darker (light mode) or lighter (dark mode), so a deeper colour always means more broken pumps.
VIZ = {"light": {"bar": "#0072BC", "text": "#0b0b0b", "muted": "#52514e", "surface": "#ffffff",
                 "ramp": ["#e3f0fa", "#0072BC", "#062f52"]},
       "dark": {"bar": "#3A9BDC", "text": "#f0efec", "muted": "#c3c2b7", "surface": "#0e1117",
                "ramp": ["#14324a", "#2f8fd6", "#d6ecfc"]}}


def viz_colors():
    """The chart colours for the viewer's theme (light unless Streamlit reports dark)."""
    try:
        return VIZ["dark" if st.context.theme.type == "dark" else "light"]
    except Exception:
        return VIZ["light"]


def plot_rates(rates, overall, title, overall_text=None, ordered=False):
    """Interactive bars: share that needs a crew per group. Hover any bar for its numbers; only the highest
    and lowest bars carry a label; the dashed line is the all-pumps share; a table view sits below.
    ordered=True keeps the groups in the given order (age or altitude bands) instead of sorting by share."""
    v = viz_colors()
    share_t, pumps_t = tr("share that needs a crew", "sehemu inayohitaji timu"), tr("pumps", "pampu")
    df = rates[["share", "pumps"]].rename_axis("group").reset_index()
    order = df["group"].tolist() if ordered else df["group"].tolist()[::-1]   # else: highest share at the top
    y = alt.Y("group:N", sort=order, title=None, axis=alt.Axis(labelLimit=260))
    x = alt.X("share:Q", title=share_t, scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", tickCount=5))
    tips = [alt.Tooltip("share:Q", title=share_t, format=".0%"), alt.Tooltip("group:N", title=tr("group", "kundi")),
            alt.Tooltip("pumps:Q", title=pumps_t, format=",")]
    bars = alt.Chart(df).mark_bar(size=16, cornerRadiusEnd=4, color=v["bar"]).encode(y=y, x=x, tooltip=tips)
    ends = alt.Chart(df.loc[[df["share"].idxmin(), df["share"].idxmax()]].drop_duplicates()).encode(
        y=y, x=x, text=alt.Text("share:Q", format=".0%"))
    halo = ends.mark_text(align="left", dx=5, fontSize=12, stroke=v["surface"], strokeWidth=4)  # keeps the label
    label = ends.mark_text(align="left", dx=5, fontSize=12, color=v["text"])                    # readable over the line
    overall_text = overall_text or tr(f"all pumps: {overall:.0%}", f"pampu zote: {overall:.0%}")
    rule = alt.Chart(pd.DataFrame({"x": [overall], "label": [overall_text]})).mark_rule(
        color=v["muted"], strokeDash=[4, 3], strokeWidth=1.5).encode(x="x:Q", tooltip=alt.Tooltip("label:N", title=" "))
    st.altair_chart(alt.layer(bars, rule, halo, label).properties(title=title, height=alt.Step(24)))
    st.caption(tr(f"Dashed line = {overall_text}. Hover over a bar for its numbers.",
                  f"Mstari wa vistari = {overall_text}. Weka kipanya juu ya mstari kuona takwimu zake."))
    with st.expander(tr("Show as a table", "Onyesha kama jedwali")):
        st.dataframe(df.sort_values("share", ascending=False).rename(
            columns={"group": tr("group", "kundi"), "share": share_t, "pumps": pumps_t}), hide_index=True,
            column_config={share_t: st.column_config.NumberColumn(format="percent")})


with tab_insights:
    st.subheader(tr("Management insights: which pumps break most, and what to do about it",
                    "Maarifa ya usimamizi: pampu zipi zinaharibika zaidi, na nini cha kufanya"))
    ins = raw.copy()
    if upload is None:                                        # installer and funder exist only for the team's file
        makers = read_installers(RAW_FILE)
        if makers is not None and "id" in ins.columns:
            ins = ins.merge(makers, on="id", how="left")
    needs_all = (ins[target].astype(str) == str(positive)).astype(int)
    overall_all = needs_all.mean()
    yrs, ppl = tr("years", "miaka"), tr("people", "watu")

    # Each factor: (title, grouping of the pumps, what a manager can do). Built only when the column exists.
    FACTORS = {}
    if "pump_age" in ins.columns:
        FACTORS["age"] = (tr("Pump age", "Umri wa pampu"), pd.cut(
            ins["pump_age"], [-1, 5, 10, 20, 30, 200],
            labels=[f"0–5 {yrs}", f"6–10 {yrs}", f"11–20 {yrs}", f"21–30 {yrs}", tr("over 30 years", "zaidi ya miaka 30")]),
            tr("Budget for rehabilitation or replacement of pumps older than 20 years, and service them "
               "before they fail.",
               "Tenga bajeti ya ukarabati au kubadilisha pampu zenye umri zaidi ya miaka 20, na zihudumiwe "
               "kabla hazijaharibika."))
    if "payment_type" in ins.columns:
        FACTORS["payment"] = (tr("How communities pay for water", "Jinsi jamii zinavyolipia maji"),
            ins["payment_type"].astype(str).map(lambda v: PAY_SW.get(v, v) if LANG == "sw" else v),
            tr("Support water-fee or savings schemes run by water committees, so there is money for repairs "
               "when a pump fails.",
               "Saidia mifumo ya ada ya maji au akiba inayoendeshwa na kamati za maji, ili kuwe na fedha za "
               "matengenezo pampu ikiharibika."))
    if "extraction_type_group" in ins.columns:
        FACTORS["type"] = (tr("Pump type", "Aina ya pampu"), ins["extraction_type_group"].astype(str),
            tr("When buying new pumps, prefer the types that break least here, and keep spare parts in stock "
               "for the types that break most.",
               "Mnaponunua pampu mpya, chagueni aina zinazoharibika kidogo hapa, na wekeni vipuri vya aina "
               "zinazoharibika zaidi."))
    if "installer" in ins.columns:
        top_installers = ins["installer"].value_counts().drop(labels=list(NOT_A_GROUP), errors="ignore").head(12).index
        FACTORS["installer"] = (tr("Who installed the pump (12 largest installers)", "Aliyejenga pampu (wajenzi 12 wakubwa)"),
            ins["installer"].where(ins["installer"].isin(top_installers)),
            tr("Review contracts and installation quality of installers with high shares. Names are typed "
               "inconsistently in the data, so treat this as a reason to look closer, not a verdict.",
               "Kagueni mikataba na ubora wa ujenzi wa wajenzi wenye viwango vya juu. Majina yameandikwa kwa "
               "njia tofauti kwenye data, kwa hivyo hii ni sababu ya kuchunguza zaidi, si hukumu."))
    if "gps_height" in ins.columns:
        FACTORS["altitude"] = (tr("Altitude (mountain or lowland)", "Mwinuko (milimani au tambarare)"), pd.cut(
            ins["gps_height"], [-100, 500, 1000, 1500, 4000],
            labels=[tr("below 500 m (lowland)", "chini ya m 500 (tambarare)"), "500–1,000 m", "1,000–1,500 m",
                    tr("above 1,500 m (highland)", "zaidi ya m 1,500 (nyanda za juu)")]),
            tr("Plan crew rounds by the high-share areas in the data and on the map below, not by the "
               "assumption that mountain pumps fail first.",
               "Pangeni ziara za timu kwa maeneo yenye viwango vya juu kwenye data na ramani hapa chini, si kwa "
               "dhana kwamba pampu za milimani huharibika kwanza."))
    if "population" in ins.columns:
        FACTORS["population"] = (tr("People served by the pump", "Watu wanaohudumiwa na pampu"), pd.cut(
            ins["population"], [0, 50, 150, 300, 1000, 1e7],
            labels=[f"1–50 {ppl}", f"51–150 {ppl}", f"151–300 {ppl}", f"301–1,000 {ppl}",
                    tr("over 1,000 people", "zaidi ya watu 1,000")]),
            tr("Check busy pumps more often, but use pump age and payment as the stronger warning signs.",
               "Kagueni pampu zenye watumiaji wengi mara kwa mara, lakini tumieni umri wa pampu na malipo kama "
               "ishara kuu za tahadhari."))
    EXTRA = {"management": tr("Who manages the pump", "Anayesimamia pampu"),
             "source": tr("Water source", "Chanzo cha maji"), "basin": tr("River basin", "Bonde la mto"),
             "waterpoint_type": tr("Water point type", "Aina ya kituo cha maji"), "region": tr("Region", "Mkoa"),
             "funder": tr("Who paid for the pump (12 largest funders)", "Aliyefadhili pampu (wafadhili 12 wakubwa)")}

    # Takeaway cards: the highest and the lowest group of each factor, in one sentence each.
    st.markdown(tr("**Key takeaways** (share of pumps that need a repair crew)",
                   "**Mambo makuu** (sehemu ya pampu zinazohitaji timu ya matengenezo)"))
    TAKEAWAYS = []
    cards = st.columns(2)
    for i, (key, (title, groups, action)) in enumerate(FACTORS.items()):
        rates = rate_by(groups, needs_all)
        rates = rates[~rates.index.str.lower().isin(NOT_A_GROUP | {"nyingine", "haijulikani"})]
        if len(rates) < 2:
            continue
        lo, hi = rates.index[0], rates.index[-1]
        lo_s, hi_s = rates["share"].iloc[0], rates["share"].iloc[-1]
        sentence = tr(f"**{hi}**: {hi_s:.0%} need a crew, against **{lo}**: {lo_s:.0%}.",
                      f"**{hi}**: {hi_s:.0%} zinahitaji timu, dhidi ya **{lo}**: {lo_s:.0%}.")
        TAKEAWAYS.append((title, sentence, action))
        with cards[i % 2].container(border=True):
            st.markdown(f"**{title}**")
            st.markdown(sentence)
            st.caption(tr("What to do: ", "Cha kufanya: ") + action)

    # Explore one factor at a time, so the page stays short.
    st.markdown(tr("**Look closer at one factor**", "**Angalia kipengele kimoja kwa undani**"))
    MAP = tr("Map: where are the hotspots?", "Ramani: maeneo hatari yako wapi?")
    options = [MAP] if {"longitude", "latitude"} <= set(ins.columns) else []
    options += [FACTORS[k][0] for k in FACTORS] + [v for k, v in EXTRA.items() if k in ins.columns]
    pick = st.selectbox(tr("Factor", "Kipengele"), options, key="insight_pick")
    if pick == MAP:
        # A grid map: each square is about 45 x 45 km and shows the share of its pumps that need a crew.
        v, CELL = viz_colors(), 0.4
        share_t, pumps_t = tr("share that needs a crew", "sehemu inayohitaji timu"), tr("pumps", "pampu")
        has_region = "region" in ins.columns
        geo = ins[["longitude", "latitude"] + (["region"] if has_region else [])].assign(need=needs_all)
        geo = geo.dropna(subset=["longitude", "latitude"])
        geo["gx"] = np.floor(geo["longitude"] / CELL) * CELL
        geo["gy"] = np.floor(geo["latitude"] / CELL) * CELL
        agg = {"share": ("need", "mean"), "pumps": ("need", "size")}
        if has_region:
            agg["region"] = ("region", lambda s: s.mode().iat[0])
        cells = geo.groupby(["gx", "gy"]).agg(**agg).reset_index()
        cells = cells[cells["pumps"] >= 15].assign(gx2=lambda d: d.gx + CELL, gy2=lambda d: d.gy + CELL)
        lon = [cells["gx"].min(), cells["gx2"].max()]
        lat = [cells["gy"].min(), cells["gy2"].max()]
        x = alt.X("gx:Q", scale=alt.Scale(domain=lon, nice=False), title=tr("longitude", "longitudo"),
                  axis=alt.Axis(grid=False))
        y = alt.Y("gy:Q", scale=alt.Scale(domain=lat, nice=False), title=tr("latitude", "latitudo"),
                  axis=alt.Axis(grid=False))
        tips = [alt.Tooltip("share:Q", title=share_t, format=".0%"), alt.Tooltip("pumps:Q", title=pumps_t, format=",")]
        if has_region:
            tips.insert(1, alt.Tooltip("region:N", title=tr("region", "mkoa")))
        squares = alt.Chart(cells).mark_rect(stroke=v["surface"], strokeWidth=1).encode(
            x=x, x2="gx2", y=y, y2="gy2", tooltip=tips,
            color=alt.Color("share:Q", title=share_t, scale=alt.Scale(domain=[0, 1], range=v["ramp"]),
                            legend=alt.Legend(format="%", orient="right", gradientLength=220)))
        layers = [squares]
        if has_region:                                           # region names at the middle of their pumps
            names = (ins.groupby("region")[["longitude", "latitude"]].median()
                     .assign(pumps=ins.groupby("region").size()).sort_values("pumps", ascending=False).reset_index())
            placed = []                       # move a name down until it no longer overlaps a name already placed
            for i, row in names.iterrows():
                lon_i, lat_i = row["longitude"], row["latitude"]
                while any(abs(lon_i - a) < 0.14 * (len(row["region"]) + len(b)) / 2 + 0.3 and abs(lat_i - c) < 0.35
                          for a, c, b in placed):
                    lat_i -= 0.35
                names.loc[i, "latitude"] = lat_i
                placed.append((lon_i, lat_i, row["region"]))
            text = alt.Chart(names).encode(x=alt.X("longitude:Q", scale=alt.Scale(domain=lon, nice=False)),
                                           y=alt.Y("latitude:Q", scale=alt.Scale(domain=lat, nice=False)),
                                           text="region:N")
            layers += [text.mark_text(fontSize=10, fontWeight="bold", stroke=v["surface"], strokeWidth=3,
                                      strokeOpacity=0.85),                       # a halo so names stay readable
                       text.mark_text(fontSize=10, fontWeight="bold", color=v["text"])]
        height = 460
        width = int(height * (lon[1] - lon[0]) / (lat[1] - lat[0]))
        st.altair_chart(alt.layer(*layers).properties(
            width=width, height=height,
            title=tr("Share of pumps that need a crew, by area (deeper colour = more broken pumps)",
                     "Sehemu ya pampu zinazohitaji timu, kwa eneo (rangi nzito = pampu mbovu zaidi)")),
            use_container_width=False)
        st.caption(tr("Each square is about 45 × 45 km and holds at least 15 pumps; empty areas have too few pumps "
                      "in the data. Hover over a square for its numbers.",
                      "Kila mraba ni takriban km 45 × 45 na una angalau pampu 15; maeneo matupu yana pampu chache "
                      "kwenye data. Weka kipanya juu ya mraba kuona takwimu zake."))
        if has_region:
            with st.expander(tr("Show as a table (by region)", "Onyesha kama jedwali (kwa mkoa)")):
                by_r = rate_by(ins["region"].astype(str), needs_all, minimum=1).sort_values("share", ascending=False)
                st.dataframe(by_r.rename(columns={"share": share_t, "pumps": pumps_t}),
                             column_config={share_t: st.column_config.NumberColumn(format="percent")})
    else:
        key = next((k for k in FACTORS if FACTORS[k][0] == pick), None)
        if key:
            groups = FACTORS[key][1]
        else:
            col = next(k for k, v in EXTRA.items() if v == pick)
            groups = ins[col].astype(str)
            if col == "funder":
                top_funders = ins["funder"].value_counts().drop(labels=list(NOT_A_GROUP), errors="ignore").head(12).index
                groups = ins["funder"].where(ins["funder"].isin(top_funders))
        rates = rate_by(groups, needs_all, minimum=MIN_PUMPS if pick != EXTRA.get("region") else 1)
        ordered = isinstance(groups.dtype, pd.CategoricalDtype)       # age, altitude, people: keep band order
        if ordered:
            rates = rates.reindex([str(c) for c in groups.cat.categories if str(c) in rates.index])
        if rates.empty:
            st.info(tr("No group has enough pumps to show.", "Hakuna kundi lenye pampu za kutosha kuonyesha."))
        else:
            plot_rates(rates, overall_all, tr(f"Share of pumps that need a crew, by {pick.lower()}",
                                              f"Sehemu ya pampu zinazohitaji timu, kwa {pick.lower()}"),
                       ordered=ordered)
            if key:
                st.caption(tr("What to do: ", "Cha kufanya: ") + FACTORS[key][2])
    st.caption(tr(f"Based on {len(ins):,} pumps recorded in 2011–2013. Groups with fewer than {MIN_PUMPS} pumps "
                  "are hidden. These are patterns, not proof of cause: for example, old pumps are also more often "
                  "in villages that never pay. Altitude, age and population are missing for about a third of "
                  "the pumps.",
                  f"Kulingana na pampu {len(ins):,} zilizorekodiwa 2011–2013. Makundi yenye pampu chini ya "
                  f"{MIN_PUMPS} yamefichwa. Haya ni mwelekeo, si uthibitisho wa chanzo: kwa mfano, pampu za zamani "
                  "pia mara nyingi ziko katika vijiji visivyolipa. Mwinuko, umri na idadi ya watu havijulikani kwa "
                  "karibu theluthi moja ya pampu."))

# ---------------------------------------------------------------- 0. Overview (shown as the first tab)
# This block runs last because it uses the prepared data and the runs from the other tabs,
# but st.tabs above shows it first. The key findings are the team's results from README.md.

with tab_overview:
    st.subheader(tr("Overview: where should repair crews go first?",
                    "Muhtasari: timu za matengenezo ziende wapi kwanza?"))
    st.write(tr(
        "Many rural water points in Tanzania are broken, and crews do not know in advance which ones. "
        "This dashboard uses a model to give each water point a **risk score**: the chance that it needs a "
        "repair crew. Visiting the highest-risk pumps first finds far more broken pumps for the same budget.",
        "Vituo vingi vya maji vijijini Tanzania ni vibovu, na timu hazijui mapema ni vipi. Dashibodi hii "
        "inatumia modeli kumpa kila kituo cha maji **alama ya hatari**: uwezekano kwamba kinahitaji timu ya "
        "matengenezo. Kutembelea pampu zenye hatari kubwa kwanza kunagundua pampu mbovu nyingi zaidi kwa "
        "bajeti ileile."))

    st.markdown(tr("**Key findings from the team's analysis**", "**Matokeo makuu ya uchambuzi wa timu**"))
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(tr("Water points need a crew", "Vituo vinavyohitaji timu"), "≈ 45%",
              help=tr("Share of recorded water points (2011–2013) that are broken or need repair.",
                      "Sehemu ya vituo vilivyorekodiwa (2011–2013) ambavyo ni vibovu au vinahitaji matengenezo."))
    k2.metric(tr("Broken pumps found", "Pampu mbovu zinazogunduliwa"), "94.75%",
              help=tr("When crews visit every pump with a risk score of 25% or more.",
                      "Timu zikitembelea kila pampu yenye alama ya hatari ya 25% au zaidi."))
    k3.metric(tr("Fewer wasted visits", "Ziara chache zisizo na faida"), "53%",
              help=tr("Compared with inspecting every pump.", "Ukilinganisha na kukagua kila pampu."))
    k4.metric(tr("Found with a 40% budget", "Zinazogunduliwa kwa bajeti ya 40%"), "75%",
              delta=tr("+35 points vs. random (40%)", "+35 dhidi ya bahati nasibu (40%)"),
              help=tr("If crews can visit only 40% of pumps: the risk ranking finds 75% of broken pumps, "
                      "a random choice (stand-in for today's ad hoc process) finds 40%.",
                      "Timu zikiweza kutembelea 40% tu ya pampu: mpangilio wa hatari unagundua 75% ya pampu "
                      "mbovu, chaguo la bahati nasibu linagundua 40%."))
    st.caption(tr("Source: the team's random forest (macro F1 0.82, AUC 0.91) on the held-out test pumps; "
                  "see README.md and reports/EVALUATION_DECISIONS.md. Expected costs are 9.3% lower than "
                  "inspecting every pump.",
                  "Chanzo: modeli ya timu (random forest; macro F1 0.82, AUC 0.91) kwenye pampu za majaribio; "
                  "angalia README.md na reports/EVALUATION_DECISIONS.md. Gharama zinazotarajiwa ni 9.3% chini "
                  "kuliko kukagua kila pampu."))
    st.success(tr(
        "**Recommendation:** send repair crews to the highest-risk water points first. Where the budget "
        "allows, visit every pump with a risk score of 25% or higher.",
        "**Pendekezo:** peleka timu za matengenezo kwanza kwenye vituo vya maji vyenye hatari kubwa zaidi. "
        "Bajeti ikiruhusu, tembelea kila pampu yenye alama ya hatari ya 25% au zaidi."))

    # Live results: one click trains the team's model with its notebook settings and adds it as a run.
    st.markdown(tr("**Check it yourself on this data**", "**Hakiki mwenyewe kwa data hii**"))
    run_proba = st.session_state.get("run_proba", {})
    proba_runs = [r for r in st.session_state.runs if r["run"] in run_proba]
    if not proba_runs and st.button(tr("Run the team's recommended model", "Endesha modeli inayopendekezwa na timu"),
                                    type="primary", key="quick_run"):
        with st.spinner(tr("Training the random forest (this can take a minute)...",
                           "Inafunza modeli (inaweza kuchukua dakika moja)...")):
            model, setting_text = team_model()
            record_run(model, TEAM_MODEL, setting_text, TEAM_THRESHOLD)
        st.rerun()
    if not proba_runs:
        st.caption(tr("This trains the team's random forest on the prepared data and adds it as a run. The "
                      "Which pumps to visit tab then shows the priority list and the budget view.",
                      "Hii inafunza modeli ya timu kwenye data iliyoandaliwa na kuiongeza kama jaribio. Kichupo "
                      "cha Pampu za kutembelea kisha kinaonyesha orodha ya vipaumbele na mtazamo wa bajeti."))
    else:
        latest = proba_runs[-1]
        proba_now, actual_now = run_proba[latest["run"]], y_test.to_numpy()
        total_now = max(int(actual_now.sum()), 1)
        ranked_now = actual_now[np.argsort(-proba_now, kind="stable")]
        visits_40 = int(0.40 * len(ranked_now))
        found_40 = ranked_now[:visits_40].sum() / total_now
        flagged = proba_now >= TEAM_THRESHOLD
        st.write(tr(f"Results of **run {latest['run']}: {latest['model']}** on the {len(actual_now):,} testing pumps:",
                    f"Matokeo ya **jaribio {latest['run']}: {latest['model']}** kwenye pampu "
                    f"{len(actual_now):,} za majaribio:"))
        l1, l2, l3 = st.columns(3)
        l1.metric(tr("Found with a 40% budget", "Zinazogunduliwa kwa bajeti ya 40%"), f"{found_40:.0%}",
                  delta=tr(f"{100 * (found_40 - 0.40):+.0f} points vs. random",
                           f"{100 * (found_40 - 0.40):+.0f} dhidi ya bahati nasibu"))
        l2.metric(tr("Pumps with risk ≥ 25%", "Pampu zenye hatari ≥ 25%"), f"{flagged.mean():.0%}",
                  help=tr("Share of testing pumps a crew would visit under the recommendation.",
                          "Sehemu ya pampu ambazo timu ingetembelea kwa pendekezo hili."))
        l3.metric(tr("Broken pumps found at risk ≥ 25%", "Pampu mbovu zinazogunduliwa (hatari ≥ 25%)"),
                  f"{(flagged & (actual_now == 1)).sum() / total_now:.0%}")
        st.caption(tr("Open the **Which pumps to visit** tab for the priority list and the visits by region.",
                      "Fungua kichupo cha **Pampu za kutembelea** kuona orodha ya vipaumbele na ziara kwa mkoa."))

    # Where are the broken pumps? Share needing a crew per region, from the prepared data file.
    if "region" in raw.columns:
        st.markdown(tr("**Where are the pumps that need a crew?**", "**Pampu zinazohitaji timu ziko wapi?**"))
        needs = raw[target].astype(str) == str(positive)
        by_reg = (needs.groupby(raw["region"].astype(str))
                  .agg(share="mean", pumps="size", need="sum").sort_values("share"))
        overall_share = needs.mean()
        plot_rates(by_reg, overall_share,
                   tr(f"Share of water points that need a crew ({positive}), by region",
                      f"Sehemu ya vituo vya maji vinavyohitaji timu ({cls(positive)}), kwa mkoa"),
                   overall_text=tr(f"all of Tanzania: {overall_share:.0%}", f"Tanzania yote: {overall_share:.0%}"))
        pick_region = st.selectbox(tr("Look up one region", "Tafuta mkoa mmoja"), sorted(by_reg.index),
                                   key="overview_region")
        r1, r2, r3 = st.columns(3)
        r1.metric(tr("Water points in the data", "Vituo vya maji kwenye data"),
                  f"{int(by_reg.loc[pick_region, 'pumps']):,}")
        r2.metric(tr("Need a crew", "Vinahitaji timu"), f"{int(by_reg.loc[pick_region, 'need']):,}")
        r3.metric(tr("Share that need a crew", "Sehemu inayohitaji timu"),
                  f"{by_reg.loc[pick_region, 'share']:.0%}",
                  delta=tr(f"{100 * (by_reg.loc[pick_region, 'share'] - overall_share):+.0f} points vs. national",
                           f"{100 * (by_reg.loc[pick_region, 'share'] - overall_share):+.0f} dhidi ya kitaifa"),
                  delta_color="inverse")
        st.caption(tr("Counts use the prepared data file (2011–2013 records), not live data.",
                      "Takwimu zinatumia faili la data iliyoandaliwa (rekodi za 2011–2013), si data ya sasa."))

    with st.expander(tr("Words used in this dashboard, in plain language", "Maneno yaliyotumika, kwa lugha rahisi")):
        st.markdown(tr(
            "- **Risk score**: the model's estimate of the chance that a pump needs a repair crew (0–100%).\n"
            "- **Needs crew**: the pump is broken or needs repair. **Functional**: the pump works.\n"
            "- **Recall**: of all broken pumps, the share the model finds.\n"
            "- **Precision**: of the pumps crews are sent to, the share that really are broken.\n"
            "- **F1 / macro F1**: one score that balances recall and precision (1 = perfect).\n"
            "- **Threshold**: the risk score above which a crew is sent (team choice: 25%).\n"
            "- **Budget level**: the share of pumps crews can visit.\n"
            "- **Testing pumps**: pumps the model did not learn from, used to check it honestly.",
            "- **Alama ya hatari**: makadirio ya modeli ya uwezekano kwamba pampu inahitaji timu (0–100%).\n"
            "- **Inahitaji timu**: pampu ni mbovu au inahitaji matengenezo. **Inafanya kazi**: pampu ni nzima.\n"
            "- **Recall**: kati ya pampu zote mbovu, sehemu ambayo modeli inagundua.\n"
            "- **Precision**: kati ya pampu ambazo timu zinatumwa, sehemu ambayo kweli ni mbovu.\n"
            "- **F1 / macro F1**: alama moja inayosawazisha recall na precision (1 = kamili).\n"
            "- **Kizingiti**: alama ya hatari ambayo juu yake timu inatumwa (chaguo la timu: 25%).\n"
            "- **Kiwango cha bajeti**: sehemu ya pampu ambazo timu zinaweza kutembelea.\n"
            "- **Pampu za majaribio**: pampu ambazo modeli haikujifunza kutoka kwazo, zinazotumika kuikagua."))

    # A one-page summary to take into a meeting: the recommendation, the key numbers and the takeaways.
    summary = [f"# {TITLE}", "", NOTE, "",
               "## " + tr("Recommendation", "Pendekezo"),
               tr("Send repair crews to the highest-risk water points first. Where the budget allows, visit every "
                  "pump with a risk score of 25% or higher.",
                  "Peleka timu za matengenezo kwanza kwenye vituo vya maji vyenye hatari kubwa zaidi. Bajeti "
                  "ikiruhusu, tembelea kila pampu yenye alama ya hatari ya 25% au zaidi."), "",
               "## " + tr("Key numbers", "Takwimu kuu"),
               tr("- About 45% of recorded water points need a repair crew.",
                  "- Karibu 45% ya vituo vya maji vilivyorekodiwa vinahitaji timu ya matengenezo."),
               tr("- Visiting every pump with risk 25% or more finds 94.75% of broken pumps, with 53% fewer wasted "
                  "visits than inspecting every pump.",
                  "- Kutembelea kila pampu yenye hatari ya 25% au zaidi kunagundua 94.75% ya pampu mbovu, na ziara "
                  "53% chache zisizo na faida kuliko kukagua kila pampu."),
               tr("- With a budget for 40% of pumps, the risk ranking finds 75% of broken pumps (random choice: 40%).",
                  "- Kwa bajeti ya 40% ya pampu, mpangilio wa hatari unagundua 75% ya pampu mbovu (bahati nasibu: 40%)."),
               "", "## " + tr("Management takeaways", "Mambo makuu ya usimamizi")]
    for title, sentence, action in TAKEAWAYS:
        summary += [f"- **{title}**: {sentence} {tr('What to do', 'Cha kufanya')}: {action}"]
    summary += ["", tr("Patterns in 2011–2013 records, not proof of cause. Source: COMM 4259 Team 5 dashboard.",
                       "Mwelekeo katika rekodi za 2011–2013, si uthibitisho wa chanzo. Chanzo: dashibodi ya Timu 5.")]
    st.download_button(tr("Download a one-page summary for meetings", "Pakua muhtasari wa ukurasa mmoja kwa mikutano"),
                       "\n".join(summary), file_name=tr("water_pumps_summary.md", "muhtasari_pampu_za_maji.md"),
                       mime="text/markdown", type="primary", key="summary_download")
