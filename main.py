from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="Student Management API")


students = [
    {
        "id": 1,
        "code": "SV001",
        "name": "Nguyen Van A",
        "email": "a@gmail.com",
        "age": 20
    },
    {
        "id": 2,
        "code": "SV002",
        "name": "Tran Thi B",
        "email": "b@gmail.com",
        "age": 22
    },
    {
        "id": 3,
        "code": "SV003",
        "name": "Le Van C",
        "email": "c@gmail.com",
        "age": 18
    }
]


class Student(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None, ge=0),
    max_age: Optional[int] = Query(None, ge=0)
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["name"].lower()
            or keyword in s["code"].lower()
            or keyword in s["email"].lower()
        ]

    if min_age is not None:
        result = [
            s for s in result
            if s["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            s for s in result
            if s["age"] <= max_age
        ]

    return result



@app.get("/students/{student_id}")
def get_student(
    student_id: int = Path(..., ge=1)
):
    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


@app.post("/students")
def create_student(student: Student):

    for s in students:
        if s["code"].lower() == student.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    new_id = max(s["id"] for s in students) + 1 if students else 1

    new_student = {
        "id": new_id,
        **student.model_dump()
    }

    students.append(new_student)

    return {
        "message": "Student created successfully",
        "data": new_student
    }


@app.put("/students/{student_id}")
def update_student(
    student_id: int = Path(..., ge=1),
    student: Student = ...
):

    for index, s in enumerate(students):

        if s["id"] == student_id:

            for other in students:
                if (
                    other["id"] != student_id
                    and other["code"].lower() == student.code.lower()
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Student code already exists"
                    )

            students[index] = {
                "id": student_id,
                **student.model_dump()
            }

            return {
                "message": "Student updated successfully",
                "data": students[index]
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


@app.delete("/students/{student_id}")
def delete_student(
    student_id: int = Path(..., ge=1)
):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            deleted = students.pop(index)
            return {
                "message": "Student deleted successfully",
                "data": deleted
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )