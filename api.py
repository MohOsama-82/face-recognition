from fastapi import FastAPI, Path, HTTPException, Query
import json

app = FastAPI()

def load_data():
    with open('faces.json','r') as f:
        data = json.load(f)

    return data

@app.get("/")
def hello():
    return {'massage':'Hello world'}

@app.get('/about')
def about():
    return {'massage':'bay'}


@app.get('/view')
def view():
    data = load_data()

    return data

@app.get('/student/{student_id}')
def view_student(student_id: str = Path(..., description='ID of the sutdent in the DB',examples='name')):
    # load all the student 
    data = load_data()

    if student_id in data:
        return data[student_id]
    raise HTTPException(status_code=404, detail='student not found')

@app.get('/short')
def sort_student(sort_by: str = Query(..., description='sort on the basis of hegiht wegiht or bmi'),order: str = Query('asc', description='sort in asc or desc order')):

    valid_fields= ['hegiht', 'wegiht', 'bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'invaild field select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select between asc and desc')
    
    data = load_data()

    sort_order = True if order=='desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data
