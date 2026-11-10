Put two SQL files here. PostgreSQL runs them (in name order) the first time the
database container starts with an empty volume.

Create them from your existing local database (PowerShell, adjust YOUR_DB and the user):

  pg_dump -U postgres -d YOUR_DB --schema-only --no-owner --no-privileges -f db\init\01_schema.sql

  pg_dump -U postgres -d YOUR_DB --data-only --no-owner --no-privileges `
    -t patients -t allergies -t careplans -t conditions -t devices -t imaging_studies `
    -t immunizations -t medications -t observations -t procedures -t django_migrations `
    -f db\init\02_data.sql

Do NOT dump the whole database in one go: that would include user accounts, password
hashes and API tokens (auth_user, backend_authtoken, ...). The commands above share the
structure plus the synthetic patient data only.

To re-run the import from scratch:  docker compose down -v   (this deletes the database volume)
