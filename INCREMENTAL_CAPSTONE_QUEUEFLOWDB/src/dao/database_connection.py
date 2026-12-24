
import pyodbc


class DatabaseConnection:

    SERVER = "localhost"
    DATABASE = "QueueFlowDB"
    DRIVER = "ODBC Driver 18 for SQL Server"

    @staticmethod
    def get_connection():
        connection_string = (
            f"DRIVER={{{DatabaseConnection.DRIVER}}};"
            f"SERVER={DatabaseConnection.SERVER};"
            f"DATABASE={DatabaseConnection.DATABASE};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )

        return pyodbc.connect(connection_string)

    @staticmethod
    def test_connection():
        connection = None

        try:
            connection = DatabaseConnection.get_connection()

            cursor = connection.cursor()
            cursor.execute("SELECT DB_NAME()")

            database_name = cursor.fetchone()[0]

            print("Database connected successfully!")
            print("Connected database:", database_name)

            return True

        except pyodbc.Error as error:
            print("Database connection failed:")
            print(error)

            return False

        finally:
            if connection:
                connection.close()


if __name__ == "__main__":
    DatabaseConnection.test_connection()
