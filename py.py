# from pydantic import BaseModel, EmailStr, Field
# from typing import List, Dict, Optional, Annotated

# class Patient(BaseModel):

#     name: str = Field(max_length= 12) 
#     email: EmailStr
#     age: int = Field(gt=0, lt=80)
#     weight: float = Field(gt=0)
#     married: bool
#     allergies: Annotated[Optional[List[str]], Field(default=None,)]
#     contact_details: Dict[str, str]

# def update_patient_data(patient: Patient):
#     print(patient.name)
#     print(patient.age)
#     print(patient.allergies)
#     print(patient.weight)
#     print(patient.contact_details)
#     print('update')

# patient_info = {'name': 'Name: Nitish', 'age': 30, 'weight': 75.1, 'married': False, 'allergies': ['pollen', 'dust'], 'contact_details': {'email':'abc@gmail.com', 'phone':'98765432'}}
                

# patient1 = Patient(**patient_info)

# update_patient_data(patient1)


n = int(input())
numbers = tuple(map(int, input().split()))

print(hash(numbers))





