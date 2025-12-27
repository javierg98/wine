import streamlit as st
import pandas as pd
from datetime import datetime
import sqlite3
import json

# Page config
st.set_page_config(page_title="Wine Rating App", page_icon="🍷", layout="wide")

# Database setup
DB_FILE = "wine_ratings.db"

def init_database():
    """Initialize SQLite database with tables"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create ratings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_name TEXT,
            wine_name TEXT,
            overall_rating INTEGER,
            would_recommend TEXT,
            aroma INTEGER,
            taste INTEGER,
            body INTEGER,
            finish INTEGER,
            complexity INTEGER,
            balance INTEGER,
            tasting_notes TEXT,
            food_pairing TEXT
        )
    ''')
    
    # Create config table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def load_ratings():
    """Load all ratings from database"""
    conn = sqlite3.connect(DB_FILE)
    query = "SELECT * FROM ratings ORDER BY timestamp DESC"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if len(df) > 0:
        return df.to_dict('records')
    return []

def save_rating(rating):
    """Save a single rating to database"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ratings (timestamp, user_name, wine_name, overall_rating,
                               would_recommend, aroma, taste, body, finish,
                               complexity, balance, tasting_notes, food_pairing)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            rating['timestamp'],
            rating['user_name'],
            rating['wine_name'],
            rating['overall_rating'],
            rating['would_recommend'],
            rating['aroma'],
            rating['taste'],
            rating['body'],
            rating['finish'],
            rating['complexity'],
            rating['balance'],
            rating['tasting_notes'],
            rating['food_pairing']
        ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Error saving rating: {e}")
        return False

def load_wines_config():
    """Load today's wine selection from database"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM config WHERE key = 'wines_for_today'")
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return json.loads(result[0])
        return []
    except Exception as e:
        return []

def save_wines_config(wines):
    """Save today's wine selection to database"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO config (key, value)
            VALUES ('wines_for_today', ?)
        ''', (json.dumps(wines),))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Error saving wine config: {e}")
        return False

def clear_all_ratings():
    """Clear all ratings from database"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ratings")
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Error clearing ratings: {e}")
        return False

# Initialize database
init_database()

# Initialize session state from database
if 'ratings' not in st.session_state:
    st.session_state.ratings = load_ratings()

if 'wines_for_today' not in st.session_state:
    st.session_state.wines_for_today = load_wines_config()

# Title
st.title("🍷 Wine Rating Application")
st.caption("💾 Data automatically saved to database")

# Sidebar for admin: Select wines for today
st.sidebar.header("Admin: Setup Today's Wines")
st.sidebar.write("Select which wines will be rated today:")

# Example wine list - you can modify this
available_wines = [
    "Cabernet Sauvignon - Napa Valley 2019",
    "Pinot Noir - Oregon 2020",
    "Chardonnay - Sonoma 2021",
    "Merlot - Washington 2018",
    "Sauvignon Blanc - New Zealand 2022",
    "Malbec - Argentina 2019",
    "Riesling - Germany 2021",
    "Syrah - Rhone Valley 2018"
]

# Admin can select wines for today
selected_wines = st.sidebar.multiselect(
    "Choose wines to rate today:",
    available_wines,
    default=st.session_state.wines_for_today
)

if st.sidebar.button("Set Today's Wine List"):
    st.session_state.wines_for_today = selected_wines
    if save_wines_config(selected_wines):
        st.sidebar.success(f"✅ Set {len(selected_wines)} wines for today!")
    else:
        st.sidebar.error("Failed to save wine list")

# Admin tools
st.sidebar.markdown("---")
st.sidebar.header("Admin Tools")

if st.sidebar.button("🔄 Reload Data"):
    st.session_state.ratings = load_ratings()
    st.session_state.wines_for_today = load_wines_config()
    st.sidebar.success("Data reloaded!")
    st.rerun()

if st.sidebar.button("🗑️ Clear All Ratings"):
    if st.sidebar.checkbox("⚠️ Confirm deletion (this cannot be undone)"):
        if clear_all_ratings():
            st.session_state.ratings = []
            st.sidebar.success("All ratings cleared!")
            st.rerun()

# Display instructions if no wines selected
if not st.session_state.wines_for_today:
    st.warning("⚠️ Please select wines for today in the sidebar first!")
    st.stop()

# Main rating form
st.header("Submit Your Wine Rating")

with st.form("wine_rating_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        # User name
        user_name = st.text_input("Your Name *", placeholder="Enter your name")
        
        # Wine selection
        wine_name = st.selectbox(
            "Select Wine to Rate *",
            st.session_state.wines_for_today
        )
    
    with col2:
        # Overall rating
        overall_rating = st.slider("Overall Rating *", 1, 10, 5)
        
        # Recommendation
        would_recommend = st.radio(
            "Would you recommend this wine? *",
            ["Yes", "No", "Maybe"]
        )
    
    st.subheader("Detailed Ratings")
    
    col3, col4, col5 = st.columns(3)
    
    with col3:
        aroma = st.slider("Aroma/Nose", 1, 10, 5)
        body = st.slider("Body", 1, 10, 5)
    
    with col4:
        taste = st.slider("Taste/Flavor", 1, 10, 5)
        finish = st.slider("Finish", 1, 10, 5)
    
    with col5:
        complexity = st.slider("Complexity", 1, 10, 5)
        balance = st.slider("Balance", 1, 10, 5)
    
    # Tasting notes
    st.subheader("Tasting Notes")
    tasting_notes = st.text_area(
        "Share your thoughts (optional)",
        placeholder="Describe flavors, aromas, or any observations...",
        height=100
    )
    
    # Food pairing suggestions
    food_pairing = st.text_input(
        "Food Pairing Suggestions (optional)",
        placeholder="e.g., Grilled steak, aged cheese..."
    )
    
    # Submit button
    submitted = st.form_submit_button("Submit Rating", use_container_width=True)
    
    if submitted:
        if not user_name:
            st.error("Please enter your name!")
        else:
            # Create rating entry
            rating_entry = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "user_name": user_name,
                "wine_name": wine_name,
                "overall_rating": overall_rating,
                "would_recommend": would_recommend,
                "aroma": aroma,
                "taste": taste,
                "body": body,
                "finish": finish,
                "complexity": complexity,
                "balance": balance,
                "tasting_notes": tasting_notes,
                "food_pairing": food_pairing
            }
            
            # Save to database
            if save_rating(rating_entry):
                st.session_state.ratings = load_ratings()  # Reload from DB
                st.success(f"✅ Thank you, {user_name}! Your rating for {wine_name} has been saved.")
                st.rerun()
            else:
                st.error("Failed to save rating. Please try again.")

# Display all ratings
if st.session_state.ratings:
    st.header("📊 All Ratings")
    
    # Convert to DataFrame
    df = pd.DataFrame(st.session_state.ratings)
    
    # Summary statistics
    st.subheader("Summary Statistics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Ratings", len(df))
    with col2:
        st.metric("Average Overall Rating", f"{df['overall_rating'].mean():.1f}/10")
    with col3:
        st.metric("Unique Raters", df['user_name'].nunique())
    
    # Ratings by wine
    st.subheader("Ratings by Wine")
    wine_summary = df.groupby('wine_name').agg({
        'overall_rating': ['mean', 'count'],
        'would_recommend': lambda x: (x == 'Yes').sum()
    }).round(1)
    wine_summary.columns = ['Avg Rating', 'Total Ratings', 'Recommendations']
    st.dataframe(wine_summary, use_container_width=True)
    
    # Detailed ratings table
    st.subheader("Detailed Ratings")
    display_df = df[['timestamp', 'user_name', 'wine_name', 'overall_rating', 
                     'would_recommend', 'aroma', 'taste', 'body', 'finish', 
                     'complexity', 'balance', 'tasting_notes']]
    st.dataframe(display_df, use_container_width=True)
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Ratings as CSV",
        data=csv,
        file_name=f"wine_ratings_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.caption("Wine Rating App | Built with Streamlit 🍷 | SQLite Database Storage")