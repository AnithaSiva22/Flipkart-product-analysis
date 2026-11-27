use flipkart_db;
SHOW TABLES;
DESCRIBE flipkart_products;
SELECT * FROM flipkart_products LIMIT 5;
DESCRIBE category_catalog;
SELECT * FROM category_catalog LIMIT 5;
DESCRIBE seller_performance;
SELECT * FROM seller_performance LIMIT 5;

#Questions:
# 1. Find the total number of product listings and the average customer rating.
select count(*) as total_products, round(avg(rating),2) as average_rating
from flipkart_products;

# 2. Find the minimum, maximum, and average retail price.
select min(retail_price) as Minimum_retail_price, max(retail_price) as Maximum_retail_price,round(avg(retail_price),2) as Average_retail_price
from flipkart_products;	

# 3. Find the minimum, maximum, and average calculated discount percentage.
select round(min((retail_price-discount_price)/retail_price*100),2) as min_discount_percentage,round(max((retail_price-discount_price)/retail_price*100),2) as max_discount_percentage,
round(avg((retail_price-discount_price)/retail_price*100),2) as avg_discount_percentage
from flipkart_products;

# 4. Find products with a calculated discount percentage greater than 30%.
select * 
from flipkart_products
where ((retail_price-discount_price)/retail_price*100)>30;

# 5. Find products with a customer rating of 4.0 or higher.
select * 
from flipkart_products
where rating>=4.0
order by rating desc;

# 6. Find the number of product listings in each category and subcategory.
select category,sub_category, count(*) as total_products
from flipkart_products
group by category,sub_category
order by category,total_products desc;

# 7. Find the average calculated discount percentage for each category.
select category,round(avg((retail_price-discount_price)/retail_price*100),2) as avg_discount_percentage
from flipkart_products
group by category
order by avg_discount_percentage desc;

# 8. Find categories having more than 100 product listings.

#Using Subquery        -- Approach 1
select category from(
select category, count(*) as Total_product
from flipkart_products
group by category) as t
where Total_product>100;

#Using Groupby, having   -- Approach 2

select category, count(*) as Total_product
from flipkart_products
group by category
having count(*)>100;

# 9. Find brands having more than 10 product listings.
select brand, count(*) as Total_product
from flipkart_products
group by brand
having count(*)>10;

# 10. Find the top 10 products with the highest calculated discount percentage.

#using ROW_NUMBER()  -- Approach 1
select *
from
(select *,round((retail_price-discount_price)/retail_price*100,2) as cal_discount_percentage,
row_number() over(order by (retail_price-discount_price)/retail_price*100 desc) as rank_no
from flipkart_products)as t
where rank_no<=10;

#(using normal order by and limit)     -- Approach 2
select *,round((retail_price-discount_price)/retail_price*100,2) as cal_discount_percentage
from flipkart_products
order by cal_discount_percentage desc
limit 10;

#11. Compare sellers by average product rating and total customer review count.

select seller_name, round(avg(rating),2) as avg_rating ,sum(num_reviews) as total_reviews
from seller_performance
group by seller_name
order by avg_rating desc;

#12. Find sellers whose listed products have more than 10,000 customer reviews in total.

select seller_name, sum(num_reviews) as total_reviews
from seller_performance
group by seller_name
having sum(num_reviews)>10000
order by total_reviews desc;


#13. Find products whose discount price is higher than the average discount price using a subquery.

select * from
flipkart_products
where discount_price>(select avg(discount_price) from flipkart_products)
order by discount_price desc;

#14. Combine records from multiple product tables using UNION ALL, selecting corresponding columns in the same order and using NULL for unavailable fields.

-- kept the main columns; discount_amount, discount_percentage and price_difference can be calculated from the prices
SELECT product_id, product_name, category, sub_category, brand, retail_price, discount_price,
       rating, num_reviews, seller_name, stock_status, 'flipkart_products' AS source_table
FROM flipkart_products
UNION ALL
SELECT product_id, product_name, category, sub_category, brand, retail_price, discount_price,
       rating, num_reviews, NULL, NULL, 'category_catalog'
FROM category_catalog
UNION ALL
SELECT product_id, product_name, NULL, NULL, NULL, NULL, NULL,
       rating, num_reviews, seller_name, stock_status, 'seller_performance'
FROM seller_performance;

#15. Create a seller-summary view and join it to product listings using seller_name. Display the product name, product rating, review count, stock status, seller’s average product rating, and seller’s total review count.

-- Step 1: view with one row per seller
CREATE OR REPLACE VIEW seller_summary AS
SELECT seller_name,
       ROUND(AVG(rating), 2) AS seller_avg_rating,
       SUM(num_reviews) AS seller_total_reviews
FROM seller_performance
GROUP BY seller_name;

-- Step 2: join the view to the products
SELECT f.product_name,
       f.rating AS product_rating,
       f.num_reviews AS review_count,
       f.stock_status,
       s.seller_avg_rating,
       s.seller_total_reviews
FROM flipkart_products AS f
JOIN seller_summary AS s
ON f.seller_name = s.seller_name;
