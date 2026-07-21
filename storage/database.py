"""MySQL database initialization and connection helpers."""

import os

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor


def get_mysql_config() -> dict:
    """Return MySQL connection config from environment variables."""
    load_dotenv()
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "jobmatch_agent"),
        "charset": os.getenv("MYSQL_CHARSET", "utf8mb4"),
        "cursorclass": DictCursor,
        "autocommit": True,
    }


def get_connection():
    """Create a MySQL connection."""
    return pymysql.connect(**get_mysql_config())


def init_database() -> None:
    """Initialize MySQL tables."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS analysis_records (
                    id VARCHAR(64) PRIMARY KEY,
                    created_at DATETIME NOT NULL,
                    source_type VARCHAR(20) NOT NULL,
                    jd_title VARCHAR(255),
                    candidate_name VARCHAR(100),
                    target_position VARCHAR(255),
                    overall_score INT,
                    report LONGTEXT NOT NULL,
                    payload_json JSON NOT NULL,
                    INDEX idx_analysis_records_created_at (created_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
