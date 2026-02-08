from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from models import Base, Course, Enrollment

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Online Courses API",
    description="REST API онлайн-курсів студентів для навчання та підвищення кваліфікації",
    version="1.0"
)

templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user():
    # return {"id": 1, "username": "test_admin", "role": "admin"}
     return {"id": 2, "username": "test_user", "role": "user"}


@app.get("/")
def home():
    return RedirectResponse("/courses")


# READ
@app.get("/courses")
def read_courses(request: Request, db: Session = Depends(get_db)):
    user = get_current_user()
    courses = db.query(Course).all()

    return templates.TemplateResponse(
        "courses.html",
        {
            "request": request,
            "courses": courses,
            "user": user
        }
    )


# CREATE
@app.get("/courses/create")
def create_course_form(request: Request):
    user = get_current_user()

    if user["role"] != "admin":
        return HTMLResponse("Доступ заборонено", status_code=403)

    return templates.TemplateResponse(
        "course_create.html",
        {"request": request}
    )


@app.post("/courses/create")
def create_course(
    title: str = Form(...),
    description: str = Form(...),
    db: Session = Depends(get_db)
):
    user = get_current_user()

    if user["role"] != "admin":
        return HTMLResponse("Доступ заборонено", status_code=403)

    course = Course(title=title, description=description)
    db.add(course)
    db.commit()

    return RedirectResponse("/courses", status_code=303)


# UPDATE
@app.get("/courses/edit/{course_id}")
def edit_course_form(course_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user()

    if user["role"] != "admin":
        return HTMLResponse("Доступ заборонено", status_code=403)

    course = db.query(Course).get(course_id)

    return templates.TemplateResponse(
        "course_edit.html",
        {"request": request, "course": course}
    )


@app.post("/courses/edit/{course_id}")
def update_course(
    course_id: int,
    title: str = Form(...),
    description: str = Form(...),
    db: Session = Depends(get_db)
):
    user = get_current_user()

    if user["role"] != "admin":
        return HTMLResponse("Доступ заборонено", status_code=403)

    course = db.query(Course).get(course_id)
    course.title = title
    course.description = description
    db.commit()

    return RedirectResponse("/courses", status_code=303)


# DELETE
@app.get("/courses/delete/{course_id}")
def delete_course(course_id: int, db: Session = Depends(get_db)):
    user = get_current_user()

    if user["role"] != "admin":
        return HTMLResponse("Доступ заборонено", status_code=403)

    course = db.query(Course).get(course_id)
    db.delete(course)
    db.commit()

    return RedirectResponse("/courses", status_code=303)


# ЗАПИС НА КУРС
@app.get("/courses/enroll/{course_id}")
def enroll(course_id: int, db: Session = Depends(get_db)):
    user = get_current_user()

    if user["role"] != "user":
        return HTMLResponse("Тільки користувач може записуватися на курс", status_code=403)

    enrollment = Enrollment(
        user_id=user["id"],
        course_id=course_id
    )
    db.add(enrollment)
    db.commit()

    return RedirectResponse("/courses", status_code=303)