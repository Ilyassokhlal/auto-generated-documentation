from fastapi import APIRouter, Depends, Query, BackgroundTasks, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional
from app.database import get_db
from app.models.student import Student
from app.models.user import User
from app.schemas.student import StudentCreate, StudentUpdate, StudentPatch, StudentResponse
from app.utils.exceptions import NotFoundException, DuplicateException, BadRequestException
from app.utils.security import get_current_user
from app.utils.notifications import log_activity, send_notification
from app.utils.limiter import limiter

router = APIRouter(prefix="/students", tags= ["Students"])

def get_student_or_404(db: Session, student_id: int) -> Student:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("Student", student_id)
    return student

@router.post("/", response_model=StudentResponse, status_code=201,
    responses={
        422: {"description": "Validation Error"},
        401: {"description": "Not authenticated"},
        409: {"description": "Student already exists"}
    },
    summary="Add a new student. Only one student profile is allowed per user.",
)
@limiter.limit("20/minute")
def add_student(request: Request, student: StudentCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Add a new student to the database.
    
    - Each user can only have one student profile.
    - The student record is associated with the currently authenticated user.
    - Returns the created student with its data.
    """
    existing_profile = db.query(Student).filter(Student.user_id == current_user.id).first()
    if existing_profile:
        raise BadRequestException("This user already has a student profile. Only one student profile is allowed per user.")

    db_student = Student(**student.model_dump(), user_id=current_user.id)
    try:
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
    except IntegrityError:
        db.rollback()
        raise DuplicateException("Student", "email", student.email)
    
    background_tasks.add_task(send_notification, email=student.email, message=f"Hi {student.name}. You have been successfully added as a student!")

    print(f"Background task added to send confirmation email to {student.email}")

    background_tasks.add_task(log_activity, user_id=current_user.id, action="Student added")

    return db_student

@router.get("/", response_model=list[StudentResponse],
    responses={
        429: {"description": "Too many requests"},
    },
    summary="List all students",
)
@limiter.limit("60/minute")
def list_students(
    request: Request,
    grade_level: Optional[int] = None,
    is_enrolled: Optional[bool] = Query(default=True),
    db: Session = Depends(get_db)
):
    """
    List all students in the database, with optional filtering.
    
    - grade_level: Filter students by their grade level (1-12).
    - is_enrolled: Filter students by their enrollment status (defaults to true upon adding a student).
    """
    query = db.query(Student)

    if is_enrolled is not None:
        query = query.filter(Student.is_enrolled == is_enrolled)
    if grade_level:
        query = query.filter(Student.grade_level == grade_level)

    return query.all()

@router.get("/{student_id}", response_model=StudentResponse,
    responses={
        404: {"description": "Student not found"},
        429: {"description": "Too many requests"},
    },
    summary="Get a specific student by ID",
)
@limiter.limit("60/minute")
def get_student(request: Request,student_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific student by their ID.
    - Returns the student data if found.
    - Raises a 404 error if the student does not exist.
    """
    return get_student_or_404(db, student_id)

@router.put("/{student_id}", response_model=StudentResponse,
    responses={
        400: {"description": "Bad Request"},
        401: {"description": "Not authenticated"},
        404: {"description": "Student not found"},
        429: {"description": "Too many requests"},
    },
    summary="Update a specific student by ID",
)
@limiter.limit("20/minute")
def update_student(request: Request, student_id: int, data: StudentUpdate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Fully update a specific student by their ID.

    - All fields must be provided.
    - Raises a 400 error if the student is archived and an attempt is made to re-enroll them.
    - Returns the updated student data.
    - Archived students cannot be re-enrolled.
    """
    
    db_student = get_student_or_404(db, student_id)

    if db_student.is_enrolled is False and data.is_enrolled is True:
        raise BadRequestException("Archived students cannot be re-enrolled")

    for field, value in data.model_dump().items():
        setattr(db_student, field, value)
    db.commit()
    db.refresh(db_student)

    background_tasks.add_task(send_notification, email=db_student.email, message=f"Hi {db_student.name}. Your information has been fully updated!")

    print(f"Background task added to send update confirmation email to {db_student.email}")

    background_tasks.add_task(log_activity, user_id=current_user.id, action="Student fully updated")

    return db_student

@router.patch("/{student_id}", response_model=StudentResponse,
    responses={
        400: {"description": "Bad Request"},
        401: {"description": "Not authenticated"},
        404: {"description": "Student not found"},
        429: {"description": "Too many requests"},
    },
    summary="Partially update a specific student by ID",
)
@limiter.limit("20/minute")
def patch_student(request: Request, student_id: int, data: StudentPatch, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Partially update a specific student by their ID.

    - Only the fields provided in the request will be updated.
    - Raises a 400 error if the grade level is not between 1 and 12.
    - Returns the updated student data.
    - Archived students cannot be re-enrolled.
    """

    if data.grade_level is not None and (data.grade_level < 1 or data.grade_level > 12):
        raise BadRequestException("grade level must be between 1 and 12")

    db_student = get_student_or_404(db, student_id)

    if db_student.is_enrolled is False and data.is_enrolled is True:
        raise BadRequestException("Archived students cannot be re-enrolled")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(db_student, field, value)
    db.commit()
    db.refresh(db_student)
    
    background_tasks.add_task(send_notification, email=db_student.email, message=f"Hi {db_student.name}. Your information has been partially updated!")

    print(f"Background task added to send confirmation email to {db_student.email}")
    
    background_tasks.add_task(log_activity, user_id=current_user.id, action="Student partially updated")
    
    return db_student

@router.delete("/{student_id}", status_code=204,
    responses={
        400: {"description": "Bad Request"},
        401: {"description": "Not authenticated"},
        404: {"description": "Student not found"},
        429: {"description": "Too many requests"},
    },
    summary="Delete a specific student by ID",
)
@limiter.limit("20/minute")
def delete_student(request: Request, student_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Delete a specific student by their ID.

    - Only students who are not currently enrolled can be deleted.
    - Raises a 400 error if an attempt is made to delete an active student.
    - Returns a 204 status code upon successful deletion.
    """
    db_student = get_student_or_404(db, student_id)
    if db_student.is_enrolled is True:
        raise BadRequestException("Active students cannot be deleted")
    db.delete(db_student)
    db.commit()

    background_tasks.add_task(log_activity, user_id=current_user.id, action="Student deleted")
