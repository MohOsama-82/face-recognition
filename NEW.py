from pydantic import BaseModel, EmailStr, AnyUrl, Field, field_validator
from typing import List, Dict, Optional, Annotated

class Patient(BaseModel):

    name: str 
    email: EmailStr
    age: int 
    weight: float 
    married: bool
    allergies: List[str]
    contact_details: Dict[str, str]
     
    @field_validator("email")
    @classmethod
    def email_validator(cls , value):
        valid_domains = ['hdfc.com', 'icici.com']
        #abc@gmail.com
        domain_name = value.split('@')[-1]

        if domain_name not in valid_domains:
            raise ValueError('NOt a valid domain')
        
        return value
    

def update_patient_data(patient: Patient):
    print(patient.name)
    print(patient.age)
    print(patient.allergies)
    print(patient.weight)
    print(patient.contact_details)
    print('update')

patient_info = {'name':'Nitish', 'email':'abc@icici.com', 'age': 30, 'weight': 75.1, 'married': False, 'allergies': ['pollen', 'dust'], 'contact_details': {'phone':'98765432'}}
                 

patient1 = Patient(**patient_info)

update_patient_data(patient1)

