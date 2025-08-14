import requests
from openai import OpenAI
import pandas as pd
import json
import duckdb
from pydantic import BaseModel, Field
from IPython.display import Markdown

MODEL = "gemma3:12b"
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"

# Define parameters for Ollama API
headers = {
        "Content-Type": "application/json",
    }



# AFCARS fake sample data
DATA_FILE_PATH = "C:\\Temp\\dummy_data.csv"




# prompt template for step 2 of tool 1
SYS_PROMPT_SQL_GENERATION = """
Generate an SQL query based on a prompt.
The prompt is: {prompt}

The available columns are: {columns}
The table name is: {table_name}
"""

# code for step 2 of tool 1
def generate_sql_query(prompt: str, columns: list, table_name: str) -> str:
    """Generate an SQL query based on a prompt"""
    formatted_prompt = SYS_PROMPT_SQL_GENERATION.format(prompt=prompt, 
                                                    columns=columns, 
                                                    table_name=table_name)
    
    # Define the payload, with the model and the user prompt
    payload = {
        "model": MODEL,  
        #"messages": [{"role": "user", "content": prompt}],
        "format": "json",
        "prompt": formatted_prompt,
        "stream": False,
        "temperature": 0,
        "stop": "<|eot_id|>"
    }
 
    print(f"Engineered Prompt: {formatted_prompt}")

    try:
        # Send a POST request to the Ollama chat API
        response = requests.post(OLLAMA_ENDPOINT, json=payload, headers=headers)

        # Check for successful response
        if response.status_code == 200:
            data = response.json()
            # Parse response to get the generated SQL query
            #print(f"{data}")
            generated_sql = data.get("response", "No query generated.")
            return generated_sql
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"An exception occurred: {e}"
    

# code for tool 1
def lookup_afcars_data(prompt: str) -> str:
    """Implementation of data lookup from CSV file using SQL"""
    try:

        # define the table name
        table_name = "AFCARS"
        
        # step 1: read the parquet file into a DuckDB table
        df = pd.read_csv(DATA_FILE_PATH)
        duckdb.sql(f"CREATE TABLE IF NOT EXISTS {table_name} AS SELECT * FROM df")

        # step 2: generate the SQL code
        response = generate_sql_query(prompt, df.columns, table_name)
        # clean the response to make sure it only includes the SQL code
        #query = response.get("query", "No query generated.")
        sql_query = response.strip()
        sql_query = sql_query.replace("query", "").replace(":", "").replace("{","").replace("}","").replace("\"","")

        print(f"SQL: {sql_query}")

        # step 3: execute the SQL query
        result = duckdb.sql(sql_query).df()
        
        return result.to_string()
    except Exception as e:
        return f"Error accessing data: {str(e)}"

# Construct prompt based on analysis type and data subset
SYS_PROMPT_DATA_ANALYSIS = """
Analyze the following data: {data}
Your job is to answer the following question: {prompt}

The available columns are: {columns}
"""
# code for tool 2
def analyze_afcars_data(prompt: str, data,analysis_columns ) -> str:
    """Implementation of AI-powered sales data analysis"""
    formatted_prompt = SYS_PROMPT_DATA_ANALYSIS.format(data=data, prompt=prompt,columns=analysis_columns)

    #response = client.chat.completions.create(
    #    model=MODEL,
    #    messages=[{"role": "user", "content": formatted_prompt}],
    #)
    # Define the payload, with the model and the user prompt
    payload = {
        "model": MODEL,  
        #"messages": [{"role": "user", "content": prompt}],
        "format": "json",
        "prompt": formatted_prompt,
        "stream": False,
        "temperature": 0,
        "stop": "<|eot_id|>"
    }
    try:
        response = requests.post(OLLAMA_ENDPOINT, json=payload, headers=headers)
        # Check for successful response
        if response.status_code == 200:
            data = response.json()
            # Parse response to get the generated SQL query
            #print(f"{data}")
            generated_analysis = data.get("response", "No analysis generated.")
            return generated_analysis
        else:
            return f"Error: {response.status_code} - {response.text}"
        
    except Exception as e:
        return f"An exception occurred: {e}"
    
# Example usage
if __name__ == "__main__":
    # Define your prompt for the SQL query
    #print(f"Hello")
    #user_prompt = input("Please enter prompt: ")

    # Call the function to get the SQL query
    #result = lookup_afcars_data(query_prompt)

    #print(f"{result}")

    analysis_prompt = input("Please enter Data Analysis prompt:")
    analysis_columns = input("Please enter list of column to analyze in the dataset: ")
    columns = analysis_columns.split(',')

    df = pd.read_csv(DATA_FILE_PATH)
    
    analysis_result = analyze_afcars_data(analysis_prompt,df[columns],columns)

    print(f"{analysis_result}")

