# Flipkart Product Analytics Dashboard

This project analyses Flipkart product data. I cleaned the data using Python, stored it in MySQL, answered business questions with SQL, and built dashboards using Streamlit and Power BI.

**Tools used:** Python, Pandas, MySQL, Streamlit, Plotly, Power BI

---

## Dataset

- `flipkart_other_products.csv` – product details (price, discount, rating, seller, stock)
- `flipkart_category_catalog.json` – product catalog grouped by category
- `flipkart_seller_performance.json` – product ratings and reviews grouped by seller

---

## Project Files

- `Flipkart Product Analytics & Business Intelligence Dashboard.ipynb` – data cleaning and loading data into MySQL
- `flipkart_queries.sql` – SQL queries for the business questions
- `app.py` – Streamlit app
- `flipkart_dashboard.pbix` – Power BI dashboard
- cleaned CSV files – output of the cleaning notebook
- `Flipkart_Project_Documentation.docx` - Project Documentation
- `Flipkart_Business_Insights_Report.docx` - Business Insights Report
- `README.md` - Readme file with instruction
  
---

## Data Cleaning

### flipkart_other_products.csv
- Checked the shape, columns, data types and missing values of the file.
- Found missing values in retail price, discount columns, rating and rating category.
- Filled missing retail price with the median retail price of each sub category.
- After filling, some products had discount price higher than retail price, so for those rows I made retail price equal to discount price.
- Filled missing rating with the median rating of each sub category.
- Calculated the missing discount amount, discount percentage and price difference using the retail price and discount price.
- Filled missing rating category based on the rating (4.5 and above = Excellent, 4.0 to 4.4 = Good, below 4.0 = Average).
- Checked for duplicates, negative prices, ratings outside 0 to 5 and negative review counts. No issues were found.
- Checked that the discount columns match the formula.
- Added a new column `discount_range` (0-20%, 21-40%, 41-60%, 61-80%, 81-100%).

### flipkart_category_catalog.json
- The JSON was nested (category → sub category → products), so I converted it into a table using loops.
- Brand, category and sub category did not match the product name, so I took the correct values from the products CSV using the product name.
- Discount price was higher than retail price in many rows, so I recalculated discount price and discount amount using retail price and discount percentage.
- Renamed `review_count` to `num_reviews` and added rating category and discount range.

### flipkart_seller_performance.json
- The JSON was nested (seller → products), so I converted it into a table using loops.
- Most rating category values did not match the rating, so I recalculated them using the same rule as the CSV.
- Renamed `review_count` to `num_reviews`.

After cleaning, all three files had no missing values and no duplicates, and I saved them as cleaned CSV files.



## MySQL

Database name: `flipkart_db`

Tables:
- `flipkart_products`
- `category_catalog`
- `seller_performance`



## SQL Analysis


I wrote 15 SQL queries to answer all the business questions given in the project. The queries are saved in `Flipkart_queries.sql`.

**Products and Pricing**

1. Total number of product listings and average customer rating
2. Minimum, maximum and average retail price
3. Minimum, maximum and average calculated discount percentage
4. Products with a calculated discount percentage greater than 30%
5. Products with a customer rating of 4.0 or higher

**Category and Brand**

6. Number of products in each category and sub category
7. Average calculated discount percentage for each category
8. Categories having more than 100 products
9. Brands having more than 10 products
10. Top 10 products with the highest calculated discount percentage

**Sellers**

11. Sellers compared by average rating and total review count
12. Sellers whose products have more than 10,000 reviews in total

**Advanced Queries**

13. Products whose discount price is higher than the average discount price (subquery)
14. Combined records from all 3 tables using UNION ALL, with NULL for columns a table doesn't have
15. Created a seller summary view and joined it with the product table using seller_name

**SQL concepts used:** COUNT, AVG, MIN, MAX, ROUND, WHERE, GROUP BY, ORDER BY, HAVING, LIMIT, subquery, ROW_NUMBER(), UNION ALL, VIEW and JOIN.


## Streamlit App

The app has 4 pages:
- **Dashboard** – KPIs and charts
- **Data Explorer** – filters and CSV download
- **SQL Queries** – shows the result of each SQL query
- **CRUD Operations** – add, view, update and delete products

---

## Power BI Dashboard

I loaded the three cleaned CSV files into Power BI and created 4 measures: Total Products, Avg Rating, Avg Discount % and Avg Retail Price. The dashboard has 4 pages and answers all the visualization questions given in the project.

**Page 1 – Overview**
- KPI cards: total products, average rating, average discount % and average retail price
- Products by category and products by sub category (bar charts)
- Products by brand (bar chart)
- Products by brand and category (matrix)

**Page 2 – Pricing & Discount**
- Average retail price vs average discount price by category (clustered column chart)
- Average discount % by category (bar chart)
- Top 10 products by discount amount (table)
- Products by discount range (column chart)

**Page 3 – Ratings & Reviews**
- Products by rating category (donut chart)
- Average rating by sub category (bar chart)
- Top 10 products by number of reviews (table)
- Rating vs number of reviews (scatter chart)

**Page 4 – Sellers**
- Products by seller (bar chart)
- Average rating by seller (bar chart)
- Average discount % by seller (bar chart)
- Stock status by seller (stacked bar chart)

**Slicers:** category, sub category, brand, seller, stock status, rating and retail price. The slicers are synced across all pages, so a filter selected on one page applies to every page.

---

## Key Insights

**Products and Categories**
- Electronics has the most products: 20,134 out of 33,334 (about 60%). Fashion has 6,670 and Sports has 6,530.
- Audio has the most products among sub categories (about 6,600), almost double the others, because it has two brands (Sony and Realme).
- Each brand has about 3,200 to 3,400 products, and each brand is in only one category.

**Pricing and Discounts**
- In every category, the average retail price is about ₹98K and the average price after discount is about ₹50K.
- The average discount is about 49% in all categories (Sports 49.01%, Electronics 48.92%, Fashion 48.66%). No category has much better discounts than the others.
- Products are almost equally spread across all discount ranges. About 19% of products have more than 80% discount, which can reduce profit.

**Ratings and Reviews**
- The average rating is 3.99. About 47% of products are rated Average, 27% Good and only 26% Excellent. Product quality can be improved.
- Apparel and Cricket have the highest rating (4.01) and Footwear has the lowest (3.97). The difference is very small.
- Rating and number of reviews are not related. Products with any rating can have few or many reviews.

**Sellers**
- 3 sellers (OmniTechRetail, SuperComNet and PrimeSportsHub) have about 6,700 products each, together about 60% of all products. The other 4 sellers have about 3,300 each.
- Bigger sellers do not have better ratings. RetailNet has the highest rating (4.01), and the others are between 3.99 and 4.00.
- SuperComNet gives the highest average discount (49.51%).
- About 10% of products are out of stock and 20% have limited stock, and it is the same for all sellers. Restocking these products can avoid losing sales.

---

## How to Run

1. Make sure Python, MySQL and Power BI Desktop are installed, and MySQL is running.
2. Install the libraries:
   pip install pandas sqlalchemy pymysql streamlit streamlit-option-menu plotly

3. Keep the raw data files in the same folder as the notebook.
4. Change the MySQL username and password in the notebook and `app.py`.
5. Run `Flipkart Product Analytics & Business Intelligence Dashboard.ipynb`. It cleans the data, saves the cleaned CSV files and loads them into MySQL.
6. Run the queries in `flipkart_queries.sql` using MySQL Workbench.
7. Open the terminal in the project folder and start the Streamlit app:
   streamlit run app.py
8. Open `flipkart_dashboard.pbix` in Power BI Desktop. If the data does not load, go to **Transform data → Data source settings** and change the file path of the cleaned CSV files to your folder.
