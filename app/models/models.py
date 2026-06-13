from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime, func
from sqlalchemy.orm import relationship
from app.database.connection import Base

class Candidate(Base):
    __tablename__ = "candidates"

    candidate_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(50), nullable=True)
    linkedin = Column(String(255), nullable=True)
    github = Column(String(255), nullable=True)
    portfolio = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)

    # ORM relationships (with automatic cascade delete handling at ORM level as well)
    education = relationship("Education", back_populates="candidate", cascade="all, delete-orphan")
    experience = relationship("Experience", back_populates="candidate", cascade="all, delete-orphan")
    skills = relationship("Skill", back_populates="candidate", cascade="all, delete-orphan")
    ai_analysis = relationship("AIAnalysis", back_populates="candidate", cascade="all, delete-orphan")


class Education(Base):
    __tablename__ = "education"

    education_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id", ondelete="CASCADE"), nullable=False)
    degree = Column(String(255), nullable=False)
    institution = Column(String(255), nullable=False)
    year = Column(Integer, nullable=True)
    cgpa = Column(Float, nullable=True)

    candidate = relationship("Candidate", back_populates="education")


class Experience(Base):
    __tablename__ = "experience"

    experience_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id", ondelete="CASCADE"), nullable=False)
    company_name = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    duration = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    candidate = relationship("Candidate", back_populates="experience")


class Skill(Base):
    __tablename__ = "skills"

    skill_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id", ondelete="CASCADE"), nullable=False)
    skill_name = Column(String(100), nullable=False)
    skill_type = Column(String(100), nullable=True)

    candidate = relationship("Candidate", back_populates="skills")


class AIAnalysis(Base):
    __tablename__ = "ai_analysis"

    analysis_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    candidate_id = Column(Integer, ForeignKey("candidates.candidate_id", ondelete="CASCADE"), nullable=False)
    candidate_summary = Column(Text, nullable=True)
    recommended_roles = Column(Text, nullable=True)
    suitability_scores = Column(Text, nullable=True)
    strengths = Column(Text, nullable=True)
    improvement_areas = Column(Text, nullable=True)
    strongest_skills = Column(Text, nullable=True)
    domain = Column(String(255), nullable=True)
    seniority_level = Column(String(100), nullable=True)

    candidate = relationship("Candidate", back_populates="ai_analysis")
