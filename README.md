# 🚀 CloudSync-SKF
## Enterprise Cloud Integration Platform

<p align="center">
  <strong>A Cloud Integration, API Development and DevOps Automation Project</strong>
</p>

<p align="center">
  <img src="docs/architecture.png" alt="CloudSync-SKF System Architecture" width="100%">
</p>

---

## 🌟 1. Project Overview

CloudSync-SKF is an enterprise-style cloud integration platform developed using Python, FastAPI, MongoDB Atlas, Docker, Kubernetes, Jenkins and Terraform.

The project demonstrates how modern applications expose REST APIs, implement secure authentication, communicate with cloud-hosted databases, process requests asynchronously, and run inside containerized environments.

It also demonstrates automated software testing, continuous integration, continuous deployment and Infrastructure as Code.

### 🎯 Project Objectives

- Develop scalable REST APIs using FastAPI.
- Implement JWT-based authentication and authorization.
- Integrate MongoDB Atlas for database connectivity.
- Implement asynchronous order processing.
- Containerize the application using Docker.
- Orchestrate application containers using Kubernetes.
- Automate application testing using Pytest.
- Build an automated CI/CD pipeline using Jenkins.
- Provision AWS infrastructure using Terraform.

---

## 🏗️ 2. System Architecture

The CloudSync-SKF architecture combines application development, database integration, containerization, orchestration and automated deployment.

The architecture diagram above illustrates the application's major components and their relationships.

### Architecture Components

| Component | Responsibility |
|---|---|
| FastAPI | REST API development |
| JWT | Authentication and authorization |
| MongoDB Atlas | Cloud database |
| Docker | Application containerization |
| Kubernetes | Container orchestration |
| Jenkins | CI/CD automation |
| GitHub | Source code management |
| Pytest | Automated application testing |
| Terraform | AWS infrastructure provisioning |
| Amazon S3 | Cloud storage infrastructure |

### Application Delivery Workflow

1. Source code is maintained in GitHub.
2. Jenkins retrieves the latest application code.
3. Source files are validated.
4. Automated Pytest cases are executed.
5. Docker builds the production application image.
6. Kubernetes deploys the new application version.
7. Application health and database connectivity are verified.
8. Jenkins reports the pipeline result.

---

## 💻 3. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| API Documentation | Swagger / OpenAPI |
| Authentication | JWT |
| Database | MongoDB Atlas |
| Database Driver | PyMongo |
| Containerization | Docker |
| Container Orchestration | Kubernetes |
| CI/CD | Jenkins |
| Version Control | Git, GitHub |
| Infrastructure as Code | Terraform |
| Cloud Platform | AWS |
| Automated Testing | Pytest, HTTPX |
| Development Environment | Visual Studio Code |
| Local Kubernetes Environment | Docker Desktop |

---

## ⚡ 4. Application Features

### REST API Development
- RESTful API development using FastAPI.
- Structured API endpoints.
- Automatic Swagger/OpenAPI documentation.
- JSON-based request and response handling.

### Authentication and Security
- JWT-based authentication.
- Token generation and validation.
- Protected API endpoints.
- Authentication failure handling.

### Database Integration
- MongoDB Atlas connectivity.
- Order data persistence.
- Integration event tracking.
- Database connectivity verification.

### Asynchronous Processing
- Asynchronous order processing.
- Background task execution.
- Integration event generation.

### Application Monitoring
- Application health endpoint.
- Database integration status endpoint.
- Application startup and runtime logging.

---

## 🔗 5. API Endpoints

The application exposes the following REST API endpoints:

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome |
| GET | `/health` | Application health check |
| POST | `/token` | Generate JWT authentication token |
| POST | `/orders` | Create an order |
| GET | `/orders` | Retrieve orders |
| POST | `/orders/async` | Process orders asynchronously |
| GET | `/integration/events` | Retrieve integration events |
| GET | `/integration/status` | Check database integration status |

### Swagger API Documentation

FastAPI automatically generates interactive API documentation.

Local Swagger URL:

`http://127.0.0.1:8000/docs`

---

## 🗄️ 6. MongoDB Atlas Integration

CloudSync-SKF uses MongoDB Atlas as its cloud-hosted database.

### Database Configuration

| Component | Configuration |
|---|---|
| Database | `cloudsync_db` |
| Collection | `orders` |
| Collection | `integration_events` |
| Database Platform | MongoDB Atlas |
| Connectivity | PyMongo |

### Database Functionality

- Establishes a connection with MongoDB Atlas.
- Stores order information.
- Retrieves stored order records.
- Records integration events.
- Provides a database connectivity status endpoint.

Database credentials are maintained through environment variables and Kubernetes Secrets rather than being hardcoded into the application.

---

## 🐳 7. Docker Containerization

Docker is used to package the FastAPI application and its dependencies into portable containers.

### Production Docker Image

`cloudsync-api`

The production Docker image contains:

- Python 3.12 slim base image.
- Application dependencies.
- FastAPI application source code.
- Uvicorn application server.

### Automated Testing Docker Image

`cloudsync-api-test`

A separate Docker image is used to execute automated Pytest cases in an isolated environment.

### Docker Commands

Build the production image:

```bash
docker build -t cloudsync-api:latest .
```

Build the automated testing image:

```bash
docker build -f Dockerfile.test -t cloudsync-api-test:latest .
```

Run automated tests:

```bash
docker run --rm cloudsync-api-test:latest
```

---

## ☸️ 8. Kubernetes Deployment

The application is deployed to a local Kubernetes cluster provided by Docker Desktop.

Kubernetes manages application containers and maintains the configured replica count.

### Kubernetes Configuration

| Component | Configuration |
|---|---|
| Cluster | Docker Desktop Kubernetes |
| Deployment | `cloudsync-deployment` |
| Application Label | `app=cloudsync` |
| Container Name | `cloudsync-api` |
| Replicas | 2 |
| Service | `cloudsync-service` |
| Service Type | NodePort |
| Container Port | 8000 |
| NodePort | 30080 |

### Kubernetes Operations

Check cluster nodes:

```bash
kubectl get nodes
```

Check deployments:

```bash
kubectl get deployments
```

Check application pods:

```bash
kubectl get pods -l app=cloudsync
```

Check services:

```bash
kubectl get services
```

Check deployment rollout:

```bash
kubectl rollout status deployment/cloudsync-deployment
```

### Deployment Configuration

Kubernetes deployment manifests are maintained in the `kubernetes/` directory.

Application configuration and database credentials are supplied through the Kubernetes Secret named:

`cloudsync-secrets`

**Deployment scope:** The application currently runs on local Docker Desktop Kubernetes. An AWS EKS deployment is not part of this implementation.

---

## 🔄 9. Jenkins CI/CD Pipeline

Jenkins automates the application delivery process from source code checkout through deployment verification.

### Pipeline Stages

| Stage | Description |
|---|---|
| 1. GitHub Checkout | Retrieves source code from GitHub |
| 2. Source Validation | Validates required project files |
| 3. Automated Pytest Testing | Executes application test cases |
| 4. Production Docker Build | Builds the production container image |
| 5. Kubernetes Deployment | Deploys the new application image |
| 6. Application Health Test | Verifies application health |
| 7. MongoDB Integration Test | Checks database connectivity |
| 8. Deployment Verification | Verifies deployments,