# QueueFlowDB

A database engineering project for designing and implementing a queue-based database system using **Microsoft SQL Server and Python**.

## 1. Project Overview

QueueFlowDB is designed to manage customer service requests and route them to suitable agents based on their skills and availability.

The application maintains customer details, agent information, agent skills, service requests, and routing decisions.

The project covers database engineering, object-oriented programming, advanced Python programming, database connectivity, and service integration.

## 2. Technology Stack

- **Programming Language:** Python 3.13
- **Database:** Microsoft SQL Server
- **Query Language:** SQL
- **Database Connectivity:** pyodbc 5.5.0
- **ODBC Driver:** ODBC Driver 18 for SQL Server
- **IDE:** Visual Studio Code, SQL Server Management Studio
- **Version Control:** Git and GitHub
- **Project Management:** Jira

## 3. Database Design

The database contains six tables:

| Table | Purpose |
|---|---|
| Customer | Stores customer information |
| Agent | Stores agent details and availability |
| Skill | Stores available service skills |
| AgentSkill | Maps agents to their skills |
| Request | Stores customer service requests |
| RoutingDecision | Records agent assignment decisions |

### Entity Relationship Diagram

The ER diagram is available at:

`docs/er-diagram.md`

It describes the entities, attributes, primary keys, foreign keys, and relationships in the database.

## 4. Project Structure

```text
QueueFlowDB/
│
├── docs/
│   └── er-diagram.md
│
├── sql/
│   ├── 01_schema.sql
│   ├── 02_sample_data.sql
│   └── 03_verify_database.sql
│
├── mongodb/
│
├── src/
│   ├── dao/
│   │   ├── database_connection.py
│   │   ├── database_queue_flow_service.py
│   │   ├── iqueue_flow_service.py
│   │   ├── queue_flow_dao.py
│   │   ├── queue_flow_service_impl.py
│   │   ├── inbound_request_stream.py
│   │   ├── notification_service.py
│   │   ├── queue_aggregator.py
│   │   ├── sla_monitor.py
│   │   └── sprint3_demo.py
│   │
│   ├── entity/
│   └── exception/
│
├── tests/
│   ├── test_database_connection.py
│   ├── test_database_crud.py
│   ├── test_remaining_crud.py
│   ├── test_database_service.py
│   ├── test_database_validation.py
│   └── test_database_additional_validation.py
│
├── .gitignore
└── README.md
```

## 5. Database Setup and Execution

Follow these steps to create and verify the database.

### Step 1: Create the database and tables

Open SQL Server Management Studio and execute:

`sql/01_schema.sql`

This script creates the `QueueFlowDB` database and all six tables with their constraints and relationships.

### Step 2: Insert sample data

Execute:

`sql/02_sample_data.sql`

This script inserts sample records into the database tables.

### Step 3: Verify the database

Execute:

`sql/03_verify_database.sql`

This script checks:

- Table creation
- Primary key constraints
- Foreign key constraints
- Other defined constraints
- Record counts in all six tables

## 6. Sprint 1 – Database Design and Implementation

### Sprint 1 Tasks

1. Set up repository and project structure.
2. Design the ER diagram.
3. Write SQL DDL scripts for all six tables.
4. Insert sample data into all tables.
5. Verify schema and constraints.
6. Complete Sprint 1 review and documentation.

### Verification Results

The database was successfully created and verified.

| Table | Records |
|---|---:|
| Customer | 5 |
| Agent | 4 |
| Skill | 4 |
| AgentSkill | 7 |
| Request | 5 |
| RoutingDecision | 3 |
| **Total** | **28** |

All six tables were verified using SQL Server system information views.

**Sprint 1 Status:** Completed.

## 7. Sprint 2 – Object-Oriented Programming

Sprint 2 implements object-oriented programming concepts using Python.

### Implemented Concepts

- Entity classes and object creation
- Classes and constructors
- Encapsulation and data validation
- Inheritance
- Polymorphism
- Entity relationships
- Custom validation logic

### Entity Modules

The `src/entity/` directory contains the project entity classes, including:

- Person
- Customer
- Agent
- Skill
- AgentSkill
- Request
- RoutingDecision
- Displayable

### Demonstration

Run the Sprint 2 demonstration:

```powershell
cd D:\QueueFlowDB\src
..\.venv\Scripts\python.exe -m entity.main
```

The demonstration verifies entity creation, polymorphism, and validation.

**Sprint 2 Status:** Completed. Demonstration executed successfully.

## 8. Sprint 3 – Advanced Programming

Sprint 3 implements the queue management service and advanced Python programming concepts.

### Implemented Modules

| Module | Responsibility |
|---|---|
| `iqueue_flow_service.py` | Defines the service interface |
| `queue_flow_service_impl.py` | Implements queue management operations |
| `inbound_request_stream.py` | Handles inbound request processing |
| `sla_monitor.py` | Monitors service-level agreement conditions |
| `queue_aggregator.py` | Provides queue aggregation functionality |
| `notification_service.py` | Handles notification functionality |
| `sprint3_demo.py` | Demonstrates the core workflow |

### Core Operations

- RegisterAgent
- UpdateAgentAvailability
- SubmitRequest
- RouteRequest
- AssignAgent
- CompleteRequest
- EscalateRequest
- PauseAgent

### Additional Functionality

- Custom exception handling
- Agent skill-based routing
- Request lifecycle management
- Queue analytics
- SLA monitoring
- Agent availability management

### Demonstration

Run:

```powershell
cd D:\QueueFlowDB\src
..\.venv\Scripts\python.exe -m dao.sprint3_demo
```

The demonstration verifies request submission, agent assignment, routing decisions, request completion, and agent availability restoration.

**Sprint 3 Status:** Completed. Core workflow demonstration executed successfully.

## 9. Sprint 4 – Database Connectivity, Testing and Integration

Sprint 4 connects the Python application to Microsoft SQL Server and implements persistent database operations.

### 9.1 Database Connectivity

Implemented:

`src/dao/database_connection.py`

Responsibilities:

- Establish SQL Server connections.
- Use Windows Integrated Authentication.
- Configure the database connection.
- Verify database connectivity.
- Handle connection errors.
- Close database connections safely.

Database name: `QueueFlowDB`

### 9.2 Data Access Object (DAO)

Implemented:

`src/dao/queue_flow_dao.py`

The `QueueFlowDAO` class provides database operations for all six tables.

| Table | Implemented Operations |
|---|---|
| Customer | Insert, Read |
| Agent | Insert, Read, Update |
| Skill | Insert, Read |
| AgentSkill | Insert, Read |
| Request | Insert, Read, Update |
| RoutingDecision | Insert, Read, Update |

Parameterized SQL queries are used for database operations.

### 9.3 Database-Backed Service Integration

Implemented:

`src/dao/database_queue_flow_service.py`

The database-backed service integrates the DAO with the application workflow.

Implemented operations:

- **SubmitRequest:** Validates customer and skill before saving a request.
- **AssignAgent:** Assigns an eligible agent and records the routing decision.
- **CompleteRequest:** Completes the request and restores agent availability.

The original Sprint 3 `QueueFlowServiceImpl` remains unchanged.

### 9.4 Transaction Management

Implemented transaction-safe DAO operations:

- `assign_agent_transaction()`
- `complete_request_transaction()`

These operations execute related database modifications within a single SQL transaction.

If an operation raises an exception, the transaction is rolled back.

This protects consistency across the Agent, Request and RoutingDecision tables during assignment and completion.

## 10. Sprint 4 Testing

The following test scripts were implemented:

| Test File | Purpose |
|---|---|
| `tests/test_database_connection.py` | Database connection and read verification |
| `tests/test_database_crud.py` | Customer, Skill and Agent CRUD verification |
| `tests/test_remaining_crud.py` | AgentSkill, Request and RoutingDecision CRUD verification |
| `tests/test_database_service.py` | End-to-end database workflow |
| `tests/test_database_validation.py` | Invalid skill assignment and pending-request completion validation |
| `tests/test_database_additional_validation.py` | Busy-agent and duplicate-assignment validation |

### Testing Results

The following scenarios were successfully verified:

- SQL Server database connectivity.
- Database read operations.
- Insert, read and update operations.
- Request submission.
- Agent assignment.
- Routing decision creation.
- Request completion.
- Agent availability restoration.
- Rejection of invalid skill assignments.
- Rejection of assignments to busy agents.
- Rejection of duplicate assignments.
- Rejection of completing pending requests.
- Database consistency after tested validation failures.

The transaction-backed end-to-end database workflow completed successfully.

## 11. Regression Testing

Existing Sprint 2 and Sprint 3 demonstrations were executed successfully after database integration changes.

| Sprint | Regression Test | Result |
|---|---|---|
| Sprint 2 | Entity creation | Passed |
| Sprint 2 | Polymorphism | Passed |
| Sprint 2 | Entity validation | Passed |
| Sprint 3 | Request submission | Passed |
| Sprint 3 | Agent routing | Passed |
| Sprint 3 | Request completion | Passed |
| Sprint 3 | Agent availability restoration | Passed |

## 12. Final Database Verification

After integration testing, temporary test records were removed.

The original database sample-data counts were restored:

| Table | Records |
|---|---:|
| Customer | 5 |
| Agent | 4 |
| Skill | 4 |
| AgentSkill | 7 |
| Request | 5 |
| RoutingDecision | 3 |
| **Total** | **28** |

Original agent availability values were also preserved.

## 13. Running the Application

### Step 1: Activate the virtual environment

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 2: Test database connectivity

```powershell
python .\src\dao\database_connection.py
```

### Step 3: Run the Sprint 2 demonstration

```powershell
cd src
python -m entity.main
```

### Step 4: Run the Sprint 3 demonstration

```powershell
python -m dao.sprint3_demo
```

### Step 5: Run database integration tests

Return to the project root:

```powershell
cd ..
```

Run:

```powershell
python .\tests\test_database_connection.py
python .\tests\test_database_crud.py
python .\tests\test_remaining_crud.py
python .\tests\test_database_service.py
python .\tests\test_database_validation.py
python .\tests\test_database_additional_validation.py
```

**Note:** The integration and CRUD tests insert temporary records. The successful workflow test records require cleanup after execution. The validation scripts include cleanup for their own temporary records.

## 14. Project Management

The project uses Agile Scrum methodology with Jira for sprint planning and task tracking.

The project is organized into four development sprints:

1. Sprint 1 – Database Design and Implementation
2. Sprint 2 – Object-Oriented Programming
3. Sprint 3 – Advanced Programming
4. Sprint 4 – Database Connectivity, Testing and Integration

Jira sprint tracking and final project review are maintained separately.

## 15. Repository

GitHub: https://github.com/Harshith268268/QueueFlowDB

---

**Project:** QueueFlowDB

**Sprints:** Sprint 1, Sprint 2, Sprint 3 and Sprint 4

**Current Technical Progress:** Database design, Python entity implementation, queue management, database connectivity, DAO operations, transaction-backed service integration, and regression testing completed.