# IS601 Module 11: Assignment-Implement and Test a Calculation Model with Optional Factory Pattern

## Objective
For this assignment, I defined a Calculation model using SQLAlchemy and created robust validation with Pydantic schemas. I also implemented a factory pattern for extensibility and reinforced my CI/CD pipeline by testing the new functionality.

## My Github Repository
https://github.com/DesRoca/module11_assignment

## My Github Actions Workflow
https://github.com/DesRoca/module11_assignment/actions

## My DockerHub Image
https://hub.docker.com/repository/docker/desroca/601_module9/tags/54f2035041930deae3b505919e9d215423aa3692/sha256:c63bc4040d9f9164c4c9f5733206871ce8d062b30aea4835ea1c41d833edd414

# Instructions

## Running Tests Locally

### Prerequisites
- Python 3.12
- PostgreSQL
- Docker Desktop
- Git

1. Clone the repository

git clone https://github.com/DesRoca/module11_assignment/actions
cd module11_assignment

2. Create and activate a virtual environment

python3 -m venv venv
source venv/bin/activate

3. Install dependencies

python -m pip install --upgrade pip
pip install -r requirements.txt

4. Configure the database

The application uses PostgreSQL through SQLAlchemy. Configure the database connection using the DATABASE_URL environment variable or the default database configuration in app/config.py.

Make sure PostgreSQL is running and the appropriate database has been created before starting the application.

5. Running the application
Start the FastAPI application with:
uvicorn main:app --reload

The application will be available at:
- Swagger UI: http://localhost:8000/docs



6. Run the tests

Run the complete test suite:

pytest

### Docker Hub

The Docker image is automatically built and deployed to Docker Hub through the GitHub Actions workflow after successful testing and security scanning on the main branch.

### Docker Hub Repository:

https://hub.docker.com/r/desroca/601_module9

Pull the latest image using:
docker pull desroca/601_module9:latest

