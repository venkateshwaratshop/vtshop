import streamlit as st
import pandas as pd
import actions as a
import admin
import admin_login_page as alp
import html

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------
st.set_page_config(
    page_title="Venkateshwara Tea Shop",
    page_icon="☕",
    layout="wide"
)
st.markdown("""
<style>

/* Hide Streamlit Main Menu */
#MainMenu {
   # visibility: hidden;
#}

/* Hide Deploy button */
.stDeployButton {
    display: none;
}

/* Hide Header */
header {
    visibility: hidden;
}

/* Hide Footer */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------
# SHOP CONFIGURATION
# -----------------------------------
SHOP_NAME = "Venkateshwara Tea Shop"
SHOP_LAT = 12.547650  # Enter the correct shop latitude
SHOP_LON = 78.336412  # Enter the correct shop longitude

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# -----------------------------------
# CUSTOM CSS
# -----------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Playfair+Display:wght@400;600;700&family=Poppins:wght@400;500;600;700&display=swap');

:root {
    --green: #173d20;
    --dark-green: #102d18;
    --leaf: #356b35;
    --gold: #d9a441;
    --cream: #fff4df;
    --beige: #f5e5c8;
    --brown: #70451f;
    --red: #a51d19;
}

.stApp {
    background: linear-gradient(90deg, #C4C8AC, #8FA300);
    color: #302516;
    font-family: 'Poppins', sans-serif;
}

/* Main content */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
    max-width: 100%;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102d18, #1d4725);
    border-right: 3px solid #d9a441;
}

section[data-testid="stSidebar"] * {
    color: #fff4df;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #f4c45c;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-size: 16px;
    font-weight: 500;
}

/* Shop logo */
.logo-box {
    text-align: center;
    padding: 15px 5px 20px;
    border-bottom: 1px solid #c69a3d;
    margin-bottom: 20px;
}

.logo-icon {
    font-size: 55px;
    display: block;
    filter: drop-shadow(0 3px 3px #000);
}

.logo-name {
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    font-weight: 700;
    color: #f5c65e;
    line-height: 1.2;
}

.logo-tagline {
    color: #f9e9c6;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 8px;
}

/* Sidebar quote */
.sidebar-quote {
    text-align: center;
    color: #f5c65e;
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 17px;
    border-top: 1px solid #c69a3d;
    padding: 20px 5px;
    margin-top: 35px;
}

/* Main title */
.shop-title {
    text-align: center;
    font-family: 'DM Serif Display', serif;
    font-size: clamp(30px, 4vw, 52px);
    font-weight: bold;
    color: #173d20;
    padding: 8px 0 2px;
    text-shadow: 1px 2px 2px #c9b58e;
}

.shop-tagline {
    text-align: center;
    color: #795024;
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 17px;
    margin-bottom: 25px;
}

/* Status cards */
.status-card {
    padding: 22px 15px;
    border-radius: 8px;
    color: white;
    min-height: 100px;
    max-width: 100%;
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: center;
    gap: 10px;
    box-shadow: 0 5px 12px #765a3033;
    border: 2px solid #ffffff55;
}

.status-card.green {
    background: linear-gradient(120deg, #15551d, #398c31);
}

.status-card.red {
    background: linear-gradient(120deg, #870e0e, #c62c23);
}

.status-icon {
    font-size: 40px;
}

.status-label {
    font-size: 16px;
    font-weight: 500;
}

.status-value {
    font-family: 'Playfair Display', serif;
    font-size: clamp(22px, 3vw, 34px);
    font-weight: bold;
}

/* Section headings */
.section-heading {
    background: linear-gradient(90deg, #173d20, #386a20);
    color: #fff4df;
    padding: 12px 15px;
    border-radius: 12px 12px 5px 5px;
    font-family: 'Playfair Display', serif;
    font-size: 21px;
    font-weight: bold;
    border-bottom: 3px solid #d9a441;
}

/* Tables */
div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    background: #fff9ed;
    border-radius: 0 0 12px 12px;
}

/* General containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #d8b77e;
    border-radius: 14px;
}

/* Address section */
.address-card {
    background: linear-gradient(120deg, #fff5df, #f3dfbb);
    padding: 22px;
    border: 2px solid #d5ad6c;
    border-radius: 16px;
    box-shadow: 0 4px 10px #65432120;
    min-height: 90px;
    max-width: 100%
}

.address-heading {
    color: #174020;
    font-family: 'Playfair Display', serif;
    font-size: 21px;
    font-weight: bold;
    margin-bottom: 8px;
}

.address-text {
    color: #46331e;
    font-size: 14px;
    line-height: 1.25;
}

/* Footer */
.footer {
    background: linear-gradient(90deg, #102d18, #24532b, #102d18);
    color: #f4c45c;
    text-align: center;
    padding: 23px 10px;
    border-top: 3px solid #d9a441;
    border-radius: 12px;
    margin-top: 30px;
}

.footer-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(22px, 3vw, 30px);
    font-style: italic;
    font-weight: bold;
}

.footer-quote {
    font-size: 13px;
    color: #fff2d6;
    margin-top: 7px;
}

/* Keep columns horizontal on every screen */
div[data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    align-items: stretch;
    gap: 12px;
}

div[data-testid="column"] {
    min-width: 0 !important;
}

.ad-container {
    width: 100%;
    overflow: hidden;
    white-space: nowrap;
    background-color: #e8edf2;
    padding: 12px 0;
    border-radius: 8px;
}

.ad-text {
    display: inline-block;
    padding-left: 100%;
    animation: scroll-ad 15s linear infinite;
    color: #263746;
    font-size: 16px;
    font-weight: 600;
}

@keyframes scroll-ad {
    0% {
        transform: translateX(0);
    }
    100% {
        transform: translateX(-100%);
    }
}

/* Allow horizontal scrolling on small devices */
@media (max-width: 100%) {
    .block-container {
        padding-left: 8px;
        padding-right: 8px;
    }

    div[data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
    }

    div[data-testid="column"] {
        min-width: 100% !important;
        flex: 1 0 0% !important;
    }

    .status-card {
        padding: 14px 8px;
        min-height: 95%;
        max-width: 100%;
    }

    .status-icon {
        font-size: 48px;
    }

    .status-label {
        font-size: 15px;
    }

    .shop-tagline {
        font-size: 14px;
    }

    .address-card {
        padding: 16px;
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

    st.subheader("Menu")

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
        “A perfect cup of tea<br>
        makes a perfect day.”<br><br>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------------
# SHOP TITLE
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

# Green/red opposite status cards
current_color = "green" if is_open else "red"
next_color = "red" if is_open else "green"

# -----------------------------------
# STATUS CARDS
# -----------------------------------
st.markdown("""
<style>

/* Keep two columns side by side */
div[data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 10px !important;
}

/* Ensure both columns remain visible */
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    min-width: 0 !important;
    flex: 1 1 0% !important;
}

/* Mobile adjustments */
@media screen and (max-width: 768px) {
    div[data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
        gap: 5px !important;
    }

    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        min-width: 0 !important;
    }
}

</style>
""", unsafe_allow_html=True)

col1, col2 = st.columns([0.65,0.35])

with col1:
    st.markdown(f"""
<div class="status-card {current_color}">
        <div class="status-icon">☕</div>
        <div>
            <div class="status-label">Currently</div>
            <div class="status-value">{html.escape(current_status)}</div>
        </div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""<div class="status-card {next_color}">
        <div class="status-icon">◷</div>
        <div>
            <div class="status-label">{html.escape(next_label)}</div>
            <div class="status-value">{html.escape(next_value)}</div>
        </div>
    </div>""", unsafe_allow_html=True)
    
st.write("")

# -----------------------------------
# ADVERTISEMENT PAGES
# -----------------------------------
a.display_ad()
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

            st.markdown(
                '<div class="section-heading">Bill of Fare</div>',
                unsafe_allow_html=True)
            a.display_items_table(df1)

    
            st.markdown(
                '<div class="section-heading">Others</div>',
                unsafe_allow_html=True)
            a.display_items_table(df2)

        else:
            st.warning("The shop is currently closed. Please visit again!")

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

col5, col6= st.columns([0.5,0.5])

with col5:

    st.markdown("""
    <div class="address-card">
        <div class="address-heading"> Shop Address</div>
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

        st.map(map_data, zoom=16,height=260,width="stretch",size=25)

    else:
        st.markdown("""
        <div class="address-card">
            <div class="address-heading">🗺 Shop Location</div>
            <div class="address-text">
                Add the correct shop latitude and longitude
                in the configuration section to display
                the shop location here.
                <br><br>
                The map will appear in this section.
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
        “Every cup is brewed with care,
        every customer is served with love.”
    </div>
</div>
""", unsafe_allow_html=True)
