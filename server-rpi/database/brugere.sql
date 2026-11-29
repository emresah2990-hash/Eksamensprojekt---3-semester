-- Databasebrugere. Passwords sættes seperat og ligger i .env, ikke her.
CREATE ROLE easybox_app LOGIN;
CREATE ROLE easybox_web LOGIN;
CREATE ROLE easyboxbackup LOGIN;
GRANT pg_read_all_data TO easyboxbackup;

