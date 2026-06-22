
/* 
   SECTION 1: DATABASE CREATION
 */
IF DB_ID('FoodWastageDB') IS NULL
BEGIN
    CREATE DATABASE FoodWastageDB;
END
GO

USE FoodWastageDB;
GO


/* 
   SECTION 2: STAGING TABLES
 */
IF OBJECT_ID('dbo.Stg_Providers', 'U') IS NOT NULL DROP TABLE dbo.Stg_Providers;
IF OBJECT_ID('dbo.Stg_Receivers', 'U') IS NOT NULL DROP TABLE dbo.Stg_Receivers;
IF OBJECT_ID('dbo.Stg_Food_Listings', 'U') IS NOT NULL DROP TABLE dbo.Stg_Food_Listings;
IF OBJECT_ID('dbo.Stg_Claims', 'U') IS NOT NULL DROP TABLE dbo.Stg_Claims;
GO

CREATE TABLE dbo.Stg_Providers (
    Provider_ID NVARCHAR(50),
    Name        NVARCHAR(300),
    Type        NVARCHAR(100),
    Address     NVARCHAR(1000),
    City        NVARCHAR(150),
    Contact     NVARCHAR(100)
);

CREATE TABLE dbo.Stg_Receivers (
    Receiver_ID NVARCHAR(50),
    Name        NVARCHAR(300),
    Type        NVARCHAR(100),
    City        NVARCHAR(150),
    Contact     NVARCHAR(100)
);

CREATE TABLE dbo.Stg_Food_Listings (
    Food_ID        NVARCHAR(50),
    Food_Name      NVARCHAR(200),
    Quantity       NVARCHAR(50),
    Expiry_Date    NVARCHAR(50),
    Provider_ID    NVARCHAR(50),
    Provider_Type  NVARCHAR(100),
    Location       NVARCHAR(150),
    Food_Type      NVARCHAR(50),
    Meal_Type      NVARCHAR(50)
);

CREATE TABLE dbo.Stg_Claims (
    Claim_ID    NVARCHAR(50),
    Food_ID     NVARCHAR(50),
    Receiver_ID NVARCHAR(50),
    Status      NVARCHAR(50),
    [Timestamp] NVARCHAR(50)
);
GO


/* 
   SECTION 3: FINAL TYPED TABLES (with primary keys + foreign keys)
   */
IF OBJECT_ID('dbo.Claims', 'U') IS NOT NULL DROP TABLE dbo.Claims;
IF OBJECT_ID('dbo.Food_Listings', 'U') IS NOT NULL DROP TABLE dbo.Food_Listings;
IF OBJECT_ID('dbo.Receivers', 'U') IS NOT NULL DROP TABLE dbo.Receivers;
IF OBJECT_ID('dbo.Providers', 'U') IS NOT NULL DROP TABLE dbo.Providers;
GO

CREATE TABLE dbo.Providers (
    Provider_ID INT             NOT NULL PRIMARY KEY,
    Name        NVARCHAR(300)   NOT NULL,
    Type        NVARCHAR(100)   NOT NULL,
    Address     NVARCHAR(1000)  NOT NULL,
    City        NVARCHAR(150)   NOT NULL,
    Contact     NVARCHAR(100)   NOT NULL
);

CREATE TABLE dbo.Receivers (
    Receiver_ID INT             NOT NULL PRIMARY KEY,
    Name        NVARCHAR(300)   NOT NULL,
    Type        NVARCHAR(100)   NOT NULL,
    City        NVARCHAR(150)   NOT NULL,
    Contact     NVARCHAR(100)   NOT NULL
);

CREATE TABLE dbo.Food_Listings (
    Food_ID        INT            NOT NULL PRIMARY KEY,
    Food_Name      NVARCHAR(200)  NOT NULL,
    Quantity       INT            NOT NULL,
    Expiry_Date    DATE           NOT NULL,
    Provider_ID    INT            NOT NULL,
    Provider_Type  NVARCHAR(100)  NOT NULL,
    Location       NVARCHAR(150)  NOT NULL,
    Food_Type      NVARCHAR(50)   NOT NULL,
    Meal_Type      NVARCHAR(50)   NOT NULL,
    CONSTRAINT FK_FoodListings_Provider FOREIGN KEY (Provider_ID)
        REFERENCES dbo.Providers (Provider_ID)
);

CREATE TABLE dbo.Claims (
    Claim_ID    INT            NOT NULL PRIMARY KEY,
    Food_ID     INT            NOT NULL,
    Receiver_ID INT            NOT NULL,
    Status      NVARCHAR(20)   NOT NULL,
    [Timestamp] DATETIME       NOT NULL,
    CONSTRAINT FK_Claims_Food FOREIGN KEY (Food_ID)
        REFERENCES dbo.Food_Listings (Food_ID),
    CONSTRAINT FK_Claims_Receiver FOREIGN KEY (Receiver_ID)
        REFERENCES dbo.Receivers (Receiver_ID)
);
GO


/* 
   SECTION 4: BULK INSERT - LOAD CSVs INTO STAGING TABLES
 */

BULK INSERT dbo.Stg_Providers
FROM 'C:\Users\LENOVO\OneDrive\POWERBI\internship\local food management\providers_data.csv'
WITH (
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0a',
    CODEPAGE = '65001',
    TABLOCK
);

BULK INSERT dbo.Stg_Receivers
FROM 'C:\Users\LENOVO\OneDrive\POWERBI\internship\local food management\receivers_data.csv'
WITH (
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0a',
    CODEPAGE = '65001',
    TABLOCK
);

BULK INSERT dbo.Stg_Food_Listings
FROM 'C:\Users\LENOVO\OneDrive\POWERBI\internship\local food management\food_listings_data.csv'
WITH (
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0a',
    CODEPAGE = '65001',
    TABLOCK
);

BULK INSERT dbo.Stg_Claims
FROM 'C:\Users\LENOVO\OneDrive\POWERBI\internship\local food management\claims_data.csv'
WITH (
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0a',
    CODEPAGE = '65001',
    TABLOCK
);
GO


/* 
   SECTION 5: MOVE + CONVERT STAGED DATA INTO FINAL TYPED TABLES
   */

INSERT INTO dbo.Providers (Provider_ID, Name, Type, Address, City, Contact)
SELECT
    TRY_CAST(Provider_ID AS INT),
    Name, Type, Address, City, Contact
FROM dbo.Stg_Providers
WHERE TRY_CAST(Provider_ID AS INT) IS NOT NULL;

INSERT INTO dbo.Receivers (Receiver_ID, Name, Type, City, Contact)
SELECT
    TRY_CAST(Receiver_ID AS INT),
    Name, Type, City, Contact
FROM dbo.Stg_Receivers
WHERE TRY_CAST(Receiver_ID AS INT) IS NOT NULL;

INSERT INTO dbo.Food_Listings
    (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type)
SELECT
    TRY_CAST(Food_ID AS INT),
    Food_Name,
    TRY_CAST(Quantity AS INT),
    TRY_CONVERT(DATE, Expiry_Date, 101),
    TRY_CAST(Provider_ID AS INT),
    Provider_Type, Location, Food_Type, Meal_Type
FROM dbo.Stg_Food_Listings
WHERE TRY_CAST(Food_ID AS INT) IS NOT NULL;

INSERT INTO Claims
(Claim_ID, Food_ID, Receiver_ID, Status, Timestamp)
VALUES
(1, 5, 2, 'Pending', GETDATE());

SELECT
    TRY_CAST(Claim_ID AS INT),
    TRY_CAST(Food_ID AS INT),
    TRY_CAST(Receiver_ID AS INT),
    Status,
    TRY_CONVERT(DATETIME, [Timestamp], 101)
FROM dbo.Stg_Claims
WHERE TRY_CAST(Claim_ID AS INT) IS NOT NULL;
GO


/* 
   SECTION 6: VALIDATION CHECKS
    */
SELECT 'Providers' AS TableName, COUNT(*) AS RowCounts FROM dbo.Providers
UNION ALL SELECT 'Receivers', COUNT(*) FROM dbo.Receivers
UNION ALL SELECT 'Food_Listings', COUNT(*) FROM dbo.Food_Listings
UNION ALL SELECT 'Claims', COUNT(*) FROM dbo.Claims;


SELECT c.* FROM dbo.Claims c
LEFT JOIN dbo.Food_Listings f ON c.Food_ID = f.Food_ID
WHERE f.Food_ID IS NULL;

SELECT c.* FROM dbo.Claims c
LEFT JOIN dbo.Receivers r ON c.Receiver_ID = r.Receiver_ID
WHERE r.Receiver_ID IS NULL;
GO


/* 
   SECTION 7: ANALYSIS QUERIES  (17 queries)
   */


-- A. FOOD PROVIDERS & RECEIVERS


-- Q1. How many food providers and receivers are there in each city?
SELECT
    City,
    COUNT(DISTINCT Provider_ID) AS Provider_Count,
    0 AS Receiver_Count
FROM dbo.Providers
GROUP BY City
UNION ALL
SELECT
    City,
    0,
    COUNT(DISTINCT Receiver_ID)
FROM dbo.Receivers
GROUP BY City
ORDER BY City;
-- (Alternative single-row-per-city version using a FULL OUTER JOIN:)
SELECT
    COALESCE(p.City, r.City)                AS City,
    COALESCE(p.Provider_Count, 0)            AS Provider_Count,
    COALESCE(r.Receiver_Count, 0)            AS Receiver_Count
FROM (SELECT City, COUNT(*) AS Provider_Count FROM dbo.Providers GROUP BY City) p
FULL OUTER JOIN (SELECT City, COUNT(*) AS Receiver_Count FROM dbo.Receivers GROUP BY City) r
    ON p.City = r.City
ORDER BY City;

-- Q2. Which type of food provider contributes the most food (by total quantity)?
SELECT TOP 5
    Provider_Type,
    SUM(Quantity) AS Total_Quantity_Contributed
FROM dbo.Food_Listings
GROUP BY Provider_Type
ORDER BY Total_Quantity_Contributed DESC;

-- Q3. Contact information of food providers in a specific city (parameterised - example: 'New Jessica')
SELECT Name, Type, Address, Contact
FROM dbo.Providers
WHERE City = 'New Jessica';

-- Q4. Which receivers have claimed the most food (by completed quantity)?
SELECT TOP 10
    r.Receiver_ID,
    r.Name,
    r.Type,
    SUM(f.Quantity) AS Total_Quantity_Claimed
FROM dbo.Claims c
JOIN dbo.Receivers r      ON c.Receiver_ID = r.Receiver_ID
JOIN dbo.Food_Listings f  ON c.Food_ID = f.Food_ID
WHERE c.Status = 'Completed'
GROUP BY r.Receiver_ID, r.Name, r.Type
ORDER BY Total_Quantity_Claimed DESC;

-- ---------------------------------------------------------------------------
-- B. FOOD LISTINGS & AVAILABILITY
-- ---------------------------------------------------------------------------

-- Q5. Total quantity of food available from all providers
SELECT SUM(Quantity) AS Total_Food_Available
FROM dbo.Food_Listings;

-- Q6. Which city has the highest number of food listings?
SELECT TOP 10
    Location AS City,
    COUNT(*) AS Listing_Count,
    SUM(Quantity) AS Total_Quantity
FROM dbo.Food_Listings
GROUP BY Location
ORDER BY Listing_Count DESC;

-- Q7. What are the most commonly available food types?
SELECT
    Food_Type,
    COUNT(*) AS Listing_Count,
    SUM(Quantity) AS Total_Quantity
FROM dbo.Food_Listings
GROUP BY Food_Type
ORDER BY Listing_Count DESC;


-- C. CLAIMS & DISTRIBUTION


-- Q8. How many food claims have been made for each food item?
SELECT
    f.Food_ID,
    f.Food_Name,
    COUNT(c.Claim_ID) AS Claim_Count
FROM dbo.Food_Listings f
LEFT JOIN dbo.Claims c ON f.Food_ID = c.Food_ID
GROUP BY f.Food_ID, f.Food_Name
ORDER BY Claim_Count DESC;

-- Q9. Which provider has had the highest number of successful (Completed) food claims?
SELECT TOP 10
    p.Provider_ID,
    p.Name,
    COUNT(c.Claim_ID) AS Successful_Claims
FROM dbo.Claims c
JOIN dbo.Food_Listings f ON c.Food_ID = f.Food_ID
JOIN dbo.Providers p     ON f.Provider_ID = p.Provider_ID
WHERE c.Status = 'Completed'
GROUP BY p.Provider_ID, p.Name
ORDER BY Successful_Claims DESC;

-- Q10. What percentage of food claims are Completed vs Pending vs Cancelled?
SELECT
    Status,
    COUNT(*) AS Claim_Count,
    CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS Percentage
FROM dbo.Claims
GROUP BY Status
ORDER BY Claim_Count DESC;


-- D. ANALYSIS & INSIGHTS


-- Q11. Average quantity of food claimed per receiver (completed claims only)
SELECT
    AVG(Receiver_Total) AS Avg_Quantity_Claimed_Per_Receiver
FROM (
    SELECT c.Receiver_ID, SUM(f.Quantity) AS Receiver_Total
    FROM dbo.Claims c
    JOIN dbo.Food_Listings f ON c.Food_ID = f.Food_ID
    WHERE c.Status = 'Completed'
    GROUP BY c.Receiver_ID
) AS PerReceiver;

-- Q12. Which meal type is claimed the most?
SELECT
    f.Meal_Type,
    COUNT(c.Claim_ID) AS Claim_Count
FROM dbo.Claims c
JOIN dbo.Food_Listings f ON c.Food_ID = f.Food_ID
GROUP BY f.Meal_Type
ORDER BY Claim_Count DESC;

-- Q13. Total quantity of food donated by each provider
SELECT
    p.Provider_ID,
    p.Name,
    p.Type,
    SUM(f.Quantity) AS Total_Quantity_Donated
FROM dbo.Providers p
JOIN dbo.Food_Listings f ON p.Provider_ID = f.Provider_ID
GROUP BY p.Provider_ID, p.Name, p.Type
ORDER BY Total_Quantity_Donated DESC;

-- Q14. Food items expiring in the final 7 days of the dataset's date range that were NEVER
DECLARE @AsOfDate DATE = (SELECT MAX(Expiry_Date) FROM dbo.Food_Listings);

SELECT
    f.Food_ID,
    f.Food_Name,
    f.Quantity,
    f.Expiry_Date,
    DATEDIFF(DAY, @AsOfDate, f.Expiry_Date) AS Days_To_AsOfDate,
    f.Location,
    p.Name    AS Provider_Name,
    p.Contact AS Provider_Contact
FROM dbo.Food_Listings f
JOIN dbo.Providers p ON f.Provider_ID = p.Provider_ID
WHERE f.Expiry_Date BETWEEN DATEADD(DAY, -7, @AsOfDate) AND @AsOfDate
  AND NOT EXISTS (
        SELECT 1 FROM dbo.Claims c
        WHERE c.Food_ID = f.Food_ID AND c.Status = 'Completed'
  )
ORDER BY f.Expiry_Date ASC;

-- Q15. Monthly trend of claims (volume over time)
SELECT
    FORMAT([Timestamp], 'yyyy-MM') AS Claim_Month,
    COUNT(*) AS Total_Claims,
    SUM(CASE WHEN Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
FROM dbo.Claims
GROUP BY FORMAT([Timestamp], 'yyyy-MM')
ORDER BY Claim_Month;

-- Q16. Providers with food listings that have never been claimed at all (potential wastage / outreach targets)
SELECT
    p.Provider_ID,
    p.Name,
    p.City,
    COUNT(f.Food_ID) AS Unclaimed_Listings,
    SUM(f.Quantity)  AS Unclaimed_Quantity
FROM dbo.Providers p
JOIN dbo.Food_Listings f ON p.Provider_ID = f.Provider_ID
LEFT JOIN dbo.Claims c   ON f.Food_ID = c.Food_ID
WHERE c.Claim_ID IS NULL
GROUP BY p.Provider_ID, p.Name, p.City
ORDER BY Unclaimed_Quantity DESC;

-- Q17. Receiver type breakdown of claim activity (NGO vs Individual vs Shelter vs Charity)
SELECT
    r.Type AS Receiver_Type,
    COUNT(c.Claim_ID) AS Total_Claims,
    SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
FROM dbo.Claims c
JOIN dbo.Receivers r ON c.Receiver_ID = r.Receiver_ID
GROUP BY r.Type
ORDER BY Total_Claims DESC;
GO


/* 
   SECTION 8: SAMPLE CRUD STATEMENTS
   */

-- CREATE: add a new food listing
INSERT INTO dbo.Food_Listings
    (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type)
VALUES
    (9001, 'Vegetable Curry', 25, DATEADD(DAY, 5, GETDATE()), 1, 'Supermarket', 'New Jessica', 'Vegetarian', 'Lunch');

-- READ: filter listings by city, food type, and meal type
SELECT * FROM dbo.Food_Listings
WHERE Location = 'New Jessica'
  AND Food_Type = 'Vegetarian'
  AND Meal_Type = 'Lunch';

-- UPDATE: adjust remaining quantity on a listing
UPDATE dbo.Food_Listings
SET Quantity = 15
WHERE Food_ID = 9001;

-- UPDATE: change a claim's status
UPDATE dbo.Claims
SET Status = 'Completed'
WHERE Claim_ID = 1;

-- DELETE: remove a listing (only allowed if it has no claims, to protect referential integrity)
DELETE FROM dbo.Food_Listings
WHERE Food_ID = 9001
  AND NOT EXISTS (SELECT 1 FROM dbo.Claims WHERE Food_ID = 9001);
GO