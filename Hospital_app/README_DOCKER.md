# Running the hospital app with Docker

Three containers: `db` (PostgreSQL), `backend` (Django API, port 8001) and `frontend` (Django pages, port 8000).

## One-time setup
1. Install Docker Desktop and [mkcert](https://github.com/FiloSottile/mkcert).
   
   on MacOS brew can be used:
   ```
   brew install mkcert
   ```


2. Create local HTTPS certificates (each person makes their own; never share them):
   ```powershell
   mkcert -install
   mkdir .certs
   mkcert -cert-file .certs\cert.pem -key-file .certs\key.pem localhost 127.0.0.1 ::1 backend
   copy "$(mkcert -CAROOT)\rootCA.pem" .certs\rootCA.pem
   ```

   On MacOS:
   ```
   mkcert -install
   mkdir .certs
   mkcert -cert-file .certs/backend.pem -key-file .certs/backend-key.pem localhost 127.0.0.1 ::1 backend
   mkcert -cert-file .certs/frontend.pem -key-file .certs/frontend-key.pem localhost 127.0.0.1 ::1 frontend
   cp "$(mkcert -CAROOT)/rootCA.pem" .certs/rootCA.pem
   ```


   The name `backend` in that list is required: the frontend container reaches the API at `https://backend:8001`.
3. Copy `.env.example` to `.env` and fill in the values.
4. Check that `db/init/` contains `01_schema.sql` and `02_data.sql` (see `db/init/README.txt`).

## Run
```powershell
docker compose up --build
```
- Site: https://localhost:8000/login/
- Admin: https://localhost:8001/admin/

## First start only: create the admin account
```powershell
docker compose exec backend python manage.py createsuperuser
```
Then create doctor, nurse and patient users in the admin (each needs a profile with a role).

## Useful commands
```powershell
docker compose logs -f backend      # follow one service's logs
docker compose down                 # stop (data is kept)
docker compose down -v              # stop and delete the database volume
```
