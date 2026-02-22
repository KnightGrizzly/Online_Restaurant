DROP DATABASE IF EXISTS restaurant_db;


CREATE DATABASE restaurant_db
    WITH 
    ENCODING = 'UTF8'
    LC_COLLATE = 'uk_UA.UTF-8'
    LC_CTYPE = 'uk_UA.UTF-8'
    TEMPLATE = template0;


GRANT ALL PRIVILEGES ON DATABASE restaurant_db TO postgres;

