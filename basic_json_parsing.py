from importlib.metadata import metadata
import json
from pathlib import Path
import requests
import pandas as pd
from sqlalchemy import DateTime, String, Text, Unicode, create_engine, Table, Column, Integer, MetaData
from sqlalchemy.engine import URL

metadata = MetaData()
file_path = Path(r"C:\Users\Repos")
table = Table(
    "TopNews",
    metadata,
    Column("Id", Integer, primary_key=True),
    Column("Title", Unicode),
    Column("Text", Text),
    Column("Language", String),
    Column("Country", String),
    Column("Url", String),
    Column("PublishDate", DateTime),
    Column("Author", Unicode),
    Column("Sentiment", String),
    schema="dbo"
)
# "GeneratedAPIData"
db_connection_string = r"ABCD"
connection_string = URL.create(
"mssql+pyodbc",
    host=f"{db_connection_string}",
    database="DataEngineering",
    query={
        "driver": "ODBC Driver 18 for SQL Server",
        "trusted_connection": "yes",
        "TrustServerCertificate": "yes"
    }
)
datesRequested = input("Enter the date in YYYY-MM-DD format: ")
url ="https://api.worldnewsapi.com/top-news?source-country=us&language=en&date=" + datesRequested + "&api-key=12345678910"


engine = create_engine(connection_string)
try:
    response = requests.get(url, timeout=30)
except requests.RequestException as e:
    print(f"An error occurred while fetching the data: {e}")
    response = None

if response is not None and response.status_code == 200:
    data_1 = response.json()
else:
    data_1 = None

def load_data_pipeline(data, engine, table_name):

    try:
        # Extract nested news records
        news_records = []

        for category in data.get("top_news", []):
            for article in category.get("news", []):
                news_records.append({
                    "Id": article.get("id"),
                    "Title": article.get("title"),
                    "Text": article.get("text"),
                    "Language": article.get("language"),
                    "Country": article.get("source_country"),
                    "Url": article.get("url"),
                    "PublishDate": article.get("publish_date"),
                    "Author": article.get("author"),
                    "Sentiment": article.get("sentiment")
                })

        # Convert to DataFrame
        df = pd.DataFrame(news_records)

        if df.empty:
            print("No news records found.")
            return

        # Clean column names
        df.columns = df.columns.str.strip()

        print(f"Preparing to insert {len(df)} records...")

        with engine.begin() as connection:

            df.to_sql(
                name=table_name,
                con=connection,
                schema="dbo",
                if_exists="append",
                index=False,
                chunksize=500,
                method=None
            )

        print(f"Successfully inserted {len(df)} records.")

    except Exception as e:
        print(f"An error occurred: {e}")
load_data_pipeline(
    data=data_1,
    engine=engine,
    table_name="TopNews"
)


