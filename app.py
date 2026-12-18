import streamlit as st
import pandas as pd
import actions as a
import admin
import time
import admin_login_page as alp

st.set_page_config(page_title="VTS",page_icon="📊",layout="wide")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

with st.sidebar:
    st.subheader("Menu")
    if st.session_state.logged_in:
        page = st.radio(
            "MENU",
            ["Current Status", "Main Items", "Other Items", "Schedule", "Logout"],
            index=0,
            label_visibility="visible"
        )

    else:
        page = st.radio(
            "MENU",
            ["Dashboard", "Schedule", "Feedback", "Admin Login"],
            index=0,
            label_visibility="visible"
        )

st.title("Venkateshwara Tea Shop")

cs = a.load_cstatus()
col1, col2 = st.columns([7,3],border=True)

with col1:
    st.metric(label="Currently",value=cs.iloc[0][1])
with col2:
    st.metric(label=cs.iloc[0][2],value=cs.iloc[0][3])

if st.session_state.logged_in:
    admin.admin_block(st.session_state.logged_in,page)

else:
    if page == "Dashboard":
        if cs.iloc[0][1] == "Open":
            df1 = a.load_items("items")
            df2 = a.load_items("oitems")
            st.subheader("Main Items:")
            a.display_items_table(df1)
            st.subheader("Other Items:")
            a.display_items_table(df2)
        else:
            st.warning("Shop is Currently closed.....")
            df4 = a.load_items("items")
            st.subheader("Serving Items:")
            a.display_items_only(df4)

    elif page == "Schedule":
        st.subheader("General Schedule")
        df3 = a.load_sitems("schedule")
        a.display_items_stable(df3)

    elif page == "Admin Login":
        st.session_state.logged_in = alp.login_page()
        if st.session_state.logged_in:
            st.rerun()

    elif page == "Feedback":
        st.subheader("Feedback Form")
        a.feedback_form()

col3, col4 = st.columns([7,3])
with col3:
    st.write("""Address:
    BRG Madepalli (Opposite to EB office),
    Bargur,
    Krishnagiri,
    Tamil Nadu - 635 104""")
    st.write("Contact no.: +91 96555 45571")
with col4:
    st.map(latitude="12.547650",longitude="78.336412",)