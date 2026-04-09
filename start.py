#Endpoint ka matlab hai specific combination of route + HTTP method (GET, POST, PUT, DELETE).

from fastapi import FastAPI,Path,HTTPException,Query
import json
app = FastAPI()     #The uvicorn server uses this object to listen to clients request.
def load_data ():
    with open('patient.json','r') as f:
        data = json.load(f)
       
    return data

@app.get("/")    # get("/") ye endpoint hai
def hello():
    return {"message":"patient management system API"}   

@app.get("/about") # /about ye route hai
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
