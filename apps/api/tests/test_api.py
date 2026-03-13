import requests
import os
import json

payload = {
    "resume_data": {
        "personal_information": {
            "name": "Jane",
            "surname": "Doe",
            "date_of_birth": "01/01/1990",
            "country": "USA",
            "city": "New York",
            "address": "123 Main St",
            "zip_code": "10001",
            "phone_prefix": "+1",
            "phone": "555-1234",
            "email": "jane.doe@example.com"
        },
        "education_details": [
            {
                "education_level": "Bachelor's Degree",
                "institution": "University of Example",
                "field_of_study": "Software Engineering",
                "final_evaluation_grade": "4.0",
                "start_date": "2010",
                "year_of_completion": 2014
            }
        ]
    },
    "style_name": "Clean Blue",
    "openai_api_key": "sk-11KRr4uuTwpRGfeRTfj1T9BlbkFJjP8QTrswHU1yGruru2FR"
}

resp = requests.post("http://127.0.0.1:8000/v1/generate-resume", json=payload)
if resp.status_code == 200:
    with open("output_test.pdf", "wb") as f:
        f.write(resp.content)
    print("Success! PDF saved to output_test.pdf")
else:
    print(f"Failed: {resp.status_code}")
    print(resp.text)
