
from backend.db.base import Base
from backend.db.session import engine

from backend.models.employee import Employee
from backend.models.organization import Organization
from backend.models.user import User
from backend.models.document import Document
from backend.models.document_chunk import DocumentChunk
from backend.models.conversation import Conversation
from backend.models.message import Message
from backend.models.api_usage import APIUsage
from backend.models.auth_rate_limit import AuthRateLimit


def init_db():

    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":

    init_db()

    print("Database tables created successfully")
