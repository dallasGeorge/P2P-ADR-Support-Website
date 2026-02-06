# eHealthProject

Peer 2 peer support for adverse drug reaction
management website


## Getting Started


### Installing

* After downloading the repository, install the required libraries by running the following command:
```
pip install -r requirements.txt
```
* Note that for Selenium library to work properly, you need to have Chrome installed to the default folder. Otherwise, you need to make a few adjustments at "/test_ui/test_ui.py".


### Running the website
The repository comes with a built in database (handful for UI testing). \
In a realistic scenario though, you will need to create a new one. \
In that case follow the instructions bellow:
* First delete "db.sqlite3" from root of project
* Go to /cases/migrations and delete everything that looks like this file: XXXX_initial.py
* Repeat for /communication/ and /members/
* Afterwards type the following commands in root of project:
```
python manage.py makemigrations
python manage.py migrate
```
* Now you will need a new superuser to access administration. Create using the following command:
```
python manage.py createsuperuser
```
Finally to run the website type the following command in root of project:
```
python manage.py runserver
```
Access the admin panel using: http://127.0.0.1:8000/admin (note that it is necessary for account creation approval).\
Access the normal website using: http://127.0.0.1:8000

## Testing

### Unit Testing
To run unit tests run the following commands in root of project:
```
python manage.py test cases
python manage.py test communication
python manage.py test members   
```

### UI Testing
To run UI tests run the following commands in repo/test_ui:
```
python tests_ui.py
```
## Sections (Developers)
### Cases
This app is responsible for the creation, desplaying, listing and overall handling of cases in the app.
- admi.py \
This file is responsible for registering a Case model in the admin panel.
- forms.py \
This file defines CaseForm that handles case submissions and CaseNoteForm that manages notes attached to each case.
- models.py \
This file defines the Case model. 
- tests.py \
Tests is responsible for all unit tests for cases
- urls.py \
Maps views to a specific url path.
- views.py \
Contains the business logic for each case. case_create allows HCP Members to create new cases, case_list shows the dashboard and the cases specific for each member and case_detail shows CM and BM tools and general details + notes for HCP users.

### Communication
Communication handles internal chatting between CM and BM, it follows the same file structure with cases.
### Members
This app manages user accounts and role definitions. It once again follows the structure of cases in files.
### Templates
Templates contains the HTML + bootstrap code for the base of the website, for cases and for members. If a change in UI must be made that doesnt have to do with logic, those files are the ones that must be edited.
### Test UI
Finally, Test UI handles UI testing as the name implies, using selenium. \
Note that to run the tests propertly, the server must be running!
