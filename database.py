

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-98077b7dab6341dd8ee56869142571f0-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA5MTE2ODMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhNjliLWFiMDEtNzI3Mi05NWQ3LWE0NDU3YjcyNWM3ZCJdfSwicnciOnsibnMiOlsiMDE5ZWE2OWItYWIwMS03MjcyLTk1ZDctYTQ0NTdiNzI1YzdkIl19fSwicmlkIjoiM2YxYjAyYTMtNWZkYy00MzVlLTg5YjEtYjMyYTA5ZDJmOTBmIn0.LmxSJdzIKu5H2NtMhHEf6m-ZDTZc762f2Wpi_1xe7WieeWVUfGWGX9POHEQQgOzieG9tppRfdkSpGvOZvz-BAA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

