# E-Commerce Recommendation System

An e-commerce web application that combines product recommendation, user activity tracking, and Hadoop-based search analytics.

## Overview

The system allows users to browse products, search for products, register/login, view product details, and receive personalized product recommendations.

The project also includes a Big Data analytics pipeline using Hadoop HDFS and MapReduce to process user search logs and generate keyword-frequency analytics.

## Features

### E-Commerce

- Product listing
- Product search
- Product details
- User registration
- User login
- Search history
- Order creation

### Recommendation System

- TF-IDF based product representation
- Cosine similarity based recommendations
- Pre-trained recommendation models
- User-aware recommendation API

### Big Data Analytics

- Search activity logging
- Search logs stored as CSV
- Hadoop HDFS storage
- Hadoop MapReduce processing
- Python Mapper and Reducer
- Search keyword frequency analysis
- Analytics CSV generation

### Analytics Dashboard

The dashboard displays:

- Total searches
- Most searched keyword
- Top search count
- Search keyword frequency
- Search frequency chart

## Technology Stack

### Frontend

- HTML5
- CSS3
- JavaScript

### Backend

- Python
- Flask
- Flask-CORS

### Database

- MySQL

### Machine Learning

- Scikit-learn
- TF-IDF
- Cosine Similarity
- Joblib

### Big Data

- Hadoop 3.3.6
- HDFS
- YARN
- MapReduce
- Hadoop Streaming
- Python Mapper/Reducer

## System Architecture

```text
                    E-Commerce System
                           |
            +--------------+--------------+
            |                             |
            v                             v
       Frontend                      Flask Backend
    HTML/CSS/JavaScript                   |
            |                             |
            |                    +--------+--------+
            |                    |                 |
            |                    v                 v
            |                 MySQL        Recommendation
            |                                  Engine
            |                                    |
            |                              TF-IDF + Cosine
            |                                Similarity
            |
            v
       Analytics Dashboard
            ^
            |
      Search Analytics
            ^
            |
       Hadoop MapReduce
            ^
            |
       HDFS Search Logs
            ^
            |
       Search Activity
```

## Recommendation Pipeline

The recommendation system uses product information to create numerical representations using TF-IDF.

```text
Product Data
     |
     v
Text Processing
     |
     v
TF-IDF Vectorization
     |
     v
Cosine Similarity
     |
     v
Similarity Matrix
     |
     v
Top-N Recommendations
```

The generated model files are stored under:

```text
recommendation/models/
```

The model files include:

```text
products.pkl
similarity_matrix.pkl
tfidf_vectorizer.pkl
```

## Hadoop Analytics Pipeline

Search activity is recorded in:

```text
logs/search_logs.csv
```

The search logs are uploaded to Hadoop HDFS:

```text
/ecommerce/search_logs/search_logs.csv
```

The Hadoop Streaming MapReduce job processes the search logs using a Python Mapper and Reducer.

### Mapper

The Mapper extracts the search keyword and emits:

```text
keyword    1
```

For example:

```text
laptop    1
apple     1
dell      1
samsung   1
```

### Reducer

The Reducer aggregates the keyword counts.

Example:

```text
apple      1
dell       3
laptop     4
samsung    1
```

The resulting Hadoop output is stored locally in:

```text
analytics/hadoop_output.txt
```

The analytics generator converts the Hadoop output into:

```text
analytics/search_analytics.csv
```

Example analytics:

```text
keyword,search_count
laptop,4
dell,3
apple,1
samsung,1
```

## Database

Database setup files are available in:

```text
database/schema.sql
database/seed.sql
```

The MySQL database stores application data including:

- Users
- Products
- Search history
- Orders

## Project Structure

```text
ECommerce-Recommendation-System/
|
├── analytics/
│   ├── hadoop_output.txt
│   └── search_analytics.csv
|
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   └── models/
│       └── db.py
|
├── database/
│   ├── schema.sql
│   └── seed.sql
|
├── dataset/
│   └── products.csv
|
├── frontend/
│   ├── assets/
│   ├── css/
│   │   └── style.css
│   ├── images/
│   ├── js/
│   │   ├── analytics.js
│   │   ├── app.js
│   │   ├── login.js
│   │   ├── product-details.js
│   │   ├── products.js
│   │   └── register.js
│   ├── index.html
│   └── pages/
│       ├── analytics.html
│       ├── login.html
│       ├── product-details.html
│       ├── products.html
│       └── register.html
|
├── hadoop/
│   ├── generate_analytics.py
│   ├── generate_search_logs.py
│   ├── mapper.py
│   └── reducer.py
|
├── logs/
│   └── search_logs.csv
|
├── recommendation/
│   ├── recommend.py
│   ├── train.py
│   ├── __init__.py
│   └── models/
│       ├── products.pkl
│       ├── similarity_matrix.pkl
│       └── tfidf_vectorizer.pkl
|
├── export_products.py
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ECommerce-Recommendation-System
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
pip install -r backend/requirements.txt
```

### 4. Configure MySQL

Create the database using:

```text
database/schema.sql
```

Populate the initial data using:

```text
database/seed.sql
```

Update the database configuration in:

```text
backend/config.py
```

with your local MySQL credentials.

## Running the Backend

From the project root:

```powershell
python backend/app.py
```

The Flask API runs at:

```text
http://127.0.0.1:5000
```

## Running the Frontend

Serve the frontend directory using:

```powershell
python -m http.server 5500 --directory frontend
```

Then open:

```text
http://127.0.0.1:5500
```

## Hadoop Setup

Hadoop is configured to run through WSL Ubuntu.

### Start HDFS

```bash
start-dfs.sh
```

### Start YARN

```bash
start-yarn.sh
```

### Verify Hadoop Services

```bash
jps
```

Expected services include:

```text
NameNode
DataNode
SecondaryNameNode
ResourceManager
NodeManager
```

### Upload Search Logs

```bash
hdfs dfs -mkdir -p /ecommerce/search_logs
hdfs dfs -put -f ~/search_logs.csv /ecommerce/search_logs/
```

### Run Hadoop Streaming

```bash
hadoop jar /usr/local/hadoop-3.3.6/share/hadoop/tools/lib/hadoop-streaming-3.3.6.jar \
-files /home/agdish/mapper.py,/home/agdish/reducer.py \
-input /ecommerce/search_logs/search_logs.csv \
-output /ecommerce/search_output \
-mapper "python3 mapper.py" \
-reducer "python3 reducer.py"
```

### View Hadoop Output

```bash
hdfs dfs -cat /ecommerce/search_output/part-00000
```

### Copy Hadoop Output to the Project

```bash
hdfs dfs -cat /ecommerce/search_output/part-00000 > "/mnt/c/Users/Jagdish/OneDrive/Desktop/main project/ECommerce-Recommendation-System/analytics/hadoop_output.txt"
```

### Generate Analytics

From PowerShell:

```powershell
python hadoop/generate_analytics.py
```

The generated file is:

```text
analytics/search_analytics.csv
```

## API Endpoints

### Products

```text
GET /api/products
```

Returns all products.

### Product Details

```text
GET /api/product/<product_id>
```

Returns details for a specific product.

### Search

```text
GET /api/search?query=<keyword>
```

Searches products by keyword.

### Recommendations

```text
GET /api/recommend/<product_id>?user_id=<user_id>
```

Returns product recommendations based on the recommendation model.

### Registration

```text
POST /api/register
```

Registers a new user.

### Login

```text
POST /api/login
```

Authenticates a user.

### Search History

```text
POST /api/search-history
```

Stores user search activity.

### Search Analytics

```text
GET /api/analytics/search
```

Returns Hadoop-generated search analytics.

### Orders

```text
POST /api/orders
```

Creates an order for a user.

## Analytics Example

The Hadoop MapReduce pipeline currently produces search-frequency analytics such as:

```text
laptop    4
dell      3
apple     1
samsung   1
```

These results are converted into CSV analytics and displayed through the Search Analytics Dashboard.

The dashboard provides:

- Total searches
- Most searched keyword
- Top search count
- Keyword frequency table
- Search frequency visualization

## Testing

The following functionality has been tested locally:

- Flask backend startup
- Product API
- Product details API
- Product search
- User registration
- User login
- LocalStorage user session
- Search history logging
- Product recommendation API
- Hadoop HDFS startup
- Hadoop MapReduce execution
- Search keyword aggregation
- Analytics CSV generation
- Analytics API
- Analytics dashboard
- Frontend product listing

Example Hadoop result:

```text
apple    1
dell     3
laptop   4
samsung  1
```

## Security Note

The current project is intended as an academic/project demonstration.

Future production improvements should include:

- Password hashing
- JWT-based authentication
- Input validation
- Secure environment variables
- Production database configuration
- HTTPS
- Authentication and authorization controls

## Future Improvements

Possible future enhancements include:

- Password hashing
- JWT authentication
- Collaborative filtering
- Hybrid recommendation models
- Real-time analytics
- Inventory forecasting
- Cloud deployment
- Production database deployment
- Automated Hadoop analytics pipeline
- Advanced customer analytics

## Project Status

Core e-commerce functionality, recommendation functionality, user authentication, search activity tracking, and Hadoop-based search analytics have been implemented and tested locally.

## Author

Jagdish Machigar