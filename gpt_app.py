
import streamlit as st
import pandas as pd
import actions as a
import admin
import admin_login_page as alp
import html
from datetime import datetime

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------
st.set_page_config(
    page_title="Venkateshwara Tea Shop",
    page_icon="☕",
    layout="wide"
)

# -----------------------------------
# SHOP CONFIGURATION
# -----------------------------------
SHOP_NAME = "Venkateshwara Tea Shop"
SHOP_LAT = 12.547650
SHOP_LON = 78.336412

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# -----------------------------------
# HELPER FUNCTIONS
# -----------------------------------
def get_availability_counts(*dataframes):
    """Calculate available and unavailable counts."""

    available = 0
    unavailable = 0

    for df in dataframes:
        if df is None or df.empty:
            continue

        status_col = next(
            (c for c in df.columns if str(c).strip().lower() == "status"),
            None
        )

        if status_col is None:
            continue

        values = df[status_col].astype(str).str.strip().str.lower()

        available += int(values.isin(["available", "yes", "in stock"]).sum())
        unavailable += int(
            values.isin(["not-available", "not available", "unavailable", "no", "out of stock"]).sum()
        )

    return available, unavailable


# -----------------------------------
# CUSTOM CSS
# -----------------------------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Playfair+Display:wght@400;600;700&family=Poppins:wght@400;500;600;700&display=swap');

:root {
    --deep-green: #123f24;
    --shop-green: #286b32;
    --light-green: #dff3d3;
    --yellow: #e6d95a;
    --bright-yellow: #fff000;
    --cream: #f5f3e8;
    --dark: #202820;
    --red: #b92222;
}

/* --------------------------------
   MAIN BACKGROUND
-------------------------------- */

.stApp {
    background: linear-gradient(
        110deg,
        #d5d8b0 0%,
        #b9c65b 48%,
        #e5e84e 100%
    );
    color: var(--dark);
    font-family: 'Poppins', sans-serif;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 1rem;
    max-width: 100%;
}

/* --------------------------------
   SIDEBAR BRANDING
-------------------------------- */

section[data-testid="stSidebar"] {
    background: #050505;
    border-right: 3px solid var(--bright-yellow);
}

section[data-testid="stSidebar"] * {
    color: #ffffff;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: var(--bright-yellow);
}

.logo-box {
    text-align: center;
    padding: 15px 5px 22px;
    border-bottom: 1px solid #615b00;
    margin-bottom: 20px;
}

.logo-icon {
    font-size: 48px;
    display: block;
}

.logo-name {
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    font-weight: 700;
    color: var(--bright-yellow);
    line-height: 1.2;
}

.logo-tagline {
    color: #e6e6b0;
    font-size: 10px;
    letter-spacing: 1.5px;
    margin-top: 9px;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-size: 15px;
    font-weight: 500;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    color: var(--bright-yellow);
}

section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 10px;
}

.sidebar-quote {
    text-align: center;
    color: var(--bright-yellow);
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 16px;
    border-top: 1px solid #615b00;
    padding: 20px 5px;
    margin-top: 35px;
}

/* --------------------------------
   MAIN TITLE
-------------------------------- */

.shop-title {
    text-align: center;
    font-family: 'DM Serif Display', serif;
    font-size: clamp(28px, 4vw, 48px);
    font-weight: bold;
    color: #174522;
    padding: 5px 0 0;
}

.shop-tagline {
    text-align: center;
    color: #69502a;
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 17px;
    margin-bottom: 27px;
}

/* --------------------------------
   STATUS CARDS
-------------------------------- */

.status-card {
    padding: 19px 12px;
    border-radius: 14px;
    color: white;
    min-height: 112px;
    width: 100%;
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: center;
    gap: 12px;
    box-shadow: 0 5px 12px #263d1d30;
    border: 1px solid #ffffff70;
    box-sizing: border-box;
}

.status-card.green {
    background: linear-gradient(120deg, #07551e, #3b8b28);
}

.status-card.red {
    background: linear-gradient(120deg, #9c1010, #d32f26);
}

.status-icon {
    font-size: clamp(25px, 3vw, 40px);
}

.status-label {
    font-size: clamp(12px, 1.4vw, 16px);
    font-weight: 500;
}

.status-value {
    font-family: 'Playfair Display', serif;
    font-size: clamp(19px, 2.5vw, 32px);
    font-weight: bold;
}

/* --------------------------------
   ANNOUNCEMENT BAR
-------------------------------- */

.ad-container {
    width: 100%;
    overflow: hidden;
    white-space: nowrap;
    background: linear-gradient(90deg, #fff5a8, #fffbd4);
    padding: 13px 0;
    border-radius: 13px;
    border: 1px solid #ded36b;
    box-shadow: 0 3px 8px #00000012;
}

.ad-text {
    display: inline-block;
    padding-left: 100%;
    animation: scroll-ad 20s linear infinite;
    color: #174522;
    font-size: 15px;
    font-weight: 600;
}

.ad-container:hover .ad-text {
    animation-play-state: paused;
}

@keyframes scroll-ad {
    0% {
        transform: translateX(0);
    }
    100% {
        transform: translateX(-100%);
    }
}

/* --------------------------------
   SECTION HEADINGS
-------------------------------- */

.section-heading {
    background: linear-gradient(90deg, #123f24, #32742c);
    color: #ffffff;
    padding: 13px 18px;
    border-radius: 13px 13px 4px 4px;
    font-family: 'Playfair Display', serif;
    font-size: 22px;
    font-weight: bold;
    border-bottom: 4px solid var(--yellow);
    margin-bottom: 10px;
}

/* --------------------------------
   AVAILABILITY SUMMARY
-------------------------------- */

.summary-card {
    padding: 16px;
    border-radius: 15px;
    display: flex;
    align-items: center;
    gap: 14px;
    min-height: 90px;
    box-shadow: 0 3px 10px #00000012;
    box-sizing: border-box;
}

.summary-card.available {
    background: #e3f6d9;
    border: 1px solid #b7dfaa;
}

.summary-card.unavailable {
    background: #fce4e1;
    border: 1px solid #eebfba;
}

.summary-icon {
    font-size: 35px;
}

.summary-label {
    font-size: 13px;
    font-weight: 500;
    color: #273627;
}

.summary-number {
    font-size: 27px;
    font-weight: 700;
    color: #174522;
}

/* --------------------------------
   TABLES
-------------------------------- */

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    background: #fffdf4;
    border-radius: 0 0 12px 12px;
}

/* --------------------------------
   ADDRESS SECTION
-------------------------------- */

.address-card {
    background: linear-gradient(120deg, #fff9e7, #f0e8c9);
    padding: 20px;
    border: 1px solid #d5c47d;
    border-radius: 15px;
    box-shadow: 0 4px 10px #65432115;
    min-height: 90px;
    box-sizing: border-box;
}

.address-heading {
    color: #174522;
    font-family: 'Playfair Display', serif;
    font-size: 21px;
    font-weight: bold;
    margin-bottom: 8px;
}

.address-text {
    color: #46331e;
    font-size: 14px;
    line-height: 1.6;
}

/* --------------------------------
   FOOTER
-------------------------------- */

.footer {
    background: #123f24;
    color: var(--bright-yellow);
    text-align: center;
    padding: 22px 10px;
    border-top: 3px solid var(--yellow);
    border-radius: 12px;
    margin-top: 30px;
}

.footer-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(20px, 3vw, 29px);
    font-style: italic;
    font-weight: bold;
}

.footer-quote {
    font-size: 13px;
    color: #f5f3e8;
    margin-top: 7px;
}

/* --------------------------------
   RESPONSIVE LAYOUT
-------------------------------- */

/* Keep status and address columns side by side */
div[data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    align-items: stretch;
    gap: 10px !important;
}

div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    min-width: 0 !important;
}

/* Small screens */
@media screen and (max-width: 768px) {

    .block-container {
        padding-left: 8px;
        padding-right: 8px;
    }

    div[data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
        gap: 6px !important;
    }

    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        min-width: 0 !important;
        flex: 1 1 0% !important;
    }

    .status-card {
        min-height: 90px;
        padding: 10px 5px;
        gap: 5px;
    }

    .status-icon {
        font-size: 23px;
    }

    .status-label {
        font-size: 11px;
    }

    .status-value {
        font-size: 18px;
    }

    .shop-title {
        font-size: 27px;
    }

    .shop-tagline {
        font-size: 13px;
        margin-bottom: 18px;
    }

    .section-heading {
        font-size: 19px;
        padding: 11px;
    }

    .address-card {
        padding: 12px;
    }

    .address-heading {
        font-size: 17px;
    }

    .address-text {
        font-size: 12px;
    }

    .summary-card {
        padding: 10px 6px;
        gap: 5px;
        min-height: 75px;
    }

    .summary-icon {
        font-size: 23px;
    }

    .summary-label {
        font-size: 10px;
    }

    .summary-number {
        font-size: 21px;
    }

    .ad-text {
        font-size: 13px;
    }
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------
# SIDEBAR
# -----------------------------------
with st.sidebar:

    st.markdown("""
    <div class="logo-box">
        <span class="logo-icon">☕</span>
        <div class="logo-name">
            Venkateshwara<br>Tea Shop
        </div>
        <div class="logo-tagline">
            FRESH TEA • QUALITY SERVICE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("MENU")

    if st.session_state.logged_in:
        page = st.radio(
            "MENU",
            [
                "Current Status",
                "Main Items",
                "Other Items",
                "Schedule",
                "Logout"
            ],
            label_visibility="collapsed"
        )
    else:
        page = st.radio(
            "MENU",
            [
                "Dashboard",
                "Schedule",
                "Feedback",
                "Admin Login"
            ],
            label_visibility="collapsed"
        )

    st.markdown("""
    <div class="sidebar-quote">
        "A perfect cup of tea<br>
        makes a perfect day."
    </div>
    """, unsafe_allow_html=True)


# -----------------------------------
# MAIN SHOP TITLE
# -----------------------------------
st.markdown("""
<div class="shop-title">
    Venkateshwara Tea Shop
</div>
<div class="shop-tagline">
    Quality is our first serve
</div>
""", unsafe_allow_html=True)


# -----------------------------------
# LOAD SHOP STATUS
# -----------------------------------
cs = a.load_cstatus()

if cs is None or cs.empty:
    st.error("Shop status is currently unavailable.")
    st.stop()

current_status = str(cs.iloc[0, 1])
next_label = str(cs.iloc[0, 2])
next_value = str(cs.iloc[0, 3])

is_open = current_status.strip().lower() == "open"

current_color = "green" if is_open else "red"
next_color = "red" if is_open else "green"


# -----------------------------------
# STATUS CARDS
# -----------------------------------
col1, col2 = st.columns([0.65, 0.35])

with col1:
    st.markdown(f"""
    <div class="status-card {current_color}">
        <div class="status-icon">☕</div>
        <div>
            <div class="status-label">Currently</div>
            <div class="status-value">{html.escape(current_status)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="status-card {next_color}">
        <div class="status-icon">◷</div>
        <div>
            <div class="status-label">{html.escape(next_label)}</div>
            <div class="status-value">{html.escape(next_value)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.write("")


# -----------------------------------
# ANNOUNCEMENT BAR
# -----------------------------------
st.markdown("""
<div class="ad-container">
    <div class="ad-text">
        📢 Special Announcement! &nbsp; | &nbsp;
        New Schedule Available &nbsp; | &nbsp;
        Check the Latest Updates &nbsp; | &nbsp;
        Thank You for Visiting! &nbsp; | &nbsp;
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")


# -----------------------------------
# ADMIN PAGES
# -----------------------------------
if st.session_state.logged_in:

    if page == "Logout":
        st.session_state.logged_in = False
        st.rerun()

    else:
        admin.admin_block(
            st.session_state.logged_in,
            page
        )


# -----------------------------------
# CUSTOMER PAGES
# -----------------------------------
else:

    # DASHBOARD
    if page == "Dashboard":

        if is_open:

            df1 = a.load_items("items")
            df2 = a.load_items("oitems")

            # Availability summary
            available, unavailable = get_availability_counts(df1, df2)

            st.markdown(
                '<div class="section-heading">🍵 Bill of Fare</div>',
                unsafe_allow_html=True
            )

            # Refresh timestamp
            refreshed_at = datetime.now().strftime("%d %b %Y, %I:%M %p")

            st.caption(f"◷ Page refreshed: {refreshed_at}")

            a.display_items_table(df1)

            # Availability cards
            sum1, sum2 = st.columns(2)

            with sum1:
                st.markdown(f"""
                <div class="summary-card available">
                    <div class="summary-icon">✅</div>
                    <div>
                        <div class="summary-label">Available Items</div>
                        <div class="summary-number">{available}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with sum2:
                st.markdown(f"""
                <div class="summary-card unavailable">
                    <div class="summary-icon">❌</div>
                    <div>
                        <div class="summary-label">Not Available Items</div>
                        <div class="summary-number">{unavailable}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")

            st.markdown(
                '<div class="section-heading">🥤 Others</div>',
                unsafe_allow_html=True
            )

            a.display_items_table(df2)

        else:

            st.warning(
                "The shop is currently closed. Please visit again!"
            )

            df4 = a.load_items("items")

            st.markdown(
                '<div class="section-heading">Serving Items</div>',
                unsafe_allow_html=True
            )

            a.display_items_only(df4)


    # SCHEDULE
    elif page == "Schedule":

        st.markdown(
            '<div class="section-heading">🕒 General Schedule</div>',
            unsafe_allow_html=True
        )

        df3 = a.load_sitems("schedule")
        a.display_items_stable(df3)


    # ADMIN LOGIN
    elif page == "Admin Login":

        st.markdown(
            '<div class="section-heading">🔐 Admin Login</div>',
            unsafe_allow_html=True
        )

        st.session_state.logged_in = alp.login_page()

        if st.session_state.logged_in:
            st.rerun()


    # FEEDBACK
    elif page == "Feedback":

        st.markdown(
            '<div class="section-heading">💬 Feedback</div>',
            unsafe_allow_html=True
        )

        a.feedback_form()


# -----------------------------------
# ADDRESS AND CONTACT SECTION
# -----------------------------------
st.write("")

st.markdown(
    '<div class="section-heading">📍 Visit Our Tea Shop</div>',
    unsafe_allow_html=True
)

col5, col6 = st.columns([0.5, 0.5])

with col5:

    st.markdown("""
    <div class="address-card">
        <div class="address-heading">Shop Address</div>
        <div class="address-text">
            BRG Madepalli (Opposite to EB Office),<br>
            Bargur,<br>
            Krishnagiri,<br>
            Tamil Nadu - 635 104
            <br><br>
            <b>☎ Contact Number:</b><br>
            +91 9655545571
        </div>
    </div>
    """, unsafe_allow_html=True)

with col6:

    if SHOP_LAT is not None and SHOP_LON is not None:

        map_data = pd.DataFrame({
            "latitude": [SHOP_LAT],
            "longitude": [SHOP_LON]
        })

        st.map(
            map_data,
            zoom=16,
            height=260,
            width="stretch",
            size=25
        )

    else:

        st.markdown("""
        <div class="address-card">
            <div class="address-heading">🗺 Shop Location</div>
            <div class="address-text">
                Add the correct shop latitude and longitude
                in the configuration section to display
                the shop location here.
            </div>
        </div>
        """, unsafe_allow_html=True)


# -----------------------------------
# FOOTER
# -----------------------------------
st.markdown("""
<div class="footer">
    <div class="footer-title">
        ☕ Thank You! Visit Again... 🌿
    </div>
    <div class="footer-quote">
        "Every cup is brewed with care,
        every customer is served with love."
    </div>
</div>
""", unsafe_allow_html=True)
