# Didnegar Analytics Dashboard

A comprehensive e-commerce analytics dashboard built with **Python Dash** that provides insights into customer behavior, sales performance, product analytics, and marketing effectiveness for **Didnegar's WooCommerce platform**.

![Sales Analytics](images/sales_analytics.png)
![Customer Analytics](images/customer_analytics.png)
![Product Analytics](images/product_analytics.png)
![Marketing Analytics](images/marketing_analytics.png)
---

## 🚀 Features

### 📈 Sales Analytics
- Monthly revenue trends and performance metrics  
- Average order value (AOV) monitoring  
- Product and category performance analysis  
- Customer cohort analysis and purchase patterns  

### 📊 Customer Analytics
- Customer engagement metrics and form submission trends  
- High-value customer identification and profiling  
- Behavioral segmentation analysis  
- Customer lifetime value (CLV) tracking  

### 🛍️ Product Analytics
- Inventory stock level monitoring  
- Category performance tracking  
- Product attribute popularity analysis  
- Advanced product search functionality  

### 📢 Marketing Analytics
- Coupon redemption trends and effectiveness  
- Loyalty program engagement metrics  
- Top performing coupons analysis  
- Customer loyalty tracking  

---

## 🛠 Technology Stack
- **Backend Framework:** Python Dash / Flask  
- **Data Processing:** Pandas, NumPy  
- **Visualization:** Plotly, Dash Bootstrap Components  
- **Database:** MySQL with SQLAlchemy ORM  
- **Styling:** Custom CSS with RTL support (Persian language)  
- **Deployment:** Docker-ready configuration  

---

## 📦 Installation

### Prerequisites
- Python 3.8+  
- MySQL 5.7+  
- Git  

### Setup Instructions

```bash
# Clone the repository
git clone https://github.com/your-username/didnegar-analytics-dashboard.git
cd didnegar-analytics-dashboard

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your database credentials:
# DB_HOST=your_mysql_host
# DB_USER=your_mysql_user
# DB_PASS=your_mysql_password

# Run the application
python app.py
```

👉 Access the dashboard at: [http://localhost:8050](http://localhost:8050)

---

## 📊 Usage

### Navigation
The dashboard is organized into four main sections:
- **Customer Analytics**: User engagement and segmentation  
- **Sales Analytics**: Revenue and order analysis  
- **Product Analytics**: Inventory and category performance  
- **Marketing Analytics**: Campaign and loyalty tracking  

### Features
- Year filtering for historical data  
- Interactive charts with tooltips  
- Data export (Excel reports)  
- Product search functionality  
- Responsive design (desktop, tablet, mobile)  

### Data Interpretation
- Real-time updates based on filters  
- Color-coded indicators (green = positive, red = negative)  
- Hover for detailed numerical values  

---

## 📂 Project Structure
```
didnegar-analytics-dashboard/
├── app.py                 # Main application entry point
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── db/
│   ├── connection.py      # Database connection setup
│   └── queries.py         # SQL queries and data functions
├── components/
│   └── metrics.py         # Reusable metric card component
├── core/
│   └── common_styling_constants.py  # Style constants and themes
└── pages/
    ├── customer.py        # Customer analytics dashboard
    ├── sales.py           # Sales analytics dashboard
    ├── product.py         # Product analytics dashboard
    └── marketing.py       # Marketing analytics dashboard
```

---

## ⚙️ Configuration

### Database Connection
The application uses the following environment variables:
- `DB_HOST` → MySQL server hostname  
- `DB_USER` → MySQL username  
- `DB_PASS` → MySQL password  

### Customization
- Modify **`core/common_styling_constants.py`** to change colors/themes  
- Add new queries in **`db/queries.py`** for extra analytics  
- Create new dashboard pages under **`pages/`**  

---

## 📜 License
This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.  

---

## 🙏 Acknowledgments
- Built with [Plotly Dash](https://dash.plotly.com/)  
- Data visualization powered by **Plotly**  
- UI components from **Dash Bootstrap Components**  
- Database operations with **SQLAlchemy**  

> ⚠️ **Note:** This dashboard is specifically designed for **Didnegar's WooCommerce data structure**.  
Modifications may be required for other e-commerce platforms.

> ⚠️ **Disclaimer:**
This project is a **sanitized**, **portfolio-safe** version of a real-world analytics dashboard.
- All database schemas and queries have been **generalized**.
- Any PII fields (emails, phone numbers, customer names) have been **removed** or **anonymized**.
- No sensitive company information is included.