# Sales Data Warehouse ETL Project

## Overview
This project demonstrates an ETL (Extract, Transform, Load) pipeline designed to transition data from an OLTP source (SQL Server) to a Dimensional Data Warehouse using Kimball methodology.

## Tech Stack
- **Languages:** Python (Pandas)
- **Database:** SQL Server
- **Architecture:** Star Schema (Kimball)

## Pipeline Process
1. **Extract:** Pulled raw sales data from the `Sales_OLTP` database.
2. **Transform:** Performed denormalization using Pandas to create Dimension tables (`Dim_Customer`, `Dim_Product`, etc.) and a Transactional Fact table (`Fact_Sales`).
3. **Load:** Loaded the transformed data into `Sales_DWH`.

## Database Diagram
<img width="1530" height="798" alt="Star_Schema_SalesDWH" src="https://github.com/user-attachments/assets/bda77c59-5a7d-44fa-90e4-6ff72666fd6d" />
