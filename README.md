# Assignment 6: Containerized Sales Analytics Dashboard

## Overview

I built a containerized sales analytics application using Docker and Docker Compose. The system consists of a Flask web app connected to PostgreSQL database. It automatically loads the Amazon sales CSV into the database and serves a live dashboard showing business metrics.

## What I Built

**Two-container system:**
- Flask web application (Python) serving an analytics dashboard
- PostgreSQL database storing the sales data

**Dashboard displays:**
- Total Revenue, Total Orders, Average Order Value, Total Units Sold
- Top 5 States by Revenue
- Top 5 Categories by Revenue  
- Order Status Breakdown (Shipped, Cancelled, etc.)

Everything runs with a single `docker-compose up` command - no manual database setup needed.

## Files Included

- `Dockerfile` - Defines the Flask app container image
- `docker-compose.yml` - Orchestrates Flask + PostgreSQL containers
- `app.py` - Flask backend with API endpoints
- `templates/index.html` - Frontend dashboard (HTML/CSS/JavaScript)
- `requirements.txt` - Python dependencies (Flask, psycopg2, pandas)
- `README.md` - This documentation

## Container vs Virtual Machine - What's the Difference?

**Virtual Machine:**

A VM is like renting an entire house. It runs a complete operating system (Windows, Linux, etc.) on top of a hypervisor. Each VM includes its own kernel, system libraries, and binaries. This makes VMs heavy - they take gigabytes of disk space and several minutes to boot up. VMs provide strong isolation because each one is completely separate, but they're resource-intensive. For example, running 3 VMs might need 12GB of RAM even if your apps only need 500MB.

**Container:**

A container is like renting a room in a shared house. It shares the host OS kernel but packages just your application and its dependencies. Containers are extremely lightweight - measured in megabytes, not gigabytes. They start in seconds because there's no OS to boot. Docker uses Linux kernel features (namespaces for isolation, cgroups for resource limits) to create separate environments. The isolation is less strict than VMs, but way more efficient.

**Real comparison for my project:**
- My Flask + PostgreSQL containers: ~250MB total, starts in 3 seconds
- Same setup with VMs: ~5GB total, takes 2-3 minutes to start
- Containers can run on any OS (Windows, Mac, Linux, cloud) with identical behavior
- Docker Compose makes managing multiple containers trivial compared to orchestrating VMs

**When to use what:**
- Containers: Microservices, web apps, CI/CD pipelines (my use case)
- VMs: Running different operating systems, stronger isolation requirements, legacy apps

## Technologies Stack

- **Docker & Docker Compose** - Containerization and orchestration
- **Flask** - Python web framework for the backend
- **PostgreSQL** - Relational database for storing sales data
- **Psycopg2** - Python adapter for PostgreSQL connections
- **Pandas** - CSV processing and data type handling
- **HTML/CSS/JavaScript** - Frontend dashboard

## How to Run

From the assignment_6 directory:

```cmd
docker-compose up --build
```

Wait for "Loaded XXXX records into database" message, then open browser to:
```
http://localhost:5000
```

Stop with `Ctrl+C` then:
```cmd
docker-compose down
```

## Verification Commands

### Check Running Containers
```cmd
docker ps
```
Should show 2 containers: `sales_flask_app` and `sales_postgres`

### View Build Logs
```cmd
docker-compose logs flask_app
```

### View PostgreSQL Logs
```cmd
docker-compose logs postgres
```

### Access PostgreSQL with pgAdmin

Since you have pgAdmin installed:
1. Open pgAdmin
2. Create new server connection:
   - Host: localhost
   - Port: 5432
   - Database: sales_db
   - Username: postgres
   - Password: kv2k04
3. Browse the `sales` table to see loaded data

### Connect to PostgreSQL from Command Line
```cmd
docker exec -it sales_postgres psql -U postgres -d sales_db
```& Testing

**Check running containers:**
```cmd
docker ps
```
Shows `sales_flask_app` and `sales_postgres` running.

**Access database with pgAdmin:**
- Host: localhoIncluded

1. **Build logs** - Docker Compose building the Flask image and starting containers
2. **Running containers** - `docker ps` output showing both containers active
3. **Dashboard** - Browser view of localhost:5000 with all KPIs populated
4. **Container logs** - Flask app logs showing CSV data loaded successfully
1. **Database connection timing**: Initially Flask tried connecting before PostgreSQL was ready. Fixed by adding `healthcheck` and `depends_on` conditions in docker-compose.yml.

2. **CSV file path**: Had to mount the CSV as a volume so the container could access it. Used read-only mount (`:ro`) for safety.

3. **Data persistence**: Added named volume `postgres_data` so data doesn't get lost when containers restart.

4. **Port conflicts**: Made sure port 5432 (PostgreSQL) and 5000 (Flask) weren't already in use on my machine.

## What I Learned

**Docker concepts:**
- Writing Dockerfiles with proper layering (system deps, Python deps, app code)
- Docker Compose for orchestrating multi-container applications
- Container networking - Flask reaches PostgreSQL using service name `postgres` instead of IP
- Volume mounting for sharing files between host and container
- Named volumes for data persistence across container lifecycles
- Health checks and dependency management between containers

**Database operations:**
- Loading CSV data into PostgreSQL using psycopg2
- Creating tables and indexes for query performance
- SQL aggregations for analytics (GROUP BY, SUM, COUNT, ORDER BY)
- Connection pooling and error handling

**Container vs VM architecture:**
- How containers share the host OS kernel vs VMs running full OS
- Why containers are faster to start and use less resources
- When to use containers vs VMs based on isolation requirements

## System Architecture

```
Browser (localhost:5000)
         │
         │ HTTP GET /
         ▼
    Flask Container
    - Serves HTML dashboard
    - API endpoints (/api/kpis, /api/top-states, etc.)
    - Port 5000
         │
         │ SQL queries
         ▼
    PostgreSQL Container
    - Database: sales_db
    - Table: sales (130K records)
    - Port 5432
         │
         │ persisted in
         ▼
    Docker Volume (postgres_data)
```

CSV file is mounted from host filesystem into Flask container at startup.

## Key Takeaways

- Containers make deployment incredibly simple - entire environment packaged and portable
- Docker Compose handles complex multi-container setups with a single config file
- No need to install PostgreSQL, Python, or any dependencies on my machine
- Same containers run identically on any system (Windows, Mac, Linux, cloud)
- Understanding containers vs VMs helps choose the right tool for different scenarios

---

**All code runs in isolated containers. Zero local installation needed except Docker Desktop.**
