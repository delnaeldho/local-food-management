# Local Food Wastage Management System

## Project Overview

The Local Food Wastage Management System is a data-driven application designed to reduce food wastage by connecting food providers with receivers in need. The platform enables providers to list surplus food, receivers to claim available food, and administrators to analyze food distribution trends through an interactive dashboard.

The project includes data analysis, SQL-based querying, and a Streamlit web application for visualization and management.

---

## Problem Statement

Food wastage is a significant global challenge, while many individuals and organizations face food shortages. This project aims to bridge that gap by creating a centralized platform where surplus food can be efficiently redistributed to those who need it.

---

## Features

### Provider Management

* View and manage food providers
* Track provider information and food contributions

### Receiver Management

* Manage receiver details
* Track food claims and distributions

### Food Listings

* Display available food items
* View quantity, location, and food type information

### Claims Tracking

* Monitor food claim status
* Analyze successful food distributions

### SQL Analytics

* Perform data analysis using SQL queries
* Generate insights from provider, receiver, food listing, and claims data

### Interactive Dashboard

* Visualize key metrics and trends
* Explore data through charts and filters

---

## Dataset

The application uses the following datasets:

* providers_data.csv
* receivers_data.csv
* food_listings_data.csv
* claims_data.csv

These datasets contain information about food providers, receivers, food listings, and claim records.

---

## Technology Stack

### Programming Language

* Python

### Libraries & Frameworks

* Streamlit
* Pandas
* NumPy
* Matplotlib
* Seaborn
* Plotly

### Database / Querying

* SQL
* SQL (SSMS)

---

## Project Structure

```text
LOCAL FOOD MANAGEMENT
│
├── streamlit/
│   ├── app.py
│   ├── providers_data.csv
│   ├── receivers_data.csv
│   ├── food_listings_data.csv
│   ├── claims_data.csv
│   ├── localfoodwaste.sql
│   └── requirements.txt
│
├── eda.py
├── README.md
└── .gitignore
```

---

## Installation

### Clone Repository

```bash
git clone <repository-url>
cd Local Food Management
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Streamlit Application

```bash
streamlit run streamlit/app.py
```

---

## Key Insights Generated

* Provider contribution analysis
* Receiver demand analysis
* Food distribution trends
* Claim success metrics
* Location-based food availability
* Food category distribution

---


Internship Project – Local Food Wastage Management System

Developed using Python, SQL, Data Analytics, and Streamlit.
