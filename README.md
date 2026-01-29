# Finance Forecaster

## Developing the Repository

### Dependencies

The following prerequisites must be installed, it is recommended to install the most up to date version of each:

git, python, poetry

Either clone the repo or download the zip file and extract it.

To clone:
```bash
git clone git@github.com:Dalhs-93/financial-forecaster.git
```
To unzip:
```bash
unzip <root dir name>.zip
cd <roor dir name>
```

### How to install the dependencies
```bash
poetry install
poetry env activate
```
Copy the command returned and run it to activate the virtual environment.
### How to setup/update the database

```bash
python manage.py makemigrations
python manage.py migrate
```

### How to run the application

```bash
python manage.py runserver
```

Click on the link that appears in the terminal ie http://127.0.0.1:8000/

Create a user account in the web app, login.
Create account provider(s), click home, finally create some transactions, and the forecast will appear as a line plot.
