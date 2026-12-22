import db
import time
import html
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

def initialize_database():
    conn = db.get_db_connection("items_db")
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                sno INT NOT NULL,
                item_name VARCHAR(255) NOT NULL,
                status VARCHAR(30) NOT NULL DEFAULT 'Available',
                rate_per_unit DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

        cursor.execute("SELECT COUNT(*) FROM items")
        count = cursor.fetchone()[0]

        # Sample rows are inserted only when the table is empty.
        if count == -1:
            sample_rows = [
                (1, "Mango", "Available", 120.00),
                (2, "Tomato", "Not-Available", 45.50),
                (3, "Lemon", "Available", 80.00),
                (4, "Orange", "Available", 65.00),
                (5, "Apple", "Not-Available", 150.00),
            ]
            cursor.executemany("""
                INSERT INTO items (sno, item_name, status, rate_per_unit)
                VALUES (%s, %s, %s, %s)
            """, sample_rows)
            conn.commit()

        cursor.close()
        return True
    except Exception as exc:
        st.error(f"Database initialization failed: {exc}")
        time.sleep(2)
        return False
    finally:
        conn.close()

def load_items(tname):
    conn = db.get_db_connection()
    if conn is None:
        return pd.DataFrame(
            columns=["id", "S.No", "Items", "Status", "Rate/Unit (Rs.)"]
        )

    try:
        query = f"""
            SELECT
                id,
                sno AS `S.No`,
                item_name AS Items,
                status AS Status,
                rate_per_unit AS `Rate/Unit (Rs.)`
            FROM {tname}
            ORDER BY sno, id
        """
        return pd.read_sql(query, conn)
    except Exception as exc:
        st.error(f"Could not load records: {exc}")
        time.sleep(2)
        return pd.DataFrame(
            columns=["id", "S.No", "Items", "Status", "Rate/Unit (Rs.)"]
        )
    finally:
        conn.close()

def load_sitems(tname):
    conn = db.get_db_connection()
    if conn is None:
        return pd.DataFrame(
            columns=["S.No", "Days", "Opening Time", "Closing Time"]
        )

    try:
        query = f"""
            SELECT
                sno AS `S.No`,
                day AS Days,
                open_time AS `Opening Time`,
                close_time AS `Closing Time`
            FROM {tname}
            ORDER BY sno
        """
        return pd.read_sql(query, conn)
    except Exception as exc:
        st.error(f"Could not load records: {exc}")
        time.sleep(2)
        return pd.DataFrame(
            columns=["S.No", "Days", "Opening Time", "Closing Time"]
        )
    finally:
        conn.close()

def load_cstatus():
    conn = db.get_db_connection()
    if conn is None:
        return pd.DataFrame(
            columns=["ID", "Status", "Future Status", "Timing"]
        )

    try:
        query = f"""
            SELECT
                id AS `ID`,
                status AS `Status`,
                fs AS `Future Status`,
                timings AS `Timing`
            FROM cs
            ORDER BY id DESC
            LIMIT 1
        """
        return pd.read_sql(query, conn)
    except Exception as exc:
        st.error(f"Could not load records: {exc}")
        time.sleep(2)
        return pd.DataFrame(
            columns=["ID", "Status", "Future Status", "Timing"]
        )
    finally:
        conn.close()

def load_ad():
    conn = db.get_db_connection()
    if conn is None:
        return pd.DataFrame(
            columns=["id", "Content", "Status"]
        )

    try:
        query = f"""
            SELECT
                id,
                content AS `S.No`,
                status AS `Status`
            FROM ad
            ORDER BY id DESC
            LIMIT 1
        """
        return pd.read_sql(query, conn)
    except Exception as exc:
        st.error(f"Could not load records: {exc}")
        time.sleep(2)
        return pd.DataFrame(
            columns=["id", "Content", "Status"]
        )
    finally:
        conn.close()

def update_selected_status(tname,record_ids, new_status):
    if not record_ids:
        return

    conn = db.get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        placeholders = ", ".join(["%s"] * len(record_ids))
        query = f"UPDATE {tname} SET status = %s WHERE id IN ({placeholders})"
        cursor.execute(query, [new_status, *record_ids])
        conn.commit()
        st.success(f"{cursor.rowcount} record(s) updated in MySQL.")
        time.sleep(2)
        cursor.close()
    except Exception as exc:
        st.error(f"Update failed: {exc}")
        time.sleep(2)
    finally:
        conn.close()

def update_selected_rate(tname,record_id, new_rate):
    if not record_id:
        return

    conn = db.get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        query = f"UPDATE {tname} SET rate_per_unit = {new_rate} WHERE id = {record_id}"
        cursor.execute(query)
        conn.commit()
        st.success(f"{cursor.rowcount} record updated in MySQL.")
        time.sleep(2)
        cursor.close()
    except Exception as exc:
        st.error(f"Update failed: {exc}")
        time.sleep(2)
    finally:
        conn.close()

def delete_selected_records(tname,record_ids):
    if not record_ids:
        return

    conn = db.get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        placeholders = ", ".join(["%s"] * len(record_ids))
        query = f"DELETE FROM {tname} WHERE id IN ({placeholders})"
        cursor.execute(query, record_ids)
        conn.commit()
        st.success(f"{cursor.rowcount} record(s) deleted from MySQL.")
        time.sleep(2)
        cursor.close()
    except Exception as exc:
        st.error(f"Delete failed: {exc}")
        time.sleep(2)
    finally:
        conn.close()

def add_item(tname,item_name, status, rate):
    conn = db.get_db_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT COALESCE(MAX(sno), 0) + 1 FROM {tname}")
        next_sno = cursor.fetchone()[0]
        cursor.execute(f"""
            INSERT INTO {tname} (sno, item_name, status, rate_per_unit)
            VALUES (%s, %s, %s, %s)
        """, (next_sno, item_name, status, rate))
        conn.commit()
        cursor.close()
        return True
    except Exception as exc:
        st.error(f"Could not add item: {exc}")
        time.sleep(2)
        return False
    finally:
        conn.close()

def add_status(cs,fs,tim):
    if not cs and tim:
        return

    conn = db.get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(f"""
            INSERT INTO cs (status, fs, timings)
            VALUES (%s, %s, %s)
        """, (cs,fs,tim))
        st.success("Status Updated Successfully!!!")
        time.sleep(2)
        conn.commit()
        cursor.close()
    except Exception as exc:
        st.error(f"Update failed: {exc}")
        time.sleep(2)
    finally:
        conn.close()

def add_fb(name,mail,category,feedback):
    conn = db.get_db_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        name = name.title()
        cursor.execute(f"""
            INSERT INTO fb (name, mail, category, feedback)
            VALUES (%s, %s, %s, %s)
        """, (name, mail, category, feedback))
        st.success("Thank you! Your feedback has been submitted.")
        time.sleep(2)
        conn.commit()
        cursor.close()
        return True
    except Exception as exc:
        st.error(f"Could not add feedback: {exc}")
        time.sleep(2)
        return False
    finally:
        conn.close()

def display_items_table(df):
    columns = ["S.No", "Items", "Status", "Rate/Unit (Rs.)"]
    view_df = df[columns].copy()

    rows = ""
    for _, row in view_df.iterrows():
        sno = html.escape(str(row["S.No"]))
        item = html.escape(str(row["Items"]))
        status = str(row["Status"]).strip()
        rate = row["Rate/Unit (Rs.)"]

        try:
            rate_display = f"{float(rate):,.2f}"
        except (ValueError, TypeError):
            rate_display = str(rate)

        rate_display = html.escape(rate_display)
        status_class = (
            "available" if status.lower() == "available" else "unavailable"
        )
        status_display = html.escape(status)

        rows += f"""
        <tr>
            <td class="numeric"><x>{sno}</x></td>
            <td class="item"><x>{item}</x></td>
            <td><span class="status {status_class}"><x>{status_display}</x></span></td>
            <td class="numeric rate"><x>{rate_display}</x></td>
        </tr>
        """

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
    * { box-sizing: border-box; }
    body {
        margin: 0; padding: 8px; font-family: Arial, sans-serif;
        background: transparent; color: #263238;
    }
    .toolbar {
        display: flex; justify-content: space-between; align-items: center;
        gap: 12px; margin-bottom: 12px; flex-wrap: wrap;
    }
    .search-box {
        padding: 9px 12px; width: 260px; max-width: 40%;
        border: 1px solid #d6dce5; border-radius: 7px;
        font-size: 13px; outline: none;
    }
    .search-box:focus { border-color: #3978d5; }
    .right-tools { display: flex; align-items: center; gap: 10px; }
    button, .column-label {
        cursor: pointer; border: 1px solid #d6dce5; background: white;
        border-radius: 6px; padding: 8px 11px; font-size: 12px;
        color: #344054;
    }
    button:hover { background: #f1f5f9; }
    .column-menu { position: relative; }
    .column-options {
        display: none; position: absolute; right: 0; top: 35px;
        background: white; border: 1px solid #d6dce5; border-radius: 7px;
        padding: 12px; width: 180px; z-index: 10;
        box-shadow: 0 4px 12px #00000018;
    }
    .column-options label {
        display: block; font-size: 12px; margin: 8px 0;
    }
    .column-menu:hover .column-options { display: block; }
    .table-wrapper { width: 100%; overflow-x: auto; }
    table {
        width: 100%; border-collapse: collapse; table-layout: fixed;
        font-size: 13px;
    }
    thead { background: #f1f5f9; }
    th {
        height: 40px; padding: 8px 14px; color: #344054;
        font-weight: 650; text-align: left;
        border-bottom: 1px solid #dce2ea; white-space: nowrap;
    }
    td {
        height: 40px; padding: 7px 14px;
        border-bottom: 1px solid #e9edf2; text-align: left;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    tbody tr:nth-child(even) { background: #f8fafc; }
    tbody tr:hover { background: #edf4ff; }
    .numeric {
        text-align: right; font-family: "Roboto Mono", "Consolas", monospace;
        font-variant-numeric: tabular-nums;
    }
    .rate { font-weight: 550; }
    .status {
        display: inline-block; padding: 5px 10px; border-radius: 20px;
        font-size: 11px; font-weight: 600;
    }
    .available { color: #15803d; background: #dcfce7; }
    .unavailable { color: #dc2626; background: #fee2e2; }
    .sort-btn {
        border: none; background: transparent; padding: 0;
        font-size: 13px; font-weight: 650; color: #344054;
    }
    .sort-btn:hover { background: transparent; color: #2563eb; }
    mark { background: #fef08a; color: #111827; border-radius: 2px; }
    .footer {
        display: flex; justify-content: space-between; padding: 12px 4px;
        font-size: 12px; color: #64748b;
    }
    @media (max-width: 600px) {
        .toolbar { align-items: stretch; }
        .search-box { width: 40%; }
        .right-tools { justify-content: flex-end; }
        th, td { padding-left: 8px; padding-right: 8px; }
    }
    </style>
    </head>
    <body>
    <div class="toolbar">
        <input type="text" id="search" class="search-box"
            placeholder="Search items or status..." oninput="searchTable()">
        <div class="right-tools">
            <div class="column-menu">
                <button type="button">Columns ▼</button>
                <div class="column-options">
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(0, this.checked)"> S.No</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(1, this.checked)"> Items</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(2, this.checked)"> Status</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(3, this.checked)"> Rate/Unit</label>
                </div>
            </div>
        </div>
    </div>
    <div class="table-wrapper">
    <table id="itemsTable">
        <thead><tr>
            <th><button class="sort-btn" onclick="sortTable(0, 'number')">S.No ↕</button></th>
            <th><button class="sort-btn" onclick="sortTable(1, 'text')">Items ↕</button></th>
            <th><button class="sort-btn" onclick="sortTable(2, 'text')">Status ↕</button></th>
            <th style="text-align:right">
                <button class="sort-btn" onclick="sortTable(3, 'number')">Rate/Unit (Rs.) ↕</button>
            </th>
        </tr></thead>
        <tbody>
    """ + rows + """
        </tbody>
    </table>
    </div>
    <div class="footer">
        <span id="recordCount"></span><span>Interactive Table</span>
    </div>
    <script>
    const table = document.getElementById("itemsTable");
    let sortDirections = {};

    function updateCount() {
        const visible = [...table.tBodies[0].rows]
            .filter(row => row.style.display !== "none").length;
        document.getElementById("recordCount").innerText =
            "Total " + visible + " items";
    }

    function searchTable() {
        const query = document.getElementById("search").value.toLowerCase();
        [...table.tBodies[0].rows].forEach(row => {
            const text = [...row.querySelectorAll("x")].map(cell => cell.textContent).join(" ").toLowerCase();
            row.style.display = text.includes(query) ? "" : "none";
            row.querySelectorAll("x").forEach(cell => {
                if (!cell.dataset.original) cell.dataset.original = cell.innerHTML;
                cell.innerHTML = cell.dataset.original;
                if (query && cell.innerText.toLowerCase().includes(query)) {
                    const escaped = query.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");
                    const regex = new RegExp("(" + escaped + ")", "gi");
                    cell.innerHTML = cell.innerHTML.replace(regex, "<mark>$1</mark>");
                }
            });
        });
        updateCount();
    }

    function sortTable(column, type) {
        const tbody = table.tBodies[0];
        const rows = [...tbody.rows];
        sortDirections[column] = !sortDirections[column];
        rows.sort((a, b) => {
            let x = a.cells[column].innerText.trim();
            let y = b.cells[column].innerText.trim();
            if (type === "number") {
                x = parseFloat(x.replace(/,/g, "")) || 0;
                y = parseFloat(y.replace(/,/g, "")) || 0;
            } else {
                x = x.toLowerCase();
                y = y.toLowerCase();
            }
            const result = x > y ? 1 : x < y ? -1 : 0;
            return sortDirections[column] ? result : -result;
        });
        rows.forEach(row => tbody.appendChild(row));
        searchTable();
    }

    function toggleColumn(column, show) {
        [...table.rows].forEach(row => {
            row.cells[column].style.display = show ? "" : "none";
        });
    }

    updateCount();
    </script>
    </body>
    </html>
    """

    height = 105 + (len(view_df) * 40)
    components.html(html_code, height=height, scrolling=False)

def display_items_stable(df):
    columns = ["S.No", "Days", "Opening Time", "Closing Time"]
    view_df = df[columns].copy()

    rows = ""
    for _, row in view_df.iterrows():
        sno = html.escape(str(row["S.No"]))
        days = html.escape(str(row["Days"]))
        open = str(row["Opening Time"]).strip()
        close = row["Closing Time"]

        close = str(close)
        open = str(open)

        close_display = html.escape(close)
        
        open_display = html.escape(open)

        rows += f"""
        <tr>
            <td class="numeric"><x>{sno}</x></td>
            <td class="item"><x>{days}</x></td>
            <td><span class="status open"><x>{open_display}</x></span></td>
            <td><span class="status close"><x>{close_display}</x></td>
        </tr>
        """

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
    * { box-sizing: border-box; }
    body {
        margin: 0; padding: 8px; font-family: Arial, sans-serif;
        background: transparent; color: #263238;
    }
    .toolbar {
        display: flex; justify-content: space-between; align-items: center;
        gap: 12px; margin-bottom: 12px; flex-wrap: wrap;
    }
    .search-box {
        padding: 9px 12px; width: 260px; max-width: 40%;
        border: 1px solid #d6dce5; border-radius: 7px;
        font-size: 13px; outline: none;
    }
    .search-box:focus { border-color: #3978d5; }
    .right-tools { display: flex; align-items: center; gap: 10px; }
    button, .column-label {
        cursor: pointer; border: 1px solid #d6dce5; background: white;
        border-radius: 6px; padding: 8px 11px; font-size: 12px;
        color: #344054;
    }
    button:hover { background: #f1f5f9; }
    .column-menu { position: relative; }
    .column-options {
        display: none; position: absolute; right: 0; top: 35px;
        background: white; border: 1px solid #d6dce5; border-radius: 7px;
        padding: 12px; width: 180px; z-index: 10;
        box-shadow: 0 4px 12px #00000018;
    }
    .column-options label {
        display: block; font-size: 12px; margin: 8px 0;
    }
    .column-menu:hover .column-options { display: block; }
    .table-wrapper { width: 100%; overflow-x: auto; }
    table {
        width: 100%; border-collapse: collapse; table-layout: fixed;
        font-size: 13px;
    }
    thead { background: #f1f5f9; }
    th {
        height: 40px; padding: 8px 14px; color: #344054;
        font-weight: 650; text-align: left;
        border-bottom: 1px solid #dce2ea; white-space: nowrap;
    }
    td {
        height: 40px; padding: 7px 14px;
        border-bottom: 1px solid #e9edf2; text-align: left;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    tbody tr:nth-child(even) { background: #f8fafc; }
    tbody tr:hover { background: #edf4ff; }
    .numeric {
        text-align: right; font-family: "Roboto Mono", "Consolas", monospace;
        font-variant-numeric: tabular-nums;
    }
    .rate { font-weight: 550; }
    .status {
        display: inline-block; padding: 5px 10px; border-radius: 20px;
        font-size: 11px; font-weight: 600;
    }
    .open { color: #15803d; background: #dcfce7; }
    .close { color: #dc2626; background: #fee2e2; }
    .sort-btn {
        border: none; background: transparent; padding: 0;
        font-size: 13px; font-weight: 650; color: #344054;
    }
    .sort-btn:hover { background: transparent; color: #2563eb; }
    mark { background: #fef08a; color: #111827; border-radius: 2px; }
    .footer {
        display: flex; justify-content: space-between; padding: 12px 4px;
        font-size: 12px; color: #64748b;
    }
    @media (max-width: 600px) {
        .toolbar { align-items: stretch; }
        .search-box { width: 100%; }
        .right-tools { justify-content: flex-end; }
        th, td { padding-left: 8px; padding-right: 8px; }
    }
    </style>
    </head>
    <body>
    <div class="toolbar">
        <input type="text" id="search" class="search-box"
            placeholder="Search items or status..." oninput="searchTable()">
        <div class="right-tools">
            <div class="column-menu">
                <button type="button">Columns ▼</button>
                <div class="column-options">
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(0, this.checked)"> S.No</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(1, this.checked)"> Days</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(2, this.checked)"> Opening Time</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(3, this.checked)"> Closing Time</label>
                </div>
            </div>
        </div>
    </div>
    <div class="table-wrapper">
    <table id="itemsTable">
        <thead><tr>
            <th><button class="sort-btn" onclick="sortTable(0, 'number')">S.No ↕</button></th>
            <th><button class="sort-btn" onclick="sortTable(1, 'text')">Days ↕</button></th>
            <th><button class="sort-btn" onclick="sortTable(2, 'text')">Opening Time ↕</button></th>
            <th style="text-align:right">
                <button class="sort-btn" onclick="sortTable(3, 'text')">Closing Time ↕</button>
            </th>
        </tr></thead>
        <tbody>
    """ + rows + """
        </tbody>
    </table>
    </div>
    <div class="footer">
        <span id="recordCount"></span><span>Interactive Table</span>
    </div>
    <script>
    const table = document.getElementById("itemsTable");
    let sortDirections = {};

    function updateCount() {
        const visible = [...table.tBodies[0].rows]
            .filter(row => row.style.display !== "none").length;
        document.getElementById("recordCount").innerText =
            "Total " + visible + " items";
    }

    function searchTable() {
        const query = document.getElementById("search").value.toLowerCase();
        [...table.tBodies[0].rows].forEach(row => {
            const text = [...row.querySelectorAll("x")].map(cell => cell.textContent).join(" ").toLowerCase();
            row.style.display = text.includes(query) ? "" : "none";
            row.querySelectorAll("x").forEach(cell => {
                if (!cell.dataset.original) cell.dataset.original = cell.innerHTML;
                cell.innerHTML = cell.dataset.original;
                if (query && cell.innerText.toLowerCase().includes(query)) {
                    const escaped = query.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");
                    const regex = new RegExp("(" + escaped + ")", "gi");
                    cell.innerHTML = cell.innerHTML.replace(regex, "<mark>$1</mark>");
                }
            });
        });
        updateCount();
    }

    function sortTable(column, type) {
        const tbody = table.tBodies[0];
        const rows = [...tbody.rows];
        sortDirections[column] = !sortDirections[column];
        rows.sort((a, b) => {
            let x = a.cells[column].innerText.trim();
            let y = b.cells[column].innerText.trim();
            if (type === "number") {
                x = parseFloat(x.replace(/,/g, "")) || 0;
                y = parseFloat(y.replace(/,/g, "")) || 0;
            } else {
                x = x.toLowerCase();
                y = y.toLowerCase();
            }
            const result = x > y ? 1 : x < y ? -1 : 0;
            return sortDirections[column] ? result : -result;
        });
        rows.forEach(row => tbody.appendChild(row));
        searchTable();
    }

    function toggleColumn(column, show) {
        [...table.rows].forEach(row => {
            row.cells[column].style.display = show ? "" : "none";
        });
    }

    updateCount();
    </script>
    </body>
    </html>
    """

    height = 105 + (len(view_df) * 40)
    components.html(html_code, height=height, scrolling=False)

def display_items_only(df):
    df = df.drop(columns=["Status"])
    columns = ["S.No", "Items", "Rate/Unit (Rs.)"]
    view_df = df[columns].copy()

    rows = ""
    for _, row in view_df.iterrows():
        sno = html.escape(str(row["S.No"]))
        item = html.escape(str(row["Items"]))
        rate = row["Rate/Unit (Rs.)"]

        try:
            rate_display = f"{float(rate):,.2f}"
        except (ValueError, TypeError):
            rate_display = str(rate)

        rate_display = html.escape(rate_display)

        rows += f"""
        <tr>
            <td class="numeric"><x>{sno}</x></td>
            <td class="item"><x>{item}</x></td>
            <td class="numeric rate"><x>{rate_display}</x></td>
        </tr>
        """

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
    * { box-sizing: border-box; }
    body {
        margin: 0; padding: 8px; font-family: Arial, sans-serif;
        background: transparent; color: #263238;
    }
    .toolbar {
        display: flex; justify-content: space-between; align-items: center;
        gap: 12px; margin-bottom: 12px; flex-wrap: wrap;
    }
    .search-box {
        padding: 9px 12px; width: 260px; max-width: 40%;
        border: 1px solid #d6dce5; border-radius: 7px;
        font-size: 13px; outline: none;
    }
    .search-box:focus { border-color: #3978d5; }
    .right-tools { display: flex; align-items: center; gap: 10px; }
    button, .column-label {
        cursor: pointer; border: 1px solid #d6dce5; background: white;
        border-radius: 6px; padding: 8px 11px; font-size: 12px;
        color: #344054;
    }
    button:hover { background: #f1f5f9; }
    .column-menu { position: relative; }
    .column-options {
        display: none; position: absolute; right: 0; top: 35px;
        background: white; border: 1px solid #d6dce5; border-radius: 7px;
        padding: 12px; width: 180px; z-index: 10;
        box-shadow: 0 4px 12px #00000018;
    }
    .column-options label {
        display: block; font-size: 12px; margin: 8px 0;
    }
    .column-menu:hover .column-options { display: block; }
    .table-wrapper { width: 100%; overflow-x: auto; }
    table {
        width: 100%; border-collapse: collapse; table-layout: fixed;
        font-size: 13px;
    }
    thead { background: #f1f5f9; }
    th {
        height: 40px; padding: 8px 14px; color: #344054;
        font-weight: 650; text-align: left;
        border-bottom: 1px solid #dce2ea; white-space: nowrap;
    }
    td {
        height: 40px; padding: 7px 14px;
        border-bottom: 1px solid #e9edf2; text-align: left;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    tbody tr:nth-child(even) { background: #f8fafc; }
    tbody tr:hover { background: #edf4ff; }
    .numeric {
        text-align: right; font-family: "Roboto Mono", "Consolas", monospace;
        font-variant-numeric: tabular-nums;
    }
    .rate { font-weight: 550; }
    .sort-btn {
        border: none; background: transparent; padding: 0;
        font-size: 13px; font-weight: 650; color: #344054;
    }
    .sort-btn:hover { background: transparent; color: #2563eb; }
    mark { background: #fef08a; color: #111827; border-radius: 2px; }
    .footer {
        display: flex; justify-content: space-between; padding: 12px 4px;
        font-size: 12px; color: #64748b;
    }
    @media (max-width: 600px) {
        .toolbar { align-items: stretch; }
        .search-box { width: 100%; }
        .right-tools { justify-content: flex-end; }
        th, td { padding-left: 8px; padding-right: 8px; }
    }
    </style>
    </head>
    <body>
    <div class="toolbar">
        <input type="text" id="search" class="search-box"
            placeholder="Search items or status..." oninput="searchTable()">
        <div class="right-tools">
            <div class="column-menu">
                <button type="button">Columns ▼</button>
                <div class="column-options">
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(0, this.checked)"> S.No</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(1, this.checked)"> Items</label>
                    <label><input type="checkbox" checked
                        onchange="toggleColumn(2, this.checked)"> Rate/Unit</label>
                </div>
            </div>
        </div>
    </div>
    <div class="table-wrapper">
    <table id="itemsTable">
        <thead><tr>
            <th><button class="sort-btn" onclick="sortTable(0, 'number')">S.No ↕</button></th>
            <th><button class="sort-btn" onclick="sortTable(1, 'text')">Items ↕</button></th>
            <th style="text-align:right">
                <button class="sort-btn" onclick="sortTable(2, 'number')">Rate/Unit (Rs.) ↕</button>
            </th>
        </tr></thead>
        <tbody>
    """ + rows + """
        </tbody>
    </table>
    </div>
    <div class="footer">
        <span id="recordCount"></span><span>Interactive Table</span>
    </div>
    <script>
    const table = document.getElementById("itemsTable");
    let sortDirections = {};

    function updateCount() {
        const visible = [...table.tBodies[0].rows]
            .filter(row => row.style.display !== "none").length;
        document.getElementById("recordCount").innerText =
            "Total " + visible + " items";
    }

    function searchTable() {
        const query = document.getElementById("search").value.toLowerCase();
        [...table.tBodies[0].rows].forEach(row => {
            const text = [...row.querySelectorAll("x")].map(cell => cell.textContent).join(" ").toLowerCase();
            row.style.display = text.includes(query) ? "" : "none";
            row.querySelectorAll("x").forEach(cell => {
                if (!cell.dataset.original) cell.dataset.original = cell.innerHTML;
                cell.innerHTML = cell.dataset.original;
                if (query && cell.innerText.toLowerCase().includes(query)) {
                    const escaped = query.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");
                    const regex = new RegExp("(" + escaped + ")", "gi");
                    cell.innerHTML = cell.innerHTML.replace(regex, "<mark>$1</mark>");
                }
            });
        });
        updateCount();
    }

    function sortTable(column, type) {
        const tbody = table.tBodies[0];
        const rows = [...tbody.rows];
        sortDirections[column] = !sortDirections[column];
        rows.sort((a, b) => {
            let x = a.cells[column].innerText.trim();
            let y = b.cells[column].innerText.trim();
            if (type === "number") {
                x = parseFloat(x.replace(/,/g, "")) || 0;
                y = parseFloat(y.replace(/,/g, "")) || 0;
            } else {
                x = x.toLowerCase();
                y = y.toLowerCase();
            }
            const result = x > y ? 1 : x < y ? -1 : 0;
            return sortDirections[column] ? result : -result;
        });
        rows.forEach(row => tbody.appendChild(row));
        searchTable();
    }

    function toggleColumn(column, show) {
        [...table.rows].forEach(row => {
            row.cells[column].style.display = show ? "" : "none";
        });
    }

    updateCount();
    </script>
    </body>
    </html>
    """

    height = 105 + (len(view_df) * 40)
    components.html(html_code, height=height, scrolling=False)

def display_ad():
    df = load_ad()
    if df is not None and not df.empty:
        st.markdown(f"""<div class="ad-container">
            <div class="ad-text">
              📢 Special Announcement! | New Schedule Available |
              Check the Latest Updates | Thank You for Visiting!
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        
def feedback_form():
    with st.form("feedback_form"):
        name = st.text_input("Your Name",required=True)
        email = st.text_input("Email Address",placeholder=None,type="email")
        category = st.selectbox(
            "Feedback Category",
            ["General", "Suggestion", "Complaint"],
        )
        message = st.text_area("Your Feedback",required=True)
        submit = st.form_submit_button("Submit Feedback",type="primary")
        if submit:
            if name and message:
                add_fb(name=name,mail=email,category=category,feedback=message)
                
            else:
                st.warning("Please enter your name and feedback.")
                time.sleep(2)
            st.rerun()
