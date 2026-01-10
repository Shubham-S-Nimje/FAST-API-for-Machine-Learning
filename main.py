from fastapi import FastAPI, Path, HTTPException, Query
import json
from pydantic import BaseModel, Field, field_validator, computed_field
from typing import Annotated, Literal

app = FastAPI()

class patient(BaseModel):
    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name of the patient', examples=['Shubham nimje'])]
    email: Annotated[str, Field(..., description='Email of the patient', examples=['shubhamnimje@gmail.com'])]
    city: Annotated[str, Field(..., description='City where the patient is living', examples=['Pune'])]
    age: Annotated[str, Field(..., gt=0, lt=120, description='Age of the patient', examples=['30'])]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Age of the patient', examples=['Male'])]
    height: Annotated[float, Field(..., gt=0, description='height of the patient in feets', examples=['5.8'])]
    weight: Annotated[float, Field(..., gt=0, description='weight of the patient in kgs', examples=['58'])]

    @field_validator('name')
    @classmethod
    def transform_name(cls, value):
        return value.upper()

    @field_validator('email')
    @classmethod
    def email_validator(cls, value):
        valid_domains = ['gmail.com', 'hdfc.com', 'icici.com']
        domain_name = value.split('@')[-1]

        if domain_name not in valid_domains:
            raise ValueError('Not a valid number')
    
    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height ** 2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:

        if self.bmi < 19:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'Obese'
        
def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

@app.get("/")
def home():
    return {'message':'Patient Management System API'}

@app.get('/about')
def about():
    return {'message': 'A fully functional API to manage your patient records'}

@app.get("/patients")
def view_patients(sort_by: str = Query(..., description='Sort on the basis of height, weight or bmi'), order: str = Query('asc', description='sort in asc or desc order')):
    valid_fields = ['height', 'weight', 'bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'Invalid field select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select between asc and desc')

    #load all the patients
    data = load_data()

    sort_order = True if order=='desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description='ID of the patient in the DB', example='P001')):
    #load all the patients
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='patient not found')