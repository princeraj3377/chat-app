from sqlalchemy import Integer,String,Column,DateTime,Text,ForeignKey
from sqlalchemy.sql import func
from database import Base
from sqlalchemy.orm import relationship




class User(Base):
    __tablename__ ="person"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,nullable=False)
    email=Column(String,unique=True,nullable=False)
    password = Column(String,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now())
    send_message  =  relationship(
        "Message",
        foreign_keys="Message.sender_id",
        back_populates="sender"
    )

    received_message = relationship(
        "Message",
        foreign_keys="Message.receiver_id",
        back_populates="receiver"
    )




class Message(Base):
    __tablename__ = "message"
    id= Column(Integer,primary_key=True,index=True)
    sender_id = Column(Integer,ForeignKey("person.id"),nullable=False)
    receiver_id = Column(Integer,ForeignKey("person.id"),nullable=False)
    content = Column(Text,nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())


    sender = relationship(
        "User",
        foreign_keys=[sender_id],
        back_populates="send_message"
    )
    receiver = relationship(
        "User",
        foreign_keys=[receiver_id],
        back_populates="received_message"

    )
