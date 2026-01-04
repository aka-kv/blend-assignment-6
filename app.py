from flask import Flask, render_template, jsonify
import psycopg2
import pandas as pd
import os

app = Flask(__name__)

# Database connection
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'postgres'),
    'database': os.getenv('DB_NAME', 'sales_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'kv2k04'),
    'port': os.getenv('DB_PORT', '5432')
}

def get_db_connection():
    """Create database connection"""
    return psycopg2.connect(**DB_CONFIG)

def init_database():
    """Initialize database and load CSV data"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id SERIAL PRIMARY KEY,
                date DATE,
                amount DECIMAL(10, 2),
                order_id VARCHAR(255),
                qty INTEGER,
                ship_state VARCHAR(255),
                category VARCHAR(255),
                status VARCHAR(100),
                b2b BOOLEAN
            )
        """)
        
        # Check if data already loaded
        cursor.execute("SELECT COUNT(*) FROM sales")
        count = cursor.fetchone()[0]
        
        if count == 0:
            print("Loading CSV data into database...")
            df = pd.read_csv('/app/data/Amazon Sale Report.csv')
            
            # Clean column names
            df.columns = df.columns.str.strip()
            print(f"CSV Columns: {list(df.columns)}")
            
            # Convert data types
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            df['Qty'] = pd.to_numeric(df['Qty'], errors='coerce').fillna(0).astype(int)
            
            # Handle B2B column
            if 'B2B' in df.columns:
                df['B2B'] = df['B2B'].fillna(False).astype(bool)
            else:
                df['B2B'] = False
            
            # Drop rows where Amount is NULL (can't calculate KPIs without amount)
            df = df.dropna(subset=['Amount'])
            
            # Insert data
            for _, row in df.iterrows():
                cursor.execute("""
                    INSERT INTO sales (date, amount, order_id, qty, ship_state, category, status, b2b)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    row.get('Date'),
                    float(row.get('Amount', 0)),
                    row.get('Order ID'),
                    int(row.get('Qty', 0)),
                    row.get('ship-state'),
                    row.get('Category'),
                    row.get('Status'),
                    bool(row.get('B2B', False))
                ))
            
            conn.commit()
            print(f"Loaded {len(df)} records into database")
        else:
            print(f"Database already has {count} records")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error initializing database: {e}")

@app.route('/')
def index():
    """Home page with analytics dashboard"""
    return render_template('index.html')

@app.route('/api/kpis')
def get_kpis():
    """Get key performance indicators"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Total Revenue
        cursor.execute("SELECT SUM(amount) FROM sales")
        total_revenue = float(cursor.fetchone()[0] or 0)
        
        # Total Orders
        cursor.execute("SELECT COUNT(*) FROM sales")
        total_orders = cursor.fetchone()[0]
        
        # Average Order Value
        cursor.execute("SELECT AVG(amount) FROM sales")
        avg_order_value = float(cursor.fetchone()[0] or 0)
        
        # Total Units Sold
        cursor.execute("SELECT SUM(qty) FROM sales")
        total_units = cursor.fetchone()[0] or 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_revenue': round(total_revenue, 2),
            'total_orders': total_orders,
            'avg_order_value': round(avg_order_value, 2),
            'total_units': total_units
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/top-states')
def get_top_states():
    """Get top 5 states by revenue"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT ship_state, SUM(amount) as revenue
            FROM sales
            WHERE ship_state IS NOT NULL
            GROUP BY ship_state
            ORDER BY revenue DESC
            LIMIT 5
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([
            {'state': row[0], 'revenue': float(row[1])}
            for row in results
        ])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/top-categories')
def get_top_categories():
    """Get top 5 categories by revenue"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT category, SUM(amount) as revenue
            FROM sales
            WHERE category IS NOT NULL
            GROUP BY category
            ORDER BY revenue DESC
            LIMIT 5
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([
            {'category': row[0], 'revenue': float(row[1])}
            for row in results
        ])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status-breakdown')
def get_status_breakdown():
    """Get order status breakdown"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM sales
            GROUP BY status
            ORDER BY count DESC
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([
            {'status': row[0], 'count': row[1]}
            for row in results
        ])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Initialize database on startup
    init_database()
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
