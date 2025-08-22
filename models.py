from sqlalchemy import Column, Integer, String, Text, Enum, ForeignKey, DateTime, DECIMAL
from sqlalchemy.orm import relationship, declarative_base
import enum
from datetime import datetime

Base = declarative_base()

class UserRole(enum.Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"

class Users(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    classes = relationship("Classes", back_populates="teacher")
    enrollments = relationship("Enrollments", back_populates="student")
    submissions = relationship("Submissions", back_populates="student")


class Classes(Base):
    __tablename__ = "classes"

    class_id = Column(Integer, primary_key=True, index=True)
    class_name = Column(String(150), nullable=False)
    description = Column(Text)
    teacher_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    teacher = relationship("Users", back_populates="classes")
    assignments = relationship("Assignments", back_populates="class_")
    announcements = relationship("Announcements", back_populates="class_")
    enrollments = relationship("Enrollments", back_populates="class_")


class Enrollments(Base):
    __tablename__ = "enrollments"

    enrollment_id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.class_id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    enrolled_at = Column(DateTime, default=datetime.utcnow)

    class_ = relationship("Classes", back_populates="enrollments")
    student = relationship("Users", back_populates="enrollments")


class Assignments(Base):
    __tablename__ = "assignments"

    assignment_id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.class_id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    due_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    class_ = relationship("Classes", back_populates="assignments")
    submissions = relationship("Submissions", back_populates="assignment")


class Submissions(Base):
    __tablename__ = "submissions"

    submission_id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.assignment_id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    file_url = Column(String(255))
    grade = Column(DECIMAL(5,2))
    feedback = Column(Text)

    assignment = relationship("Assignments", back_populates="submissions")
    student = relationship("Users", back_populates="submissions")


class Announcements(Base):
    __tablename__ = "announcements"

    announcement_id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.class_id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    posted_at = Column(DateTime, default=datetime.utcnow)

    class_ = relationship("Classes", back_populates="announcements")
