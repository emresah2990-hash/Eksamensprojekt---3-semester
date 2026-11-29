-- EasyBox database: tabeller, stored procedure og rettigheder.
-- Køres efter brugere.sql, fordi rettighederne kræver, at brugerne findes.

CREATE TABLE målinger (
    id serial PRIMARY KEY,
    tidspunkt timestamptz NOT NULL DEFAULT now(),
    enhed text NOT NULL,
    temperatur numeric(5,2) NOT NULL,
    uden_for_område boolean NOT NULL DEFAULT false
);

CREATE TABLE hændelser (
    id serial PRIMARY KEY,
    tidspunkt timestamptz NOT NULL DEFAULT now(),
    enhed text NOT NULL,
    type text NOT NULL,
    beskrivelse text
);

-- Sletter målinger og hændelser, der er ældre end det angivne antal dage
CREATE PROCEDURE slet_gamle_data(dage integer)
LANGUAGE sql
AS $$
    DELETE FROM målinger WHERE tidspunkt < now() - make_interval(days => dage);
    DELETE FROM hændelser WHERE tidspunkt < now() - make_interval(days => dage);
$$;

-- Opsamlerne må læse og gemme, hjemmesiden må kun læse
GRANT USAGE ON SCHEMA public TO easybox_app, easybox_web;
GRANT SELECT, INSERT ON målinger, hændelser TO easybox_app;
GRANT USAGE ON SEQUENCE målinger_id_seq, hændelser_id_seq TO easybox_app;
GRANT SELECT ON målinger, hændelser TO easybox_web;