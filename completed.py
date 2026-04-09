from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
import json
from typing import Annotated,Literal,Optional

app = FastAPI()   
class Patient(BaseModel):

    id:Annotated[str,Field(...,description='ID of the patient',examples=['P001'])]
    name:Annotated[str,Field(...,description='name of the patient')]
    city:Annotated[str,Field(...,description='city where the patient is living')]
    age:Annotated[int,Field(...,gt=0,lt=120,description='Age of the patient')]
    gender:Annotated[Literal['male','female','others'],Field(...,description='Gender of the patient')]
    height:Annotated[float,Field(...,gt=0,description='Height of the patient in mtr')]
    weight:Annotated[float,Field(...,gt=0,description='weight of the patient in kg')]

    @computed_field
    @property
    def bmi(self) ->float:
        bmi = round((self.weight)/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return 'underweight'
        elif self.bmi<25:
            return 'normal'
        else:
            return 'obese'      

class PatientUpdate(BaseModel): # new pydantic model for update the information.
 name:Annotated[Optional[str],Field(default=None)]
 city:Annotated[Optional[str],Field(default=None)]
 age:Annotated[Optional[int],Field(default=None)]
 gender:Annotated[Optional[Literal['male','female']],Field(default=None)]
 height:Annotated[Optional[float],Field(default=None,gt=0)]
 weight:Annotated[Optional[float],Field(default=None,gt=0)]


def load_data():
    with open('patient.json','r') as f:
        data = json.load(f)
        
    return data

def save_data(data):
    with open('patient.json','w') as f:
        json.dump(data,f)

@app.get("/")    
def hello():
    return {"message":"patient management system API"}   

@app.get("/about")
def about():
    return {'message':'A fully functional API to manage your patient records'}

@app.get('/view')
def view():
    data = load_data()

    return data

@app.get('/patient/{patient_id}') # path parameter to show specific data
def view_patient(patient_id:str=Path(...,description='Id of the patient in the DB',example='P001')): # three dot make this required.
    # load all the data
    data=load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail='patient not found')

@app.get('/sort') # query parameter used to do specific work like searching,filtering,sorting based on specific data.
def sort_patients(sort_by:str=Query(...,description='sort on the basis of height,weight or bmi'),order:str=Query('asc',description='sort in asc or desc order')):

    valid_fields = ['height','weight','bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail=f'invalid fields select from{valid_fields}')
    
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='invalid order select')
    
    sorted_order = True if order=="desc" else False
    data =load_data()
    sorted_data = sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sorted_order)

    return sorted_data


@app.post('/create') # now create data and save in json
def create_patient(patient:Patient):

    # load existing data
    data  = load_data()

    # check if patient already exist
    if patient.id in data:
        raise HTTPException(status_code=400,detail='patinet already exist')

    # new patient add to the database
    data[patient.id]=patient.model_dump(exclude=['id']) #patient object ko dictionary me bdal deta hai

    # save into json file
    save_data(data)

    return JSONResponse(status_code=201,content={'message':'patient created succsessfully'})

@app.put('/edit/{patient_id}')
def update_patient(patient_id:str,patient_update:PatientUpdate):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='patient not found')
    
    existing_patient_info = data[patient_id]

    updated_patient_info=patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existing_patient_info[key] = value 

    # if weight change then bmi and verdict also get changed
    #existing_patient_info -> pydantic object ->updated bmi+verdict
    existing_patient_info['id'] = patient_id # include id to dict then change into pydantic object
    patient_pydantic_obj=Patient(**existing_patient_info) 

    # pydantic object-> dictionary
    existing_patient_info=patient_pydantic_obj.model_dump(exclude='id')
    # add this dictionary to data
    data[patient_id] = existing_patient_info
    #save data
    save_data(data)
    return JSONResponse(status_code=200,content={'message':'patient updated'})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    # load data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    del data[patient_id]

    save_data(data)
    return JSONResponse(status_code=200,content={'message':'patient deleted'})






