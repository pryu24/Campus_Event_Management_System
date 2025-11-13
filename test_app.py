# =====================================================
# FIRST: TEST THIS SINGLE FILE VERSION
# Save as: test_app.py
# Run: streamlit run test_app.py
# =====================================================

import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd

# Page config
st.set_page_config(page_title="University Fest Manager", layout="wide")

# Database connection function
@st.cache_resource
def get_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            port=3306,
            database='University_Fest',
            user='root',
            password='priy@2005'  # CHANGE THIS
        )
        return connection
    except Error as e:
        st.error(f"❌ Database Connection Error: {e}")
        return None

# Test connection
connection = get_connection()
if connection:
    st.success("✅ Database Connected Successfully!")
else:
    st.error("❌ Failed to connect to database. Check your credentials in the code.")
    st.stop()

# Sidebar
st.sidebar.title("🎉 University Fest Manager")
page = st.sidebar.radio("Navigate", [
    "🏠 Home",
    "📅 View Events", 
    "✍️ Register for Event",
    "🛒 Food Stalls",
    "👥 View Participants",
    "🔍 Complex Queries",
    "📊 Analytics",
    "⚙️ Admin - Add Event"
])

# =====================================================
# HOME PAGE
# =====================================================
if page == "🏠 Home":
    st.title("🎉 University Fest Management System")
    st.markdown("### Welcome to the Festival Management Portal")
    
    # Show metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Event")
        count = cursor.fetchone()[0]
        st.metric("📅 Total Events", count)
        cursor.close()
    
    with col2:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Registration")
        count = cursor.fetchone()[0]
        st.metric("✍️ Registrations", count)
        cursor.close()
    
    with col3:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Participant")
        count = cursor.fetchone()[0]
        st.metric("👥 Participants", count)
        cursor.close()
    
    with col4:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Stall")
        count = cursor.fetchone()[0]
        st.metric("🛒 Food Stalls", count)
        cursor.close()
    
    st.markdown("---")
    st.info("👈 Use the sidebar to navigate to different sections")

# =====================================================
# VIEW EVENTS PAGE
# =====================================================
elif page == "📅 View Events":
    st.title("📅 All Events")
    
    # Fetch and display events
    query = """
        SELECT e.Event_ID, e.Event_name, e.Price, t.Team_name,
               ec.Date_of_conduction, ec.Building
        FROM Event e
        JOIN Team t ON e.Team_ID = t.Team_ID
        LEFT JOIN Event_Conduction ec ON e.Event_ID = ec.Event_ID
        ORDER BY e.Event_name
    """
    
    df = pd.read_sql(query, connection)
    st.dataframe(df, use_container_width=True, height=400)
    
    st.markdown("---")
    
    # Event details section
    st.subheader("🔍 Get Detailed Event Information")
    event_id = st.number_input("Enter Event ID", min_value=1, step=1, value=1)
    
    if st.button("Get Event Details", type="primary"):
        cursor = connection.cursor(dictionary=True)
        cursor.callproc('GetEventFullDetails', [event_id])
        
        for result in cursor.stored_results():
            data = result.fetchall()
            if data:
                st.success("Event Details:")
                df_detail = pd.DataFrame(data)
                st.dataframe(df_detail, use_container_width=True)
            else:
                st.warning("No event found with this ID")
        cursor.close()

# =====================================================
# REGISTER FOR EVENT PAGE
# =====================================================
elif page == "✍️ Register for Event":
    st.title("✍️ Event Registration")
    
    st.markdown("### Register a Participant for an Event")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Show participants
        st.subheader("Available Participants")
        df_participants = pd.read_sql("SELECT SRN, Name, Department FROM Participant", connection)
        st.dataframe(df_participants, height=200)
        
        srn_input = st.text_input("Enter Participant SRN", placeholder="e.g., P001")
    
    with col2:
        # Show events
        st.subheader("Available Events")
        df_events = pd.read_sql("SELECT Event_ID, Event_name, Price FROM Event", connection)
        st.dataframe(df_events, height=200)
        
        event_id_input = st.number_input("Enter Event ID", min_value=1, step=1)
    
    # Auto-generate registration ID
    cursor = connection.cursor()
    cursor.execute("SELECT MAX(Registration_ID) FROM Registration")
    max_id = cursor.fetchone()[0]
    next_reg_id = (max_id + 1) if max_id else 201
    cursor.close()
    
    reg_id_input = st.number_input("Registration ID (auto-generated)", value=next_reg_id, min_value=1)
    
    if st.button("✅ Register Now", type="primary"):
        try:
            cursor = connection.cursor()
            cursor.callproc('RegisterParticipantForEvent', [reg_id_input, event_id_input, srn_input])
            connection.commit()
            st.success(f"🎉 Registration Successful! Registration ID: {reg_id_input}")
            st.balloons()
            cursor.close()
        except Error as e:
            st.error(f"Registration Failed: {e}")
    
    st.markdown("---")
    
    # Show all registrations
    st.subheader("📋 All Registrations")
    query = """
        SELECT r.Registration_ID, r.Event_ID, e.Event_name, 
               p.SRN, p.Name, p.Department, e.Price
        FROM Registration r
        JOIN Event e ON r.Event_ID = e.Event_ID
        JOIN Participant p ON r.SRN = p.SRN
        ORDER BY r.Registration_ID DESC
    """
    df_reg = pd.read_sql(query, connection)
    st.dataframe(df_reg, use_container_width=True, height=300)

# =====================================================
# FOOD STALLS PAGE
# =====================================================
elif page == "🛒 Food Stalls":
    st.title("🛒 Food Stalls & Menu")
    
    tab1, tab2 = st.tabs(["📋 Menu", "🛍️ Make Purchase"])
    
    with tab1:
        st.subheader("Food Menu")
        query = """
            SELECT s.Stall_name, i.Item_name, i.Item_type, si.Price, si.Quantity
            FROM Stall_Item si
            JOIN Stall s ON si.Stall_ID = s.Stall_ID
            JOIN Item i ON si.Item_ID = i.Item_ID
            ORDER BY s.Stall_name
        """
        df_menu = pd.read_sql(query, connection)
        st.dataframe(df_menu, use_container_width=True, height=400)
    
    with tab2:
        st.subheader("Make a Purchase")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            srn_purchase = st.text_input("Participant SRN", placeholder="e.g., P001")
        
        with col2:
            stall_id = st.number_input("Stall ID", min_value=1, step=1, value=1)
        
        with col3:
            item_id = st.number_input("Item ID", min_value=1, step=1, value=1)
        
        quantity = st.number_input("Quantity", min_value=1, max_value=10, value=1)
        
        # Show selected item info
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.Stall_name, i.Item_name, si.Price, si.Quantity as Available
            FROM Stall_Item si
            JOIN Stall s ON si.Stall_ID = s.Stall_ID
            JOIN Item i ON si.Item_ID = i.Item_ID
            WHERE si.Stall_ID = %s AND si.Item_ID = %s
        """, (stall_id, item_id))
        item_info = cursor.fetchone()
        cursor.close()
        
        if item_info:
            st.info(f"Selected: {item_info['Item_name']} from {item_info['Stall_name']} - ₹{item_info['Price']} (Stock: {item_info['Available']})")
        
        # Generate purchase ID
        cursor = connection.cursor()
        cursor.execute("SELECT MAX(Purchase_ID) FROM Purchase")
        max_id = cursor.fetchone()[0]
        next_purchase_id = (max_id + 1) if max_id else 2001
        cursor.close()
        
        if st.button("🛒 Complete Purchase", type="primary"):
            try:
                cursor = connection.cursor()
                # Check stock using function
                cursor.execute("SELECT IsItemAvailable(%s, %s, %s) as status", (stall_id, item_id, quantity))
                status = cursor.fetchone()[0]
                
                if status == 'Available':
                    # Process purchase
                    cursor.callproc('ProcessPurchase', [next_purchase_id, srn_purchase, stall_id, item_id, quantity, 0])
                    connection.commit()
                    st.success(f"✅ Purchase Successful! Purchase ID: {next_purchase_id}")
                    st.balloons()
                else:
                    st.error("❌ Item out of stock!")
                cursor.close()
            except Error as e:
                st.error(f"Purchase Failed: {e}")
        
        st.markdown("---")
        
        # Show purchase history
        st.subheader("📜 Recent Purchases")
        query = """
            SELECT pu.Purchase_ID, p.Name, s.Stall_name, i.Item_name, 
                   pu.Quantity, si.Price, (pu.Quantity * si.Price) as Total
            FROM Purchase pu
            JOIN Participant p ON pu.SRN = p.SRN
            JOIN Stall s ON pu.Stall_ID = s.Stall_ID
            JOIN Item i ON pu.Item_ID = i.Item_ID
            JOIN Stall_Item si ON pu.Stall_ID = si.Stall_ID AND pu.Item_ID = si.Item_ID
            ORDER BY pu.Purchase_ID DESC
            LIMIT 10
        """
        df_purchases = pd.read_sql(query, connection)
        st.dataframe(df_purchases, use_container_width=True)

# =====================================================
# VIEW PARTICIPANTS PAGE
# =====================================================
elif page == "👥 View Participants":
    st.title("👥 Participant Information")
    
    tab1, tab2 = st.tabs(["All Participants", "Participant Summary"])
    
    with tab1:
        query = """
            SELECT p.SRN, p.Name, p.Department, p.Semester, p.Gender,
                   COUNT(DISTINCT r.Event_ID) as Events_Registered
            FROM Participant p
            LEFT JOIN Registration r ON p.SRN = r.SRN
            GROUP BY p.SRN, p.Name, p.Department, p.Semester, p.Gender
            ORDER BY Events_Registered DESC
        """
        df = pd.read_sql(query, connection)
        st.dataframe(df, use_container_width=True, height=400)
    
    with tab2:
        st.subheader("Get Detailed Participant Summary")
        srn_summary = st.text_input("Enter Participant SRN", placeholder="e.g., P001")
        
        if st.button("Get Summary"):
            cursor = connection.cursor(dictionary=True)
            cursor.callproc('GetParticipantSummary', [srn_summary])
            
            for result in cursor.stored_results():
                data = result.fetchall()
                if data:
                    st.success("Participant Summary:")
                    info = data[0]
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Events Registered", info['Events_Registered'])
                    with col2:
                        st.metric("Total Purchases", info['Total_Purchases'])
                    with col3:
                        st.metric("Total Spending", f"₹{info['Total_Spending']}")
                    
                    st.json(info)
                else:
                    st.warning("Participant not found")
            cursor.close()

# =====================================================
# COMPLEX QUERIES PAGE
# =====================================================
elif page == "🔍 Complex Queries":
    st.title("🔍 Complex SQL Queries Demo")
    st.markdown("### Demonstrating Nested Queries, Joins, and Aggregates")
    
    query_type = st.selectbox("Select Query Type", [
        "Query 1: Events with Above-Average Registration (NESTED)",
        "Query 2: Participants in All Tech Crew Events (NESTED)",
        "Query 3: Event Details with Team & Venue (JOIN)",
        "Query 4: Registration Details (JOIN)",
        "Query 5: Stall Revenue Analysis (AGGREGATE)",
        "Query 6: Department Popularity (AGGREGATE)"
    ])
    
    if "Query 1" in query_type:
        st.subheader("📊 Events with Above-Average Registration")
        st.info("This query finds events that have MORE registrations than the average")
        
        query = """
            SELECT 
                e.Event_ID,
                e.Event_name,
                COUNT(r.SRN) AS Registration_Count
            FROM Event e
            LEFT JOIN Registration r ON e.Event_ID = r.Event_ID
            GROUP BY e.Event_ID, e.Event_name
            HAVING COUNT(r.SRN) > (
                SELECT AVG(reg_count)
                FROM (
                    SELECT COUNT(*) AS reg_count
                    FROM Registration
                    GROUP BY Event_ID
                ) AS avg_registrations
            )
        """
        
        if st.button("Run Query 1"):
            df = pd.read_sql(query, connection)
            if not df.empty:
                st.success(f"Found {len(df)} events with above-average registration!")
                st.dataframe(df, use_container_width=True)
                
                # Show average for comparison
                cursor = connection.cursor()
                cursor.execute("""
                    SELECT AVG(reg_count) as avg_reg
                    FROM (SELECT COUNT(*) AS reg_count FROM Registration GROUP BY Event_ID) AS counts
                """)
                avg = cursor.fetchone()[0]
                st.metric("Average Registrations per Event", f"{avg:.2f}")
                cursor.close()
            else:
                st.warning("No events found with above-average registration")
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")
    
    elif "Query 2" in query_type:
        st.subheader("👥 Participants in All Tech Crew Events")
        st.info("Finds participants who registered for EVERY event organized by Tech Crew (Team ID: 7)")
        
        # First show Tech Crew events
        st.markdown("**Tech Crew Events:**")
        tech_events = pd.read_sql("SELECT Event_ID, Event_name FROM Event WHERE Team_ID = 7", connection)
        st.dataframe(tech_events, use_container_width=True)
        
        query = """
            SELECT p.SRN, p.Name, p.Department
            FROM Participant p
            WHERE NOT EXISTS (
                SELECT e.Event_ID
                FROM Event e
                WHERE e.Team_ID = 7
                AND NOT EXISTS (
                    SELECT r.Event_ID
                    FROM Registration r
                    WHERE r.SRN = p.SRN AND r.Event_ID = e.Event_ID
                )
            )
        """
        
        if st.button("Run Query 2"):
            df = pd.read_sql(query, connection)
            if not df.empty:
                st.success(f"Found {len(df)} participant(s) who registered for ALL Tech Crew events!")
                st.dataframe(df, use_container_width=True)
            else:
                st.warning("No participants registered for all Tech Crew events")
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")
    
    elif "Query 3" in query_type:
        st.subheader("📅 Event Details with Team & Venue")
        st.info("Shows complete event information using multi-table JOINs")
        
        query = """
            SELECT 
                e.Event_name,
                e.Price,
                t.Team_name AS Organizing_Team,
                t.Team_type,
                ec.Date_of_conduction,
                CONCAT(ec.Building, ', Floor ', ec.Floor, ', Room ', ec.Room_no) AS Venue
            FROM Event e
            INNER JOIN Team t ON e.Team_ID = t.Team_ID
            INNER JOIN Event_Conduction ec ON e.Event_ID = ec.Event_ID
            ORDER BY ec.Date_of_conduction
        """
        
        if st.button("Run Query 3"):
            df = pd.read_sql(query, connection)
            st.success(f"Retrieved {len(df)} events with complete details!")
            st.dataframe(df, use_container_width=True)
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")
    
    elif "Query 4" in query_type:
        st.subheader("📋 Registration Details")
        st.info("Shows participant registrations with full event details using 4-table JOIN")
        
        query = """
            SELECT 
                p.Name AS Participant_Name,
                p.Department,
                e.Event_name,
                e.Price,
                t.Team_name AS Organizing_Team,
                ec.Date_of_conduction
            FROM Registration r
            INNER JOIN Participant p ON r.SRN = p.SRN
            INNER JOIN Event e ON r.Event_ID = e.Event_ID
            INNER JOIN Team t ON e.Team_ID = t.Team_ID
            INNER JOIN Event_Conduction ec ON e.Event_ID = ec.Event_ID
            ORDER BY p.Name, ec.Date_of_conduction
        """
        
        if st.button("Run Query 4"):
            df = pd.read_sql(query, connection)
            st.success(f"Retrieved {len(df)} registration records!")
            st.dataframe(df, use_container_width=True)
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")
    
    elif "Query 5" in query_type:
        st.subheader("💰 Stall Revenue Analysis")
        st.info("Calculates sales statistics for each stall using AGGREGATE functions")
        
        query = """
            SELECT 
                s.Stall_name,
                COUNT(DISTINCT pu.Purchase_ID) AS Total_Sales,
                SUM(pu.Quantity) AS Items_Sold,
                SUM(si.Price * pu.Quantity) AS Total_Revenue,
                AVG(si.Price * pu.Quantity) AS Avg_Sale_Value
            FROM Stall s
            LEFT JOIN Purchase pu ON s.Stall_ID = pu.Stall_ID
            LEFT JOIN Stall_Item si ON pu.Stall_ID = si.Stall_ID AND pu.Item_ID = si.Item_ID
            GROUP BY s.Stall_ID, s.Stall_name
            ORDER BY Total_Revenue DESC
        """
        
        if st.button("Run Query 5"):
            df = pd.read_sql(query, connection)
            st.success("Revenue analysis complete!")
            
            col1, col2 = st.columns(2)
            with col1:
                total_rev = df['Total_Revenue'].sum()
                st.metric("Total Revenue (All Stalls)", f"₹{total_rev:.2f}")
            with col2:
                avg_rev = df['Total_Revenue'].mean()
                st.metric("Average Revenue per Stall", f"₹{avg_rev:.2f}")
            
            st.dataframe(df, use_container_width=True)
            
            # Bar chart
            st.bar_chart(df.set_index('Stall_name')['Total_Revenue'])
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")
    
    elif "Query 6" in query_type:
        st.subheader("🎓 Department Popularity Analysis")
        st.info("Shows event participation by department using AGGREGATE and GROUP BY")
        
        query = """
            SELECT 
                p.Department,
                COUNT(DISTINCT r.SRN) AS Unique_Participants,
                COUNT(r.Event_ID) AS Total_Registrations,
                ROUND(AVG(e.Price), 2) AS Avg_Event_Price
            FROM Registration r
            INNER JOIN Participant p ON r.SRN = p.SRN
            INNER JOIN Event e ON r.Event_ID = e.Event_ID
            GROUP BY p.Department
            ORDER BY Total_Registrations DESC
        """
        
        if st.button("Run Query 6"):
            df = pd.read_sql(query, connection)
            st.success(f"Analyzed {len(df)} departments!")
            st.dataframe(df, use_container_width=True)
            
            # Bar chart
            st.bar_chart(df.set_index('Department')['Total_Registrations'])
        
        with st.expander("📝 View SQL Code"):
            st.code(query, language="sql")

# =====================================================
# ANALYTICS PAGE
# =====================================================
elif page == "📊 Analytics":
    st.title("📊 Analytics Dashboard")
    
    # Most popular events
    st.subheader("🏆 Most Popular Events")
    query = """
        SELECT e.Event_name, COUNT(r.SRN) as Registrations
        FROM Event e
        LEFT JOIN Registration r ON e.Event_ID = r.Event_ID
        GROUP BY e.Event_ID, e.Event_name
        ORDER BY Registrations DESC
        LIMIT 5
    """
    df = pd.read_sql(query, connection)
    st.bar_chart(df.set_index('Event_name'))
    
    st.markdown("---")
    
    # Revenue analysis
    st.subheader("💰 Revenue by Event")
    query = """
        SELECT e.Event_name, e.Price, COUNT(r.SRN) as Registrations,
               (e.Price * COUNT(r.SRN)) as Revenue
        FROM Event e
        LEFT JOIN Registration r ON e.Event_ID = r.Event_ID
        GROUP BY e.Event_ID, e.Event_name, e.Price
        ORDER BY Revenue DESC
    """
    df_revenue = pd.read_sql(query, connection)
    st.dataframe(df_revenue, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Revenue", f"₹{df_revenue['Revenue'].sum()}")
    with col2:
        st.metric("Average Revenue", f"₹{df_revenue['Revenue'].mean():.2f}")

# =====================================================
# ADMIN PAGE
# =====================================================
elif page == "⚙️ Admin - Add Event":
    st.title("⚙️ Admin Panel - System Overview")
    
    # Show all events
    st.subheader("📋 All Events")
    df_events = pd.read_sql("""
        SELECT e.Event_ID, e.Event_name, e.Price, t.Team_name 
        FROM Event e 
        JOIN Team t ON e.Team_ID = t.Team_ID 
        ORDER BY e.Event_ID
    """, connection)
    st.dataframe(df_events, use_container_width=True, height=400)
    
    st.markdown("---")
    
    # System stats
    st.subheader("📊 System Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Event")
        st.metric("Events", cursor.fetchone()[0])
        cursor.close()
    
    with col2:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Participant")
        st.metric("Participants", cursor.fetchone()[0])
        cursor.close()
    
    with col3:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Registration")
        st.metric("Registrations", cursor.fetchone()[0])
        cursor.close()
    
    with col4:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Purchase")
        st.metric("Purchases", cursor.fetchone()[0])
        cursor.close()

# Footer
st.sidebar.markdown("---")
st.sidebar.info("💡 **Tip:** All changes are reflected in real-time from your MySQL database!")