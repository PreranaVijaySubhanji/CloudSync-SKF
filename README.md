# 🚀 CloudSync-SKF
### Enterprise Cloud Integration Platform

<p align="center">

  **Building • Integrating • Automating • Deploying**

  A cloud integration platform demonstrating modern API development, database connectivity, containerization, Kubernetes orchestration and automated CI/CD.

</p>

<p align="center">

  ![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
  ![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi)
  ![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?logo=mongodb)
  ![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker)
  ![Kubernetes](https://img.shields.io/badge/Kubernetes-Orchestration-326CE5?logo=kubernetes)
  ![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939?logo=jenkins)
  ![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform)
  ![AWS](https://img.shields.io/badge/AWS-Cloud-FF9900?logo=amazonaws)

</p>

---

## 🌟 1. Project Overview

**CloudSync-SKF** is an enterprise-style cloud integration platform developed using Python and FastAPI.

The project demonstrates how modern applications can expose REST APIs, securely authenticate users, communicate with a cloud-hosted database, process requests asynchronously, and run inside containerized environments.
---

## 🏗️ System Architecture

The following diagram illustrates the CloudSync-SKF application architecture, CI/CD workflow and infrastructure.

<p align="center">
  <img src="docs/architecture.png"
       alt="CloudSync-SKF Architecture"
       width="100%">
</p>

---

It brings together multiple DevOps and cloud technologies to demonstrate an end-to-end application delivery workflow.

### 🎯 Key Objectives

- Develop scalable REST APIs using FastAPI.
- Implement JWT-based authentication and authorization.
- Integrate MongoDB Atlas for database connectivity.
- Implement asynchronous order processing.
- Containerize the application using Docker.
- Orchestrate application containers using Kubernetes.
- Automate application testing using Pytest.
- Build an automated CI/CD pipeline using Jenkins.
- Manage cloud infrastructure using Terraform and AWS.

---

## 🏗️ 2. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| API Documentation | Swagger UI, OpenAPI |
| Authentication | JWT |
| Database | MongoDB Atlas |
| Containerization | Docker |
| Container Orchestration | Kubernetes |
| CI/CD Automation | Jenkins |
| Infrastructure as Code | Terraform |
| Cloud Platform | AWS |
| Version Control | Git, GitHub |
| Automated Testing | Pytest, HTTPX |
| Development Environment | Visual Studio Code |

---

## ⚡ 3. Application Features

### 🔐 Secure Authentication
- JWT-based authentication.
- Token generation through the authentication endpoint.
- Protected API endpoints.
- Token validation for authorized requests.

### 🔄 API Integration
- REST API development using FastAPI.
- Order creation and retrieval.
- Asynchronous order processing.
- Integration event tracking.

### 🗄️ Database Integration
- MongoDB Atlas connectivity.
- Order data persistence.
- Integration event storage.
- Database connectivity status monitoring.

### 📊 Monitoring and Health Checks
- Application health endpoint.
- MongoDB connectivity verification.
- Integration status endpoint.
- Application logs through Kubernetes.

---

## 🔌 4. API Endpoints

The application provides the following REST API endpoints:

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome endpoint |
| GET | `/health` | Check application health and database connectivity |
| POST | `/token` | Generate JWT authentication token |
| POST | `/orders` | Create a new order |
| GET | `/orders` | Retrieve existing orders |
| POST | `/orders/async` | Submit an asynchronous order |
| GET | `/integration/events` | Retrieve integration events |
| GET | `/integration/status` | Verify MongoDB integration status |

### 📖 Interactive API Documentation

FastAPI automatically generates interactive Swagger documentation.

Access it locally:

`http://127.0.0.1:8000/docs`

Use Swagger UI to explore endpoints, submit API requests and inspect responses.

---

## 🐳 5. Docker – Application Containerization

Docker is used to package the FastAPI application and its dependencies into a portable container image.

### Production Docker Image

`cloudsync-api`

### Automated Testing Docker Image

`cloudsync-api-test`

### Docker Implementation

- Created a production Dockerfile.
- Configured Python 3.12 as the base image.
- Installed application dependencies.
- Packaged application source code.
- Created a separate Docker image for automated testing.
- Executed Pytest inside an isolated Docker container.

**Objective:** Maintain consistent application environments and simplify deployment.

---

## ☸️ 6. Kubernetes – Container Orchestration

The application is deployed to a local Kubernetes cluster using Docker Desktop Kubernetes.

### Kubernetes Configuration

| Configuration | Value |
|---|---|
| Deployment | `cloudsync-deployment` |
| Application | `cloudsync-api` |
| Replicas | 2 |
| Service | `cloudsync-service` |
| Service Type | NodePort |
| Container Port | 8000 |
| NodePort | 30080 |
| Kubernetes Environment | Docker Desktop |

### Kubernetes Capabilities Demonstrated

- Application deployment using Kubernetes manifests.
- Deployment management.
- Multiple application replicas.
- Container image updates.
- Rolling deployments.
- Pod status verification.
- Application health validation.
- Kubernetes service exposure.

**Deployment Verification:** The application successfully reached a 2/2 ready replica state during Jenkins Build #12.

---

## 🔄 7. Jenkins – CI/CD Automation

Jenkins automates the application delivery process by integrating GitHub, Docker, Pytest and Kubernetes.

The pipeline ensures that automated tests execute successfully before the production Docker image is built and deployed.

### 🚀 CI/CD Pipeline Workflow

**Stage 1 – GitHub Checkout**
- Clone the latest application source code.
- Retrieve the main branch.

**Stage 2 – Source Validation**
- Verify application files.
- Validate Dockerfiles.
- Check automated test files.
- Validate Kubernetes deployment configuration.

**Stage 3 – Automated Pytest Testing**
- Build the testing Docker image.
- Execute automated API test cases.
- Stop the pipeline if tests fail.

**Stage 4 – Production Docker Build**
- Build the production application image.
- Tag the image using the Jenkins build number.

**Stage 5 – Kubernetes Deployment**
- Update the Kubernetes deployment image.
- Perform a rolling update.
- Verify deployment rollout status.

**Stage 6 – Application Health Test**
- Check the FastAPI application health endpoint.
- Retry when the application is still starting.

**Stage 7 – MongoDB Integration Test**
- Verify MongoDB Atlas connectivity.
- Validate the integration status response.

**Stage 8 – Deployment Verification**
- Verify Kubernetes deployment status.
- Check running pods.
- Verify Kubernetes services.

### Jenkins Pipeline Result

| Pipeline Stage | Build #12 |
|---|---|
| GitHub Checkout | ✅ PASSED |
| Source Validation | ✅ PASSED |
| Automated Pytest Testing | ✅ PASSED |
| Production Docker Build | ✅ PASSED |
| Kubernetes Deployment | ✅ PASSED |
| Application Health Test | ✅ PASSED |
| MongoDB Integration Test | ✅ PASSED |
| Deployment Verification | ✅ PASSED |

**🏆 Latest Verified Jenkins Build: #12 – SUCCESS**

---

## 🧪 8. Automated Testing with Pytest

Pytest is used to validate application functionality before production deployment.

### Test Coverage

| No. | Test Case | Result |
|---|---|---|
| 1 | Home Endpoint | ✅ PASSED |
| 2 | Health Endpoint | ✅ PASSED |
| 3 | Successful Login | ✅ PASSED |
| 4 | Failed Login | ✅ PASSED |
| 5 | Orders Without Authentication | ✅ PASSED |
| 6 | Create Order | ✅ PASSED |
| 7 | Retrieve Orders | ✅ PASSED |
| 8 | MongoDB Integration Status | ✅ PASSED |
| 9 | Integration Events | ✅ PASSED |

### Test Execution

```bash
pytest -v
```

### Latest Test Results
