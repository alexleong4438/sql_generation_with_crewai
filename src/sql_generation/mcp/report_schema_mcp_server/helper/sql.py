import logging
import os
import aiomysql
from dotenv import load_dotenv
from helper.secret_manager import get_secret

# Load environment variables from .env file
load_dotenv()

# Retry configuration
MAX_RETRIES = 3

class AsyncMySQLHelper:
    def __init__(self, config=None):
        """
        Initializes the MySQLHelper with a config object.
        :param config: A MySQLConfig object with host, user, password, database.
        """
        if config:
            self.config = config
        else:
            # Try to fetch credentials from AWS Secrets Manager first
            try:
                secret_config = get_secret("ew1-op-application-db-credentials")
                self.config = {
                    "host": secret_config.get("host"),
                    "user": secret_config.get("username", secret_config.get("user")),  # Handle both username and user
                    "password": secret_config.get("password"),
                    "db": secret_config.get("dbname", secret_config.get("db", "fscportaldb")),
                }
            except Exception as e:
                logging.warning(f"Failed to get secrets from AWS Secrets Manager: {e}")
                # Fallback to environment variables
                self.config = {
                    "host": os.getenv("DB_HOST"),
                    "user": os.getenv("DB_USER"),
                    "password": os.getenv("DB_PASSWORD"),
                    "db": os.getenv("DB_NAME", "fscportaldb"),
                }
                
                # Check if all required environment variables are set
                if not all([self.config["host"], self.config["user"], self.config["password"]]):
                    raise ValueError("Database credentials not found in AWS Secrets Manager or environment variables")

    async def _connect(self):
        """
        Establishes a new database connection.
        :return: A MySQL connection object.
        """
        return await aiomysql.connect(
            **self.config
        )
    
    async def fetch_all(self, query, params=None):
        """
        Executes a SELECT query and returns all rows.

        :param query: The SQL SELECT query.
        :param params: Optional tuple of query parameters.
        :return: List of rows as dictionaries.
        """
        for attempt in range(MAX_RETRIES):
            try:
                attempt += 1
                logging.info(f"Attempt {attempt} to fetch data from MySQL") 
                conn = await self._connect()
                async with conn.cursor(aiomysql.DictCursor) as cursor:
                    await cursor.execute(query, params or ())
                    result = await cursor.fetchall()
                conn.close()
                return result
            except Exception as e:
                logging.error(f"AsyncMySQLHelper fetch_all failed: {e}")
                raise

    async def fetch_one(self, query, params=None):
        result = await self.fetch_all(query, params)
        return result[0] if result else None

    async def execute(self, query, params=None):
        try:
            conn = await self._connect()
            async with conn.cursor() as cursor:
                await cursor.execute(query, params or ())
                await conn.commit()
                lastrowid = cursor.lastrowid or cursor.rowcount
            conn.close()
            return lastrowid
        except Exception as e:
            logging.error(f"AsyncMySQLHelper execute failed: {e}")
            raise
