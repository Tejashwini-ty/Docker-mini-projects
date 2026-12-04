# Docker Two-Tier Guestbook Application

A two-tier web application built with Flask and PostgreSQL, containerized using Docker and deployed on AWS EC2.

## Overview

Users enter their name and a message through a web form. Flask processes the request and saves the record in PostgreSQL. A Docker named volume preserves the database records even when the PostgreSQL container is recreated.

## Tech Stack

- Python and Flask
- PostgreSQL 16 Alpine
- Docker and Docker networking
- Docker named volumes
- AWS EC2

## Project Structure

```text
docker-2tier-app/
├── requirements.txt
├── app.py
├── Dockerfile
└── templates/
    └── index.html
```

## Deployment on AWS EC2

### Step 1: Create Docker Network

```bash
docker network create two-tier-net
docker network ls
```

The user-defined bridge network allows Flask to connect to PostgreSQL using the container name `postgres-db`.

### Step 2: Create Persistent Volume

```bash
docker volume create pg-data
docker volume inspect pg-data
```

The named volume stores PostgreSQL data independently of the container lifecycle.

### Step 3: Start PostgreSQL

```bash
docker run -d \
  --name postgres-db \
  --network two-tier-net \
  -e POSTGRES_DB=<database_name> \
  -e POSTGRES_USER=<username> \
  -e POSTGRES_PASSWORD=<password> \
  -v pg-data:/var/lib/postgresql/data \
  postgres:16-alpine
```

Replace placeholders with matching database settings. Do not commit real credentials.

Verify:

```bash
docker ps
docker logs postgres-db
```

### Step 4: Build Flask Image

```bash
docker build -t class-app:v1 .
```

### Step 5: Start Flask Application

```bash
docker run -d \
  --name flask-app \
  --network two-tier-net \
  -p 80:5000 \
  -e DB_HOST=postgres-db \
  -e DB_NAME=<database_name> \
  -e DB_USER=<username> \
  -e DB_PASS=<password> \
  class-app:v1
```
Port 80 on EC2 forwards traffic to port 5000 in the Flask container. Allow inbound TCP 80 in the EC2 Security Group as appropriate.

## Verification

Check running containers and network membership:

```bash
docker ps
<img width="2514" height="266" alt="image" src="https://github.com/user-attachments/assets/07c06c7a-c414-4474-9030-1d874b963b23" />

docker network inspect two-tier-net
<img width="1962" height="286" alt="image" src="https://github.com/user-attachments/assets/995178c3-955f-4da2-a11d-9d1f1f5d1321" />

```

Open the application:

```text
http://<EC2-PUBLIC-IP>/
```
<img width="1898" height="1254" alt="image" src="https://github.com/user-attachments/assets/cfc26d57-1f1e-4a28-b142-4f14c8e7e664" />
<img width="1602" height="608" alt="image" src="https://github.com/user-attachments/assets/9ca4c3a8-cee4-4591-b17c-bc24f0f9bf41" />


Connect to PostgreSQL using the same database username and database name used above:

```bash
docker exec -it postgres-db psql -U <username> -d <database_name>
```

Inside `psql`:

```sql
\dt
SELECT * FROM messages;
```

Exit using `\q`.
<img width="2380" height="667" alt="image" src="https://github.com/user-attachments/assets/8333b721-ff1b-4b5b-be56-9da884def1fa" />


## Data Persistence Test

1. Submit at least two messages in the guestbook.
2. Remove only the PostgreSQL container:

```bash
docker rm -f postgres-db
```

3. Confirm the volume remains:

```bash
docker volume ls
```

4. Recreate PostgreSQL using the same `two-tier-net`, database credentials, and `pg-data` volume:

```bash
docker run -d \
  --name postgres-db \
  --network two-tier-net \
  -e POSTGRES_DB=<database_name> \
  -e POSTGRES_USER=<username> \
  -e POSTGRES_PASSWORD=<password> \
  -v pg-data:/var/lib/postgresql/data \
  postgres:16-alpine
```

5. Check readiness:

```bash
docker logs postgres-db
```

6. Refresh the application. The previously saved records should remain available once the database reconnects.

## Troubleshooting

```bash
docker ps -a
docker logs flask-app
docker logs postgres-db
docker port flask-app
docker network inspect two-tier-net
docker exec -it flask-app getent hosts postgres-db
docker volume inspect pg-data
```

## Cleanup

**Warning:** Removing `pg-data` permanently deletes the stored database data unless a backup exists.

```bash
docker rm -f flask-app postgres-db
docker network rm two-tier-net
docker volume rm pg-data
```

## Security and Production Considerations

- Keep credentials out of GitHub and use secure secret management.
- Do not publish PostgreSQL port 5432 publicly.
- Restrict SSH and other inbound access through EC2 Security Groups.
- Use a production WSGI server instead of Flask's development server.
- Avoid exposing detailed database errors to users.
- Back up persistent database data regularly.
- Review and pin dependency and image versions.
- Use HTTPS for public applications.
- Add health checks, monitoring, and recovery procedures.

## Learning Outcomes

- Docker container networking and DNS resolution
- Docker image building and container deployment
- Flask and PostgreSQL integration
- Named-volume data persistence
- AWS EC2 web application hosting
- Container troubleshooting and lifecycle management

## Author

**Tejashwini Patil**

[GitHub Profile](https://github.com/Tejashwini-ty)
