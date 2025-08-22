# main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
import models
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# Create DB tables on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Dependency: DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ClassIn(BaseModel):
    class_name: str
    teacher_id: int

# --- USERS CRUD ---
@app.post("/users/")
def create_user(user: dict, db: Session = Depends(get_db)):
    new_user = models.Users(
        name=user["name"],
        email=user["email"],
        password_hash=user["password"], 
        role=user["role"]
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.get("/users/")
def get_users(db: Session = Depends(get_db)):
    users = db.query(models.Users).all()
    return users

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}")
def update_user(user_id: int, updated: dict, db: Session = Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    for key, value in updated.items():
        setattr(user, key, value)
    db.commit()
    return user

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}


# ✅ Create class
@app.post("/classes/")
def create_class(class_in: dict, db: Session = Depends(get_db)):
    # check teacher exists
    teacher = db.query(models.Users).filter(models.Users.user_id == class_in["teacher_id"]).first()
    #print("DEBUG ROLE:", teacher.role, " | VALUE:", teacher.role.value)

    if not teacher or teacher.role.value != "teacher":  
        raise HTTPException(status_code=400, detail="Invalid teacher_id")

    # create class
    new_class = models.Classes(
        class_name=class_in["class_name"],
        teacher_id=class_in["teacher_id"]
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    return new_class

# ✅ Get all classes
@app.get("/classes/")
def get_classes(db: Session = Depends(get_db)):
    return db.query(models.Classes).all()

# ✅ Get class by ID
@app.get("/classes/{class_id}")
def get_class(class_id: int, db: Session = Depends(get_db)):
    cls = db.query(models.Classes).filter(models.Classes.class_id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="Class not found")
    return cls

# ✅ Update class
@app.put("/classes/{class_id}")
def update_class(class_id: int, class_in: dict, db: Session = Depends(get_db)):
    db_class = db.query(models.Classes).filter(models.Classes.class_id == class_id).first()
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")

    # iterate over dict values
    for key, value in class_in.items():
        if key == "teacher_id":
            teacher = db.query(models.Users).filter(models.Users.user_id == value).first()
            if not teacher or teacher.role.value != "teacher":
                raise HTTPException(status_code=400, detail="Invalid teacher_id")
        setattr(db_class, key, value)

    db.commit()
    db.refresh(db_class)
    return db_class

# ✅ Delete class
@app.delete("/classes/{class_id}")
def delete_class(class_id: int, db: Session = Depends(get_db)):
    cls = db.query(models.Classes).filter(models.Classes.class_id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="Class not found")
    db.delete(cls)
    db.commit()
    return {"message": "Class deleted successfully"}

# ✅ CREATE assignment
@app.post("/assignments/")
def create_assignment(assignment_in: dict, db: Session = Depends(get_db)):
    # check if class exists
    class_obj = db.query(models.Classes).filter(models.Classes.class_id == assignment_in["class_id"]).first()
    if not class_obj:
        raise HTTPException(status_code=400, detail="Invalid class_id")
    
    if isinstance(assignment_in["due_date"], str):
        assignment_in["due_date"] = datetime.strptime(assignment_in["due_date"], "%Y-%m-%d")

    new_assignment = models.Assignments(
        class_id=assignment_in["class_id"],
        title=assignment_in["title"],
        description=assignment_in.get("description", ""),
        due_date=assignment_in.get("due_date")
    )
    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)
    return new_assignment


# ✅ READ all assignments
@app.get("/assignments/")
def get_assignments(db: Session = Depends(get_db)):
    return db.query(models.Assignments).all()


# ✅ READ single assignment
@app.get("/assignments/{assignment_id}")
def get_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.query(models.Assignments).filter(models.Assignments.assignment_id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment

# ✅ DELETE assignment
@app.delete("/assignments/{assignment_id}")
def delete_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.query(models.Assignments).filter(models.Assignments.assignment_id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    db.delete(assignment)
    db.commit()
    return {"message": "Assignment deleted successfully"}



# ✅ submission
@app.post("/submit/")
def submit_assignment(submit_in: dict, db: Session = Depends(get_db)):
    # check if class exists
    ass_obj = db.query(models.Classes).filter(models.Assignments.assignment_id == submit_in["assignment_id"]).first()
    if not ass_obj:
        raise HTTPException(status_code=400, detail="Invalid assignment_id")

    new_submit = models.Submissions(
        assignment_id=submit_in["assignment_id"],
        student_id=submit_in["student_id"],
        file_url=submit_in["file_url"]
    )
    db.add(new_submit)
    db.commit()
    db.refresh(new_submit)
    return new_submit

# get submissions
@app.get("/submit/")
def get_submission(db: Session = Depends(get_db)):
    return db.query(models.Submissions).all()


#announcements
@app.post("/announcement/")
def create_assignment(announcement_in: dict, db: Session = Depends(get_db)):
    # check if class exists
    class_obj = db.query(models.Classes).filter(models.Classes.class_id == announcement_in["class_id"]).first()
    if not class_obj:
        raise HTTPException(status_code=400, detail="Invalid class_id")

    new_announcement = models.Announcements(
        class_id=announcement_in["class_id"],
        title=announcement_in["title"],
        content=announcement_in.get("content", "")
    )
    db.add(new_announcement)
    db.commit()
    db.refresh(new_announcement)
    return new_announcement

# get announcements
@app.get("/announcement/")
def get_submission(db: Session = Depends(get_db)):
    return db.query(models.Announcements).all()
