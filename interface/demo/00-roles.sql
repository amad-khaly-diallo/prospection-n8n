-- Mode démo : rôles que Supabase crée d'office, et le rôle de l'interface avec un mot de passe de démonstration.
-- Ce Postgres ne contient que des cabinets fictifs (demo.sql) et n'est publié que sur 127.0.0.1.
create role anon nologin;
create role authenticated nologin;
create role service_role nologin;
create role interface_lecture login password 'demo';
