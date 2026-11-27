import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from streamlit_option_menu import option_menu


st.set_page_config(page_title="Flipkart Product Analytics", layout="wide")

# ---------------- MySQL connection ----------------
# change these to your own MySQL details
user = "root"
password = "YOUR PASSWORD"
host = "localhost"
database = "flipkart_db"

engine = create_engine(f"mysql+pymysql://{user}:{password}@{host}/{database}")

blue = "#2874F0"


def run_query(query):
    return pd.read_sql(query, engine)


@st.cache_data
def load_products():
    return run_query("SELECT * FROM flipkart_products")


def get_rating_category(rating):
    if rating >= 4.5:
        return "Excellent"
    elif rating >= 4.0:
        return "Good"
    else:
        return "Average"


def get_discount_range(p):
    if p <= 20:
        return "0-20%"
    elif p <= 40:
        return "21-40%"
    elif p <= 60:
        return "41-60%"
    elif p <= 80:
        return "61-80%"
    else:
        return "81-100%"


# ---------------- Sidebar menu ----------------
with st.sidebar:
    page = option_menu(
        "Flipkart Analytics",
        ["Dashboard", "Data Explorer", "Analysis", "SQL Queries", "CRUD Operations"],
        icons=["speedometer2", "table", "bar-chart", "code-square", "pencil-square"],
        default_index=0,
    )


# ======================================================
# DASHBOARD
# ======================================================
if page == "Dashboard":
    st.title("Flipkart Product Dashboard")

    kpi = run_query("""
        SELECT COUNT(*) AS total_products,
               ROUND(AVG(rating), 2) AS avg_rating,
               ROUND(AVG(discount_percentage), 2) AS avg_discount,
               ROUND(AVG(retail_price), 2) AS avg_price,
               SUM(stock_status = 'Out of Stock') AS out_of_stock
        FROM flipkart_products
    """)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Products", f"{kpi['total_products'][0]:,}")
    col2.metric("Average Rating", kpi["avg_rating"][0])
    col3.metric("Average Discount", f"{kpi['avg_discount'][0]}%")
    col4.metric("Average Retail Price", f"₹{kpi['avg_price'][0]:,.0f}")
    col5.metric("Out of Stock", f"{int(kpi['out_of_stock'][0]):,}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        df = run_query("""
            SELECT category, COUNT(*) AS products
            FROM flipkart_products
            GROUP BY category
            ORDER BY products DESC
        """)
        fig = px.bar(df, x="category", y="products", title="Products by Category",
                     color_discrete_sequence=[blue], text_auto=True)
        st.plotly_chart(fig)

    with col2:
        df = run_query("""
            SELECT stock_status, COUNT(*) AS products
            FROM flipkart_products
            GROUP BY stock_status
        """)
        fig = px.pie(df, names="stock_status", values="products", hole=0.5,
                     title="Stock Status", color_discrete_sequence=[blue, "#FFC200", "#E04B4B"])
        st.plotly_chart(fig)

    col1, col2 = st.columns(2)

    with col1:
        df = run_query("""
            SELECT sub_category, COUNT(*) AS products
            FROM flipkart_products
            GROUP BY sub_category
            ORDER BY products
        """)
        fig = px.bar(df, x="products", y="sub_category", orientation="h",
                     title="Products by Sub Category", color_discrete_sequence=[blue])
        st.plotly_chart(fig)

    with col2:
        df = run_query("""
            SELECT rating_category, COUNT(*) AS products
            FROM flipkart_products
            GROUP BY rating_category
        """)
        fig = px.pie(df, names="rating_category", values="products", hole=0.5,
                     title="Rating Category", color_discrete_sequence=[blue, "#FFC200", "#9EC1FA"])
        st.plotly_chart(fig)


# ======================================================
# DATA EXPLORER
# ======================================================
elif page == "Data Explorer":
    st.title("Data Explorer")

    df = load_products()

    st.sidebar.header("Filters")

    category = st.sidebar.multiselect("Category", sorted(df["category"].unique()))
    if category:
        df = df[df["category"].isin(category)]

    sub_category = st.sidebar.multiselect("Sub Category", sorted(df["sub_category"].unique()))
    if sub_category:
        df = df[df["sub_category"].isin(sub_category)]

    brand = st.sidebar.multiselect("Brand", sorted(df["brand"].unique()))
    if brand:
        df = df[df["brand"].isin(brand)]

    seller = st.sidebar.multiselect("Seller", sorted(df["seller_name"].unique()))
    if seller:
        df = df[df["seller_name"].isin(seller)]

    stock = st.sidebar.multiselect("Stock Status", sorted(df["stock_status"].unique()))
    if stock:
        df = df[df["stock_status"].isin(stock)]

    rating = st.sidebar.slider("Rating", 0.0, 5.0, (0.0, 5.0), 0.1)
    df = df[(df["rating"] >= rating[0]) & (df["rating"] <= rating[1])]

    price = st.sidebar.slider("Retail Price", 0, 150000, (0, 150000), 1000)
    df = df[(df["retail_price"] >= price[0]) & (df["retail_price"] <= price[1])]

    discount = st.sidebar.slider("Discount %", 0, 100, (0, 100))
    df = df[(df["discount_percentage"] >= discount[0]) & (df["discount_percentage"] <= discount[1])]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Products", f"{len(df):,}")
    if len(df) > 0:
        col2.metric("Average Rating", round(df["rating"].mean(), 2))
        col3.metric("Average Discount", f"{round(df['discount_percentage'].mean(), 2)}%")
        col4.metric("Average Price", f"₹{df['retail_price'].mean():,.0f}")

    st.dataframe(df, hide_index=True)

    st.download_button("Download as CSV", df.to_csv(index=False), "filtered_products.csv", "text/csv")


# ======================================================
# ANALYSIS
# ======================================================
elif page == "Analysis":
    st.title("Analysis")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Product", "Category", "Brand", "Pricing & Discount", "Seller"])

    # ---------- Product ----------
    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Top 10 Rated Products (most reviews)")
            df = run_query("""
                SELECT product_name, brand, rating, num_reviews
                FROM flipkart_products
                ORDER BY rating DESC, num_reviews DESC
                LIMIT 10
            """)
            st.dataframe(df, hide_index=True)

        with col2:
            st.subheader("Top 10 Most Reviewed Products")
            df = run_query("""
                SELECT product_name, brand, rating, num_reviews
                FROM flipkart_products
                ORDER BY num_reviews DESC
                LIMIT 10
            """)
            st.dataframe(df, hide_index=True)

        df = run_query("SELECT rating, num_reviews FROM flipkart_products ORDER BY RAND() LIMIT 3000")
        fig = px.scatter(df, x="rating", y="num_reviews", opacity=0.4,
                         title="Rating vs Number of Reviews (3000 random products)",
                         color_discrete_sequence=[blue])
        st.plotly_chart(fig)

    # ---------- Category ----------
    with tab2:
        df = run_query("""
            SELECT category, sub_category, COUNT(*) AS products,
                   ROUND(AVG(rating), 2) AS avg_rating,
                   ROUND(AVG(discount_percentage), 2) AS avg_discount
            FROM flipkart_products
            GROUP BY category, sub_category
            ORDER BY category, products DESC
        """)

        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(df, x="sub_category", y="products", color="category",
                         title="Products by Category and Sub Category")
            st.plotly_chart(fig)
        with col2:
            fig = px.bar(df.sort_values("avg_rating"), x="avg_rating", y="sub_category",
                         orientation="h", title="Average Rating by Sub Category",
                         color_discrete_sequence=[blue], range_x=[3.9, 4.05])
            st.plotly_chart(fig)

        st.dataframe(df, hide_index=True)

    # ---------- Brand ----------
    with tab3:
        df = run_query("""
            SELECT brand, COUNT(*) AS products,
                   ROUND(AVG(rating), 2) AS avg_rating,
                   ROUND(AVG(retail_price), 2) AS avg_price,
                   ROUND(AVG(discount_percentage), 2) AS avg_discount
            FROM flipkart_products
            GROUP BY brand
            ORDER BY products DESC
        """)

        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(df, x="brand", y="products", title="Products by Brand",
                         color_discrete_sequence=[blue])
            st.plotly_chart(fig)
        with col2:
            fig = px.bar(df.sort_values("avg_discount"), x="avg_discount", y="brand",
                         orientation="h", title="Average Discount % by Brand",
                         color_discrete_sequence=[blue])
            st.plotly_chart(fig)

        st.dataframe(df, hide_index=True)

    # ---------- Pricing & Discount ----------
    with tab4:
        df = run_query("""
            SELECT category,
                   ROUND(AVG(retail_price), 2) AS avg_retail_price,
                   ROUND(AVG(discount_price), 2) AS avg_discount_price
            FROM flipkart_products
            GROUP BY category
        """)
        df = df.melt(id_vars="category", var_name="price_type", value_name="average_price")

        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(df, x="category", y="average_price", color="price_type", barmode="group",
                         title="Average Retail vs Discount Price by Category")
            st.plotly_chart(fig)
        with col2:
            df = run_query("""
                SELECT discount_range, COUNT(*) AS products
                FROM flipkart_products
                GROUP BY discount_range
                ORDER BY discount_range
            """)
            fig = px.bar(df, x="discount_range", y="products", title="Products by Discount Range",
                         color_discrete_sequence=[blue], text_auto=True)
            st.plotly_chart(fig)

        st.subheader("Top 10 Products by Discount Amount")
        df = run_query("""
            SELECT product_name, retail_price, discount_price, discount_amount, discount_percentage
            FROM flipkart_products
            ORDER BY discount_amount DESC
            LIMIT 10
        """)
        st.dataframe(df, hide_index=True)

    # ---------- Seller ----------
    with tab5:
        df = run_query("""
            SELECT seller_name, COUNT(*) AS products,
                   ROUND(AVG(rating), 2) AS avg_rating,
                   SUM(num_reviews) AS total_reviews
            FROM seller_performance
            GROUP BY seller_name
            ORDER BY products DESC
        """)

        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(df, x="seller_name", y="products", title="Products by Seller",
                         color_discrete_sequence=[blue])
            st.plotly_chart(fig)
        with col2:
            discount = run_query("""
                SELECT seller_name, ROUND(AVG(discount_percentage), 2) AS avg_discount
                FROM flipkart_products
                GROUP BY seller_name
                ORDER BY avg_discount
            """)
            fig = px.bar(discount, x="avg_discount", y="seller_name", orientation="h",
                         title="Average Discount % by Seller", color_discrete_sequence=[blue],
                         range_x=[45, 51])
            st.plotly_chart(fig)

        stock = run_query("""
            SELECT seller_name, stock_status, COUNT(*) AS products
            FROM flipkart_products
            GROUP BY seller_name, stock_status
        """)
        fig = px.bar(stock, x="seller_name", y="products", color="stock_status",
                     title="Stock Status by Seller",
                     color_discrete_map={"In Stock": blue, "Limited Stock": "#FFC200", "Out of Stock": "#E04B4B"})
        st.plotly_chart(fig)

        st.subheader("Seller Performance")
        st.dataframe(df, hide_index=True)


# ======================================================
# SQL QUERIES
# ======================================================
elif page == "SQL Queries":
    st.title("SQL Query Explorer")

    # view used in the last query
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE OR REPLACE VIEW seller_summary AS
            SELECT seller_name,
                   ROUND(AVG(rating), 2) AS seller_avg_rating,
                   SUM(num_reviews) AS seller_total_reviews
            FROM seller_performance
            GROUP BY seller_name
        """))

    queries = {
        "1. Total products and average rating":
            """SELECT COUNT(*) AS total_products, ROUND(AVG(rating), 2) AS avg_rating
FROM flipkart_products""",

        "2. Min, max and average retail price":
            """SELECT MIN(retail_price) AS min_price, MAX(retail_price) AS max_price,
       ROUND(AVG(retail_price), 2) AS avg_price
FROM flipkart_products""",

        "3. Min, max and average calculated discount %":
            """SELECT ROUND(MIN((retail_price - discount_price) / retail_price * 100), 2) AS min_discount,
       ROUND(MAX((retail_price - discount_price) / retail_price * 100), 2) AS max_discount,
       ROUND(AVG((retail_price - discount_price) / retail_price * 100), 2) AS avg_discount
FROM flipkart_products""",

        "4. Products with discount more than 30%":
            """SELECT product_id, product_name, retail_price, discount_price,
       ROUND((retail_price - discount_price) / retail_price * 100, 2) AS calc_discount
FROM flipkart_products
WHERE (retail_price - discount_price) / retail_price * 100 > 30""",

        "5. Products with rating 4.0 or higher":
            """SELECT product_id, product_name, brand, rating, num_reviews
FROM flipkart_products
WHERE rating >= 4.0
ORDER BY rating DESC""",

        "6. Products in each category and sub category":
            """SELECT category, sub_category, COUNT(*) AS total_products
FROM flipkart_products
GROUP BY category, sub_category
ORDER BY category, total_products DESC""",

        "7. Average discount % by category":
            """SELECT category,
       ROUND(AVG((retail_price - discount_price) / retail_price * 100), 2) AS avg_discount
FROM flipkart_products
GROUP BY category
ORDER BY avg_discount DESC""",

        "8. Categories with more than 100 products":
            """SELECT category, COUNT(*) AS total_products
FROM flipkart_products
GROUP BY category
HAVING COUNT(*) > 100""",

        "9. Brands with more than 10 products":
            """SELECT brand, COUNT(*) AS total_products
FROM flipkart_products
GROUP BY brand
HAVING COUNT(*) > 10
ORDER BY total_products DESC""",

        "10. Top 10 products by discount %":
            """SELECT product_id, product_name, retail_price, discount_price,
       ROUND((retail_price - discount_price) / retail_price * 100, 2) AS calc_discount
FROM flipkart_products
ORDER BY calc_discount DESC
LIMIT 10""",

        "11. Sellers by average rating and total reviews":
            """SELECT seller_name, COUNT(*) AS total_products,
       ROUND(AVG(rating), 2) AS avg_rating, SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
ORDER BY avg_rating DESC""",

        "12. Sellers with more than 10,000 total reviews":
            """SELECT seller_name, SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
HAVING SUM(num_reviews) > 10000
ORDER BY total_reviews DESC""",

        "13. Products with discount price above average (subquery)":
            """SELECT product_id, product_name, discount_price
FROM flipkart_products
WHERE discount_price > (SELECT AVG(discount_price) FROM flipkart_products)
ORDER BY discount_price DESC""",

        "14. Combine all 3 tables (UNION ALL)":
            """SELECT product_id, product_name, category, brand, retail_price, discount_price,
       rating, num_reviews, seller_name, stock_status, 'other_products' AS source
FROM flipkart_products
UNION ALL
SELECT product_id, product_name, category, brand, retail_price, discount_price,
       rating, num_reviews, NULL, NULL, 'category_catalog'
FROM category_catalog
UNION ALL
SELECT product_id, product_name, NULL, NULL, NULL, NULL,
       rating, num_reviews, seller_name, stock_status, 'seller_performance'
FROM seller_performance""",

        "15. Products joined with seller summary view (JOIN)":
            """SELECT p.product_name, p.rating, p.num_reviews, p.stock_status,
       s.seller_name, s.seller_avg_rating, s.seller_total_reviews
FROM flipkart_products p
JOIN seller_summary s ON p.seller_name = s.seller_name
LIMIT 50""",

        "16. Average retail and discount price by category":
            """SELECT category, ROUND(AVG(retail_price), 2) AS avg_retail_price,
       ROUND(AVG(discount_price), 2) AS avg_discount_price
FROM flipkart_products
GROUP BY category""",

        "17. Stock status count for each seller":
            """SELECT seller_name, stock_status, COUNT(*) AS total_products
FROM flipkart_products
GROUP BY seller_name, stock_status
ORDER BY seller_name, stock_status""",

        "18. Sellers with the highest average discount":
            """SELECT seller_name, ROUND(AVG(discount_percentage), 2) AS avg_discount
FROM flipkart_products
GROUP BY seller_name
ORDER BY avg_discount DESC""",

        "19. Top 10 most reviewed products":
            """SELECT product_name, brand, rating, num_reviews
FROM flipkart_products
ORDER BY num_reviews DESC
LIMIT 10""",

        "20. Products in each discount range":
            """SELECT discount_range, COUNT(*) AS total_products
FROM flipkart_products
GROUP BY discount_range
ORDER BY discount_range""",
    }

    question = st.selectbox("Select a question", list(queries.keys()))
    query = queries[question]

    st.code(query, language="sql")

    result = run_query(query)
    st.write(f"Rows returned: {len(result):,}")
    st.dataframe(result, hide_index=True)


# ======================================================
# CRUD OPERATIONS
# ======================================================
elif page == "CRUD Operations":
    st.title("CRUD Operations - flipkart_products")

    operation = st.radio("Choose an operation", ["Create", "Read", "Update", "Delete"], horizontal=True)

    categories = {
        "Electronics": ["Audio", "Laptops", "Mobiles", "Televisions", "Wearables"],
        "Fashion": ["Apparel", "Footwear"],
        "Sports": ["Cricket", "Football"],
    }
    stock_options = ["In Stock", "Limited Stock", "Out of Stock"]

    # ---------- CREATE ----------
    if operation == "Create":
        st.subheader("Add a new product")

        next_id = run_query("SELECT MAX(product_id) + 1 AS next_id FROM flipkart_products")["next_id"][0]
        category = st.selectbox("Category", list(categories.keys()))

        with st.form("create_form"):
            col1, col2 = st.columns(2)
            with col1:
                product_id = st.number_input("Product ID", value=int(next_id), step=1)
                product_name = st.text_input("Product Name")
                sub_category = st.selectbox("Sub Category", categories[category])
                brand = st.text_input("Brand")
                seller_name = st.text_input("Seller Name")
            with col2:
                retail_price = st.number_input("Retail Price", min_value=1.0, value=1000.0)
                discount_price = st.number_input("Discount Price", min_value=1.0, value=800.0)
                rating = st.number_input("Rating", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
                num_reviews = st.number_input("Number of Reviews", min_value=0, value=0, step=1)
                stock_status = st.selectbox("Stock Status", stock_options)

            submit = st.form_submit_button("Add Product")

        if submit:
            exists = run_query(f"SELECT COUNT(*) AS c FROM flipkart_products WHERE product_id = {int(product_id)}")["c"][0]

            if product_name == "" or brand == "" or seller_name == "":
                st.error("Please fill product name, brand and seller name")
            elif exists > 0:
                st.error("This product ID already exists")
            elif discount_price > retail_price:
                st.error("Discount price can't be more than retail price")
            else:
                discount_amount = round(retail_price - discount_price, 2)
                discount_percentage = round(discount_amount / retail_price * 100, 2)

                with engine.begin() as conn:
                    conn.execute(text("""
                        INSERT INTO flipkart_products
                        (product_id, product_name, category, sub_category, brand, retail_price, discount_price,
                         discount_percentage, discount_amount, price_difference, rating, num_reviews,
                         seller_name, stock_status, rating_category, discount_range)
                        VALUES
                        (:id, :name, :category, :sub_category, :brand, :retail, :discount_price,
                         :discount_pct, :discount_amount, :price_diff, :rating, :reviews,
                         :seller, :stock, :rating_cat, :discount_range)
                    """), {
                        "id": int(product_id), "name": product_name, "category": category,
                        "sub_category": sub_category, "brand": brand, "retail": retail_price,
                        "discount_price": discount_price, "discount_pct": discount_percentage,
                        "discount_amount": discount_amount, "price_diff": discount_amount,
                        "rating": rating, "reviews": int(num_reviews), "seller": seller_name,
                        "stock": stock_status, "rating_cat": get_rating_category(rating),
                        "discount_range": get_discount_range(discount_percentage),
                    })

                load_products.clear()
                st.success(f"Product {int(product_id)} added")

    # ---------- READ ----------
    elif operation == "Read":
        st.subheader("Find products")

        search_by = st.radio("Search by", ["Product ID", "Product Name"], horizontal=True)

        if search_by == "Product ID":
            product_id = st.number_input("Product ID", value=66667, step=1)
            df = run_query(f"SELECT * FROM flipkart_products WHERE product_id = {int(product_id)}")
        else:
            name = st.text_input("Product name contains", "iPhone")
            df = pd.read_sql(text("SELECT * FROM flipkart_products WHERE product_name LIKE :name LIMIT 100"),
                             engine, params={"name": f"%{name}%"})

        if len(df) == 0:
            st.warning("No product found")
        else:
            st.dataframe(df, hide_index=True)

    # ---------- UPDATE ----------
    elif operation == "Update":
        st.subheader("Update a product")

        product_id = st.number_input("Enter Product ID to update", value=66667, step=1)
        df = run_query(f"SELECT * FROM flipkart_products WHERE product_id = {int(product_id)}")

        if len(df) == 0:
            st.warning("No product found")
        else:
            row = df.iloc[0]
            st.dataframe(df, hide_index=True)

            with st.form("update_form"):
                col1, col2 = st.columns(2)
                with col1:
                    retail_price = st.number_input("Retail Price", min_value=1.0, value=float(row["retail_price"]))
                    discount_price = st.number_input("Discount Price", min_value=1.0, value=float(row["discount_price"]))
                    stock_status = st.selectbox("Stock Status", stock_options,
                                                index=stock_options.index(row["stock_status"]))
                with col2:
                    rating = st.number_input("Rating", min_value=0.0, max_value=5.0,
                                             value=float(row["rating"]), step=0.1)
                    num_reviews = st.number_input("Number of Reviews", min_value=0,
                                                  value=int(row["num_reviews"]), step=1)

                submit = st.form_submit_button("Update Product")

            if submit:
                if discount_price > retail_price:
                    st.error("Discount price can't be more than retail price")
                else:
                    discount_amount = round(retail_price - discount_price, 2)
                    discount_percentage = round(discount_amount / retail_price * 100, 2)

                    with engine.begin() as conn:
                        conn.execute(text("""
                            UPDATE flipkart_products
                            SET retail_price = :retail, discount_price = :discount_price,
                                discount_amount = :discount_amount, price_difference = :discount_amount,
                                discount_percentage = :discount_pct, rating = :rating,
                                num_reviews = :reviews, stock_status = :stock,
                                rating_category = :rating_cat, discount_range = :discount_range
                            WHERE product_id = :id
                        """), {
                            "retail": retail_price, "discount_price": discount_price,
                            "discount_amount": discount_amount, "discount_pct": discount_percentage,
                            "rating": rating, "reviews": int(num_reviews), "stock": stock_status,
                            "rating_cat": get_rating_category(rating),
                            "discount_range": get_discount_range(discount_percentage),
                            "id": int(product_id),
                        })

                    load_products.clear()
                    st.success(f"Product {int(product_id)} updated")

    # ---------- DELETE ----------
    elif operation == "Delete":
        st.subheader("Delete a product")

        product_id = st.number_input("Enter Product ID to delete", value=66667, step=1)
        df = run_query(f"SELECT * FROM flipkart_products WHERE product_id = {int(product_id)}")

        if len(df) == 0:
            st.warning("No product found")
        else:
            st.dataframe(df, hide_index=True)
            confirm = st.checkbox("Yes, I want to delete this product")

            if st.button("Delete Product", disabled=not confirm):
                with engine.begin() as conn:
                    conn.execute(text("DELETE FROM flipkart_products WHERE product_id = :id"),
                                 {"id": int(product_id)})

                load_products.clear()
                st.success(f"Product {int(product_id)} deleted")