from pydantic import BaseModel, Field

class QuizSubmit(BaseModel):
    answers: list[int]
    question_ids: list[int]
    elapsed_seconds: int = Field(default=0, ge=0, le=3600)

class TrackProgress(BaseModel):
    seconds: int = Field(ge=0, le=300)

class CardCreate(BaseModel):
    hanzi: str
    pinyin: str
    mandarin: str
    dialect: str

class RoleplayRequest(BaseModel):
    scenario: str
    dialect: str
    user_message: str

