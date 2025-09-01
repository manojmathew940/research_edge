"""
Basic PostgreSQL connection using psycopg2.
This module handles connecting to your battery_literature database.
"""

import psycopg2
import psycopg2.extras
import os
from typing import Optional, Dict, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection parameters
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "battery_literature",
    "user": "postgres",
    "password": "postgres",
}


def get_connection():
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        return connection
    except psycopg2.Error as e:
        logger.error(f"Database connection failed: {e}")
        raise


def execute_query(query: str, params: Optional[tuple] = None) -> Optional[list]:
    try:
        with get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query, params)

                if cursor.description is not None:
                    results = cursor.fetchall()
                else:
                    results = None

                if not conn.autocommit:
                    conn.commit()

                return results
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        return None


def test_connection():
    query = """
        SELECT 1
        FROM works_raw
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                logger.info(f"Query executed successfully")
                return True
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        return None


def test_all_data():
    query = """
        SELECT 
            *
        FROM works_raw
        ORDER BY id;
    """

    results = execute_query(query)
    return results


if __name__ == "__main__":
    test_connection()

    # results = test_all_data()
    # print(results)
