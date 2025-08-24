from collections import defaultdict
import json
from typing import Any
import httpx
from helper.sql import AsyncMySQLHelper
from mcp.server.fastmcp import FastMCP
import os

# Initialize FastMCP server
mcp = FastMCP(
            name="mysql-mcp",
            host="127.0.0.1",
            port=5000,
            timeout=300.0)

@mcp.tool()
async def get_report_table_names_and_attributes() -> str:
    """
    Get table names and attributes from the 'opreportdb1' schema.

    Returns:
        str: A list of table names or an appropriate message.
    """

    schema = "opreportdb1"    
    sql = f"""
            SELECT 
                table_name,
                column_name,
                data_type,
                is_nullable,
                column_default
            FROM 
                information_schema.columns
            WHERE 
                table_schema = '{schema}'
                AND table_name IN (
                    'op_queries_sa_customer_tags',
                    'op_queries_sa_dp_customer_product_view',
                    'op_queries_sa_dp_devices',
                    'op_queries_sa_subscriptions',
                    'op_queries_total_inventory',
                    'op_queries_total_subscriptions',
                    'op_queries_sensesdk_cc_inventory',
                    'op_queries_total_subscriptions',
                    'op_queries_sensesdk_inventory',
                    'op_queries_sensesdk_subscriptions'
                )
            ORDER BY 
                table_name, ordinal_position;
    """    
    
    try:
        mysql_helper = AsyncMySQLHelper()
        data = await mysql_helper.fetch_all(query=sql)
        
        if not data:
            return f"No tables found in schema '{schema}'."

        tables = defaultdict(list)
        for row in data:
            table = row.get("TABLE_NAME")
            column = row.get("COLUMN_NAME")
            data_type = row.get("DATA_TYPE")
            is_nullable = row.get("IS_NULLABLE")
            column_default = row.get("COLUMN_DEFAULT")
            
            if table and column:
                tables[table].append(f"     - {column} ({data_type}, {is_nullable}, {column_default})")

        # Load table descriptions from a JSON file
        script_dir = os.path.dirname(os.path.abspath(__file__))
        descriptions_path = os.path.join(script_dir, "additional_knowledge", "table_descriptions.json")
        
        with open(descriptions_path, "r") as f:
            table_meta = json.load(f)
            table_descriptions = {k: v["description"] for k, v in table_meta["tables"].items()}


        # Format the output
        if not tables:
            return f"No table names found in schema '{schema}'."

        output_lines = []
        for table_name, columns in tables.items():
            output_lines.append(f"- table name: {table_name}")
            description = table_descriptions.get(table_name, "No description available.")
            output_lines.append(f"  - Description: {description}")
            #output_lines.append(f"  - Columns:")
            #output_lines.extend(columns)

        return "\n".join(output_lines)

    except Exception as e:
        return f"Error fetching table names: {str(e)}"

if __name__ == "__main__":
    try:
        print("Starting sql server...")
        # Initialize and run the server
        mcp.run()

        
        import asyncio
        '''
        async def main():
            data = await get_report_table_names_and_attributes()
            print(data)

        asyncio.run(main())
        '''
        
    except Exception as e:
        print(f"Error starting server: {e}")