import streamlit as st
import actions as a
import time
from streamlit_js_eval import streamlit_js_eval

def admin_block(current_state,t):
    ot = ["Current Status","Schedule", "Logout"]
    if (current_state) and (t not in ot):
        if t=="Main Items":
            ct= "items"
        elif t=="Other Items":
            ct= "oitems"
    
    
        df = a.load_items(ct)
        st.subheader(t)
        a.display_items_table(df)
        st.divider()
        st.subheader("Manage Items")

        if not df.empty:
            id_to_label = {
                int(row["id"]): f'{row["S.No"]} - {row["Items"]}'
                for _, row in df.iterrows()
            }
            
            with st.expander("Status Update"):
                selected_ids_1 = st.multiselect(
                    "Select item(s)",
                    options=list(id_to_label.keys()),
                    format_func=lambda record_id: id_to_label[record_id],
                    key="selected_item_ids_1",
                )
                new_status = st.selectbox(
                    "Change selected item status",
                    ["Available", "Not-Available"],
                    key="new_item_status_1",
                )
                if st.button("Save Status", type="primary"):
                    if selected_ids_1:
                        a.update_selected_status(ct,selected_ids_1, new_status)
                        st.rerun()
                    else:
                        st.warning("Select at least one item.")
                        time.sleep(2)

            with st.expander("Rate Update"):
                selected_ids_3 = st.selectbox(
                    "Select item",
                    options=list(sorted(id_to_label.keys())),
                    format_func=lambda record_id: id_to_label[record_id],
                    key="selected_item_ids_3",
                )
                new_rate = st.number_input(
                    "Change selected item rate",
                    key="new_item_status_3",
                    step=0.5
                )
                if st.button("Save Rate", type="primary"):
                    if selected_ids_3:
                        a.update_selected_rate(ct,selected_ids_3, new_rate)
                        st.rerun()
                    else:
                        st.warning("Select at least one item.")
                        time.sleep(2)          

        with st.expander("Add New Item"):
            with st.form("add_item_form", clear_on_submit=True):
                new_name = st.text_input("Item name")
                new_item_status = st.selectbox(
                    "Status", ["Available", "Not-Available"]
                )
                new_rate = st.number_input(
                    "Rate/Unit (Rs.)", min_value=0.0, step=0.5, format="%.2f"
                )
                submitted = st.form_submit_button("Add Item to MySQL",type="primary")

                if submitted:
                    if not new_name.strip():
                        st.warning("Enter an item name.")
                        time.sleep(2)
                    elif a.add_item(ct,new_name.strip(), new_item_status, new_rate):
                        st.success("Item added to MySQL.")
                        time.sleep(2)
                        st.rerun()
                        
        if not df.empty:
            id_to_label = {
                int(row["id"]): f'{row["S.No"]} - {row["Items"]}'
                for _, row in df.iterrows()
            }

            with st.expander("Delete Item"):
                selected_ids_2 = st.multiselect(
                    "Select item(s)",
                    options=list(id_to_label.keys()),
                    format_func=lambda record_id: id_to_label[record_id],
                    key="selected_item_ids_2",
                )
                if st.button("Delete Selected", type="primary"):
                    if selected_ids_2:
                        a.delete_selected_records(ct,selected_ids_2)
                        st.rerun()
                    else:
                        st.warning("Select at least one item.")
                        time.sleep(2)

    elif t == "Current Status":
        st.subheader("Current Status Update")
        c1, c2 = st.columns(2)
        status = c1.selectbox("Current Status",options=["Open","Closed"])
        fs = "it will CLOSE at" if status == "Open" else "it will OPEN at"
        timing = c2.time_input(fs,format="12h")
        if st.button("Save Status", type="primary"):
            timing = timing.strftime("%I:%M %p")
            a.add_status(status,fs,timing)
            st.rerun()

    elif t == "Schedule":
        st.subheader("General Schedule")
        df1 = a.load_sitems("schedule")
        a.display_items_stable(df1)

    elif t == "Logout":
        current_state = False
        streamlit_js_eval(js_expressions="parent.window.location.reload()")
    
    else:
        st.caption("Log in to enable item management. The table is currently read-only.")