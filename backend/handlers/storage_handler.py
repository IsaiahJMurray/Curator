import os
from dotenv import load_dotenv
from flask import json
import google
from google.cloud import storage
from google.cloud.sql.connector import Connector, IPTypes
from handlers.project import Project
import pymysql
import sqlalchemy


DOCUMENTATION_FOLDER = "documentation"
PROJECTS_FOLDER = "projects"
class StorageHandler:
    def __init__(self, bucket_name=None):
        if bucket_name is None:
            bucket_name = os.getenv("GOOGLE_CLOUD_BUCKET")
            if bucket_name is None:
                raise ValueError("GOOGLE_CLOUD_BUCKET environment variable not set and no bucket_name provided.")
        self.bucket_name = bucket_name
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)

        # initialize Connector object
        self.connector = Connector()

        # initialize SQLAlchemy connection pool with Connector
        self.connection_pool = self.connect_with_connector()

    def connect_with_connector(self) -> sqlalchemy.engine.base.Engine:

        instance_connection_name = f"{os.environ['DB_PROJECT']}:{os.environ['DB_REGION']}:{os.environ['DB_INSTANCE']}"
        db_user = os.environ["DB_USER"]  # e.g. 'my-db-user'
        db_pass = os.environ["DB_PASSWORD"]  # e.g. 'my-db-password'
        db_name = os.environ["DB_NAME"]  # e.g. 'my-database'
        print(instance_connection_name, db_user, db_name)
        ip_type = IPTypes.PRIVATE if os.environ.get("PRIVATE_IP") else IPTypes.PUBLIC

        # initialize Cloud SQL Python Connector object
        connector = Connector(ip_type=ip_type, refresh_strategy="LAZY")

        def getconn() -> pymysql.connections.Connection:
            conn: pymysql.connections.Connection = connector.connect(
                instance_connection_name,
                "pymysql",
                user=db_user,
                password=db_pass,
                db=db_name,
            )
            return conn

        pool = sqlalchemy.create_engine(
            "mysql+pymysql://",
            creator=getconn,
            # ...
        )
        return pool
    def save_documentation_file(self, filename, content):
        blob = self.bucket.blob(f"{DOCUMENTATION_FOLDER}/{filename}")
        blob.upload_from_string(content)

    def load_documentation_file(self, filename):
        blob = self.bucket.blob(f"{DOCUMENTATION_FOLDER}/{filename}")
        try:
            return blob.download_as_text()
        except google.cloud.exceptions.NotFound:
            print(f"File {filename} not found.")
            return None
    
    def save_project_metadata_sql(self, project:Project):
        with self.connection_pool.connect() as conn:
            metadata = project.to_dict()
            metadata_json = json.dumps(metadata)
            stmt = sqlalchemy.text("""
                INSERT INTO projects (id, name, metadata, documentation_file_path, thread, repos, project_code, quality, tags, description) 
                VALUES (:id, :name, :metadata, :documentation_file_path, :thread, :repos, :project_code, :quality, :tags, :description)
                ON DUPLICATE KEY UPDATE
                name = :name,
                metadata = :metadata,
                documentation_file_path = :documentation_file_path,
                thread = :thread,
                repos = :repos,
                project_code = :project_code,
                quality = :quality,
                tags = :tags,
                description = :description
            """)
            conn.execute(stmt, {"id": project.id, "name": project.name, "metadata": metadata_json, "documentation_file_path": project.documentation_file_path, "thread": project.thread, "repos": json.dumps(project.repos), "project_code": project.flavor.project_code, "quality": project.flavor.quality, "tags": json.dumps(project.flavor.tags), "description": project.flavor.description})
            conn.commit()
    
    def load_project_metadata_sql(self, project_id):
        with self.connection_pool.connect() as conn:
            stmt = sqlalchemy.text("SELECT metadata FROM projects WHERE id = :id")
            result = conn.execute(stmt, {"id": project_id}).fetchone()
            if result:
                metadata = json.loads(result[0])
            
                project = Project()
                project.load_from_sql(metadata)
                return project
            else:
                print(f"Project with ID {project_id} not found.")
                return None
            
    def get_id_from_project_name_sql(self, project_name):
        with self.connection_pool.connect() as conn:
            stmt = sqlalchemy.text("SELECT id FROM projects WHERE name = :name")
            result = conn.execute(stmt, {"name": project_name}).fetchone()
            if result:
                return result[0]
            else:
                print(f"Project with name {project_name} not found.")
                return None
            
    def get_project_list_sql(self):
        """Returns a list of all projects in the database with their IDs, names, documentation paths, and repos."""
        with self.connection_pool.connect() as conn:
            stmt = sqlalchemy.text("SELECT id, name, repos, documentation_file_path FROM projects")
            results = conn.execute(stmt).fetchall()
            project_list = [{"id": row[0], "name": row[1], "repos": json.loads(row[2]), "documentation_file_path": row[3]} for row in results]
            return project_list
    import atexit
    @atexit.register
    def _close_connector(self):
        # sync close is fine for Connector()
        self.connector.close()


if __name__ == "__main__":
    # Print all entries in the projects table
    load_dotenv()
    storage_handler = StorageHandler()
    with storage_handler.connection_pool.connect() as conn:
        # Create a temporary projects entry for demonstration
        project=Project(name="Temporary Project")
        print(f"Created project with ID: {project.id} and name: {project.name}")
        storage_handler.save_project_metadata_sql(project)

        stmt = sqlalchemy.text("SELECT id, name FROM projects")
        results = conn.execute(stmt).fetchall()
        for row in results:
            print(f"Project ID: {row[0]}, Name: {row[1]}")