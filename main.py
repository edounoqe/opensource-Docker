from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI()

DATA_FILE = "courses.json"


class Course(BaseModel):
    course_name: str
    year: int
    semester: str
    grade: str


def load_courses():
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_courses(courses):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(courses, file, ensure_ascii=False, indent=4)


@app.get("/")
def home():
    return {"message": "수강기록 관리 API입니다."}


@app.get("/courses")
def get_courses():
    courses = load_courses()
    return courses


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    courses = load_courses()

    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(status_code=404, detail="해당 수강기록을 찾을 수 없습니다.")


@app.post("/courses")
def create_course(course: Course):
    courses = load_courses()

    new_id = 1
    if courses:
        new_id = max(item["id"] for item in courses) + 1

    new_course = {
        "id": new_id,
        "course_name": course.course_name,
        "year": course.year,
        "semester": course.semester,
        "grade": course.grade
    }

    courses.append(new_course)
    save_courses(courses)

    return {
        "message": "수강기록이 추가되었습니다.",
        "course": new_course
    }


@app.put("/courses/{course_id}")
def update_course(course_id: int, updated_course: Course):
    courses = load_courses()

    for course in courses:
        if course["id"] == course_id:
            course["course_name"] = updated_course.course_name
            course["year"] = updated_course.year
            course["semester"] = updated_course.semester
            course["grade"] = updated_course.grade

            save_courses(courses)

            return {
                "message": "수강기록이 수정되었습니다.",
                "course": course
            }

    raise HTTPException(status_code=404, detail="해당 수강기록을 찾을 수 없습니다.")


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    courses = load_courses()

    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)
            save_courses(courses)

            return {
                "message": "수강기록이 삭제되었습니다.",
                "deleted_course": course
            }

    raise HTTPException(status_code=404, detail="해당 수강기록을 찾을 수 없습니다.")